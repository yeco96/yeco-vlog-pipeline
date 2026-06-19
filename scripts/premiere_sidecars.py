"""Genera archivos de apoyo para finalizar en Adobe Premiere (sidecars del XML).
Genérico: cualquier viaje. Lee el timeline y produce:
  - <viaje>_pull_quotes.csv : tiempo en la secuencia (MM:SS) + texto exacto + clip
    (los títulos NO importan via FCP7 XML -> los pegás vos rápido siguiendo esta lista)
  - <viaje>_chapters.txt     : capítulos en mm:ss para pegar en la descripción de YouTube
  - copia el LUT (timeline['lut'] o el del canal) a output/ para importarlo fácil

Uso:
  python scripts/premiere_sidecars.py <project_path_o_slug> [--timeline work/timeline_v4_prod.json]
"""
import json, sys, io, argparse, shutil
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
PROJ = Path(r"C:\Users\Usuario\Videos\video")

def mmss(sec):
    return f"{int(sec//60)}:{int(sec%60):02d}"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--timeline", default=None)
    args = ap.parse_args()
    pdir = Path(args.project)
    if not pdir.is_dir():
        pdir = PROJ / "projects" / args.project
    if not pdir.exists():
        sys.exit(f"[ERR] no existe el proyecto: {args.project}")
    if args.timeline:
        tp = Path(args.timeline); tp = tp if tp.is_absolute() else pdir / args.timeline
    else:
        tp = next((pdir / "work" / n for n in
                   ["timeline_v4_prod.json", "timeline_v4_polish.json", "timeline_v3.json"]
                   if (pdir / "work" / n).exists()), None)
    if not tp:
        sys.exit("[ERR] no encuentro timeline")
    t = json.loads(tp.read_text(encoding="utf-8"))
    clips = t["clips"]
    out = pdir / "output"; out.mkdir(parents=True, exist_ok=True)
    slug = pdir.name.replace(" ", "_")

    # 1. pull_quotes CSV (posicion en secuencia = acumulado + quote_offset)
    rows = []
    acc = 0.0
    for c in clips:
        dur = (c["out"] - c["in"]) / c.get("speed", 1.0)
        pq = c.get("pull_quote")
        if pq:
            at = acc + float(c.get("quote_offset", 1.0))
            rows.append((at, pq, c["src"]))
        acc += dur
    csv_path = out / f"{slug}_pull_quotes.csv"
    with open(csv_path, "w", encoding="utf-8") as f:
        f.write("tiempo,texto,clip\n")
        for at, pq, src in rows:
            f.write(f'{mmss(at)},"{pq}",{src}\n')

    # 2. chapters.txt para YouTube
    ch_path = out / f"{slug}_chapters.txt"
    chapters = t.get("chapters", [])
    with open(ch_path, "w", encoding="utf-8") as f:
        for ch in chapters:
            f.write(f"{mmss(ch.get('start',0))} {ch.get('title','')}\n")

    # 3. copiar LUT a output/
    lut_rel = t.get("lut") or "reference/luts/yecoCR_Orange_and_teal.cube"
    lut_src = Path(lut_rel) if Path(lut_rel).is_absolute() else PROJ / lut_rel
    lut_dst = out / lut_src.name
    if lut_src.exists():
        shutil.copy2(lut_src, lut_dst)

    print(f"[OK] {csv_path.name}  ({len(rows)} pull-quotes)")
    print(f"[OK] {ch_path.name}  ({len(chapters)} capitulos)")
    print(f"[OK] LUT copiado: {lut_dst.name}" if lut_src.exists() else "[WARN] LUT no encontrado")

if __name__ == "__main__":
    main()
