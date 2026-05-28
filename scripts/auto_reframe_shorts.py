"""Convierte horizontal 1920x1080 → vertical 1080x1920 con auto-reframe
inteligente que sigue el centro de acción (motion centroid).

Mejor que convert_to_shorts.py (blur background) porque el sujeto queda centrado
en la pantalla vertical en lugar de aparecer pequeño con barras borrosas.

Estrategia:
  1. Pasada cv2: cada 0.5s sample 2 frames consecutivas, compute frame_diff,
     encuentra centroide de alta varianza (donde "pasa algo")
  2. Smooth trayectoria con EMA (alpha=0.3) para evitar jitter
  3. Clip centroide al rango [540, W-540] (crop=1080 wide cabe)
  4. Genera expresión ffmpeg crop=1080:1080:x=<if-chain>:y=0
  5. Render con ffmpeg, output 1080x1920 (extra padding negro arriba/abajo
     para mantener aspect 9:16). Alternativa: crop=1080:1920 con yfit pero
     1080 horizontal solo da 1080 vertical max — necesitamos padding.

Para 9:16 desde 16:9 source de 1080p:
  - 1080:1920 crop NO existe en el source — solo hay 1080 alto disponible
  - Solución: crop 1080:1080 (cuadrado siguiendo acción), luego pad arriba y
    abajo a 1080:1920 (con fondo blur de la misma parte)
  - O: crop con altura mayor escalando: 1920:1080 → crop 607x1080 → scale to
    1080x1920. NO — eso es de regreso al "video horizontal en vertical".
  - Mejor: crop 1080x1080 centrado en acción + pad blur a 1080x1920

Uso:
  python auto_reframe_shorts.py <input.mp4> [output.mp4]
  python auto_reframe_shorts.py <input.mp4> --no-blur     # bordes negros
  python auto_reframe_shorts.py <input.mp4> --sample-s=0.3 # sample cada 0.3s
"""
import os, sys, io, argparse, subprocess, json
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

import numpy as np
import cv2

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"

CROP_W = 1080  # cuadrado horizontal antes del pad


def analyze_motion_centroids(video_path, sample_s=0.5):
    """Para cada sample_s segundos, devuelve (t, cx) donde cx es el centroide
    horizontal de la zona con mayor movimiento entre frames consecutivas."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"No pude abrir {video_path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    frame_step = max(1, int(fps * sample_s))

    print(f"  Video: {w}x{h} @ {fps:.1f}fps, {n_frames} frames ({n_frames/fps:.1f}s)")
    print(f"  Sample step: {frame_step} frames ({sample_s}s)")

    centroids = []  # [(t_s, cx)]
    prev_gray = None
    f_idx = 0

    while True:
        cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
        ret, frame = cap.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.resize(gray, (w // 4, h // 4))  # downsample 4x para speed

        if prev_gray is not None:
            diff = cv2.absdiff(gray, prev_gray)
            # Threshold para quedarnos solo con motion real
            _, mask = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
            # Moments para centroide
            M = cv2.moments(mask)
            if M["m00"] > 100:  # algo de motion
                cx_small = M["m10"] / M["m00"]
                cx = int(cx_small * 4)  # escalar de vuelta
            else:
                cx = w // 2  # sin motion → centro
            centroids.append((f_idx / fps, cx))

        prev_gray = gray
        f_idx += frame_step

    cap.release()
    return centroids, w, h, fps


def smooth_trajectory(centroids, alpha=0.3, w_src=1920):
    """Aplica EMA + clip al rango válido para crop=1080 wide.
       Devuelve [(t_s, cx_smooth)]."""
    if not centroids:
        return []
    half_crop = CROP_W // 2
    x_min, x_max = half_crop, w_src - half_crop
    smoothed = []
    cx_prev = centroids[0][1]
    for t, cx in centroids:
        cx_s = alpha * cx + (1 - alpha) * cx_prev
        cx_s = max(x_min, min(x_max, cx_s))
        smoothed.append((t, cx_s))
        cx_prev = cx_s
    return smoothed


def build_crop_x_expr(smoothed):
    """Construye expresión if() encadenada para crop=x parámetro."""
    if not smoothed:
        return "(in_w-1080)/2"
    # Ordenado por tiempo. Cada segmento: if(lt(t,t_i), x_i-540, ...)
    # x del crop = cx - CROP_W/2
    half = CROP_W // 2
    expr = str(int(smoothed[-1][1] - half))  # default = último valor
    for t, cx in reversed(smoothed[:-1]):
        x_left = int(cx - half)
        expr = f"if(lt(t,{t:.2f}),{x_left},{expr})"
    return expr


def render(input_path, output_path, crop_expr, use_blur=True):
    """Renderiza vertical 1080x1920: crop 1080x1080 siguiendo acción +
    pad arriba/abajo (negro o blur del centro)."""
    if use_blur:
        # Fondo: source completo escalado a 1080x1920 + blur fuerte
        # Foreground: crop 1080x1080 siguiendo acción, centrado vertical
        fc = (
            f"[0:v]split=2[bg][fg];"
            f"[bg]scale=1080:1920:force_original_aspect_ratio=increase,"
            f"crop=1080:1920,boxblur=20:1,eq=brightness=-0.15[bgblur];"
            f"[fg]crop=1080:1080:x='{crop_expr}':y=0[fgcrop];"
            f"[bgblur][fgcrop]overlay=0:(H-h)/2[vout]"
        )
    else:
        # Sin blur: crop 1080x1080 + pad negro arriba/abajo
        fc = (
            f"[0:v]crop=1080:1080:x='{crop_expr}':y=0,"
            f"pad=1080:1920:0:(1920-ih)/2:black[vout]"
        )

    fc_file = PROJ / "work" / "auto_reframe_filter.txt"
    fc_file.parent.mkdir(exist_ok=True)
    fc_file.write_text(fc, encoding='utf-8')

    cmd = [
        FFMPEG, "-y", "-hide_banner", "-stats", "-i", str(input_path),
        "-/filter_complex", str(fc_file),
        "-map", "[vout]", "-map", "0:a?",
        "-c:v", "libx264", "-preset", "medium", "-crf", "26",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        str(output_path),
    ]
    print(f"  filter_complex chars: {len(fc)}")
    r = subprocess.run(cmd)
    return r.returncode == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", help="MP4 horizontal 1920x1080")
    ap.add_argument("output", nargs="?", default=None, help="MP4 vertical 1080x1920 (default: <input>_smart_vertical.mp4)")
    ap.add_argument("--sample-s", type=float, default=0.5, help="Cada cuánto samplea motion (default 0.5s)")
    ap.add_argument("--alpha", type=float, default=0.3, help="EMA smoothing alpha (default 0.3, más bajo = más suave)")
    ap.add_argument("--no-blur", action="store_true", help="Bordes negros en lugar de blur")
    ap.add_argument("--debug", action="store_true", help="Solo análisis, no render")
    args = ap.parse_args()

    inp = Path(args.input)
    if not inp.exists():
        print(f"[ERR] No existe: {inp}")
        sys.exit(1)
    out = Path(args.output) if args.output else inp.with_name(inp.stem + "_smart_vertical.mp4")

    print(f"Input:  {inp}")
    print(f"Output: {out}")
    print()
    print("=== Análisis de motion ===")
    centroids, w, h, fps = analyze_motion_centroids(inp, args.sample_s)
    print(f"  {len(centroids)} samples")
    if not centroids:
        print("  [ERR] No detecté motion")
        sys.exit(1)
    cx_vals = [c for _, c in centroids]
    print(f"  cx rango: {min(cx_vals)} - {max(cx_vals)}  (centro={w//2})")

    print()
    print("=== Smoothing ===")
    smoothed = smooth_trajectory(centroids, args.alpha, w)
    print(f"  Smoothed: {len(smoothed)} puntos")

    crop_expr = build_crop_x_expr(smoothed)
    print(f"  Expression chars: {len(crop_expr)}")

    if args.debug:
        # Imprimir trayectoria
        print()
        print("=== Trayectoria (t, cx_raw, cx_smooth) ===")
        for (t, raw), (_, sm) in zip(centroids[:20], smoothed[:20]):
            print(f"  {t:5.2f}s  raw={raw:5.0f}  smooth={sm:5.0f}")
        if len(centroids) > 20:
            print(f"  ... ({len(centroids)-20} más)")
        return

    print()
    print("=== Render ===")
    ok = render(inp, out, crop_expr, use_blur=not args.no_blur)
    if ok and out.exists():
        size_mb = out.stat().st_size / 1024 / 1024
        print(f"\n[DONE] {out} ({size_mb:.1f} MB)")
    else:
        print(f"\n[ERR] render falló")
        sys.exit(2)


if __name__ == "__main__":
    main()
