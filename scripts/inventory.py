"""Inventario completo de clips: duracion, resolucion, fps, bitrate, audio, GPS.

Uso:
  python scripts/inventory.py projects/<viaje>   # per-project (preferido)
  python scripts/inventory.py                    # legacy: lee raw/ ROOT
"""
import os, sys, json, subprocess, io, argparse
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFPROBE = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffprobe.exe"

_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", nargs="?", default=str(PROJ),
                 help="Path al proyecto (default: PROJ ROOT)")
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()
RAW_DIR = str(PROJECT_DIR / "raw")
OUT = str(PROJECT_DIR / "work" / "inventory.json")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
print(f"Project: {PROJECT_DIR}  |  RAW: {RAW_DIR}")

videos = sorted(f for f in os.listdir(RAW_DIR) if f.lower().endswith('.mp4'))
print(f"Analizando {len(videos)} clips...")

inv = []
total_dur = 0
for i, name in enumerate(videos, 1):
    path = os.path.join(RAW_DIR, name)
    # streams + format + tags (incluye GoPro metadata)
    r = subprocess.run([FFPROBE, "-v", "error", "-print_format", "json",
                        "-show_format", "-show_streams", path],
                       capture_output=True, text=True, encoding='utf-8', errors='ignore')
    if r.returncode != 0:
        print(f"[{i:2}/{len(videos)}] {name} FFPROBE ERROR")
        continue
    data = json.loads(r.stdout)
    fmt = data.get("format", {})
    streams = data.get("streams", [])
    vstream = next((s for s in streams if s.get("codec_type") == "video"), {})
    astream = next((s for s in streams if s.get("codec_type") == "audio"), {})
    dstream = next((s for s in streams if s.get("codec_tag_string") in ("gpmd","GPMF","gpmf")), {})
    fr = vstream.get("r_frame_rate","0/1")
    try: num,den = fr.split("/"); fps = round(int(num)/int(den), 2) if int(den) else 0
    except: fps = 0
    dur = float(fmt.get("duration", 0))
    total_dur += dur
    entry = {
        "name": name,
        "size_mb": round(int(fmt.get("size", 0))/1024/1024, 1),
        "duration_s": round(dur, 2),
        "width": vstream.get("width"),
        "height": vstream.get("height"),
        "fps": fps,
        "vcodec": vstream.get("codec_name"),
        "vbitrate_mbps": round(int(vstream.get("bit_rate", 0))/1_000_000, 1) if vstream.get("bit_rate") else None,
        "acodec": astream.get("codec_name"),
        "achannels": astream.get("channels"),
        "has_gpmd": bool(dstream),
        "creation_time": fmt.get("tags", {}).get("creation_time"),
    }
    inv.append(entry)
    mmss = f"{int(dur//60)}:{int(dur%60):02d}"
    gpmd = "GPS" if entry["has_gpmd"] else "   "
    print(f"[{i:2}/{len(videos)}] {name}  {mmss}  {entry['width']}x{entry['height']}@{fps}  {entry['size_mb']}MB  {gpmd}")

print()
print(f"Total clips: {len(inv)}")
print(f"Duracion total: {int(total_dur//60)} min {int(total_dur%60)}s  ({total_dur/3600:.2f} hrs)")
print(f"Tamaño total: {sum(e['size_mb'] for e in inv)/1024:.1f} GB")
with_gps = sum(1 for e in inv if e["has_gpmd"])
print(f"Clips con GPS metadata: {with_gps}/{len(inv)}")

# Resumen por resolucion
from collections import Counter
res = Counter(f"{e['width']}x{e['height']}@{e['fps']}" for e in inv)
print()
print("Resoluciones encontradas:")
for r, c in res.most_common(): print(f"  {r}: {c} clips")

# Resumen por fecha de creacion
dates = Counter((e["creation_time"] or "?")[:10] for e in inv)
print()
print("Fechas de creacion:")
for d, c in dates.most_common(): print(f"  {d}: {c} clips")

with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"total_clips": len(inv), "total_duration_s": total_dur, "clips": inv}, f, ensure_ascii=False, indent=2)
print(f"\nGuardado en: {OUT}")
