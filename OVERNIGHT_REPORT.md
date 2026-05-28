# Overnight Report — Validación pipeline creativo

_Generado autónomamente durante la noche del 2026-05-28 → 2026-05-29.
Estado: 16 commits encima del baseline (`64a3f6c` Estructura inicial)._

## TL;DR

**El sistema de scoring multi-dimensional funciona y agrega valor real.**

- ✅ Identifica el clip climax como top adrenaline (GX013962 "Cuidado choca" en providencia)
- ✅ Distingue 3 dimensiones independientes (adrenaline ≠ cinematic ≠ story → señales no redundantes)
- ✅ Encuentra clips que la curaduría humana omitió (13 en providencia, 10 en quepos)
- ✅ Confirma que el cut actual NO tiene relleno (0 clips weak en ambos proyectos)
- ✅ `validate_pacing` extendido detecta dialogue density, road repetition, overlay overload, payoff position
- ✅ Multi-dim gems (clips fuertes en 2+ dimensiones) son señal real: 8 en providencia, 9 en quepos
- ⚠️ Bug menor en `snap_timeline_to_beats` con music_schedule vacío (FIXED) — ahora snappea 10/29 clips en providencia
- ⚠️ Data integrity issue en `projects/montana/raw/`: los clips no matchean transcripts (issue heredado de cleanup previo, fuera de scope nocturno)

## Crítico — OBJETIVO.md cambió duración target

El otro agente publicó `docs/OBJETIVO.md` el 2026-05-28 con auditoría real del canal:

- **Duración default 22-30 min** (NO 12-16 como pensábamos). 7 de top-10 hits del canal son >25 min.
- **Hits geográficos**: Nicoya 17K, Hotel Río Negro 12K, Osa 6K. Los Santos es 60% del catálogo pero techo de views está afuera.
- **Micro-conflictos en títulos**: "me caí", "no logramos", "me dio miedo" — NO épica.
- **Engagement 5-8% likes/views** (alto vs 1-3% promedio). Audiencia chica fiel.
- Calidad sobre frecuencia: 1 vlog largo cada 3-4 semanas + 2 Shorts.

**Implicación para providencia y quepos**: ambos están en 11.5 min. **OBJETIVO sugiere extenderlos a 22-30 min** antes de subir. Hay material disponible (cada proyecto tiene clips top que no están en cut).

Actualicé `score_story.py` para incluir el slang tica documentado en OBJETIVO (`pura vida`, `diay`, `tuanis`, `qué chiva`, `mae`, etc.) más micro-conflictos. Esto refuerza la detección de "voz auténtica del canal".

## Validación end-to-end (providencia_v3)

### Datos
- 54 clips, 11.6 min cut actual (30 en timeline)
- analyze_intensity completo (visual_metrics agregadas, 54/54 JSONs)
- adrenaline.json (100 segments), cinematic.json (100), story.json (30)
- timeline_v3_snapped.json generado (10 snaps a beat)
- EDITORIAL_REVIEW.md generado

### Top por dimensión
| | Adrenaline | Cinematic | Story |
|---|---|---|---|
| #1 | GX013962 (climax "cuidado choca") | GX013971 (paisaje 1794m) | GX013981 (batería, narración) |
| #2 | GX013969 (taller "Vamos al Cielo") | GX013962 (climax también visual) | GX013964 (preparing moto) |
| #3 | GX013950 ("Hola ma") | GX013970 (montaña 1794m) | GX013967 (foto con gata) |

**Las 3 dimensiones rankean diferente** → señal no redundante, justifica el split.

### Multi-dim gems (top-10 en >=2 dimensiones)
- 4 clips son TOP en LAS 3 dimensiones: **GX013970, GX013969, GX013950, GX013949** — todos ya en timeline ✓
- 3 clips son ADR+CIN: GX013961, GX013971, GX013962 — todos en timeline ✓
- 1 clip es CIN+STO **NO** en timeline: **GX013967** ← oportunidad clara

### Validación pacing
- Dialogue density: 74% (sweet spot 20-85%) ✓
- Road repetition: ✓ sin runs
- Overlay overload: ✓ sin saturación
- Payoff position: ✓ GX013962 marcado climax detectado en 73% y 78% del video — rango ideal (55-85%)
- Gaps base: 25 detectados >12s — material para reducir

## Validación end-to-end (quepos_2025-06-22)

### Datos
- 39 clips, 11.4 min cut actual (27 en timeline)
- analyze_intensity completo (39/39 JSONs)
- Todos los scores generados + EDITORIAL_REVIEW.md

### Top por dimensión
| | Adrenaline | Cinematic | Story |
|---|---|---|---|
| #1 | GX013893 (carretera) | GX013913 (paisaje) | GX013910 ("años de no pasar") |
| #2 | GX013888 | GX013903 | GX013896 ("alzorropanda") |
| #3 | GX013912 | GX013893 | GX013913 |

**Adrenaline máximo en quepos = 34.9** (vs providencia 53.9). Validación: quepos ES un viaje meditativo per memoria — sin caída ni climax marcado — y el score lo refleja. **Esto es señal correcta**, no bug.

### Multi-dim gems
- 9 gems detectados, todos ya en timeline ✓ — la curaduría humana es sólida

### Pacing
- 0 weak clips en timeline ✓
- Faltan climax explícitos (quepos timeline NO tiene `act:climax`) — el validator lo reporta. Sin climax marcado, el algoritmo de YouTube y el video pierden estructura narrativa.

## Patrones cross-project

| Métrica | Providencia | Quepos | Lectura |
|---|---|---|---|
| Multi-dim gems | 8 | 9 | Sistema es estable cross-project |
| Weak en timeline | 0 | 0 | Curaduría humana ya filtra bien |
| Top-15 NO en timeline | 13 | 10 | Hay material para extender 25 min |
| Climax marcado | 2 (GX013962) | 0 | Quepos necesita marcar climax |
| Dialogue density | 74% | 58% | Ambos en sweet spot |
| Gaps >12s | 25 | 25 | Patrón similar |
| Duración actual | 11.6 min | 11.4 min | **Bajo el target OBJETIVO (22-30)** |

## Stretch to 25 min — propuesta concreta

### Providencia: clips a evaluar para agregar (priorizado)

Para subir de 11.6 → 25 min necesitamos ~13 min más (~13-15 clips de ~50-60s cada uno).

**Multi-dim gem NOT en timeline (1)**:
- `GX013967.MP4` (CIN + STO) — foto con la gata, valor narrativo + visual

**Story heavy NO en timeline (8)** — refuerzan voz tica auténtica:
- `GX013981.MP4` (score 82.7) — batería de la cámara, micro-conflicto técnico
- `GX013964.MP4` (80.9) — preparing moto
- `GX013956.MP4` (63.2) — "no sé qué le está pasando a la cámara" (drama técnico)
- `GX013958.MP4` (60.0) — "¿qué está pasando?" (reacción)
- `GX013960.MP4` (60.0) — "¿me está lloviendo?" (clima)
- `GX013975.MP4` (59.6) — "¡Dale!" (momento drama)
- `GX013986.MP4` (63.4) — más voz post-evento

**Cinematic NO en timeline (3)**:
- `GX013942.MP4`, `GX013948.MP4` — paisajes wide
- `GX013967.MP4` — ya mencionado arriba

**Adrenaline NO en timeline (2)**:
- `GX013954.MP4`, `GX013978.MP4` — picos secundarios de movimiento/voz

### Quepos
- Igual ejercicio en `projects/quepos_2025-06-22/work/EDITORIAL_REVIEW.md`
- Adicional: MARCAR `act:climax` en el clip de mayor adrenaline (GX013893) o el más narrativo (GX013910) para que validate_pacing tenga referencia

## Trabajo hecho durante la noche (16 commits encima de baseline)

| Categoría | Items |
|---|---|
| Refactor base | 10 scripts ahora aceptan `project_dir` arg |
| Scoring nuevo | `score_cinematic.py`, `score_story.py` (genéricos parametrizados) |
| Beat-snap | `snap_timeline_to_beats.py` (con fix de mapeo de tracks) |
| Validation extendido | `validate_pacing.py` + 4 chequeos creativos (dialogue, road, overlay, payoff) |
| Cross-reference | `build_creative_summary.py` (genera `EDITORIAL_REVIEW.md` por proyecto) |
| Visual metrics | `analyze_intensity.py` ahora computa brightness/contrast/saturation/edge/sky_ratio |
| Markdown reports | `score_cinematic.py` + `score_story.py` generan `*_score_top.md` legibles |
| Tica regex | `score_story.py` integra slang tica de OBJETIVO.md |
| Datos providencia | analyze_intensity + 3 scores + summary + snap |
| Datos quepos | analyze_intensity + 3 scores + summary |

## Pendientes / próximos pasos sugeridos

### Inmediato (cuando despiertes)
1. **Decidir si extender providencia a 25 min** — la propuesta arriba lista 13 clips candidatos
2. **Marcar `act:climax` en quepos** — sin clímax no hay tensión narrativa
3. **Revisar `EDITORIAL_REVIEW.md` de cada proyecto** — son los reportes más útiles, conviene leerlos
4. **Decidir destino de raw/POAS** — 22GB pendiente decisión (master de poas_v3 o material poas_v4)

### Cortos pero útiles (1-2 hrs c/u)
5. **Fix data integrity de montana**: los clips actuales no matchean transcripts del montana real. Probable los transcripts en `_old_root_scratch/transcripts/` son del montana original — habría que recuperar esos clips o regenerar transcripts para los actuales
6. **clip_annotation_to_timeline.py**: completar el stub. Cerraría el loop YAML → timeline.json sin codear a mano
7. **Refactor de post_render_<viaje>.py**: probablemente genéricos parametrizables con `--title/--chapters/--description` en lugar de N scripts duplicados
8. **Implementar `score_thumbnails.py`**: ya hay generate_thumbnail_variants — falta scoring (composición, cara visible, contraste de texto)

### Bajos prioridad / experimentales
9. **`build_review_page.py`** — HTML único con proxy + timeline + warnings (per propuesta del otro AI). Solo construir cuando user confirme que el scoring sirve
10. **Integration con YouTube Analytics** — pull retention real → comparar con `validate_pacing` predicciones → mejorar el validator (loop de feedback)
11. **Director brief / sequence plan** como markdown conversacional (no JSON estricto, per discusión previa)

### Bugs / mejoras detectadas overnight
12. `snap_timeline_to_beats` con tolerancia 0.4s todavía solo snappea 10/29 — investigar por qué 19 no encuentran beat cercano (probable tracks que no están en cache o math off)
13. `score_cinematic` necesita re-correr cuando se cambian las métricas en `analyze_intensity` — falta version stamp en intensity JSONs para invalidate cache
14. `validate_pacing` road repetition aún puede dar falsos positivos en proyectos con GPS denso — probar threshold ±10% (vs 15% actual)

## Archivos clave a revisar mañana

| File | Por qué |
|---|---|
| `projects/providencia_v3/work/EDITORIAL_REVIEW.md` | **Reporte accionable principal del proyecto más completo** |
| `projects/providencia_v3/work/cinematic_score_top.md` | Top 30 cinematográficos con razón visible |
| `projects/providencia_v3/work/story_score_top.md` | Top 30 narrativos con preview de texto |
| `projects/quepos_2025-06-22/work/EDITORIAL_REVIEW.md` | Mismo para quepos |
| `projects/providencia_v3/work/timeline_v3_snapped.json` | Snap test result (10 clips alineados a beats) |
| `OVERNIGHT_REPORT.md` | Este doc (entry point) |
| `docs/OBJETIVO.md` | Norte editorial del canal (del otro agente) |

## Veredicto

**El sistema de scoring agrega valor editorial real**. No reemplaza la curaduría humana (que ya es sólida — 0 weak clips en ambos proyectos), pero:

1. **Identifica candidatos missing** que el editor humano omitió
2. **Valida la posición del climax** (providencia: ✓ 73-78% = ideal)
3. **Detecta saturación** (overlay overload, road repetition, dialogue density) que es difícil de ver a ojo
4. **Da una segunda opinión** sobre por qué un clip vale (adrenaline / cinematic / story)

**Pasar a `build_review_page.py` está justificado.** El user puede usar lo construido para iterar 1-2 vlogs y luego decidir si el HTML review vale la pena.

---

_Reporte generado autónomamente. Commits trazables con `git log --oneline`. Working tree limpio al cierre._
