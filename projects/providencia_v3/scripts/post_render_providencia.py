"""Post-render: SRT + thumbnail + YouTube description + Shorts vertical para Providencia.

Asume:
- output/vlog_v3_Providencia.mp4 ya existe
- work/timeline_v3.json existe
- work/transcripts/ tiene los 54 transcripts Providencia
"""
import json, os, sys, io, subprocess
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



PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
LUT_PATH = PROJ / "reference" / "luts" / "yecoCR_Orange_and_teal.cube"
FONT_TITLE = PROJ / "reference" / "fonts" / "BebasNeue-Regular.ttf"
FONT_BADGE = PROJ / "reference" / "fonts" / "Anton-Regular.ttf"
OUT  = PROJ / "output"
VLOG = OUT / "vlog_v3_Providencia.mp4"

with open(WORK/"timeline_v3.json", encoding='utf-8') as f:
    TIMELINE = json.load(f)

# ================================================================
# 1. SRT
# ================================================================
def secs_to_srt(t):
    h = int(t//3600); m = int((t%3600)//60); s = t%60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int((s%1)*1000):03d}"

def gen_srt():
    print("\n=== 1. GENERATE SRT ===")
    TR = WORK / "transcripts"
    out_srt = OUT / "vlog_v3_Providencia.srt"
    entries = []
    cursor = 0.0  # tiempo en el video final
    for clip in TIMELINE["clips"]:
        in_s = clip["in"]; out_s = clip["out"]
        speed = clip.get("speed", 1.0)
        dur_out = (out_s - in_s) / speed
        # ¿clip mute?
        if clip.get("mute_audio"):
            cursor += dur_out
            continue
        tr_path = TR / clip["src"].replace(".MP4", ".json")
        if not tr_path.exists():
            cursor += dur_out
            continue
        tr = json.loads(tr_path.read_text(encoding='utf-8'))
        for seg in tr.get("segments", []):
            ss = seg.get("start", 0); se = seg.get("end", ss)
            if se <= in_s or ss >= out_s: continue
            ss_clip = max(ss, in_s) - in_s
            se_clip = min(se, out_s) - in_s
            # adjust for speed
            final_s = cursor + ss_clip / speed
            final_e = cursor + se_clip / speed
            text = seg.get("text", "").strip()
            if not text: continue
            entries.append((final_s, final_e, text))
        cursor += dur_out
    entries.sort(key=lambda e: e[0])
    with open(out_srt, 'w', encoding='utf-8') as f:
        for i, (s, e, t) in enumerate(entries, 1):
            f.write(f"{i}\n{secs_to_srt(s)} --> {secs_to_srt(e)}\n{t}\n\n")
    print(f"  [DONE] {out_srt}  ({len(entries)} subtitulos)")
    return out_srt


# ================================================================
# 2. THUMBNAIL
# ================================================================
def gen_thumbnail():
    print("\n=== 2. GENERATE THUMBNAIL ===")
    # Best frame: GX013969 frame con vista, o GX013968 mirador
    # Necesitamos algo visualmente impactante con espacio para texto
    SRC = "GX013962.MP4"  # group at mirador with valley view
    T = 264               # 4:24 — grupo + vista
    TITLE = "PROVIDENCIA"
    SUB = "DE DOTA · COSTA RICA"
    BADGE = "COSTA RICA"

    with open(WORK/"rotation.json", encoding='utf-8') as f:
        ROT = json.load(f)
    rot_filter = "transpose=2,transpose=2," if ROT.get(SRC, 0) == -180 else ""

    frame_path = WORK / "thumb_providencia_frame.jpg"
    lut_esc = str(LUT_PATH).replace("\\","/").replace(":","\\:")
    vf = f"{rot_filter}scale=1920:1080,lut3d='{lut_esc}',eq=saturation=1.15:contrast=1.1"
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-noautorotate", "-ss", str(T), "-i", str(PROJ/"raw"/SRC),
                    "-vframes", "1", "-vf", vf, str(frame_path)], check=True)

    img = Image.open(frame_path).convert("RGBA")
    # Gradient overlay bottom-left para legibilidad
    W, H = img.size
    overlay = Image.new("RGBA", (W, H), (0,0,0,0))
    od = ImageDraw.Draw(overlay)
    for i in range(H):
        a = int(180 * max(0, (i - H*0.45) / (H*0.55))**1.5)
        od.line([(0, i), (W, i)], fill=(0,0,0,a))
    img = Image.alpha_composite(img, overlay)

    draw = ImageDraw.Draw(img)
    title_font = ImageFont.truetype(str(FONT_TITLE), 220)
    sub_font = ImageFont.truetype(str(FONT_BADGE), 78)
    badge_font = ImageFont.truetype(str(FONT_BADGE), 56)

    # Title (huge bottom-left)
    title_y = H - 360
    draw.text((90+6, title_y+6), TITLE, font=title_font, fill=(0,0,0,200))  # shadow
    draw.text((90, title_y), TITLE, font=title_font, fill=(255,235,80))     # yellow

    # Subtitle
    sub_y = title_y + 230
    draw.text((90+4, sub_y+4), SUB, font=sub_font, fill=(0,0,0,200))
    draw.text((90, sub_y), SUB, font=sub_font, fill="white")

    # Badge top-right
    bw, bh = draw.textbbox((0,0), BADGE, font=badge_font)[2:]
    bx = W - bw - 80; by = 60
    draw.rectangle([bx-24, by-12, bx+bw+24, by+bh+18], fill=(220, 30, 30, 230))
    draw.text((bx, by), BADGE, font=badge_font, fill="white")

    out_thumb = OUT / "thumbnail_providencia.jpg"
    img.convert("RGB").save(out_thumb, quality=92)
    print(f"  [DONE] {out_thumb}")
    return out_thumb


# ================================================================
# 3. YOUTUBE DESCRIPTION
# ================================================================
def gen_youtube_description():
    print("\n=== 3. YOUTUBE DESCRIPTION ===")
    parts = []
    parts += [
        "Subida a Providencia de Dota — un viajacito recreativo de Dota,",
        "un padrón con 100 metros de barranco, y un \"cuidado choca\" que no",
        "termina de salir de la cabeza. Grupo de motoaventureros con jeep de apoyo.",
        "",
        "Zona 7 y 27, Copey de Dota, San José. 5+ riders + 1 jeep + 1 ATV.",
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "📌 CAPÍTULOS",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
    ]
    for ch in TIMELINE["chapters"]:
        m = int(ch["start"]//60); s = int(ch["start"]%60)
        parts.append(f"{m:>2}:{s:02d}  {ch['title']}")
    parts += [
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "🏍️ EQUIPO",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "• Motos: Honda CRF250L + CRF230 (grupo)",
        "• Cámara: GoPro Hero (1080p30 / chin mount)",
        "• Apoyo: Jeep + ATV",
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "🗺️ RUTA",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "Copey de Dota → La Zorti → Trail técnico → Cabaña a 100m de barranco → Descenso por neblina",
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "🎵 MÚSICA (Pixabay royalty-free)",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "Pistas curadas para cada momento del viaje. Atribuciones en Pixabay.com.",
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "#motoaventura #costarica #offroad #overland #hondacrf #puravida",
        "#dota #copeydedota #providenciadedota #vlogmoto #adventureride",
    ]
    out_desc = OUT / "vlog_v3_Providencia_description.txt"
    out_desc.write_text("\n".join(parts), encoding='utf-8')
    print(f"  [DONE] {out_desc}")
    return out_desc


# ================================================================
# 4. SHORTS VERTICAL (60-90s)
# ================================================================
def gen_shorts():
    """Selecciona los momentos mas potentes (climax + 1-2 quotes epicas) y los convierte a 9:16."""
    print("\n=== 4. SHORTS VERTICAL ===")
    # Mini-timeline para el short
    short_clips = [
        # Cold-open style: blur cold open
        {"src": "GX013973.MP4", "in": 25, "out": 38, "rotate180": True, "speed": 0.55, "mute_audio": True,
         "pull_quote": "PROVIDENCIA", "quote_start": 1.0, "quote_end": 12.0},
        # Quick context
        {"src": "GX013941.MP4", "in": 0, "out": 12, "rotate180": True, "speed": 1.0,
         "pull_quote": "ZONA 7 Y 27", "quote_start": 1.0, "quote_end": 8.0},
        # Vamos al cielo
        {"src": "GX013969.MP4", "in": 58, "out": 75, "rotate180": True, "speed": 1.0,
         "pull_quote": "VAMOS AL CIELO", "quote_start": 3.0, "quote_end": 13.0},
        # Climax cuidado choca (short version)
        {"src": "GX013962.MP4", "in": 558, "out": 580, "rotate180": True, "speed": 1.0,
         "pull_quote": "CUIDADO CHOCA", "quote_start": 4.0, "quote_end": 16.0},
        # Alivio
        {"src": "GX013962.MP4", "in": 600, "out": 612, "rotate180": True, "speed": 1.0,
         "pull_quote": "NO SE JODE", "quote_start": 2.0, "quote_end": 9.0},
    ]
    short_timeline = {
        "version": 3, "title": "Providencia SHORT",
        "duration_target_s": 90,
        "music_tracks": ["02_epic_climax.mp3"],
        "chapters": [],
        "clips": short_clips,
        "output": "vlog_v3_Providencia_SHORT_landscape.mp4",
    }
    short_tl = WORK / "timeline_short_providencia.json"
    short_tl.write_text(json.dumps(short_timeline, ensure_ascii=False, indent=2), encoding='utf-8')

    # Renderizar horizontal primero usando render_v3.py
    print("  rendering horizontal short...")
    r = subprocess.run([sys.executable, str(PROJ/"seed"/"scripts"/"render_v3.py"), str(short_tl)],
                       capture_output=True, text=True)
    horiz = OUT / "vlog_v3_Providencia_SHORT_landscape.mp4"
    if not horiz.exists():
        print(f"  [ERR] short horizontal no se creó. stderr:\n{r.stderr[-500:]}")
        return None
    print(f"  [OK] horizontal short: {horiz} ({horiz.stat().st_size/1024/1024:.1f} MB)")

    # Convertir a 9:16 con blur background
    print("  convirtiendo a 9:16 vertical...")
    vert = OUT / "vlog_v3_Providencia_SHORTS.mp4"
    vf = ("[0:v]split=2[bg][fg];"
          "[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:1[bgb];"
          "[fg]scale=1080:-1[fgs];"
          "[bgb][fgs]overlay=(W-w)/2:(H-h)/2")
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(horiz),
                    "-filter_complex", vf,
                    "-c:v", "libx264", "-preset", "medium", "-crf", "26",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                    str(vert)])
    print(f"  [DONE] {vert} ({vert.stat().st_size/1024/1024:.1f} MB)")
    return vert


def main():
    if not VLOG.exists():
        print(f"ERROR: {VLOG} no existe. Render primero.")
        return
    gen_srt()
    gen_thumbnail()
    gen_youtube_description()
    gen_shorts()
    print("\n=== POST-RENDER COMPLETO ===")
    print(f"output/ contents:")
    for f in sorted(OUT.iterdir()):
        sz = f.stat().st_size / 1024 / 1024 if f.is_file() else 0
        print(f"  {f.name}  ({sz:.1f} MB)")


if __name__ == "__main__":
    main()