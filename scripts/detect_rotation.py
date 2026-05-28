"""Detecta rotacion de cada clip (GoPro metadata side_data displaymatrix).

Uso:
  python scripts/detect_rotation.py projects/<viaje>   # per-project
  python scripts/detect_rotation.py                    # legacy: raw/ ROOT
"""
import os, sys, json, subprocess, io, argparse
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFPROBE = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffprobe.exe"

_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", nargs="?", default=str(PROJ))
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()
RAW_DIR = str(PROJECT_DIR / "raw")
OUT = str(PROJECT_DIR / "work" / "rotation.json")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
print(f"Project: {PROJECT_DIR}")

videos = sorted(f for f in os.listdir(RAW_DIR) if f.lower().endswith('.mp4'))
result = {}
rotated_count = 0

for name in videos:
    path = os.path.join(RAW_DIR, name)
    # show_side_data captura displaymatrix de rotacion
    r = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=index:stream_side_data=rotation,displaymatrix:stream_tags=rotate",
                        "-print_format", "json", path],
                       capture_output=True, text=True, encoding='utf-8', errors='ignore')
    data = json.loads(r.stdout) if r.returncode == 0 else {}
    streams = data.get("streams", [{}])
    s = streams[0] if streams else {}
    rotation = None
    # buscar en side_data_list
    for sd in s.get("side_data_list", []):
        if "rotation" in sd:
            rotation = int(sd["rotation"])
            break
    # fallback: tag rotate
    if rotation is None:
        rt = s.get("tags", {}).get("rotate")
        if rt is not None:
            rotation = int(rt)
    if rotation is None: rotation = 0
    result[name] = rotation
    is_rotated = rotation != 0
    if is_rotated: rotated_count += 1
    marker = f"  ROT {rotation:>4}°" if is_rotated else "   OK         "
    print(f"{name}{marker}")

with open(OUT, "w", encoding='utf-8') as f:
    json.dump(result, f, indent=2)

print()
print(f"Total: {len(videos)} clips | con rotacion no-0: {rotated_count}")
# Distribucion
from collections import Counter
dist = Counter(result.values())
for rot, cnt in sorted(dist.items()):
    print(f"  Rotacion {rot}°: {cnt} clips")
print(f"\nGuardado en: {OUT}")
