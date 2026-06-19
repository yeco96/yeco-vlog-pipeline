---
from: control-calidad
to: productor-piloto
project: Silencio - Division
stage: 11_qc
status: done
confidence: alta
inputs_used: [work/timeline_v5_pilot.json, output/pilot_v2/, work/_agents/01..09, status.yaml, validate_pacing]
decisions_logged: [status.yaml > decisions (pilot v5)]
created_at: 2026-06-18
---

# 11 · Control de calidad — Piloto v5 "Silencio - Division"

## Veredicto: **APROBADO con observaciones** (gate QC_APPROVE)
El piloto es renderable, entregable y mejora medible sobre el legacy. Las observaciones son de
*finishing manual en Premiere* (audio sin mic, verificación de pull-quotes), no bloqueantes para la
entrega de XML + corte.

## Retention gates (validate_pacing.py sobre timeline_v5_pilot.json)
| Gate | Estado | Nota |
|---|---|---|
| G1_hook_5s | ✓ PASS | 2 cortes en 5s + overlay |
| G2_promesa_20s | ✓ PASS | title/pull_quote en primeros 20s |
| G3_contexto_60s | ✓ PASS | chapter/stats en primer minuto |
| G4_carretera_30s | ✗ FAIL | run más largo 70.0s @ 15:18 (legacy era 122s → **mejorado**, no resuelto) |
| G5_payoff_pos | ✓ PASS | payoffs en 31% / 62% / 89% (legacy FAIL) |
| G6_cierre_60s | ✓ PASS | cierre 28s desde último chapter (legacy 194s → **arreglado**) |
| G7_audio_safety | ✓ PASS | 5 clips sospechosos marcados para de-wind |

**6/7 gates** (legacy: 4/7). Único FAIL (G4) heredado y atenuado; el Editor lo deja documentado
como deuda menor (un pull-quote/SFX a mitad del run de 70s lo cierra en Premiere).

## Checklist maestro (guía §19)
- [x] Paper edit escrito (`work/paper_edit_pilot.md`), video resumible en una frase.
- [x] Cold open ≤45s con cara + título "SILENCIO Y DIVISIÓN" + promesa antes del seg 15.
- [x] Cadena de micro-historias; 9 capítulos, cada uno con mini-pregunta.
- [x] **Open loop de gasolina** plantado a 4:52 ("…no tengo gasolina") y pagado a 24:32 ("yo llevo
  reservas ya") + cierre "voy bajando". Mejora narrativa principal del piloto.
- [x] Clímax validado contra adrenaline.json (puente colgante + huellas de anta).
- [x] Cierre emocional + semilla de bajada/regreso (callback).
- [x] Color 65% consistente (`yecoCR_Orange_and_teal_s065.cube`) declarado en timeline + sidecar.
- [x] 0 música (default del viaje); silencios deliberados mapeados (5 beats, clave GX014310).

## Salud técnica
- Timeline JSON válido, 52 clips, 9 capítulos, todos los `src` existen en `raw/`.
- XML FCP7 exportado OK (261 KB) a `output/pilot_v2/` — **legacy XML intacto**.
- Render proxy completo: **25.58 min, 1920×1080, 2.3 GB**, moov OK (reproducible).
- Disco: render hecho con ≥5 GB libres; quedó en ~8 GB. **NO** intentar full 1080p chunked sin
  liberar disco (regla ENOSPC).

## Observaciones para finishing (no bloqueantes)
1. **Audio sin mic** → verificar de oído los 5 pull-quotes ⚠️ críticos (semilla y payoff de
   gasolina) antes de hornear títulos. Ver `09_sound.md`.
2. **Pull-quote "el famoso Pifo"** (1:32): el legacy decía "Pito". Confirmar de oído cuál es correcto.
3. **De-wind dirigido** en 5 clips (GX014266/275/283/290/295) — Highpass + Reduce Noise. Ver `09_sound.md`.
4. **rotate180**: 4 clips (GX014305/292/293/303) con `cv_flip:false` en orientation — validar
   visualmente antes de confiar (default seguro en el proyecto: rotate180=true, ya aplicado). Ver `07_continuity.md`.
5. **G4 run de 70s** @ 15:18 — agregar un overlay/SFX/sub-corte en Premiere para cerrarlo.

## Loop
Sin loop de vuelta al Editor: las observaciones son de finishing manual, no de estructura. El corte
se aprueba para entrega.
