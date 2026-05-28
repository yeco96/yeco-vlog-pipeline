# 14 · Quickstart Tutorial — primer video end-to-end

Walkthrough completo asumiendo que ya tenés:
- Setup hecho (ver `SETUP.md`)
- Clips GoPro de un viaje en `raw/`

Si NO tenés el setup → leer `SETUP.md` primero.

## 🎬 Tutorial: "Mi primer viaje" en 10 pasos

### Paso 1: Verificar tu material está en su lugar
```bash
cd C:/Users/Usuario/Videos/video
ls raw/*.MP4 | wc -l
# Debe mostrar cuántos clips tenés (ej: 30)
```

Si el número es 0 → mover clips a `raw/`.

### Paso 2: Crear anotación clip-por-clip (10-20 min de TU tiempo)
```bash
cp templates/clip_annotation.yaml clip_annotation.yaml
# Abrir con tu editor favorito
notepad clip_annotation.yaml  # o code, sublime, etc
```

Para cada clip importante (no necesitas todos), llenar:
- `contenido`: 1 línea de qué tiene
- `timestamps_clave`: momentos específicos (in/out + tag)
- `importancia`: alta / media / baja
- `excluir`: si hay partes que NO quieres

**Tip**: copiá ejemplo real para estilo:
```bash
cp examples/annotation_example_montana.yaml mi_ejemplo.yaml
# Léelo y usá como referencia
```

### Paso 3: Activar entorno Python
```bash
source .venv/Scripts/activate
which python
# Debe decir: .../video/.venv/Scripts/python.exe
```

### Paso 4: Análisis automático (1-1.5 hr CPU, sin atención)
```bash
# Opción A: orquestador (corre todo en cadena, recibe el slug del viaje)
python scripts/orchestrator.py <viaje> --stage analysis

# Opción B: scripts individuales (más control). Cada uno toma projects/<viaje> como arg.
python scripts/inventory.py projects/<viaje>            # 5 min
python scripts/detect_rotation.py projects/<viaje>      # 2 min
python scripts/detect_orientation_cv.py projects/<viaje> # 10 min
python scripts/orientation_combine.py projects/<viaje>  # 1 min · CRÍTICO (sin esto el render sale de cabeza)
python scripts/whisper_batch.py projects/<viaje>        # 30-60 min ←  el más largo
python scripts/extract_gps_batch.py projects/<viaje>    # 15 min
python scripts/geocode_route.py projects/<viaje>        # 1.5 min
python scripts/build_route_map.py projects/<viaje>      # 1 min
python scripts/build_script.py         # < 1 min
```

### Paso 5: Validar orientación visual (TU tiempo: 1 min)
```bash
# Abrir contact sheet en explorer/preview
explorer work/contact_sheet_orientation.jpg
```
Cada celda muestra cómo va a quedar el clip después de mi corrección de orientación.
**Si TODAS las celdas se ven derechas (sky on top)** → OK.
**Si alguna se ve invertida** → anotar nombre del clip y avisar a Claude para corregir manualmente.

### Paso 6: Re-transcribir clips críticos con large-v3 (30 min CPU)
```bash
# Editar la lista CLIPS al inicio del script
notepad scripts/whisper_retranscribe_largev3.py

# Agregar clips donde el modelo medium falló (segmentos colapsados)
# Típicamente: clips largos (>7 min) con mucho diálogo

python scripts/whisper_retranscribe_largev3.py
```

### Paso 7: Cross-reference con tus anotaciones
```bash
# Editar QUERIES al inicio del script con tus timestamps
notepad scripts/cross_reference_transcripts.py

# Ejecutar
python scripts/cross_reference_transcripts.py > work/cross_ref.txt
cat work/cross_ref.txt
```

Esto te muestra qué frases EXACTAS se dijeron en cada momento que anotaste.
Las frases mejores se usan como pull-quotes (#11).

### Paso 8: Construir timeline_v3.json (TU + Claude)
Aquí es donde Claude se involucra activamente:
1. Decirle a Claude:
   > "Construí el timeline_v3 para este viaje basado en mi clip_annotation.yaml + cross_reference output"

2. Claude escribe `scripts/build_timeline_v3.py` custom para tu viaje:
   - Usa ejemplo: `examples/build_timeline_montana.py`
   - Adapta clips, timestamps, pull-quotes a TU material

3. Ejecutar:
```bash
python scripts/build_timeline_v3.py
# Output: work/timeline_v3.json
```

### Paso 9: Bajar música + assets adicionales
```bash
# Música + thumbs (cadena assets, global para música + por-viaje para thumbs)
python scripts/orchestrator.py <viaje> --stage assets

# O específico:
python scripts/download_music_v3.py
python scripts/analyze_music_beats.py
python scripts/find_face_frames.py projects/<viaje>
python scripts/generate_thumbnail_variants.py projects/<viaje>
```

Revisar `work/contact_sheet_bestof.jpg` y elegir frame para thumbnail.

### Paso 10: RENDER FINAL
```bash
# Long-form (~25-30 min)
python scripts/render_v3.py work/timeline_v3.json

# Subtítulos
python scripts/generate_srt.py

# Thumbnail final
python scripts/generate_final_thumbnail.py

# YouTube description
python scripts/generate_youtube_description.py
```

### Paso 11 (opcional): Shorts vertical
```bash
# 1. Construir timeline reducido (30-60s, genérico — lee adrenaline.json del viaje)
python scripts/build_reels_timeline.py projects/<viaje>
# Output: projects/<viaje>/work/timeline_reels.json

# 2. Render horizontal
python scripts/render_v3.py projects/<viaje>/work/timeline_reels.json --target=shorts

# 3. Convertir a vertical 9:16 (motion-tracking, mejor que blur)
python scripts/auto_reframe_shorts.py projects/<viaje>/output/<reels_output>.mp4

# 4. (Opcional) Quemar subtítulos para autoplay sin sonido
python scripts/burn_subtitles_shorts.py <vertical>.mp4 projects/<viaje>/output/<srt>.srt
```

### Paso 12: Validación final
```bash
python scripts/validate_render.py output/vlog_v3_<NOMBRE>.mp4
# Genera reporte en work/render_validation_report.md
cat work/render_validation_report.md
```

### Paso 13: Outputs finales
En `output/` deberías tener:
```
vlog_v3_<NOMBRE>.mp4              ← vlog principal
vlog_v3_<NOMBRE>.srt              ← subtítulos
vlog_v3_SHORTS.mp4                ← shorts vertical
vlog_v3_SHORTS_vertical_subs.mp4  ← shorts con subs quemados (opcional)
thumbnail.jpg                      ← thumbnail final
youtube_description.txt            ← description con capítulos
thumb_candidates/                  ← 148 frames sin texto (para iterar)
thumbnail_variants/                ← 5 thumbs alternativos
```

## 🔄 Para iterar (feedback v3.1)

Cambios pequeños → editar JSON, re-render:
```bash
notepad work/timeline_v3.json  # modificar in/out, pull_quote, etc.
python scripts/render_v3.py work/timeline_v3.json
```

Cambios estructurales → editar script generator + regenerar:
```bash
notepad scripts/build_timeline_v3.py
python scripts/build_timeline_v3.py  # regenera timeline_v3.json
python scripts/render_v3.py work/timeline_v3.json
```

## 🗂️ Para empezar otro viaje (cleanup)

```bash
# Backup del actual + estructura limpia
python scripts/cleanup_workspace.py "nombre_viaje_anterior"
# Mueve raw/, work/, output/ → projects/<nombre>/

# Después: copiar clips nuevos a raw/ y repetir desde Paso 2
```

## ⏱️ Tiempo total estimado primer viaje

| Paso | Quién | Tiempo |
|---|---|---|
| 1-2: Setup + anotación | Tú | 10-30 min |
| 3-6: Análisis automático | CPU | 1.5 hr |
| 5: Validar contact sheet | Tú | 1 min |
| 7: Cross-reference | CPU + 5 min lectura | 10 min |
| 8: Construir timeline | Tú + Claude | 30 min |
| 9: Assets | CPU | 15 min |
| 10-12: Render + Shorts + thumb | CPU | 45 min |
| 13: Validación final | Tú | 5 min |
| **TOTAL** | — | **~4 hrs (40 min de tu atención)** |

## 🆘 Si algo falla

1. Buscar error en `TROUBLESHOOTING.md`
2. Verificar el log relevante en `work/`
3. Confirmar que setup está completo (`SETUP.md` checklist)
4. Decir a Claude el error específico

## 🎯 Recomendación final

**Antes de hacer tu primer viaje real**, hacé un TEST con:
- 5-10 clips GoPro de cualquier paseo corto
- Anotación mínima (solo lo crítico)
- Correr pipeline completo
- Producir el video aunque sea malo

Esto valida que TODO funciona en tu máquina. Mejor descubrir bugs ahora que durante tu viaje épico.
