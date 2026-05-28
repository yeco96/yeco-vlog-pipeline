"""Genera mapa HTML interactivo con la ruta completa + marcadores por clip.

Uso:
  python scripts/build_route_map.py projects/<viaje>
  python scripts/build_route_map.py                         # legacy: work/ ROOT
"""
import os, sys, json, io, glob, argparse
from pathlib import Path
import xml.etree.ElementTree as ET
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import folium

PROJ = Path(r"C:\Users\Usuario\Videos\video")
_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", nargs="?", default=str(PROJ))
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()
GPX_DIR = str(PROJECT_DIR / "work" / "gpx")
OUT_HTML = str(PROJECT_DIR / "work" / "route_map.html")
NS = "{http://www.topografix.com/GPX/1/1}"

# Cargar todos los gpx
clips = []
all_points = []
for gpx in sorted(glob.glob(os.path.join(GPX_DIR, "*.gpx"))):
    name = os.path.basename(gpx).replace(".gpx","")
    pts = []
    tree = ET.parse(gpx)
    for trkpt in tree.iter(f"{NS}trkpt"):
        lat = float(trkpt.get("lat")); lon = float(trkpt.get("lon"))
        pts.append((lat, lon))
    if pts:
        # Downsample para no saturar el mapa
        step = max(1, len(pts)//500)
        pts_ds = pts[::step]
        clips.append((name, pts_ds, len(pts)))
        all_points.extend(pts_ds)

if not all_points:
    print("Sin puntos GPS")
    sys.exit(1)

# Centro y zoom inicial
lats = [p[0] for p in all_points]; lons = [p[1] for p in all_points]
center = (sum(lats)/len(lats), sum(lons)/len(lons))
m = folium.Map(location=center, zoom_start=10, tiles="OpenStreetMap")

# Estilos: colormap simple por orden de clip
import colorsys
total = len(clips)
for i, (name, pts, npts) in enumerate(clips):
    hue = i/total
    r,g,b = [int(c*255) for c in colorsys.hsv_to_rgb(hue, 0.85, 0.85)]
    color = f"#{r:02x}{g:02x}{b:02x}"
    folium.PolyLine(pts, color=color, weight=3, opacity=0.7,
                    tooltip=f"{name} ({npts} pts)").add_to(m)
    if pts:
        # Marcador de inicio
        folium.CircleMarker(pts[0], radius=4, color=color, fill=True,
                            popup=f"Start {name}").add_to(m)

# Marcador inicio y fin global
folium.Marker(all_points[0], icon=folium.Icon(color="green"),
              popup="INICIO DEL VIAJE").add_to(m)
folium.Marker(all_points[-1], icon=folium.Icon(color="red"),
              popup="FINAL DEL VIAJE").add_to(m)

# Fit bounds
m.fit_bounds([[min(lats), min(lons)], [max(lats), max(lons)]])
m.save(OUT_HTML)
print(f"Mapa: {OUT_HTML}")
print(f"  {len(clips)} tracks dibujados, {len(all_points)} puntos (downsampleados)")
print(f"  Inicio:  {all_points[0]}")
print(f"  Final:   {all_points[-1]}")
