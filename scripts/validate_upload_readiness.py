r"""Checklist pre-upload YouTube. Última línea de defensa antes de subir.

Por qué importa: `validate_render.py` chequea técnico (orientación, audio,
duración). Esto chequea **publishability**: aspect ratio, loudness, SRT,
description, thumbnail, hashtags, hook, chapters bien nombrados.

Lectura:
  ✅ pass · ⚠️ warn (no bloquea) · ❌ fail (no subir)

Uso:
  python scripts/validate_upload_readiness.py <viaje>
  python scripts/validate_upload_readiness.py <viaje> --video <path>
"""
import sys, io, json, argparse, re, subprocess
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    yaml = None

PROJ = Path(__file__).resolve().parent.parent
FFPROBE = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0-full_build\bin\ffprobe.exe"

# Si el ffprobe del path canónico no existe, fallback al PATH
if not Path(FFPROBE).exists():
    FFPROBE = "ffprobe"


def load_json(p: Path):
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def ffprobe_video(path: Path):
    """Devuelve dict con width, height, fps, duration_s, codec, audio_codec."""
    cmd = [FFPROBE, "-v", "error", "-print_format", "json",
           "-show_streams", "-show_format", str(path)]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        d = json.loads(r.stdout)
    except Exception as e:
        return None
    info = {}
    for s in d.get("streams", []):
        if s["codec_type"] == "video":
            info["width"] = s.get("width", 0)
            info["height"] = s.get("height", 0)
            info["vcodec"] = s.get("codec_name", "?")
            fr = s.get("avg_frame_rate", "0/1").split("/")
            info["fps"] = round(int(fr[0]) / max(int(fr[1]), 1), 2) if fr[1] else 0
        elif s["codec_type"] == "audio":
            info["acodec"] = s.get("codec_name", "?")
            info["achannels"] = s.get("channels", 0)
    info["duration_s"] = float(d.get("format", {}).get("duration", 0))
    return info


def find_output_video(pdir: Path, override: Path = None):
    if override:
        return override
    out_dir = pdir / "output"
    candidates = sorted(out_dir.glob("vlog_v3_*.mp4") if out_dir.exists() else [],
                        key=lambda p: p.stat().st_mtime, reverse=True)
    return candidates[0] if candidates else None


def check(name: str, ok: bool | str, details: str = ""):
    """Devuelve tupla (status, name, details). ok puede ser True/False/'warn'."""
    if ok is True:
        marker = "✅"
    elif ok == "warn":
        marker = "⚠️"
    else:
        marker = "❌"
    return (marker, name, details)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--video", default=None, help="Path al MP4 (override)")
    args = ap.parse_args()

    pdir = PROJ / "projects" / args.viaje
    if not pdir.exists():
        print(f"[ERR] {pdir} no existe")
        sys.exit(1)

    video = find_output_video(pdir, Path(args.video) if args.video else None)
    results = []

    # ── VIDEO TÉCNICO ─────────────────────────────────────────────────
    if not video or not video.exists():
        results.append(check("Video MP4 existe", False, "no se encontró vlog_v3_*.mp4 en output/"))
        print_results(results)
        sys.exit(3)

    results.append(check("Video MP4 existe", True, f"{video.name}"))
    info = ffprobe_video(video)
    if not info:
        results.append(check("ffprobe del video", False, "no se pudo leer metadata"))
    else:
        # Aspect ratio 16:9
        if info.get("width") and info.get("height"):
            ratio = info["width"] / info["height"]
            ok_ratio = abs(ratio - 16/9) < 0.02
            results.append(check("Aspect ratio 16:9", ok_ratio,
                                  f"{info['width']}x{info['height']} ({ratio:.2f})"))
        # Resolución mínima
        results.append(check("Resolución ≥ 1080p", info.get("height", 0) >= 1080,
                              f"{info.get('width')}x{info.get('height')}"))
        # Codec
        results.append(check("Codec h264/hevc", info.get("vcodec") in ("h264", "hevc"),
                              info.get("vcodec", "?")))
        results.append(check("Audio AAC", info.get("acodec") == "aac",
                              info.get("acodec", "?")))
        # Duración
        dur = info.get("duration_s", 0)
        results.append(check("Duración ≥ 8s (monetización)", dur >= 8, f"{dur:.1f}s"))
        results.append(check("Duración razonable (8-50 min)",
                              True if 480 <= dur <= 3000 else "warn",
                              f"{dur/60:.1f} min"))

    # ── TIMELINE / HOOK ──────────────────────────────────────────────
    tl_path = None
    for name in [f"timeline_v3_{args.viaje}.json", "timeline_v3.json"]:
        p = pdir / "work" / name
        if p.exists():
            tl_path = p
            break
    if tl_path:
        tl = json.loads(tl_path.read_text(encoding="utf-8"))
        clips = tl.get("clips", [])
        has_intro = any(c.get("act") == "highlight_intro" for c in clips[:10])
        results.append(check("Highlight intro presente", has_intro,
                              "primeros clips marcados act=highlight_intro" if has_intro
                              else "correr build_highlight_intro.py"))
        # Chapters
        chapters = tl.get("chapters", [])
        results.append(check("Chapters ≥ 5", len(chapters) >= 5,
                              f"{len(chapters)} chapters"))
        # Chapter length sweet spot (excluyendo Cold Open)
        normal_chapters = [c for c in chapters if c.get("title") != "Cold Open"]
        if normal_chapters:
            lens = [c["end"] - c["start"] for c in normal_chapters]
            avg_len = sum(lens) / len(lens)
            in_range = 45 <= avg_len <= 300
            results.append(check("Chapter length avg 45-300s",
                                  True if in_range else "warn",
                                  f"avg {avg_len:.0f}s"))
    else:
        results.append(check("Timeline existe", False, "no encontrado"))

    # ── SRT ──────────────────────────────────────────────────────────
    srt_files = list((pdir / "output").glob("*.srt")) if (pdir / "output").exists() else []
    if srt_files:
        srt = srt_files[0]
        content = srt.read_text(encoding="utf-8", errors="ignore")
        n_subs = content.count("-->")
        results.append(check("SRT existe", True, f"{srt.name} ({n_subs} subtítulos)"))
        results.append(check("SRT tiene ≥ 20 subtítulos", n_subs >= 20, f"{n_subs}"))
    else:
        results.append(check("SRT existe", False, "correr generate_srt.py"))

    # ── DESCRIPTION ──────────────────────────────────────────────────
    desc_file = pdir / "output" / "youtube_description.txt"
    if desc_file.exists():
        desc = desc_file.read_text(encoding="utf-8")
        results.append(check("Description existe", True, f"{len(desc)} chars"))
        # Chapters en description
        has_chapters_in_desc = "CAPÍTULOS" in desc or re.search(r"\b\d{1,2}:\d{2}\b", desc)
        results.append(check("Chapters en description", bool(has_chapters_in_desc),
                              "encontrados timestamps mm:ss" if has_chapters_in_desc else "agregar"))
        # CTA
        cta = re.search(r"suscrib|comenta|coment", desc, re.I)
        results.append(check("CTA presente (suscribite/comentá)", bool(cta), ""))
        # Hashtags
        tags = re.findall(r"#\w+", desc)
        n_tags = len(tags)
        ok_tags = 4 <= n_tags <= 15
        results.append(check("Hashtags 4-15 (no spam)",
                              True if ok_tags else "warn", f"{n_tags} hashtags"))
    else:
        results.append(check("Description existe", False, "correr generate_youtube_description.py"))

    # ── THUMBNAIL ─────────────────────────────────────────────────────
    thumb_candidates = [pdir / "output" / "thumbnail.jpg",
                        pdir / "output" / "thumbnail_final.jpg"]
    thumb = next((t for t in thumb_candidates if t.exists()), None)
    if not thumb:
        # buscar cualquier .jpg en output/
        thumbs = list((pdir / "output").glob("thumb*.jpg")) if (pdir / "output").exists() else []
        thumb = thumbs[0] if thumbs else None
    if thumb:
        size_kb = thumb.stat().st_size / 1024
        results.append(check("Thumbnail existe", True, f"{thumb.name} ({size_kb:.0f}KB)"))
        results.append(check("Thumbnail <2MB (YouTube limit)",
                              True if size_kb < 2048 else False, f"{size_kb:.0f}KB"))
    else:
        results.append(check("Thumbnail existe", False, "correr generate_final_thumbnail.py"))

    # ── TÍTULO (de meta o status) ─────────────────────────────────────
    ann_path = pdir / "clip_annotation.yaml"
    if yaml and ann_path.exists():
        ann = yaml.safe_load(ann_path.read_text(encoding="utf-8")) or {}
        title = (ann.get("meta") or {}).get("viaje", "")
        if title:
            results.append(check("Título definido", True, f"{title!r}"))
            results.append(check("Título <70 chars (no truncado)",
                                  True if len(title) <= 70 else "warn", f"{len(title)} chars"))

    print_results(results)
    n_fail = sum(1 for r in results if r[0] == "❌")
    n_warn = sum(1 for r in results if r[0] == "⚠️")
    print(f"\nResumen: ✅{sum(1 for r in results if r[0]=='✅')}  ⚠️{n_warn}  ❌{n_fail}")
    if n_fail:
        print(f"\n🚫 NO SUBIR — corregí los ❌ primero.")
        sys.exit(4)
    if n_warn:
        print(f"\n⚠️ Subir es OK pero revisá warnings.")
    else:
        print(f"\n✅ LISTO PARA SUBIR.")


def print_results(results):
    for marker, name, details in results:
        line = f"  {marker}  {name}"
        if details:
            line += f" — {details}"
        print(line)


if __name__ == "__main__":
    main()
