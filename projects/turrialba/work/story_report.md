# Story report — Primer Viaje con mi CRF250L

> **Documento editorial principal del viaje.** Acá se decide qué video se cuenta.
> Todo lo que viene después (paper_edit, timeline, render) depende de este doc.
> Leé las 12 secciones con criterio (típico: 20-40 min). Llená la sección 12 al final con tu decisión.

**Material**: 43 clips · 1h 56min raw · 13-mar-2022  
**Ruta declarada**: Cartago → La Pastora → Guayabo → Santa Teresita → Peralta → Turrialba  
**Notas del usuario por clip**: 0/43 (annotation no llenada — los hallazgos abajo vienen del transcript de Whisper + scores)

---

## 🔍 Observaciones de Claude (lee esto antes que el resto del doc)

El script generador es genérico y usó algunos defaults que NO encajan con este viaje:
- ❌ El título "Costa Rica — En Moto Hasta el Final" es un fallback irrelevante. Tu título declarado es **"Primer Viaje con mi CRF250L"**.
- ❌ "Sikirris" en el transcript es probable mala transcripción de Whisper.
- ⚠️ El script recomienda **Opción B (problema/reto)**. Pero el brief que aprobaste dice "tono nostálgico, no épico". Hay tensión entre la heurística y el norte editorial — decide vos.

**Hallazgos que el script no enfatiza pero son importantes:**

1. **HUBO LLUVIA** — algo que vos no recordabas. El clip `GX011970` dice literal:
   > *"Después de toda la lluvia que me llevé, vean como está la zo..."*
   
   Eso cambia el ángulo del video: el viaje *no fue 100 % pacífico*, hubo un evento climático real. Tier-1 narrativo.

2. **Reflexión "primera vez" perfecta** — `GX011938`:
   > *"la paz, estar en lugares que no conozco. No sé, me siento sa..."*
   
   Esto es ORO para el hook nostálgico que prometía el brief. Lo dejaría sí o sí.

3. **Micro-problema técnico real** — `GX011952`:
   > *"voy a hacerle un invento a esto, a ver si ya no se zafa, se..."*
   
   Algo se zafó (probablemente la cadena o un soporte), hiciste un invento. No es épico, pero es genuino — encaja con vibe "primera vez aprendiendo".

4. **Encuentros con locales** — `GX011950/51`:
   > *"¿Aquí es difícil?" / "¿O algún super que vendan?" / "Sí, claro. ¿Cómo está el camino?"*
   
   Pediste indicaciones / hablaste con gente del lugar. Beat humano fuerte.

5. **Río Reventazón visible** — `GX011962`:
   > *"Creo que por aquí pasa el río Reventazón, creo que ahí lo lo..."*

6. **Despedida grabada** — `GX011970`:
   > *"Gente, espero que hayan disfrutado el vi[deo]..."* — ya cerraste a cámara, hay outro nativo.

7. **GoPro al revés**: 41/43 clips en `orientation_final.json` necesitan flip. El render lo aplica automático, no es problema.

8. **`risky_audio` en GX011950** (363s, audio sostenido fuerte): G7 va a bloquear render si está en timeline sin `mute_audio: true`. Probable música ambiente del lugar — mutear y poner música de canal encima.

**Mi recomendación honesta**: Opción **C** modificada — documental/escénico pero usando los 3 beats reales (lluvia, problema cadena, encuentro local) como pequeñas tensiones que rompen la calma. NO va Opción B pura (no hay drama suficiente para sostener 15 min de "problema/resolución"). NO va Opción A pura (no hay acción visual sostenida — todo asfalto). Duración objetivo realista: **7-9 min**, no 15.

---

---

## 1. Resumen del video

- **Ruta / destino principal:** (geocode incompleto — ver pretrip_brief)
- **Tipo de video:** ruta con problemas
- **Tono recomendado:** documental con micro-conflictos
- **Duración sugerida:** 15 min
- **Promesa del video:** "Bueno, entonces, ahí hay un cruce que no va a dar hasta Sikirris, qué bonito era eso," (GX011945 @ 0:00)
- **Payoff final:** (TBD)

## 2. Historia recomendada

> Arrancamos el viaje con la energía típica de salida.
> Lo que arranca tranquilo se complica a mitad de camino.
> Aparece un momento que cambia el viaje: "ahora necesito ver si lo logro reparar".
> El pico llega en `GX011940.MP4`, el momento que define el viaje.
> Después baja la energía con el paisaje: "Bueno, entonces, ahí hay un cruce que no va a dar hasta Sikirris, qué bonito era eso,".
> El cierre vuelve a la calma — llegada o reflexión breve, sin alargar.

## 3. Propuestas de enfoque

### Opción A — Aventura principal

- **Idea:** seguir la aventura completa de la ruta como flow continuo, sin foco en un solo problema.
- **Hook:** "no se me fue quebrando el celular" (GX011950 @ 0:00)
- **Climax:** `GX011940.MP4` @ 1:38
- **Por qué funciona:** mantiene la atención si hay buena variedad de paisaje + acción.

### Opción B — Problema / reto

- **Idea:** estructurar el video alrededor del problema (mecánico / clima / ruta) y su resolución.
- **Hook:** "ahora necesito ver si lo logro reparar" (GX011950 @ 0:32)
- **Climax:** `GX011940.MP4` @ 1:38 (momento crítico)
- **Por qué funciona:** estructura clásica problema → tensión → resolución; alta retención en YouTube.

### Opción C — Ruta escénica / documental

- **Idea:** tono Sinewan / documental tranquilo, dejando el paisaje y la ruta ser protagonistas.
- **Hook:** "Bueno, entonces, ahí hay un cruce que no va a dar hasta Sikirris, qué bonito era eso," (GX011945 @ 0:00)
- **Climax:** `GX011940.MP4` (mejor wide del viaje)
- **Por qué funciona:** alineado con el norte editorial @yecoCR; mejor afín a la audiencia que busca paisaje y atmósfera.

**Recomendación AI**: Opción **B** (basado en la densidad y tipo de momentos detectados). Vos decidís.

## 4. Hooks propuestos

### Hook 1 — Acción

- **Clip:** `GX011940.MP4`
- **Timecode:** 1:38
- **Qué se ve:** pico de adrenaline (score 33). Acción visual del momento.
- **Frase sugerida o texto en pantalla:** "..." (definir)

### Hook 2 — Problema

- **Clip:** `GX011950`
- **Timecode:** 0:32
- **Qué se ve:** mención del problema (mecánico / clima / ruta).
- **Frase sugerida o texto en pantalla:** "ahora necesito ver si lo logro reparar"

### Hook 3 — Paisaje / destino

- _(no se identificaron paisajes premium claros)_

## 5. Momentos clave por rol editorial

Clasificación AI (heurística sobre notas + transcript + adrenaline). Confirmar / corregir manualmente.

| Rol editorial | Clip / timecode | Descripción | Prioridad |
|---|---|---|---|
| **Hook** | _(sin candidato claro)_ | — | — |
| **Contexto** | _(sin candidato claro)_ | — | — |
| **Salida** | `GX011927.MP4` 0:00 | y al menos ya a descartado el primer viaje que hago con ella | Media |
| **Ruta / avance** | `GX011962.MP4` 0:00 | Creo que por aquí pasa el río Reventazón, creo que ahí lo lo | Media |
|  | `GX011966.MP4` 0:00 |  | Media |
|  | `GX011938.MP4` 0:00 | la paz, estar en lugares que no conozco. No sé, me siento sa | Media |
| **Paisaje premium** | _(sin candidato claro)_ | — | — |
| **Problema técnico** | _(sin candidato claro)_ | — | — |
| **Momento humano** | `GX011950.MP4` 0:00 | no se me fue quebrando el celular no se me fue quebrando el  | Media |
|  | `GX011970.MP4` 0:00 | Después de toda la lluvia que me llevé, vean como está la zo | Media |
| **Humor / caída** | _(sin candidato claro)_ | — | — |
| **Offroad fuerte** | `GX011952.MP4` 0:00 | voy a hacerle un invento a esto, a ver si ya no se zafa, se  | Media |
|  | `GX011937.MP4` 0:00 | está demasiado verde, hay hortalizas, voy a comer en esta ca | Media |
|  | `GX011947.MP4` 0:00 | Voy a parar ya para que el gente vea eso, que voy a llegar a | Media |
| **Climax** | `GX011940.MP4` 0:00 | ¿Qué hay aquí? | Media |
| **Payoff** | `GX011972.MP4` 0:00 |  | Baja |
| **Cierre** | _(sin candidato claro)_ | — | — |
| **B-roll útil** | `GX011931.MP4` 0:00 |  | Baja |
|  | `GX011932.MP4` 0:00 |  | Baja |
|  | `GX011935.MP4` 0:00 |  | Baja |
| **Descartar o usar poco** | _(sin candidato claro)_ | — | — |

## 6. Top momentos recomendados

| # | Clip | Timecode | Momento | Motivo para usarlo |
|---|---|---|---|---|
| 1 | `GX011940.MP4` | 1:38 | (pico de movimiento + audio) | adrenaline score 33 |
| 2 | `GX011952.MP4` | 3:51 | (pico de movimiento + audio) | adrenaline score 32 |
| 3 | `GX011937.MP4` | 6:07 | (pico de movimiento + audio) | adrenaline score 32 |
| 4 | `GX011947.MP4` | 3:54 | (pico de movimiento + audio) | adrenaline score 32 |
| 5 | `GX011952.MP4` | 4:41 | (pico de movimiento + audio) | adrenaline score 32 |
| 6 | `GX011937.MP4` | 0:35 | está demasiado verde, hay hortalizas, voy a comer en esta ca | adrenaline score 32 |
| 7 | `GX011946.MP4` | 2:09 | (pico de movimiento + audio) | adrenaline score 32 |
| 8 | `GX011947.MP4` | 6:16 | (pico de movimiento + audio) | adrenaline score 32 |
| 9 | `GX011965.MP4` | 0:07 | (pico de movimiento + audio) | adrenaline score 32 |
| 10 | `GX011969.MP4` | 1:15 | (pico de movimiento + audio) | adrenaline score 32 |

Prioriza: caídas · barro · trillos · cruces de río · problemas mecánicos · conversaciones naturales · paisajes fuertes · momentos con emoción real · llegada.

## 7. Momentos que requieren mi aprobación

- ¿La caída en `GX022997` va completa o solo el momento divertido?
- `GX023009` tiene audio nativo (posible copyright). ¿Mutear y poner música encima?
- Persona 'Colochimba' marcada como NO mostrar — confirmar exclusión total.
- `GX011951.MP4` tiene encuentro humano. ¿Va como escena central o se recorta?

## 8. Clips recomendados para descartar o usar mínimo

| Clip | Razón |
|---|---|
| `GX011928.MP4` | duración media sin contenido detectado |
| `GX011930.MP4` | duración media sin contenido detectado |
| `GX011931.MP4` | corto, sin pico, sin voz |
| `GX011932.MP4` | corto, sin pico, sin voz |
| `GX011935.MP4` | corto, sin pico, sin voz |
| `GX011949.MP4` | corto, sin pico, sin voz |
| `GX011967.MP4` | corto, sin pico, sin voz |
| `GX011968.MP4` | corto, sin pico, sin voz |
| `GX011971.MP4` | corto, sin pico, sin voz |
| `GX011972.MP4` | corto, sin pico, sin voz |

## 9. Estructura narrativa propuesta

Minutado preliminar. El `paper_edit.md` lo refinará después de tu aprobación.

| Tiempo aprox. | Sección | Clips sugeridos | Objetivo |
|---|---|---|---|
| 00:00–00:22 | Cold open | `GX011940.MP4` | enganchar |
| 00:22–01:07 | Contexto | (primer cronológico) | explicar ruta |
| 01:07–02:42 | Salida | (primer cronológico) | iniciar viaje |
| 02:42–05:24 | Desarrollo | (varios) | avanzar ruta |
| 05:24–08:06 | Primer problema / tensión | (build-up) | subir interés |
| 08:06–10:30 | Offroad / aventura fuerte | (varios) | climax parcial |
| 10:30–12:45 | Climax principal | `GX011940.MP4` | mejor momento |
| 12:45–15:00 | Payoff / cierre | (último cronológico) | cerrar con satisfacción |

## 10. Títulos y thumbnails provisionales

### Título 1

- **Título:** Costa Rica — En Moto Hasta el Final
- **Thumbnail idea:** wide premium de la ruta hacia Costa Rica, texto amarillo arriba
- **Texto corto en thumbnail:** COSTA RICA

### Título 2

- **Título:** Camino a Costa Rica | Costa Rica Off-Road
- **Thumbnail idea:** cara de Yeco + horizonte detrás, contraste alto
- **Texto corto en thumbnail:** RUTA REAL

### Título 3

- **Título:** Ruta Escondida a Costa Rica 🌄
- **Thumbnail idea:** frame del momento clave + Yeco al borde del cuadro
- **Texto corto en thumbnail:** CASI...

## 11. Candidatos para Shorts

| Clip | Timecode | Tipo de short | Motivo |
|---|---|---|---|
| `GX011950.MP4` | 00:00 | problema técnico | mención mecánica / falla |
| `GX011951.MP4` | 00:00 | encuentro humano | saludo / conversación |
| `GX011955.MP4` | 00:00 | encuentro humano | saludo / conversación |
| `GX011970.MP4` | 00:00 | problema técnico | mención mecánica / falla |

## 12. Decisión que necesito aprobar

> No generar `paper_edit.md` ni timeline hasta que esta sección esté llena y aprobada.

```yaml
historia: C_modificada       # escénico/documental con micro-tensiones reales
hook: "GX011938"             # "la paz, estar en lugares que no conozco" — reflexión nostálgica primera vez
climax_principal: "GX011970" # momento de la lluvia + cierre a cámara
momentos_obligatorios:
  - GX011938   # reflexión "la paz, lugares que no conozco"
  - GX011950   # encuentro local — "¿aquí es difícil?"
  - GX011951   # continuación encuentro — "¿cómo está el camino?"
  - GX011952   # invento cadena — "voy a hacerle un invento"
  - GX011962   # río Reventazón
  - GX011970   # lluvia + cierre a cámara
momentos_prohibidos: []
titulo_provisional: "Primer Viaje con mi CRF250L"
duracion_objetivo_min: 8     # rango 7-9, target 8
aprobado: true
aprobado_por: yeco
fecha: 2026-05-28
```

Cuando `aprobado: true`, corré:
```bash
python scripts/build_paper_edit.py <viaje>
```
