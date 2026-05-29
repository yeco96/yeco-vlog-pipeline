"""Genera un thumbnail con split de 2 frames del mismo vlog (story + payoff).

Casos de uso típicos:
  - moto en acción + paisaje calmo (tensión + resolución)
  - antes/después (problema + reveal)
  - dos lugares opuestos del recorrido

Para cada frame: aplica LUT del canal + corrige orientación + opcionalmente
gradient para legibilidad del texto.

Uso:
  python scripts/generate_split_thumbnail.py <viaje> \\
      --left  GX013971.MP4 --time-left  327 \\
      --right GX013985.MP4 --time-right 2 \\
      --title "RUTAS ABANDONADAS" \\
      --subtitle "PROVIDENCIA DE DOTA" \\
      --split vertical   # vertical (default) | horizontal | diagonal

  # Auto-pick clips si no se especifican: --left default = climax del timeline,
  # --right default = primer clip rol=paisaje_premium después del climax.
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

def extract_frame(raw_path: Path, t: float, rotate180: bool, out_jpg: Path):
    rot_filter = "transpose=2,transpose=2," if rotate180 else ""
    vf = f"{rot_filter}scale=1920:1080,lut3d='{lut_path_escape(LUT_PATH)}'"
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
           "-noautorotate", "-ss", str(t),
           "-i", str(raw_path),
           "-vframes", "1", "-vf", vf, str(out_jpg)]
    subprocess.run(cmd, check=True)
    return out_jpg

def pick_default_clips(timeline):
    """Auto-pick left=climax, right=primer paisaje_premium después del climax."""
    left = right = None
    seen_climax = False
    for c in timeline["clips"]:
        rol = c.get("rol_editorial") or c.get("act") or ""
        if rol == "climax" and "CLIMAX" in (c.get("note") or "").upper():
            left = (c["src"], c["in"])
            seen_climax = True
            continue
        if seen_climax and rol == "paisaje_premium":
            right = (c["src"], c["in"])
            break
    if not left:
        # fallback: cualquier climax
        for c in timeline["clips"]:
            if (c.get("rol_editorial") or c.get("act")) == "climax":
                left = (c["src"], c["in"])
                break
    if not right:
        # fallback: cualquier paisaje_premium
        for c in timeline["clips"]:
            if (c.get("rol_editorial") or c.get("act")) == "paisaje_premium":
                right = (c["src"], c["in"])
                break
    return left, right

def compose_split(im_left: Image.Image, im_right: Image.Image, split: str,
                  zoom_x_left: float = 0.5, zoom_x_right: float = 0.5,
                  letterbox: bool = False, zoom_factor: float = 1.0) -> Image.Image:
    """Combina dos frames 1920x1080 en un canvas 1920x1080 según el modo.

    zoom_x_left/right: 0..1 — posición horizontal del centro del crop para
    cada lado (solo aplica en vertical split). 0=borde izquierdo, 0.5=centro,
    1=borde derecho. Útil cuando el sujeto (moto) NO está al centro del frame
    original — ajustar para centrarlo en la mitad del thumbnail.
    """
    W, H = 1920, 1080
    canvas = Image.new("RGB", (W, H), (0, 0, 0))
    if split == "horizontal":
        # Top = left clip completo (1920x540 con leve crop arriba/abajo).
        # Bottom = right clip completo. NO crop horizontal — útil cuando el
        # sujeto (moto) está en cualquier parte del frame.
        target_h = H // 2
        for src_im, y_offset in [(im_left, 0), (im_right, H // 2)]:
            # Crop vertical centrado para encajar 1920x540
            sw, sh = src_im.size
            scale = W / sw
            new_h = int(sh * scale)
            scaled = src_im.resize((W, new_h), Image.LANCZOS)
            # crop al alto deseado, centrado
            crop_y = max(0, (new_h - target_h) // 2)
            slab = scaled.crop((0, crop_y, W, crop_y + target_h))
            canvas.paste(slab, (0, y_offset))
        # Línea divisoria horizontal sutil
        draw = ImageDraw.Draw(canvas)
        for off in range(-4, 5):
            a = max(0, 200 - abs(off) * 40)
            draw.line([(0, H//2 + off), (W, H//2 + off)], fill=(0, 0, 0, a), width=1)
    elif split == "diagonal":
        canvas.paste(im_left, (0, 0))
        mask = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(mask)
        d.polygon([(W, 0), (W, H), (0, H)], fill=255)
        canvas.paste(im_right, (0, 0), mask)
    else:
        # vertical (default): left half = left clip, right half = right clip.
        slab_w = W // 2  # 960
        if letterbox:
            # Letterbox mode: cada mitad muestra el frame COMPLETO escalado para
            # entrar en 960 de ancho (= 540 de alto, aspect 16:9), centrado
            # verticalmente con bandas negras arriba/abajo. Nada se recorta.
            for src_im, half_x in [(im_left, 0), (im_right, W // 2)]:
                sw, sh = src_im.size
                scale = slab_w / sw
                new_h = int(sh * scale)
                scaled = src_im.resize((slab_w, new_h), Image.LANCZOS)
                y_off = (H - new_h) // 2
                canvas.paste(scaled, (half_x, y_off))
        else:
            # Crop mode: cada mitad llena 960x1080 con un crop del clip fuente.
            # zoom_factor controla cuánto se acerca (1.0 = crop estándar, 1.4 =
            # crop 1.4x más cerrado escalado para llenar). zoom_x posiciona el
            # crop horizontalmente (0=borde izq, 1=borde der).
            for src_im, half_x, zx in [(im_left, 0, zoom_x_left),
                                        (im_right, W // 2, zoom_x_right)]:
                sw, sh = src_im.size
                # Tamaño del crop en source (más chico si zoom_factor > 1)
                crop_w = int(slab_w / zoom_factor)
                crop_h = int(H / zoom_factor)
                crop_w = min(crop_w, sw); crop_h = min(crop_h, sh)
                center_x = int(zx * sw)
                cx0 = max(0, min(sw - crop_w, center_x - crop_w // 2))
                cy0 = max(0, (sh - crop_h) // 2)  # centrado verticalmente
                slab = src_im.crop((cx0, cy0, cx0 + crop_w, cy0 + crop_h))
                slab = slab.resize((slab_w, H), Image.LANCZOS)
                canvas.paste(slab, (half_x, 0))
        # Línea divisoria vertical sutil
        draw = ImageDraw.Draw(canvas)
        for off in range(-6, 7):
            a = max(0, 200 - abs(off) * 30)
            draw.line([(W//2 + off, 0), (W//2 + off, H)], fill=(0, 0, 0, a), width=1)
    return canvas

def add_gradients(img: Image.Image) -> Image.Image:
    """Capas oscuras top/bottom para que el texto destaque."""
    W, H = img.size
    img = img.convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for y in range(H):
        a_bot = int(200 * (y/H)**1.4)
        a_top = int(120 * (1 - y/H)**1.4)
        draw.line([(0, y), (W, y)], fill=(0, 0, 0, max(a_bot, a_top)))
    return Image.alpha_composite(img, overlay)

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje", help="slug o path al proyecto")
    ap.add_argument("--left", default=None, help="clip izquierdo (ej GX013971.MP4)")
    ap.add_argument("--time-left", type=float, default=None, help="segundo del clip izquierdo")
    ap.add_argument("--right", default=None, help="clip derecho")
    ap.add_argument("--time-right", type=float, default=None, help="segundo del clip derecho")
    ap.add_argument("--split", choices=["vertical", "horizontal", "diagonal"], default="vertical")
    ap.add_argument("--zoom-x-left", type=float, default=0.5,
                    help="Offset horizontal del crop izq (0..1, default 0.5=centro). Usar 0.7 si la moto está a la derecha del frame.")
    ap.add_argument("--zoom-x-right", type=float, default=0.5,
                    help="Offset horizontal del crop der (0..1, default 0.5=centro).")
    ap.add_argument("--letterbox", action="store_true",
                    help="Vertical split sin recortar: cada clip escalado completo a 960x540 centrado verticalmente (bandas negras arriba/abajo).")
    ap.add_argument("--zoom-factor", type=float, default=1.0,
                    help="Cuánto se 'acerca' cada crop en vertical split (1.0=crop full, 1.3=zoom 30%%, 2.0=zoom 2x). Solo aplica si NO --letterbox.")
    ap.add_argument("--title", default=None)
    ap.add_argument("--subtitle", default=None)
    ap.add_argument("--output", default=None, help="path output (default projects/<viaje>/output/thumbnail_split.jpg)")
    args = ap.parse_args()

    arg_path = Path(args.viaje)
    pdir = arg_path.resolve() if arg_path.is_dir() else (PROJ / "projects" / args.viaje)
    if not pdir.exists():
        sys.exit(f"[ERR] No existe: {pdir}")

    # Timeline + status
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

    # Resolver clips left/right
    if args.left:
        left_src, left_t = args.left, (args.time_left if args.time_left is not None else 0)
    else:
        auto_left, _ = pick_default_clips(timeline)
        if not auto_left:
            sys.exit("[ERR] No se encontró climax para --left auto-pick. Pasalo manual.")
        left_src, left_t = auto_left
        print(f"[INFO] Auto-left: {left_src} @ {left_t}s (climax)")
    if args.right:
        right_src, right_t = args.right, (args.time_right if args.time_right is not None else 0)
    else:
        _, auto_right = pick_default_clips(timeline)
        if not auto_right:
            sys.exit("[ERR] No se encontró paisaje_premium para --right auto-pick. Pasalo manual.")
        right_src, right_t = auto_right
        print(f"[INFO] Auto-right: {right_src} @ {right_t}s (paisaje post-climax)")

    title = args.title or (project_meta.get("title", "VIAJE").upper())
    subtitle = args.subtitle or project_meta.get("route", "")

    # Orientación
    orient_path = pdir / "work" / "orientation_final.json"
    orient = json.loads(orient_path.read_text(encoding="utf-8")) if orient_path.exists() else {}
    rot_l = orient.get(left_src, {}).get("final_flip", True)
    rot_r = orient.get(right_src, {}).get("final_flip", True)

    # Extract frames
    tmp_dir = pdir / "work" / "_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    fl = extract_frame(pdir / "raw" / left_src, left_t, rot_l, tmp_dir / "thumb_split_left.jpg")
    fr = extract_frame(pdir / "raw" / right_src, right_t, rot_r, tmp_dir / "thumb_split_right.jpg")
    im_l = Image.open(fl).convert("RGB")
    im_r = Image.open(fr).convert("RGB")
    print(f"Frames OK: {left_src} @ {left_t}s + {right_src} @ {right_t}s")

    # Compose
    canvas = compose_split(im_l, im_r, args.split,
                            zoom_x_left=args.zoom_x_left, zoom_x_right=args.zoom_x_right,
                            letterbox=args.letterbox, zoom_factor=args.zoom_factor)

    # Boost contraste + saturación leve
    base = ImageEnhance.Contrast(canvas).enhance(1.12)
    base = ImageEnhance.Color(base).enhance(1.15).convert("RGB")

    # Gradient + text
    base = add_gradients(base)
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

    # Logo top-left
    if LOGO.exists():
        logo = Image.open(LOGO).convert("RGBA").resize((180, 180), Image.LANCZOS)
        mask = Image.new("L", logo.size, 0)
        ImageDraw.Draw(mask).ellipse((0,0,180,180), fill=255)
        logo.putalpha(mask)
        base.paste(logo, (50, 50), logo)

    out = Path(args.output) if args.output else (pdir / "output" / "thumbnail_split.jpg")
    out.parent.mkdir(parents=True, exist_ok=True)
    base.convert("RGB").save(out, quality=92)
    print(f"\n[OK] Thumbnail split: {out.relative_to(PROJ) if PROJ in out.parents else out}")
    print(f"     left:  {left_src} @ {left_t}s")
    print(f"     right: {right_src} @ {right_t}s")
    print(f"     split: {args.split}")
    print(f"     title: {title}")
    print(f"     sub:   {subtitle}")

if __name__ == "__main__":
    main()
