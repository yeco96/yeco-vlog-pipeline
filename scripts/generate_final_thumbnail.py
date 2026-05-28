"""Thumbnail final v3: frame #3 del best-of (GX012988 @ 1:30) + texto v5
con LUT aplicado para consistencia con el vlog."""
import os, sys, io, json, subprocess
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
LUT_PATH = PROJ / "reference" / "luts" / "yecoCR_Orange_and_teal.cube"
LOGO = PROJ / "reference" / "branding" / "channel.jpg"
FONT_TITLE = PROJ / "reference" / "fonts" / "BebasNeue-Regular.ttf"
FONT_BADGE = PROJ / "reference" / "fonts" / "Anton-Regular.ttf"

orient = json.loads((PROJ/"work"/"orientation_final.json").read_text(encoding='utf-8'))

SRC = "GX012988.MP4"
T   = 90  # 1:30 = 90s
TITLE = "300 KM EN MOTO"
SUB   = "LOS SANTOS → PURISCAL → QUEPOS"

def lut_path_escape(p):
    return str(p).replace("\\", "/").replace(":", "\\:")

# Extraer frame con rotacion + LUT aplicado para consistencia
out_frame = PROJ / "work" / "thumb_v3_frame.jpg"
rot_filter = "transpose=2,transpose=2," if orient.get(SRC,{}).get("final_flip", False) else ""
vf = f"{rot_filter}scale=1920:1080,lut3d='{lut_path_escape(LUT_PATH)}'"
cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
       "-noautorotate", "-ss", str(T),
       "-i", str(PROJ/"raw"/SRC),
       "-vframes", "1", "-vf", vf, str(out_frame)]
subprocess.run(cmd, check=True)
print(f"Frame extraido: {out_frame}")

# Compose thumbnail
img = Image.open(out_frame).convert("RGBA")
def add_gradient(img, side="bottom"):
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0,0,0,0))
    draw = ImageDraw.Draw(overlay)
    for y in range(h):
        a = int(200 * (y/h)**1.4) if side == "bottom" else int(150 * (1 - y/h)**1.4)
        draw.line([(0,y),(w,y)], fill=(0,0,0,a))
    return Image.alpha_composite(img.convert("RGBA"), overlay)
img = add_gradient(img, "bottom")
img = add_gradient(img, "top")
base = ImageEnhance.Contrast(img.convert("RGB")).enhance(1.15)
base = ImageEnhance.Color(base).enhance(1.15).convert("RGBA")

draw = ImageDraw.Draw(base)
font_title = ImageFont.truetype(str(FONT_TITLE), 170)
font_sub   = ImageFont.truetype(str(FONT_BADGE), 50)
y_title = 1080 - 270
y_sub   = 1080 - 100

# Shadow titulo
for dx, dy in [(-3,-3),(3,-3),(-3,3),(3,3),(0,5),(5,0)]:
    draw.text((60+dx, y_title+dy), TITLE, font=font_title, fill=(0,0,0,210))
draw.text((60, y_title), TITLE, font=font_title, fill=(255,255,255,255))
# Subtitulo amarillo
draw.text((61, y_sub+1), SUB, font=font_sub, fill=(0,0,0,210))
draw.text((60, y_sub),   SUB, font=font_sub, fill=(255,213,0,255))

# Logo
if LOGO.exists():
    logo = Image.open(LOGO).convert("RGBA").resize((180, 180), Image.LANCZOS)
    mask = Image.new("L", logo.size, 0)
    ImageDraw.Draw(mask).ellipse((0,0,180,180), fill=255)
    logo.putalpha(mask)
    base.paste(logo, (50, 50), logo)

out = PROJ / "output" / "thumbnail_v3.jpg"
base.convert("RGB").save(out, quality=92)
print(f"Thumbnail final: {out}")
