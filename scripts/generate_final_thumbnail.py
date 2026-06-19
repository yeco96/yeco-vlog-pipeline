"""Genera thumbnail final del vlog: frame con LUT + texto + branding.

Lee config desde status.yaml > project.thumbnail si existe, sino usa defaults
inferidos del timeline (climax o hook) y status.title/route.

Uso:
  python scripts/generate_final_thumbnail.py <viaje>
  python scripts/generate_final_thumbnail.py projects/<viaje>
  python scripts/generate_final_thumbnail.py <viaje> --src GX013971.MP4 --time 157 --title "RUTAS ABANDONADAS" --subtitle "PROVIDENCIA DE DOTA"

Sobreescritura por flags > status.yaml > defaults.
"""
import os, sys, io, json, subprocess, argparse
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
LUT_PATH = PROJ / "reference" / "luts" / "yecoCR_Orange_and_teal.cube"
LOGO = PROJ / "reference" / "branding" / "channel.jpg"
FONT_TITLE = PROJ / "reference" / "fonts" / "BebasNeue-Regular.ttf"
FONT_BADGE = PROJ / "reference" / "fonts" / "Anton-Regular.ttf"

def lut_path_escape(p):
    return str(p).replace("\\", "/").replace(":", "\\:")

def find_climax_or_hook(timeline):
    """Devuelve (src, in_time) del climax principal o, si no, del hook."""
    for c in timeline["clips"]:
        if c.get("act") == "climax" and "CLIMAX" in (c.get("note") or "").upper():
            return c["src"], c["in"]
    for c in timeline["clips"]:
        if c.get("act") == "climax":
            return c["src"], c["in"]
    for c in timeline["clips"]:
        if c.get("act") == "hook":
            return c["src"], c["in"]
    return timeline["clips"][0]["src"], timeline["clips"][0]["in"]

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje", help="slug o path al proyecto")
    ap.add_argument("--src", default=None, help="clip a usar (ej GX013971.MP4)")
    ap.add_argument("--time", type=float, default=None, help="segundo del clip (default = c['in'])")
    ap.add_argument("--title", default=None, help="titulo MAYUSCULA")
    ap.add_argument("--subtitle", default=None, help="subtitulo")
    ap.add_argument("--lut", default=None, help="override del LUT (path rel a repo o absoluto). Default: LUT del canal")
    args = ap.parse_args()
    lut_path = LUT_PATH
    if args.lut:
        _l = Path(args.lut)
        lut_path = _l if _l.is_absolute() else (PROJ / args.lut)

    arg_path = Path(args.viaje)
    pdir = arg_path.resolve() if arg_path.is_dir() else (PROJ / "projects" / args.viaje)
    if not pdir.exists():
        sys.exit(f"[ERR] No existe: {pdir}")

    # Load timeline + status
    tl_path = next((pdir / "work" / n for n in [f"timeline_v3_{pdir.name}.json", "timeline_v3.json"]
                    if (pdir / "work" / n).exists()), None)
    if not tl_path:
        sys.exit(f"[ERR] timeline_v3 no encontrado en {pdir}/work/")
    timeline = json.loads(tl_path.read_text(encoding="utf-8"))

    status_path = pdir / "status.yaml"
    status = {}
    if status_path.exists():
        import yaml
        status = yaml.safe_load(status_path.read_text(encoding="utf-8")) or {}
    project_meta = status.get("project", {})
    thumb_cfg = project_meta.get("thumbnail", {})

    # Pick src + time
    if args.src:
        src = args.src
        t = args.time if args.time is not None else 0
    elif thumb_cfg.get("src"):
        src = thumb_cfg["src"]
        t = float(thumb_cfg.get("time", 0))
    else:
        src, t = find_climax_or_hook(timeline)
        print(f"[INFO] Auto-pick climax/hook: {src} @ {t}s")

    # Title / subtitle
    title = args.title or thumb_cfg.get("title") or (project_meta.get("title", "VIAJE").upper())
    subtitle = args.subtitle or thumb_cfg.get("subtitle") or project_meta.get("route", "")

    # Orientation: lookup en orientation_final.json del proyecto
    orient_path = pdir / "work" / "orientation_final.json"
    rotate180 = True  # default GoPro chin-mount
    if orient_path.exists():
        orient = json.loads(orient_path.read_text(encoding="utf-8"))
        rotate180 = orient.get(src, {}).get("final_flip", True)

    # Extract frame
    raw_path = pdir / "raw" / src
    if not raw_path.exists():
        sys.exit(f"[ERR] No existe raw: {raw_path}")
    out_frame = pdir / "work" / "thumb_v3_frame.jpg"
    rot_filter = "transpose=2,transpose=2," if rotate180 else ""
    vf = f"{rot_filter}scale=1920:1080,lut3d='{lut_path_escape(lut_path)}'"
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
           "-noautorotate", "-ss", str(t),
           "-i", str(raw_path),
           "-vframes", "1", "-vf", vf, str(out_frame)]
    subprocess.run(cmd, check=True)
    print(f"Frame extraido: {out_frame.relative_to(PROJ)}")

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

    for dx, dy in [(-3,-3),(3,-3),(-3,3),(3,3),(0,5),(5,0)]:
        draw.text((60+dx, y_title+dy), title, font=font_title, fill=(0,0,0,210))
    draw.text((60, y_title), title, font=font_title, fill=(255,255,255,255))
    draw.text((61, y_sub+1), subtitle, font=font_sub, fill=(0,0,0,210))
    draw.text((60, y_sub),   subtitle, font=font_sub, fill=(255,213,0,255))

    if LOGO.exists():
        logo = Image.open(LOGO).convert("RGBA").resize((180, 180), Image.LANCZOS)
        mask = Image.new("L", logo.size, 0)
        ImageDraw.Draw(mask).ellipse((0,0,180,180), fill=255)
        logo.putalpha(mask)
        base.paste(logo, (50, 50), logo)

    out = pdir / "output" / "thumbnail_v3.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    base.convert("RGB").save(out, quality=92)
    print(f"Thumbnail final: {out.relative_to(PROJ)}")
    print(f"  src clip:  {src}")
    print(f"  timestamp: {t}s")
    print(f"  title:     {title}")
    print(f"  subtitle:  {subtitle}")

if __name__ == "__main__":
    main()
