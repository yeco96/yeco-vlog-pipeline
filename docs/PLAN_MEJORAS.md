# PLAN_MEJORAS — Cerrar la brecha audit → norte editorial

> 📝 **Nota (2026-05-28)**: el proyecto `montana/` mencionado en este doc
> fue renombrado a `DeLaMontana_alPacifico/`. Donde leas "montana", el
> path actual es `projects/DeLaMontana_alPacifico/`.

Generado 2026-05-28 a partir del audit de los 47 videos publicados de
@yecoCR y de la lectura completa de `scripts/render_v3.py` +
`scripts/manifest.yaml` + las cuatro `projects/<viaje>/` activas.

Norte: `docs/OBJETIVO.md` (no se toca).
Defaults técnicos: `docs/02_PREFERENCES.md` (corregido hoy — ver § "Anexo:
correcciones a 02_PREFERENCES").

---

## 0. DECISIONES BLOQUEANTES (requieren al usuario)

Cosas que no puedo decidir solo y que congelan acciones río abajo.

| # | Qué | Por qué bloquea | Opciones |
|---|---|---|---|
| B1 | **¿Cuál es realmente el "viaje activo Los Santos → Puriscal 25 min"?** | El prompt lo describe así, pero `projects/montana/status.yaml` lo marca `stage: published` con render de 12.6 min (v5 publicado). Las tres opciones pendientes son providencia_v3 (Tarrazú → Providencia de Dota, 11.6 min, no es Puriscal), quepos_2025-06-22 (Tarrazú → Quepos, 11.4 min, no menciona Puriscal), y poas_v3. **Ninguno está a 25 min**. | a) Re-edit montana extendido a 22-25 min (los 71 raw clips dan; el v5 sólo usa 39). b) Renombrar y proponer otro viaje. c) Confirmar que el "single 25 min" es un objetivo a futuro, no algo ya cortado. |
| B2 | **Conectar YouTube Studio para llenar las métricas "desconocido" de OBJETIVO § 1** | Sin retention real no se puede medir si las mejoras funcionan. Hoy estamos optimizando a ciegas. | Pedir al usuario que conecte la API o exporte el CSV de YouTube Studio (Analytics → Audience → Retention). |
| B3 | **Aceptar que hoy NO se renderiza minimap ni drone-fake Ken Burns** | Están marcados ✅ en `02_PREFERENCES.md` pero no existen en `render_v3.py`. Hay que decidir: a) implementarlos antes del próximo render, b) bajarlos a "pendiente v3.1" y publicar sin ellos, c) sustituirlos por workflow manual (snapshot Google Maps + insertarlo como clip estático en el timeline). | Por defecto en este plan asumo c (workflow manual, low-cost) hasta que se priorice implementar. |

---

## 1. Resumen ejecutivo del audit (verificado)

Lo que **confirmé** mirando los artefactos directamente (no me creí los hallazgos de entrada — los re-verifiqué):

1. **NINGUNO de los 3 hits descargados tiene chapters YouTube**. Verificado leyendo `chapters` field en los 3 `.info.json` (= `None`).
2. **Los 3 hits tienen tags casi idénticos** copy-paste del 2021 (`crf230, honda, gopro, suzuki, virata`) — el video de Nicoya, que es 4Runner overlanding, tiene como tag principal `crf230` y `honda`. YouTube castiga eso.
3. **Los 3 hits tienen ~83-95 hashtags en descripción** (verificado contando `#` en `info.json/description`).
4. **Solo nicoya 2024 tiene overlays de lugar + hora** (`12:20 PM · Río Ario`, `Mirador Playa Carrillo`, `PAPAGAYO - PLAYA PANAMA`). Hotel 2025 y 7zero1 2021 son 100% POV sin texto en pantalla. Verificado en los 3 contact sheets.
5. **Apertura sin cold open dramático**: nicoya empieza ~17.5s con narración descriptiva "12 mediodía estamos en nosara", 7zero1 abre con 11s de [Música] luego presentación calmada. Hotel sin VTT, no validable.
6. **Hipótesis confirmada**: el formato moto-only restringe el b-roll. Nicoya tiene variedad enorme (4Runner exterior, sombras, señalética, atardeceres) — los otros dos son POV chin mount 100%.
7. **Ningún video usa pull-quotes en pantalla** en los frames de los contact sheets.
8. **Branding PIP nombre+cara**: 7zero1 2021 sí tiene PIP con "Yeco" arriba a la izquierda en el intro. Hotel 2025 y nicoya 2024 lo eliminaron. Inconsistente.

Lo que **descubrí investigando** y no estaba en el prompt:

- Las 4 timelines de viajes activos (montana v5, providencia, quepos, poas) están **TODAS bajo objetivo de duración**: 8.7–12.6 min. Objetivo es 22–30. Cerrar esa brecha es la decisión editorial más urgente, y `OVERNIGHT_REPORT.md` ya tiene candidate cuts (`timeline_v3_proposed_25min.json` para providencia, `timeline_v3_auto.json` para quepos) listas para iterar.
- Los 4 timelines tienen **0 SFX events**, **0 ambient_track**, **0-3 stats overlays**, **1 timestamp** total en cada uno (en el primer clip nomás). El pipeline soporta eso — está vacío en la annotation. Hay que **rellenar la annotation**, no codear.
- `montana/work/timeline_v3.json` (el "canonical" según el README) **apunta a `output: vlog_v3_Providencia.mp4`** — el field quedó copiado de otra plantilla. El usuario lo renderizó como v5 por encima, pero el `v3` está roto como referencia.
- **Música re-usada con sentido**: el v5 de montana usa `05_main_alive.mp3` dos veces en horarios distintos (intro + cap medio) — patrón sano para el "documental itinerario".
- El `analyze_intensity` corrido overnight ya tiene 4 candidate climaxes auto-detectados (providencia=GX013962 matchea el humano). Tenemos data para llenar `pull_quote` y `stats` automáticamente, no hace falta inventar.

---

## 2. Brecha render_v3 vs 02_PREFERENCES (la oportunidad concreta)

Auditado leyendo `scripts/render_v3.py` línea por línea contra el "✅ aplicar siempre" de `02_PREFERENCES.md`.

| # | Tier feature | En el doc | En el código | Brecha |
|---|---|---|---|---|
| #1 | J-cuts audio | ✅ siempre | ❌ no existe. Sólo hay `audio_extend` que **pad-ea** silencio al final, no anticipa audio del clip siguiente. | **Real** — código necesita feature nueva |
| #2 | Crossfade xfade entre actos | ✅ siempre | ❌ Concat es duro (`concat=n=...`). El xfade entre tracks de música sí existe (`acrossfade`), no entre clips de video. | **Real** — código necesita feature |
| #3 | Music drops | ✅ siempre | ✅ via `music_schedule` con volume=0 en segmentos | OK si la annotation lo carga. **Sólo poas tiene `music_schedule:True`.** Los otros 3 timelines no lo usan. |
| #4 | Speed ramps | ✅ siempre | ✅ via `clip.speed` | OK, montana usa 4 ramps |
| #5 | Timestamps | ✅ siempre | ✅ via `clip.timestamp` | **Solo 1 timestamp** en cada timeline. Feature ok, annotation pelada. |
| #6 | Chapters YouTube | ✅ siempre | ✅ via segunda pasada `add_chapters_metadata` | OK donde se usa |
| #7 | Minimap | ✅ selectivo | ❌ no existe pipeline. `build_route_map.py` produce HTML interactivo, no PNG overlay. | **Real** — feature falta |
| #8 | Stats overlay | ✅ selectivo | ✅ via `clip.stats` | OK pero **2-8 usos** por video. Subutilizado. |
| #9 | SFX pack | ✅ siempre | ✅ via `timeline.sfx[]` (delay + amix) | **0 SFX events** en los 4 timelines. Feature lista, data vacía. |
| #11 | Pull-quotes | ✅ siempre | ✅ via `clip.pull_quote` + `quote_start/end` | OK (8-20 por video) |
| #12 | Question hook intro | ✅ siempre | Indirecto via `title` overlay en primer clip | Funcional. No hay primitive específica para "pregunta sostenida 4-5s" — se hace con `title` largo |
| #15 | Cold open dramático | ✅ siempre | Parcial: `mute_audio` flag silencia. No hay "corte a negro" después del cold open. | **Parcial** — falta cortar a negro al pasar de cold open a intro |
| #16 | Callbacks narrativos | ✅ siempre | Implícito (el editor humano reusa el mismo clip al final). No hay validador. | OK editorial, sin chequeo automático |
| #17 | Drone-fake Ken Burns | ✅ siempre | ❌ no existe. Ningún `zoompan` en render_v3.py | **Real** — feature falta |
| #18 | Cultural moments | ✅ siempre | Editorial, no técnica. Detectable por regex slang en transcripts (score_story lo hace overnight). | OK |

**Resumen**:
- **5 features marcadas ✅ que NO están en código**: #1 J-cuts, #2 Xfade entre actos, #7 Minimap, #17 Drone-fake Ken Burns, #15 (parcial)
- **5 features OK en código pero subutilizadas en annotation**: #3 music_schedule, #5 timestamps, #8 stats, #9 SFX, #11 cuando hay (en quepos casi no hay)
- **6 features OK end-to-end**: #4 speed ramps, #6 chapters, #11 pull-quotes (donde hay), #12, #16, #18

---

## 3. Top 8 mejoras ordenadas por ROI (impacto / esfuerzo)

Numeradas por orden de ejecución. Cada una pisa una causa concreta del audit.

### M1 — Chapters YouTube + descripción limpia (1.5 h · ROI altísimo)

**Problema**: Los 3 hits no tienen chapters. `OVERNIGHT_REPORT.md` y `02_PREFERENCES` lo marcan como gratis. YouTube data pública: +15-20% retention.

**Qué hacer**:
- Sobre los 4 viajes activos (montana, providencia, quepos, poas) confirmar que el `chapters[]` del timeline está poblado (montana=17, providencia=8, quepos=8, poas=8). Verificado: están.
- Modificar `scripts/generate_youtube_description.py` para que **NO** vuelque los 80 hashtags genéricos. Política nueva: máximo 5 hashtags top relevantes al video específico, todos los demás van fuera (no se publica como hashtag).
- Quitar el copy-paste de tags `crf230, honda, suzuki, virata` cuando el video es de moto-aventura sin esos vehículos. Generar tags desde `geocode.json` + el tipo de viaje (`tipo: moto-aventura | special`).

**Toca**: `scripts/generate_youtube_description.py`, `docs/09_PUBLISHING_PLAYBOOK.md`.

**Métrica de éxito**: Cuando se publique el próximo vlog, retention a los 30s debe ser ≥70% (vs lo que reporte YouTube Studio en los anteriores).

---

### M2 — Llenar `clip.timestamp` y `clip.stats` en los timelines pendientes (3 h · ROI alto · cero código)

**Problema**: feature implementada, datos vacíos. Solo 1 timestamp y 2-8 stats por video. Nicoya (el hit de 17K) lo hace constantemente.

**Qué hacer**:
- Cada vez que cambia de capítulo (chapter), agregar `timestamp` en el primer clip de ese capítulo. Formato: `"8:53 AM · LOS SANTOS"`. La hora real sale de `creation_time` (ffprobe), el lugar del `geocode.json` por clip.
- Agregar `stats` en 4-6 momentos clave del video: reveal del destino, climax, outro. Formato: `"234 KM · -1,500 MSNM"` o `"4:30 PM · Día 1"`. Datos en `work/gps_track.json`.
- Idealmente crear un script `scripts/auto_fill_timestamps_stats.py` que tome `timeline.json + geocode.json + gps_track.json` y devuelva el timeline patcheado. Es 1 script de ~80 líneas — alto leverage.

**Toca**: `projects/<viaje>/work/timeline_v3.json` (cada uno), opcionalmente nuevo script.

**Métrica**: Antes de publicar cualquier viaje activo, contar `timestamp` y `stats` populados. Norte: ≥1 timestamp por chapter, ≥4 stats por video.

---

### M3 — Llenar `timeline.sfx[]` con un pack base (2 h · ROI alto · cero código)

**Problema**: 0 SFX events en los 4 timelines activos. `render_v3` los soporta perfectamente con `adelay + amix`. Es bajar 6-8 wav de Pixabay y citar el `at:` en segundos.

**Qué hacer**:
1. Bajar a `sfx/` los stems base: `whoosh.wav` (transición de capítulo), `impact_bass.wav` (caída/momento dramático), `ding.wav` (arrival mar), `motor_rev.wav` (extraído de propios clips), `swoosh_low.wav` (cierre de capítulo).
2. Por cada xfade de capítulo (en `chapters[]`) agregar 1 `whoosh` en `timeline.sfx[]` con `at: <chapter_start_seg>`. Audio 0.6.
3. En el climax (clip con `mute_audio:true` o `speed:0.5`) agregar 1 `impact_bass`.
4. En el reveal del mar/destino agregar 1 `ding`.

**Toca**: nuevo dir `sfx/` (existe pero vacío con readme), 4 `projects/<viaje>/work/timeline_v3.json`.

**Métrica**: ≥6 SFX events por video. A/B oído (¿se siente más profesional?).

---

### M4 — Extender duración a 22-30 min (4-8 h por proyecto · ROI muy alto)

**Problema**: 7 de top-10 hits son >25 min. Los 4 viajes activos están en 8.7-12.6 min. Hay material (top-15 NO en timeline: 13 providencia, 10 quepos). El overnight ya generó `timeline_v3_proposed_25min.json` para providencia.

**Qué hacer**:
- Providencia: revisar `timeline_v3_proposed_25min.json` (14.8 min) vs `timeline_v3_auto.json` (16.5 min). Pick uno como base, agregar 5-7 min más de segmentos de clips marcados como `cultural_moment` o `wide_paisaje` en la annotation.
- Quepos: usar `timeline_v3_proposed_25min.json` o equivalente; necesita además **marcar climax explícito** (validator lo señala).
- Poas: hacer pull-quotes naturales primero (ver M6) y después extender.
- Montana ya publicado (12.6 min) — no re-tocar a menos que B1 confirme re-edit.

**Toca**: timelines per proyecto.

**Métrica**: duración final entre 22-30 min, validate_pacing limpio (sin valle de aburrimiento >90s).

---

### M5 — Default Shorts ×2 por viaje (4 h · ROI medio)

**Problema**: hoy se rinde 1 Shorts por viaje. OBJETIVO § 1 quiere **2 Shorts** (highlight + gancho). `build_shorts_timeline.py` ya existe.

**Qué hacer**:
- Modificar `scripts/build_shorts_timeline.py` para que genere 2 timelines por viaje:
  - `shorts_highlight.json` (60-75s, mejor momento de adrenalina del `adrenaline.json`)
  - `shorts_hook.json` (45-60s, micro-conflicto/curiosity gap de la transcripción)
- Cada uno se rinde con `render_v3.py --target=shorts`.
- Actualizar `docs/COMO_HACER_UN_VIDEO.md` para reflejar el ×2.

**Toca**: `scripts/build_shorts_timeline.py`, `docs/COMO_HACER_UN_VIDEO.md`.

**Métrica**: en cada `projects/<viaje>/output/` debe haber ≥2 `*_SHORTS_<n>.mp4`.

---

### M6 — Pull-quotes naturales (re-trabajo poas) (3 h · ROI alto editorial)

**Problema**: poas tiene pull-quotes marcadas como rechazadas por robóticas. Memoria `feedback_pull_quotes.md` ya lo capturó. Criterio: literal del transcript, sentence case, máx 1 cada 90s, acento tico verificado.

**Qué hacer**:
- Re-transcribir clips clave de poas con `whisper_retranscribe_largev3.py` (medium dejó "qué chica" en vez de "qué chiva").
- Re-armar las 8 pull-quotes con regex de score_story extendida (overnight lo hizo).
- Cap a máx 1 cada 90s. En un vlog 22 min eso son ~14 pull-quotes máx — ya estamos bien debajo en cantidad, hay que mejorar calidad.

**Toca**: `projects/poas_v3/work/timeline_v3_poas.json`, `whisper_retranscribe_largev3` corrida selectiva.

**Métrica**: revisión manual del usuario sin frases en MAYÚSCULAS, sin parafraseo, sin >1 cada 90s.

---

### M7 — Thumbnails con cara + texto 3 palabras (3 h · ROI medio-alto)

**Problema**: `02_PREFERENCES § Defaults SIN preguntar` dice "extraigo 16 best-of y elijo el #3 (suele ser dos motos en off-road)". OBJETIVO § 6.5 dice "thumbnail con cara + texto 3 palabras" (estilo Lexie Limitless / Pows Around The World). Inconsistencia.

**Qué hacer**:
- Modificar `scripts/build_thumb_bestof.py` para que **priorice frames con cara detectable** (cv2.CascadeClassifier sobre los 16 candidatos) + selfie del rider con paisaje atrás.
- Modificar `scripts/generate_final_thumbnail.py` para que el texto default sea de **3 palabras grandes** en lugar del actual `<KM> KM EN MOTO`. Ejemplo: `ME CAI`, `NO LOGRAMOS`, `MUCHO MIEDO`.
- Generar 5 variantes con `generate_thumbnail_variants.py` y dejar que el usuario elija.

**Toca**: `scripts/build_thumb_bestof.py`, `scripts/generate_final_thumbnail.py`, `docs/02_PREFERENCES.md` § Defaults.

**Métrica**: CTR thumbnail ≥6% (norte OBJETIVO § 1).

---

### M8 — Implementar (o bajar a "v3.1 backlog") las 4 features faltantes del render (esfuerzo variable · ROI mediano)

**Problema**: 5 features marcadas ✅ en `02_PREFERENCES` no existen en código. Hay dos caminos: implementarlas o ser honestos en el doc.

**Recomendación conservadora**: bajar a "v3.1 backlog" hoy (lo hice en el anexo) **y** estimar implementación para priorizar a futuro.

| Feature | Implementación estimada | Sustituto manual mientras |
|---|---|---|
| #1 J-cuts video↔audio | 6 h. Cambiar concat a método con desfase audio per-clip. Riesgo: aumenta complejidad del filter_complex que ya roza 32K chars. | (ninguno) |
| #2 Xfade entre capítulos | 4 h. Reemplazar concat duro por `xfade=duration=1:offset=...` entre capítulos del timeline. | (ninguno) |
| #7 Minimap PNG overlay | 8 h. Generar 4-6 PNG por viaje desde `gps_track.json` (folium → screenshot Selenium o staticmap), insertarlos como inputs en `render_v3` con `overlay=W-w-20:20:enable='between(t,X,Y)'`. | Snapshot de Google Maps satelital, agregarlo como **clip estático** de 4-5s en el timeline (no overlay). Workflow editorial sin código. |
| #15 Cold open completo (corte a negro) | 3 h. Después del primer clip con `mute_audio:true` insertar un clip artificial negro de 0.5s antes del intro. | Marcar el primer clip con `mute_audio:true` (ya soportado) — ya es 70% del beneficio. |
| #17 Drone-fake Ken Burns | 2 h. Sumar `zoompan=z='min(zoom+0.0015,1.3)':d=125:s=1920x1080` cuando `clip.ken_burns:true`. Bajo riesgo. | (ninguno) |

**Prioridad sugerida si se decide implementar**: #17 (2h, claro impacto visual) > #2 xfade (4h, edita la sensación pro) > #7 minimap (8h, pesado pero diferenciador) > #15 (3h, dropdown nicho) > #1 J-cuts (6h, alto riesgo filter chain).

---

## 4. Acción inmediata sobre el viaje activo

Sin B1 resuelto, asumo conservador que **providencia_v3** es el más cercano a publicar (renderizado 2026-05-24, falta validar VLC + extender, no publicado todavía). Si B1 confirma que el "Los Santos → Puriscal" es otro, sustituir el nombre pero el plan se mantiene.

**Antes de publicar providencia_v3** aplicar en orden:

1. **M1** — confirmar chapters[] presentes (sí, 8), regenerar `youtube_description.txt` con la nueva política de hashtags (max 5).
2. **M4** — pasar de `timeline_v3.json` (11.6 min) a `timeline_v3_proposed_25min.json` o `_auto.json` como base. Iterar in/out con el editor humano para llegar a 22-25 min.
3. **M2** — rellenar timestamps (al menos 1 por capítulo, son 8) y stats (4-6). Usar `geocode.json` y `gps_track.json` que ya están en `work/`.
4. **M3** — bajar 6 SFX a `sfx/` y agregar 4-6 `sfx` events al timeline (transición capítulos + climax).
5. **M5** — generar `shorts_highlight.json` y `shorts_hook.json` desde el timeline final.
6. **M7** — re-generar thumbnail con cara + texto de 3 palabras.
7. **Re-render full** una sola vez al final.

**NO aplicar todavía a providencia**: implementación de features faltantes (M8). Eso es para vlogs futuros.

---

## 5. Conflictos con OBJETIVO a revisar con usuario

- Ninguno crítico. OBJETIVO.md está sobrescribiendo correctamente la duración (22-30 vs 12-16). Las decisiones de section §4 son coherentes con todo lo encontrado.
- Una pequeña inconsistencia: OBJETIVO § 6.5 pide "thumbnail con cara + texto 3 palabras" y `02_PREFERENCES § Defaults SIN preguntar` mantiene "16 best-of, elegir #3" + `<KM> KM EN MOTO`. Se corrigió hoy en `02_PREFERENCES` para alinear con OBJETIVO (ver anexo).

---

## 6. Anexo — correcciones a `docs/02_PREFERENCES.md`

Se cambió hoy (2026-05-28) para que el doc **refleje el código real**, no aspiraciones. Las features que están aspiradas pero no existen se bajan a un bloque "Pendiente render v3.1". Las que están vacías por annotation (no por código) quedan ✅ con una nota explícita.

Diff conceptual:
- § Tier improvements aplicar: separar en 3 sub-listas (`código + data OK`, `código OK pero rellenar annotation`, `pendiente render v3.1`).
- § Defaults SIN preguntar: corregir thumbnail default a "cara + texto 3 palabras".

---

## 7. Bugs/inconsistencias menores detectadas (no urgentes)

| # | Bug | Path | Severidad |
|---|---|---|---|
| 1 | `projects/montana/work/timeline_v3.json` tiene `output: vlog_v3_Providencia.mp4` (copiado de plantilla, nunca corregido). | `projects/montana/work/timeline_v3.json` línea con `"output"` | Bajo (no es el canonical, v5 publicado lo evita) |
| 2 | Tags genéricos copy-paste en `generate_youtube_description.py` | `scripts/generate_youtube_description.py` (a inspeccionar) | Medio (afecta SEO en cada publicación) |
| 3 | `02_PREFERENCES.md` lista #17 Drone-fake Ken Burns como ✅ siempre, pero no existe `zoompan` en render_v3.py | `docs/02_PREFERENCES.md` | Bajo (cubierto por anexo de esta entrega) |
| 4 | `snap_timeline_to_beats` con tolerance 0.4s sólo snappea 10/29 en providencia | overnight report ya lo marca | Bajo |
| 5 | `analyze_intensity` no tiene version stamp → cache no invalida | overnight report ya lo marca | Bajo |
| 6 | Manifest declara `build_route_map` como output de "mapa", pero su output es HTML interactivo, no PNG overlay — no encaja con el #7 Minimap del Tier System | `scripts/manifest.yaml` + `docs/05_TIER_SYSTEM.md` | Bajo (cosmético) |

---

## 8. Mapa de tareas a commitear hoy

Trabajo de este agente en esta sesión:

- ✅ Creado `docs/PLAN_MEJORAS.md` (este archivo).
- ✅ Corregido `docs/02_PREFERENCES.md` § Tier improvements + § Defaults SIN preguntar (anexo § 6).

NO se modifica:
- `docs/OBJETIVO.md` (norte, prohibido tocar)
- ningún timeline (cambios editoriales son del usuario)
- ningún script (sólo análisis + plan)

Commit sugerido (estilo del repo, 1-2 líneas en español):
```
Agrega PLAN_MEJORAS y alinea 02_PREFERENCES con código real de render_v3
```
