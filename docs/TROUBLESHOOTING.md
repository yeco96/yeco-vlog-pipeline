# 04 · Troubleshooting — errores conocidos

Runbook de problemas reales encontrados en producción y cómo resolverlos.

## 🔄 Rotación de clips

### Síntoma: clips se ven de cabeza en el render final
**Causa común**: GoPro accelerometer falla con chin mount; metadata dice `rotate=0` pero el clip está invertido.

**Solución**:
1. Verificar `work/contact_sheet_orientation.jpg` (cada celda muestra cómo va a quedar)
2. Si alguna celda se ve invertida, ahí está el error
3. Editar `work/orientation_final.json` manualmente: cambiar `final_flip` a `true` para esos clips
4. Re-correr render

**Prevención**: usar lógica OR siempre: `flip = metadata OR cv_heuristic`. Nunca confiar en una sola señal.

### Síntoma: clip CORRECTO se renderiza invertido
**Causa**: doble negación. ffmpeg auto-rotó por metadata, luego el filter `transpose=2,transpose=2` lo voltea de vuelta.

**Solución**: usar `-noautorotate` en el INPUT (`-noautorotate -ss X -t Y -i clip.mp4`). Esto le dice a ffmpeg "ignora la metadata, dame los pixels crudos". Después decidís vos si rotás o no.

## 🎙️ Transcripción Whisper

### Síntoma: clip largo (>7 min) tiene UN solo segmento gigante con texto agarrado
**Causa**: modelo `medium` colapsa secuencias largas.

**Solución**: re-transcribir con `large-v3` + `word_timestamps=True`:
```python
model = WhisperModel("large-v3", device="cpu", compute_type="int8")
segments, info = model.transcribe(
    path, language="es",
    vad_filter=True,
    word_timestamps=True,  # crucial para timing fino
    condition_on_previous_text=False,
)
```

### Síntoma: clip dice cosas raras tipo "¡Gracias por ver el video!" cuando claramente no era eso
**Causa**: Whisper alucina sobre wind noise. Especialmente en clips muy cortos (<15s).

**Solución**:
1. Confirmar con large-v3
2. Si sigue mal, descartar el clip (probablemente sólo es ruido)
3. Usar texto de overlay en vez de subtítulos para ese segmento

### Síntoma: Whisper tarda muchísimo
**Causa**: `compute_type` mal configurado o clips muy largos.

**Solución**:
- En CPU: `compute_type="int8"` (4-8x más rápido)
- En GPU CUDA: `compute_type="float16"` (10x más rápido)
- Bajar a modelo `small` para POCs

## 💥 ffmpeg

### Síntoma: `FileNotFoundError: [WinError 206] The filename or extension is too long`
**Causa**: filter_complex > 32K caracteres (límite Windows command line).

**Solución**: escribir filter_complex a archivo + usar `-/filter_complex`:
```python
fc_str = ";".join(fc)
fc_file = WORK / "filter_complex_v3.txt"
fc_file.write_text(fc_str, encoding='utf-8')
args.extend(["-/filter_complex", str(fc_file)])
```

### Síntoma: `Pattern type 'glob' was selected but globbing is not supported by this libavformat build`
**Causa**: bundled ffmpeg no tiene glob.

**Solución**: iterar manualmente y pasar cada input con `-i`.

### Síntoma: pixel format / SAR mismatch en concat
**Causa**: clips tienen distintos SAR o pixel format.

**Solución**: normalizar TODOS antes de concat:
```
scale=1920:1080:flags=lanczos,setsar=1,fps=30,format=yuv420p
```

### Síntoma: render muy lento (<0.3x rt)
**Causas posibles**:
- `preset=slow` o más → cambiar a `medium`
- LUT 3D pesado → ya es necesario, aceptar
- Muchos drawtext con expresiones → consolidar overlays

### Síntoma: archivo final es enorme (>3 GB)
**Causa**: CRF bajo (alta calidad = mucho bitrate).

**Solución**: subir CRF a 24-26 para YouTube. La pérdida visual es mínima.

## 🐍 Python / subprocess

### Síntoma: `FileNotFoundError: [Errno 2] No such file or directory: 'python'` desde script venv
**Causa**: subprocess llama a `"python"` del PATH global, no el del venv.

**Solución**: usar `sys.executable`:
```python
subprocess.run([sys.executable, "other_script.py", ...])
```

### Síntoma: background command "termina" en pocos segundos pero no produjo output
**Causa**: `head -3` o `tail -X` consume el stdin del comando, manda SIGPIPE que mata al script Python.

**Solución**:
- Redirect a archivo con `> file.log 2>&1`
- O usar `run_in_background: true` sin head/tail
- NUNCA pipe a `head` un long-running Python con `print()` activo

### Síntoma: `OSError: unknown file format` cargando un .ttf en Pillow
**Causa común**: Montserrat-Bold.ttf falla (variable font issue con algunas versiones de Pillow).

**Solución**: usar Anton-Regular.ttf como fallback. BebasNeue funciona OK. Impact (Windows) también.

## 🌐 yt-dlp

### Síntoma: Pixabay devuelve HTTP 403
**Causa**: Cloudflare anti-bot.

**Solución**:
```bash
yt-dlp --extractor-args "generic:impersonate" -f bestaudio <url>
```

### Síntoma: download falla con `Failed to connect to ... port 443`
**Causa**: hiccup de red transitorio.

**Solución**: reintentar. Si persiste, verificar `--source-address` o probar con `--no-check-certificate`.

## 📍 GPS / GoPro metadata

### Síntoma: `gopro-to-gpx.py` falla con error opaco
**Causa**: faltan ffmpeg/ffprobe en PATH dentro de subprocess.

**Solución**: pasar PATH explícitamente:
```python
env = os.environ.copy()
env["PATH"] = FFMPEG_DIR + os.pathsep + env["PATH"]
subprocess.run([sys.executable, GOPROGPX, input, output], env=env)
```

### Síntoma: bounding box GPS es ridículo (lat=0 lon=0 o coordenadas raras)
**Causa**: GPS no había lock al inicio o final del clip.

**Solución**: filtrar puntos `quality > X` o usar mediana en vez de mediana/extremos.

## 🗺️ Geocoding

### Síntoma: Nominatim devuelve 429 (rate limit) o 403
**Causa**: demasiadas requests sin User-Agent.

**Solución**:
```python
req = urllib.request.Request(url, headers={"User-Agent": "VlogMoto/1.0 (email@dominio)"})
time.sleep(1.1)  # rate limit
```

### Síntoma: lugar devuelve `?` (no encontrado)
**Causa**: coordenadas en zona muy remota sin entidad nombrada.

**Solución**: fallback a coordenadas o usar el lugar anterior conocido.

## 🎵 Audio

### Síntoma: audio del vlog suena muy bajo en YouTube
**Causa**: no normalizado a YouTube standard.

**Solución**: `loudnorm=I=-16:TP=-1.5:LRA=11` en el filter chain de audio master.

### Síntoma: música ahoga la voz
**Causa**: sidechain mal configurado o volumen música muy alto.

**Solución**:
- Bajar `volume=0.42` (música base)
- Aumentar `sidechaincompress=threshold=0.025:ratio=10:attack=5:release=350`

### Síntoma: voz suena "metálica" o "seca"
**Causa**: highpass/lowpass demasiado agresivos.

**Solución**: relajar a `highpass=f=120, lowpass=f=6000`.

## 🖼️ Pillow / thumbnails

### Síntoma: texto se sale del frame
**Causa**: fuente fija pero texto variable.

**Solución**: usar `font_title.getbbox(text)` para medir + ajustar `fontsize` dinámicamente.

### Síntoma: thumbnail final se ve "lavado"
**Causa**: no aplicar LUT al frame (inconsistencia con video).

**Solución**: extraer frame CON el LUT aplicado en el mismo ffmpeg call:
```python
vf = f"transpose=2,transpose=2,scale=1920:1080,lut3d='{lut_path}'"
```

## 📺 YouTube Shorts

### Síntoma: video subido NO es clasificado como Short por YouTube
**Causa**: aspect ratio horizontal (16:9) o duración > 3 min.

**Solución**:
- Aspect ratio: 9:16 (1080x1920) obligatorio
- Duración: ≤ 60s ideal, máximo 180s en 2026

**Conversión**: scale + blur background + center fit (ver `COMO_HACER_UN_VIDEO.md` Fase 9 + `scripts/convert_to_shorts.py` / `scripts/auto_reframe_shorts.py`).

## 🗂️ GoPro file naming

### Confusión: `GX012986` vs `GX022986` vs `GX032986` ¿son distintos viajes?
**NO** — son **chapters del MISMO recording**. GoPro hace split cada 4 GB:
- `GX01XXXX.MP4` → chapter 1
- `GX02XXXX.MP4` → chapter 2 (continuación)
- `GX03XXXX.MP4` → chapter 3 (continuación)

**Sort cronológico correcto**: `(int(vid_id), int(chapter))` — primero por video ID, después por chapter.

## 🪝 Background tasks

### Síntoma: background task notification dice "completed" pero archivo no existe
**Causa**: script terminó pero ffmpeg falló dentro. Output redirect te dice por qué.

**Solución**: SIEMPRE redirigir `> file.log 2>&1` y revisar el log. Nunca asumir éxito.

## 📂 Filesystem / espacio

### Síntoma: render se cuelga sin progreso
**Causa común**: disco lleno (los renders generan 1-3 GB temporales).

**Solución**: verificar espacio: `df -h .` (necesitas al menos 5 GB libres).

### Síntoma: `Permission denied` escribiendo a `output/`
**Causa**: archivo abierto en otra app (VLC, Explorer preview, etc.).

**Solución**: cerrar la app o renderizar con nombre temporal y renombrar al final.

---

## 🆕 Gotchas descubiertos (Mayo 2026 — producción Providencia+Quepos)

### `nohup ... &` desde bash + run_in_background reporta "completed" inmediatamente
**Causa**: `nohup` devuelve PID y el shell padre exita al instante. La task notification dice exit code 0 cuando NO termina el proceso real.

**Solución**:
- Usar `Monitor` con grep al log o `tasklist //FI "IMAGENAME eq ffmpeg.exe"` para detectar fin real.
- O usar `wait` en el mismo shell que lanza `nohup`.

### `mklink /H` (Windows hardlink) falla en loops desde Git Bash
**Causa**: quoting de `cmd //c "mklink ... $name"` con variables bash da "system cannot find file" silencioso para muchos archivos, aunque uno-a-uno funciona.

**Solución**: usar Python `os.link(src, dst)` que es directo y robusto. Cero costo de disco, mismo volumen necesario.

### `gopro-contrib-data-extract.py --fourcc ACCL` revienta con `Object of type XYZ is not JSON serializable`
**Causa**: bug del contrib extractor — no serializa el tipo XYZ del payload.

**Solución**: NO usar para telemetría. Usar `gopro-to-gpx.py` (GPS solo) o `gopro-to-csv.py`. Para adrenalina, fallback a audio+visual+voz (ver `reference/ADRENALINE_SCORING.md`).

### ebur128 metadata lines tienen prefijo `[Parsed_ametadata_X @ ADDR]`
**Síntoma**: parser que hace `line.startswith("lavfi.r128.S=")` da array vacío.

**Solución**: strip prefix primero:
```python
if line.startswith("[") and "]" in line:
    line = line.split("]", 1)[1].strip()
```

### LRV proxy files (480p) NO tienen audio stream
**Síntoma**: ffmpeg sobre `GL013962.LRV` con `-af` da silencio.

**Solución**: para análisis visual usar LRV (5x más rápido). Para audio fallback al MP4 hermano (`GX` + mismo número).

### Speed GPS reporta valores absurdos (8M km/h)
**Causa**: GPS sin lock genera lat/lon=0,0 y haversine entre 0,0 → coordenada real produce miles de km en 1 segundo.

**Solución**: en loop, skip puntos con `abs(lat) < 0.1` antes de computar distancia.

### Pull-quote aparece pero el texto del clip ya pasó
**Causa**: `quote_start` y `quote_end` son tiempos RELATIVOS al `in` del clip, no absolutos.

**Solución**: cuando el clip dura 25s y la frase está al final, usar `quote_start=18, quote_end=24` (no tiempos del clip original).

---

## 🆘 Cuando todo falla

1. **Leer el log completo** (`work/render_v3.log` o `work/*.output`)
2. **Buscar el primer error real** (los stack traces son tu amigo)
3. **Aislar el problema**: probar con 2-3 clips en vez del timeline completo
4. **dry-run primero**: muchos scripts soportan `--dry-run` para ver el comando sin ejecutar
5. **ffmpeg `-loglevel verbose`** para detalles cuando filter complex parece fallar silente
