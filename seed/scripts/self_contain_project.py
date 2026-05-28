# Helper: hace self-contained un proyecto copiando subset clip-specific de root work/ + scripts.
# Uso: python seed/scripts/self_contain_project.py <proyecto> <fecha_iso_inicio> [<fecha_iso_fin>]
import sys, json, shutil
from pathlib import Path
if len(sys.argv) < 3:
    print("Uso: self_contain_project.py <proyecto> <fecha_iso> [<fecha_iso_2>]")
    sys.exit(1)
proj_name = sys.argv[1]
dates = set(sys.argv[2:])
ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT/"work"
inv = json.loads((WORK/"inventory.json").read_text(encoding="utf-8"))
rot = json.loads((WORK/"rotation.json").read_text(encoding="utf-8"))
gps = json.loads((WORK/"gps_track.json").read_text(encoding="utf-8"))
geo = json.loads((WORK/"geocode.json").read_text(encoding="utf-8"))
clips = [c["name"] for c in inv["clips"] if (c.get("creation_time") or "")[:10] in dates]
bases = [c.replace(".MP4","") for c in clips]
proj = ROOT/"projects"/proj_name
pwork = proj/"work"; pwork.mkdir(parents=True, exist_ok=True)
(pwork/"inventory.json").write_text(json.dumps({"total_clips":len(clips), "clips":[c for c in inv["clips"] if c["name"] in clips]}, indent=2), encoding="utf-8")
(pwork/"rotation.json").write_text(json.dumps({k:v for k,v in rot.items() if k in clips}, indent=2), encoding="utf-8")
(pwork/"gps_track.json").write_text(json.dumps({"clips":{k:v for k,v in gps["clips"].items() if k in clips}}, indent=2), encoding="utf-8")
(pwork/"geocode.json").write_text(json.dumps({k:v for k,v in geo.items() if k in bases}, indent=2), encoding="utf-8")
(pwork/"transcripts").mkdir(exist_ok=True)
(pwork/"gpx").mkdir(exist_ok=True)
n_tr = sum(1 for b in bases if (WORK/"transcripts"/f"{b}.json").exists() and shutil.copy2(WORK/"transcripts"/f"{b}.json", pwork/"transcripts"/f"{b}.json"))
n_gpx = sum(1 for b in bases if (WORK/"gpx"/f"{b}.gpx").exists() and shutil.copy2(WORK/"gpx"/f"{b}.gpx", pwork/"gpx"/f"{b}.gpx"))
print(f"{proj_name}: {len(clips)} clips, {n_tr} transcripts, {n_gpx} gpx")