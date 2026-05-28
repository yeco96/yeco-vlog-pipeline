# Pipeline Vlog Moto Multiproyecto — @yecoCR

Repositorio del pipeline de producción de vlogs para el canal de YouTube
[@yecoCR](https://www.youtube.com/@yecoCR) (motoaventura Costa Rica). Convierte
clips GoPro crudos en vlogs largos (12-16 min) + Shorts 9:16 + thumbnail + SRT
+ descripción YouTube con capítulos.

## Estructura

```
.
├── seed/                # Templates + docs + scripts canonicales (single source)
│   ├── scripts/         # 23 scripts canonicales (render, transcripción, etc.)
│   ├── 00_SETUP.md      # instalación del entorno
│   ├── 01_PIPELINE.md   # workflow paso a paso
│   ├── 02_PREFERENCES.md
│   ├── 05_TIER_SYSTEM.md
│   ├── 15_MULTI_PROJECT.md
│   └── ...
├── scripts/             # Hardlinks de seed/scripts/ (mismo inode, edit syncs)
│   ├── render_v3.py     # ← hardlink al seed canonical
│   ├── ...              # 22 shared scripts hardlinked
│   ├── env.sh           # helper para exportar paths
│   └── legacy/          # versiones obsoletas (render_v5, render_pipeline, etc.)
├── projects/            # Un directorio por viaje editado
│   ├── providencia_v3/  # "Vamos al Cielo" - Providencia de Dota
│   ├── quepos_2025-06-22/  # "Entre Más Abajo Más Bonito"
│   ├── poas_v3/         # Volcán Poás
│   ├── montana/         # "De La Montaña al Pacífico" (Los Santos → Quepos)
│   └── archive/
├── reference/           # Assets que SÍ se commitean
│   ├── branding/        # logo del canal
│   ├── fonts/           # BebasNeue, Anton (SIL OFL)
│   ├── luts/            # yecoCR_Orange_and_teal.cube
│   ├── rnnoise/         # sh.rnnn modelo AI denoise (~300KB)
│   └── videos/          # ⚠️ downloads del canal — gitignored
├── raw/                 # ⚠️ GoPro clips originales — gitignored (~71GB)
├── raw_proxy/           # ⚠️ Proxies 480p para preview — gitignored
├── output/              # ⚠️ MP4 finales — gitignored
├── music/               # ⚠️ Pixabay royalty-free — gitignored
├── sfx/                 # ⚠️ SFX Pixabay — gitignored
└── work/                # ⚠️ Intermedios pesados — gitignored (JSONs pequeños sí commit)
```

## Stack técnico

- **ffmpeg + ffprobe**: winget bundle `yt-dlp.FFmpeg` (master build con libzimg)
- **yt-dlp**: bajar música Pixabay y videos de referencia
- **Python 3.12** en venv `.venv/`
  - `faster-whisper` (medium + large-v3 transcripción)
  - `scenedetect` + `opencv-python` (análisis visual, rotación)
  - `gopro-overlay` (extracción GPX de metadata GoPro)
  - `folium` (mapa de ruta interactivo)
  - `Pillow` (thumbnails)
- **Hardware**: Intel UHD iGPU (sin NVIDIA), renders CPU x264

## Quick start

### Arrancar un viaje nuevo

```bash
python seed/scripts/new_project.py "<nombre_viaje>"
# 1. Copiar/hardlinkear clips GoPro a raw/
# 2. Llenar projects/<nombre>/work/clip_annotation.yaml
# 3. Seguir seed/01_PIPELINE.md
```

### Re-renderizar un viaje existente

```bash
# Full 1080p (~25-30 min)
python seed/scripts/render_v3.py projects/<viaje>/work/timeline_v3_<viaje>.json

# Preview rápido sobre proxies 480p (~3-5 min, skip LUT/grain)
python seed/scripts/render_v3.py projects/<viaje>/work/timeline_v3_<viaje>.json --proxy

# Target loudnorm por plataforma
python seed/scripts/render_v3.py <timeline> --target=youtube  # default I=-14 TP=-1.5
python seed/scripts/render_v3.py <timeline> --target=shorts   # I=-14 TP=-1.0
```

### Render pipeline en alto nivel

1. **Análisis automático** (~1-3 hrs CPU, sin atención): inventory, rotación, Whisper, GPS, geocoding, scoring
2. **Anotación humana** clip-por-clip (~15 min): el usuario llena `clip_annotation.yaml`
3. **Build timeline JSON** + diseño narrativo (cronológico mejorado / story arc / documental Sinewan)
4. **Render** con ffmpeg filter_complex (vía archivo por límite Windows 32K chars)
5. **Post-render**: SRT, Shorts vertical, thumbnail, descripción YouTube

Detalles completos en `seed/01_PIPELINE.md`.

## Qué se commitea (y qué no)

✅ **Commit**:
- Scripts (Python, shell)
- Docs y READMEs (Markdown)
- Reference: fonts, LUTs, branding, RNNoise model
- Timeline JSONs por proyecto (definición del corte editorial)
- Anotaciones YAML clip-por-clip
- Output `.srt` (subtítulos finales)

❌ **Gitignore** (ver [`.gitignore`](./.gitignore)):
- Clips de video (raw, raw_proxy, output) — ~71GB raw solo
- Audio (music, sfx) — copyright Pixabay
- Intermedios pesados (transcripts JSON masivos, contact sheets JPG, frame samples)
- Python venv (`.venv/`), `__pycache__/`, cachés
- Reference videos (downloads del canal por copyright)

## Vlogs producidos

| Proyecto | Título | Estado |
|---|---|---|
| `montana/` | "De La Montaña al Pacífico" (Los Santos → Quepos) | ✅ Publicado en YouTube |
| `providencia_v3/` | "Vamos al Cielo" (Providencia de Dota) | Renderizado, pending review |
| `quepos_2025-06-22/` | "Entre Más Abajo Más Bonito" (Tarrazú → Quepos) | Renderizado, pending review |
| `poas_v3/` | Volcán Poás | Renderizado, pending review |

## Sistema multi-proyecto

Cada viaje vive self-contained en `projects/<viaje>/`. Los clips raw se
**hardlinkean** del directorio raíz `raw/` (cero costo de disco, mismo inode).
Patrón documentado en `seed/15_MULTI_PROJECT.md`.

Los scripts compartidos (render, whisper, inventory, etc.) viven en
`seed/scripts/` y están **hardlinkeados** a `scripts/` — single source of truth,
edit en cualquiera afecta ambas vistas.

## Sistema de mejoras Tier

18 técnicas probadas para vlogs moto agrupadas en 3 tiers (quick wins → polish
→ big swings). Detalles en `seed/05_TIER_SYSTEM.md`.

## Contribuir

Este es un repo personal de pipeline de producción. Las decisiones del canal
(LUT, fonts, audio targets) están en `seed/02_PREFERENCES.md`.

---

**Stack**: Python 3.12 · ffmpeg · faster-whisper · OpenCV · Pillow · folium
**Plataforma**: Windows 11 + Intel UHD iGPU
**Autor**: [@yecoCR](https://www.youtube.com/@yecoCR)
