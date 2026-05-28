"""Post-render para Providencia v2 Remotion: SRT + thumbnail + Shorts + description.

Asume:
- projects/providencia_v2_remotion/output/providencia_v2.mp4 ya existe
- projects/providencia_v2_remotion/src/segments.ts conoce el timeline
- work/transcripts/ y work/transcripts_v3/ tienen los transcripts del proyecto

Sin "Talamanca" en NINGUN texto.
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



PROJ = Path(__file__).resolve().parent.parent
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
FONT_TITLE = PROJ / "reference" / "fonts" / "BebasNeue-Regular.ttf"
FONT_BADGE = PROJ / "reference" / "fonts" / "Anton-Regular.ttf"

V2_DIR = PROJ / "projects" / "providencia_v2_remotion"
VLOG = V2_DIR / "output" / "providencia_v2.mp4"
OUT = V2_DIR / "output"
TR = WORK / "transcripts"
TR_V3 = WORK / "transcripts_v3"

# Segments map — re-defined here for simplicity (mirror of segments.ts)
# Each: (clip_id, mp4_src, in_s, duration_s, act_num, chapter_title)
SEGMENTS = [
    ("01_intro", "GX013941", 0, 26, 1, "I. La Salida"),
    ("02_t42", "GX013942", 0, 18, 1, None),
    ("03_t43", "GX013943", 0, 8, 1, None),
    ("04_salida", "GX013944", 0, 30, 1, None),
    ("05_carretera", "GX013945", 0, 45, 1, None),
    ("06_lastre1", "GX013946", 0, 30, 2, "II. Camino Alterno"),
    ("07_copey", "GX013947", 0, 35, 2, None),
    ("08_t48", "GX013948", 0, 18, 2, None),
    ("09_lastre2", "GX013949", 0, 45, 3, "III. Camino a Providencia"),
    ("10_mirador1", "GX013950", 0, 25, 3, None),
    ("11_mirador2", "GX013951", 0, 22, 3, None),
    ("12_grupo", "GX013952", 0, 28, 3, None),
    ("13_ruta", "GX013953", 0, 22, 3, None),
    ("14_t54", "GX013954", 0, 12, 3, None),
    ("15_gopro1", "GX013955", 0, 18, 3, None),
    ("16_gopro2", "GX013956", 0, 18, 3, None),
    ("17_t57", "GX013957", 0, 12, 3, None),
    ("18_t59", "GX013959", 0, 14, 3, None),
    ("19_bar", "GX013960", 0, 28, 3, None),
    ("20_tobias_a", "GX013962", 220, 40, 4, "IV. El Incidente de Tobías"),
    ("21_tobias_b", "GX013962", 555, 45, 4, None),
    ("22_tobias_c", "GX013962", 600, 20, 4, None),
    ("23_taller_init", "GX013963", 0, 30, 4, None),
    ("24_t64", "GX013964", 0, 12, 4, None),
    ("25_t65", "GX013965", 0, 14, 4, None),
    ("26_armando", "GX013966", 0, 19, 4, None),
    ("27_gracias", "GX013967", 0, 18, 4, None),
    ("28_t68", "GX013968", 0, 18, 5, None),
    ("29_offroad", "GX013969", 0, 25, 5, "V. Trillo y Caídas"),
    ("30_offroad_in", "GX013969", 350, 45, 5, None),
    ("31_trillo_in", "GX013970", 220, 40, 5, None),
    ("32_caida_a", "GX013970", 270, 34, 5, None),
    ("33_t_solo", "GX013971", 0, 35, 5, None),
    ("34_aviso", "GX013971", 90, 50, 5, None),
    ("35_caida_b", "GX013971", 320, 40, 5, None),
    ("36_reunion", "GX013971", 405, 35, 5, None),
    ("37_barro_lluvia", "GX013972", 0, 25, 6, "VI. Barro y Lluvia"),
    ("38_persigo", "GX013973", 0, 20, 6, None),
    ("39_t75", "GX013975", 0, 14, 6, None),
    ("40_dos_motos", "GX013978", 0, 20, 6, None),
    ("41_cuadra_derr", "GX013979", 0, 18, 6, None),
    ("42_moto_mula", "GX013980", 0, 22, 6, None),
    ("43_camino_otro", "GX013981", 0, 22, 6, None),
    ("44_t83", "GX013983", 0, 8, 7, None),
    ("45_t84", "GX013984", 0, 9, 7, None),
    ("46_catarata", "GX013985", 0, 25, 7, "VII. Catarata y Almuerzo"),
    ("47_camara_meta", "GX013986", 0, 18, 7, None),
    ("48_t88", "GX013988", 0, 9, 7, None),
    ("49_almuerzo", "GX013990", 0, 20, 7, None),
    ("50_t91", "GX013991", 0, 8, 8, None),
    ("51_salida_reg", "GX013992", 0, 18, 8, "VIII. El Regreso"),
    ("52_fin", "GX013993", 0, 8, 8, None),
]


# Compute cumulative output time per segment
def build_chapters():
    cursor = 0.0
    out = []
    for sid, src, in_s, dur, act, title in SEGMENTS:
        if title:
            out.append({"start": cursor, "title": title})
        cursor += dur
    # add Intro chapter if first isn't at 0
    if out and out[0]["start"] > 0:
        out.insert(0, {"start": 0.0, "title": "Intro"})
    return out


# ============ 1. SRT ============
def secs_to_srt(t):
    h = int(t//3600); m = int((t%3600)//60); s = t%60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int((s%1)*1000):03d}"

def gen_srt():
    print("\n=== 1. SRT ===")
    entries = []
    cursor = 0.0
    for sid, src, in_s, dur, act, title in SEGMENTS:
        # Prefer v3 transcript if exists
        tr_path = TR_V3 / f"{src}.json"
        if not tr_path.exists():
            tr_path = TR / f"{src}.json"
        if not tr_path.exists():
            cursor += dur
            continue
        tr = json.loads(tr_path.read_text(encoding='utf-8'))
        out_s = in_s + dur
        for seg in tr.get("segments", []):
            ss = seg.get("start", 0); se = seg.get("end", ss)
            if se <= in_s or ss >= out_s: continue
            ss_c = max(ss, in_s) - in_s
            se_c = min(se, out_s) - in_s
            final_s = cursor + ss_c
            final_e = cursor + se_c
            text = seg.get("text", "").strip()
            if text:
                entries.append((final_s, final_e, text))
        cursor += dur
    entries.sort(key=lambda e: e[0])
    out_srt = OUT / "providencia_v2.srt"
    with open(out_srt, 'w', encoding='utf-8') as f:
        for i, (s, e, t) in enumerate(entries, 1):
            f.write(f"{i}\n{secs_to_srt(s)} --> {secs_to_srt(e)}\n{t}\n\n")
    print(f"  [DONE] {out_srt}  ({len(entries)} subs)")


# ============ 2. THUMBNAIL ============
def gen_thumbnail():
    print("\n=== 2. THUMBNAIL ===")
    # Best frame: from the actual rendered video at climax moment
    # use frame from caida segment (~9:30 of final = 570s) — adrenaline shot
    T = 360  # 6:00, around taller / Armando area for context
    frame_path = OUT / "_thumb_frame.jpg"
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", str(T), "-i", str(VLOG),
                    "-vframes", "1", "-vf", "scale=1920:1080,eq=saturation=1.18:contrast=1.08",
                    str(frame_path)])
    if not frame_path.exists():
        print(f"  [WARN] thumbnail frame extract failed, retrying simpler...")
        subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                        "-ss", str(T), "-i", str(VLOG),
                        "-vframes", "1", str(frame_path)])
    if not frame_path.exists():
        print(f"  [ERR] cannot extract thumbnail frame"); return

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

    TITLE = "PROVIDENCIA"
    SUB = "CAMINO DE LASTRE Y TRILLO"
    BADGE = "COSTA RICA"

    title_y = H - 380
    draw.text((90+6, title_y+6), TITLE, font=title_font, fill=(0,0,0,200))
    draw.text((90, title_y), TITLE, font=title_font, fill=(255,235,80))
    sub_y = title_y + 240
    draw.text((90+4, sub_y+4), SUB, font=sub_font, fill=(0,0,0,200))
    draw.text((90, sub_y), SUB, font=sub_font, fill="white")
    bw, bh = draw.textbbox((0,0), BADGE, font=badge_font)[2:]
    bx = W - bw - 80; by = 60
    draw.rectangle([bx-24, by-12, bx+bw+24, by+bh+18], fill=(220, 30, 30, 230))
    draw.text((bx, by), BADGE, font=badge_font, fill="white")
    out_thumb = OUT / "thumbnail_providencia_v2.jpg"
    img.convert("RGB").save(out_thumb, quality=92)
    print(f"  [DONE] {out_thumb}")


# ============ 3. YOUTUBE DESCRIPTION ============
def gen_description():
    print("\n=== 3. DESCRIPTION ===")
    chapters = build_chapters()
    parts = [
        "Subida a Providencia de Dota: grupo en motos, cuadraciclos, jeep de apoyo y mula.",
        "Camino de lastre por Copey, taller para cambiar la llanta de Tobías, trillo offroad",
        "con dos caídas, barro, lluvia, una catarata escondida y almuerzo de regreso.",
        "",
        "Zona 7 y 27, Copey de Dota, San José. Camino alterno + ruta de lastre + trillo técnico.",
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "📌 CAPÍTULOS",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
    ]
    for ch in chapters:
        m = int(ch["start"]//60); s = int(ch["start"]%60)
        parts.append(f"{m:>2}:{s:02d}  {ch['title']}")
    parts += [
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "🏍️ EQUIPO",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "• Motos: Honda CRF250L + CRF230 + grupo (Husqvarna, Versys, MT, CFMoto)",
        "• Cuadraciclos del grupo",
        "• Jeep de apoyo + mula",
        "• Cámara: GoPro Hero (1080p30 chin mount)",
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "🗺️ RUTA",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "Dota → Camino alterno → Copey de Dota → La Zorti → Providencia de Dota → Taller → Trillo offroad → Catarata → Almuerzo → Regreso",
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "🙏 GRACIAS",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "Armando Céspedes (Zapotal) — por ayudarnos con la llanta",
        "Tobías — por estallar la llanta y darnos historia",
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "🎵 MÚSICA: Pixabay royalty-free",
        "",
        "#motoaventura #costarica #offroad #providenciadedota #copeydedota",
        "#hondacrf #puravida #vlogmoto #adventureride #trillo",
    ]
    out_desc = OUT / "providencia_v2_description.txt"
    out_desc.write_text("\n".join(parts), encoding='utf-8')
    print(f"  [DONE] {out_desc}")


# ============ 4. SHORTS ============
def gen_shorts():
    print("\n=== 4. SHORTS ===")
    # Pick the best 60-80s tramo for shorts: tomar tramo del caida (climax)
    # Cumulative time hasta segmento 31_trillo_in (frame 220): aproximadamente 8 min en el video final
    # Mejor: extraer del MP4 final un tramo de 75s con el climax
    # Bound: aproximadamente 7:30 (450s) a 8:45 (525s)
    horiz = OUT / "providencia_v2_SHORT_landscape.mp4"
    vert = OUT / "providencia_v2_SHORTS.mp4"

    # Pick start at 480s (8:00) - tras Armando, entrada al trillo
    SHORT_START = 480; SHORT_DUR = 75
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", str(SHORT_START), "-t", str(SHORT_DUR), "-i", str(VLOG),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "22",
                    "-c:a", "aac", "-b:a", "192k", str(horiz)])
    print(f"  horiz: {horiz} ({horiz.stat().st_size//1024//1024} MB)")

    vf = ("[0:v]split=2[bg][fg];"
          "[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:1[bgb];"
          "[fg]scale=1080:-1[fgs];"
          "[bgb][fgs]overlay=(W-w)/2:(H-h)/2")
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(horiz), "-filter_complex", vf,
                    "-c:v", "libx264", "-preset", "medium", "-crf", "26",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                    str(vert)])
    print(f"  vert: {vert} ({vert.stat().st_size//1024//1024} MB)")


def main():
    if not VLOG.exists():
        print(f"ERROR: {VLOG} no existe")
        return
    gen_srt()
    gen_thumbnail()
    gen_description()
    gen_shorts()
    print("\n=== POST-RENDER V2 DONE ===")
    for f in sorted(OUT.iterdir()):
        sz = f.stat().st_size / 1024 / 1024 if f.is_file() else 0
        print(f"  {f.name}  ({sz:.1f} MB)")


if __name__ == "__main__":
    main()