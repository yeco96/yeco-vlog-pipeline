"""Extrae GPX de cada clip y arma master con lat,lon,timestamp,speed,clip_name.

Uso:
  python scripts/extract_gps_batch.py projects/<viaje>
  python scripts/extract_gps_batch.py                   # legacy: raw/ ROOT
"""
import os, sys, json, subprocess, io, argparse
from pathlib import Path
import xml.etree.ElementTree as ET
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PROJ = Path(r"C:\Users\Usuario\Videos\video")
GOPROGPX = str(PROJ / ".venv" / "Scripts" / "gopro-to-gpx.py")
FFMPEG_DIR = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin"

_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", nargs="?", default=str(PROJ))
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()
RAW_DIR = str(PROJECT_DIR / "raw")
GPX_DIR = str(PROJECT_DIR / "work" / "gpx")
OUT = str(PROJECT_DIR / "work" / "gps_track.json")
os.makedirs(GPX_DIR, exist_ok=True)

env = os.environ.copy()
env["PATH"] = FFMPEG_DIR + os.pathsep + env["PATH"]

videos = sorted(f for f in os.listdir(RAW_DIR) if f.lower().endswith('.mp4'))
master = {"clips": {}}
total_points = 0
clips_with_gps = 0

NS = "{http://www.topografix.com/GPX/1/1}"

for i, name in enumerate(videos, 1):
    base = name.replace('.MP4','').replace('.mp4','')
    gpx_path = os.path.join(GPX_DIR, f"{base}.gpx")
    if not os.path.exists(gpx_path):
        r = subprocess.run([sys.executable, GOPROGPX,
                            os.path.join(RAW_DIR, name), gpx_path],
                           capture_output=True, text=True, env=env)
        if r.returncode != 0:
            print(f"[{i:2}/{len(videos)}] {name} ERROR: {r.stderr[:80]}")
            master["clips"][name] = {"error": r.stderr[:200]}
            continue
    # Parse GPX
    try:
        tree = ET.parse(gpx_path)
        root = tree.getroot()
        pts = []
        for trkpt in root.iter(f"{NS}trkpt"):
            lat = float(trkpt.get("lat"))
            lon = float(trkpt.get("lon"))
            ele = trkpt.find(f"{NS}ele")
            t = trkpt.find(f"{NS}time")
            elev = float(ele.text) if ele is not None else None
            ts = t.text if t is not None else None
            pts.append({"lat": lat, "lon": lon, "elev": elev, "time": ts})
        master["clips"][name] = {"points": len(pts), "first": pts[0] if pts else None, "last": pts[-1] if pts else None}
        total_points += len(pts)
        if pts: clips_with_gps += 1
        print(f"[{i:2}/{len(videos)}] {name}  {len(pts)} pts")
    except Exception as e:
        print(f"[{i:2}/{len(videos)}] {name}  PARSE ERR: {e}")
        master["clips"][name] = {"error": str(e)}

print()
print(f"Clips con GPS: {clips_with_gps}/{len(videos)}")
print(f"Total puntos: {total_points}")

# Bounding box global
all_pts = []
for name, info in master["clips"].items():
    if "first" in info and info.get("first"):
        all_pts.append(info["first"])
        all_pts.append(info["last"])
if all_pts:
    lats = [p["lat"] for p in all_pts]
    lons = [p["lon"] for p in all_pts]
    master["bbox"] = {"lat_min": min(lats), "lat_max": max(lats),
                       "lon_min": min(lons), "lon_max": max(lons)}
    print(f"Bounding box: lat [{min(lats):.5f}, {max(lats):.5f}]  lon [{min(lons):.5f}, {max(lons):.5f}]")

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(master, f, ensure_ascii=False, indent=2)
print(f"Guardado: {OUT}")
