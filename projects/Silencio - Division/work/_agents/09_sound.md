---
from: 09_sonido
to: 06_montaje / mezcla Premiere (Essential Sound) / showrunner
project: Silencio - Division
stage: review (PILOT v5)
status: OK (diseño de audio definido; 0 música, silencio = instrumento)
confidence: 0.80
created_at: 2026-06-18
---

# 09 · Sonido — PILOT `timeline_v5_pilot.json`

Este viaje va **0 música** (status.yaml + override `music.scope`). `music_tracks:[]` en el
timeline → confirmado. El silencio es el instrumento. No toco corte ni color.

## 1. Mapa de silencios deliberados (3–5 s de ambiente puro antes del payoff)

| Beat | Clip / posición | Diseño |
|---|---|---|
| **Silencio ANTES del payoff de gasolina** (el principal) | **GX014310** in0/out14 (cap 8 "Huellas", pos 46) | El clip YA es "silencio deliberado extendido (motor calla, neblina, ambiente puro, SIN diálogo)". Dejar **3–5 s de ambiente puro** (viento de altura, sin voz) justo antes de cortar a GX014320 (cabaña+gasolina, pos 47). Contraste silencio→sonido carga el momento. Ambiente UP, nada más encima. |
| **Silencio interno** (breathing_room) | **GX014318** in0/out52 (cap 8, pos 45) | `breathing_room:true` → a mitad del clip, bajar todo a ambiente puro 3–4 s (duda técnica "si sigue más feo hay que volvernos"). Refuerza loop L4. |
| **Silencio del clímax narrativo** | **GX014319** in58/out140 (huellas de anta, is_payoff, pos 44) | Antes de "huellas de anta" (quote 20–23s del clip), plantar 3–5 s de ambiente de páramo puro. Es el clímax (paga la travesía al ~67%): el asombro se siente en el silencio previo. |
| **Silencio del waypoint** | **GX014292** "estamos en Silencio" (cap 5, pos 25) | El capítulo SE LLAMA "Silencio". Tratar la llegada al waypoint con un respiro de ambiente antes/después de la frase. Meta-momento del título. |
| **Cierre / bookend** | **GX014327** "voy bajando" (pos 53) | Dejar respirar el ambiente de bajada en el cierre; no rellenar. Callback al 6am en silencio. |

Usar `intensity_master.json` para confirmar que estos coinciden con los valles/picos de la curva
(payoffs al ~60% GX014300, ~67% GX014319, cierre gasolina). Plantar el silencio en el segundo
ANTES de cada pico, no encima.

## 2. De-wind list (Highpass → Reduce Noise 3–5 → Reduce Rumble → Auto Match)

Cadena anti-viento acotada (no pasarse de Reduce Noise 5 = voz robótica/underwater):
**Highpass 80–150 Hz** (subir hacia 150 con viento fuerte) → **Essential Sound > Dialogue >
Reduce Noise 3–5** → **Reduce Rumble** → **Loudness Auto Match**.

### 2a. Clips del corte que están en `risky_audio.json` (viento auto-detectado, mean_lu alto)

| Clip (en timeline) | mean_lu | Cadena | Nota |
|---|---|---|---|
| **GX014266** in58/out98 (nombra las motos, pos 9) | −13.2 | HP 120 Hz, RN 4, Rumble on | Lleva info (nombres motos) → recuperar voz. |
| **GX014275** in36/out41 (cruce puente, pos 17·*transición sin diálogo*) | −14.6 | HP 100 Hz, RN 3 | Sin voz crítica; de-wind solo para que el ambiente no silbe. |
| **GX014283** in58/out104 (Félix, piedras, río, pos 21) | −15.8 | HP 110 Hz, RN 4 | Río de fondo ayuda a enmascarar; mano ligera. |
| **GX014290** in0/out55 (pasado el puente, "pura vida", pos 24) | −13.8 | HP 120 Hz, RN 4, Rumble on | Viento muy sostenido (std 0.6). |
| **GX014295** in0/out12 (cruce de río peatonal, pos 27) | −13.7 | HP 120 Hz, RN 4 | Transición corta; de-wind rápido. |

### 2b. G7 candidates de `validate_pacing` (de-wind dirigido pedido por el prompt)

Los 5 candidatos G7 = **GX014266, GX014275, GX014283, GX014290, GX014295** → coinciden 1:1 con
la lista 2a de arriba. Mismo veredicto y misma cadena. (Confirmado: los 5 están tanto en
risky_audio como en el corte PILOT.)

### 2c. Otros clips ventosos de risky_audio NO usados en este corte (informativo)

GX014270, GX014281, GX014291, GX014294, GX014304, GX014308 → NO están en el timeline PILOT →
sin acción. **GX044303** (mean_lu −12.6, el más ventoso, 481s) es continuación de cámara del
Savegre; el corte usa solo `GX014303` (GX01) → si en una v2 se extiende el Savegre con GX02/03/04,
GX044303 necesita HP 150 Hz + RN 5 (viento fuerte sostenido).

## 3. Pull-quotes que necesitan VERIFICACIÓN DE OÍDO (audio sin mic)

El timeline marca ⚠️ "verificar de oído" en varios pull-quotes (audio sin micrófono, transcripts
con errores). **No poner en pantalla sin re-escuchar / re-transcribir** (whisper_retranscribe_largev3.py).
Si el viento tapó la voz → **subtítulo/VO**, NO inventar texto.

| Clip | Pull-quote | Riesgo |
|---|---|---|
| GX014318 in200 (pos 17) | "a mí lo que me preocupa es que no tengo gasolina" | ⚠️ planta el loop L2 — CRÍTICO verificar, es la siembra. |
| GX014296 in60 (pos 28) | "más inercia, más inercia" | ⚠️ abs ~82s, verificar. |
| GX014300 in0 (pos 35) | "para mandar el helicóptero, ¿verdad?" | ⚠️ adrenaline s49, verificar. |
| GX014317 in58 (pos 43) | "si yo me devuelvo no me sube la moto" | ⚠️ abs ~112s, verificar. |
| GX014326 in0 (pos 52) | "yo llevo reservas ya" | ⚠️ PAGA el loop de gasolina — CRÍTICO verificar, cierra el arco. |
| GX014315 in0 (pos 50) | "dos noches" (whisper alucinado) | ✗ **IGNORAR** — el timeline dice "alucino, sin título". NO poner. |

Los pull-quotes "limpios" (no marcados ⚠️): "esta vez sí sé para dónde vamos" (GX014263),
"el famoso Pifo", "no es un barro, es un mar de barro", "hemos llegado a la Costanera",
"mira cómo se mueve esto", "estamos en Silencio", "qué lindo este aire", "venga yo le ayudo",
"se ve como azul", "qué linda catarata", "huellas de anta", "voy bajando" → igual conviene
spot-check, pero menos riesgo.

## 4. Niveles ambiente vs diálogo (Essential Sound)

- **Ambiente UP** en paisaje sin diálogo (inmersión): clips `paisaje_premium` y silencios —
  GX014278, GX014279, GX014305, GX014307, GX014311, GX014314, GX014319, GX014310, GX014296 in206.
  Essential Sound > **Ambience**, subir nivel, opcional **Stereo Width** para abrir el campo.
- **Ambiente DOWN bajo el diálogo** (claridad): donde Yeco habla — los pull-quotes de §3 y los
  `momento_humano`. El ambiente baja, la voz manda.
- **Sonidos ancla a destacar solo** (no apilar): arranque en frío (6am, GX014263), ralentí,
  **grava/barro bajo llantas** (GX014271 barro, GX014309 técnico), **agua de los cruces de río**
  (GX014295/297/298/302), **viento del paso de altura** (GX014311/319/310), respiración en el
  esfuerzo (subidas GX014296/317). Cada uno respira solo 2–3 s en su clip.

## 5. Loudness target (PREFERENCES — override del −14 genérico de la guía)

- **Entregable principal (YouTube)**: master **−16 LUFS integrado**, **True Peak ≤ −1 dBTP**.
- **Shorts (9:16)**: **−14 LUFS**, TP ≤ −1 dBTP (SHORT1 puente / SHORT2 río ya existen → re-chequear
  loudness al mismo target).
- Picos de diálogo ~ −6 a −3 dBFS, mix general sin clip. Medir con Essential Sound / Loudness Radar.

## 6. Ducking — solo contingencia (NO aplicar)

0 música este viaje → **no hay ducking que generar**. Documentado solo por si una v2 entra música:
Essential Sound > Music > Ducking > Duck against Dialogue > Generate Keyframes. **No tocar hoy.**

## Recomendación
Audio OK para mezcla. Bloqueante real solo: **verificar de oído los 5 pull-quotes ⚠️ críticos**
(esp. siembra/pago del loop de gasolina) antes de hornear texto. De-wind dirigido a los 5 clips
de §2 (= risky_audio ∩ G7). 0 música, −16 LUFS principal / −14 Shorts, TP ≤ −1 dBTP.
