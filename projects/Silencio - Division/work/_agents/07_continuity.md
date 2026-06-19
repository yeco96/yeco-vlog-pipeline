---
from: 07_continuidad
to: 06_montaje / 08_colorista / 09_sonido / showrunner
project: Silencio - Division
stage: review (PILOT v5)
status: OK_con_flags (no fuerza re-corte; flags de validación visual + 2 a vigilar)
confidence: 0.78
created_at: 2026-06-18
---

# 07 · Continuidad — PILOT `timeline_v5_pilot.json`

Audito el corte PILOT (53 entradas de clip, 9 capítulos, 0:00–1551.5s). No reescribo
el corte: reporto. Recomendación global: **OK para 08/09/10**, con la lista de
validación visual de rotate180 abajo (regla de oro: nunca aplicar el flip solo por JSON).

## 1. rotate180 — TODO el proyecto va `rotate180:true`

Confirmo contra `orientation_final.json` + `rotation.json`: **todos** los `src` usados en
el timeline tienen `final_flip:true` y `rotation:-180`. El timeline ya marca `rotate180:true`
en los 53 clips → **coherente, ningún clip contradice el JSON**. No hay disconformidad
meta↔final que flaggear.

⚠️ **PERO**: ningún clip está marcado `validado_visual:sí`. La regla del repo (AGENTS §12)
es que `orientation_final.json` NO basta. Recomiendo **validación visual por muestreo** antes
del render final — sacar 1 frame de cada `src` único y mirarlo:
`ffmpeg -ss 00:00:02 -i "raw/<clip>.MP4" -frames:v 1 work/_agents/_orient/<clip>.jpg`

| Riesgo CV (cv_flip=false → CV NO confirmó el flip, solo metadata) | validar SÍ o SÍ |
|---|---|
| GX014305 (reel 5 + quebrada azul, 2 usos) | cv_flip:false → mirar frame |
| GX014292 ("estamos en Silencio", waypoint=título) | cv_flip:false → mirar frame |
| GX014293 (montando la llanta) | cv_flip:false → mirar frame |
| GX014303 (Savegre Nuevo, puente viejo) | cv_flip:false → mirar frame |

Estos 4 `src` tienen `meta_flip:true` pero `cv_flip:false`: la visión no respaldó la
inversión, solo la metadata. `final_flip` quedó true por la metadata, pero son los más
propensos a salir cabeza-abajo si la metadata mintió. **Prioridad de ojo.** El resto
(cv_flip:true) es bajo riesgo pero igual conviene un spot-check del opening reel.

## 2. GoPro chapters (GX02/GX03/GX04 = mismo evento partido)

`orientation_final.json` lista `GX024296`, `GX024303`, `GX034303`, `GX044303` — son
continuaciones de cámara de `GX014296` y `GX014303`.

- **GX014303 (Savegre Nuevo)**: el evento tiene 4 capítulos de cámara (GX01/02/03/04 4303).
  El timeline usa SOLO `GX014303` in0/out50. Los GX02/03/04 NO aparecen → es deliberado
  (PILOT recorta), pero **el momento clave del Savegre vive completo en los 4 chapters**.
  Flag suave: si en grade/sonido el clip se siente cortado en seco al final (out 50s),
  el puente entre GX01→GX02 4303 está ahí para extender. No es un error de orden, es material
  sin usar. `GX044303` además es el clip más ventoso del set (ver 09).
- **GX014296 (subida + reveal de altura)**: el timeline lo usa DOS veces — in60/out112
  ("más inercia") y in206/out236 ("qué lindo este aire"). Ambos del MISMO `src` GX01;
  `GX024296` (continuación) no se usa. Orden interno coherente (60→206 ascendente). OK.

**Veredicto chapters**: ningún GX0n quedó fuera de orden ni separado de su evento dentro
del corte. Los hermanos no usados son material extra, no un salto de continuidad.

## 3. Clip-by-clip — flags donde hay algo que arreglar

(Solo listo lo que tiene algo; el resto del corte es continuo.)

| Pos | Chapter | Clip | Flag |
|---|---|---|---|
| 1–7 | 6 de la mañana | reel (GX014263/289/271/298/299/305/296) | **Reel = cronología rota a propósito** (cold-open). NO es gap. Pero clips 2,3,4,6,7 del reel son los MISMOS src que reaparecen completos más adelante (289 puente, 271 barro, 298 cruce, 305 quebrada, 296 subida). OK editorial; vigilar que el grade del reel matchee el del uso largo (continuidad de look del mismo src). |
| 8 | 6 de la mañana | GX014263 in0/out33 | Reusa el MISMO src del clip 1 (in2/out4.5). Coherente (el opening reel 0 sale de la cabecera del 6am). OK. |
| 17 | ¿Y la gasolina? | GX014318 in200/out232 | **Eje/espacio-temporal**: GX014318 también se usa en pos 45 (cap "Huellas", in0/out52). Acá se planta el LOOP de gasolina TEMPRANO (PILOT), tomando un tramo TARDÍO del clip (in200). Salto temporal hacia adelante y luego el corte vuelve atrás. Es intencional (open-loop L2), pero es el único punto donde la línea temporal "viaja". Marcar para que sonido/color no traten los dos usos como el mismo momento. |
| 18→19 | El puente | GX014279 → GX014280 | Transición paisaje→contexto OK; sin eje de moto (planos estáticos quebrada/puentes). |
| 22 | El puente | GX014289 in0/out60 | Reusa src del reel (clip 2). Es el set-piece del puente colgante. Coherente con la ruta (Silencio). OK. |
| 36→37 | Ríos/cables | GX014303 → GX014309 | Savegre (303) → "más picante" (309): salto de ubicación dentro de la ruta declarada (Savegre→...). Sin plano puente, pero la voz/contexto lo sostiene. Vigilar (gap menor, no bloqueante). |
| 45 | Huellas en el barro | GX014318 in0/out52 | `breathing_room:true` (silencio deliberado a mitad). Segundo uso del src del loop de gasolina. Ver pos 17. |
| 46 | Huellas en el barro | GX014310 in0/out14 | SILENCIO deliberado extendido ANTES del payoff de gasolina (clip 47 GX014320). Continuidad emocional correcta: contemplación → cabaña+gasolina. OK. |
| 50 | En reserva | GX014315 in0/out5 | note dice "whisper alucino 'dos noches' — ignorar; sin título". Continuidad de audio: NO poner pull-quote acá (ver 09). |

## 4. Coherencia con la ruta (status.yaml)

Ruta declarada: Tarrazú → Quepos → Quebrada Arroyo → Silencio → El Brujo → Savegre → División.
El corte sigue esa progresión: San Marcos/Pifo (6am) → Costanera/Quepos → puente de hamaca/
Silencio → ríos/El Brujo → Savegre → altura/frío/División (cierre en reserva). **Sin saltos
imposibles** salvo el viaje temporal deliberado de GX014318 (loop de gasolina). Coherente.

## 5. Recomendación

**OK para 08 (color) y 09 (sonido).** No requiere loop a 06. Pendiente único bloqueante para
master final: **validación visual de los 4 src cv_flip:false** (GX014305/292/293/303). Si
alguno sale invertido tras mirar el frame, ESO sí es loop a 06 para ese src. Hasta entonces,
respetar `rotate180:true` del timeline pero con la nota de "no validado por ojo aún".
