# 📜 Catálogo de scripts (deprecated — ver docs/COMO_HACER_UN_VIDEO.md)

> ⚠️ **Este doc está DEPRECATED.** El índice completo y actualizado de los 55+
> scripts vive ahora en [`docs/COMO_HACER_UN_VIDEO.md`](../docs/COMO_HACER_UN_VIDEO.md)
> sección "Índice de scripts" — agrupado por fase con qué hace cada uno + cuándo
> usarlo + ETA.
>
> Conservado por ahora como referencia rápida histórica. Si una AI lee esto,
> el master playbook es `docs/COMO_HACER_UN_VIDEO.md`.

Layout actual (multi-proyecto, post-cleanup mayo 2026):
```
C:\Users\Usuario\Videos\video\
├── scripts/       ← TODOS los scripts compartidos (55+, single source)
├── docs/          ← documentación (entry: COMO_HACER_UN_VIDEO.md)
├── projects/<viaje>/  ← UN viaje self-contained (raw, work, output, scripts custom)
├── reference/     ← fonts, LUTs, branding, sh.rnnn (shared)
├── music/         ← tracks Pixabay (shared)
├── sfx/           ← SFX pack (whoosh, impact, ding, motor, ambient)
└── .venv/         ← Python 3.12
```

## 🎯 Scripts por fase

### Setup
| Script | Qué hace |
|---|---|
| `env.sh` | Exporta PATH para ffmpeg/yt-dlp + dirs del proyecto |

### Fase 2: Análisis automático
| Script | Output | Tiempo |
|---|---|---|
| `inventory.py` | `work/inventory.json` | 5 min |
| `detect_rotation.py` | `work/rotation.json` (metadata-based) | 2 min |
| `extract_samples.py` | `work/samples_raw/*.jpg` (frames sin rotar) | 5 min |
| `detect_orientation_cv.py` | `work/orientation_cv.json` (CV-based, combina con metadata) | 10 min |
| `build_contact_sheet.py` | `work/contact_sheet_orientation.jpg` (validación visual) | 1 min |
| `whisper_batch.py` | `work/transcripts/*.json` (modelo medium) | 30-60 min |
| `extract_gps_batch.py` | `work/gpx/*.gpx` + `work/gps_track.json` | 15 min |
| `geocode_route.py` | `work/geocode.json` (lugar por clip) | 1 min |
| `build_route_map.py` | `work/route_map.html` (interactivo) | 1 min |
| `build_script.py` | `work/script_analysis.json` (scoring + quotes) | <1 min |

### Fase 4: Re-transcripción selectiva
| Script | Output | Cuándo usar |
|---|---|---|
| `whisper_retranscribe_largev3.py` | `work/transcripts_v3/*.json` | Cuando medium colapsó segmentos en clips críticos. **Editar la lista CLIPS al inicio del script** |

### Fase 4: Cross-reference
| Script | Output | Notas |
|---|---|---|
| `cross_reference_transcripts.py` | Print con quotes exactas en cada timestamp anotado | **Editar QUERIES al inicio del script** según anotaciones del usuario |

### Fase 7: Assets
| Script | Output | Tiempo |
|---|---|---|
| `download_music_v3.py` | `music/0X_*.mp3` (6 tracks adicionales) | 3 min |
| `build_thumb_gallery.py` | `output/thumb_candidates/*.jpg` (148 frames) | 5 min |
| `build_thumb_bestof.py` | `work/contact_sheet_bestof.jpg` (16 best) | 1 min |
| `generate_thumbnail_variants.py` | `output/thumbnail_variants/*.jpg` (5 con texto) | 1 min |

### Fase 8: Render
| Script | Output | Notas |
|---|---|---|
| **`render_v3.py <timeline.json>`** | `output/<vlog>.mp4` + chapters metadata | **El que renderiza todo**. Toma timeline.json como arg |
| `generate_srt.py` | `output/<vlog>.srt` | Lee `work/timeline_v3.json` |
| `generate_final_thumbnail.py` | `output/thumbnail.jpg` | Usa frame del vlog renderizado + LUT |
| `generate_youtube_description.py` | `output/youtube_description.txt` | Capítulos + atribuciones + hashtags |

## 🎼 Scripts personalizables (custom por viaje)

Estos son **plantillas** que se editan a mano por proyecto:

- **`build_timeline_v3.py`** (no copiado al seed — es código custom por viaje)
  - Cada viaje tiene su propio `build_timeline_v3.py` con clips, in/out, pull-quotes, etc.
  - Skeleton para empezar: `templates/timeline_skeleton.json`
  - Ejemplo real: ver `examples/annotation_example_los_santos_quepos.yaml` y el `build_timeline_v3.py` que se hizo basado en él.

## ⚙️ Scripts NO incluidos (obsoletos / POC)

- `whisper_poc.py` — POC inicial para comparar modelos
- `render_pipeline.py` — versión 1 del render (superseded por render_v3.py)
- `timeline_builder.py` — versión 1 (superseded)
- `build_timeline_v2.py` — versión 2 (superseded)
- `summarize_channel.py` — one-off para análisis inicial del canal
- `extract_samples.py` — incluido pero solo se usa una vez para validar orientación
- `build_shorts_timeline.py` — incluido como referencia, pero el contenido de Shorts es custom por viaje
- `generate_thumbnail.py` — versión 1 (superseded por generate_final_thumbnail.py)

## 🔧 Limitaciones conocidas

1. **Paths hardcoded** en todos los scripts apuntan a `C:\Users\Usuario\Videos\video\`. Para multi-proyecto, hacer find/replace antes de correr.

2. **No hay yaml → timeline.json automático**. El usuario llena `clip_annotation.yaml`, pero Claude (yo) tengo que escribir manualmente el `build_timeline_v3.py` basado en esa data. **TODO futuro**: script `yaml_to_timeline.py` que automatice esto.

3. **build_timeline_v3.py es manual por viaje**. No es genérico — cada viaje tiene su propia versión con clips/timestamps específicos.

## 🤖 Cómo invoca Claude esto

Cuando me digas "aplica el pipeline":
1. Yo verifico que clip_annotation.yaml está completo
2. Corro `python orchestrator.py --stage analysis` (en background, ~1 hr)
3. Reviso outputs de análisis con el usuario
4. Decido qué clips necesitan large-v3 → ejecuto `whisper_retranscribe_largev3.py`
5. Edito `cross_reference_transcripts.py` con los timestamps del yaml
6. Corro `python orchestrator.py --stage assets` (música, thumbnails candidatos)
7. **Escribo a mano `build_timeline_v3.py`** basado en yaml + análisis + cross-ref quotes
8. Corro `python build_timeline_v3.py` para generar `timeline_v3.json`
9. Corro `python render_v3.py work/timeline_v3.json` (~30 min)
10. Corro `generate_srt.py`, `generate_final_thumbnail.py`, `generate_youtube_description.py`
11. Render Shorts custom + convert vertical
12. Entrego los 5 outputs
