# docs/ — índice de documentación del pipeline @yecoCR

Documentación del pipeline de producción de vlogs largos para
[@yecoCR](https://www.youtube.com/@yecoCR). Para reglas operativas que la AI
debe respetar, ver `../CLAUDE.md` (carga automática). Para overview público
del repo, ver `../README.md`.

## Layout del repo (resumen)

El repo está aplanado (no hay `seed/`). La fuente única de scripts vive en
`scripts/` raíz; cada viaje es self-contained en `projects/<viaje>/`.

```
video/
├── CLAUDE.md             ← reglas AI (auto-load por sesión)
├── README.md             ← overview público
├── docs/                 ← este folder
├── scripts/              ← ÚNICA fuente de scripts compartidos
├── templates/            ← clip_annotation.yaml, timeline_skeleton.json, status_skeleton.yaml
├── examples/             ← anotaciones + build_timeline reales
├── reference/            ← LUT, fonts, branding, rnnoise (commiteado)
└── projects/<viaje>/     ← un viaje self-contained (raw/work/output/scripts/status.yaml)
```

## Índice de docs

| # | Doc | Cuándo leer |
|---|---|---|
| ★★ | `COMO_HACER_UN_VIDEO.md` | **MASTER PLAYBOOK** — entry point para AI y humanos. Pipeline 10 fases + índice 55 scripts + decision trees + workflow obligatorio |
| ★ | `OBJETIVO.md` | **Norte editorial del canal** — qué buscamos, esencia, brechas, decisiones |
| 00 | `00_SETUP.md` | Primera vez — instalar Python, ffmpeg, venv, fonts |
| 02 | `02_PREFERENCES.md` | **Decisiones del canal ya tomadas** — LUT, fonts, audio, narrativa, tier |
| — | `PULL_QUOTES_GUIDE.md` | Criterios para pull-quotes naturales (no robóticos) |
| 04 | `04_TROUBLESHOOTING.md` | Errores reales encontrados en producción + fix |
| 05 | `05_TIER_SYSTEM.md` | 18 mejoras agrupadas en 3 tiers |
| 06 | `06_FUTURE_IMPROVEMENTS.md` | Roadmap + investigación 2026 |
| 07 | `07_FILMING_PLAYBOOK.md` | Pre/on/post-trip checklist + shot list |
| 08 | `08_BRAND_IDENTITY.md` | Voice, tone, colores, branding |
| 09 | `09_PUBLISHING_PLAYBOOK.md` | Titles, hashtags, cross-platform, analytics |
| 10 | `10_REFERENCE_CREATORS.md` | Sinewan, Itchy Boots, FortNine — qué imitar |
| 11 | `11_VIRAL_MOMENTS_CATALOG.md` | Qué tipos de momentos viralizan |
| 12 | `12_BACKUP_STRATEGY.md` | Regla 3-2-1 + recovery |
| 13 | `13_AI_CAPABILITIES_GAPS.md` | Honest assessment + scripts compensatorios |
| 14 | `14_QUICKSTART_TUTORIAL.md` | Walkthrough end-to-end con un viaje ejemplo |
| 15 | `15_MULTI_PROJECT.md` | Patrón hardlinks + `projects/<viaje>/` |
| 16 | `16_ADRENALINE_SCORING.md` | Scoring multi-señal sin telemetría GoPro |
| — | `MUSIC_CATALOG.md` | Tracks Pixabay descargados y su mood |

## Workflow para un viaje nuevo

```bash
# 1. Bootstrap del viaje (crea projects/<nombre>/ con README, status.yaml, etc.)
python scripts/new_project.py "<nombre_viaje>"

# 2. Hardlinkear clips GoPro a projects/<nombre>/raw/
#    (usar Python os.link — NO mklink desde bash, falla silente)

# 3. Llenar la anotación humana clip-por-clip
cp templates/clip_annotation.yaml projects/<nombre>/clip_annotation.yaml
# editar...

# 4. Decirle a la AI:
#    "Aplica el pipeline para el viaje <nombre>. Anotación lista. Defaults canal."
```

La AI entonces:

1. Lee `CLAUDE.md` + `docs/02_PREFERENCES.md` + `projects/<nombre>/clip_annotation.yaml`.
2. Corre análisis: `python scripts/orchestrator.py --stage analysis --project <nombre>` (~1 hr CPU).
3. Revisa outputs (rotación, transcripts, GPS, geocode, scoring).
4. Decide qué clips re-transcribir con large-v3.
5. Cross-referencia anotación ↔ transcripts → quotes literales.
6. Escribe `projects/<nombre>/scripts/build_timeline_<nombre>.py` custom.
7. Genera `projects/<nombre>/work/timeline_v3_<nombre>.json`.
8. Renderiza: `python scripts/render_v3.py projects/<nombre>/work/timeline_v3_<nombre>.json`.
9. Post-render: SRT, thumb, descripción YouTube, Shorts vertical.
10. Actualiza `projects/<nombre>/status.yaml`.

## Re-editar un vlog ya renderizado

Cada `projects/<viaje>/` tiene todo lo necesario. Para cambiar el corte:

```bash
# 1. Editar el timeline
$EDITOR projects/<viaje>/work/timeline_v3_<viaje>.json

# 2. Verificar hardlinks vigentes en projects/<viaje>/raw/
ls projects/<viaje>/raw/ | head

# 3. Re-renderizar
python scripts/render_v3.py projects/<viaje>/work/timeline_v3_<viaje>.json

# 4. Re-correr post-render del viaje
python projects/<viaje>/scripts/post_render_<viaje>.py
```

## Outputs estándar por viaje

En `projects/<viaje>/output/`:

- `vlog_v3_<NOMBRE>.mp4` (12-16 min, 1080p, ~1.5-2 GB)
- `vlog_v3_<NOMBRE>.srt` (subtítulos español)
- `vlog_v3_SHORTS.mp4` (60-90 s vertical, ~50 MB)
- `thumbnail.jpg` (1920×1080 con branding)
- `youtube_description.txt` (capítulos + atribuciones + hashtags)
- `thumb_candidates/` (148 frames para iterar)
- `thumbnail_variants/` (5 thumbs alternativos)

## Tiempos típicos por viaje

| Fase | Quién | Tiempo |
|---|---|---|
| Anotación clips | Usuario | 15-30 min |
| Confirmar defaults | Usuario | 2-5 min |
| Análisis automático | CPU | 1-1.5 hr |
| Render full + Shorts + thumb | CPU | 40-60 min |
| **Wall-clock total** | — | **~3-4 hrs** |
| **Atención humana** | — | **~30-45 min** |

## Cómo invocar a la AI

```
"Aplica el pipeline para el viaje <nombre>. Anotación en
projects/<nombre>/clip_annotation.yaml. Sigue defaults guardados."
```

O específico:

```
"Sólo corre la fase de análisis sobre projects/<nombre>/raw/"
"Ya tengo timeline_v3.json — ejecutá el render"
"Hay un bug en el render — consulta docs/04_TROUBLESHOOTING.md"
```
