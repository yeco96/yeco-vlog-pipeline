"""Detecta cortes de escena (cuts naturales) dentro de cada clip usando PySceneDetect.
Útil para identificar momentos donde la GoPro cambió de ángulo o el contenido cambió drásticamente.

Output: work/scenes/<clip>.json
  {
    "video": "GX012988.MP4",
    "total_scenes": 12,
    "scenes": [
      {"start_time_s": 0.0, "end_time_s": 12.5, "duration_s": 12.5},
      ...
    ]
  }
"""
import os, sys, json, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from scenedetect import open_video, SceneManager
    from scenedetect.detectors import ContentDetector
except ImportError:
    print("[ERR] Falta scenedetect. Instalar: pip install scenedetect[opencv]")
    sys.exit(1)

import argparse
from pathlib import Path
_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", help="Path al proyecto (projects/<viaje>)")
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()
RAW_DIR = str(PROJECT_DIR / "raw")
WORK_DIR = str(PROJECT_DIR / "work")
OUT_DIR = os.path.join(WORK_DIR, "scenes")
os.makedirs(OUT_DIR, exist_ok=True)

THRESHOLD = 27.0  # default PySceneDetect

def detect_scenes(video_path, threshold=THRESHOLD):
    video = open_video(video_path)
    sm = SceneManager()
    sm.add_detector(ContentDetector(threshold=threshold))
    sm.detect_scenes(video=video)
    scenes = sm.get_scene_list()
    return [(s[0].get_seconds(), s[1].get_seconds()) for s in scenes]

def main():
    videos = sorted(f for f in os.listdir(RAW_DIR) if f.lower().endswith('.mp4'))
    print(f"Scene detection sobre {len(videos)} clips (threshold={THRESHOLD})...")
    print("Esto puede tardar 30-60 seg por clip 11min.")
    print()

    for i, name in enumerate(videos, 1):
        out = os.path.join(OUT_DIR, name.replace('.MP4','.json').replace('.mp4','.json'))
        if os.path.exists(out):
            print(f"[{i}/{len(videos)}] {name} (cached)")
            continue
        path = os.path.join(RAW_DIR, name)
        try:
            scenes = detect_scenes(path)
            data = {
                "video": name,
                "threshold": THRESHOLD,
                "total_scenes": len(scenes),
                "scenes": [
                    {"start_time_s": round(s, 2),
                     "end_time_s": round(e, 2),
                     "duration_s": round(e-s, 2)}
                    for s, e in scenes
                ]
            }
            with open(out, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[{i}/{len(videos)}] {name}  -> {len(scenes)} scenes")
        except Exception as e:
            print(f"[{i}/{len(videos)}] {name}  ERROR: {e}")

    print(f"\n✓ Scenes en: {OUT_DIR}")

if __name__ == "__main__":
    main()
