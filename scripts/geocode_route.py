"""Reverse-geocode puntos significativos de la ruta para identificar lugares.

Uso:
  python scripts/geocode_route.py projects/<viaje>
  python scripts/geocode_route.py                       # legacy: work/ ROOT
"""
import os, sys, json, time, io, glob, argparse
from pathlib import Path
import xml.etree.ElementTree as ET
import urllib.request, urllib.parse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", nargs="?", default=str(PROJ))
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()
GPX_DIR = str(PROJECT_DIR / "work" / "gpx")
OUT = str(PROJECT_DIR / "work" / "geocode.json")
NS = "{http://www.topografix.com/GPX/1/1}"

UA = "VlogMotoYecoCR/1.0 (soporte@tarrazoft.com)"

def reverse_geocode(lat, lon):
    url = f"https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat={lat}&lon={lon}&zoom=12&accept-language=es"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read())

# Coleccionar 1 punto por clip
points = []
for gpx in sorted(glob.glob(os.path.join(GPX_DIR, "*.gpx"))):
    name = os.path.basename(gpx).replace(".gpx","")
    tree = ET.parse(gpx)
    for trkpt in tree.iter(f"{NS}trkpt"):
        lat = float(trkpt.get("lat")); lon = float(trkpt.get("lon"))
        points.append((name, lat, lon))
        break  # solo el primero por clip

print(f"Geocoding {len(points)} puntos (1 por clip)... (rate limit Nominatim 1/s)")

results = {}
for i, (name, lat, lon) in enumerate(points):
    try:
        d = reverse_geocode(lat, lon)
        addr = d.get("address", {})
        place = (addr.get("city") or addr.get("town") or addr.get("village")
                 or addr.get("hamlet") or addr.get("suburb") or addr.get("municipality")
                 or addr.get("county") or "?")
        admin = addr.get("state") or addr.get("region") or ""
        results[name] = {"lat": lat, "lon": lon, "place": place, "admin": admin,
                          "display": d.get("display_name","")}
        print(f"  {name}  {place} / {admin}")
    except Exception as e:
        print(f"  {name}  ERROR {e}")
        results[name] = {"lat": lat, "lon": lon, "error": str(e)}
    time.sleep(1.1)  # rate limit politico

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

# Resumen de lugares unicos visitados
from collections import Counter
places = Counter(r["place"] for r in results.values() if "place" in r)
print()
print("=== LUGARES VISITADOS (frecuencia) ===")
for p, c in places.most_common(15):
    print(f"  {c:>3}  {p}")
print(f"\nGuardado: {OUT}")
