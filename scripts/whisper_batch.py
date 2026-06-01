"""Transcribe los clips con Whisper medium. Carga modelo una sola vez.
Guarda transcript JSON por clip y un master combinado. Reanudable (cache por clip).

Uso:
  python scripts/whisper_batch.py projects/<viaje>
  python scripts/whisper_batch.py                       # legacy: raw/ ROOT
"""
import os, sys, json, time, io, argparse
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

from faster_whisper import WhisperModel

PROJ = Path(r"C:\Users\Usuario\Videos\video")
_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", nargs="?", default=str(PROJ))
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()
RAW_DIR = str(PROJECT_DIR / "raw")
OUT_DIR = str(PROJECT_DIR / "work" / "transcripts")
MASTER = str(PROJECT_DIR / "work" / "transcripts_master.json")
os.makedirs(OUT_DIR, exist_ok=True)

videos = sorted(f for f in os.listdir(RAW_DIR) if f.lower().endswith('.mp4'))
print(f"[BATCH] {len(videos)} clips a transcribir. Modelo: medium")

t0 = time.time()
model = WhisperModel("medium", device="cpu", compute_type="int8")
print(f"[BATCH] Modelo cargado en {time.time()-t0:.1f}s")

master = {"model": "medium", "clips": {}}
total_audio = 0.0
total_proc  = 0.0

for i, name in enumerate(videos, 1):
    out_json = os.path.join(OUT_DIR, name.replace('.MP4','.json').replace('.mp4','.json'))
    if os.path.exists(out_json):
        # Reanudable: si ya transcribi este, lo cargo
        with open(out_json, 'r', encoding='utf-8') as f:
            data = json.load(f)
        master["clips"][name] = data
        total_audio += data.get("duration", 0)
        print(f"[{i:2}/{len(videos)}] {name}  CACHED ({data.get('duration',0):.0f}s)")
        continue
    path = os.path.join(RAW_DIR, name)
    t1 = time.time()
    try:
        # vad_filter=False: VAD hangs faster-whisper en clips quiet/nature sin
        # speech detectable (común en hiking, paisaje). Con VAD off whisper
        # transcribe todo el audio — segmentos vacíos quedan filtrados después.
        segments, info = model.transcribe(
            path, language="es", vad_filter=False,
            beam_size=5, condition_on_previous_text=False,
        )
        segs = [{"start": round(s.start,2), "end": round(s.end,2), "text": s.text.strip()} for s in segments]
        elapsed = time.time() - t1
        data = {"video": name, "duration": info.duration, "language": info.language,
                "language_prob": info.language_probability, "segments": segs,
                "proc_time": round(elapsed,1)}
        with open(out_json, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        master["clips"][name] = data
        total_audio += info.duration
        total_proc  += elapsed
        ratio = info.duration/elapsed if elapsed>0 else 0
        spoken = len(segs)
        print(f"[{i:2}/{len(videos)}] {name}  {info.duration:.0f}s -> {elapsed:.1f}s ({ratio:.1f}x rt) | {spoken} segs voz")
    except Exception as e:
        print(f"[{i:2}/{len(videos)}] {name}  ERROR: {e}")
        master["clips"][name] = {"error": str(e)}

with open(MASTER, 'w', encoding='utf-8') as f:
    json.dump(master, f, ensure_ascii=False, indent=2)

print()
print(f"[BATCH] DONE. Audio total: {total_audio/60:.1f} min")
print(f"[BATCH] Proceso total: {total_proc/60:.1f} min")
if total_proc > 0:
    print(f"[BATCH] Velocidad global: {total_audio/total_proc:.1f}x rt")
print(f"[BATCH] Master: {MASTER}")
