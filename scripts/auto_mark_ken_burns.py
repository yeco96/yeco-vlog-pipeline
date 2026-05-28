r"""Marca `ken_burns: true` en clips wide-paisaje de un timeline existente.

Por qué importa: la feature ya existe en `render_v3.py:115` (drone-fake con
`zoompan`), pero ningún timeline activo la usa. Este script activa Ken Burns
selectivamente en los clips más cinemáticos del viaje, sin pasarse de un cap
seguro (evita memory crash de ffmpeg con muchos `zoompan` simultáneos).

Lógica:
  1. Lee `work/cinematic.json` (`score_cinematic.py`) — top segments por
     contraste + sky_ratio + altitud + saturación.
  2. Agrupa segments por clip → score MAX por clip (el "mejor momento" del clip).
  3. Cruza con el timeline: solo clips que están en el render y duran ≥
     `--min-duration`.
  4. Marca `ken_burns: true` en hasta `--cap` clips, en orden de score.
  5. Idempotente — no pisa clips que ya tienen el flag.

Uso:
  python scripts/auto_mark_ken_burns.py <viaje>                  # dry-run
  python scripts/auto_mark_ken_burns.py <viaje> --write           # graba in-place
  python scripts/auto_mark_ken_burns.py <viaje> --top 8 --cap 12 # más agresivo
"""

import argparse
import io
import json
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

PROJ = Path(__file__).resolve().parent.parent


def find_timeline(pdir: Path, viaje: str) -> Path | None:
    """Resuelve el timeline canónico. Prueba en orden:
      1. timeline_v3_<viaje>.json (slug completo)
      2. timeline_v3.json
      3. fallback: primer timeline_v3_*.json que NO sea _auto / _short / _proposed.
    """
    work = pdir / "work"
    for name in (f"timeline_v3_{viaje}.json", "timeline_v3.json"):
        p = work / name
        if p.exists():
            return p
    if work.exists():
        excluded = ("_auto", "_short", "_proposed", "_backup", "_snapped")
        for p in sorted(work.glob("timeline_v3_*.json")):
            stem = p.stem
            if not any(token in stem for token in excluded):
                return p
    return None


def top_clips_by_cinematic(cinematic_path: Path, top_n: int) -> list[tuple[str, float]]:
    """Devuelve [(clip_name, max_score), ...] ordenado desc."""
    data = json.loads(cinematic_path.read_text(encoding="utf-8"))
    by_clip: dict[str, float] = {}
    for seg in data.get("top_segments", []):
        name = seg.get("clip")
        score = seg.get("score", 0)
        if name and score > by_clip.get(name, -1):
            by_clip[name] = score
    return sorted(by_clip.items(), key=lambda kv: kv[1], reverse=True)[:top_n]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje", help="Slug del viaje (carpeta en projects/)")
    ap.add_argument("--top", type=int, default=8, help="Top N candidatos por cinematic score (default 8)")
    ap.add_argument("--cap", type=int, default=10, help="Máximo de clips con ken_burns por video (default 10, evita memory crash render)")
    ap.add_argument("--min-duration", type=float, default=4.0, help="Duración mínima del clip en el timeline para que Ken Burns se note (default 4s)")
    ap.add_argument("--write", action="store_true", help="Modificar el timeline in-place (default dry-run)")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    if not pdir.exists():
        sys.exit(f"[ERR] No existe: {pdir}")

    cin_path = pdir / "work" / "cinematic.json"
    if not cin_path.exists():
        sys.exit(f"[ERR] Falta {cin_path}. Correr antes: python scripts/score_cinematic.py {pdir}")

    tl_path = find_timeline(pdir, args.viaje)
    if not tl_path:
        sys.exit(f"[ERR] No se encontró timeline_v3 en {pdir}/work/")

    tl = json.loads(tl_path.read_text(encoding="utf-8"))
    clips = tl.get("clips", [])
    if not clips:
        sys.exit("[ERR] Timeline sin clips")

    top_candidates = top_clips_by_cinematic(cin_path, args.top)
    candidate_set = {c for c, _ in top_candidates}
    score_by_clip = dict(top_candidates)

    already = sum(1 for c in clips if c.get("ken_burns"))
    print(f"Estado actual: {already}/{args.cap} clips con ken_burns en el timeline")
    print(f"Top candidatos por cinematic score (max {args.top}):")
    for name, score in top_candidates:
        print(f"  {name:<24} score={score:.1f}")
    print()

    to_mark: list[tuple[int, dict, float]] = []
    skipped_short: list[tuple[str, float]] = []
    for idx, c in enumerate(clips):
        if already + len(to_mark) >= args.cap:
            break
        src = c.get("src", "")
        if src not in candidate_set or c.get("ken_burns"):
            continue
        dur = float(c.get("out", 0)) - float(c.get("in", 0))
        speed = c.get("speed") or 1.0
        if speed > 0:
            dur = dur / speed
        if dur < args.min_duration:
            skipped_short.append((src, dur))
            continue
        to_mark.append((idx, c, dur))

    if not to_mark:
        print("[INFO] Ningún clip candidato pasa los filtros. Nada para marcar.")
        if skipped_short:
            print(f"  Saltados por duración corta (<{args.min_duration}s): {len(skipped_short)}")
            for name, dur in skipped_short[:5]:
                print(f"    {name} → {dur:.1f}s")
        return

    print(f"Clips a marcar con ken_burns ({len(to_mark)}):")
    for idx, c, dur in to_mark:
        score = score_by_clip.get(c.get("src", ""), 0)
        print(f"  clip[{idx:>3}] {c.get('src', ''):<24} dur={dur:>5.1f}s  score={score:>5.1f}")

    if skipped_short:
        print(f"\n  Saltados por duración corta (<{args.min_duration}s): {len(skipped_short)}")

    if not args.write:
        print("\n[DRY-RUN] No se modificó el timeline. Re-correr con --write para grabar.")
        return

    for idx, c, _ in to_mark:
        clips[idx]["ken_burns"] = True

    tl_path.write_text(json.dumps(tl, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[OK] {len(to_mark)} clips marcados con ken_burns en {tl_path.name}")
    print(f"     Total ken_burns ahora: {already + len(to_mark)}/{args.cap}")


if __name__ == "__main__":
    main()
