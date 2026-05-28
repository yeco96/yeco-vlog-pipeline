r"""Propone clip cold-open: top-N adrenaline dentro de los primeros 30 min
cronológicos del raw.

Por qué importa: retention en los primeros 15s es el factor #1 de un vlog.
render_v3 ya soporta `act: cold_open` pero hoy el humano lo elige a mano.
Este script ranquea candidatos para que la elección sea informada, no random.

Lógica:
  1. Lee `adrenaline.json` (top_segments con score, clip, start_s)
  2. Lee `inventory.json` (creation_time por clip)
  3. Calcula t_first = min(creation_time válido)
  4. Filtra segments cuyos clip.creation_time <= t_first + N min (default 30)
  5. Devuelve top-N por score (default 3)

Output: stdout tabla legible. Opcional `--write-yaml` para anotar
`clip_annotation.yaml.climax.usar_en_cold_open: true` en el clip ganador
(solo si pasa --pick-1).

Uso:
  python scripts/cold_open_picker.py <viaje>
  python scripts/cold_open_picker.py <viaje> --window 45 --top 5
  python scripts/cold_open_picker.py <viaje> --pick-1 --write-yaml
"""
import sys, io, json, argparse
from pathlib import Path
from datetime import datetime, timedelta

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    print("[ERR] requiere PyYAML para --write-yaml")
    yaml = None

PROJ = Path(__file__).resolve().parent.parent


def load_json(p: Path):
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def parse_dt(s: str):
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt if dt.year >= 2020 else None
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--window", type=int, default=30,
                    help="Minutos desde el primer clip (default 30)")
    ap.add_argument("--top", type=int, default=3, help="Cantidad de candidatos")
    ap.add_argument("--pick-1", action="store_true",
                    help="Imprime sólo el ganador y prepara para --write-yaml")
    ap.add_argument("--write-yaml", action="store_true",
                    help="Anota climax.usar_en_cold_open: true en clip_annotation.yaml (requiere --pick-1)")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    adr = load_json(pdir / "work" / "adrenaline.json")
    inv = load_json(pdir / "work" / "inventory.json")
    if not adr:
        print(f"[ERR] {pdir}/work/adrenaline.json no existe. Corré score_adrenaline.py")
        sys.exit(1)
    if not inv:
        print(f"[ERR] {pdir}/work/inventory.json no existe. Corré inventory.py")
        sys.exit(2)

    # creation_time por nombre de clip
    ct_by_clip = {}
    for c in inv.get("clips", []):
        dt = parse_dt(c.get("creation_time"))
        if dt:
            ct_by_clip[c["name"]] = dt

    if not ct_by_clip:
        print("[ERR] ningún clip de inventory tiene creation_time válido")
        sys.exit(3)

    t_first = min(ct_by_clip.values())
    t_cutoff = t_first + timedelta(minutes=args.window)
    print(f"Ventana: {t_first.strftime('%Y-%m-%d %H:%M')} → "
          f"{t_cutoff.strftime('%H:%M')} ({args.window} min)")

    # Filter + rank
    candidates = []
    for seg in adr.get("top_segments", []):
        clip = seg.get("clip", "")
        ct = ct_by_clip.get(clip)
        if not ct or ct > t_cutoff:
            continue
        candidates.append({
            "clip": clip,
            "start_s": seg["start_s"],
            "score": seg["score"],
            "hint": seg.get("transcript_hint", ""),
            "created": ct.strftime("%H:%M"),
        })

    if not candidates:
        print(f"[WARN] sin candidatos en los primeros {args.window} min.")
        print("       Considerá ampliar --window o revisar inventory.creation_time.")
        sys.exit(4)

    candidates.sort(key=lambda c: -c["score"])
    top = candidates[: args.top]

    if args.pick_1:
        top = top[:1]

    print(f"\n=== Top {len(top)} candidatos cold-open ===\n")
    for i, c in enumerate(top, 1):
        print(f"  #{i}  score={c['score']:>5.1f}  {c['clip']:<15} "
              f"start={c['start_s']:>4}s  filmed={c['created']}  hint={c['hint']!r}")

    if not args.write_yaml:
        if args.pick_1:
            print(f"\nPasá --write-yaml para anotar climax.usar_en_cold_open en {pdir.name}/clip_annotation.yaml")
        return

    if not args.pick_1:
        print(f"\n[ERR] --write-yaml requiere --pick-1 (no anotar varios)")
        sys.exit(5)
    if yaml is None:
        print("[ERR] PyYAML no disponible")
        sys.exit(6)

    winner = top[0]
    ann_path = pdir / "clip_annotation.yaml"
    ann = yaml.safe_load(ann_path.read_text(encoding="utf-8")) if ann_path.exists() else {}
    ann = ann or {}
    climax = ann.get("climax") or {}
    climax["clip"] = winner["clip"]
    climax["timestamp"] = f"{winner['start_s']}s"
    climax["descripcion"] = climax.get("descripcion") or f"Cold open: {winner['hint'] or 'pico adrenalina'}"
    climax["usar_en_cold_open"] = True
    ann["climax"] = climax

    ann_path.write_text(yaml.safe_dump(ann, allow_unicode=True, sort_keys=False),
                        encoding="utf-8")
    print(f"\n[OK] anotado en {ann_path.relative_to(PROJ)}:")
    print(f"     climax.clip = {winner['clip']}")
    print(f"     climax.usar_en_cold_open = true")


if __name__ == "__main__":
    main()
