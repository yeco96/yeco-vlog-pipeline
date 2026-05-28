r"""Importa métricas de YouTube Studio (CSV export — sin OAuth).

Por qué CSV en vez de API: el setup OAuth de YouTube Data API requiere
GCP project + verificar dominio + scope read. Para uso individual del
canal, exportar CSV desde Studio es mucho más rápido (~30 seg).

Workflow del humano:
  1. Abrir YouTube Studio > Analytics > tu video
  2. Tab "Audience" → Audience retention → ··· menu → Export → CSV
  3. Tab "Overview" → métricas básicas → Export → CSV (opcional)
  4. Mover CSVs a: data/yt_metrics/raw/<video_id>_<tipo>.csv
     donde <tipo> = retention | overview
  5. Correr este script para parsear y guardar en JSON normalizado

Formato esperado YouTube Studio CSV "Audience retention":
  - Header: "Video position (%)" + "Relative audience retention (%)"
  - O: "Video position" + "Audience retention" (sin %)
  - Es CSV simple, 2 columnas, comma o tab separado

Output: data/yt_metrics/<video_id>.json con:
  {
    "video_id": "...",
    "imported_at": "2026-...",
    "retention_curve": [{position_pct, retention_pct}, ...],
    "overview": {"views": ..., "watch_time_h": ..., "avg_duration_s": ..., "ctr_pct": ...}
  }

Uso:
  python scripts/youtube_metrics_import.py <video_id>
  python scripts/youtube_metrics_import.py <video_id> --link-viaje providencia_v3
  python scripts/youtube_metrics_import.py --list-pending    # CSVs sin procesar
"""
import sys, io, json, argparse, csv, re
from pathlib import Path
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PROJ = Path(__file__).resolve().parent.parent
DATA_DIR = PROJ / "data" / "yt_metrics"
RAW_DIR = DATA_DIR / "raw"


def parse_retention_csv(path: Path) -> list:
    """Devuelve [{position_pct, retention_pct}, ...]."""
    out = []
    with path.open(encoding="utf-8-sig") as f:
        # Detect separator
        first = f.readline()
        f.seek(0)
        sep = "\t" if "\t" in first else ","
        reader = csv.reader(f, delimiter=sep)
        rows = list(reader)
    if not rows:
        return out

    # Skip header rows hasta encontrar datos numéricos
    for row in rows:
        if len(row) < 2:
            continue
        try:
            pos = float(row[0].replace("%", "").replace(",", "."))
            ret = float(row[1].replace("%", "").replace(",", "."))
        except (ValueError, IndexError):
            continue
        out.append({"position_pct": pos, "retention_pct": ret})
    return out


def parse_overview_csv(path: Path) -> dict:
    """Best-effort: parse key-value pairs del overview export."""
    out = {}
    with path.open(encoding="utf-8-sig") as f:
        text = f.read()
    # YouTube Studio overview es 2-column key/value sin header consistente
    for line in text.splitlines():
        parts = re.split(r"[,\t]", line)
        if len(parts) < 2:
            continue
        key, val = parts[0].strip().lower(), parts[1].strip()
        if "view" in key and out.get("views") is None:
            try:
                out["views"] = int(re.sub(r"[^\d]", "", val))
            except ValueError:
                pass
        elif "watch time" in key or "tiempo" in key:
            try:
                out["watch_time_h"] = float(re.sub(r"[^\d.]", "", val.replace(",", ".")))
            except ValueError:
                pass
        elif ("avg" in key or "promedio" in key) and "duration" in key:
            try:
                out["avg_duration_s"] = float(re.sub(r"[^\d.]", "", val.replace(",", ".")))
            except ValueError:
                pass
        elif "ctr" in key or "click" in key:
            try:
                out["ctr_pct"] = float(re.sub(r"[^\d.]", "", val.replace(",", ".")))
            except ValueError:
                pass
    return out


def list_pending():
    if not RAW_DIR.exists():
        print(f"[INFO] {RAW_DIR.relative_to(PROJ)} no existe. Crear y poner CSVs ahí.")
        return
    csvs = sorted(RAW_DIR.glob("*.csv"))
    if not csvs:
        print(f"[INFO] sin CSVs pendientes en {RAW_DIR.relative_to(PROJ)}")
        return
    print(f"=== {len(csvs)} CSVs pendientes ===\n")
    for p in csvs:
        size_kb = p.stat().st_size / 1024
        print(f"  {p.name}  ({size_kb:.1f} KB)")
    print(f"\nFormato esperado nombre: <video_id>_<retention|overview>.csv")
    print(f"Ej: H9LwWNVIi-M_retention.csv")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("video_id", nargs="?", default=None,
                    help="YouTube video ID (de la URL: youtu.be/<ID>)")
    ap.add_argument("--link-viaje", default=None,
                    help="Asociar a un viaje (slug en projects/)")
    ap.add_argument("--list-pending", action="store_true",
                    help="Lista CSVs en data/yt_metrics/raw/ sin procesar")
    args = ap.parse_args()

    if args.list_pending:
        list_pending()
        return

    if not args.video_id:
        ap.print_help()
        sys.exit(1)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    retention_csv = RAW_DIR / f"{args.video_id}_retention.csv"
    overview_csv = RAW_DIR / f"{args.video_id}_overview.csv"

    if not retention_csv.exists() and not overview_csv.exists():
        print(f"[ERR] sin CSVs para {args.video_id} en {RAW_DIR.relative_to(PROJ)}/")
        print(f"      Esperado: {args.video_id}_retention.csv y/o {args.video_id}_overview.csv")
        sys.exit(2)

    data = {
        "video_id": args.video_id,
        "imported_at": datetime.now().isoformat(timespec="seconds"),
        "viaje": args.link_viaje,
    }

    if retention_csv.exists():
        curve = parse_retention_csv(retention_csv)
        data["retention_curve"] = curve
        print(f"  retention: {len(curve)} puntos parseados")
        if curve:
            # Identificar drop-off cliffs (delta > 5% en 5% de progress)
            cliffs = []
            for i in range(1, len(curve)):
                dp = curve[i]["position_pct"] - curve[i-1]["position_pct"]
                dr = curve[i]["retention_pct"] - curve[i-1]["retention_pct"]
                if dp > 0 and dr < -5:
                    cliffs.append({
                        "position_pct": curve[i]["position_pct"],
                        "drop_pct": round(-dr, 1),
                    })
            data["drop_off_cliffs"] = cliffs
            print(f"  drop-off cliffs detectados: {len(cliffs)}")
            for c in cliffs[:5]:
                print(f"    {c['position_pct']:>5.1f}%  -{c['drop_pct']}%")

    if overview_csv.exists():
        ov = parse_overview_csv(overview_csv)
        data["overview"] = ov
        print(f"  overview: {ov}")

    out_path = DATA_DIR / f"{args.video_id}.json"
    out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[OK] {out_path.relative_to(PROJ)}")

    # Append a status.yaml del viaje si se vinculó
    if args.link_viaje:
        sp = PROJ / "projects" / args.link_viaje / "status.yaml"
        if sp.exists():
            try:
                import yaml
                status = yaml.safe_load(sp.read_text(encoding="utf-8")) or {}
                status.setdefault("metrics", {})["youtube"] = {
                    "video_id": args.video_id,
                    "imported_at": data["imported_at"],
                    "metrics_path": str(out_path.relative_to(PROJ)),
                }
                sp.write_text(yaml.safe_dump(status, allow_unicode=True, sort_keys=False),
                                encoding="utf-8")
                print(f"     vinculado a {sp.relative_to(PROJ)}")
            except Exception as e:
                print(f"[WARN] no pude actualizar status.yaml: {e}")


if __name__ == "__main__":
    main()
