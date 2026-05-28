"""Combina los outputs de detect_rotation.py (metadata) y detect_orientation_cv.py (CV brightness)
con lógica OR conservadora.

OR logic: flip = (metadata_says_180) OR (cv_votes_upside_down)
Captura el ~87% de clips típicos GoPro en chin mount.

Output: work/orientation_final.json
  {
    "GX012988.MP4": {
      "meta_flip": true,
      "cv_flip": true,
      "final_flip": true
    },
    ...
  }

Lee:
  - work/rotation.json (de detect_rotation.py)
  - work/orientation_cv.json (de detect_orientation_cv.py)
"""
import os, sys, json, io, argparse
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", nargs="?", default=str(PROJ),
                 help="Path al proyecto (default: repo root, legacy)")
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()
WORK = str(PROJECT_DIR / "work")

rot_meta_path = os.path.join(WORK, "rotation.json")
rot_cv_path = os.path.join(WORK, "orientation_cv.json")
out_path = os.path.join(WORK, "orientation_final.json")

if not os.path.exists(rot_meta_path):
    print(f"[ERR] Falta {rot_meta_path}. Correr primero detect_rotation.py")
    sys.exit(1)
if not os.path.exists(rot_cv_path):
    print(f"[ERR] Falta {rot_cv_path}. Correr primero detect_orientation_cv.py")
    sys.exit(1)

with open(rot_meta_path, encoding='utf-8') as f:
    rot_meta = json.load(f)
with open(rot_cv_path, encoding='utf-8') as f:
    rot_cv = json.load(f)

combined = {}
both = neither = meta_only = cv_only = 0
all_clips = set(list(rot_meta.keys()) + list(rot_cv.keys()))

for name in sorted(all_clips):
    meta_flip = rot_meta.get(name, 0) == -180
    cv_flip = rot_cv.get(name, {}).get("cv_upside_down", False)
    flip = meta_flip or cv_flip
    combined[name] = {
        "meta_flip": meta_flip,
        "cv_flip": cv_flip,
        "final_flip": flip,
    }
    if meta_flip and cv_flip: both += 1
    elif meta_flip: meta_only += 1
    elif cv_flip: cv_only += 1
    else: neither += 1

with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(combined, f, indent=2)

total_flip = sum(1 for v in combined.values() if v["final_flip"])
print(f"Total clips: {len(combined)}")
print(f"  Both signals say flip:    {both}")
print(f"  Only metadata says flip:  {meta_only}")
print(f"  Only CV says flip:        {cv_only}")
print(f"  Neither (no flip needed): {neither}")
print()
print(f"=> FINAL: {total_flip}/{len(combined)} clips need flip ({100*total_flip/len(combined):.0f}%)")
print(f"\n✓ Guardado: {out_path}")
