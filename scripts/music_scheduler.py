r"""Asigna `music_tracks[]` y `music_schedule[]` al timeline por chapter mood.

Por qué importa: render_v3 consume ambos campos (cross-fade entre tracks +
volumen variable), pero ninguno de los 4 viajes los puebla. Sin esto el
audio queda con un único track al volumen default → audio plano. Mapping
mood→track determinista desde `docs/MUSIC_CATALOG.md`.

Inferencia de mood por chapter title (keyword match español, case-insensitive):

  intro / salida / partida          → 01_intro_adventure        @0.22
  camino / carretera / ruta /
    lastre / asfalto / cordillera   → 04_midtempo_background    @0.30
  drama / caida / cuidado / tenso   → 07_caida_dramatic         @0.35
  llegada / reveal / vista / mar /
    cima / destino                  → 09_reveal_mar | 02_epic   @0.40
  camping / atardecer / descanso    → 11_camping_ambient        @0.20
  regreso / cierre / vuelta / final → 12_regreso_reflective     @0.25
  default (no match)                → 05_main_alive             @0.28

Reglas:
  - No repetir el mismo track 2 chapters seguidos (rotación entre candidatos).
  - music_schedule[].end es el END del chapter (segundos absolutos).
  - Crossfade 2.0s entre tracks (default de render_v3).
  - Idempotente: si timeline.music_tracks ya existe, --force para sobreescribir.

Uso:
  python scripts/music_scheduler.py <viaje>                # preview
  python scripts/music_scheduler.py <viaje> --write        # graba in-place
  python scripts/music_scheduler.py <viaje> --write --force
  python scripts/music_scheduler.py <viaje> --timeline <path>
"""
import sys, io, json, argparse
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PROJ = Path(__file__).resolve().parent.parent
MUSIC_DIR = PROJ / "music"

# Mapping mood → (candidate_tracks, volume)
# Si hay varios candidates, se rota para evitar repetir el mismo seguido.
MOOD_MAP = {
    "intro":   (["01_intro_adventure.mp3", "06_epic_adventure.mp3"],     0.22),
    "camino":  (["04_midtempo_background.mp3", "05_main_alive.mp3",
                 "03_scenic_inspiration.mp3"],                            0.30),
    "drama":   (["07_caida_dramatic.mp3"],                                0.35),
    "reveal":  (["09_reveal_mar.mp3", "02_epic_climax.mp3"],              0.40),
    "camping": (["11_camping_ambient.mp3"],                               0.20),
    "outro":   (["12_regreso_reflective.mp3", "06_epic_adventure.mp3"],   0.25),
    "default": (["05_main_alive.mp3"],                                    0.28),
}

# Keywords (lowercase) → mood. Orden importa: el primero que matchee gana.
KEYWORDS = [
    (["intro", "salida", "partida", "arranque"],                         "intro"),
    (["drama", "caida", "caída", "cuidado", "tenso", "choca", "falla"],  "drama"),
    (["llegada", "reveal", "vista", "mar", "cima", "destino", "playa",
      "catarata", "final"],                                              "reveal"),
    (["camping", "atardecer", "descanso", "noche", "fuego"],             "camping"),
    (["regreso", "cierre", "vuelta", "outro", "despedida"],              "outro"),
    (["camino", "carretera", "ruta", "lastre", "asfalto", "cordillera",
      "subida", "bajada", "trillo", "barro", "velocidad"],               "camino"),
]


def infer_mood(title: str) -> str:
    t = (title or "").lower()
    for keys, mood in KEYWORDS:
        if any(k in t for k in keys):
            return mood
    return "default"


def available(tracks):
    """Filtra a las que existen en music/. Avisa de faltantes."""
    out = []
    missing = []
    for t in tracks:
        if (MUSIC_DIR / t).exists():
            out.append(t)
        else:
            missing.append(t)
    return out, missing


def pick_track(mood: str, last_track: str) -> tuple[str, float]:
    """Elige track del mood evitando repetir el último usado."""
    candidates, volume = MOOD_MAP.get(mood, MOOD_MAP["default"])
    candidates, missing = available(candidates)
    if not candidates:
        # Fallback a default
        candidates, _ = available(MOOD_MAP["default"][0])
        volume = MOOD_MAP["default"][1]
    if not candidates:
        return None, volume
    # Evitar repetir last_track si hay más opciones
    if last_track in candidates and len(candidates) > 1:
        candidates = [c for c in candidates if c != last_track]
    return candidates[0], volume


def build_schedule(chapters: list) -> tuple[list, list]:
    """Devuelve (tracks_unique_ordered, schedule_entries).

    Nota: render_v3 concatena music_tracks[] en orden con crossfade. Los
    duplicados harían que el mismo track suene 2 veces seguidas. Dedupeamos
    preservando orden de primera aparición. El volumen sí varía por chapter
    via music_schedule[].
    """
    tracks_seen = []
    schedule = []
    last_track = None
    for ch in chapters:
        mood = infer_mood(ch.get("title", ""))
        track, vol = pick_track(mood, last_track)
        if not track:
            continue
        if track not in tracks_seen:
            tracks_seen.append(track)
        schedule.append({
            "end": round(ch.get("end", 0), 2),
            "volume": vol,
            "_track": track,
            "_mood": mood,
            "_chapter": ch.get("title", ""),
        })
        last_track = track
    return tracks_seen, schedule


def load_timeline(viaje: str, override: Path = None) -> tuple[Path, dict]:
    if override:
        p = override
    else:
        arg_path = Path(viaje)
        pdir = arg_path.resolve() if arg_path.is_dir() else (PROJ / "projects" / viaje)
        slug = pdir.name
        candidates = [
            pdir / "work" / f"timeline_v3_{slug}.json",
            pdir / "work" / "timeline_v3.json",
        ]
        p = next((c for c in candidates if c.exists()), None)
    if not p or not p.exists():
        print(f"[ERR] No encontré timeline para {viaje}")
        sys.exit(1)
    return p, json.loads(p.read_text(encoding="utf-8"))


def print_preview(tracks, schedule, missing):
    print(f"=== {len(tracks)} tracks únicos en {len(schedule)} chapters ===\n")
    for s in schedule:
        print(f"  end={s['end']:>7.2f}s  vol={s['volume']:.2f}  "
              f"mood={s['_mood']:<8}  track={s['_track']:<28}  # {s['_chapter']}")
    print()
    print(f"Tracks (orden): {tracks}")
    if missing:
        print(f"\n[WARN] tracks del catálogo no encontrados en music/: {missing}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--timeline", default=None)
    args = ap.parse_args()

    tl_path, timeline = load_timeline(args.viaje,
                                       Path(args.timeline) if args.timeline else None)
    print(f"Timeline: {tl_path.relative_to(PROJ)}")

    if timeline.get("music_tracks") and not args.force:
        print(f"[SKIP] timeline.music_tracks ya tiene {len(timeline['music_tracks'])} "
              f"tracks. Usa --force.")
        sys.exit(0)

    chapters = timeline.get("chapters", [])
    if not chapters:
        print("[ERR] timeline sin chapters[]. Correr clip_annotation_to_timeline primero.")
        sys.exit(2)

    tracks, schedule = build_schedule(chapters)

    # Detectar faltantes globales
    all_used = set(s["_track"] for s in schedule)
    missing_global = [t for t in all_used if not (MUSIC_DIR / t).exists()]

    print_preview(tracks, schedule, missing_global)

    if not args.write:
        print("\n(preview only — pasá --write para grabar in-place)")
        return

    # Strip campos internos antes de grabar
    clean_schedule = [{k: v for k, v in s.items() if not k.startswith("_")} for s in schedule]
    timeline["music_tracks"] = tracks
    timeline["music_schedule"] = clean_schedule
    timeline.setdefault("music_crossfade_seconds", 2.0)
    timeline.setdefault("music_default_volume", 0.28)

    tl_path.write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[OK] grabado en {tl_path.relative_to(PROJ)}")
    print(f"     music_tracks: {len(tracks)} | music_schedule: {len(clean_schedule)}")


if __name__ == "__main__":
    main()
