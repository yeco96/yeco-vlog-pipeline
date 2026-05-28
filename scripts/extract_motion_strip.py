"""Extrae 8 frames distribuidos por clip y arma una "tira visual" que me permite
(a Claude) ver la evolución temporal del clip en una sola imagen.

Output: work/strips/<clip>.jpg
Por clip: 8 frames 320x180 horizontales = strip de 2560x180.
Con labels de timestamp debajo de cada frame.
"""
import os, sys, json, subprocess, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import cv2
import numpy as np

import argparse
from pathlib import Path
_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", help="Path al proyecto (projects/<viaje>)")
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()
RAW_DIR = str(PROJECT_DIR / "raw")
WORK_DIR = str(PROJECT_DIR / "work")
STRIP_DIR = os.path.join(WORK_DIR, "strips")
os.makedirs(STRIP_DIR, exist_ok=True)

FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")

# Cargar mapa de rotación si existe
orient_path = os.path.join(WORK_DIR, "orientation_final.json")
orient = {}
if os.path.exists(orient_path):
    with open(orient_path, encoding='utf-8') as f:
        orient = json.load(f)

def get_duration(path):
    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    try: return float(r.stdout.strip())
    except: return 0

def extract_frame(path, t_sec, rotate180):
    """Extrae un frame y devuelve numpy array."""
    tmp = os.path.join(WORK_DIR, "_tmp_frame.jpg")
    vf = "scale=320:180"
    if rotate180:
        vf = "transpose=2,transpose=2," + vf
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-noautorotate", "-ss", str(t_sec),
                    "-i", path, "-vframes", "1", "-vf", vf, tmp],
                   capture_output=True)
    if not os.path.exists(tmp): return None
    img = cv2.imread(tmp)
    os.remove(tmp)
    return img

N_FRAMES = 8
TW, TH = 320, 180
LABEL_H = 28
PAD = 4

videos = sorted(f for f in os.listdir(RAW_DIR) if f.lower().endswith('.mp4'))
print(f"Generando motion strips para {len(videos)} clips...")

for i, name in enumerate(videos, 1):
    path = os.path.join(RAW_DIR, name)
    dur = get_duration(path)
    if dur < 2: continue
    rot180 = orient.get(name, {}).get("final_flip", False)

    # 8 timestamps distribuidos (no inicio ni fin extremos)
    timestamps = np.linspace(dur*0.05, dur*0.95, N_FRAMES)

    strip_w = (TW + PAD) * N_FRAMES - PAD
    strip_h = TH + LABEL_H
    strip = np.full((strip_h, strip_w, 3), 30, dtype=np.uint8)

    for j, t in enumerate(timestamps):
        img = extract_frame(path, t, rot180)
        if img is None:
            img = np.zeros((TH, TW, 3), dtype=np.uint8)
        x = j * (TW + PAD)
        strip[:TH, x:x+TW] = img
        # Label: tiempo en mm:ss
        mm, ss = divmod(int(t), 60)
        cv2.putText(strip, f"{mm:02d}:{ss:02d}", (x+4, TH+20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1, cv2.LINE_AA)

    out = os.path.join(STRIP_DIR, f"{name.replace('.MP4','').replace('.mp4','')}.jpg")
    cv2.imwrite(out, strip, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
    if i % 10 == 0:
        print(f"  [{i}/{len(videos)}] done")

print(f"\n✓ Strips en: {STRIP_DIR}")
