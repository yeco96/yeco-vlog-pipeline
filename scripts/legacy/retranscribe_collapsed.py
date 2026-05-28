"""Re-transcribe los clips de Providencia + Quepos con densidad sospechosa de colapso.
Usa large-v3 + word_timestamps + vad para máxima calidad."""
import os, sys, json, time, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
from faster_whisper import WhisperModel

RAW_DIR = r"C:\Users\Usuario\Videos\video\raw"
OUT_DIR = r"C:\Users\Usuario\Videos\video\work\transcripts_v3"
os.makedirs(OUT_DIR, exist_ok=True)

# Clips con segs/min < 2.5 y duración > 4 min — alta sospecha de colapso medium
CLIPS = [
    "GX013888.MP4",   # Quepos 11min, 15 segs (1.37/min) - usado heavily en timeline
    "GX013945.MP4",   # Providencia 7:29, 10 segs (1.33/min) - "salida con tanta gente"
    "GX013949.MP4",   # Providencia 8:48, 8 segs (0.91/min) - "pedregoso, qué bonito"
    "GX013891.MP4",   # Quepos 6:05, 1 seg (0.16/min)! - "manzanas de agua" area
    "GX013971.MP4",   # Providencia 8:15, 21 segs (2.55/min) - "barranco 100 metros"
    "GX013969.MP4",   # Providencia 9:29, 24 segs (2.53/min) - "Vamos al cielo"
    "GX013970.MP4",   # Providencia 10:29, 27 segs (2.58/min) - "cabaña arriba"
    "GX013892.MP4",   # Quepos 4:05, 7 segs (1.72/min) - "agua cae en la calle"
]

print(f"[LARGEV3] {len(CLIPS)} clips a re-transcribir")
t0 = time.time()
model = WhisperModel("large-v3", device="cpu", compute_type="int8")
print(f"[LARGEV3] Modelo cargado en {time.time()-t0:.1f}s")

total_audio = 0; total_time = 0
for i, name in enumerate(CLIPS, 1):
    path = os.path.join(RAW_DIR, name)
    out = os.path.join(OUT_DIR, name.replace(".MP4",".json"))
    if os.path.exists(out):
        print(f"[{i}/{len(CLIPS)}] {name} - YA EXISTE, skip")
        continue
    if not os.path.exists(path):
        print(f"[{i}/{len(CLIPS)}] {name} - NO EXISTS")
        continue
    t1 = time.time()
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
    total_audio += info.duration; total_time += elapsed
    ratio = info.duration / elapsed if elapsed > 0 else 0
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"language": info.language, "duration": info.duration, "segments": segs}, f, ensure_ascii=False, indent=2)
    print(f"[{i}/{len(CLIPS)}] {name}  {info.duration:.0f}s -> {elapsed:.1f}s ({ratio:.1f}x rt) | {len(segs)} segs")

print(f"\nTotal: {total_audio:.0f}s audio en {total_time:.0f}s ({total_audio/total_time:.1f}x rt)")
