r"""Inserta un highlight-reel intro: 5-8 cortes rápidos del top adrenaline del
viaje al inicio del timeline. Patrón YouTube standard ("primeros 10-15s =
mejores momentos") — gancho de retention #1.

Por qué importa: por defecto el canal hace cold-open de 1 clip único
(estilo Sinewan). Eso pierde retention en viajes con varios picos. Este
script convierte el inicio en un montage que muestra LO MEJOR del video
completo, no solo del primer raw filmado.

Lógica:
  1. Lee `adrenaline.json` (top_segments del raw)
  2. Lee `timeline.json` (clips actuales) y `clip_annotation.yaml`
     (privacidad.no_mostrar_clips para no quemar excluidos)
  3. Selecciona top N segments por score con DIVERSIDAD:
     - max 2 segments por clip (no quemar un único clip)
     - min 5s gap entre segments del mismo clip
     - skip clips en privacidad blacklist
  4. Construye N entries:
     - Cada uno duración --cut-duration (default 1.5s)
     - act="highlight_intro" (semántico; render_v3 lo concat igual que cualquier clip)
     - mute_audio=False (queremos punch real del audio)
     - PRIMER cut: speed=0.7 + pull_quote (title del viaje) + mute_audio=True
       → opera como "title hook" sobre el primer frame épico
  5. Prepend a `clips[]` y shift chapters[] +reel_duration
  6. Insert chapter 0 {start:0, end:reel_duration, title:"Cold Open"}

⚠️ Si ya corriste music_scheduler o sfx_mapper, RE-correrlos después
(porque chapters cambian sus timestamps).

Idempotente: si encuentra act="highlight_intro" al inicio, exige --force
para re-generar (remueve los viejos primero).

Uso:
  python scripts/build_highlight_intro.py <viaje>                    # preview
  python scripts/build_highlight_intro.py <viaje> --write            # graba in-place
  python scripts/build_highlight_intro.py <viaje> --write --force    # regenera
  python scripts/build_highlight_intro.py <viaje> --cuts 8 --cut-duration 1.2
"""
import sys, io, json, argparse
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    yaml = None

PROJ = Path(__file__).resolve().parent.parent

DEFAULT_CUTS = 6
DEFAULT_CUT_DURATION = 1.5    # s por corte (1.2-2.0 sweet spot)
MIN_GAP_SAME_CLIP = 5.0       # s entre segments del mismo clip
MAX_PER_CLIP = 2              # diversidad
FIRST_CUT_SPEED = 0.7         # cinematic ramp del primer cut
FIRST_CUT_DURATION = 2.5      # primer cut un poco más largo (para que se lea el pull_quote)


def load_json(p: Path):
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def load_yaml(p: Path):
    if not p.exists() or yaml is None:
        return None
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def find_timeline(viaje: str, override: Path = None):
    if override:
        return override
    arg_path = Path(viaje)
    pdir = arg_path.resolve() if arg_path.is_dir() else (PROJ / "projects" / viaje)
    slug = pdir.name
    for name in [f"timeline_v3_{slug}.json", "timeline_v3.json"]:
        p = pdir / "work" / name
        if p.exists():
            return p
    return None


def diversify_segments(top_segments, n, blacklist):
    """Selecciona n segments rankeados con diversidad por clip."""
    selected = []
    per_clip_count = {}
    per_clip_times = {}
    for seg in sorted(top_segments, key=lambda s: -s["score"]):
        clip = seg["clip"]
        if clip in blacklist:
            continue
        # Max per clip
        if per_clip_count.get(clip, 0) >= MAX_PER_CLIP:
            continue
        # Gap mínimo con otros del mismo clip
        too_close = any(abs(seg["start_s"] - t) < MIN_GAP_SAME_CLIP
                        for t in per_clip_times.get(clip, []))
        if too_close:
            continue
        selected.append(seg)
        per_clip_count[clip] = per_clip_count.get(clip, 0) + 1
        per_clip_times.setdefault(clip, []).append(seg["start_s"])
        if len(selected) >= n:
            break
    return selected


def build_reel_clips(segments, cut_duration, viaje_title):
    """Convierte segments → list de clip dicts listos para timeline.clips[]."""
    out = []
    for i, seg in enumerate(segments):
        is_first = (i == 0)
        dur = FIRST_CUT_DURATION if is_first else cut_duration
        speed = FIRST_CUT_SPEED if is_first else 1.0
        clip = {
            "src": seg["clip"],
            "in": float(seg["start_s"]),
            "out": float(seg["start_s"] + dur),
            "speed": speed,
            "act": "highlight_intro",
            "mute_audio": is_first,  # silencio en el title hook; resto con audio crudo
            "note": f"highlight_intro auto · adr_score={seg['score']:.1f}"
                    + (f" hint={seg.get('transcript_hint','')!r}" if seg.get("transcript_hint") else ""),
        }
        if is_first and viaje_title:
            clip["pull_quote"] = viaje_title.upper()
            clip["quote_start"] = 0.3
            clip["quote_end"] = dur - 0.2
        out.append(clip)
    return out


def render_duration(clip):
    return (clip["out"] - clip["in"]) / clip.get("speed", 1.0)


def shift_chapters(chapters, delta_s):
    return [
        {**ch, "start": round(ch["start"] + delta_s, 2),
                "end": round(ch["end"] + delta_s, 2)}
        for ch in chapters
    ]


def already_has_intro(clips):
    return any(c.get("act") == "highlight_intro" for c in clips[:10])


def strip_old_intro(timeline):
    """Remueve clips highlight_intro al inicio + shift chapters back."""
    clips = timeline.get("clips", [])
    n_intro = 0
    for c in clips:
        if c.get("act") == "highlight_intro":
            n_intro += 1
        else:
            break
    if n_intro == 0:
        return timeline
    intro_clips = clips[:n_intro]
    intro_dur = sum(render_duration(c) for c in intro_clips)
    timeline["clips"] = clips[n_intro:]
    chapters = timeline.get("chapters", [])
    # Remove chapter 0 si es Cold Open auto
    if chapters and chapters[0].get("title") == "Cold Open":
        chapters = chapters[1:]
    # Shift back
    timeline["chapters"] = [
        {**ch, "start": round(ch["start"] - intro_dur, 2),
                "end": round(ch["end"] - intro_dur, 2)}
        for ch in chapters
    ]
    return timeline


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--cuts", type=int, default=DEFAULT_CUTS,
                    help=f"Cantidad de cortes (default {DEFAULT_CUTS})")
    ap.add_argument("--cut-duration", type=float, default=DEFAULT_CUT_DURATION,
                    help=f"Segundos por corte excepto el primero (default {DEFAULT_CUT_DURATION})")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--force", action="store_true", help="Regenera si ya hay highlight_intro")
    ap.add_argument("--timeline", default=None)
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    tl_path = find_timeline(args.viaje, Path(args.timeline) if args.timeline else None)
    if not tl_path:
        print(f"[ERR] No encontré timeline para {args.viaje}")
        sys.exit(1)

    timeline = load_json(tl_path)
    adr = load_json(pdir / "work" / "adrenaline.json")
    if not adr:
        print(f"[ERR] Sin adrenaline.json. Corré score_adrenaline.py primero.")
        sys.exit(2)

    if already_has_intro(timeline.get("clips", [])):
        if not args.force:
            print(f"[SKIP] Timeline ya tiene highlight_intro al inicio. Usá --force.")
            sys.exit(0)
        print(f"[INFO] --force: removiendo highlight_intro existente antes de regenerar")
        timeline = strip_old_intro(timeline)

    # Blacklist clips excluidos
    ann = load_yaml(pdir / "clip_annotation.yaml") or {}
    privacidad = (ann.get("privacidad") or {})
    blacklist = set(privacidad.get("no_mostrar_clips") or [])

    # Viaje title para el primer cut
    viaje_title = (ann.get("meta") or {}).get("viaje") or timeline.get("title") or args.viaje

    top = adr.get("top_segments", [])
    if not top:
        print(f"[ERR] adrenaline.json sin top_segments.")
        sys.exit(3)

    picked = diversify_segments(top, args.cuts, blacklist)
    if not picked:
        print(f"[ERR] No quedan segments después de aplicar blacklist/diversidad.")
        sys.exit(4)

    reel = build_reel_clips(picked, args.cut_duration, viaje_title)
    reel_duration = sum(render_duration(c) for c in reel)

    print(f"=== Highlight reel intro ({len(reel)} cuts, "
          f"{reel_duration:.1f}s total) ===\n")
    for i, c in enumerate(reel):
        marker = "🎬" if i == 0 else "  "
        print(f"  {marker} #{i+1}  {c['src']:<16} {c['in']:>4.0f}-{c['out']:<4.0f}s "
              f"speed={c['speed']:<4}  {c.get('pull_quote','')!r:>30}")

    if not args.write:
        print(f"\n(preview only — pasá --write para grabar in-place)")
        print(f"⚠️ Después de --write, RE-correr music_scheduler.py y sfx_mapper.py "
              f"porque los chapters cambian sus timestamps absolutos.")
        return

    # Prepend reel a clips
    timeline["clips"] = reel + timeline.get("clips", [])

    # Shift chapters + insert "Cold Open"
    chapters = timeline.get("chapters", [])
    shifted = shift_chapters(chapters, reel_duration)
    timeline["chapters"] = [{"start": 0.0, "end": round(reel_duration, 2),
                              "title": "Cold Open"}] + shifted

    # Invalidate cached music_schedule + sfx (force re-run)
    for stale in ("music_schedule", "sfx"):
        if stale in timeline:
            del timeline[stale]
            print(f"[INFO] Limpié timeline.{stale} (re-correr correspondiente script)")

    tl_path.write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[OK] grabado en {tl_path.relative_to(PROJ)}")
    print(f"     +{len(reel)} clips highlight_intro · +1 chapter 'Cold Open' "
          f"(0-{reel_duration:.1f}s) · chapters shifted +{reel_duration:.1f}s")
    print(f"\n→ Next: python scripts/music_scheduler.py {args.viaje} --write --force")
    print(f"        python scripts/sfx_mapper.py {args.viaje} --write --force")


if __name__ == "__main__":
    main()
