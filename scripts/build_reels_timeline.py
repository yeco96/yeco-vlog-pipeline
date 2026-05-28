r"""Construye `timeline_reels.json` optimizado para Instagram Reels.

Por qué Reels ≠ Shorts: Reels tienen hook más agresivo (0.5-1s decide
si se queda), duración sweet spot 30-60s, prefieren música con vocal
hook fuerte. Convención mostrar texto grande en pantalla.

Lógica:
  1. Lee timeline_v3 + adrenaline + face_frames (opcional)
  2. Selecciona los N momentos más adrenalínicos (default 8)
     priorizando los que tengan cara o pull_quote
  3. Concat con duración corta (1.5-2s c/u) → ~12-16s base
  4. Si target 30s, repite los top 3 hacia el final como "climax repeat"
  5. Output timeline en formato compatible con render_v3 (vertical 9:16
     se hace con auto_reframe_shorts.py post)
  6. Sin chapters · pull_quote en primer y último clip

Render: usar `render_v3.py timeline_reels.json --target=shorts`
y después `auto_reframe_shorts.py` para 9:16.

Uso:
  python scripts/build_reels_timeline.py <viaje>
  python scripts/build_reels_timeline.py <viaje> --target-duration 45
  python scripts/build_reels_timeline.py <viaje> --cuts 10 --write
"""
import sys, io, json, argparse
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    yaml = None

PROJ = Path(__file__).resolve().parent.parent

DEFAULT_CUTS = 8
DEFAULT_TARGET_S = 35
MAX_PER_CLIP = 2
MIN_GAP_SAME_CLIP_S = 5.0


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def find_timeline(viaje: str):
    arg_path = Path(viaje)
    pdir = arg_path.resolve() if arg_path.is_dir() else (PROJ / "projects" / viaje)
    slug = pdir.name
    for name in [f"timeline_v3_{slug}.json", "timeline_v3.json"]:
        p = pdir / "work" / name
        if p.exists():
            return load_json(p)
    return None


def pick_top(top_segments, n, blacklist):
    selected = []
    per_clip_count = {}
    per_clip_times = {}
    for seg in sorted(top_segments, key=lambda s: -s["score"]):
        clip = seg["clip"]
        if clip in blacklist:
            continue
        if per_clip_count.get(clip, 0) >= MAX_PER_CLIP:
            continue
        if any(abs(seg["start_s"] - t) < MIN_GAP_SAME_CLIP_S
               for t in per_clip_times.get(clip, [])):
            continue
        selected.append(seg)
        per_clip_count[clip] = per_clip_count.get(clip, 0) + 1
        per_clip_times.setdefault(clip, []).append(seg["start_s"])
        if len(selected) >= n:
            break
    return selected


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--cuts", type=int, default=DEFAULT_CUTS)
    ap.add_argument("--target-duration", type=int, default=DEFAULT_TARGET_S,
                    help="Duración objetivo en segundos (15-90)")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    if not pdir.exists():
        print(f"[ERR] {pdir} no existe")
        sys.exit(1)

    adr = load_json(pdir / "work" / "adrenaline.json") or {}
    top = adr.get("top_segments", [])
    if not top:
        print(f"[ERR] sin adrenaline.json. Corré score_adrenaline.py primero.")
        sys.exit(2)

    ann_path = pdir / "clip_annotation.yaml"
    ann = yaml.safe_load(ann_path.read_text(encoding="utf-8")) if (yaml and ann_path.exists()) else {}
    ann = ann or {}
    blacklist = set(((ann.get("privacidad") or {}).get("no_mostrar_clips") or []))
    viaje_title = ((ann.get("meta") or {}).get("viaje") or args.viaje).upper()

    picked = pick_top(top, args.cuts, blacklist)
    if not picked:
        print(f"[ERR] sin segments después de blacklist")
        sys.exit(3)

    # Cada cut 1.5-2s · primer cut con title overlay
    # Si target_duration > base_duration, repetir top 3 al final
    cut_dur = 1.8
    clips = []
    for i, seg in enumerate(picked):
        is_first = (i == 0)
        is_last = (i == len(picked) - 1)
        clip = {
            "src": seg["clip"],
            "in": float(seg["start_s"]),
            "out": float(seg["start_s"] + (2.5 if is_first else cut_dur)),
            "speed": 0.85 if is_first else 1.0,
            "act": "reels_cut",
            "mute_audio": is_first,
        }
        if is_first:
            clip["pull_quote"] = viaje_title
            clip["quote_start"] = 0.3
            clip["quote_end"] = 2.2
        if is_last and seg.get("transcript_hint"):
            clip["pull_quote"] = (seg["transcript_hint"] or "PURA VIDA").upper()[:30]
            clip["quote_start"] = 0.2
            clip["quote_end"] = cut_dur - 0.2
        clips.append(clip)

    base_dur = sum((c["out"] - c["in"]) / c.get("speed", 1.0) for c in clips)
    if args.target_duration > base_dur + 5:
        # Repetir top 3 + tag de climax
        for seg in picked[:3]:
            clips.append({
                "src": seg["clip"],
                "in": float(seg["start_s"]),
                "out": float(seg["start_s"] + 1.5),
                "speed": 1.0,
                "act": "reels_climax_repeat",
            })

    total_dur = sum((c["out"] - c["in"]) / c.get("speed", 1.0) for c in clips)

    tl_reels = {
        "version": 3,
        "title": f"{viaje_title} REELS",
        "duration_target_s": int(total_dur),
        "music_tracks": ["02_epic_climax.mp3"],   # default: epic punch
        "music_default_volume": 0.45,
        "clips": clips,
        "chapters": [{"start": 0, "end": round(total_dur, 2), "title": "Reels"}],
        "output": f"vlog_reels_{args.viaje}.mp4",
    }

    print(f"=== Reels timeline ({len(clips)} cuts, {total_dur:.1f}s) ===\n")
    for i, c in enumerate(clips):
        marker = "🎬" if i == 0 else ("⏪" if c.get("act") == "reels_climax_repeat" else "  ")
        print(f"  {marker}  #{i+1}  {c['src']:<16}  {c['in']:>4.0f}-{c['out']:<4.0f}s  speed={c['speed']:<4}  {c.get('pull_quote','')!r:>20}")
    print(f"\n→ Render: python scripts/render_v3.py {tl_reels['output']} --target=shorts")
    print(f"  Vertical 9:16: python scripts/auto_reframe_shorts.py projects/{args.viaje}/output/{tl_reels['output']}")

    if args.write:
        out_path = pdir / "work" / f"timeline_reels_{args.viaje}.json"
        out_path.write_text(json.dumps(tl_reels, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\n[OK] {out_path.relative_to(PROJ)}")


if __name__ == "__main__":
    main()
