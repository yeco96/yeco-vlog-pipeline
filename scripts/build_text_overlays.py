"""Genera PNG sequences animadas con Pillow para reemplazar drawtext plano.

Cada overlay produce una secuencia de PNG (con alpha) que ffmpeg puede componer
sobre el video con `movie=overlay_%04d.png:loop=0` + `overlay=x:y:enable=...`.

Estilos implementados (v1):
  - "lower_third"  → barra desliza de izquierda + texto fade in, hold, slide out
  - "title_kinetic" → char-by-char reveal del título, hold, fade out
  - "pull_quote"   → fade in centrado, hold, fade out (mejorado vs drawtext con
                      kerning y borde más suave)

Output:
  work/<viaje>/overlays/<id>_%04d.png (RGBA)
  work/<viaje>/overlays/<id>.meta.json con {style, text, duration_s, fps, width, height, suggested_x, suggested_y}

Uso:
  python build_text_overlays.py lower_third "ARMANDO CESPEDES · ZAPOTAL" --duration=4.0
  python build_text_overlays.py title_kinetic "VAMOS AL CIELO" --duration=3.5
  python build_text_overlays.py pull_quote "ESTÁ MUY BONITO" --duration=2.8
  python build_text_overlays.py --batch overlays_spec.json   # multi en un shot
"""
import os, sys, io, argparse, json, math
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

from PIL import Image, ImageDraw, ImageFont

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FONT_TITLE = PROJ / "reference" / "fonts" / "BebasNeue-Regular.ttf"
FONT_BADGE = PROJ / "reference" / "fonts" / "Anton-Regular.ttf"
OUTPUT_DIR_DEFAULT = PROJ / "work" / "overlays"

# Canvas typical
VIDEO_W, VIDEO_H = 1920, 1080


def ease_out_cubic(t):
    return 1 - (1 - t) ** 3


def ease_in_cubic(t):
    return t ** 3


def render_lower_third(text, duration_s=4.0, fps=30, font_size=64, pad=24,
                        bar_color=(20, 20, 24, 230), text_color=(255, 255, 255, 255),
                        accent_color=(255, 200, 60, 255)):
    """Generador de frames (PIL Image RGBA) para un lower-third animado.

    Animation:
      0.0 - 0.4s : bar slides in from left (ease-out cubic)
      0.4 - 0.6s : text fades in
      0.6 - (D-0.5)s : hold
      (D-0.5) - D : bar slides out to right (ease-in cubic)
    """
    font = ImageFont.truetype(str(FONT_TITLE), font_size)
    # Medir texto para definir tamaño barra
    dummy = Image.new("RGBA", (1, 1))
    dd = ImageDraw.Draw(dummy)
    bbox = dd.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    bar_w = text_w + pad * 2
    bar_h = text_h + pad
    accent_w = 6
    canvas_w = bar_w + 80  # margen para slide
    canvas_h = bar_h + 20

    n_frames = int(duration_s * fps)
    t_slide_in = 0.4
    t_text_in = 0.6
    t_slide_out_start = duration_s - 0.5

    for f in range(n_frames):
        t = f / fps
        img = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Calcular bar_x según fase
        if t < t_slide_in:
            p = ease_out_cubic(t / t_slide_in)
            bar_x = int(-bar_w + (bar_w + 0) * p)  # desde -bar_w hasta 0
        elif t > t_slide_out_start:
            p = ease_in_cubic((t - t_slide_out_start) / (duration_s - t_slide_out_start))
            bar_x = int(0 + (canvas_w + 50) * p)  # desde 0 hacia derecha
        else:
            bar_x = 0

        # Dibujar barra principal
        draw.rectangle([bar_x, 0, bar_x + bar_w, bar_h], fill=bar_color)
        # Accent vertical bar izquierda
        draw.rectangle([bar_x, 0, bar_x + accent_w, bar_h], fill=accent_color)

        # Texto (con fade in entre t_slide_in y t_text_in)
        if t > t_slide_in and t < t_slide_out_start:
            if t < t_text_in:
                text_alpha = int(255 * ((t - t_slide_in) / (t_text_in - t_slide_in)))
            else:
                text_alpha = 255
            text_fill = text_color[:3] + (text_alpha,)
            draw.text(
                (bar_x + pad + accent_w, (bar_h - text_h) // 2 - bbox[1]),
                text, font=font, fill=text_fill
            )

        yield img


def render_title_kinetic(text, duration_s=3.5, fps=30, font_size=140,
                          text_color=(255, 255, 255, 255),
                          stroke_color=(0, 0, 0, 240), stroke_w=5):
    """Title char-by-char reveal. Toma reveal_pct del duration_s para revelar."""
    font = ImageFont.truetype(str(FONT_TITLE), font_size)
    dummy = Image.new("RGBA", (1, 1))
    dd = ImageDraw.Draw(dummy)
    bbox = dd.textbbox((0, 0), text, font=font, stroke_width=stroke_w)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    canvas_w = text_w + 40
    canvas_h = text_h + 40

    n_frames = int(duration_s * fps)
    reveal_pct = 0.4  # 40% del tiempo para revelar todo el texto
    fade_out_start = duration_s - 0.5

    n_chars = len(text)
    reveal_end_t = duration_s * reveal_pct

    for f in range(n_frames):
        t = f / fps
        img = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Cuántos chars mostrar
        if t < reveal_end_t:
            n_visible = int(n_chars * (t / reveal_end_t))
        else:
            n_visible = n_chars
        visible_text = text[:max(0, n_visible)]

        # Alpha del whole thing (fade out al final)
        if t > fade_out_start:
            alpha = max(0, int(255 * (1 - (t - fade_out_start) / (duration_s - fade_out_start))))
        else:
            alpha = 255

        if visible_text:
            fill = text_color[:3] + (alpha,)
            stroke = stroke_color[:3] + (alpha,)
            draw.text(
                (20 - bbox[0], 20 - bbox[1]),
                visible_text, font=font, fill=fill,
                stroke_width=stroke_w, stroke_fill=stroke
            )
        yield img


def render_pull_quote(text, duration_s=3.0, fps=30, font_size=90,
                       text_color=(255, 255, 255, 255),
                       stroke_color=(0, 0, 0, 235), stroke_w=4):
    """Pull-quote refinado: fade in suave + fade out, sin char-by-char. Mejor
    kerning que drawtext."""
    font = ImageFont.truetype(str(FONT_TITLE), font_size)
    dummy = Image.new("RGBA", (1, 1))
    dd = ImageDraw.Draw(dummy)
    bbox = dd.textbbox((0, 0), text, font=font, stroke_width=stroke_w)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    canvas_w = text_w + 40
    canvas_h = text_h + 40

    n_frames = int(duration_s * fps)
    fade_in_dur = 0.35
    fade_out_dur = 0.45

    for f in range(n_frames):
        t = f / fps
        img = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        if t < fade_in_dur:
            alpha = int(255 * (t / fade_in_dur))
        elif t > duration_s - fade_out_dur:
            alpha = int(255 * (1 - (t - (duration_s - fade_out_dur)) / fade_out_dur))
            alpha = max(0, alpha)
        else:
            alpha = 255

        if alpha > 0:
            fill = text_color[:3] + (alpha,)
            stroke = stroke_color[:3] + (alpha,)
            draw.text(
                (20 - bbox[0], 20 - bbox[1]),
                text, font=font, fill=fill,
                stroke_width=stroke_w, stroke_fill=stroke
            )
        yield img


STYLES = {
    "lower_third": (render_lower_third, {"suggested_x": 80, "suggested_y": "h-th-80"}),
    "title_kinetic": (render_title_kinetic, {"suggested_x": 80, "suggested_y": 80}),
    "pull_quote": (render_pull_quote, {"suggested_x": "(W-w)/2", "suggested_y": "h-th-180"}),
}


def generate(style, text, duration_s, out_dir, overlay_id, fps=30, **extra):
    out_dir.mkdir(parents=True, exist_ok=True)
    if style not in STYLES:
        raise ValueError(f"style desconocido: {style}. Opciones: {list(STYLES)}")
    func, suggested = STYLES[style]

    frames = list(func(text, duration_s=duration_s, fps=fps, **extra))
    pad = 4
    for i, frame in enumerate(frames):
        frame.save(out_dir / f"{overlay_id}_{i:0{pad}d}.png")
    # Meta
    meta = {
        "overlay_id": overlay_id,
        "style": style,
        "text": text,
        "duration_s": duration_s,
        "fps": fps,
        "n_frames": len(frames),
        "width": frames[0].width if frames else 0,
        "height": frames[0].height if frames else 0,
        "suggested_x": suggested["suggested_x"],
        "suggested_y": suggested["suggested_y"],
        "ffmpeg_overlay_hint": (
            f"movie='{out_dir / (overlay_id + '_%04d.png')}':loop=0,setpts=PTS-STARTPTS[ov{overlay_id}];"
            f"[main][ov{overlay_id}]overlay=x={suggested['suggested_x']}:y={suggested['suggested_y']}:enable='between(t,T_START,T_START+{duration_s})'"
        ),
    }
    meta_path = out_dir / f"{overlay_id}.meta.json"
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding='utf-8')
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("style", nargs="?", choices=list(STYLES) + ["--batch"], help="Estilo del overlay")
    ap.add_argument("text", nargs="?", help="Texto a renderizar")
    ap.add_argument("--duration", type=float, default=3.5, help="Duración en segundos")
    ap.add_argument("--id", default=None, help="ID del overlay (default: derivado del texto)")
    ap.add_argument("--out", default=str(OUTPUT_DIR_DEFAULT), help="Directorio destino")
    ap.add_argument("--font-size", type=int, default=None, help="Override del tamaño de fuente")
    ap.add_argument("--batch", default=None, help="JSON con lista de overlays a generar")
    ap.add_argument("--fps", type=int, default=30)
    args = ap.parse_args()

    out_dir = Path(args.out)

    if args.batch:
        spec = json.loads(Path(args.batch).read_text(encoding='utf-8'))
        for i, item in enumerate(spec):
            oid = item.get("id", f"o{i:03d}")
            extra = {}
            if item.get("font_size"):
                extra["font_size"] = item["font_size"]
            meta = generate(item["style"], item["text"], item.get("duration_s", 3.5), out_dir, oid, fps=args.fps, **extra)
            print(f"  {meta['overlay_id']:<8}  {meta['style']:<15}  {meta['n_frames']}f  {meta['width']}x{meta['height']}  \"{meta['text'][:40]}\"")
        return

    if not args.style or not args.text:
        ap.print_help()
        sys.exit(1)

    overlay_id = args.id or "ov_" + "".join(c if c.isalnum() else "_" for c in args.text[:20]).strip("_").lower()
    extra = {}
    if args.font_size:
        extra["font_size"] = args.font_size
    meta = generate(args.style, args.text, args.duration, out_dir, overlay_id, fps=args.fps, **extra)
    print(f"[OK] {meta['n_frames']} frames en {out_dir/overlay_id}_*.png")
    print(f"     {meta['width']}x{meta['height']}, {meta['duration_s']}s @ {args.fps}fps")
    print(f"     Hint ffmpeg: {meta['ffmpeg_overlay_hint']}")


if __name__ == "__main__":
    main()
