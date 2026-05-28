"""Genera thumbnail estilo @yecoCR a partir de un frame del vlog renderizado.
Layout: titulo grande arriba (BebasNeue), inset thumbnails laterales, logo del canal.
"""
import os, sys, json, io
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import subprocess

# === PATH BOILERPLATE (self-contained project) ===
from pathlib import Path as _Path
HERE = _Path(__file__).resolve().parent          # projects/<viaje>/scripts/
PROJECT_DIR = HERE.parent                        # projects/<viaje>/
WORK = PROJECT_DIR / "work"
WORK.mkdir(parents=True, exist_ok=True)
# =================================================



PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"

LOGO_PATH = PROJ / "reference" / "branding" / "channel.jpg"
FONT_TITLE = PROJ / "reference" / "fonts" / "BebasNeue-Regular.ttf"
FONT_BADGE = PROJ / "reference" / "fonts" / "Anton-Regular.ttf"

TITLE = "LOS SANTOS A QUEPOS"
SUBTITLE = "PURISCAL · OFFROAD"

def extract_frame(video, t_sec, out_path):
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel","error",
                    "-ss", str(t_sec), "-i", str(video),
                    "-vframes", "1", "-vf", "scale=1920:1080", str(out_path)],
                   check=True)

def darken(img, amount=0.4):
    """Oscurece la imagen para que el texto blanco resalte."""
    enh = ImageEnhance.Brightness(img)
    return enh.enhance(amount)

def add_gradient_overlay(img, side="bottom"):
    """Anade un gradiente oscuro para layout cinematografico."""
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0,0,0,0))
    draw = ImageDraw.Draw(overlay)
    for y in range(h):
        if side == "bottom":
            alpha = int(180 * (y/h)**1.5)
        else:  # top
            alpha = int(180 * (1 - y/h)**1.5)
        draw.line([(0,y),(w,y)], fill=(0,0,0,alpha))
    return Image.alpha_composite(img.convert("RGBA"), overlay)

def main(vlog_path=None, t_sec=None):
    vlog_path = vlog_path or (PROJ / "output" / "vlog_LosSantos_Quepos_v1.mp4")
    if not Path(vlog_path).exists():
        vlog_path = PROJ / "raw" / "GX012994.MP4"
        t_sec = t_sec or 12

    work = WORK / "thumb_work"
    work.mkdir(exist_ok=True)
    frame_path = work / "frame.jpg"
    # Frame del vlog renderizado: a los 600s tenemos paisaje con palmera Quepos
    extract_frame(vlog_path, t_sec or 600, frame_path)

    img = Image.open(frame_path).convert("RGBA")
    img = add_gradient_overlay(img, "bottom")
    img = add_gradient_overlay(img, "top")

    # Reducir leve saturacion/brillo de la imagen para que el texto resalte
    base = ImageEnhance.Brightness(img.convert("RGB")).enhance(0.85)
    base = ImageEnhance.Contrast(base).enhance(1.1).convert("RGBA")

    draw = ImageDraw.Draw(base)
    # Titulo principal
    font_title = ImageFont.truetype(str(FONT_TITLE), 160)
    font_sub   = ImageFont.truetype(str(FONT_BADGE), 50)
    # Sombra
    draw.text((61, 791), TITLE, font=font_title, fill=(0,0,0,255))
    draw.text((60, 790), TITLE, font=font_title, fill=(255,255,255,255))
    # Subtitulo amarillo (acento del canal)
    draw.text((61, 961), SUBTITLE, font=font_sub, fill=(0,0,0,255))
    draw.text((60, 960), SUBTITLE, font=font_sub, fill=(255,213,0,255))

    # Logo del canal en esquina superior izquierda
    if LOGO_PATH.exists():
        logo = Image.open(LOGO_PATH).convert("RGBA")
        # Hacer circular si no lo es; resize
        logo = logo.resize((180, 180), Image.LANCZOS)
        # Mascara circular suave
        mask = Image.new("L", logo.size, 0)
        ImageDraw.Draw(mask).ellipse((0,0,180,180), fill=255)
        logo.putalpha(mask)
        base.paste(logo, (50, 50), logo)

    out = PROJ / "output" / "thumbnail.jpg"
    base.convert("RGB").save(out, quality=92)
    print(f"Thumbnail: {out}")

if __name__ == "__main__":
    main()