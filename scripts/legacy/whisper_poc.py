import sys, io, time, json, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from faster_whisper import WhisperModel

video = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\Usuario\Videos\video\raw\GX013011.MP4"
model_size = sys.argv[2] if len(sys.argv) > 2 else "large-v3-turbo"

print(f"[POC] Video: {os.path.basename(video)}")
print(f"[POC] Modelo: {model_size}")
print(f"[POC] Cargando modelo (primera vez baja ~1.5GB)...")

t0 = time.time()
model = WhisperModel(model_size, device="cpu", compute_type="int8")
print(f"[POC] Modelo cargado en {time.time()-t0:.1f}s")

print(f"[POC] Transcribiendo con VAD (filtro de voz)...")
t1 = time.time()
segments, info = model.transcribe(
    video,
    language="es",
    vad_filter=True,
    vad_parameters=dict(min_silence_duration_ms=500),
    beam_size=5,
    condition_on_previous_text=False,
)

print(f"[POC] Idioma detectado: {info.language} (prob {info.language_probability:.2f})")
print(f"[POC] Duración audio: {info.duration:.1f}s")
print()
print("=== TRANSCRIPCION ===")
out = []
for seg in segments:
    line = f"[{seg.start:6.2f} -> {seg.end:6.2f}]  {seg.text.strip()}"
    print(line)
    out.append({"start": seg.start, "end": seg.end, "text": seg.text.strip()})

elapsed = time.time() - t1
ratio = info.duration / elapsed if elapsed > 0 else 0
print()
print(f"[POC] Tiempo transcripcion: {elapsed:.1f}s")
print(f"[POC] Velocidad: {ratio:.1f}x realtime")
print(f"[POC] Segmentos detectados: {len(out)}")

# Guardar resultado
base = os.path.splitext(os.path.basename(video))[0]
outpath = rf"C:\Users\Usuario\Videos\video\work\{base}_transcript.json"
os.makedirs(os.path.dirname(outpath), exist_ok=True)
with open(outpath, 'w', encoding='utf-8') as f:
    json.dump({"video": video, "model": model_size, "language": info.language,
               "duration": info.duration, "segments": out}, f, ensure_ascii=False, indent=2)
print(f"[POC] Guardado en: {outpath}")
