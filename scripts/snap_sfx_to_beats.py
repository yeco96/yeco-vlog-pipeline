r"""Re-snapea los `timeline.sfx[]` al downbeat de música más cercano.

Por qué importa: `sfx_mapper.py` pone whoosh/ding/impact en chapter ends o
en picos de adrenaline — tiempos arbitrarios. Cuando esos eventos caen
sobre un downbeat musical, el cerebro lo percibe como "diseñado", no
casual. Es lo que separa edición amateur de profesional.

Lógica:
  1. Para cada music_track del timeline, leer su .beats.json
     (downbeats_s relative al inicio del track)
  2. Calcular en qué momento absoluto del timeline arranca cada track
     (concat con crossfade — usa los duraciones acumuladas)
  3. Por cada sfx event, encontrar el downbeat más cercano dentro de
     ±MAX_SNAP_S segundos. Snapear si está dentro.
  4. NO mover eventos que ya están en beat (idempotente).

Si NO hay beats.json para un track, fallback al beats normales
(beats_s en vez de downbeats_s).

Uso:
  python scripts/snap_sfx_to_beats.py <viaje>             # preview
  python scripts/snap_sfx_to_beats.py <viaje> --write
  python scripts/snap_sfx_to_beats.py <viaje> --max-snap 0.4
"""
import sys, io, json, argparse
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PROJ = Path(__file__).resolve().parent.parent
MUSIC_DIR = PROJ / "music"
DEFAULT_MAX_SNAP = 0.3   # s — si no hay beat dentro de ±300ms, no snap (sino se siente forzado)


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def find_timeline(viaje: str, override: Path = None):
    if override:
        return override, load_json(override)
    arg_path = Path(viaje)
    pdir = arg_path.resolve() if arg_path.is_dir() else (PROJ / "projects" / viaje)
    slug = pdir.name
    for name in [f"timeline_v3_{slug}.json", "timeline_v3.json"]:
        p = pdir / "work" / name
        if p.exists():
            return p, load_json(p)
    return None, None


def ffprobe_duration(path: Path) -> float:
    """Duración del archivo en segundos (usa beats.json.duration_s si existe)."""
    beats_path = path.with_suffix(path.suffix + ".beats.json")
    if beats_path.exists():
        d = load_json(beats_path)
        if d and d.get("duration_s"):
            return d["duration_s"]
    # Fallback: ffprobe directo
    import subprocess
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            capture_output=True, text=True, timeout=10)
        return float(r.stdout.strip())
    except Exception:
        return 0.0


def collect_global_beats(music_tracks: list, crossfade: float = 2.0) -> list:
    """Lista de downbeats absolutos en el timeline (concat de tracks con crossfade).

    Devuelve [(t_absoluto, track_idx, beat_idx, is_downbeat)] sorted.
    """
    all_beats = []
    t_offset = 0.0
    for ti, track in enumerate(music_tracks):
        track_path = MUSIC_DIR / track
        beats_path = MUSIC_DIR / f"{track}.beats.json"
        if not beats_path.exists():
            # No beats.json → skip this track for snapping
            dur = ffprobe_duration(track_path)
            t_offset += max(0, dur - crossfade)
            continue
        bd = load_json(beats_path)
        downbeats = bd.get("downbeats_s") or []
        beats = bd.get("beats_s") or []
        dur = bd.get("duration_s", 0)
        # Downbeats primero (preferidos), después beats
        for bi, b in enumerate(downbeats):
            all_beats.append((t_offset + b, ti, bi, True))
        for bi, b in enumerate(beats):
            if b not in downbeats:
                all_beats.append((t_offset + b, ti, bi, False))
        t_offset += max(0, dur - crossfade)
    return sorted(all_beats, key=lambda x: x[0])


def nearest_beat(t: float, beats: list, max_snap: float) -> tuple:
    """Devuelve (t_snap, delta, is_downbeat) o (None,...) si no hay beat cercano."""
    if not beats:
        return None, 0, False
    # Prefer downbeats: split en dos pasadas
    for prefer_downbeat in (True, False):
        candidates = [b for b in beats if (not prefer_downbeat) or b[3]]
        if not candidates:
            continue
        best = min(candidates, key=lambda b: abs(b[0] - t))
        delta = best[0] - t
        if abs(delta) <= max_snap:
            return best[0], delta, best[3]
    return None, 0, False


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--max-snap", type=float, default=DEFAULT_MAX_SNAP,
                    help=f"Máximo desplazamiento en s (default {DEFAULT_MAX_SNAP})")
    ap.add_argument("--timeline", default=None)
    args = ap.parse_args()

    tl_path, tl = find_timeline(args.viaje, Path(args.timeline) if args.timeline else None)
    if not tl:
        print(f"[ERR] sin timeline para {args.viaje}")
        sys.exit(1)

    sfx = tl.get("sfx", [])
    if not sfx:
        print(f"[INFO] timeline sin sfx[]. Corré sfx_mapper.py primero.")
        sys.exit(0)

    music_tracks = tl.get("music_tracks", [])
    if not music_tracks:
        print(f"[INFO] timeline sin music_tracks. Corré music_scheduler.py primero.")
        sys.exit(0)

    crossfade = tl.get("music_crossfade_seconds", 2.0)
    beats = collect_global_beats(music_tracks, crossfade)
    if not beats:
        print(f"[WARN] No hay beats analizados. Corré: python scripts/analyze_music_beats.py")
        sys.exit(2)

    print(f"=== Snap SFX a beats ({len(beats)} beats globales, max ±{args.max_snap}s) ===\n")

    n_snapped = 0
    n_skipped_no_beat = 0
    n_already = 0
    for ev in sfx:
        t_orig = ev["at"]
        t_snap, delta, is_db = nearest_beat(t_orig, beats, args.max_snap)
        if t_snap is None:
            n_skipped_no_beat += 1
            print(f"  ·  {t_orig:>7.2f}s  {ev['src']:<18}  (no beat dentro de ±{args.max_snap}s)")
            continue
        if abs(delta) < 0.02:
            n_already += 1
            print(f"  =  {t_orig:>7.2f}s  {ev['src']:<18}  (ya en beat)")
            continue
        kind = "downbeat" if is_db else "beat"
        sign = "+" if delta > 0 else ""
        print(f"  ➜  {t_orig:>7.2f}s → {t_snap:>7.2f}s  ({sign}{delta*1000:>+5.0f}ms, {kind})  {ev['src']}")
        ev["at"] = round(t_snap, 2)
        n_snapped += 1

    print(f"\nResumen: ➜{n_snapped} snapped · ={n_already} ya en beat · ·{n_skipped_no_beat} sin beat cercano")

    if not args.write:
        print(f"\n(preview only — pasá --write para grabar in-place)")
        return

    tl["sfx"] = sfx
    tl_path.write_text(json.dumps(tl, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[OK] grabado en {tl_path.relative_to(PROJ)}")


if __name__ == "__main__":
    main()
