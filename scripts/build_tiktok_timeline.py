r"""Construye `timeline_tiktok.json` optimizado para TikTok.

Por qué TikTok ≠ Reels/Shorts: hook visual en 0.3-0.8s (más agresivo
que cualquiera). Sweet spot 15-30s. Trending sound es el factor #1 de
algoritmo — el script NO lo puede asignar (no hay API pública), pero
deja placeholder + recomienda buscar manualmente.

Lógica:
  1. Mismo top-N adrenaline que Reels
  2. Cortes MÁS cortos (1.0-1.5s c/u) para sensación frenética
  3. Primer cut: 1.5s con title hook + speed bump (1.2x — TikTok premia
     velocidad)
  4. SIN música default — placeholder `music_trending_TBD.mp3` para
     que el humano descargue del trending oficial del día
  5. SIN chapters
  6. Captions/subtítulos sugeridos por clip (extrae transcript)

Render: `render_v3.py timeline_tiktok.json --target=shorts`
        + `auto_reframe_shorts.py` para 9:16
        + reemplazar music_tracks[0] por trending real ANTES de render

Uso:
  python scripts/build_tiktok_timeline.py <viaje>
  python scripts/build_tiktok_timeline.py <viaje> --target-duration 22 --write
"""
import sys, io, json, argparse
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    yaml = None

PROJ = Path(__file__).resolve().parent.parent

DEFAULT_CUTS = 12   # más cortes que Reels
DEFAULT_TARGET_S = 22
MAX_PER_CLIP = 2
MIN_GAP_SAME_CLIP_S = 4.0


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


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
    ap.add_argument("--target-duration", type=int, default=DEFAULT_TARGET_S)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    adr = load_json(pdir / "work" / "adrenaline.json") or {}
    top = adr.get("top_segments", [])
    if not top:
        print(f"[ERR] sin adrenaline.json")
        sys.exit(1)

    ann_path = pdir / "clip_annotation.yaml"
    ann = yaml.safe_load(ann_path.read_text(encoding="utf-8")) if (yaml and ann_path.exists()) else {}
    ann = ann or {}
    blacklist = set(((ann.get("privacidad") or {}).get("no_mostrar_clips") or []))
    viaje_title = ((ann.get("meta") or {}).get("viaje") or args.viaje).upper()

    picked = pick_top(top, args.cuts, blacklist)
    if not picked:
        print(f"[ERR] sin segments")
        sys.exit(2)

    clips = []
    for i, seg in enumerate(picked):
        is_first = (i == 0)
        dur = 1.5 if is_first else 1.2
        clip = {
            "src": seg["clip"],
            "in": float(seg["start_s"]),
            "out": float(seg["start_s"] + dur),
            "speed": 1.2 if is_first else 1.0,
            "act": "tiktok_cut",
            "mute_audio": is_first,
        }
        if is_first:
            clip["pull_quote"] = viaje_title[:25]
            clip["quote_start"] = 0.1
            clip["quote_end"] = 1.3
        clips.append(clip)

    total_dur = sum((c["out"] - c["in"]) / c.get("speed", 1.0) for c in clips)

    tl = {
        "version": 3,
        "title": f"{viaje_title} TIKTOK",
        "duration_target_s": int(total_dur),
        "music_tracks": ["music_trending_TBD.mp3"],   # placeholder
        "music_default_volume": 0.50,
        "clips": clips,
        "chapters": [{"start": 0, "end": round(total_dur, 2), "title": "TikTok"}],
        "output": f"vlog_tiktok_{args.viaje}.mp4",
        "_notes": [
            "ANTES de render: reemplazar music_tracks[0] con trending real del día",
            "Buscar en TikTok > Discover > Trending Sounds",
            "Bajar con: yt-dlp -x --audio-format mp3 <url> -o music/trending_<fecha>.mp3"
        ],
    }

    print(f"=== TikTok timeline ({len(clips)} cuts, {total_dur:.1f}s) ===\n")
    for i, c in enumerate(clips):
        marker = "🎬" if i == 0 else "  "
        print(f"  {marker}  #{i+1}  {c['src']:<16}  {c['in']:>4.0f}-{c['out']:<4.0f}s  speed={c['speed']:<4}")
    print()
    print(f"⚠️ music_tracks[0]='music_trending_TBD.mp3' — REEMPLAZAR antes de render")
    print(f"   Buscar trending sound en TikTok Discover y descargar con yt-dlp")
    print()
    print(f"→ Después: python scripts/render_v3.py {tl['output']} --target=shorts")
    print(f"           python scripts/auto_reframe_shorts.py projects/{args.viaje}/output/{tl['output']}")

    if args.write:
        out_path = pdir / "work" / f"timeline_tiktok_{args.viaje}.json"
        out_path.write_text(json.dumps(tl, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\n[OK] {out_path.relative_to(PROJ)}")


if __name__ == "__main__":
    main()
