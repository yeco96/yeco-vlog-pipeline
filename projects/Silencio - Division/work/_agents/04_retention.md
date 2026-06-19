# 04 · Retention — Silencio y División (PILOT v5)

```yaml
from: 04_estratega-retencion
to: 05_arquitecto-escenas, 06_editor
project: Silencio - Division
stage: retention
status: G0_FIRST_90S = PASA
confidence: 0.82
created_at: 2026-06-18
```

> Arquitectura de retención del PILOT. No reescribo el guion; diseño el frente de 90 s, el reel y el
> mapa de open loops, y corro G0. `show_style.py`/`score_hook_strength.py` no se ejecutan en este
> run piloto (sandbox); estimo el hook contra el benchmark del style efectivo del canal y lo dejo
> anotado para una marca objetiva en el render real.

## Cold open (≤ 45 s) — tipo: SPECIFIC PROMISE + IN-MEDIA-RES
Mantengo el **reel de 7 cortes duros** del legacy (funciona y renderea), pero verifico que la promesa
aterrice por ~15 s y que el título esté temprano.

Beats 0–45 s:
- **0–~12 s** — reel de 7 picos (cortes duros, sin transiciones), arrancando con la **cara de Yeco +
  TÍTULO "SILENCIO Y DIVISIÓN"** sobre GX014263 (in 2.0). Cara + título antes del seg 15. ✔
- **~12–~33 s** — GX014263 in 0 (6am): declara la misión, pull-quote **"esta vez sí sé para dónde
  vamos"** (quote 12–16) → la promesa específica aterriza ~seg 24–28. ✔ (legacy cumplía ~15s; el
  reel tightened deja el quote igual de temprano).
- **open loop de compromiso** queda abierto: ¿cierran la vuelta? + (NUEVO) ¿aguanta la gasolina?

### Composición del reel (7 cortes, picos reales)
| orden | clip | in–out | por qué (evidencia) |
|---|---|---|---|
| 0 | GX014263 | 2.0–4.5 | cara + TÍTULO (ancla humana) |
| 1 | GX014289 | 25–28 | puente colgante slow-mo (story 77.1 — set-piece) |
| 2 | GX014271 | 64–66 | barro (adrenaline GX014271 s283=50.5) |
| 3 | GX014298 | 30–32.5 | cruce de río (Félix) |
| 4 | GX014299 | 8–10 | teleférico artesanal (story 79.9, único) |
| 5 | GX014305 | 2–4 | quebrada azul (color premium) |
| 6 | GX014296 | 88–90.5 | subida picante (lanza a la historia) |

**Tightening verificado:** los 7 shots son cada uno picos de adrenaline/story o reveals visuales; no
hay shot débil que sacar. El reel del legacy se mantiene tal cual (criterio: no romper lo que rinde).

## Hook score estimado vs min
- Estimación cualitativa: **ALTO / por encima del mínimo**. Cumple los gates de OPENING_90S_PRO:
  cara+título <15 s ✔, sin CTA <60 s ✔, cold open ≤ 45 s ✔, promesa específica antes del seg 30 ✔,
  reel de picos reales ✔. El PILOT **suma** un open loop (gasolina) sin alargar el cold open.
- Marca objetiva pendiente: correr `score_hook_strength.py` en el render real para sellar el número
  contra `min_hook_score` del style efectivo. No bloquea el piloto.

## Mapa de open loops (plantado → pagado)
| loop | plantado | pagado | nota |
|---|---|---|---|
| L1 ¿cierran la vuelta / vuelven a casa? | hook ~00:24 ("esta vez sí sé para dónde vamos") | cierre ~24:00 (bajada "voy bajando") | callback bookend |
| **L2 ¿aguanta la gasolina? (NUEVO)** | **~bloque 3, GX014318 early ~04:30** ("no tengo gasolina… como para 30km") | **GX014320 cabaña ~21:00 + GX014326 "llevo reservas ya" ~23:30** | **el aporte central del PILOT** |
| L3 ¿cruzan el puente que se mueve? | GX014287 revela el puente | GX014289 lo cruzan ("mira cómo se mueve esto") | set-piece 1ª mitad |
| L4 ¿pueden seguir o hay que volverse? | GX014318 "si sigue más feo hay que volvernos" | Páramo: huellas de anta + siguen | duda técnica |
| L5 ¿qué es el "Silencio"? | título + cap "Silencio" | GX014292 "estamos en Silencio" + GX014310 silencio deliberado | paga el título literal y atmosférico |

**Siempre hay una pregunta abierta:** en ningún tramo de >45–60 s quedan los cinco loops cerrados a la
vez; L2 y L4 cubren el cuerpo medio donde el legacy se quedaba sin pregunta logística.

## Puntos de riesgo de valle + mitigación
- **~min 4** (típico): justo donde el PILOT **planta L2 (gasolina)** — re-engagement por pregunta
  nueva (autonomía) en lugar de seguir solo encadenando paisaje. ✔
- **~min 11–13** (medio, post-puente): el reorder mantiene el teleférico (GX014299, story 79.9) y el
  puente cerrado (GX014300, adrenaline 50.4) como micro-picos. ✔
- **~min 20** (pre-clímax): silencio deliberado (GX014310) como cambio de tono antes del payoff de
  gasolina → contraste, no caída.

## Micro-promesas
Cada cambio de locación (Tarrazú → Pifo → barro → Costanera → Quebrada Arroyo → puente → Silencio →
ríos/teleférico → Savegre → Páramo → bajada) es una micro-promesa nueva (motor narrativo gratis,
guía §4). Densidad coherente con documental itinerario; no editar por reloj.

## Veredicto G0_FIRST_90S: **PASA**
Cold open ≤45 s con cara+título <15 s y promesa <30 s; reel de 7 picos reales; loop de gasolina
añadido sin inflar el frente. NO se dispara loop a 02. Marca objetiva de hook a sellar en el render.
