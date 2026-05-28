"""Genera N variantes de thumbnail con frames distintos de momentos epicos.
Aplica rotacion correcta si el clip esta de cabeza."""
import os, sys, io, json, subprocess
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
LOGO = PROJ / "reference" / "branding" / "channel.jpg"
FONT_TITLE = PROJ / "reference" / "fonts" / "BebasNeue-Regular.ttf"
FONT_BADGE = PROJ / "reference" / "fonts" / "Anton-Regular.ttf"

# Cargar mapa de rotacion final
orient = json.loads((PROJ/"work"/"orientation_final.json").read_text(encoding='utf-8'))

# Candidatos epicos - source clip + tiempo + texto del thumbnail
VARIANTS = [
    {"name": "v1_vista_mar", "src": "GX012994.MP4", "t": 10,
     "title": "MONTAÑA TRAS MONTAÑA", "subtitle": "LOS SANTOS → QUEPOS"},
    {"name": "v2_offroad_cordillera", "src": "GX012988.MP4", "t": 35,
     "title": "LOS SANTOS A QUEPOS", "subtitle": "OFFROAD · 300 KM"},
    {"name": "v3_caida", "src": "GX022997.MP4", "t": 80,
     "title": "EL ACCIDENTE", "subtitle": "LOS SANTOS → QUEPOS"},
    {"name": "v4_playa_quepos", "src": "GX013014.MP4", "t": 155,
     "title": "DE LA MONTAÑA AL MAR", "subtitle": "QUEPOS · COSTA RICA"},
    {"name": "v5_pueblos", "src": "GX012987.MP4", "t": 5,
     "title": "300 KM EN MOTO", "subtitle": "LOS SANTOS → PURISCAL → QUEPOS"},
]

def extract_frame(src_clip, t_sec, out_path):
    rot180 = orient.get(src_clip, {}).get("final_flip", False)
    vf = "scale=1920:1080"
    if rot180:
        vf = "transpose=2,transpose=2," + vf
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-noautorotate", "-ss", str(t_sec),
                    "-i", str(PROJ/"raw"/src_clip),
                    "-vframes", "1", "-vf", vf, str(out_path)], check=True)

def add_gradient(img, side="bottom"):
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0,0,0,0))
    draw = ImageDraw.Draw(overlay)
    for y in range(h):
        a = int(190 * (y/h)**1.5) if side == "bottom" else int(160 * (1 - y/h)**1.5)
        draw.line([(0,y),(w,y)], fill=(0,0,0,a))
    return Image.alpha_composite(img.convert("RGBA"), overlay)

def make_thumb(frame_path, title, subtitle, out_path):
    img = Image.open(frame_path).convert("RGBA")
    img = add_gradient(img, "bottom")
    img = add_gradient(img, "top")
    base = ImageEnhance.Brightness(img.convert("RGB")).enhance(0.88)
    base = ImageEnhance.Contrast(base).enhance(1.15)
    base = ImageEnhance.Color(base).enhance(1.15).convert("RGBA")
    draw = ImageDraw.Draw(base)
    # Tamaño dinamico para que quepa
    title_size = 170 if len(title) <= 18 else (130 if len(title) <= 25 else 105)
    font_title = ImageFont.truetype(str(FONT_TITLE), title_size)
    font_sub   = ImageFont.truetype(str(FONT_BADGE), 50)
    # Posicion bottom-left con shadow
    y_title = 1080 - 280
    y_sub   = 1080 - 110
    # Shadow titulo
    for dx, dy in [(3,3),(-3,3),(3,-3),(-3,-3),(0,5),(5,0)]:
        draw.text((60+dx, y_title+dy), title, font=font_title, fill=(0,0,0,200))
    draw.text((60, y_title), title, font=font_title, fill=(255,255,255,255))
    # Subtitle yellow
    draw.text((61, y_sub+1), subtitle, font=font_sub, fill=(0,0,0,200))
    draw.text((60, y_sub),   subtitle, font=font_sub, fill=(255,213,0,255))
    # Logo
    if LOGO.exists():
        logo = Image.open(LOGO).convert("RGBA").resize((180, 180), Image.LANCZOS)
        mask = Image.new("L", logo.size, 0)
        ImageDraw.Draw(mask).ellipse((0,0,180,180), fill=255)
        logo.putalpha(mask)
        base.paste(logo, (50, 50), logo)
    base.convert("RGB").save(out_path, quality=92)

work = PROJ / "work" / "thumb_variants"
work.mkdir(exist_ok=True)
out_dir = PROJ / "output" / "thumbnail_variants"
out_dir.mkdir(exist_ok=True)

for v in VARIANTS:
    frame_path = work / f"frame_{v['name']}.jpg"
    extract_frame(v["src"], v["t"], frame_path)
    out_path = out_dir / f"thumb_{v['name']}.jpg"
    make_thumb(frame_path, v["title"], v["subtitle"], out_path)
    print(f"  {v['name']}: {out_path.name}  ({v['src']} @ t={v['t']}s)")

print(f"\nVariantes guardadas en: {out_dir}")
