# Flujo completo end-to-end — vlog @yecoCR

**Doc canonical** del proceso para producir un video desde el material crudo
hasta el upload a YouTube. Sintetiza el playbook (`COMO_HACER_UN_VIDEO.md`)
+ el manifest de scripts (`scripts/manifest.yaml`) + los criterios editoriales
del canal (`OBJETIVO.md`) en una sola página para que cualquier sesión
(humana o AI) arranque sabiendo qué hacer.

Si hay conflicto entre este doc y el playbook, **el playbook manda** (es más
detallado). Este doc es la versión escaneable.

---

## Resumen visual

```
Fase 0   Brief editorial          ⏸️ 5-10 min
Fase 1   Ingesta (hardlink)        5-15 min
Fase 2   Proxies                   1-25 min
Fase 3   Análisis ampliado         60-90 min (sin atención)
Fase 4   STORY REPORT             ⏸️ 20-40 min  ← DECISIÓN EDITORIAL
Fase 5   Paper edit               ⏸️ 5 min       ← hard-stop si Fase 4 no aprobada
Fase 6   Anotación + Timeline      15-30 min
Fase 6b  OPENING_90S_PRO           5-10 min
Fase 7   Validate pacing + G1-G7   1 min
Fase 8   Preview proxy            ⏸️ 3-7 min
Fase 9   Render full               25-40 min
Fase 10  Post-render               10-20 min
Fase 10b Multi-platform shorts     15-25 min (opt-in)
Fase 11  Validación pre-upload     5-15 min
Fase 12  Postmortem               ⏸️ 10-20 min  ← cierra el ciclo del proyecto
```

**Total atención humana**: ~50-75 min · **Total CPU**: ~3-4 h.

---

## Fase 0 — Brief editorial ⏸️

**Por qué**: arrancar sin saber qué video se quiere produce videos sin alma.

**Inputs**: ninguno (es el inicio).
**Outputs**: `projects/<viaje>/pretrip_brief.md` + bootstrap del proyecto.
**Scripts**: `new_project.py`, `pretrip_brief.py`.

**Pausa humana**: respondés:
- Ruta / destino
- ¿Qué pasó? (caída, susto, encuentro, problema, paisaje épico)
- Tono (épico / relajado / documental / humor)
- Duración objetivo (8-14 min)
- ¿Algo que NO debe salir? (placas, caras, audio con copyright)
- Título tentativo

---

## Fase 1 — Ingesta (hardlinks)

**Por qué**: no duplicar 25-50 GB de raw GoPro.
**Inputs**: carpeta con `.MP4` y `.LRV` del viaje.
**Outputs**: `projects/<viaje>/raw/` con hardlinks.
**Scripts**: hardlink manual (`os.link`) o `self_contain_project.py`.

⚠️ Hardlink solo dentro del mismo volumen. NUNCA `cp` ni `mklink`.

---

## Fase 2 — Proxies 480p

**Por qué**: editar y preview sobre 480p, no sobre 4K.
**Inputs**: `raw/*.MP4` y `.LRV`.
**Outputs**: `raw_proxy/*.MP4`.
**Scripts**: `build_proxies.py` (prefiere LRV nativos GoPro si existen).

---

## Fase 3 — Análisis automático ampliado

**Por qué**: extraer todas las señales editoriales antes de decidir nada.
**Sin atención** — corré el bloque y vení a ver al final.

**Inputs**: `raw/`, `raw_proxy/`.
**Outputs** (`work/`):
- `inventory.json` · `rotation.json` · `orientation_final.json`
- `gps_track.json` · `geocode.json` · `route_map.html`
- `transcripts/` (whisper medium) + `transcripts_v3/` (large-v3 para críticos)
- `intensity_master.json` · `adrenaline.json` · `cinematic.json` · `story.json`
- **`vertical_candidates.json`** ← Shorts ya marcados acá (no opt-in tardío)
- **`human_moments.json`** ← risa, paisaje, duda, conversación, silencio
- **`risky_audio.json`** ← red de seguridad copyright

**Scripts**: `inventory`, `detect_rotation`, `detect_orientation_cv`, `orientation_combine` ⚠️ crítico, `extract_gps_batch`, `geocode_route`, `whisper_batch`, `analyze_intensity`, `score_adrenaline`, `score_cinematic`, `score_story`, `mark_vertical_candidates`, `detect_human_moments`, `detect_risky_audio`.

---

## Fase 4 — Story report editorial ⏸️ DOCUMENTO PRINCIPAL

**Por qué**: acá se decide QUÉ video se cuenta. Todo lo que viene después
(paper edit, anotación, timeline, render) depende de este doc.
**NO tratar como resumen rápido** — si esta fase sale superficial, el video
sale superficial.

**Inputs**: `inventory`, `adrenaline`, `geocode`, `transcripts*`, `intensity_master`, `vertical_candidates`, `human_moments`, `clip_annotation` (si existe), `pretrip_brief`.
**Outputs**: `work/story_report.md` con **12 secciones**:

1. Resumen del video (ruta, tipo, tono, duración, promesa, payoff)
2. Historia recomendada (5-8 líneas)
3. Opciones A / B / C (aventura / problema / escénica)
4. 3 hooks propuestos (acción / problema / paisaje)
5. Tabla por rol editorial (14 roles)
6. Top 10 momentos
7. Dudas que necesito aprobar
8. Descartes recomendados
9. Estructura minutada preliminar
10. 3 títulos + thumbnails
11. Candidatos para Shorts
12. **Decisión que necesito aprobar** ← bloque YAML

**Scripts**: `build_story_report.py`.

**Pausa humana** (20-40 min): leer las 12 secciones, llenar sección 12:

```yaml
historia: A | B | C
hook: 1 | 2 | 3
climax_principal: <clip>
momentos_obligatorios: [<clips>]
momentos_prohibidos: [<clips>]
titulo_provisional: "..."
duracion_objetivo_min: <8-14>
aprobado: true              # ← HARD-STOP. Sin esto, Fase 5 falla.
aprobado_por: <quien>
fecha: YYYY-MM-DD
```

---

## Fase 5 — Paper edit ⏸️

**Por qué**: ver la estructura textual del video antes de tocar JSON,
música, color. Más barato corregir un beat en texto que re-renderizar.

**Inputs**: `story_report.md` con sección 12 aprobada.
**Outputs**: `work/paper_edit.md` con tabla de beats minutada.
**Scripts**: `build_paper_edit.py`.

**Hard-stop**: si `aprobado: false` en story_report → exit 3, no genera.

Estructura típica (Historia A — aventura con tensión):

```
00:00  Cold open      clip del climax (1-3s sin contexto)
00:05  Title card     frase corta sentence case
00:12  Contexto       primer clip cronológico
~15%   Primer paisaje wide premium
~30%   Build-up       clips con adrenaline media
~45%   Subida         tensión
~60%   CLIMAX         versión completa del cold open
~72%   Alivio         reacción post-evento
~85%   Payoff         último wide con place
~95%   Cierre         <60s, no logo largo
```

**Pausa humana** (5 min): ajustar beats a mano si querés, marcar `approved: true`.

Incluye un checklist de retención que `validate_pacing` chequea automático después.

---

## Fase 6 — Anotación + Timeline JSON

**Por qué**: del paper edit hay que pasar a JSON ejecutable para el render.

### 6.1 Pre-clasificación AI de roles (`propose_clip_roles.py`)

Para cada clip, propone uno de 14 roles editoriales:

```
hook · contexto · salida · ruta · paisaje_premium · problema_tecnico
momento_humano · humor_caida · offroad · climax · payoff · cierre
broll · descarte
```

Reglas: top adrenaline → `climax`. Primer/último con place → `salida`/`payoff`.
Resto por heurística. **Preserva ediciones humanas existentes**.

⏸️ Vos solo corregís excepciones — NO clasificás los 50 clips a mano.

### 6.2 Detalle por clip (`clip_summary.py`)

`--generate` produce `clip_summary.md` legible. Editás solo donde la AI
se equivocó con marcadores en `**Tu nota**`:

| Símbolo | Significado |
|---|---|
| ⭐ | timestamps_clave |
| ❌ | excluir clip o rango |
| 🎯 | marcar climax |
| 🎬 | usar en cold-open |
| 🔒 | privacidad |
| 🎵 | audio nativo (mute_audio: true) — **lo respeta G7** |

`--merge` re-parsea y aplica al YAML.

### 6.3 Timeline JSON

Cadena obligatoria (cada paso asume el anterior):

```
clip_annotation_to_timeline.py    → timeline_v3_auto.json
[refinamiento humano in/out, chapters, overlays]
build_highlight_intro.py --write  → 5-8 cortes + cold open
music_scheduler.py --write        → music_tracks/schedule por chapter
sfx_mapper.py --write             → whoosh/ding/impact
snap_sfx_to_beats.py --write      → SFX al downbeat
assign_ambient_track.py --write   → ambient loop por mood
score_hook_strength.py            → validar ≥70 en 0-15s
auto_mark_ken_burns.py --write    → wides con zoompan
```

---

## Fase 6b — OPENING_90S_PRO

Cadena fija para asegurar retention en los primeros 90s. Estándar editorial en `OBJETIVO.md § 6`.

```bash
build_highlight_intro --cuts 8 --cut-duration 1.2 --write --force
auto_populate_overlays
music_scheduler --write --force
sfx_mapper --write --force --impact-threshold 45
snap_sfx_to_beats --write --max-snap 0.25
assign_ambient_track --write --force
score_hook_strength --verbose      # debe dar ≥70
validate_upload_readiness
```

---

## Fase 7 — Validate pacing + 7 retention gates

```bash
python scripts/validate_pacing.py <timeline.json>
```

### A. Gaps
gaps > threshold (default 12s) sin pattern interrupt.

### B. Creativos
dialogue density (20-85%) · road repetition · overlay overload (≤5/30s) · payoff position (55-80%).

### C. Retention gates G1-G7

| Gate | Chequeo | FAIL si |
|---|---|---|
| **G1** | hook < 5s | <2 cuts, ni overlay, ni speed-ramp <3s |
| **G2** | promesa < 20s | sin title/pull_quote en primeros 20s |
| **G3** | contexto < 60s | sin timestamp/stats/chapter en primer minuto |
| **G4** | carretera < 30s seguidos | run sin variación >30s |
| **G5** | payoff 55-80% | climax fuera de rango |
| **G6** | cierre < 60s | desde último chapter/overlay |
| **G7** | audio safety | clip con `mute_audio:true` en annotation aparece en timeline SIN mute |

**Pre-flight**: warning si `paper_edit.md` no existe o no aprobado.

Si algún gate FAIL → exit 1, mensaje con qué arreglar.

---

## Fase 8 — Preview con proxies ⏸️

```bash
python scripts/render_v3.py <timeline.json> --proxy
```

⏸️ Revisás rough cut. Iterá timeline → re-proxy hasta que se sienta.

---

## Fase 9 — Render full

```bash
python scripts/render_v3.py <timeline.json> --target=youtube
python scripts/validate_render.py <output.mp4>
```

LUT `yecoCR_Orange_and_teal` + loudnorm −16 LUFS + chapters. `validate_render` chequea duración esperada vs timeline + codec + audio peaks. Drift >2s → no avanzar.

---

## Fase 10 — Post-render

```bash
generate_srt
generate_thumbnail_variants
generate_final_thumbnail
auto_reframe_shorts                 # los candidatos ya están en vertical_candidates.json
generate_youtube_description
```

---

## Fase 10b — Multi-platform shorts (opt-in)

```bash
build_reels_timeline + render_v3 --target=shorts
build_tiktok_timeline + render_v3 --target=shorts
```

---

## Fase 11 — Validación pre-upload

```bash
python scripts/validate_upload_readiness.py <viaje>
```

13+ chequeos: aspect 16:9, loudness, SRT, description, thumbnail, hook, chapter length, gates aprobados, mínimo 2 Shorts. Exit code 4 si bloquea.

**Post-publicación**:
```bash
python scripts/youtube_metrics_import.py <video_id> --link-viaje <viaje>
python scripts/feedback_loop_adjust.py --write-report
```

Cierra el ciclo — ajusta `style_profile` con base en retention real.

---

## Fase 12 — Postmortem ⏸️ (último paso)

**Por qué**: el playbook describe el flujo "como debería ser". Los postmortems
registran cómo realmente salió en la práctica: qué bugs se descubrieron, qué
gotchas costaron tiempo, qué workarounds hubo, qué del flow editorial sirvió
o falló. Sin esto, la próxima sesión tropieza con los mismos problemas.

**Inputs**: el proyecto cerrado (status.yaml, commits, scripts modificados).
**Outputs**: `docs/postmortems/YYYY-MM-DD_<slug>.md` + actualización del
índice en `docs/postmortems/README.md`.

**Cuándo**: justo antes del último commit del proyecto, cuando todo está
entregado y `stage: pending_publish` o `published`.

**Quién lo escribe**: la sesión (humano o AI) que cierra el proyecto.

**Estructura sugerida** (ver `docs/postmortems/README.md` y los ejemplos
existentes — `2026-05-29_turrialba.md`, `2026-05-29_providencia.md`):

1. Resumen del proyecto (tipo, duración real, commits)
2. **Bugs descubiertos en scripts** — síntoma + causa raíz + fix aplicado o workaround
3. **Comportamientos no documentados** — sorpresas del pipeline
4. **Lecciones editoriales** — qué del flow editorial sirvió, qué hubo que improvisar
5. **Lecciones de timing/workflow** — tiempos reales medidos vs estimados
6. **Para el próximo viaje** — checklist de "no olvidar"
7. **Fixes candidatos** — qué deberían arreglar futuras sesiones (alimenta `docs/meta/FUTURE_IMPROVEMENTS.md`)

---

## Hard-stops del flujo

| Punto | Condición | Efecto |
|---|---|---|
| Fase 5 | story_report sección 12 `aprobado: false` | `build_paper_edit.py` exit 3 |
| Fase 7 | paper_edit no aprobado | warning (no bloquea) |
| Fase 7 | cualquier G1-G7 falla | exit 1, mostrar fix |
| Fase 7 | G7 con clip risky sin mute | bloquea — copyright/marca |
| Fase 9 | `validate_render` drift >2s | no avanzar a Fase 10 |
| Fase 11 | `validate_upload_readiness` cualquier FAIL | exit 4, no subir |

---

## Pausas humanas obligatorias

| Fase | Tarea | Tiempo |
|---|---|---|
| 0 | Brief editorial | 5-10 min |
| **4** | **Story report (las 12 secciones)** | **20-40 min** |
| 5 | Paper edit (revisar beats) | 5 min |
| 6 | Corregir excepciones de roles | 15 min |
| 8 | Preview rough cut | 5 min |
| 11 | Watch final + checklist humano | 10 min |

**Total**: ~50-75 min de atención real.

---

## Taxonomía editorial (14 roles)

Campo `rol_editorial` en `clip_annotation.yaml.clips[X]`. Pre-clasificado por
`propose_clip_roles.py`, corregido manualmente solo en excepciones.

| Rol | Para qué |
|---|---|
| `hook` | clip que detiene el scroll en primeros 5s |
| `contexto` | ubica al espectador (de dónde, a dónde) |
| `salida` | arranque del viaje |
| `ruta` | avance, transición entre lugares |
| `paisaje_premium` | wide largo para respiración / cold-open contemplativo |
| `problema_tecnico` | mecánico, ruta cerrada, clima — sube tensión |
| `momento_humano` | encuentros, conversación, reacción genuina |
| `humor_caida` | risa, caída chistosa, momento espontáneo |
| `offroad` | trillo / barro / cruce de río / técnica |
| `climax` | el UNO más fuerte del viaje |
| `payoff` | llegada / vista que cierra emocional |
| `cierre` | outro corto (<60s) |
| `broll` | relleno útil, cubre cortes |
| `descarte` | no usar / usar mínimo |

---

## Qué viene del repo · qué fueron decisiones nuevas

| Pieza | Fuente |
|---|---|
| Pipeline 10+ fases | `docs/COMO_HACER_UN_VIDEO.md` (playbook histórico) |
| Topología `projects/<viaje>/`, hardlinks, defaults | `AGENTS.md` (canonical) / `CLAUDE.md` (Claude Code add-on) + `docs/PREFERENCES.md` |
| Inputs/outputs/deps por script | `scripts/manifest.yaml` |
| Norte editorial canal | `docs/OBJETIVO.md` |
| `pretrip_brief`, `clip_summary`, `score_hook_strength`, `suggest_titles`, `callback_finder`, `validate_broll`, `build_highlight_intro`, `validate_upload_readiness`, `youtube_metrics_import`, `feedback_loop_adjust` | Ya existían |
| **Story report (12 secciones)** | Spec del usuario en sesión 2026-05-28 + `build_story_report.py` (nuevo) |
| **Paper edit + hard-stop aprobación** | `build_paper_edit.py` (nuevo) |
| **Retention gates G1-G6** | Auditoría externa AI (citada por usuario) + implementación en `validate_pacing.py` |
| **G7 audio safety + `detect_risky_audio`** | Ajuste del usuario sesión 2026-05-28 |
| **14 roles editoriales + `propose_clip_roles`** | Diseño nuevo en `templates/clip_annotation.yaml` + script |
| **`mark_vertical_candidates`** | Nuevo (Shorts marcados en Fase 3 vs opt-in tardío) |
| **`detect_human_moments`** | Nuevo (lo que adrenaline no captura) |
| Re-framing Fase 4 como decisión editorial principal | Ajuste del usuario sesión 2026-05-28 |

---

## Comando de referencia (end-to-end)

```bash
# Fase 0
python scripts/new_project.py <viaje>
python scripts/pretrip_brief.py <viaje> --ruta "A → B"

# Fase 1 (hardlink desde tu dump)
# os.link de cada .MP4 / .LRV a projects/<viaje>/raw/

# Fase 2
python scripts/build_proxies.py --dir=projects/<viaje>/raw

# Fase 3
PROJ=projects/<viaje>
for s in inventory detect_rotation detect_orientation_cv orientation_combine \
         extract_gps_batch geocode_route whisper_batch analyze_intensity \
         score_adrenaline score_cinematic score_story \
         mark_vertical_candidates detect_human_moments detect_risky_audio; do
  python scripts/${s}.py $PROJ
done

# Fase 4 (decisión editorial principal) ⏸️
python scripts/build_story_report.py <viaje>
# editar manualmente sección 12, aprobado: true

# Fase 5 ⏸️
python scripts/build_paper_edit.py <viaje>
# revisar beats, approved: true

# Fase 6
python scripts/propose_clip_roles.py <viaje>
python scripts/build_annotation_draft.py $PROJ
python scripts/clip_summary.py <viaje> --generate
# editar excepciones
python scripts/clip_summary.py <viaje> --merge
python scripts/clip_annotation_to_timeline.py $PROJ
python scripts/build_highlight_intro.py $PROJ --write
python scripts/music_scheduler.py <viaje> --write
python scripts/sfx_mapper.py <viaje> --write
python scripts/snap_sfx_to_beats.py <viaje> --write
python scripts/assign_ambient_track.py <viaje> --write
python scripts/auto_mark_ken_burns.py <viaje> --write

# Fase 6b OPENING_90S_PRO
python scripts/build_highlight_intro.py <viaje> --cuts 8 --cut-duration 1.2 --write --force
python scripts/auto_populate_overlays.py $PROJ/work/timeline_v3_<viaje>.json
python scripts/score_hook_strength.py <viaje> --verbose

# Fase 7
python scripts/validate_pacing.py $PROJ/work/timeline_v3.json

# Fase 8 (preview) ⏸️
python scripts/render_v3.py $PROJ/work/timeline_v3.json --proxy

# Fase 9
python scripts/render_v3.py $PROJ/work/timeline_v3.json --target=youtube
python scripts/validate_render.py $PROJ/output/vlog_v3_*.mp4

# Fase 10
python scripts/generate_srt.py $PROJ/work/timeline_v3.json
python scripts/generate_thumbnail_variants.py $PROJ
python scripts/generate_final_thumbnail.py $PROJ
python scripts/auto_reframe_shorts.py $PROJ/output/vlog_v3_*.mp4
python scripts/generate_youtube_description.py $PROJ

# Fase 11
python scripts/validate_upload_readiness.py <viaje>
```

---

**Versión**: 2026-05-28
**Próxima revisión**: cuando se cambien fases o se agreguen gates.
**Mantenedor**: el repo. Cuando una sesión cambia algo del flujo, actualizar
ESTE doc + el playbook + manifest.yaml + status.yaml del proyecto activo.
