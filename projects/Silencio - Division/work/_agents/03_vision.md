# 03 · Vision — Silencio y División (PILOT v5)

```yaml
from: 03_director-creativo
to: 02_guionista, 04_estratega-retencion, 05_arquitecto-escenas, 06_editor
project: Silencio - Division
stage: vision
status: VISION_LOCK (REVIEW, auto-aprobado en modo piloto autónomo)
confidence: 0.85
created_at: 2026-06-18
```

> Leí `01_story_brief.md` y el norte del canal. Esta visión modula el PILOT sin romper los defaults
> ni la renderabilidad del legacy. La versión legacy (`timeline_v4_prod.json`) queda intacta.

## Tono
**Documental itinerario sobrio con tensión logística contenida** (Sinewan / Itchy Boots). La esencia
de Yeco (caras, voz, conversaciones) con protagonismo del paisaje, la ruta, quebradas, puentes y
pasadas de río. El "silencio" es un instrumento, no un vacío: con **0 música**, los tramos sin
diálogo (motor apagado, neblina, viento) son la firma sonora del video. Sin épica artificial: la
emoción viene de la travesía real y de la duda de si se puede cerrar la vuelta.

## Promesa (enlazada a la pregunta central SÍ/NO)
**"Quedate y vas a ver si cierran la vuelta completa hasta División y vuelven a casa antes de
quedarse sin gasolina."** Esa es la apuesta. Se paga en el clímax del Páramo (huellas de anta +
cabaña + gasolina) y en la bajada final **en reserva**. Mejora vs legacy: la promesa ya no es solo
"qué paisajes lindos" — es una **pregunta de autonomía** que se planta temprano (loop de gasolina,
H2 del brief) y se cobra al final. Siempre hay una pregunta abierta (ver `04_retention.md`).

## look_intent
- **LUT del canal orange & teal al 65%**: `reference/luts/yecoCR_Orange_and_teal_s065.cube` (default,
  sin override). Coherente con el feedback validado de que el full quedaba muy naranja.
- Arco emocional de color: amanecer cálido (Tarrazú 6am) → barro/costa saturado y húmedo → frío
  desaturado y azul-neblina en el Páramo (la antítesis del amanecer). El LUT al 65% deja respirar
  ese contraste natural sin forzarlo.
- `rotate180: true` en todo (cámara montada invertida). `speed` 1.0 salvo necesidad puntual.

## Duración objetivo
**~23–26 min** (similar al legacy 25:02, sin inflar). Estructura: **7 bloques / capítulos**
(long-form, el caballo de batalla del canal) con cold open + reel adelante y callback al final. No
3 actos: la travesía tiene suficientes cambios de locación (motor narrativo gratis — guía §4) para
sostener 7 bloques. `min_hook_score` esperado: el del style efectivo del canal; retención (04) lo
mide y corre G0.

## Defaults del canal (sin cambios)
- 0 música (`music_tracks: []`).
- LUT 65%, fonts del canal, −14 LUFS, sin voiceover.
- Narrativa C+ Documental Itinerario: la ruta ordena, la historia manda sobre la cronología.

## Decisión para status.yaml > decisions[]
```yaml
- date: 2026-06-18
  phase: 5
  decision: "PILOT v5: ascender 'autonomía/gasolina' a conflicto dominante; plantar el loop de gasolina temprano y reforzar cierre emocional (Harmon paso 8) con silencio antes del payoff. LUT/0-musica/rotate180 sin cambios."
  rationale: "El legacy solo nombra la gasolina al final; el material (GX014318 ~213s 'no tengo gasolina… como para 30km') permite abrir el open loop temprano y pagarlo en GX014320/GX014326 sin inventar nada. Mejora retención y satisfacción del último 20% (guia §8/§9)."
  made_by: ai
  references: ["work/_agents/01_story_brief.md", "work/story.json", "work/adrenaline.json", "docs/GUIA_MAESTRA_CINE_YOUTUBE.md"]
```

## VISION_LOCK
Estado: **REVIEW → auto-aprobado** (run piloto autónomo declarado). Mi visión queda registrada como
guía de la crew. Handoff al Guionista (02): tu paper edit debe abrir con el hook de misión, plantar
el loop de gasolina en el bloque 2–3, y cerrar con beat de reflexión + semilla del próximo tramo.
