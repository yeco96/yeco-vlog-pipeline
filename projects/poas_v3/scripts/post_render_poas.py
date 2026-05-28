"""Post-render Poás: SRT + thumbnail + Shorts + description."""
import json, sys, io, subprocess
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from PIL import Image, ImageDraw, ImageFont

# === PATH BOILERPLATE (self-contained project) ===
from pathlib import Path as _Path
HERE = _Path(__file__).resolve().parent          # projects/<viaje>/scripts/
PROJECT_DIR = HERE.parent                        # projects/<viaje>/
WORK = PROJECT_DIR / "work"
WORK.mkdir(parents=True, exist_ok=True)
# =================================================


PROJ = Path(__file__).resolve().parent.parent
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
FONT_TITLE = PROJ / "reference" / "fonts" / "BebasNeue-Regular.ttf"
FONT_BADGE = PROJ / "reference" / "fonts" / "Anton-Regular.ttf"

V2_DIR = PROJ / "projects" / "poas_v2_remotion"
VLOG = V2_DIR / "output" / "poas_v2.mp4"
OUT = V2_DIR / "output"
TR = WORK / "transcripts"


def secs_to_srt(t):
    h = int(t//3600); m = int((t%3600)//60); s = t%60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int((s%1)*1000):03d}"


def gen_srt(segments):
    print("\n=== 1. SRT ===")
    entries = []
    cursor = 0.0
    for s in segments:
        sid = s['id']
        # Parse src_name from id format "01_GX011758"
        src = sid.split("_", 1)[1] if "_" in sid else sid
        tr_path = TR / f"{src}.json"
        dur = s['duration_s']
        if not tr_path.exists():
            cursor += dur; continue
        tr = json.loads(tr_path.read_text(encoding='utf-8'))
        for seg in tr.get("segments", []):
            ss = seg.get("start", 0); se = seg.get("end", ss)
            if ss >= dur or se <= 0: continue
            ss_c = max(0, ss); se_c = min(dur, se)
            final_s = cursor + ss_c; final_e = cursor + se_c
            text = seg.get("text", "").strip()
            if text: entries.append((final_s, final_e, text))
        cursor += dur
    entries.sort(key=lambda e: e[0])
    out_srt = OUT / "poas_v2.srt"
    with open(out_srt, 'w', encoding='utf-8') as f:
        for i, (s, e, t) in enumerate(entries, 1):
            f.write(f"{i}\n{secs_to_srt(s)} --> {secs_to_srt(e)}\n{t}\n\n")
    print(f"  [DONE] {out_srt}  ({len(entries)} subs)")


def gen_thumbnail():
    print("\n=== 2. THUMBNAIL ===")
    # Frame from somewhere in middle (likely cumbre / crater)
    T = 360  # 6 min
    frame_path = OUT / "_thumb_frame.jpg"
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", str(T), "-i", str(VLOG),
                    "-vframes", "1", "-vf", "scale=1920:1080,eq=saturation=1.18:contrast=1.08",
                    str(frame_path)])
    if not frame_path.exists():
        subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                        "-ss", str(T), "-i", str(VLOG),
                        "-vframes", "1", str(frame_path)])
    if not frame_path.exists():
        print(f"  [ERR] cannot extract thumbnail"); return
    img = Image.open(frame_path).convert("RGBA")
    W, H = img.size
    overlay = Image.new("RGBA", (W, H), (0,0,0,0))
    od = ImageDraw.Draw(overlay)
    for i in range(H):
        a = int(190 * max(0, (i - H*0.45) / (H*0.55))**1.5)
        od.line([(0, i), (W, i)], fill=(0,0,0,a))
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)
    title_font = ImageFont.truetype(str(FONT_TITLE), 240)
    sub_font = ImageFont.truetype(str(FONT_BADGE), 80)
    badge_font = ImageFont.truetype(str(FONT_BADGE), 56)
    TITLE = "VOLCÁN POÁS"; SUB = "ASCENSO EN MOTO"; BADGE = "COSTA RICA"
    title_y = H - 380
    draw.text((90+6, title_y+6), TITLE, font=title_font, fill=(0,0,0,200))
    draw.text((90, title_y), TITLE, font=title_font, fill=(255,235,80))
    sub_y = title_y + 250
    draw.text((90+4, sub_y+4), SUB, font=sub_font, fill=(0,0,0,200))
    draw.text((90, sub_y), SUB, font=sub_font, fill="white")
    bw, bh = draw.textbbox((0,0), BADGE, font=badge_font)[2:]
    bx = W - bw - 80; by = 60
    draw.rectangle([bx-24, by-12, bx+bw+24, by+bh+18], fill=(220, 30, 30, 230))
    draw.text((bx, by), BADGE, font=badge_font, fill="white")
    out_thumb = OUT / "thumbnail_poas.jpg"
    img.convert("RGB").save(out_thumb, quality=92)
    print(f"  [DONE] {out_thumb}")


def gen_description(segments):
    print("\n=== 3. DESCRIPTION ===")
    chapters = [s for s in segments if s.get('chapter_title')]
    cursor = 0.0
    chap_lines = []
    for s in segments:
        if s.get('chapter_title'):
            m = int(cursor//60); sec = int(cursor%60)
            chap_lines.append(f"{m:>2}:{sec:02d}  {s['chapter_title']}")
        cursor += s['duration_s']
    parts = [
        "Ascenso al Volcán Poás en moto — 2022.",
        "Subida por la carretera del parque nacional Poás, vistas, cráter activo y bajada.",
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "📌 CAPÍTULOS",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
    ] + chap_lines + [
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "🏍️ EQUIPO",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "• Moto: Honda CRF",
        "• Cámara: GoPro Hero (1080p30)",
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "🗺️ RUTA",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "Subida al Parque Nacional Volcán Poás · Costa Rica",
        "",
        "🎵 Música: Pixabay royalty-free",
        "",
        "#motoaventura #costarica #volcanopoas #poas #vlogmoto #adventureride",
    ]
    out_desc = OUT / "poas_v2_description.txt"
    out_desc.write_text("\n".join(parts), encoding='utf-8')
    print(f"  [DONE] {out_desc}")


def gen_shorts():
    print("\n=== 4. SHORTS ===")
    horiz = OUT / "poas_v2_SHORT_landscape.mp4"
    vert = OUT / "poas_v2_SHORTS.mp4"
    # 75s from middle of video where likely the cumbre is
    SHORT_START = 360; SHORT_DUR = 75
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", str(SHORT_START), "-t", str(SHORT_DUR), "-i", str(VLOG),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "22",
                    "-c:a", "aac", "-b:a", "192k", str(horiz)])
    vf = ("[0:v]split=2[bg][fg];"
          "[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:1[bgb];"
          "[fg]scale=1080:-1[fgs];"
          "[bgb][fgs]overlay=(W-w)/2:(H-h)/2")
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(horiz), "-filter_complex", vf,
                    "-c:v", "libx264", "-preset", "medium", "-crf", "26",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                    str(vert)])
    print(f"  [DONE] {vert}")


def main():
    if not VLOG.exists():
        print(f"ERROR: {VLOG} no existe")
        return
    # Parse segments.ts to get the timeline
    seg_ts = (V2_DIR / "src" / "segments.ts").read_text(encoding='utf-8')
    # naive parsing: each { id: ... , duration_s: ... }
    import re

    segments = []
    pattern = re.compile(r"\{\s*id:\s*'([^']+)',\s*duration_s:\s*(\d+)(?:,\s*chapter_title:\s*'([^']+)')?")
    for m in pattern.finditer(seg_ts):
        s = {"id": m.group(1), "duration_s": int(m.group(2))}
        if m.group(3): s["chapter_title"] = m.group(3)
        segments.append(s)
    print(f"Parsed {len(segments)} segments from segments.ts")
    gen_srt(segments)
    gen_thumbnail()
    gen_description(segments)
    gen_shorts()
    print("\n=== POAS POST-RENDER DONE ===")
    for f in sorted(OUT.iterdir()):
        sz = f.stat().st_size/1024/1024 if f.is_file() else 0
        print(f"  {f.name} ({sz:.1f} MB)")


if __name__ == "__main__":
    main()