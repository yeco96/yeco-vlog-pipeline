# Cómo hacer un video — Playbook maestro @yecoCR

**Este es el doc de entrada para cualquier trabajo de video en este repo.**
Si sos una AI (cualquier modelo / harness — Claude Code, Cursor, Aider, Codex, Cline, etc.) o vos mismo arrancando una sesión, leé esta página completa antes de tocar cualquier script. Las reglas globales del proyecto viven en [`AGENTS.md`](../AGENTS.md) (canonical portable); Claude Code adicionalmente carga [`CLAUDE.md`](../CLAUDE.md) que delega a `AGENTS.md`. Cualquier otro doc o script se referencia desde acá.

---

## 🤖 AI: empezá ACÁ — protocolo de primera interacción

Antes de ejecutar cualquier script, hacé este checklist en orden:

1. **Leer `docs/OBJETIVO.md`** — norte editorial del canal. Si entra en conflicto con cualquier otro doc, OBJETIVO manda.

2. **Identificar el proyecto activo**:
   ```bash
   ls projects/                       # listar proyectos existentes
   cat projects/<viaje>/status.yaml   # ver estado de un proyecto
   ```
   `status.yaml` te dice en qué fase está (0-10), qué decisiones se tomaron, qué pendientes hay y qué bloqueadores existen. **Es la única fuente de verdad operativa del proyecto.**

3. **Leer este doc completo** — todas las fases, decisiones creativas, índice de scripts y docs.

4. **Decidir qué fase ejecutar** según `status.yaml.stage` + lo que pide el usuario. Nunca asumir — preguntar si hay ambigüedad.

5. **Antes de cualquier render**:
   - `df -h /c` → confirmar ≥5GB libres
   - Verificar `projects/<viaje>/work/orientation_final.json` existe (sin esto, clips salen de cabeza)
   - Verificar `projects/<viaje>/clip_annotation.yaml` existe (o auto-draftearlo, ver Fase 6)

6. **Después de cualquier paso significativo**: actualizar `projects/<viaje>/status.yaml`:
   - Marcar `stages.<fase>: done` o `in_progress`
   - Agregar entry en `decisions` con fecha, fase, decisión, rationale, made_by
   - Actualizar `last_updated`
   - Si tomaste alguna decisión que rompe defaults del canal: anotarla en `overrides`

7. **Commits**: per [`AGENTS.md §8`](../AGENTS.md) (auto-commit por etapa). Mensaje en español, 1-2 líneas, estilo del repo. Trailer identifica al agente (Claude Code, Cursor, Aider, etc.). NUNCA `git push` sin permiso explícito.

### Contrato de decisiones AI-Humano (AI-first)

- `AUTO`: la AI ejecuta sola (análisis, proxies, scoring, drafts, validaciones).
- `REVIEW`: la AI propone con evidencia; humano confirma o corrige.
- `APPROVE`: humano aprueba sí o sí (título final, thumbnail final, publicación).

Regla editorial:
- Cronología real del viaje por defecto.
- Solo se permite romper cronología en `cold_open` (8-15s) y callback final.
- Prohibido inventar clímax o pull-quotes sin transcript literal.

---

## 📚 Índice de docs — qué leer cuándo

🔴 crítico · 🟡 importante · ⚪ opcional

| Doc | Cuándo leerlo | Para qué |
|---|---|---|
| 🔴 `docs/FLUJO_COMPLETO.md` | SIEMPRE al arrancar sesión | Versión canonical escaneable del flujo end-to-end (12 fases, hard-stops, gates) |
| 🔴 `docs/OBJETIVO.md` | SIEMPRE antes de decisiones editoriales | Norte del canal: duración, voz tica, hits geográficos, anti-patrones |
| 🔴 `docs/COMO_HACER_UN_VIDEO.md` (este) | SIEMPRE para profundidad | Pipeline + decisiones + índices + protocolo (versión completa) |
| 🔴 `projects/<viaje>/status.yaml` | Al inicio de cada sesión | Estado actual + decisiones tomadas + pendientes |
| 🟡 `docs/PREFERENCES.md` | Antes de render | Defaults técnicos: LUT, fonts, audio LUFS, encoder |
| 🟡 `docs/MUSIC_CATALOG.md` | Al elegir música | Tracks disponibles por mood, atribuciones |
| 🟡 `docs/reference/MULTI_PROJECT.md` | Si vas a tocar `raw/` o crear viaje nuevo | Patrón hardlinks raw, self-contained |
| 🟡 `docs/editorial/TIER_SYSTEM.md` | Al diseñar timeline | 18 mejoras (J-cuts, beat-snap, kinetic typo, etc.) |
| 🟡 `docs/reference/ADRENALINE_SCORING.md` | Al interpretar `score_adrenaline.py` | Metodología del scoring multi-señal |
| 🟡 `docs/TROUBLESHOOTING.md` | Cuando algo falla | Errores conocidos + fix |
| 🟡 `docs/PULL_QUOTES_GUIDE.md` | Antes de aceptar pull_quotes auto-generados | Criterios para que suenen naturales |
| ⚪ `docs/editorial/FILMING_PLAYBOOK.md` | Pre-viaje (no edición) | Shot list / what to film |
| ⚪ `docs/editorial/REFERENCE_CREATORS.md` | Cuando inspirarse | Sinewan, Itchy Boots, FortNine |
| ⚪ `docs/editorial/BRAND_IDENTITY.md` | Diseño thumbnails / overlays | Voz, tono, paleta |
| ⚪ `docs/editorial/PUBLISHING_PLAYBOOK.md` | Antes de subir a YouTube | Títulos, hashtags, timing |
| ⚪ `docs/editorial/VIRAL_MOMENTS_CATALOG.md` | Análisis de hooks | Qué momentos virales recurren |
| ⚪ `docs/meta/AI_CAPABILITIES_GAPS.md` | Honest assessment | Qué hace bien la AI vs qué requiere humano |
| ⚪ `docs/setup/QUICKSTART_TUTORIAL.md` | Setup desde cero | Tutorial paso a paso |
| ⚪ `docs/meta/BACKUP_STRATEGY.md` | Pre/post viaje grande | 3-2-1 backup, recovery |
| ⚪ `docs/setup/SETUP.md` | Instalación inicial | Setup del entorno |

---

## 🛠️ Índice de scripts — qué hace cada uno y cuándo usarlo

Agrupados por fase del pipeline. Todo en `scripts/`.

### Pre-trip (Fase 0 — antes de filmar)

| Script | Qué hace | Comando | ETA |
|---|---|---|---|
| `pretrip_brief.py` | Genera `projects/<viaje>/pretrip_brief.md` con 7 secciones (pregunta-hook, dramas esperados, b-roll obligatorio, ruta GPS, atardecer, music mood, title placeholders) | `python scripts/pretrip_brief.py <viaje> --ruta "A → B" --km 234` | 1 min |
| `suggest_titles.py` | 5 propuestas de título estilo @yecoCR leyendo `reference/metadata/channel_recent.jsonl` + signals del `clip_annotation.yaml` | `python scripts/suggest_titles.py <viaje> [--lang es\|en\|auto] [--append]` | 5 seg |

### Análisis (Fase 3)

| Script | Qué hace | Comando | ETA |
|---|---|---|---|
| `mark_vertical_candidates.py` | Marca candidatos Shorts/Reels durante análisis (no opt-in tardío). Detecta caída/río/barro/trillo/problema/paisaje/entrevista/reacción/llegada → `work/vertical_candidates.json` | `python scripts/mark_vertical_candidates.py <viaje>` | 30 seg |
| `detect_human_moments.py` | Detecta lo que adrenaline NO captura: risa, frase espontánea, reacción al paisaje, duda, conversación, equivocación, cansancio, emoción de llegada, silencio bonito → `work/human_moments.json` | `python scripts/detect_human_moments.py <viaje>` | 30 seg |
| `detect_risky_audio.py` | Red de seguridad copyright/música. Flaggea clips con loudness sostenido + baja varianza (mean_lu>-18, sostenido>80%, std<2.5dB, dur≥60s) → `work/risky_audio.json`. G7 lo respeta | `python scripts/detect_risky_audio.py <viaje>` | 30 seg |
| `inventory.py` | ffprobe sweep por clip: duración, resolución, fps, codec, GPS metadata, creation_time | `python scripts/inventory.py projects/<viaje>` | 3 min |
| `detect_rotation.py` | Lee metadata GoPro (displaymatrix, rotate tag) por clip | `python scripts/detect_rotation.py projects/<viaje>` | 3 min |
| `detect_orientation_cv.py` | Heurística CV brillo cielo/suelo por 3 frames sample | `python scripts/detect_orientation_cv.py projects/<viaje>` | 10 min |
| `orientation_combine.py` | Combina meta + CV con `final_flip = meta OR cv`. **CRÍTICO** — sin esto el render sale de cabeza | `python scripts/orientation_combine.py projects/<viaje>` | 5 seg |
| `extract_gps_batch.py` | gopro-overlay extrae .gpx por clip + GPS master | `python scripts/extract_gps_batch.py projects/<viaje>` | 10 min |
| `geocode_route.py` | Reverse geocode (Nominatim) primer punto de cada clip → nombre del lugar | `python scripts/geocode_route.py projects/<viaje>` | 2 min |
| `build_route_map.py` | Mapa HTML interactivo folium con ruta completa | `python scripts/build_route_map.py projects/<viaje>` | 30 seg |
| `whisper_batch.py` | faster-whisper medium, transcripción por clip (cache reanudable) | `python scripts/whisper_batch.py projects/<viaje>` | 30-40 min |
| `whisper_retranscribe_largev3.py` | large-v3 + word_timestamps para clips colapsados/críticos | `python scripts/whisper_retranscribe_largev3.py projects/<viaje> --clip=<CLIP_ID>.MP4` | 5 min/clip |
| `analyze_intensity.py` | Audio loudness ebur128 + frame diff + visual metrics por segundo | `python scripts/analyze_intensity.py projects/<viaje>` | 15-25 min |
| `analyze_music_beats.py` | librosa beat_track sobre `music/*.mp3` (cache por track) | `python scripts/analyze_music_beats.py` | 30 seg |

### Scoring multi-dim (Fase 3 final)

| Script | Mide | Para qué clip brilla |
|---|---|---|
| `score_adrenaline.py` | Acción + voz excl + audio loud + GPS speed | Caídas, drama, picos físicos |
| `score_cinematic.py` | Contraste + sky_ratio + altitud GPS + saturación + composición | Paisajes wide, vistas, light bonita |
| `score_story.py` | Speech density + vocab richness + dramatic markers + place transitions | Conversaciones, narrativa, micro-conflictos |
| `build_creative_summary.py` | Cross-references los 3 scores + timeline → `EDITORIAL_REVIEW.md` | Auditoría editorial del cut |

### Story report + Paper edit + Anotación + Timeline (Fases 4-6)

| Script | Qué hace |
|---|---|
| `build_story_report.py` | **DOC EDITORIAL PRINCIPAL** (Fase 4). Genera `work/story_report.md` con 12 secciones: resumen, historia recomendada, 3 propuestas A/B/C, 3 hooks, tabla por rol editorial, top 10, dudas, descartes, estructura minutada, títulos+thumbnails, Shorts, **decisión**. Requiere lectura editorial (20-40 min) — no es resumen rápido. Sección 12 con `aprobado: true` es hard-stop antes de paper_edit |
| `build_paper_edit.py` | Genera `work/paper_edit.md` minutado (Fase 5). Lee la sección 12 del story_report. **Hard-stop con exit 3 si `aprobado: false`**. Estructura por beats según historia A/B/C: cold open → contexto → build-up → climax → alivio → payoff → cierre |
| `propose_clip_roles.py` | Pre-clasifica `rol_editorial` por clip en clip_annotation con los 14 roles (hook · contexto · salida · ruta · paisaje_premium · problema_tecnico · momento_humano · humor_caida · offroad · climax · payoff · cierre · broll · descarte). Top adrenaline → climax · primer/último con place → salida/payoff · resto por heurística. Preserva ediciones humanas |
| `build_annotation_draft.py` | Pre-llena `clip_annotation.yaml` con datos del análisis (transcripts, geocode, scores) |
| `clip_summary.py` | `--generate` arma `clip_summary.md` narrativo legible (prosa cronológica con transcript + peaks + geocode + sugerencias). Humano edita agregando ⭐❌🎯🎬🔒🎵 en `**Tu nota**`. `--merge` re-parsea y mergea al YAML |
| `clip_annotation_to_timeline.py` | YAML → timeline_v3_auto.json. Aplica rotación, exclusiones, pull-quotes auto-extraídas, auto-climax detection |
| `auto_populate_overlays.py` | Pre-llena `timestamp` + `title` + `stats` overlays en un timeline existente. Idempotente — no pisa lo que el humano editó. Timestamps por chapter start + clips largos (>30s) usando `inventory.creation_time` + `geocode.json`. Cierra el gap de "1 timestamp por video" detectado en el audit. Correr DESPUÉS de `clip_annotation_to_timeline.py` y ANTES de los renders de preview |
| `auto_mark_ken_burns.py` | Marca `ken_burns: true` en clips wide-paisaje (top score `cinematic.json`). Idempotente, cap default 10 (evita memory crash `zoompan` con muchos clips simultáneos), filtra duración mínima 4s. Dry-run por default, `--write` para grabar in-place. La feature existe en `render_v3:115` pero ningún timeline la usaba |
| `build_highlight_intro.py` | Inyecta 5-8 cortes rápidos del top adrenaline al inicio del timeline. Primer cut con title del viaje + speed-ramp. Shiftea chapters[] y agrega chapter 0 "Cold Open". Correr DESPUÉS de `clip_annotation_to_timeline.py` y ANTES de music_scheduler / sfx_mapper |
| `score_hook_strength.py` | Predicción retention 0-15s (0-100). Heurística: cuts, cara, hook verbal, adrenaline avg, variedad visual, overlay, speed-ramp. ≥70 sano · 50-69 débil · <50 reescribir |
| `music_scheduler.py` | Asigna `music_tracks[]` + `music_schedule[]` por chapter mood (intro/camino/drama/reveal/camping/outro). `--write` graba in-place |
| `sfx_mapper.py` | Agrega `timeline.sfx[]` determinista — whoosh en chapter ends, ding en chapter starts, impact en picos `adrenaline.score >= 45`. Caps: ≥3s gap, máx 4 impacts |
| `snap_sfx_to_beats.py` | Re-snapea `timeline.sfx[]` al downbeat de música más cercano (±300ms default). Correr DESPUÉS de sfx_mapper + music_scheduler |
| `assign_ambient_track.py` | Asigna `timeline.ambient_track` (loop de fondo) por mood dominante de chapters (río/playa/selva/camping/montaña). Requiere SFX en `sfx/ambient_*.mp3` |
| `cold_open_picker.py` | Alternativa single-clip al highlight reel. Top-N candidatos por `adrenaline.score` en primeros N min cronológicos del raw. Usar solo si el viaje es contemplativo sin picos |
| `callback_finder.py` | Propone clips de callback final que respondan la `pregunta` del `pretrip_brief.md`. Escanea último 20% del timeline + matching keywords transcripts |
| `validate_broll.py` | Valida si capturaste el b-roll obligatorio del brief. Reporta ✅/❌/⚠️ por item cruzando contra anotación + timeline + transcripts (con `--deep`) |
| `cross_reference_transcripts.py` | Para una lista de queries (clip + timestamp) extrae las frases exactas dichas |
| `propose_timeline_extension.py` | Toma timeline actual + scores → sugiere clips a agregar para llegar a target duration |
| `compare_timelines.py` | Compara 2+ timelines side-by-side → `TIMELINES_COMPARISON.md` |

### Música + Beats

| Script | Qué hace |
|---|---|
| `analyze_music_beats.py` | Detecta tempo + beats + downbeats por track |
| `snap_timeline_to_beats.py` | Ajusta `clip.out` al downbeat más cercano (per clip con `snap_to_beat: true`) |
| `download_music_v3.py` | yt-dlp Pixabay royalty-free |

### Validación (Fases 7, 8, 11)

| Script | Qué hace |
|---|---|
| `validate_pacing.py` | Bloques: (A) gaps >12s. (B) creativos: dialogue density, road repetition, overlay overload, payoff position. (C) **7 retention gates** G1 hook<5s · G2 promesa<20s · G3 contexto<60s · G4 carretera<30s · G5 payoff 55-80% · G6 cierre<60s · G7 audio safety (clips con `mute_audio` en annotation deben tener mute en timeline). Pre-flight: warn si paper_edit no aprobado |
| `propose_pacing_fixes.py` | Propone fixes concretos por gap. 🟢 overlay_in_clip (`--apply-safe` auto-aplica) · 🟡 insert_broll · 🔴 trim_clip |
| `detect_color_jumps.py` | Detecta jumps de white balance / luminancia / saturación entre clips consecutivos. `--inject-fade` para suavizar |
| `multi_lut_per_chapter.py` | Plan de LUT secundario por chapter mood. Genera metadata `chapter.lut` (render_v3 aún no consume este campo) |
| `validate_render.py` | Sanity check del MP4 producido (duración, codec, audio peaks) |
| `validate_upload_readiness.py` | Checklist pre-upload YouTube. Valida aspect 16:9, loudness, SRT, description, thumbnail, hook, chapter length, gates aprobados y mínimo 2 Shorts. Exit code 4 si bloquea |
| `audio_diagnostics.py` | Spectrograma + loudness analysis del output |
| `find_upside_down_in_render.py` | Sample frames del render → detecta clips de cabeza ex-post |

### Render + Post-render (Fases 8, 9, 10)

| Script | Qué hace |
|---|---|
| `build_proxies.py` | Genera `raw_proxy/<clip>.MP4` 480p (prefer LRV nativos, encode si falta) |
| `render_v3.py` | Render canonical con LUT + grain + audio mastering + chapters. Flags: `--proxy --target=youtube\|shorts --no-rnnoise` |
| `generate_srt.py` | SRT español desde transcripts (ajustado por speed ramps) |
| `generate_thumbnail_variants.py` | 5 variantes thumbnail con frames + LUT aplicado |
| `generate_final_thumbnail.py` | Thumbnail final con branding canal |
| `auto_reframe_shorts.py` | Vertical 9:16 inteligente: cv2 tracker sigue motion centroid |
| `convert_to_shorts.py` | Vertical 9:16 con blur background (alternativa más simple) |
| `build_reels_timeline.py` | Timeline para YouTube Shorts / Instagram Reels (30-60s, hook 0.5-1s, cortes 1.5-2s, repeat climax al final). Reemplaza al ex-`build_shorts_timeline.py` (movido a `legacy/`, era hardcodeado a un viaje específico) |
| `build_tiktok_timeline.py` | Timeline para TikTok (15-30s, cortes 1.0-1.5s, speed 1.2x en hook, placeholder `music_trending_TBD.mp3`) |
| `compile_bestof_cross_viaje.py` | Best-of: top adrenaline cross-viaje. Diversidad max-per-viaje. Hardlinks raws en `projects/_bestof_<fecha>/raw/` |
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
| `find_face_frames.py` | cv2 Haar Cascade face detection por clip |

### Utilidades de proyecto

| Script | Qué hace |
|---|---|
| `new_project.py` | Bootstrap `projects/<viaje>/{raw,raw_proxy,work,output,scripts}` |
| `orchestrator.py` | Runner secuencial del pipeline por proyecto. `python orchestrator.py <viaje> --stage analysis\|assets\|render\|all`. `--list` muestra cadenas, `--dry-run` no ejecuta |
| `self_contain_project.py` | Snapshot intermedios al projects/<viaje>/ |
| `archive_project.py` | Mover proyecto cerrado a archive/ |
| `cleanup_workspace.py` | Limpia work/ root, mantiene per-project |
| `setup_environment.py` | Setup deps + fonts + LUT (una sola vez) |
| `recommend_duration.py` | Duración óptima data-driven (picos adr + cinematic + story + lugares) |
| `summarize_channel.py` | Audit de los videos del canal (yt-dlp metadata) |
| `pipeline_dashboard.py` | Tabla con estado de todos los viajes. `--filter render`, `--json`, `--verbose` |
| `query_decisions.py` | Audit del decision log distribuido. `--viaje`, `--phase`, `--made-by`, `--grep`, `--since` |
| `migrate_status_v2_to_v3.py` | Migra `status.yaml` legacy a schema v3 (gates). Dry-run por default; usar `--write` para persistir |
| `show_style.py` | Muestra efective `style_profile` (merge global + `projects/<viaje>/style_override.yaml`) |
| `youtube_metrics_import.py` | Importa CSV de YouTube Studio (retention + overview). Detecta drop-off cliffs. `--link-viaje` asocia al proyecto |
| `feedback_loop_adjust.py` | Analiza métricas importadas y sugiere ajustes a `config/style_profile.yaml` |

### Legacy / one-shot (no usar en producción nueva)

- `scripts/legacy/render_v5.py` — features ya portados a render_v3
- `scripts/legacy/retranscribe_collapsed.py` — template
- `scripts/legacy/overnight_chain.sh` — cadena one-shot histórica

---

## 🎨 Decisiones creativas — árboles de decisión

Cuando una AI tiene que elegir, seguir estos árboles. Si la decisión no cae en ningún branch, preguntar al humano.

### A. ¿Cuándo marcar un clip como `act: climax`?

```
¿Hay un evento dramático único en el viaje (caída, encuentro fuerte, payoff visual)?
├── SÍ → marcar el clip principal con act: climax
│         + climax.clip en YAML annotation
│         + validar con validate_pacing.py que cae en 55-85% del video
└── NO → NO marcar climax. Mejor sin payoff falso que con uno débil.
         Validate_pacing reportará "no climax marcado" — eso es OK
         si el viaje fue meditativo.
```

### B. ¿Qué transición entre clips?

```
¿Cambio de capítulo / acto?
├── SÍ → xfade 1s (timeline: chapter boundary)
│         OPT-IN: timeline.xfade_chapters: true + xfade_chapters_duration_s: 1.0
│         render_v3 agrupa clips por chapter, concat per-chapter + xfade boundary.
│         Comprime tiempo total en (n_chapters-1) × xfade_dur.
└── NO → ¿Es momento dramático que necesita respiro?
         ├── SÍ → cut directo + black fade 0.3s
         └── NO → ¿Hay voz que continúa?
                  ├── SÍ → J-cut (audio del siguiente entra 0.3s antes — TODO render_v3)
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

```bash
python scripts/recommend_duration.py projects/<viaje>
```

Output dice:
- Recomendación en minutos
- Comparación vs timeline actual
- Veredicto (corto / OK / largo / muy rico considerar serie)

```
recomendación = X min, actual = Y min
├── Y < X − 2 → timeline está corto. Agregar clips top-score:
│               python scripts/propose_timeline_extension.py <proj> --target=X
├── |Y − X| ≤ 2 → alineado, no tocar
├── Y > X + 2 → timeline está largo, hay relleno. Revisar EDITORIAL_REVIEW
│               para clips weak
└── X > 32 → contenido muy rico, considerá serie 2 capítulos
              (ver docs/OBJETIVO.md § 4.3)
```

Anti-pattern: forzar 22-30 min cuando `recommend_duration` dice 15. Mejor 15 sólidos que 25 con drag.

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

### H. ¿Cuándo marcar `act: cold_open` o `act: intro` en anotación?

`build_highlight_intro.py` pickea por `adrenaline.score` por default. Pero si
hay clips con `act: cold_open` o `act: intro` marcados a mano, **esos mandan**
sobre el ranking automático (intención editorial > score). Usar así:

```
¿El primer impacto narrativo del viaje es un evento dramático específico
(caída, encuentro, pico visual único)?
├── SÍ → marcar ese clip con act: cold_open en clip_annotation.yaml
│         + dejar 5-7 clips siguientes con act: intro (en orden cronológico
│           o temático, no necesariamente top adrenaline)
│         → highlight_intro respeta ese orden, solo aplica speed-ramp + title
└── NO → no marcar nada. highlight_intro auto-pickea top adrenaline.
         Esto es el flujo default y está bien para 80% de viajes.

¿Viaje contemplativo sin picos (puro paisaje, sin caídas / encuentros fuertes)?
├── SÍ → no marcar act: cold_open. Usar `--cuts 3 --cut-duration 2.0`
│         (reel calmo) o `cold_open_picker.py --pick-1 --write-yaml` (single-clip Sinewan)
└── NO → flujo default
```

**Patrón típico cuando el humano marca `act:` a mano**:
- `act: cold_open` = el clip de mayor drama narrativo (no necesariamente el de
  mayor adrenaline.score). Speed-ramp 0.65x suele funcionar para impactar.
- `act: intro` x5-7 = montaje cronológico o temático que arma el arco del
  viaje (no top-score crudo).
- Sin esos `act:` marcados, el auto-script ranks por adrenaline puro —
  válido como default pero pierde el arco narrativo cuando hay uno claro.

---

## 🚀 Pipeline detallado — 10 fases

### Pre-requisitos (una sola vez)

- Windows 11 + Python 3.12 + venv en `.venv/`
- ffmpeg (winget bundle `yt-dlp.FFmpeg`)
- yt-dlp para música Pixabay
- ≥20 GB libres en C: para renders + intermedios

```bash
df -h /c   # debe mostrar ≥20G disponible
.venv/Scripts/python.exe -c "import faster_whisper, cv2, librosa, folium, PIL; print('OK deps')"
```

### Fase 0 — Bootstrap del proyecto (1 min)

```bash
python scripts/new_project.py "<viaje>"
```

Crea `projects/<viaje>/` con subdirs + `status.yaml` inicial + `README.md` stub.

Decisiones a tomar ANTES:
- Nombre slug (corto, lowercase, sin espacios o con `_`): `<nombre_viaje>` o `<viaje>_<YYYY-MM-DD>`
- ¿Single-vlog o serie? Default = single 25 min per OBJETIVO

Actualizar status.yaml:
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

```bash
# Opción A — desde SD card (copia, ocupa GB extra)
cp -r /path/sd/DCIM/100GOPRO/* projects/<viaje>/raw/

# Opción B — hardlink desde otra carpeta del MISMO volumen (cero costo de disco)
# Mismo inode = no duplica los 25-50 GB del GoPro raw.
python <<'PY'
import os
from pathlib import Path
src = Path(r"C:\ruta\al\dump\original")        # cambiar
dst = Path("projects/<viaje>/raw")             # cambiar <viaje>
dst.mkdir(parents=True, exist_ok=True)
for f in src.iterdir():
    if f.suffix.upper() in (".MP4", ".LRV", ".THM"):
        os.link(f, dst / f.name)
PY
```
⚠️ `os.link` (no `mklink` ni `shutil.copy`). En Windows, `mklink` desde bash
falla silente. Hardlink solo funciona dentro del mismo volumen físico.

Verificar:
```bash
ls projects/<viaje>/raw/*.MP4 | wc -l
du -sh projects/<viaje>/raw/
```

Actualizar `status.yaml.inputs`:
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
python scripts/whisper_retranscribe_largev3.py $PROJ --clip=<X>   # solo críticos
python scripts/analyze_intensity.py $PROJ            # 15-25 min
python scripts/score_adrenaline.py $PROJ
python scripts/score_cinematic.py $PROJ
python scripts/score_story.py $PROJ
python scripts/analyze_music_beats.py                # cache música

# Fase 3 ampliada: 3 detectores editoriales que alimentan el story_report
python scripts/mark_vertical_candidates.py $PROJ     # candidatos Shorts ya marcados
python scripts/detect_human_moments.py $PROJ         # risa, paisaje, duda, silencio
python scripts/detect_risky_audio.py $PROJ           # red de seguridad copyright
```

Validar al final:
```bash
ls projects/<viaje>/work/orientation_final.json    # debe existir
ls projects/<viaje>/work/intensity_master.json     # debe existir
ls projects/<viaje>/work/adrenaline.json projects/<viaje>/work/cinematic.json projects/<viaje>/work/story.json
ls projects/<viaje>/work/vertical_candidates.json projects/<viaje>/work/human_moments.json projects/<viaje>/work/risky_audio.json
```

### Fase 4 — Story report editorial (20-40 min ⏸️ DECISIÓN PRINCIPAL)

**Este es el documento editorial principal del viaje.** Acá se decide qué video se cuenta antes de tocar paper edit, anotación, timeline o render. Si esta fase sale superficial, el video sale superficial.

```bash
python scripts/build_story_report.py <viaje>
```

Genera `projects/<viaje>/work/story_report.md` con **12 secciones obligatorias**:

| # | Sección | Qué propone la AI |
|---|---|---|
| 1 | Resumen del video | ruta, tipo, tono, duración, promesa, payoff |
| 2 | Historia recomendada | 5-8 líneas justificando una de A/B/C |
| 3 | Opciones de enfoque | A aventura · B problema · C escénica (con hook + climax + por qué funciona) |
| 4 | Hooks propuestos | 3 versiones (acción / problema / paisaje) con clip + timecode + frase |
| 5 | Momentos por rol editorial | tabla con 14 roles (hook, contexto, climax, payoff, broll, descarte…) |
| 6 | Top 10 momentos | adrenaline + hint del transcript |
| 7 | Dudas a aprobar | caídas completas / promociones / audio riesgoso / privacidad |
| 8 | Descartes recomendados | clips cortos sin pico sin voz |
| 9 | Estructura minutada preliminar | 8 bloques con clips sugeridos |
| 10 | Títulos + thumbnails | 3 combinaciones (título + idea visual + texto) |
| 11 | Candidatos para Shorts | leído de `vertical_candidates.json` |
| 12 | **Decisión que necesito aprobar** | bloque YAML — llenarlo es obligatorio |

⏸️ **Pausa humana**: leer las 12 secciones con criterio editorial. Llenar la sección 12:

```yaml
historia: A | B | C
hook: 1 | 2 | 3
climax_principal: <clip>
momentos_obligatorios: [<clips>]
momentos_prohibidos: [<clips o personas>]
titulo_provisional: "..."
duracion_objetivo_min: <8-14>
aprobado: true       # ← hard-stop. Sin esto, paper_edit no se genera.
aprobado_por: <quien>
fecha: YYYY-MM-DD
```

Hasta que `aprobado: true`, **no avanzar**. El reporte es la fuente de verdad de lo que se va a editar.

### Fase 5 — Paper edit (5 min ⏸️)

```bash
python scripts/build_paper_edit.py <viaje>
```

Lee la sección 12 del story_report. **Hard-stop con exit 3 si `aprobado: false`**. Si sí, genera `projects/<viaje>/work/paper_edit.md`: estructura textual minutada del video con beats reales según la historia A/B/C elegida.

Estructura típica (Historia A — aventura con tensión):

| Tiempo | Beat | Clip | Descripción |
|---|---|---|---|
| 00:00 | Cold open | clip del climax | 1-3s sin contexto |
| 00:05 | Title card | — | frase corta sentence case |
| 00:12 | Contexto / salida | primer clip cronológico | voz diciendo destino |
| 0:X | Primer paisaje | wide premium | respiración antes del conflicto |
| 0:X | Build-up | clips con adrenaline media | tensión sube |
| ~60% | CLIMAX | clip del climax (completo) | acá se entiende qué pasó |
| ~72% | Alivio / reacción | — | voz post-evento |
| ~85% | Payoff visual | último wide con place | llegada |
| ~95% | Cierre | — | <60s, no logo largo |

⏸️ **Pausa humana**: revisar beats, ajustar manualmente (mover, cambiar clips, eliminar), aprobar:

```yaml
approved: true   # ← otro hard-stop antes del timeline JSON
```

Incluye un **checklist de retención** que `validate_pacing.py` va a chequear automáticamente después.

### Fase 6 — Anotación + Timeline (15-30 min humano + 5 seg auto)

#### 6.1 Pre-clasificación AI de roles editoriales

```bash
python scripts/propose_clip_roles.py <viaje>
```

Pre-clasifica `rol_editorial` por clip en `clip_annotation.yaml` con los 14 roles:

```
hook · contexto · salida · ruta · paisaje_premium · problema_tecnico
momento_humano · humor_caida · offroad · climax · payoff · cierre · broll · descarte
```

Reglas:
- Top adrenaline del viaje → `climax`
- Primer clip cronológico con place → `salida`
- Último cronológico con place → `payoff`
- Resto → heurística sobre notas + transcript + adrenaline + duración + place
- **Preserva ediciones humanas existentes** (no sobrescribe sin `--force`)

⏸️ El humano corrige **excepciones, descartes y errores** — NO clasifica los 50 clips a mano.

#### 6.2 Detalle por clip (clip_summary)

```bash
# Auto-draft del YAML técnico (si no existe)
python scripts/build_annotation_draft.py projects/<viaje>

# Summary narrativo legible con roles ya asignados
python scripts/clip_summary.py <viaje> --generate
```

El humano edita el `clip_summary.md` agregando marcadores en `**Tu nota**` SOLO donde la AI se equivocó o falte info:

| Símbolo | Significado |
|---|---|
| ⭐ | timestamps_clave — opcional `⭐ 0:30-0:60 razon` |
| ❌ | excluir clip o rango — `❌ 0:00-2:30 audio malo` |
| 🎯 | marcar como climax del viaje (1 solo) |
| 🎬 | usar como cold-open / highlight reel |
| 🔒 | privacidad — no mostrar |
| 🎵 | tiene audio nativo (mute_audio: true) — **lo respeta G7** |

Después de editar, mergea al YAML:

```bash
python scripts/clip_summary.py <viaje> --merge --dry-run    # preview
python scripts/clip_summary.py <viaje> --merge              # aplica
```

Mínimo crítico:
- `meta.viaje` + `meta.fecha_inicio`
- `climax.clip` + `climax.timestamp` si hay clímax claro
- `privacidad.no_mostrar_clips` si aplica
- `mute_audio: true` en clips con música nativa / copyright

Actualizar status.yaml:
```yaml
stages.annotation: done
inputs.clip_annotation_filled: true
```

#### 6.3 Generar timeline JSON

**Orden estricto de sub-comandos** (cada uno asume el anterior):

| # | Script | Output | Obligatorio |
|---|---|---|---|
| 1 | `clip_annotation_to_timeline.py` | `timeline_v3_auto.json` (base) | ✅ |
| 2 | *(refinamiento humano)* | revisar in/out, chapters, overlays | ✅ |
| 3 | `build_highlight_intro.py --write` | shiftea chapters + cold open 0 | ✅ |
| 4 | `music_scheduler.py <viaje> --write` | `music_tracks[]` + `music_schedule[]` | ✅ |
| 5 | `sfx_mapper.py <viaje> --write` | `sfx[]` deterministas | ✅ |
| 6 | `snap_sfx_to_beats.py <viaje> --write` | SFX al downbeat más cercano | recomendado |
| 7 | `assign_ambient_track.py <viaje> --write` | `ambient_track` loop | recomendado |
| 8 | `score_hook_strength.py <viaje>` | validar retention 0-15s ≥70 | ✅ |
| 9 | `build_creative_summary.py` | `EDITORIAL_REVIEW.md` | recomendado |
| 10 | `propose_timeline_extension.py` | solo si duración < target | opt-in |

⚠️ Si rehacés #3 (highlight_intro), tenés que re-correr #4-#6 porque los chapters absolutos cambian.

**Gates editoriales obligatorios (AI + humano):**
- `G1_CLIMAX_COLD_OPEN` (`REVIEW`): definir clímax y cold open.
- `G2_EPISODE_STRUCTURE` (`REVIEW`): arco cronológico final (acts/chapters).
- `G3_TITLE_THUMBNAIL` (`APPROVE`): título y thumbnail finales.
- `G4_PUBLISH_DECISION` (`APPROVE`, Fase 11): publicar/no publicar.

Si un gate `APPROVE` queda pendiente, pasar a `stage: pending_approval`.

```bash
# 1. Timeline base desde anotación (YAML → JSON)
python scripts/clip_annotation_to_timeline.py projects/<viaje> \
  --output=projects/<viaje>/work/timeline_v3_auto.json \
  --max-clips=35

# 2. Refinamiento humano del timeline_v3.json: in/out, climax, chapters,
#    overlays manuales (title/timestamp/stats/pull_quote). No hay script.

# 3. Highlight reel intro: 5-8 cortes top adrenaline + title + speed-ramp en
#    chapter 0 "Cold Open" (~10-12s). Sin esto se pierde retention 0-15s.
#    Viaje contemplativo sin picos: agregar `--cuts 3 --cut-duration 2.0`
#    o usar `cold_open_picker.py --pick-1 --write-yaml` (modo single-clip).
python scripts/build_highlight_intro.py projects/<viaje> --write

# 4. Música por chapter mood (intro/drama/reveal/...)
python scripts/music_scheduler.py <viaje> --write

# 5. SFX deterministas: whoosh chapter-ends, ding chapter-starts, impact en picos
python scripts/sfx_mapper.py <viaje> --write

# 6. Snap SFX al downbeat más cercano (±300ms) — cinematográfico
python scripts/snap_sfx_to_beats.py <viaje> --write

# 7. Ambient track loop según mood dominante (requiere `sfx/ambient_*.mp3`)
python scripts/assign_ambient_track.py <viaje> --write

# 8. Validar hook 0-15s: ≥70 sano · 50-69 débil · <50 reescribir
python scripts/score_hook_strength.py <viaje>

# 9. Reporte editorial multi-dim (top/missing/weak clips)
python scripts/build_creative_summary.py projects/<viaje>

# 10. Solo si recommend_duration dice que está corto:
python scripts/propose_timeline_extension.py projects/<viaje> --target=25
```

Decisiones a documentar en status.yaml:
```yaml
decisions:
  - date: <hoy>
    phase: 6
    decision: "Climax = <CLIP_ID> '<frase memorable>'"
    rationale: "<top adrenaline / matches narrative arc / etc>"
    made_by: human
```

### Fase 6b — Pulido de apertura (OPENING_90S_PRO)

Los primeros 90 segundos deciden retención. Estándar editorial completo
en `OBJETIVO.md § 6`. Cadena fija a correr **siempre** post-Fase 6:

```bash
python scripts/build_highlight_intro.py <viaje> --cuts 8 --cut-duration 1.2 --write --force
python scripts/auto_populate_overlays.py projects/<viaje>/work/timeline_v3_<viaje>.json
python scripts/music_scheduler.py <viaje> --write --force
python scripts/sfx_mapper.py <viaje> --write --force --impact-threshold 45
python scripts/snap_sfx_to_beats.py <viaje> --write --max-snap 0.25
python scripts/assign_ambient_track.py <viaje> --write --force
python scripts/score_hook_strength.py <viaje> --verbose
python scripts/validate_upload_readiness.py <viaje>
```

`score_hook_strength` debe dar ≥70. Si <70, iterá el highlight intro
(cambiar `--cuts` o picar otro adrenaline threshold) hasta que enganche.

Validaciones 0-90s automáticas en `validate_upload_readiness.py`:
- ✅ Cold open (highlight_intro) presente 0-20s
- ✅ Title overlay temprano (≤33s)
- ⚠️ CTA "suscribite/like" NO debe aparecer en SRT antes de 60s
- ⚠️ Hook score ≥ `style_profile.opening_90s.gate.min_hook_score`

Si pasa todo + hook ≥70 → gate G0_FIRST_90S = done en `status.yaml`.

### Fase 7 — Validar pacing + 7 retention gates (1 min)

```bash
python scripts/validate_pacing.py projects/<viaje>/work/timeline_v3.json
```

Corre **tres bloques de chequeos** sobre el timeline:

**A. Gaps clásicos**:
- gaps > `--threshold` (default 12s) sin pattern interrupt (cut/overlay/sfx/chapter)

**B. Chequeos creativos**:
- dialogue density (target 20-85%)
- road repetition (3+ clips speed similar sin overlay)
- overlay overload (>5 overlays / 30s)
- payoff position (climax debe caer 55-80%)

**C. Retention gates G1-G7** (factor #1 de visibility YouTube):

| Gate | Chequeo | FAIL si |
|---|---|---|
| G1 | hook < 5s | <2 cuts ni overlay ni speed-ramp <3s |
| G2 | promesa < 20s | sin title/pull_quote en los primeros 20s |
| G3 | contexto < 60s | sin timestamp/stats/chapter en primer minuto |
| G4 | carretera < 30s seguidos | run sin variación >30s |
| G5 | payoff 55-80% | climax fuera de rango |
| G6 | cierre < 60s | desde último chapter/overlay |
| G7 | audio safety | clip con `mute_audio:true` en clip_annotation aparece en timeline SIN mute |

Pre-flight: warning si `paper_edit.md` no existe o no tiene `approved: true`.

Si algún gate falla → salida con código 1, reporta qué arreglar.

Opcional — fixes automáticos / análisis adicional:

```bash
python scripts/propose_pacing_fixes.py <viaje>              # ver propuestas
python scripts/propose_pacing_fixes.py <viaje> --apply-safe # auto-aplica low risk
python scripts/detect_color_jumps.py <viaje> --use-proxies  # alertas color
python scripts/multi_lut_per_chapter.py <viaje>             # plan multi-LUT
```

### Fase 8 — Preview con proxies (3-7 min CPU)

```bash
python scripts/render_v3.py projects/<viaje>/work/timeline_v3.json --proxy
```

Iterar timeline → re-correr proxy hasta que el ritmo se sienta bien.

### Fase 9 — Render full (25-40 min CPU)

```bash
python scripts/render_v3.py projects/<viaje>/work/timeline_v3.json --target=youtube
python scripts/validate_render.py projects/<viaje>/output/vlog_v3_*.mp4
```

`validate_render.py` hace sanity check del MP4 (duración esperada vs timeline, codec, audio peaks). Si reporta drift >2s o codec inesperado, no avanzar a Fase 10.

Output: `projects/<viaje>/output/vlog_v3_<nombre>.mp4`.

### Fase 10 — Post-render (10-20 min, mayormente automático)

```bash
python scripts/generate_srt.py projects/<viaje>/work/timeline_v3.json
python scripts/generate_thumbnail_variants.py projects/<viaje>
python scripts/generate_final_thumbnail.py projects/<viaje>
python scripts/auto_reframe_shorts.py projects/<viaje>/output/vlog_v3_*.mp4
python scripts/generate_youtube_description.py projects/<viaje>
```

### Fase 10b — Multi-platform shorts (opt-in, ~15-25 min)

Opcional. Solo si vas a publicar también en Reels / TikTok aparte del Short
vertical de YouTube. Generan timelines más cortos optimizados por plataforma.

```bash
# Instagram Reels (30-60s, hook 0.5-1s + cortes 1.5-2s + repeat climax)
python scripts/build_reels_timeline.py projects/<viaje>
python scripts/render_v3.py projects/<viaje>/work/timeline_reels.json --target=shorts
python scripts/auto_reframe_shorts.py projects/<viaje>/output/vlog_v3_reels.mp4

# TikTok (15-30s, cortes 1.0-1.5s + speed 1.2x en hook)
python scripts/build_tiktok_timeline.py projects/<viaje>
# ⚠️ El timeline trae placeholder music_trending_TBD.mp3 — bajar trending del día
python scripts/render_v3.py projects/<viaje>/work/timeline_tiktok.json --target=shorts
python scripts/auto_reframe_shorts.py projects/<viaje>/output/vlog_v3_tiktok.mp4
```

Bonus cross-viaje (showreel / anual):
```bash
python scripts/compile_bestof_cross_viaje.py --since 2026-01-01
# Hardlinks top adrenaline de TODOS los proyectos en projects/_bestof_<fecha>/raw/
```

### Fase 11 — Validación pre-upload (5-15 min)

**Validación automática**:
```bash
python scripts/validate_upload_readiness.py <viaje>
```

13+ chequeos: aspect, loudness, SRT, description, thumbnail, hook, chapter lengths, gates y Shorts. Exit code 4 si bloquea — NO subir si da `FAIL`.

**Validación humana**:
- [ ] Watchear video completo en VLC, sin tomas de cabeza, sin gaps muertos
- [ ] Thumbnail al 25% tamaño = legible
- [ ] Título con micro-conflicto (OBJETIVO), no más de 1 pipe, no MAYÚSCULAS más de 1-2 palabras
- [ ] Descripción YouTube con chapters mm:ss correctos
- [ ] Shorts vertical watchado
- [ ] Hook score ≥70

Cerrar status.yaml:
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

### Fase 12 — Postmortem ⏸️ (10-20 min, último paso antes del commit final)

**Por qué**: cada vlog deja aprendizajes que sin documentar se pierden. La
próxima sesión tropieza con los mismos bugs, redescubre los mismos gotchas,
o pierde tiempo en lo que ya resolvimos. Los postmortems convierten ese
conocimiento tribal en algo permanente.

**Outputs**:
- `docs/postmortems/YYYY-MM-DD_<slug>.md` (siguiendo la estructura del README
  y los ejemplos: `2026-05-29_turrialba.md`, `2026-05-29_providencia.md`).
- Actualizar el índice en `docs/postmortems/README.md` con el link nuevo.

**Estructura sugerida** (no estricta, adaptar):

1. **Resumen del proyecto** — tipo, duración real, commits totales.
2. **Bugs descubiertos en scripts** — síntoma + causa raíz + fix aplicado o workaround. Cada uno con código si aplica.
3. **Comportamientos no documentados del pipeline** — sorpresas que costó descubrir (cómo se comportan los scripts en casos edge).
4. **Lecciones editoriales** — qué del flow editorial sirvió, qué hubo que improvisar, qué prefirió el usuario.
5. **Lecciones de timing / workflow** — tiempos reales medidos vs estimados; qué se puede paralelizar; qué bloquea.
6. **Para el próximo viaje — checklist de "no olvidar"** — bullets accionables para arrancar el siguiente proyecto sin tropezar igual.
7. **Fixes candidatos** — lo que debería arreglar una sesión futura (alimenta `docs/meta/FUTURE_IMPROVEMENTS.md`).

**Quién**: la sesión que cierra el proyecto. Para sesiones AI-asistidas, el
asistente lo escribe; el humano revisa y ajusta.

**Cuándo**: después de Fase 11 cuando todo está entregado (`stage:
pending_publish` o `published`), antes del último commit.

**Por qué importa**: el playbook describe el flujo "como debería ser". Los
postmortems registran cómo realmente sale. Sin esto, el playbook no se
actualiza con la realidad. Útil para:
- Próxima sesión (no tropezar con el mismo bug).
- Decidir qué fixar en scripts vs qué dejar como tribal knowledge.
- Alimentar `docs/meta/FUTURE_IMPROVEMENTS.md` con candidates de fix.

---

## 📋 status.yaml — schema

Esquema completo (ver `templates/status_skeleton.yaml`):

```yaml
schema_version: 3

project:
  name: <slug>
  title: "<título narrativo>"
  trip_date: YYYY-MM-DD
  route: "<origen> → <destino>"
  created: YYYY-MM-DD

stage: not_started|annotation|analysis|timeline|render|post_render|pending_approval|published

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

approval_gates:
  - id: G1_CLIMAX_COLD_OPEN
    phase: 5
    level: REVIEW
    status: pending|approved|rejected
  - id: G2_EPISODE_STRUCTURE
    phase: 5
    level: REVIEW
    status: pending|approved|rejected
  - id: G3_TITLE_THUMBNAIL
    phase: 9
    level: APPROVE
    status: pending|approved|rejected
  - id: G4_PUBLISH_DECISION
    phase: 10
    level: APPROVE
    status: pending|approved|rejected

decision_packets: []
human_approvals: []

outputs:
  - name: <descripción humana>
    path: output/<file>
    present: bool

inputs:
  raw_clips_count: int
  raw_total_gb: int
  clip_annotation_filled: bool
  music_tracks_used: [<track names>]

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

## ⚙️ Style profile — defaults editoriales centralizados

`config/style_profile.yaml` es SSOT de defaults: gap thresholds, hook score min, music volumes por mood, hashtags cap, etc.

Override por viaje: `projects/<viaje>/style_override.yaml` con merge profundo.

```bash
python scripts/show_style.py [<viaje>] [--section X]
```

---

## 📊 Dashboard / decision audit

```bash
python scripts/pipeline_dashboard.py              # estado + outputs + gates de todos los viajes
python scripts/pipeline_dashboard.py --filter render --verbose
python scripts/query_decisions.py --viaje <X>     # auditoría decisiones
python scripts/query_decisions.py --made-by ai    # solo lo que decidió AI
```

---

## 🔁 Feedback loop YouTube

Cierra el ciclo: data de videos publicados → ajustes al `style_profile`.

```bash
# 1. Exportar CSV desde YouTube Studio > Analytics > tu video
#    Audience retention → ··· menu → Export → CSV
# 2. Mover a data/yt_metrics/raw/<video_id>_retention.csv
# 3. Importar
python scripts/youtube_metrics_import.py <video_id> --link-viaje <viaje>

# 4. Después de tener 3+ videos importados:
python scripts/feedback_loop_adjust.py --write-report
```

Sugiere ajustes a `hook.min_score`, `intro.reel_cuts`, `pacing.gap_threshold_s` basado en patrones de drop-off observados.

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
   - approval_gates: mover status de gate(s) REVIEW/APPROVE según corresponda
   - decision_packets / human_approvals: registrar evidencia y aprobación
   - outputs: marcar present:true los nuevos
   - si hay gate APPROVE pendiente: stage = pending_approval
7. Commit en español, 1-2 líneas, estilo repo:
   ⚠️ Per `AGENTS.md §8` regla cero: **NUNCA `git add -A` ni `git add .` literales**.
   Stagear archivo por archivo solo lo que el agente tocó en la sesión actual
   (la conversación es la fuente, no `git status`). Correr `git status` solo para
   CONFIRMAR que nada ajeno se cuela:
       git status
       git add path/a/archivo1 path/a/archivo2
       git commit -m "<viaje>: fase X - <qué hizo>"
8. Reportar al humano:
   - Qué ejecutó
   - Qué decisiones tomó (con rationale)
   - Qué outputs generó
   - Qué falta (próximo paso del pipeline)
```

---

## 🐛 Troubleshooting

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
| `--proxy` no encuentra raw_proxy/ | No corriste build_proxies | `build_proxies.py --dir=projects/<viaje>/raw` |

---

## ⏱️ Tiempos típicos (Intel UHD + 16GB)

| Fase | Wall-clock | Atención humana |
|---|---|---|
| 0. Bootstrap | 1 min | 1 min |
| 1. Raw a projects/ | 5-15 min | 5 min |
| 2. Proxies | <1 min (LRV) o 15 min (encode) | 0 |
| 3. Análisis | 45-90 min CPU | 0 |
| 4. Anotación | 5 seg auto + 15-30 min humano | 15-30 min |
| 5a. Recommend duration | 5 seg | 2 min lectura |
| 5. Timeline | 5 seg auto + 30-60 min humano | 30-60 min |
| 6. Validate pacing | 10 seg | 5 min lectura |
| 7. Preview proxy | 3-7 min CPU | 5-15 min watchando |
| 8. Render full | 25-40 min CPU | 0 |
| 9. Post-render | 10-20 min CPU | 5 min |
| 9b. Multi-platform (opt-in) | 15-25 min CPU | 5 min |
| 10. Validación humana | 5 min CPU | 15-30 min |
| **TOTAL** | **3-5 hrs wall-clock** | **1.5-2 hrs atención** |

---

## ✅ Checklist pre-upload YouTube

- [ ] `validate_upload_readiness.py` sin `FAIL`
- [ ] `approval_gates` G1-G4 en `approved`
- [ ] Video MP4 watchado completo (sin tomas de cabeza, sin gaps muertos)
- [ ] SRT revisado (Whisper a veces inventa)
- [ ] Thumbnail legible al 25% tamaño
- [ ] Título con micro-conflicto (OBJETIVO), no pipes excesivos
- [ ] Descripción YouTube con chapters correctos
- [ ] Hashtags relevantes
- [ ] 2 Shorts del mismo viaje listos y watchados
- [ ] `status.yaml.stage: published` + URL en notes

---

## 🗂️ Layout esperado del proyecto al cierre

```
projects/<viaje>/
├── clip_annotation.yaml         # input humano (refinado del auto-draft)
├── clip_summary.md              # versión narrativa (Fase 6)
├── pretrip_brief.md             # brief Fase 0 (si aplica)
├── status.yaml                  # estado + gates + decisions[] (LEER PRIMERO, schema v3)
├── README.md                    # qué es este proyecto
├── style_override.yaml          # override de config/style_profile.yaml (creado por new_project.py, todo comentado)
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
│   ├── EDITORIAL_REVIEW.md
│   ├── timeline_v3.json         # cut definitivo
│   ├── timeline_v3_auto.json    # primer draft auto (opcional)
│   ├── _archive/<fecha>_<desc>/ # versiones viejas archivadas
│   └── _tmp/                    # ephemeral, gitignored
├── scripts/                     # scripts custom del viaje
└── output/                      # entregables (gitignored)
    ├── vlog_v3_<nombre>.mp4
    ├── *.srt
    ├── *_SHORT1.mp4
    ├── *_SHORT2.mp4
    ├── thumbnail_*.jpg
    └── *_description.txt
```

Política de archivado: cuando iterás un timeline o quemás scratch obsoleto, movelo a `work/_archive/<YYYY-MM-DD>_<descripcion>/`. `_archive/` >30 días son candidatos a borrado con `archive_project.py --prune-old`. Scratch ephemeral va a `work/_tmp/` (gitignored).

---

_Si algo cambia en el pipeline, actualizar este doc primero — es la fuente de verdad operativa. Cualquier conflicto con otro doc: este manda (excepto OBJETIVO.md que es el norte editorial absoluto)._
