"""Actualiza el campo rotate180 de cada clip en timeline_v3.json usando orientation_final.json.

Uso:
    python apply_orientation_to_timeline.py [timeline_v3.json]
"""
import os, sys, json, io
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

REPO_ROOT = Path(r"C:\Users\Usuario\Videos\video")

# Deriva WORK desde el path del timeline:
#   projects/<viaje>/work/timeline_v3.json -> WORK = projects/<viaje>/work
# Si no se pasa, usa el legacy work/ del repo root.
if len(sys.argv) > 1:
    timeline_path = sys.argv[1]
    WORK = str(Path(timeline_path).resolve().parent)
else:
    WORK = str(REPO_ROOT / "work")
    timeline_path = os.path.join(WORK, "timeline_v3.json")

orient_path = os.path.join(WORK, "orientation_final.json")

if not os.path.exists(orient_path):
    print(f"[ERR] Falta {orient_path}. Correr primero orientation_combine.py")
    sys.exit(1)
if not os.path.exists(timeline_path):
    print(f"[ERR] No existe: {timeline_path}")
    sys.exit(1)

with open(orient_path, encoding='utf-8') as f:
    orient = json.load(f)
with open(timeline_path, encoding='utf-8') as f:
    t = json.load(f)

changed = 0
for c in t["clips"]:
    src = c.get("src")
    new_rot = orient.get(src, {}).get("final_flip", False)
    if c.get("rotate180") != new_rot:
        old = c.get("rotate180")
        c["rotate180"] = bool(new_rot)
        changed += 1
        print(f"  {src} ({c.get('act','?')}): rotate180 {old} -> {new_rot}")

with open(timeline_path, 'w', encoding='utf-8') as f:
    json.dump(t, f, ensure_ascii=False, indent=2)

print(f"\n✓ Clips actualizados: {changed}/{len(t['clips'])}")
print(f"  Timeline guardado: {timeline_path}")
