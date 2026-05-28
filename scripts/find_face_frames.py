r"""Detecta frames con cara visible en los clips de un proyecto.

Por qué importa: OBJETIVO § 6.5 ("thumbnail con cara + texto 3 palabras") es
una decisión editorial del canal, pero `generate_thumbnail_variants.py` y
`generate_final_thumbnail.py` están hardcodeados para montana (clip + tiempo
fijo). Este helper te da los CANDIDATOS — frames donde hay cara — para que
los uses como base de thumbnail.

Usa cv2 Haar Cascade (frontal + profile face). Free, sin descarga.

Output:
  projects/<viaje>/work/face_frames/
    ├── <CLIP>_<sec>_<score>.jpg   (frame con cara extraída + LUT aplicado)
    └── face_index.json            (ranking por face_score + brillo + paisaje)

Por cada clip:
  - Sample 1 frame cada 3s
  - Detect faces (Haar Cascade)
  - Score: face_size_pct + brightness + edge_density (composición)
  - Si hay >=1 cara con size >5% del frame → guardar candidato

Uso:
  python scripts/find_face_frames.py projects/<viaje>
  python scripts/find_face_frames.py projects/<viaje> --top=10
"""
import os, sys, json, io, argparse, subprocess
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

import cv2
import numpy as np

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
LUT_PATH = PROJ / "reference" / "luts" / "yecoCR_Orange_and_teal.cube"


def lut_escape(p):
    return str(p).replace("\\", "/").replace(":", "\\:")


def load_orientation(work_dir):
    f = work_dir / "orientation_final.json"
    if not f.exists():
        return {}
    return json.loads(f.read_text(encoding='utf-8'))


def extract_frame(media_path, t_s, out_path, rotate180):
    """Extrae 1 frame a t_s con rotación + LUT. Devuelve True si OK."""
    rot = "transpose=2,transpose=2," if rotate180 else ""
    vf = f"{rot}scale=1920:1080,lut3d='{lut_escape(LUT_PATH)}'"
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-noautorotate", "-ss", f"{t_s:.2f}",
        "-i", str(media_path),
        "-vframes", "1", "-vf", vf,
        "-q:v", "3",
        str(out_path),
    ]
    r = subprocess.run(cmd, capture_output=True)
    return r.returncode == 0 and out_path.exists()


def score_frame(img_path, face_cascade, profile_cascade):
    """Devuelve dict con face_score + composition metrics, o None si sin cara."""
    img = cv2.imread(str(img_path))
    if img is None:
        return None
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape

    # Detect frontal + profile faces
    faces_front = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))
    faces_side = profile_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))

    all_faces = list(faces_front) + list(faces_side)
    if not all_faces:
        return None

    # Best face = más grande
    biggest = max(all_faces, key=lambda f: f[2] * f[3])
    fx, fy, fw, fh = biggest
    face_pct = (fw * fh) / (w * h) * 100

    # Score: cara grande = bueno, brillo razonable = bueno
    brightness = float(gray.mean())
    contrast = float(gray.std())

    # Composición: cara en regla de los tercios = bonus
    cx = fx + fw / 2
    cy = fy + fh / 2
    third_x = abs(cx / w - 1/3) < 0.15 or abs(cx / w - 2/3) < 0.15
    third_y = abs(cy / h - 1/3) < 0.15 or abs(cy / h - 2/3) < 0.15
    composition_bonus = 10 if (third_x and third_y) else 0

    # Penalty si cara muy chica (<3%) o muy grande (>30%) o muy oscura/quemada
    size_score = 0
    if 3 < face_pct < 30:
        size_score = min(100, face_pct * 5)
    bright_score = 100 - abs(brightness - 130) * 0.6  # ideal ~130
    contrast_score = min(100, contrast)

    total = 0.4 * size_score + 0.3 * bright_score + 0.2 * contrast_score + composition_bonus
    return {
        "face_count": len(all_faces),
        "face_pct": round(face_pct, 1),
        "face_pos_pct": (round(cx / w, 2), round(cy / h, 2)),
        "brightness": round(brightness, 1),
        "contrast": round(contrast, 1),
        "score": round(total, 1),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--top", type=int, default=10, help="Top N candidatos a reportar (default 10)")
    ap.add_argument("--sample-every-s", type=float, default=3.0)
    args = ap.parse_args()

    pd = Path(args.project_dir).resolve()
    work = pd / "work"
    raw_dir = pd / "raw"
    out_dir = work / "face_frames"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Cargar Haar Cascades (incluidos en cv2)
    haar_dir = Path(cv2.__file__).parent / "data"
    face_cascade = cv2.CascadeClassifier(str(haar_dir / "haarcascade_frontalface_default.xml"))
    profile_cascade = cv2.CascadeClassifier(str(haar_dir / "haarcascade_profileface.xml"))
    if face_cascade.empty() or profile_cascade.empty():
        print(f"[ERR] No se pudieron cargar Haar Cascades de {haar_dir}")
        sys.exit(1)

    # Inventory para iterar clips
    inv = json.loads((work / "inventory.json").read_text(encoding='utf-8'))
    orient = load_orientation(work)

    candidates = []
    n_clips = len(inv["clips"])
    print(f"Escaneando {n_clips} clips para frames con cara...")
    print(f"  (sample cada {args.sample_every_s}s, output a {out_dir})")
    print()

    for i, clip in enumerate(inv["clips"], 1):
        name = clip["name"]
        duration = clip.get("duration_s", 0)
        rot = orient.get(name, {}).get("final_flip", False)
        clip_path = raw_dir / name
        if not clip_path.exists():
            continue

        t = 0.5
        n_with_face = 0
        while t < duration:
            tmp_frame = out_dir / f"_tmp_{name.replace('.MP4','')}_{int(t)}.jpg"
            if not extract_frame(clip_path, t, tmp_frame, rot):
                t += args.sample_every_s
                continue
            sc = score_frame(tmp_frame, face_cascade, profile_cascade)
            if sc and sc["score"] >= 40:
                # Mantener este frame
                final_name = f"{name.replace('.MP4','')}_{int(t)}_s{int(sc['score'])}.jpg"
                final_path = out_dir / final_name
                tmp_frame.rename(final_path)
                candidates.append({"clip": name, "t_s": t, "frame_path": str(final_path), **sc})
                n_with_face += 1
            else:
                tmp_frame.unlink(missing_ok=True)
            t += args.sample_every_s
        if i % 10 == 0:
            print(f"  [{i}/{n_clips}] procesados — {len(candidates)} candidatos hasta acá")

    candidates.sort(key=lambda x: -x["score"])
    index_path = out_dir / "face_index.json"
    index_path.write_text(json.dumps({"top": candidates[:args.top * 2], "total": len(candidates)},
                                     ensure_ascii=False, indent=2), encoding='utf-8')

    print()
    print(f"=== Resultados ===")
    print(f"  Total candidatos con cara: {len(candidates)}")
    print(f"  Top {args.top} para thumbnail:")
    print()
    print(f"  {'#':<3}{'clip':<14}{'t':>5}  {'score':>6}  {'face%':>6}  {'bright':>6}  pos")
    for i, c in enumerate(candidates[:args.top], 1):
        mmss = f"{int(c['t_s']//60)}:{int(c['t_s']%60):02d}"
        pos = f"{c['face_pos_pct'][0]},{c['face_pos_pct'][1]}"
        print(f"  {i:<3}{c['clip']:<14}{mmss:>5}  {c['score']:>6.1f}  {c['face_pct']:>5.1f}%  {c['brightness']:>6.1f}  {pos}")
    print()
    print(f"  Frames en: {out_dir}/")
    print(f"  Index JSON: {index_path}")
    print()
    print(f"Próximo paso: elegir 2-3 candidatos top, usar como base para thumbnail")
    print(f"  (cara + texto 3 palabras grande, micro-conflicto, ver OBJETIVO § 6.5)")


if __name__ == "__main__":
    main()
