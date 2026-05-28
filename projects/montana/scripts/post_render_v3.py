"""Post-render genérico V3: SRT + thumbnail + Shorts + description.
Uso: python post_render_v3.py <project> <vlog_mp4_path> <timeline_json> <title> <subtitle> <thumb_time_s> <short_start_s>
Ejemplo: python post_render_v3.py poas_v3 projects/poas_v3/output/poas_v3.mp4 work/timeline_v3_poas.json "VOLCAN POAS" "ASCENSO NOCTURNO" 200 130
"""
import sys, json, subprocess, io, re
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
FONT_TITLE = PROJ / "reference" / "fonts" / "BebasNeue-Regular.ttf"
FONT_BADGE = PROJ / "reference" / "fonts" / "Anton-Regular.ttf"

def secs_to_srt(t):
    h = int(t//3600); m = int((t%3600)//60); s = t%60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int((s%1)*1000):03d}"

def gen_srt(timeline, out_path):
    print("\n=== SRT ===")
    TR = WORK / "transcripts"
    entries = []
    cursor = 0.0
    for clip in timeline["clips"]:
        in_s = clip["in"]; out_s = clip["out"]
        speed = clip.get("speed", 1.0)
        dur_out = (out_s - in_s) / speed
        if clip.get("mute_audio"):
            cursor += dur_out; continue
        tr_path = TR / clip["src"].replace(".MP4", ".json")
        if not tr_path.exists():
            cursor += dur_out; continue
        tr = json.loads(tr_path.read_text(encoding='utf-8'))
        for seg in tr.get("segments", []):
            ss = seg.get("start", 0); se = seg.get("end", ss)
            if se <= in_s or ss >= out_s: continue
            ss_c = max(ss, in_s) - in_s
            se_c = min(se, out_s) - in_s
            final_s = cursor + ss_c / speed
            final_e = cursor + se_c / speed
            text = seg.get("text", "").strip()
            if text: entries.append((final_s, final_e, text))
        cursor += dur_out
    entries.sort(key=lambda e: e[0])
    with open(out_path, 'w', encoding='utf-8') as f:
        for i, (s, e, t) in enumerate(entries, 1):
            f.write(f"{i}\n{secs_to_srt(s)} --> {secs_to_srt(e)}\n{t}\n\n")
    print(f"  [DONE] {out_path}  ({len(entries)} subs)")


def gen_thumbnail(vlog_path, thumb_time, title, sub, out_path):
    print("\n=== THUMBNAIL ===")
    frame_path = vlog_path.parent / "_thumb_frame.jpg"
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", str(thumb_time), "-i", str(vlog_path),
                    "-vframes", "1", "-vf", "scale=1920:1080,eq=saturation=1.18:contrast=1.08",
                    str(frame_path)])
    if not frame_path.exists():
        subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                        "-ss", str(thumb_time), "-i", str(vlog_path),
                        "-vframes", "1", str(frame_path)])
    if not frame_path.exists():
        print("  [ERR] no frame"); return
    img = Image.open(frame_path).convert("RGBA")
    W, H = img.size
    overlay = Image.new("RGBA", (W, H), (0,0,0,0))
    od = ImageDraw.Draw(overlay)
    for i in range(H):
        a = int(190 * max(0, (i - H*0.45) / (H*0.55))**1.5)
        od.line([(0, i), (W, i)], fill=(0,0,0,a))
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)
    title_font = ImageFont.truetype(str(FONT_TITLE), 230)
    sub_font = ImageFont.truetype(str(FONT_BADGE), 80)
    badge_font = ImageFont.truetype(str(FONT_BADGE), 56)
    BADGE = "COSTA RICA"
    ty = H - 380
    draw.text((96, ty+6), title, font=title_font, fill=(0,0,0,200))
    draw.text((90, ty), title, font=title_font, fill=(255,235,80))
    sy = ty + 250
    draw.text((94, sy+4), sub, font=sub_font, fill=(0,0,0,200))
    draw.text((90, sy), sub, font=sub_font, fill="white")
    bw, bh = draw.textbbox((0,0), BADGE, font=badge_font)[2:]
    bx = W - bw - 80; by = 60
    draw.rectangle([bx-24, by-12, bx+bw+24, by+bh+18], fill=(220,30,30,230))
    draw.text((bx, by), BADGE, font=badge_font, fill="white")
    img.convert("RGB").save(out_path, quality=92)
    frame_path.unlink(missing_ok=True)
    print(f"  [DONE] {out_path}")


def gen_description(timeline, title, sub, intro_text, equipment, route, out_path):
    print("\n=== DESCRIPTION ===")
    parts = intro_text + [
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "📌 CAPÍTULOS",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
    ]
    for ch in timeline.get("chapters", []):
        m = int(ch["start"]//60); s = int(ch["start"]%60)
        parts.append(f"{m:>2}:{s:02d}  {ch['title']}")
    parts += [
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "🏍️ EQUIPO",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
    ] + equipment + [
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "🗺️ RUTA",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        route,
        "",
        "🎵 Música: Pixabay royalty-free",
    ]
    out_path.write_text("\n".join(parts), encoding='utf-8')
    print(f"  [DONE] {out_path}")


def gen_shorts(vlog_path, short_start, short_dur, out_dir, name):
    print("\n=== SHORTS ===")
    horiz = out_dir / f"{name}_SHORT_landscape.mp4"
    vert = out_dir / f"{name}_SHORTS.mp4"
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", str(short_start), "-t", str(short_dur), "-i", str(vlog_path),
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
    print(f"  [DONE] horiz={horiz.stat().st_size//1024//1024}MB vert={vert.stat().st_size//1024//1024}MB")


if __name__ == "__main__":
    project = sys.argv[1]      # 'poas_v3' or 'providencia_v3'
    vlog = Path(sys.argv[2])
    timeline_path = Path(sys.argv[3])
    title = sys.argv[4]
    sub = sys.argv[5]
    thumb_time = int(sys.argv[6])
    short_start = int(sys.argv[7])
    short_dur = int(sys.argv[8]) if len(sys.argv) > 8 else 75

    timeline = json.loads(timeline_path.read_text(encoding='utf-8'))
    out_dir = vlog.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    name = vlog.stem

    gen_srt(timeline, out_dir / f"{name}.srt")
    gen_thumbnail(vlog, thumb_time, title, sub, out_dir / f"thumbnail_{project}.jpg")

    # Project-specific description
    if "poas" in project.lower():
        intro = ["Ascenso al Volcán Poás · senderismo nocturno desde Bajos del Toro.",
                 "Salimos a las 11:45 PM, caminamos toda la noche por la luna, llegamos a la cumbre",
                 "al amanecer junto a más de 100 personas más, viento tremendo en el cráter.",
                 "Descenso por el desierto volcánico, páramo, catarata y de regreso."]
        equipment = ["• Senderismo a pie · trekking nocturno", "• Cámara: GoPro Hero", "• Grupo de senderistas"]
        route = "Bajos del Toro → Sendero nocturno → Cráter Volcán Poás → Quemaderos → Páramo → Catarata → Salida"
    else:  # providencia
        intro = ["Subida a Providencia de Dota: grupo en motos + cuadras + jeep + mula.",
                 "Camino de lastre por Copey, taller para cambiar la llanta de Tobías,",
                 "trillo offroad con dos caídas, barro, lluvia, catarata y almuerzo de regreso.",
                 "Zona 7 y 27, Copey de Dota, San José."]
        equipment = ["• Motos: Honda CRF250L + CRF230 + Husqvarna + Versys + MT + CFMoto",
                     "• Cuadraciclos + Jeep de apoyo + mula",
                     "• Cámara: GoPro Hero (chin mount)"]
        route = "Dota → Camino alterno → Copey de Dota → Lastre → Providencia de Dota → Taller → Trillo offroad → Catarata → Almuerzo → Regreso"

    gen_description(timeline, title, sub, intro, equipment, route, out_dir / f"{name}_description.txt")
    gen_shorts(vlog, short_start, short_dur, out_dir, name)
    print(f"\n=== POST-RENDER {project} DONE ===")
    for f in sorted(out_dir.iterdir()):
        if f.is_file(): print(f"  {f.name} ({f.stat().st_size//1024//1024} MB)")