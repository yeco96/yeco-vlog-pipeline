---
from: 08_colorista
to: 06_montaje / render (render_v3.py) / editor Premiere
project: Silencio - Division
stage: review (PILOT v5)
status: OK (look definido por escena, listo para grade en Premiere)
confidence: 0.82
created_at: 2026-06-18
---

# 08 · Colorista — PILOT `timeline_v5_pilot.json`

Defino el look. No toco corte ni audio. Base = LUT del canal al **65%**, look emocional por
capítulo, orden de Lumetri fijo, targets de scopes, y la lista de-fisheye/Warp.

## 1. LUT base (no negociable: 65%)

- `.cube` reducido ya horneado: **`reference/luts/yecoCR_Orange_and_teal_s065.cube`**
  (es el orange&teal del canal mezclado al 0.65 con `blend_lut.py`). El timeline lo apunta en
  `timeline['lut']` → ✔ render_v3.py lo toma directo. **No regenerar, no subir intensidad.**
- En **Premiere** (entrega XML, el .cube ya viene reducido): cargar el .cube en
  **Creative > Look** y dejar **Intensity 65**. NO cargarlo full y bajar — el .cube ya es 65%;
  si además bajás el slider, doble reducción. Regla simple: **un solo 65 en la cadena**.
  Override documentado en `status.yaml > overrides[color.lut_strength]`.

## 2. Orden de Lumetri (fijo, no invertir)

**Basic Correction → Creative (Look 65%) → Curves → Color Wheels → HSL Secondary → Vignette.**
Corregir/neutralizar/exponer PRIMERO (Basic), estilizar DESPUÉS. Aplicar en **Adjustment Layer**
global para consistencia; ajustes por escena copiar/pegar Lumetri (Ctrl+C → Ctrl+Alt+V).

## 3. Targets de scopes (concretos)

- **Waveform (Luma)**: negros ~0–5 sin aplastar, blancos ~95–100 sin clip (cuidado neblina/
  cielo blanco del páramo: bajar Highlights antes de tocar Whites).
- **Parade RGB**: los 3 canales parejos en negros y blancos = WB neutro (GoPro Protune tira
  verdoso → corregir Tint hacia magenta si hace falta).
- **Vectorscope**: piel de Yeco sobre la línea skin-tone (entre rojo y amarillo); si el LUT 65%
  igual deja la cara muy naranja → **HSL Secondary** sobre el naranja de piel, bajar saturación,
  NO tocar el resto.

## 4. Look por escena (9 capítulos)

| # | Capítulo (s) | Rol emocional | Frío/Cálido | Ajuste Lumetri (Basic + Wheels) |
|---|---|---|---|---|
| 1 | 6 de la mañana (0–105) | salida fría, misión, niebla 6am | **FRÍO** | Temp −8/−12, lift Shadows +, **subir Exposure/Shadows** (oscuro de amanecer), Highlights − para controlar cielo lavado. Wheels: shadows azulados. Reel hook (clips 1–7): match estos con su uso largo posterior (mismo src). |
| 2 | Barro hasta el mar (105–222) | offroad duro + llegada a la costa | FRÍO→**CÁLIDO** | Barro (GX014271) frío/desaturado, contraste +. Llegada Costanera (GX014272 "hemos llegado") vira **cálido**, Temp +5, Saturation +5: es mini-payoff. Desayuno/viejito momento humano: piel natural. |
| 3 | ¿Y la gasolina? (222–254) | tensión, se planta el loop | **FRÍO** ligero | GX014318 in200: bajar Saturation, Temp neutro-frío, contraste suave. Es preocupación, no épica. Mantener consistencia con su 2º uso (cap 8) — mismo src, mismo grade base. |
| 4 | El puente que se mueve (254–420) | río/quebrada + clímax puente | neutro, **proteger azules** | Quebradas (GX014279/305): **NO sobre-saturar el teal del LUT sobre el agua** — HSL check, el azul del río es el sujeto, dejarlo limpio. Puente colgante (GX014289) clímax: contraste +, leve cálido en highlights del sol. |
| 5 | Silencio (420–502) | waypoint título, beat de quietud | **FRÍO neutro** | GX014292 "estamos en Silencio": desaturar levemente, Temp neutro. Es respiro. No empujar look. (Ojo: cv_flip:false — esperar validación de 07 antes de gradear fino.) |
| 6 | Ríos, cables y puentes cerrados (502–792) | travesía técnica, ayuda mutua | neutro→**CÁLIDO** en payoff | Cruces de río (GX014297/298): proteger azules. Quebrada azul (GX014305 "se ve como azul"): **el azul ES el punto**, HSL protege el cyan. Payoff "le enseña a Alex" (GX014300 in145, is_payoff): vira **cálido** (Temp +4, Wheels highlights cálidos) — resolución. Catarata (GX014307): proteger blancos del agua. |
| 7 | Arriba hace frío (792–1042) | altura, neblina, páramo | **FRÍO desaturado** | Reveal de altura (GX014296 in206 "qué lindo este aire"): aire limpio, **desaturar global −10**, Temp −10, blancos controlados (neblina). Iglesia/neblina (GX014311/314): frío, lift de negros (la bruma levanta el contraste). |
| 8 | Huellas en el barro (1042–1174) | CLÍMAX narrativo (huellas anta) + silencio | **FRÍO contemplativo** | GX014319 huellas de anta (is_payoff, clímax): NO calentar — es asombro silencioso, **frío desaturado altura**, contraste suave, ken_burns. GX014310 silencio deliberado: igual de frío, ambiente puro. GX014318 (2º uso) = mismo grade que cap 3. |
| 9 | En reserva (1174–1551.5) | paga loop gasolina + bajada/callback | **CÁLIDO de cierre** | Cabaña+gasolina (GX014320), "yo llevo reservas" (GX014326), "voy bajando" (GX014327 bookend): vira **cálido** suave (Temp +5, Saturation +5, Wheels highlights dorados). Es alivio/regreso a casa. Cerrar el arco cálido vs el frío del 6am. |

## 5. De-fisheye / Warp Stabilizer (orden: Lens Distortion → Warp → Lumetri)

Orden no negociable: **Lens Distortion (Curvature −30 a −50) ANTES de Warp Stabilizer, y Warp
ANTES de Lumetri.** Todo el material es GoPro casco/manillar → fisheye presente en todos; aplicar
de-fisheye criterioso (los paisajes premium lo notan más; los POV de acción menos).

**De-fisheye prioritario** (paisaje premium / horizontes curvos visibles):
- GX014278 (frío de montaña), GX014279 (quebrada), GX014296 in206 (reveal altura),
  GX014299 (teleférico), GX014305 (quebrada azul ×2), GX014307 (catarata),
  GX014311 (neblina), GX014314 (iglesia), GX014319 (huellas anta, clímax), GX014310 (silencio).
  → Curvature −30 a −40 (paisaje, mano ligera para no recortar de más).

**Warp Stabilizer prioritario** (offroad/acción shaky, POV manillar):
- GX014271 (barro), GX014296 in60 (subida "más inercia"), GX014297 (bajada/cruce),
  GX014298 (Félix cruza), GX014300 (puente cerrado), GX014302 (cruce quebrada),
  GX014309 ("más picante, más técnico, brutal"), GX014289 (cruzar puente que se mueve).
  → Warp Stabilizer Smooth Motion; aplicar ANTES de Lumetri (estabilizar tras color es lentísimo).

**Slow-mo / Ken Burns**: clips con `ken_burns:true` (GX014278/279/296×2/299/305/307/311/314/319/310)
ya llevan reframe — el de-fisheye va igualmente ANTES del Ken Burns para no curvar el encuadre.

## 6. Recomendación

Look OK para render. Único acoplamiento con 07: **no gradear fino GX014305/292/293/303 hasta
que continuidad valide visualmente el rotate180** (cv_flip:false). El resto: aplicar Adjustment
Layer global con .cube 65% + ajustes por escena de la tabla §4. No subir el LUT, no cambiar fonts
(Bebas Neue/Anton) ni acento `#FFD500`.
