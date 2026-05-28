"""Detecta orientacion por vision (brillo mitad superior vs inferior).
Para cada clip extrae 3 frames a distintos tiempos y vota.

Uso:
  python scripts/detect_orientation_cv.py projects/<viaje>
  python scripts/detect_orientation_cv.py                  # legacy: raw/ ROOT
"""
import os, sys, json, subprocess, io, argparse
from pathlib import Path
import cv2, numpy as np
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
FFPROBE = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffprobe.exe"

_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", nargs="?", default=str(PROJ))
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()
RAW_DIR = str(PROJECT_DIR / "raw")
TMP_DIR = str(PROJECT_DIR / "work" / "orient_frames")
OUT = str(PROJECT_DIR / "work" / "orientation_cv.json")
os.makedirs(TMP_DIR, exist_ok=True)

with open(PROJECT_DIR / "work" / "rotation.json") as f:
    meta_rot = json.load(f)

videos = sorted(f for f in os.listdir(RAW_DIR) if f.lower().endswith('.mp4'))
result = {}

def is_upside_down(img):
    """Devuelve True si la mitad inferior es mas brillante (probable cielo abajo)."""
    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # Considerar tercios para evitar zona central (manubrio)
    top = gray[:h//3, :].mean()
    bot = gray[2*h//3:, :].mean()
    diff = bot - top  # positivo => abajo mas brillante => upside down
    return diff > 5, top, bot

for name in videos:
    path = os.path.join(RAW_DIR, name)
    base = name.replace('.MP4','').replace('.mp4','')
    # Sacar duracion
    try:
        d = float(subprocess.run([FFPROBE, "-v","error","-show_entries","format=duration","-of","csv=p=0", path],
                                 capture_output=True, text=True).stdout.strip())
    except: d = 10.0
    # Extraer 3 frames: 20%, 50%, 80% de la duracion
    timestamps = [max(1, d*0.2), d*0.5, min(d-1, d*0.8)]
    votes_upsidedown = 0
    samples = []
    for i, ts in enumerate(timestamps):
        out_jpg = os.path.join(TMP_DIR, f"{base}_t{i}.jpg")
        if not os.path.exists(out_jpg):
            subprocess.run([FFMPEG, "-y", "-hide_banner","-loglevel","error",
                            "-noautorotate","-ss", f"{ts:.2f}","-i", path,
                            "-vframes","1","-vf","scale=320:180","-q:v","5", out_jpg],
                           capture_output=True)
        img = cv2.imread(out_jpg)
        if img is None: continue
        flipped, top, bot = is_upside_down(img)
        samples.append({"t": round(ts,1), "top_brightness": float(round(top,1)),
                        "bot_brightness": float(round(bot,1)), "upside_down": bool(flipped)})
        if flipped: votes_upsidedown += 1

    # Decision: mayoria de votos
    is_up = votes_upsidedown >= 2
    expected_180 = meta_rot.get(name, 0) == -180
    agrees = (is_up == expected_180)
    result[name] = {
        "meta_rotation": int(meta_rot.get(name, 0)),
        "cv_upside_down": bool(is_up),
        "votes_up": int(votes_upsidedown),
        "agrees_with_metadata": bool(agrees),
        "samples": samples,
    }
    mark = "OK " if agrees else "??!"
    print(f"{mark} {name}  meta={meta_rot.get(name,0):>4}°  cv_upside_down={is_up}  votes={votes_upsidedown}/3")

# Resumen
cv_up = sum(1 for v in result.values() if v["cv_upside_down"])
disagrees = sum(1 for v in result.values() if not v["agrees_with_metadata"])
print()
print(f"Total: {len(result)} clips")
print(f"Por vision (mayoria 2/3): {cv_up} upside-down, {len(result)-cv_up} ok")
print(f"Discrepancias con metadata: {disagrees}")

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(result, f, indent=2)
print(f"Guardado: {OUT}")
