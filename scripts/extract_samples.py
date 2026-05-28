"""Extrae un frame de muestra de cada clip a 320x180 para validar orientacion.

Uso:
  python scripts/extract_samples.py projects/<viaje>
"""
import os, sys, json, subprocess, io, argparse
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", help="Path al proyecto (projects/<viaje>)")
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()

FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
RAW_DIR = str(PROJECT_DIR / "raw")
OUT_DIR = str(PROJECT_DIR / "work" / "samples_raw")
os.makedirs(OUT_DIR, exist_ok=True)

# Cargar rotation map
with open(str(PROJECT_DIR / "work" / "rotation.json"), 'r') as f:
    rot = json.load(f)

videos = sorted(f for f in os.listdir(RAW_DIR) if f.lower().endswith('.mp4'))
print(f"Extrayendo {len(videos)} thumbnails (raw, sin auto-rotate)...")

for name in videos:
    path = os.path.join(RAW_DIR, name)
    base = name.replace('.MP4','').replace('.mp4','')
    out = os.path.join(OUT_DIR, f"{base}.jpg")
    if os.path.exists(out): continue
    # -noautorotate -> ignora la metadata, vemos los pixeles crudos como estan en el archivo
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
           "-noautorotate", "-ss", "3", "-i", path,
           "-vframes", "1", "-vf", "scale=320:180",
           "-q:v", "5", out]
    subprocess.run(cmd, capture_output=True)
    r = rot.get(name, 0)
    print(f"  {name} (meta rot={r}°) -> {os.path.basename(out)}")

print(f"\nDone: {OUT_DIR}")
