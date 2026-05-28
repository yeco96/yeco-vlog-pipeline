# 01 · Pipeline completo de producción

Workflow validado en producción "Los Santos → Quepos" (mayo 2026).

## 🗺️ Vista de alto nivel

```
┌─────────────────────────────────────────────────────────┐
│  USUARIO   │ AUTOMÁTICO        │  USUARIO  │  CLAUDE   │
├─────────────────────────────────────────────────────────┤
│  Insumos   │ Análisis material │  Cross-   │  Diseño   │
│  iniciales │ (Fase 2)          │  reference│  guion +  │
│  (Fase 1)  │   ↓               │  (Fase 4) │  build    │
│            │ Whisper           │           │  (Fase 5) │
│            │ GPS               │           │           │
│            │ Geocode           │           │           │
│            │ Rotation          │           │           │
└─────────────────────────────────────────────────────────┘
                          ↓
            ┌──────────────────────────┐
            │   USUARIO: decisiones    │
            │   producción (Fase 6)    │
            └──────────────────────────┘
                          ↓
            ┌──────────────────────────┐
            │   AUTO: build assets     │
            │   (música, SFX, thumbs)  │
            │   (Fase 7)               │
            └──────────────────────────┘
                          ↓
            ┌──────────────────────────┐
            │   AUTO: render pipeline  │
            │   (Fase 8)               │
            │   - long-form            │
            │   - shorts               │
            │   - thumbnail            │
            │   - srt                  │
            │   - description          │
            └──────────────────────────┘
                          ↓
            ┌──────────────────────────┐
            │   USUARIO: validación    │
            │   feedback → iteración   │
            │   (Fase 9)               │
            └──────────────────────────┘
```

## 📋 FASE 1: Insumos iniciales (5-10 min usuario)

**Inputs mínimos**:
1. Carpeta con clips raw GoPro
2. ¿Mismo viaje o múltiple? → si múltiple, escoger uno
3. Confirmar que se siguen las preferencias guardadas (`02_PREFERENCES.md`)

**Inputs óptimos** (mejoran resultado ~10x):
4. Anotación clip-por-clip (usar `templates/clip_annotation.yaml`)
5. URLs de 2-3 videos del canal "los mejores" para referencia
6. Restricciones de privacidad (locales/personas que no salgan)
7. Datos del viaje: km totales reales, costos, datos curiosos

## 🔍 FASE 2: Análisis automático (1-2 hrs CPU, sin atención)

Scripts en orden:

### 2.1 `inventory.py`
ffprobe extrae duración, resolución, fps, bitrate, GPS presence, creation_time.
→ `work/inventory.json`

### 2.2 `detect_rotation.py` + `detect_orientation_cv.py`
**LÓGICA OR**: `flip = metadata_says_180 OR cv_heuristic_says_upside_down`

CV heuristic: top brightness vs bottom brightness (sky vs ground).

→ `work/rotation.json` + `work/orientation_cv.json` + `work/orientation_final.json`

### 2.3 `build_contact_sheet.py`
Grid 9x7 con thumbnails ROTADOS según `orientation_final`. Usuario valida visualmente.
→ `work/contact_sheet_orientation.jpg`

### 2.4 `whisper_batch.py` (modelo `medium`)
- compute_type=int8 (CPU eficiente)
- vad_filter=True (skip silencio)
- condition_on_previous_text=False (no degradación)
- Reanudable: cachea por clip
→ `work/transcripts/<name>.json`

### 2.5 `extract_gps_batch.py`
Usa `gopro-overlay` (`gopro-to-gpx.py`). Importante: `sys.executable` no `"python"`.
→ `work/gpx/<name>.gpx` + `work/gps_track.json`

### 2.6 `geocode_route.py`
Nominatim OSM con rate limit 1.1/seg + User-Agent.
→ `work/geocode.json`

### 2.7 `build_route_map.py`
folium HTML interactivo para inspección.
→ `work/route_map.html`

### 2.8 `build_script.py`
Cruza todo. Score por clip basado en:
- Quotes memorables (regex patterns CR: "pura vida", "mae", "diay", "qué bonito")
- Densidad de voz
- Tipo de toma
- Densidad GPS

→ `work/script_analysis.json` con top-15

## 📚 FASE 3: Referencia del canal (~30 min)

### 3.1 Branding
`yt-dlp --write-thumbnail --skip-download` para avatar + thumbnails top.

### 3.2 Sample videos
`yt-dlp -f "bv*[height<=480]+ba/b[height<=480]"` (480p suficiente).

### 3.3 Análisis manual
- Tipografía thumbnails (yeco: Bebas Neue + Anton)
- Paleta (yeco: teal-orange con amarillo accent #FFD500)
- Duración promedio del canal (yeco: 20:43 min)
- Ritmo de cortes

## 🤝 FASE 4: Cross-reference con usuario (~20 min usuario)

### 4.1 Build contact sheet thumbs
`build_thumb_gallery.py` (148 frames) + `build_thumb_bestof.py` (16 frames)
→ `output/thumb_candidates/` + `work/contact_sheet_bestof.jpg`

### 4.2 Cross-referencia transcripciones
`cross_reference_transcripts.py`: toma anotaciones del usuario + transcripts, extrae frases EXACTAS de cada timestamp.
→ Pull-quotes auténticos para overlays

### 4.3 Re-transcripción clips clave
`whisper_retranscribe_largev3.py`: usar `large-v3` + `word_timestamps=True` SOLO en clips críticos (caída, entrevistas, momentos largos donde medium colapsó).
→ `work/transcripts_v3/<name>.json`

## 🎭 FASE 5: Diseño narrativo (~30 min, decisión usuario rápida)

### 5.1 Proponer 3 guiones distintos
- **A. Cronológico**: respeta tiempo real, diario de viaje
- **B. Story Arc**: setup→conflicto→clímax→resolución (Hollywood)
- **C. Documental Itinerario**: cronológico con capítulos + interludios reflexivos + cultural moments (Sinewan/Itchy Boots) ← **el preferido del usuario**

Cada guion incluye:
- Estructura por minuto/segundo
- Clips clave con in/out
- Dónde aplica cada Tier improvement
- Question hook propuesto

### 5.2 Question hook (#12)
3 opciones cortas y dramáticas. Default: `DE LA MONTAÑA AL PACÍFICO` o similar.

## ⚙️ FASE 6: Decisiones de producción (~5 min usuario)

Defaults en `02_PREFERENCES.md`. Sólo pedir confirmación si algo cambia.

## 🎨 FASE 7: Build assets (~1 hr paralelo)

### 7.1 Música
`download_music_v3.py`: yt-dlp con `--extractor-args "generic:impersonate"` para Pixabay.

Por mood (8 tracks típicos):
- `01_intro_adventure` — intro/hook
- `05_main_alive` — main story
- `07_caida_dramatic` — caída/drama
- `09_reveal_mar` — reveal/triunfo
- `11_camping_ambient` — camping/calma
- `12_regreso_reflective` — regreso
- `06_epic_adventure` — outro

### 7.2 SFX (opcional para v3.1+)
- Whoosh transitions
- Motor rev: extraer de clips propios (auténtico)
- Impact bass
- Lluvia/río ambient

### 7.3 Thumbnails
`generate_thumbnail_variants.py`: 5 variantes con frames distintos.
Texto estándar: `<NUMERO_KM> KM EN MOTO` + ruta secundaria.

### 7.4 LUT
`reference/luts/yecoCR_Orange_and_teal.cube` (siempre el mismo).

## 🎬 FASE 8: Render pipeline

### 8.1 Build timeline
`build_timeline_v3.py`: 30-40 clips con campos:
- `src, in, out, rotate180, speed`
- `act, chapter, title, timestamp, stats`
- `pull_quote, quote_start, quote_end`
- `mute_audio` (clips con música nativa que no quieres)

### 8.2 Render `render_v3.py`
**CRÍTICO**: `-/filter_complex <file>` por límite Windows 32K chars.

Pipeline por clip:
1. transpose (si rotate180)
2. scale + setsar + fps
3. lut3d
4. vignette
5. setpts (speed ramp)
6. drawtext title (fade in/out)
7. drawtext timestamp
8. drawtext pull-quote (con quote_start/end)
9. drawtext stats

Audio por clip:
- highpass 180Hz + lowpass 4500Hz
- acompressor
- volume boost 1.6x

Audio master:
- sidechain duck música con voz
- loudnorm I=-16 (YouTube standard)
- deesser
- highpass 80Hz

Encoder: libx264 medium CRF 23-24, AAC 192k, +faststart.

**Chapters metadata**: segunda pasada con `-map_metadata`.

### 8.3 SRT
`generate_srt.py`: mapea segments con ajuste por speed ramps.

### 8.4 Shorts 9:16
1. Render timeline mini (~60s) horizontal
2. Convertir vertical: scale 1080:-2 + blur background scaled 1080:1920 + overlay center

### 8.5 YouTube description
`generate_youtube_description.py`: capítulos formato YouTube + hashtags + atribuciones Pixabay.

## ✅ FASE 9: Validación + iteración

### 9.1 Sample preview
Extraer 5-10 frames del vlog renderizado a tiempos clave. Verificar:
- Orientación correcta
- Color grade consistente
- Overlays legibles
- Audio limpio

### 9.2 Feedback loop
- Cambios pequeños → editar `timeline_v3.json` + re-render
- Cambios estructurales → editar `build_timeline_v3.py`
- Cambios de inputs → re-correr desde análisis afectado

## 📦 Outputs finales en `output/`

- `vlog_v3_<NOMBRE>.mp4`
- `vlog_v3_<NOMBRE>.srt`
- `vlog_v3_SHORTS.mp4`
- `thumbnail.jpg`
- `youtube_description.txt`
- `thumbnail_variants/`
- `thumb_candidates/`
