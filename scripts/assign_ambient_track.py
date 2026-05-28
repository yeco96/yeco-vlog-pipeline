r"""Asigna `timeline.ambient_track` por chapter mood / scene.

Por qué importa: render_v3 soporta ambient continuo (loop bajo volumen)
pero nadie lo asigna. Sin esto perdemos profundidad sonora: el río de
fondo durante b-roll de río, viento durante wide shots, grillo nocturno
durante camping. Patrón usado por todos los nature/adventure YouTubers.

Lógica:
  - Inferir mood global del viaje desde los chapter titles (no per-chapter
    porque ambient_track es 1 archivo continuo en render_v3)
  - Mapping keyword → ambient file (busca en sfx/ambient_*.mp3)
  - Si NO hay matches, no asigna y reporta cómo descargar

Si tu viaje tiene varios moods muy distintos (selva, ciudad, costa),
considera usar timeline.ambient_volume bajo (0.10) y dejar que la
música cargue el peso.

Mood mapping:
  río / catarata / cruce / agua  → ambient_river.mp3
  playa / mar / costa            → ambient_ocean.mp3
  selva / monte / verde          → ambient_jungle.mp3
  camping / noche / fogata       → ambient_crickets.mp3
  cordillera / montaña / wide    → ambient_wind.mp3
  ciudad / pueblo                → (sin ambient — música cubre)

Uso:
  python scripts/assign_ambient_track.py <viaje>            # preview
  python scripts/assign_ambient_track.py <viaje> --write
  python scripts/assign_ambient_track.py <viaje> --force    # sobreescribe
"""
import sys, io, json, argparse
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PROJ = Path(__file__).resolve().parent.parent
SFX_DIR = PROJ / "sfx"

MOOD_MAP = [
    (["río", "rio", "catarata", "agua", "cruce", "quebrada", "puente"], "ambient_river.mp3", 0.18),
    (["playa", "mar", "costa", "ola"],                                   "ambient_ocean.mp3", 0.15),
    (["selva", "monte", "bosque", "verde", "jungla"],                    "ambient_jungle.mp3", 0.12),
    (["camping", "noche", "fogata", "tienda", "dormir"],                 "ambient_crickets.mp3", 0.20),
    (["cordillera", "montaña", "montana", "cima", "wide", "paramo"],     "ambient_wind.mp3", 0.12),
]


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


def infer_dominant_mood(chapters: list) -> tuple:
    """Cuenta keywords por mood, devuelve (track_filename, volume) del más fuerte."""
    if not chapters:
        return None, 0
    counts = {}
    titles = " ".join(ch.get("title", "").lower() for ch in chapters)
    for keys, track, vol in MOOD_MAP:
        score = sum(titles.count(k) for k in keys)
        if score:
            counts[(track, vol)] = score
    if not counts:
        return None, 0
    (track, vol), _ = max(counts.items(), key=lambda kv: kv[1])
    return track, vol


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--timeline", default=None)
    ap.add_argument("--volume", type=float, default=None,
                    help="Override del volumen (default por mood)")
    args = ap.parse_args()

    tl_path, tl = find_timeline(args.viaje, Path(args.timeline) if args.timeline else None)
    if not tl:
        print(f"[ERR] sin timeline para {args.viaje}")
        sys.exit(1)

    if tl.get("ambient_track") and not args.force:
        print(f"[SKIP] timeline.ambient_track ya está: {tl['ambient_track']!r}. Usá --force.")
        sys.exit(0)

    chapters = tl.get("chapters", [])
    track, suggested_vol = infer_dominant_mood(chapters)
    vol = args.volume if args.volume is not None else suggested_vol

    if not track:
        print(f"[INFO] Chapters no matchearon ningún mood. No se asigna ambient.")
        print(f"       Mood keywords (lowercase) buscados:")
        for keys, _, _ in MOOD_MAP:
            print(f"         {keys[0]:<12} → {' · '.join(keys[1:])}")
        sys.exit(0)

    track_path = SFX_DIR / track
    if not track_path.exists():
        print(f"[WARN] Mood detectado sugiere '{track}' pero NO existe en sfx/")
        print(f"       Descargar con: python scripts/download_sfx.py ambient=<pixabay_url>")
        print(f"       (y renombrar a {track})")
        print(f"\n       O override con --timeline para asignar otro archivo manual.")
        sys.exit(2)

    print(f"=== Ambient: {track} @ vol {vol} ===\n")
    print(f"Chapters analizados: {len(chapters)}")
    print(f"Mood dominante: {track.replace('ambient_','').replace('.mp3','')}")

    if not args.write:
        print(f"\n(preview only — pasá --write para grabar in-place)")
        return

    tl["ambient_track"] = track
    tl["ambient_volume"] = vol
    tl_path.write_text(json.dumps(tl, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[OK] grabado en {tl_path.relative_to(PROJ)}")
    print(f"     ambient_track: {track}")
    print(f"     ambient_volume: {vol}")


if __name__ == "__main__":
    main()
