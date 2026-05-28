"""Re-transcribe clips criticos con large-v3 para timing y completeness perfectos."""
import os, sys, json, time, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
from faster_whisper import WhisperModel

RAW_DIR = r"C:\Users\Usuario\Videos\video\raw"
OUT_DIR = r"C:\Users\Usuario\Videos\video\work\transcripts_v3"
os.makedirs(OUT_DIR, exist_ok=True)

CLIPS = [
    "GX012989.MP4",  # 7:54 - segmento colapsado en medium
    "GX013000.MP4",  # 11:50 - solo 230s capturados
    "GX013016.MP4",  # 13:33 - segmentos colapsados, picos no marcados
    "GX023016.MP4",  # 12:31 - sin transcripcion
    "GX013015.MP4",  # 0:22 - sin transcripcion
    "GX013002.MP4",  # 0:06 - sin transcripcion (silente?)
    "GX013010.MP4",  # 0:40 - Colochimba completo
    "GX013011.MP4",  # 0:09 - resultado extraño
    "GX022997.MP4",  # 2:55 - critico, dialogo post-caida
]

print(f"[LARGEV3] {len(CLIPS)} clips a re-transcribir")
t0 = time.time()
# large-v3 con compute_type int8 para CPU eficiente
model = WhisperModel("large-v3", device="cpu", compute_type="int8")
print(f"[LARGEV3] Modelo cargado en {time.time()-t0:.1f}s")

for i, name in enumerate(CLIPS, 1):
    path = os.path.join(RAW_DIR, name)
    out = os.path.join(OUT_DIR, name.replace(".MP4",".json"))
    if not os.path.exists(path):
        print(f"[{i}/{len(CLIPS)}] {name} - NO EXISTS")
        continue
    t1 = time.time()
    # word_timestamps=True para tener timing por palabra (mejor para clips largos)
    segments, info = model.transcribe(
        path, language="es",
        vad_filter=True,
        vad_parameters=dict(min_silence_duration_ms=400),
        beam_size=5,
        word_timestamps=True,
        condition_on_previous_text=False,
    )
    segs = []
    for s in segments:
        segs.append({"start": round(s.start, 2), "end": round(s.end, 2),
                     "text": s.text.strip(),
                     "words": [{"w": w.word, "s": round(w.start,2), "e": round(w.end,2)} for w in (s.words or [])]})
    elapsed = time.time() - t1
    ratio = info.duration / elapsed if elapsed > 0 else 0
    with open(out, 'w', encoding='utf-8') as f:
        json.dump({"video": name, "duration": info.duration, "model": "large-v3",
                   "segments": segs}, f, ensure_ascii=False, indent=2)
    print(f"[{i:>1}/{len(CLIPS)}] {name}  {info.duration:.0f}s -> {elapsed:.1f}s ({ratio:.1f}x rt) | {len(segs)} segs")

print(f"\n[LARGEV3] DONE  total: {(time.time()-t0)/60:.1f} min")
