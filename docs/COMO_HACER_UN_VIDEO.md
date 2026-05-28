# Cómo hacer un video — Playbook maestro @yecoCR

**Este es el doc de entrada para cualquier trabajo de video en este repo.**
Si sos una AI (Claude, otro modelo, agente) o vos mismo arrancando una sesión, leé esta página completa antes de tocar cualquier script. Cualquier otro doc o script se referencia desde acá.

---

## 🤖 AI: empezá ACÁ — protocolo de primera interacción

Antes de ejecutar cualquier script, hacé este checklist en orden:

1. **Leer `docs/OBJETIVO.md`** — norte editorial del canal (duración target 22-30 min, micro-conflictos en títulos, slang tica, audiencia). Si entra en conflicto con cualquier otro doc, OBJETIVO manda.

2. **Identificar el proyecto activo**:
   ```bash
   ls projects/                 # listar proyectos existentes
   cat projects/<viaje>/status.yaml   # ver estado de un proyecto
   ```
   `status.yaml` te dice en qué fase está (0-10), qué decisiones se tomaron, qué pendientes hay y qué bloqueadores existen. **Es la única fuente de verdad operativa del proyecto.**

3. **Leer este doc (`COMO_HACER_UN_VIDEO.md`) completo** — todas las fases, las decisiones creativas, el índice de scripts y docs.

4. **Decidir qué fase ejecutar** según `status.yaml.stage` + lo que pide el usuario. Nunca asumir — preguntar si hay ambigüedad.

5. **Antes de cualquier render**:
   - `df -h /c` → confirmar ≥5GB libres
   - Verificar `projects/<viaje>/work/orientation_final.json` existe (sin esto, clips salen de cabeza)
   - Verificar `projects/<viaje>/clip_annotation.yaml` existe (o auto-draftearlo, ver Fase 4)

6. **Después de cualquier paso significativo**: actualizar `projects/<viaje>/status.yaml`:
   - Marcar `stages.<fase>: done` o `in_progress`
   - Agregar entry en `decisions` con fecha, fase, decisión, rationale, made_by
   - Actualizar `last_updated`
   - Si tomaste alguna decisión que rompe defaults del canal: anotarla en `overrides`

7. **Commits**: per `CLAUDE.md` global del usuario, commit per etapa significativa. Mensaje en español, 1-2 líneas, estilo del repo. NUNCA `git push` sin permiso explícito.

---

## 📚 Índice de docs — qué leer cuándo

Lectura en orden recomendado para una AI nueva. Marcado con 🔴 lo crítico, 🟡 lo importante, ⚪ lo opcional.

| Doc | Cuándo leerlo | Para qué |
|---|---|---|
| 🔴 `docs/OBJETIVO.md` | SIEMPRE antes de decisiones editoriales | Norte del canal: duración 22-30 min, voz tica, hits geográficos, anti-patrones |
| 🔴 `docs/COMO_HACER_UN_VIDEO.md` (este) | SIEMPRE | Pipeline + decisiones + índices + protocolo |
| 🔴 `projects/<viaje>/status.yaml` | Al inicio de cada sesión | Estado actual + decisiones tomadas + pendientes |
| 🟡 `docs/02_PREFERENCES.md` | Antes de render | Defaults técnicos: LUT, fonts, audio LUFS, encoder |
| 🟡 `docs/MUSIC_CATALOG.md` | Al elegir música | Tracks disponibles por mood, atribuciones |
| 🟡 `docs/15_MULTI_PROJECT.md` | Si vas a tocar `raw/` o crear viaje nuevo | Patrón hardlinks raw, self-contained |
| 🟡 `docs/05_TIER_SYSTEM.md` | Al diseñar timeline | 18 mejoras agrupadas (J-cuts, beat-snap, kinetic typo, etc.) |
| 🟡 `docs/16_ADRENALINE_SCORING.md` | Al interpretar `score_adrenaline.py` | Metodología del scoring multi-señal |
| 🟡 `docs/04_TROUBLESHOOTING.md` | Cuando algo falla | Errores conocidos + fix (rotación, Whisper, ffmpeg, pillow) |
| ⚪ `docs/07_FILMING_PLAYBOOK.md` | Pre-viaje (no edición) | Shot list / what to film |
| ⚪ `docs/10_REFERENCE_CREATORS.md` | Cuando inspirarse | Sinewan, Itchy Boots, FortNine — qué imitar / qué NO |
| ⚪ `docs/08_BRAND_IDENTITY.md` | Diseño thumbnails / overlays | Voz, tono, paleta |
| ⚪ `docs/09_PUBLISHING_PLAYBOOK.md` | Antes de subir a YouTube | Títulos, hashtags, timing |
| ⚪ `docs/11_VIRAL_MOMENTS_CATALOG.md` | Análisis de hooks | Qué momentos virales recurren |
| 🟡 `docs/PULL_QUOTES_GUIDE.md` | Antes de aceptar pull_quotes auto-generados | Criterios para que suenen naturales (no banner) — aplica a todo el canal |
| ⚪ `docs/13_AI_CAPABILITIES_GAPS.md` | Honest assessment | Qué hace bien la AI vs qué requiere humano |
| ⚪ `docs/14_QUICKSTART_TUTORIAL.md` | Si arrancás desde cero por primera vez | Setup paso a paso |
| ⚪ `docs/12_BACKUP_STRATEGY.md` | Pre/post viaje grande | 3-2-1 backup, recovery |
| ⚪ `docs/06_FUTURE_IMPROVEMENTS.md` | Cuando hay tiempo libre | Roadmap |
| ⚪ `docs/PLAN_MEJORAS.md` | Cuando se discute roadmap | Plan operativo |
| ⚪ `docs/00_SETUP.md` | Instalación inicial | Setup del entorno |
| ⚪ `docs/README.md` | Cuando alguien pregunta "qué es este repo" | Overview general |

---

## 🛠️ Índice de scripts — qué hace cada uno y cuándo usarlo

Agrupados por fase del pipeline. Todo en `scripts/`.

### Pre-trip (Fase 0 — antes de filmar)

| Script | Qué hace | Comando | ETA |
|---|---|---|---|
| `pretrip_brief.py` | **NUEVO**: genera `projects/<viaje>/pretrip_brief.md` con 7 secciones (pregunta-hook, dramas esperados, b-roll obligatorio, ruta GPS, atardecer, music mood, title placeholders). La pregunta acá es el cold open + callback final | `python scripts/pretrip_brief.py <viaje> --ruta "A → B" --km 234` | 1 min |
| `suggest_titles.py` | **NUEVO**: 5 propuestas de título estilo @yecoCR aprendiendo de `reference/metadata/channel_recent.jsonl` + signals del `clip_annotation.yaml` (lugares, climax, km, encuentros) | `python scripts/suggest_titles.py <viaje> [--lang es\|en\|auto] [--append]` | 5 seg |

### Análisis (Fase 3)

| Script | Qué hace | Comando | ETA |
|---|---|---|---|
| `inventory.py` | ffprobe sweep por clip: duración, resolución, fps, codec, GPS metadata, creation_time | `python scripts/inventory.py projects/<viaje>` | 3 min |
| `detect_rotation.py` | Lee metadata GoPro (displaymatrix, rotate tag) por clip | `python scripts/detect_rotation.py projects/<viaje>` | 3 min |
| `detect_orientation_cv.py` | Heurística CV brillo cielo/suelo por 3 frames sample por clip | `python scripts/detect_orientation_cv.py projects/<viaje>` | 10 min |
| `orientation_combine.py` | Combina meta + CV con `final_flip = meta OR cv`. **CRÍTICO** — sin esto el render sale de cabeza | `python scripts/orientation_combine.py projects/<viaje>` | 5 seg |
| `extract_gps_batch.py` | gopro-overlay extrae .gpx por clip + GPS master | `python scripts/extract_gps_batch.py projects/<viaje>` | 10 min |
| `geocode_route.py` | Reverse geocode (Nominatim) primer punto de cada clip → nombre del lugar | `python scripts/geocode_route.py projects/<viaje>` | 2 min |
| `build_route_map.py` | Mapa HTML interactivo folium con ruta completa | `python scripts/build_route_map.py projects/<viaje>` | 30 seg |
| `whisper_batch.py` | faster-whisper medium, transcripción por clip (cache reanudable) | `python scripts/whisper_batch.py projects/<viaje>` | 30-40 min |
| `whisper_retranscribe_largev3.py` | large-v3 + word_timestamps para clips colapsados/críticos | `python scripts/whisper_retranscribe_largev3.py projects/<viaje> --clip=GX012989.MP4` | 5 min/clip |
| `analyze_intensity.py` | Audio loudness ebur128 + frame diff + visual metrics (brightness/contrast/sat/edge/sky) por segundo | `python scripts/analyze_intensity.py projects/<viaje>` | 15-25 min |
| `analyze_music_beats.py` | librosa beat_track sobre `music/*.mp3` (cache por track) | `python scripts/analyze_music_beats.py` | 30 seg |

### Scoring multi-dim (Fase 3 final)

| Script | Mide | Para qué clip brilla |
|---|---|---|
| `score_adrenaline.py` | Acción + voz excl + audio loud + GPS speed | Caídas, drama, picos físicos |
| `score_cinematic.py` | Contraste + sky_ratio + altitud GPS + saturación + composición | Paisajes wide, vistas, light bonita |
| `score_story.py` | Speech density sweet spot + vocab richness + dramatic markers + place transitions | Conversaciones, narrativa, micro-conflictos |
| `build_creative_summary.py` | Cross-references los 3 scores + timeline → `EDITORIAL_REVIEW.md` con multi-dim gems | Auditoría editorial del cut |

### Anotación + Timeline (Fases 4-5)

| Script | Qué hace |
|---|---|
| `build_annotation_draft.py` | Agent pre-llena `clip_annotation.yaml` con datos del análisis (transcripts, geocode, scores). Humano refina. **Reemplaza el "copiar template en blanco"** |
| `clip_summary.py` | **NUEVO RECOMENDADO**: `--generate` arma `clip_summary.md` narrativo legible (prosa cronológica con transcript + peaks + geocode + sugerencias). Humano edita agregando ⭐❌🎯🎬🔒🎵 en `**Tu nota**`. `--merge` re-parsea y mergea al YAML. Mucho más cómodo que editar YAML denso |
| `clip_annotation_to_timeline.py` | YAML → timeline_v3_auto.json funcional. Aplica rotación, exclusiones, pull-quotes auto-extraídas, auto-climax detection |
| `sfx_mapper.py` | Agrega `timeline.sfx[]` determinista — whoosh en chapter ends, ding en chapter starts, impact en picos `adrenaline.score >= 45`. Caps: ≥3s gap, máx 4 impacts. `--write` para grabar in-place |
| `music_scheduler.py` | **NUEVO**: asigna `music_tracks[]` + `music_schedule[]` por chapter mood (intro/camino/drama/reveal/camping/outro) leyendo MUSIC_CATALOG. Sin esto el audio queda plano (un solo track @ default volume). `--write` graba in-place |
| `build_highlight_intro.py` | **OBLIGATORIO** (todos los viajes): inyecta 5-8 cortes rápidos del top adrenaline al inicio del timeline. Primer cut con title del viaje + speed-ramp. Shiftea chapters[] y agrega chapter 0 "Cold Open". Corré DESPUÉS de `clip_annotation_to_timeline.py` y ANTES de music_scheduler / sfx_mapper |
| `score_hook_strength.py` | **Sprint 1**: predicción retention 0-15s (0-100). Heurística: cuts, cara, hook verbal, adrenaline avg, variedad visual, overlay, speed-ramp. ≥70 sano · 50-69 débil · <50 reescribir. Corrá después de highlight_intro para validar |
| `assign_ambient_track.py` | **Sprint 1**: asigna `timeline.ambient_track` (loop de fondo) por mood dominante de chapters (río/playa/selva/camping/montaña). Requiere SFX en `sfx/ambient_*.mp3` |
| `snap_sfx_to_beats.py` | **Sprint 1**: re-snapea `timeline.sfx[]` al downbeat de música más cercano (±300ms default). Convierte SFX casual en cinematográfico. Corré DESPUÉS de sfx_mapper + music_scheduler |
| `cold_open_picker.py` | **Opt-in** (modo Sinewan single-clip, solo para viajes contemplativos sin picos): top-N candidatos cold-open por `adrenaline.score` en los primeros N min cronológicos del raw. Para flow estándar usar `build_highlight_intro.py` |
| `callback_finder.py` | **NUEVO**: propone clips de callback final que respondan la `pregunta` del `pretrip_brief.md`. Escanea último 20% del timeline + matching keywords transcripts. No escribe — la elección es editorial |
| `validate_broll.py` | **NUEVO**: valida post-viaje si capturaste el b-roll obligatorio del brief (rollout/establecimiento/detalle/cara/despedida). Reporta ✅/❌/⚠️ por item cruzando contra anotación + timeline + transcripts (con `--deep`) |
| `cross_reference_transcripts.py` | Para una lista de queries (clip + timestamp) extrae las frases exactas dichas |
| `build_script.py` | Análisis editorial cross-señales → `script_analysis.json` (legacy, prefer build_creative_summary) |
| `propose_timeline_extension.py` | Toma timeline actual + scores → sugiere clips a agregar para llegar a target duration |
| `compare_timelines.py` | Compara 2+ timelines side-by-side → `TIMELINES_COMPARISON.md` |

### Música + Beats

| Script | Qué hace |
|---|---|
| `analyze_music_beats.py` | Detecta tempo + beats + downbeats por track |
| `snap_timeline_to_beats.py` | Ajusta `clip.out` al downbeat más cercano (per clip con `snap_to_beat: true`) |
| `download_music_v3.py` | yt-dlp Pixabay royalty-free con `--extractor-args "generic:impersonate"` |

### Validación (Fases 6, 7, 10)

| Script | Qué hace |
|---|---|
| `validate_pacing.py` | 5 chequeos: gaps >12s, dialogue density, road repetition, overlay overload, payoff position |
| `propose_pacing_fixes.py` | **Sprint 2**: NO solo reporta — propone fixes concretos por gap. 🟢 overlay_in_clip (low risk, `--apply-safe` auto-aplica) · 🟡 insert_broll (sugiere clip adrenaline) · 🔴 trim_clip |
| `detect_color_jumps.py` | **Sprint 2**: detecta jumps de white balance / luminancia / saturación entre clips consecutivos (cv2 + HSV/LAB). Alerta cortes "sucios" + opción `--inject-fade` para suavizar. Cachea signatures |
| `multi_lut_per_chapter.py` | **Sprint 2**: plan de LUT secundario por chapter mood (drama → desaturated_cool, reveal → warm_sunset, camping → muted_warm). render_v3 hoy NO soporta multi-LUT — el script genera metadata `chapter.lut` para futuro |
| `validate_render.py` | Sanity check del MP4 producido (duración, codec, audio peaks) |
| `validate_upload_readiness.py` | **Sprint 1**: checklist pre-upload YouTube. Valida aspect 16:9, loudness, SRT, description (CTA + chapters + hashtags <15), thumbnail, hook present, chapter length sweet spot. ✅/⚠️/❌ con exit code 4 si bloquea |
| `audio_diagnostics.py` | Spectrograma + loudness analysis del output |
| `find_upside_down_in_render.py` | Sample frames del render → detecta clips de cabeza ex-post |

### Render + Post-render (Fases 7, 8, 9)

| Script | Qué hace |
|---|---|
| `build_proxies.py` | Genera `raw_proxy/<clip>.MP4` 480p (prefer LRV nativos, encode si falta) |
| `render_v3.py` | Render canonical con LUT + grain + audio mastering + chapters + flags `--proxy --target=youtube\|shorts --no-rnnoise` |
| `generate_srt.py` | SRT español desde transcripts (ajustado por speed ramps) |
| `generate_thumbnail_variants.py` | 5 variantes thumbnail con frames + LUT aplicado |
| `generate_final_thumbnail.py` | Thumbnail final con branding canal |
| `convert_to_shorts.py` | Vertical 9:16 con blur background (legacy) |
| `auto_reframe_shorts.py` | Vertical inteligente: cv2 tracker sigue motion centroid (mejor que blur) |
| `build_shorts_timeline.py` | Timeline reducido para Shorts (60-90s de los mejores) |
| `build_reels_timeline.py` | **Sprint 4**: timeline para Instagram Reels (30-60s sweet spot). Hook 0.5-1s, cortes 1.5-2s, repeat climax al final. Render `render_v3 --target=shorts` + `auto_reframe_shorts` |
| `build_tiktok_timeline.py` | **Sprint 4**: timeline para TikTok (15-30s). Cortes 1.0-1.5s con speed 1.2x en hook. Placeholder `music_trending_TBD.mp3` — humano descarga trending del día |
| `compile_bestof_cross_viaje.py` | **Sprint 4**: top adrenaline de TODOS los proyectos. Diversidad max-per-viaje. Hardlinks raws en `projects/_bestof_<fecha>/raw/`. Útil para anual reel / showreel sponsors |
| `burn_subtitles_shorts.py` | Hardcode subtítulos en Shorts vertical |
| `generate_youtube_description.py` | Descripción YouTube con chapters mm:ss + hashtags + atribuciones |
| `build_text_overlays.py` | PNG sequences kinetic typography (lower_third / title_kinetic / pull_quote) |

### Visualizaciones intermedias (debug)

| Script | Output |
|---|---|
| `build_contact_sheet.py` | Grid de frames por clip |
| `build_thumb_gallery.py` | 148 frames sample para browse |
| `build_thumb_bestof.py` | 16 best-of por scoring visual |
| `build_per_clip_sheets.py` | Mini contact sheet por clip (6 frames) |
| `color_mood_mosaic.py` | Mosaic de paleta dominante por clip |
| `extract_samples.py` | Extrae frames jpg para inspección |
| `extract_motion_strip.py` | Motion strip horizontal (movimiento sobre tiempo) |
| `auto_detect_peaks.py` | Frame diff + audio peaks combined → momentos clave |

### Utilidades de proyecto

| Script | Qué hace |
|---|---|
| `new_project.py` | Bootstrap `projects/<viaje>/{raw,raw_proxy,work,output,scripts}` |
| `orchestrator.py` | Runner secuencial del pipeline (Fase 3 completa) |
| `self_contain_project.py` | Snapshot intermedios al projects/<viaje>/ |
| `archive_project.py` | Mover proyecto cerrado a archive/ |
| `cleanup_workspace.py` | Limpia work/ root, mantiene per-project |
| `summarize_channel.py` | Audit de los videos del canal (yt-dlp metadata) |
| `youtube_metrics_import.py` | **Sprint 5**: importa CSV de YouTube Studio (audience retention + overview, sin OAuth). Detecta drop-off cliffs. `--link-viaje` asocia al proyecto |
| `feedback_loop_adjust.py` | **Sprint 5**: analiza métricas importadas y sugiere ajustes a `config/style_profile.yaml` (hook score min, reel cuts, gap threshold). NO auto-aplica |
| `setup_environment.py` | Setup deps + fonts + LUT (una sola vez) |
| `pipeline_dashboard.py` | **Sprint 3**: tabla con estado de TODOS los viajes (lee projects/*/status.yaml) — stage % outputs decisions last_update. `--filter render`, `--json`, `--verbose` |
| `query_decisions.py` | **Sprint 3**: audit del decision log distribuido. Filtros: `--viaje`, `--phase`, `--made-by ai\|human`, `--grep <text>`, `--since YYYY-MM-DD`. Reporta agrupado por viaje + stats por fase/autor |
| `show_style.py` | **Sprint 3**: muestra efective `style_profile` (merge global + `projects/<viaje>/style_override.yaml`). `--section music` para filtrar. `--json` para machine-read |

### Legacy / one-shot (NO usar en producción nueva)

- `scripts/legacy/render_v5.py` — features ya portados a render_v3
- `scripts/legacy/retranscribe_collapsed.py` — template, no script vivo
- `scripts/legacy/overnight_chain.sh` — cadena one-shot histórica
- `scripts/legacy/_*.py` — migración helpers ya ejecutados

---

## 🎨 Decisiones creativas — árboles de decisión

Cuando una AI tiene que elegir, seguir estos árboles. Si la decisión no cae en ningún branch, preguntar al humano.

### A. ¿Cuándo marcar un clip como `act: climax`?

```
¿Hay un evento dramático único en el viaje (caída, encuentro fuerte, payoff visual)?
├── SÍ → marcar el clip principal de ese evento con act: climax
│         + climax.clip en YAML annotation
│         + validar con validate_pacing.py que cae en 55-85% del video
└── NO → NO marcar climax. Mejor sin payoff falso que con uno débil.
         Validate_pacing reportará "no climax marcado" — eso es OK
         si el viaje fue meditativo (ej. quepos).
```

### B. ¿Qué transición entre clips?

```
¿Cambio de capítulo / acto?
├── SÍ → xfade 1s (timeline: chapter boundary)
└── NO → ¿Es momento dramático que necesita respiro?
         ├── SÍ → cut directo + black fade 0.3s
         └── NO → ¿Hay voz que continúa?
                  ├── SÍ → J-cut (audio del siguiente entra 0.3s antes)
                  └── NO → cut simple
```

### C. ¿Qué música elegir?

```
1. Leer docs/MUSIC_CATALOG.md primero. ¿Hay un track que matchea mood/escena?
2. Si SÍ → usar del catálogo. Tracks ya validados, tempo conocido (.beats.json cached).
3. Si NO → ¿Tema específico que no cubre el catálogo (cultural, ambient específico)?
   ├── SÍ → download_music_v3.py desde Pixabay con query específica
   │         + correr analyze_music_beats.py sobre el track nuevo
   │         + agregar a MUSIC_CATALOG.md
   └── NO → forzar uso de catálogo, ningún video DEBE tener track sin atribución
```

Defaults por mood (extraído de MUSIC_CATALOG.md):
- **Intro/cold open energético**: `01_intro_adventure.mp3` (129 BPM)
- **Carretera/mid-tempo**: `04_midtempo_background.mp3` (103 BPM)
- **Climax/drama**: `02_epic_climax.mp3` (112 BPM) o `07_caida_dramatic.mp3` (92 BPM)
- **Paisaje/contemplativo**: `03_scenic_inspiration.mp3` (136 BPM)
- **Reveal/altura**: `06_epic_adventure.mp3` (95 BPM) o `09_reveal_mar.mp3` (129 BPM)
- **Outro/reflective**: `12_regreso_reflective.mp3` (117 BPM)
- **Ambient (camping/río)**: `11_camping_ambient.mp3` (99 BPM)

### D. ¿Cuándo agregar overlay?

```
¿Es el primer clip de un capítulo?
├── SÍ → title overlay con nombre del chapter (110pt, BebasNeue, fade in/out)

¿Es un momento con timestamp clave en la anotación?
├── SÍ → timestamp overlay esquina inferior derecha (44pt, Anton)

¿Es un clip con stats relevantes (km recorridos, altitud, hora)?
├── SÍ → stats overlay esquina inferior izquierda (38pt amarillo, Anton)

¿Hay una frase dicha en el clip que es memorable + corta (<60 chars)?
├── SÍ → pull_quote centrado bottom (82pt, BebasNeue)
│         quote_start = cuando se dice
│         quote_end = quote_start + 3-4s
└── NO → no forzar pull_quote artificial. El silencio visual está bien.
```

Reglas para evitar overlay overload (validate_pacing lo enforce):
- Max 5 overlays por ventana de 30s
- No 2 overlays simultáneos en el mismo clip (excepto title + stats)
- Pull_quote y title nunca juntos

### E. ¿Cuándo extender duración del timeline?

**No usar target fijo**. Correr siempre primero:

```bash
python scripts/recommend_duration.py projects/<viaje>
```

El script computa duración óptima data-driven (picos adr + cinematic + story
+ lugares + multi-dim + climax). Output dice:
- Recomendación en minutos
- Comparación vs timeline actual
- Veredicto (corto / OK / largo / muy rico considerar serie)

```
recomendación = X min, actual = Y min
├── Y < X − 2 → timeline está corto. Agregar clips top-score:
│               python scripts/propose_timeline_extension.py <proj> --target=X
│               revisar timeline_v3_proposed_<X>min.md
├── |Y − X| ≤ 2 → alineado, no tocar
├── Y > X + 2 → timeline está largo, hay relleno. Revisar EDITORIAL_REVIEW
│               para clips weak (no en top-30 de ninguna dimensión)
└── X > 32 → contenido muy rico, considerá serie 2 capítulos
              (ver docs/OBJETIVO.md § 4.3)
```

**Anti-pattern**: forzar 22-30 min cuando `recommend_duration` dice 15.
Genera relleno. Mejor 15 sólidos que 25 con drag.

### F. ¿Cuándo usar `--no-rnnoise`?

```
Auto-disable activado por default cuando >3 clips con audio
(arnndn carga modelo por instance, ffmpeg crashea memory con muchos)

Forzar disable manual si:
- Render falla con exit raro y tenés muchos clips
- Querés render rápido (skip AI denoise ahorra ~20% CPU)
- Audio source es muy limpio (estudio, no necesita denoising)

Forzar enable manual (--rnnoise) si:
- Pocos clips (<4) con audio mucho viento
- Querés mejor calidad voz/ambiente separación
```

### G. ¿Cuándo correr `--proxy` vs render full?

```
¿Estás iterando timeline (probando diferentes cuts)?
├── SÍ → siempre --proxy (3-7 min vs 25-40 min full)
└── NO → ¿Es render final para upload?
         ├── SÍ → render full (sin --proxy), --target=youtube
         └── NO → --proxy si solo querés preview/validación
```

---

## 🚀 Pipeline detallado — 10 fases

Cada fase tiene: comando exacto, ETA, outputs, gotchas, validación.

### Pre-requisitos (una sola vez)

- Windows 11 + Python 3.12 + venv en `.venv/`
- ffmpeg (winget bundle `yt-dlp.FFmpeg`)
- yt-dlp para música Pixabay
- **≥20 GB libres en C:** para renders + intermedios

Verificar:
```bash
df -h /c   # debe mostrar ≥20G disponible
.venv/Scripts/python.exe -c "import faster_whisper, cv2, librosa, folium, PIL; print('OK deps')"
```

### Fase 0 — Bootstrap del proyecto (1 min)

```bash
python scripts/new_project.py "<viaje>"
```

Crea `projects/<viaje>/` con subdirs + `status.yaml` inicial + `README.md` stub.

**Decisiones a tomar ANTES**:
- Nombre slug (corto, lowercase, sin espacios): `providencia_v3`, `quepos_2025-06-22`
- ¿Single-vlog o serie? Default = single 25 min per OBJETIVO

**Actualizar status.yaml**:
```yaml
project.name: <viaje>
project.title: "<título narrativo>"
project.trip_date: YYYY-MM-DD
stage: not_started
decisions:
  - date: YYYY-MM-DD
    phase: 0
    decision: "Bootstrap proyecto"
    rationale: "Material recibido del viaje X"
    made_by: ai|human
```

### Fase 1 — Material crudo a raw/ (5-15 min)

Copiar/hardlinkear clips GoPro a `projects/<viaje>/raw/`:

```bash
# Desde SD card
cp -r /path/sd/DCIM/100GOPRO/* projects/<viaje>/raw/

# O hardlink desde otra carpeta misma volumen
python -c "import os; from pathlib import Path; src=Path('SRC'); dst=Path('projects/<viaje>/raw'); [os.link(str(s), str(dst/s.name)) for s in src.iterdir() if s.suffix in ('.MP4','.LRV','.THM')]"
```

**Verificar**:
```bash
ls projects/<viaje>/raw/*.MP4 | wc -l
du -sh projects/<viaje>/raw/
```

**status.yaml.inputs**:
```yaml
inputs.raw_clips_count: <N>
inputs.raw_total_gb: <X>
```

### Fase 2 — Proxies 480p (1-25 min)

```bash
python scripts/build_proxies.py --dir=projects/<viaje>/raw
```

- Con LRV nativos: <1 seg (hardlink)
- Sin LRV: ~15 seg/clip encode

### Fase 3 — Análisis automático (45-90 min CPU, sin atención)

Orden estricto (algunos dependen de outputs previos):

```bash
PROJ=projects/<viaje>

python scripts/inventory.py $PROJ                    # 3 min
python scripts/detect_rotation.py $PROJ              # 3 min
python scripts/detect_orientation_cv.py $PROJ        # 10 min
python scripts/orientation_combine.py $PROJ          # 5 seg ⚠️ CRÍTICO
python scripts/extract_gps_batch.py $PROJ            # 10 min
python scripts/geocode_route.py $PROJ                # 2 min
python scripts/build_route_map.py $PROJ              # 30 seg
python scripts/whisper_batch.py $PROJ                # 30-40 min
# Solo clips críticos:
python scripts/whisper_retranscribe_largev3.py $PROJ --clip=<X>
python scripts/analyze_intensity.py $PROJ            # 15-25 min
python scripts/score_adrenaline.py $PROJ
python scripts/score_cinematic.py $PROJ
python scripts/score_story.py $PROJ
python scripts/analyze_music_beats.py                # cache música
```

**Validar al final**:
```bash
ls projects/<viaje>/work/orientation_final.json    # debe existir
ls projects/<viaje>/work/intensity_master.json     # debe existir
ls projects/<viaje>/work/adrenaline.json projects/<viaje>/work/cinematic.json projects/<viaje>/work/story.json
```

**Actualizar status.yaml**:
```yaml
stages.analysis: done
decisions:
  - date: <hoy>
    phase: 3
    decision: "Whisper large-v3 corrido en 5 clips críticos: GX..."
    rationale: "Esos clips tenían diálogo importante y medium colapsaba"
    made_by: ai
```

### Fase 4 — Anotación: auto-draft + summary narrativo + refinamiento humano (15-30 min humano)

**Flujo recomendado** (2 pasos para que el humano edite en formato cómodo):

```bash
# 1. Auto-draft del YAML técnico
python scripts/build_annotation_draft.py projects/<viaje>
# Output: projects/<viaje>/clip_annotation.yaml (denso, anidado)

# 2. Summary narrativo legible — RECOMENDADO para edición humana
python scripts/clip_summary.py <viaje> --generate
# Output: projects/<viaje>/clip_summary.md
# Prosa cronológica clip-por-clip con transcript + peaks + geocode +
# sugerencias 💡 + espacio "**Tu nota**" en cada bloque.
```

El humano edita el **summary.md** (más cómodo que el YAML), agregando
marcadores en `**Tu nota**`:

| Símbolo | Significado |
|---|---|
| ⭐ | timestamps_clave (importante) — opcional `⭐ 0:30-0:60 razon` |
| ❌ | excluir clip o rango — `❌ 0:00-2:30 audio malo` |
| 🎯 | marcar como climax del viaje (1 solo) |
| 🎬 | usar como cold-open / highlight reel (requiere 🎯 también) |
| 🔒 | privacidad — no mostrar |
| 🎵 | tiene audio nativo (mute_audio: true) |

Después de editar, mergea de vuelta al YAML:

```bash
python scripts/clip_summary.py <viaje> --merge --dry-run    # preview
python scripts/clip_summary.py <viaje> --merge              # aplica
```

Si el draft no es bueno, el humano puede partir de
`templates/clip_annotation.yaml` en blanco o
`examples/annotation_example_montana.yaml`.

**Mínimo crítico que el humano DEBE proveer aunque sea**:
- `meta.viaje` (afecta nombre del output)
- `meta.fecha_inicio`
- `climax.clip` + `climax.timestamp` si hay clímax claro
- `privacidad.no_mostrar_clips` si aplica

**Actualizar status.yaml**:
```yaml
stages.annotation: done
inputs.clip_annotation_filled: true
```

### Fase 5 — Generar timeline (5 seg auto + 30-60 min refinamiento)

```bash
python scripts/clip_annotation_to_timeline.py projects/<viaje> \
  --output=projects/<viaje>/work/timeline_v3_auto.json \
  --max-clips=35
```

**Refinamiento humano**:
- Revisar in/out (especialmente clips sin timestamps_clave)
- Confirmar/cambiar climax detectado
- Reordenar chapters
- Agregar overlays manuales (title/timestamp/stats/pull_quote)
- Definir `music_schedule` si querés volume variable

**🔥 OBLIGATORIO — Highlight reel intro** (todos los videos del canal lo llevan):

```bash
python scripts/build_highlight_intro.py projects/<viaje> --write
# Inyecta 5-8 cortes rápidos (1.2-2.0s c/u) del top adrenaline al inicio
# del timeline. Primer cut con title del viaje + speed-ramp como hook.
# Shiftea chapters[] y agrega chapter 0 "Cold Open" (~10-12s).
```

Por qué: gancho de retention #1 en YouTube. Sin reel, perdemos audiencia
en los primeros 15s. Patrón usado por todos los hits del canal y
referentes (Sinewan, mrballen, Itchy Boots).

⚠️ Re-correr `music_scheduler.py` y `sfx_mapper.py` después, porque los
chapters absolutos cambian.

Si tu viaje es atípico (puramente contemplativo, sin picos de adrenalina
— ej: poas), usar `--cuts 3 --cut-duration 2.0` para reel más calmo.
Solo en ese caso considerar `cold_open_picker.py --pick-1 --write-yaml`
como alternativa (modo Sinewan: 1 clip único como title hook).

**Auto-asignar música por chapter mood**:

```bash
python scripts/music_scheduler.py <viaje> --write
# Asigna music_tracks[] + music_schedule[] por mood (intro/drama/reveal/...)
```

**Auto-mapear SFX deterministas**:

```bash
python scripts/sfx_mapper.py <viaje> --write
# Whoosh chapter-ends, ding chapter-starts, impact en picos adrenaline
```

**Snap SFX a beats musicales** (cinematográfico):

```bash
python scripts/snap_sfx_to_beats.py <viaje> --write
# Mueve cada SFX al downbeat más cercano (±300ms). Sin esto los SFX se
# sienten "casual". Con esto, "diseñado". Diferencia editor pro vs amateur.
```

**Asignar ambient track** (loop de fondo por mood):

```bash
python scripts/assign_ambient_track.py <viaje> --write
# Río, viento, grillos, etc. Requiere sfx/ambient_*.mp3 descargados.
```

**Validar hook strength** (predicción retention 0-15s):

```bash
python scripts/score_hook_strength.py <viaje>
# Score 0-100. ≥70 sano. Si <70, sugiere fixes específicos.
```

**Generar reporte editorial**:
```bash
python scripts/build_creative_summary.py projects/<viaje>
# Output: EDITORIAL_REVIEW.md con top clips multi-dim, missing candidates, weak clips
```

**Si necesitás extender duración** (per OBJETIVO 22-30 min):
```bash
python scripts/propose_timeline_extension.py projects/<viaje> --target=25
```

**Decisiones a documentar en status.yaml**:
```yaml
decisions:
  - date: <hoy>
    phase: 5
    decision: "Climax = GX013962 'CUIDADO CHOCA'"
    rationale: "Top adrenaline (47 picos) + matches narrative arc (caída)"
    made_by: human  # o ai si auto-detect
  - date: <hoy>
    phase: 5
    decision: "8 chapters: Salida → Carretera → ... → Pura Vida"
    rationale: "Distribución natural de la narrativa"
    made_by: human
```

### Fase 6 — Validar pacing (10 seg)

```bash
python scripts/validate_pacing.py projects/<viaje>/work/timeline_v3.json
```

5 chequeos automáticos. Si reporta warnings, iterar timeline antes de render.

**Opcional Sprint 2 — fixes automáticos**:

```bash
python scripts/propose_pacing_fixes.py <viaje>              # ver propuestas
python scripts/propose_pacing_fixes.py <viaje> --apply-safe # auto-aplica low risk
python scripts/detect_color_jumps.py <viaje> --use-proxies  # alertas color
python scripts/multi_lut_per_chapter.py <viaje>             # plan multi-LUT
```

### Fase 7 — Preview con proxies (3-7 min CPU)

```bash
python scripts/render_v3.py projects/<viaje>/work/timeline_v3.json --proxy
```

Iterar timeline → re-correr proxy hasta que el ritmo se sienta bien.

### Fase 8 — Render full (25-40 min CPU)

```bash
python scripts/render_v3.py projects/<viaje>/work/timeline_v3.json --target=youtube
```

Output: `projects/<viaje>/output/vlog_v3_<nombre>.mp4`.

### Fase 9 — Post-render (10-20 min, mayormente automático)

```bash
python scripts/generate_srt.py projects/<viaje>/work/timeline_v3.json
python scripts/generate_thumbnail_variants.py projects/<viaje>
python scripts/generate_final_thumbnail.py projects/<viaje>
python scripts/auto_reframe_shorts.py projects/<viaje>/output/vlog_v3_*.mp4
python scripts/generate_youtube_description.py projects/<viaje>
```

### Fase 10 — Validación humana pre-upload (5-15 min)

**Validación AUTOMÁTICA primero**:
```bash
python scripts/validate_upload_readiness.py <viaje>
# 13+ chequeos: aspect, loudness, SRT, description, thumbnail, hook,
# chapter lengths. Exit code 4 si bloquea. Vos NO subís si esto da ❌.
```

**Validación humana después** (lo que la AI no puede medir):
- [ ] Watchear video completo en VLC, sin tomas de cabeza, sin gaps muertos
- [ ] Thumbnail al 25% tamaño = legible
- [ ] Título con micro-conflicto (OBJETIVO), no más de 1 pipe, no MAYÚSCULAS más de 1-2 palabras
- [ ] Descripción YouTube con chapters mm:ss correctos
- [ ] Shorts vertical watchado
- [ ] Hook score ≥70 (`score_hook_strength.py <viaje>`)

**Cerrar status.yaml**:
```yaml
stage: published
stages.published: done
decisions:
  - date: <hoy>
    phase: 10
    decision: "Publicado en YouTube, URL: <link>"
    rationale: "Final cut aprobado en validación humana"
    made_by: human
```

---

## 📋 status.yaml — schema con decisiones

Esquema completo (ver `templates/status_skeleton.yaml`):

```yaml
schema_version: 2   # bumpeado para incluir decisions

project:
  name: <slug>
  title: "<título narrativo>"
  trip_date: YYYY-MM-DD
  route: "<origen> → <destino>"
  created: YYYY-MM-DD

stage: not_started|annotation|analysis|timeline|render|post_render|published

stages:
  annotation: not_started|in_progress|done|skipped
  analysis: <mismo>
  timeline: <mismo>
  render: <mismo>
  shorts: <mismo>
  thumbnail: <mismo>
  description: <mismo>
  srt: <mismo>
  validation: <mismo>
  published: <mismo>

last_updated: YYYY-MM-DD
last_render: ISO datetime o null
last_render_seconds: int o null

outputs:
  - name: <descripción humana>
    path: output/<file>
    present: bool

inputs:
  raw_clips_count: int
  raw_total_gb: int
  clip_annotation_filled: bool
  music_tracks_used: [<track names>]

# NUEVO: decisiones documentadas — la AI debe agregar entry cada vez que toma una decisión editorial
decisions:
  - date: YYYY-MM-DD
    phase: int (0-10)
    decision: "<qué se decidió, una línea>"
    rationale: "<por qué, 1-2 líneas>"
    made_by: ai|human
    references: [<docs/scripts consultados>]   # opcional

overrides: [<defaults del canal rotos en este proyecto + por qué>]

pending: [<acciones pendientes>]
blockers: [<solo si algo bloquea, vacío de default>]

notes: |
  <contexto narrativo / decisiones rápidas que no merecen entry formal>
```

---

## ⚙️ Style profile — defaults editoriales centralizados (Sprint 3)

`config/style_profile.yaml` es SSOT de defaults: gap thresholds,
hook score min, music volumes por mood, hashtags cap, etc. Reemplaza
hardcoded values en scripts (migración gradual).

Override por viaje: `projects/<viaje>/style_override.yaml` con merge
profundo. Ver con `python scripts/show_style.py [<viaje>] [--section X]`.

## 📊 Dashboard / decision audit (Sprint 3)

```bash
python scripts/pipeline_dashboard.py              # estado de todos los viajes
python scripts/pipeline_dashboard.py --filter render --verbose
python scripts/query_decisions.py --viaje <X>     # auditoría decisiones
python scripts/query_decisions.py --made-by ai    # solo lo que decidió AI
```

---

## 🔁 Feedback loop YouTube (Sprint 5)

Cierra el ciclo: data de videos publicados → ajustes al `style_profile`.

```bash
# 1. Exportar CSV desde YouTube Studio > Analytics > tu video
#    Audience retention → ··· menu → Export → CSV
# 2. Mover a data/yt_metrics/raw/<video_id>_retention.csv
# 3. Importar
python scripts/youtube_metrics_import.py <video_id> --link-viaje <viaje>

# 4. Después de tener 3+ videos importados:
python scripts/feedback_loop_adjust.py --write-report
# Sugiere ajustes a hook.min_score, intro.reel_cuts, pacing.gap_threshold_s
# basado en patrones de drop-off observados.
```

`data/yt_metrics/` está gitignored (métricas privadas del canal).

---

## 🔄 Workflow obligatorio para una AI

Cada vez que una AI toca un proyecto, hace esto:

```
1. Leer projects/<viaje>/status.yaml → identificar stage actual
2. Leer este doc (COMO_HACER_UN_VIDEO.md) → confirmar pipeline
3. Leer docs/OBJETIVO.md → confirmar decisiones editoriales del canal
4. Ejecutar la fase que sigue según status.yaml
5. Validar outputs intermedios (file checks, validate_*)
6. Actualizar status.yaml:
   - stages.<fase>: done|in_progress
   - last_updated: hoy
   - decisions: + entry si tomó decisión editorial
   - outputs: marcar present:true los nuevos
7. Commit en español, 1-2 líneas, estilo repo:
   git add -A && git commit -m "<viaje>: fase X - <qué hizo>"
8. Reportar al humano:
   - Qué ejecutó
   - Qué decisiones tomó (con rationale)
   - Qué outputs generó
   - Qué falta (próximo paso del pipeline)
```

---

## 🐛 Troubleshooting (errores reales encontrados)

| Síntoma | Causa | Fix |
|---|---|---|
| Clips de cabeza en render | `orientation_final.json` no existe | Correr `orientation_combine.py` antes del timeline |
| Render crashea exit 4294967268 | Disco lleno (ENOSPC) | `df -h /c`, liberar ≥5GB |
| Render crashea exit 4294967274 | ffmpeg memory con muchos arnndn | `--no-rnnoise` o reducir clips |
| Whisper colapsa clip >7min en un segmento | Modelo medium limitation | `whisper_retranscribe_largev3.py --clip=X` |
| `gopro-to-gpx` falla en un clip | Clip sin GPS metadata | Skip — no es crítico |
| Pull-quote cortada en pantalla | Texto >40 chars | Acortar manualmente |
| `snap_timeline_to_beats` no snappea | Falta beats cache | Correr `analyze_music_beats.py` primero |
| Validate_pacing: payoff muy temprano | Climax cae <55% | Re-ordenar o extender pre-climax |
| Render proxy clips negros | LRV sin audio + arnndn | `--no-rnnoise` |
| `--proxy` no encuentra raw_proxy/ | No corriste build_proxies | Correr `build_proxies.py --dir=projects/<viaje>/raw` |
| Auto-script genera "untitled" en nombre | YAML sin `meta.viaje` | Llenar `meta.viaje` en clip_annotation.yaml |

---

## ⏱️ Tiempos típicos (Intel UHD + 16GB)

| Fase | Wall-clock | Atención humana |
|---|---|---|
| 0. Bootstrap | 1 min | 1 min |
| 1. Raw a projects/ | 5-15 min | 5 min (decisión nombre/scope) |
| 2. Proxies | <1 min (LRV) o 15 min (encode) | 0 |
| 3. Análisis | 45-90 min CPU | 0 |
| 4. Anotación (auto draft + refine) | 5 seg auto + 15-30 min humano | 15-30 min |
| 5. Timeline (auto + refine) | 5 seg auto + 30-60 min humano | 30-60 min |
| 6. Validate pacing | 10 seg | 5 min lectura |
| 7. Preview proxy | 3-7 min CPU | 5-15 min watchando |
| 8. Render full | 25-40 min CPU | 0 |
| 9. Post-render | 10-20 min CPU | 5 min |
| 10. Validación humana | 5 min CPU | 15-30 min |
| **TOTAL** | **3-5 hrs wall-clock** | **1.5-2 hrs atención** |

---

## ✅ Checklist pre-upload YouTube

- [ ] Video MP4 watchado completo (sin tomas de cabeza, sin gaps muertos)
- [ ] SRT revisado (Whisper a veces inventa)
- [ ] Thumbnail legible al 25% tamaño
- [ ] Título con micro-conflicto (OBJETIVO), no pipes excesivos
- [ ] Descripción YouTube con chapters correctos
- [ ] Hashtags relevantes
- [ ] Shorts vertical watchado
- [ ] `status.yaml.stage: published` + URL en notes

---

## 🗂️ Layout esperado del proyecto al cierre

```
projects/<viaje>/
├── clip_annotation.yaml         # input humano (refinado del auto-draft)
├── status.yaml                  # estado + decisions[] (LEER PRIMERO, schema v2)
├── README.md                    # qué es este proyecto
├── raw/                         # clips originales (gitignored)
├── raw_proxy/                   # LRV proxies (gitignored)
├── work/                        # análisis intermedio
│   ├── inventory.json
│   ├── orientation_final.json   # ⚠️ crítico
│   ├── gps_track.json + gpx/
│   ├── geocode.json + route_map.html
│   ├── transcripts/ + transcripts_v3/
│   ├── intensity/ + intensity_master.json
│   ├── adrenaline.json + cinematic.json + story.json
│   ├── *_score_top.md
│   ├── EDITORIAL_REVIEW.md
│   ├── timeline_v3.json         # cut definitivo
│   ├── timeline_v3_auto.json    # primer draft auto (opcional)
│   ├── _archive/<fecha>_<desc>/ # versiones viejas archivadas (jsons whitelisted)
│   └── _tmp/                    # ephemeral, gitignored, borrar libremente
├── scripts/                     # scripts custom del viaje (build_timeline, post_render)
└── output/                      # entregables (gitignored)
    ├── vlog_v3_<nombre>.mp4
    ├── *.srt
    ├── *_SHORTS.mp4
    ├── thumbnail_*.jpg
    └── *_description.txt
```

**Política de archivado**: cuando iterás un timeline o quemás scratch obsoleto,
movelo a `work/_archive/<YYYY-MM-DD>_<descripcion>/`. `_archive/` >30 días
son candidatos a borrado con `scripts/archive_project.py --prune-old`.
Scratch ephemeral (logs, filter_complex, frames de debug) va a `work/_tmp/`
que está gitignored y se puede borrar entero sin pérdida.

---

_Última actualización: 2026-05-28. Si algo cambia en el pipeline, actualizar este doc primero — es la fuente de verdad operativa. Cualquier conflicto con otro doc: este manda (excepto OBJETIVO.md que es el norte editorial absoluto)._
