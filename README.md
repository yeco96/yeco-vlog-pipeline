# Pipeline Vlog Moto Multiproyecto — @yecoCR

Repositorio del pipeline de producción de vlogs para el canal de YouTube
[@yecoCR](https://www.youtube.com/@yecoCR) (motoaventura Costa Rica). Convierte
clips GoPro crudos en vlogs largos (22-30 min) + Shorts 9:16 + thumbnail + SRT
+ descripción YouTube con capítulos.

## 🚨 Entry point — leer antes de tocar nada

| Si sos... | Leer primero |
|---|---|
| 🤖 **Cualquier agente AI (Cursor, Aider, Codex CLI, Cline, Copilot CLI, etc.)** | [`AGENTS.md`](AGENTS.md) (canonical portable, auto-cargado por la mayoría de harnesses) → luego [`docs/COMO_HACER_UN_VIDEO.md`](docs/COMO_HACER_UN_VIDEO.md) |
| 🤖 **Claude Code** | [`CLAUDE.md`](CLAUDE.md) (auto-cargado) → delega a [`AGENTS.md`](AGENTS.md) → luego [`docs/COMO_HACER_UN_VIDEO.md`](docs/COMO_HACER_UN_VIDEO.md) |
| 👤 **Vos (humano) por primera vez** | [`docs/COMO_HACER_UN_VIDEO.md`](docs/COMO_HACER_UN_VIDEO.md) — playbook 10 fases con comandos exactos |
| 🛠️ **Vos retomando un proyecto** | `projects/<viaje>/status.yaml` — estado + decisiones tomadas |
| 🎯 **Decisiones editoriales del canal** | [`docs/OBJETIVO.md`](docs/OBJETIVO.md) — norte editorial (manda sobre cualquier otro doc) |
| ⚠️ **Gotchas validados en producción** | [`docs/DECISIONES_CANAL.md`](docs/DECISIONES_CANAL.md) — orientation flips, dialogue dup, proxy validation, GoPro chapters |

## Estructura

```
.
├── scripts/             # SINGLE SOURCE de todos los scripts ejecutables
│   ├── render_v3.py     # render canonical (LUT + RNNoise + grain + ...)
│   ├── build_proxies.py
│   ├── validate_pacing.py
│   ├── analyze_music_beats.py
│   ├── auto_reframe_shorts.py
│   ├── build_text_overlays.py
│   ├── inventory.py, whisper_batch.py, detect_rotation.py, extract_gps_batch.py, ...
│   ├── new_project.py, orchestrator.py, self_contain_project.py, ...
│   ├── env.sh
│   └── legacy/          # referencias preservadas (render_v5 para features futuras, retranscribe_collapsed template)
├── docs/                # Documentación (raíz = lo que la AI lee en cada video)
│   ├── COMO_HACER_UN_VIDEO.md   # ← MASTER PLAYBOOK (entry point)
│   ├── OBJETIVO.md              # norte editorial del canal
│   ├── PREFERENCES.md           # defaults editoriales narrativos
│   ├── TROUBLESHOOTING.md       # errores conocidos
│   ├── MUSIC_CATALOG.md         # tracks disponibles por mood
│   ├── PULL_QUOTES_GUIDE.md     # criterios pull-quotes naturales
│   ├── setup/                   # onboarding (SETUP, QUICKSTART_TUTORIAL)
│   ├── reference/               # convenciones técnicas (MULTI_PROJECT, ADRENALINE_SCORING)
│   ├── editorial/               # branding + referencias (TIER_SYSTEM, FILMING, BRAND, PUBLISHING, ...)
│   └── meta/                    # contexto AI/roadmap/backup (FUTURE, BACKUP, AI_GAPS)
├── templates/           # clip_annotation.yaml, timeline_skeleton.json, ...
├── examples/            # annotation_example_*.yaml, build_timeline_*.py
├── requirements.txt     # Python deps
├── projects/            # Un directorio self-contained por viaje
│   ├── providencia_v3/  # "Vamos al Cielo" - Providencia de Dota
│   │   ├── scripts/     # scripts per-proyecto (build_timeline, post_render, ...)
│   │   ├── work/        # JSONs: timeline_v3, inventory, gps, geocode, ...
│   │   ├── README.md
│   │   └── clip_annotation.yaml
│   ├── quepos_2025-06-22/   # "Entre Más Abajo Más Bonito"
│   ├── poas_v3/         # Volcán Poás
│   ├── DeLaMontana_alPacifico/   # "De La Montaña al Pacífico" (Los Santos → Quepos)
│   │   └── work/_archive/<fecha>_<desc>/  # versiones viejas archivadas (timelines, scratch)
│   └── archive/         # ⚠️ POCs viejos (Remotion, etc.) — gitignored
├── reference/           # Assets que SÍ se commitean
│   ├── branding/        # logo del canal
│   ├── fonts/           # BebasNeue, Anton (SIL OFL)
│   ├── luts/            # yecoCR_Orange_and_teal.cube
│   ├── rnnoise/         # sh.rnnn modelo AI denoise (~300KB)
│   └── videos/          # ⚠️ downloads del canal + yeco_ref/ — gitignored
├── music/               # ⚠️ Pixabay royalty-free — gitignored
└── sfx/                 # ⚠️ SFX Pixabay — gitignored
```

> `raw/`, `raw_proxy/`, `work/`, `output/` ya **no existen** en la raíz. Cada
> viaje los tiene self-contained bajo `projects/<viaje>/` (ver `docs/reference/MULTI_PROJECT.md`).

## Stack técnico

- **ffmpeg + ffprobe**: winget bundle `yt-dlp.FFmpeg` (master build con libzimg)
- **yt-dlp**: bajar música Pixabay y videos de referencia
- **Python 3.12** en venv `.venv/`
  - `faster-whisper` (medium + large-v3 transcripción)
  - `scenedetect` + `opencv-python` (análisis visual, rotación)
  - `gopro-overlay` (extracción GPX de metadata GoPro)
  - `librosa` (beat detection)
  - `folium` (mapa de ruta)
  - `Pillow` (thumbnails + motion graphics PNG sequences)
- **Hardware**: Intel UHD iGPU (sin NVIDIA), renders CPU x264

## Quick start

### Arrancar un viaje nuevo

```bash
python scripts/new_project.py "<nombre_viaje>"
# 1. Copiar/hardlinkear clips GoPro a raw/
# 2. Llenar projects/<nombre>/clip_annotation.yaml (template en templates/)
# 3. Seguir docs/COMO_HACER_UN_VIDEO.md (master playbook)
```

### Re-renderizar un viaje existente

```bash
# Full 1080p (~25-30 min)
python scripts/render_v3.py projects/<viaje>/work/timeline_v3_<viaje>.json

# Preview rápido sobre proxies 480p (~3-5 min, skip LUT/grain)
python scripts/build_proxies.py                       # genera raw_proxy/ (prefiere LRV de GoPro)
python scripts/render_v3.py <timeline> --proxy

# Target loudnorm por plataforma
python scripts/render_v3.py <timeline> --target=youtube  # default I=-14 TP=-1.5
python scripts/render_v3.py <timeline> --target=shorts   # I=-14 TP=-1.0
```

### Otras herramientas

```bash
# Validar pacing (detecta "valle de aburrimiento")
python scripts/validate_pacing.py <timeline.json>

# Analizar beats musicales (cachea para futuros cuts-to-beat)
python scripts/analyze_music_beats.py

# Shorts vertical con auto-reframe inteligente (sigue acción vs blur)
python scripts/auto_reframe_shorts.py <input.mp4>

# Motion graphics PNG sequences (lower thirds animados, kinetic typography)
python scripts/build_text_overlays.py lower_third "ARMANDO CESPEDES · ZAPOTAL"
```

### Render pipeline en alto nivel

1. **Análisis automático** (~1-3 hrs CPU, sin atención): inventory, rotación, Whisper, GPS, geocoding, scoring
2. **Anotación humana** clip-por-clip (~15 min): el usuario llena `clip_annotation.yaml`
3. **Build timeline JSON** + diseño narrativo (cronológico / story arc / documental Sinewan)
4. **Render** con ffmpeg filter_complex (vía archivo por límite Windows 32K chars)
5. **Post-render**: SRT, Shorts vertical, thumbnail, descripción YouTube

Detalles completos en `docs/COMO_HACER_UN_VIDEO.md` (master playbook).

## Qué se commitea (y qué no)

✅ **Commit**:
- Scripts (Python, shell) — `scripts/` único, sin duplicación
- Docs y READMEs (Markdown)
- Reference: fonts, LUTs, branding, RNNoise model
- Timeline JSONs por proyecto (definición del corte editorial)
- Anotaciones YAML clip-por-clip
- Output `.srt` (subtítulos finales)

❌ **Gitignore** (ver [`.gitignore`](./.gitignore)):
- Clips de video (raw, raw_proxy, output) — ~71GB raw solo
- Audio (music, sfx) — copyright Pixabay
- Intermedios pesados (transcripts JSON masivos, contact sheets, frame samples)
- Python venv (`.venv/`), `__pycache__/`, cachés
- Reference videos (downloads del canal por copyright)
- `projects/archive/` (POCs viejos, ~47K archivos node_modules)

## Vlogs producidos

| Proyecto | Título | Estado |
|---|---|---|
| `DeLaMontana_alPacifico/` | "De La Montaña al Pacífico" (Los Santos → Quepos) | ✅ Publicado en YouTube |
| `providencia_v3/` | "Vamos al Cielo" (Providencia de Dota) | Renderizado, pending review |
| `quepos_2025-06-22/` | "Entre Más Abajo Más Bonito" (Tarrazú → Quepos) | Renderizado, pending review |
| `poas_v3/` | Volcán Poás | Renderizado, pending review |

## Sistema multi-proyecto

Cada viaje vive **self-contained** en `projects/<viaje>/`:
- `projects/<viaje>/scripts/` — scripts específicos (build_timeline_*, post_render_*)
- `projects/<viaje>/work/` — JSONs del proyecto (timeline, inventory, gps, ...)
- `projects/<viaje>/clip_annotation.yaml` — anotación humana clip-por-clip

Los clips raw se **hardlinkean** del directorio raíz `raw/` (cero costo de disco,
mismo inode). Patrón documentado en `docs/reference/MULTI_PROJECT.md`.

Los scripts compartidos (render, whisper, inventory, etc.) viven en `scripts/`
como **única fuente**. Per-project scripts usan paths relativos a su propio
`PROJECT_DIR` (via `__file__`) — son portables y re-runnable.

## Sistema de mejoras Tier

18 técnicas probadas para vlogs moto agrupadas en 3 tiers (quick wins → polish
→ big swings). Detalles en `docs/editorial/TIER_SYSTEM.md`.

## Contribuir

Repo personal de pipeline de producción. Las decisiones del canal (LUT, fonts,
audio targets, narrativa) están en `docs/PREFERENCES.md`.

---

**Stack**: Python 3.12 · ffmpeg · faster-whisper · OpenCV · librosa · Pillow · folium
**Plataforma**: Windows 11 + Intel UHD iGPU
**Autor**: [@yecoCR](https://www.youtube.com/@yecoCR)
