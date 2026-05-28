# 🌱 SEED — Vlog Moto @yecoCR

Plantilla **self-contained** para producir vlogs largos del canal **@yecoCR** desde clips GoPro crudos. Basado en el pipeline validado en "De La Montaña al Pacífico" (mayo 2026).

## ✅ Estado de completitud

| Componente | Status |
|---|---|
| Documentación (6 md) | ✅ Completa |
| Scripts (22 .py + env.sh) | ✅ Incluidos |
| Templates (yaml + json + md) | ✅ Incluidos |
| Bootstrap (new_project.py) | ✅ Funcional |
| Orquestador (orchestrator.py) | ✅ Funcional |
| Ejemplo real | ✅ Anotación de Los Santos→Quepos |
| Música/fonts/LUT/logo | ⚠️ **Compartidos** en `../music/`, `../reference/` (NO duplicados en seed) |
| Multi-project (paths parametrizados) | ❌ Pendiente — single-project por ahora |
| YAML → timeline.json auto | ❌ Pendiente — yo lo escribo a mano por viaje |

## 📋 Estructura

```
seed/
├── README.md                       ← entry point (este archivo)
├── 00_SETUP.md                     ← instalación completa desde cero
├── 01_PIPELINE.md                  ← workflow paso a paso (9 fases)
├── 02_PREFERENCES.md               ← defaults del canal yeco
├── 03_INPUTS_REQUIRED.md           ← qué pedir al usuario
├── 04_TROUBLESHOOTING.md           ← errores conocidos + soluciones
├── 05_TIER_SYSTEM.md               ← catálogo de 18 mejoras
├── 06_FUTURE_IMPROVEMENTS.md       ← roadmap + research 2026
├── 07_FILMING_PLAYBOOK.md          ← pre/on/post-trip checklists + shot list
├── 08_BRAND_IDENTITY.md            ← voice, tone, colors, branding
├── 09_PUBLISHING_PLAYBOOK.md       ← titles, hashtags, cross-platform, analytics
├── 10_REFERENCE_CREATORS.md        ← Sinewan, Itchy Boots, FortNine — qué robar
├── 11_VIRAL_MOMENTS_CATALOG.md     ← qué tipos de momentos viralizan
├── 12_BACKUP_STRATEGY.md           ← 3-2-1 backup rule + recovery
├── 13_AI_CAPABILITIES_GAPS.md      ← honest assessment + scripts compensatorios
├── templates/
│   ├── clip_annotation.yaml        ← plantilla anotación clips
│   ├── timeline_skeleton.json      ← skeleton timeline editable
│   └── youtube_description.md      ← plantilla descripción YT
├── scripts/                         ← TODOS los 22 scripts copiados
│   ├── SCRIPTS_CATALOG.md          ← catálogo + descripción de cada uno
│   ├── orchestrator.py             ← runner del pipeline en orden
│   ├── new_project.py              ← bootstrap nuevo viaje
│   ├── env.sh                      ← env helpers
│   ├── inventory.py
│   ├── detect_rotation.py
│   ├── detect_orientation_cv.py
│   ├── build_contact_sheet.py
│   ├── whisper_batch.py
│   ├── whisper_retranscribe_largev3.py
│   ├── extract_gps_batch.py
│   ├── geocode_route.py
│   ├── build_route_map.py
│   ├── build_script.py
│   ├── cross_reference_transcripts.py
│   ├── build_thumb_gallery.py
│   ├── build_thumb_bestof.py
│   ├── generate_srt.py
│   ├── generate_thumbnail_variants.py
│   ├── generate_final_thumbnail.py
│   ├── generate_youtube_description.py
│   ├── download_music_v3.py
│   ├── render_v3.py                ← el render principal
│   └── extract_samples.py
└── examples/
    └── annotation_example_los_santos_quepos.yaml  ← ejemplo REAL
```

## 🚀 Setup (desde cero)

Si NO tenés el entorno instalado, leer **`00_SETUP.md`** primero. Te guía paso a paso.

O para setup automático:
```bash
python seed/scripts/setup_environment.py
```

Instala Python deps, baja fonts, baja logo del canal, baja música base, copia scripts del seed al working dir, verifica todo. ~15-20 min.

### Requisitos mínimos pre-instalación
- Windows 10/11
- Python 3.10+ (`winget install Python.Python.3.12`)
- ffmpeg (`winget install Gyan.FFmpeg`)
- yt-dlp (`winget install yt-dlp.yt-dlp`)

El script `setup_environment.py` verifica que estos 3 existan y maneja el resto.

## 🎬 Workflow para nuevo viaje (single-project)

**⚠️ Importante**: por ahora el sistema asume UN viaje activo a la vez en `C:\Users\Usuario\Videos\video\`. Para empezar uno nuevo:

```bash
# 1. Backup del viaje anterior (manual)
mv C:/Users/Usuario/Videos/video/raw      C:/Users/Usuario/Videos/video/projects/<viaje_anterior>/raw
mv C:/Users/Usuario/Videos/video/work     C:/Users/Usuario/Videos/video/projects/<viaje_anterior>/work
mv C:/Users/Usuario/Videos/video/output   C:/Users/Usuario/Videos/video/projects/<viaje_anterior>/output

# 2. Crear estructura nueva
mkdir C:/Users/Usuario/Videos/video/raw C:/Users/Usuario/Videos/video/work C:/Users/Usuario/Videos/video/output

# 3. Copiar clips nuevos a raw/

# 4. Llenar anotaciones (copiar template):
cp seed/templates/clip_annotation.yaml clip_annotation.yaml
# Editar con tu info

# 5. Decirle a Claude:
#    "Aplica el pipeline del seed. Anotaciones en clip_annotation.yaml. Viaje: <nombre>"
```

**Yo (Claude) entonces**:
1. Leo `02_PREFERENCES.md` para saber tus defaults
2. Leo tu `clip_annotation.yaml`
3. Corro `python seed/scripts/orchestrator.py --stage analysis` (~1 hr CPU)
4. Reviso outputs, valido orientación
5. Decido qué clips re-transcribir con large-v3
6. Cross-referencia tu anotación con transcripts → quotes exactas
7. Escribo `build_timeline_v3.py` custom para este viaje
8. Genero `timeline_v3.json` + ejecuto `render_v3.py`
9. Genero SRT, thumbnail, description, Shorts vertical
10. Te entrego los 5 outputs estándar

## 📦 Outputs estándar por viaje

En `output/`:
- `vlog_v3_<NOMBRE>.mp4` (12-16 min, 1080p, ~1.5-2 GB)
- `vlog_v3_<NOMBRE>.srt` (subtítulos español)
- `vlog_v3_SHORTS.mp4` (60-90s, 1080x1920 vertical, ~50 MB)
- `thumbnail.jpg` (1920x1080 con branding canal)
- `youtube_description.txt` (capítulos + atribuciones + hashtags)
- `thumb_candidates/` (148 frames para iterar)
- `thumbnail_variants/` (5 thumbs alternativos)

## ⏱️ Tiempos típicos

| Fase | Quién | Tiempo |
|---|---|---|
| Anotación clips | Tú | 15-30 min |
| Decisiones confirmar defaults | Tú | 2-5 min |
| Análisis automático | CPU | 1-1.5 hr |
| Render full + Shorts + thumb | CPU | 40-60 min |
| **Wall-clock total** | — | **~3-4 hrs** |
| **Tu atención humana** | — | **~30-45 min** |

## 📚 Por dónde empezar a leer

1. **`README.md`** (este) — overview
2. **`02_PREFERENCES.md`** — entender qué ya está decidido
3. **`03_INPUTS_REQUIRED.md`** — qué necesitamos cada viaje
4. **`01_PIPELINE.md`** — workflow completo si querés profundizar
5. **`examples/annotation_example_los_santos_quepos.yaml`** — ejemplo real
6. **`06_FUTURE_IMPROVEMENTS.md`** — qué mejoras vienen / qué investigar

## 🛠️ Si querés explorar mejoras

Ver `06_FUTURE_IMPROVEMENTS.md` para roadmap. Las top 3 prioridades:
1. **YAML → timeline.json automático** (eliminar mi paso manual)
2. **Multi-project support real** (paths parametrizados)
3. **Film grain + chromatic aberration** (look más cinematográfico)

## 🆘 Si algo falla

Ver **`04_TROUBLESHOOTING.md`** — incluye los errores reales encontrados en producción y cómo resolverlos. Cubre rotación, Whisper, ffmpeg, Python venv, Pillow, yt-dlp, geocoding, audio mastering.

## 🤖 Cómo invocarme

```
"Aplica el pipeline del seed para el viaje <nombre>.
Anotaciones están en clip_annotation.yaml.
Sigue preferencias guardadas."
```

O específico:
```
"Sólo corre la fase de análisis del seed sobre los clips que están en raw/"
"Ya tengo timeline_v3.json hecho, ejecuta el render"
"Hay un bug en el render — consulta 04_TROUBLESHOOTING.md"
```
