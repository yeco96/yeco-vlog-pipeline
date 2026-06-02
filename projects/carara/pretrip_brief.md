# Pre-trip brief — carara

> Brief llenado POST-trip (los clips ya están grabados, paseo del 2025-10-13).
> Sirve como espina narrativa retroactiva para Fase 4 (story report).

**Fecha**: 2025-10-13 (según mtime de los MP4s — confirmado paseo offroad)
**Ruta resumen**: Tarrazú → Santa Ana → Atenas → Orotina → Carara → Jacó → Puriscal → Tarrazú (loop)
**Km estimados**: ~300 km (loop completo)
**Riders**: Yeco
**Motos**: CRF250L

---

## 1. La pregunta del viaje (1 frase)

> Provisional — se refinará en Fase 4 (story report) cuando AI lea transcripts
> y proponga la pregunta narrativa real basada en lo grabado.

**Pregunta provisional**: ¿Hasta dónde llega un loop ida-y-vuelta en un solo día desde Los Santos hasta el Pacífico?

**Alternativas a evaluar tras transcripts**:
- _"¿Es Carara un viaje épico o un paseo?"_
- _"¿Puedo bajar al Pacífico y volver a la montaña el mismo día?"_
- _"Tarrazú → Jacó → Tarrazú, sin GPS, ¿se puede?"_

---

## 2. Tres dramas esperados (a confirmar tras análisis)

> Pendiente Fase 3-4. Los reales emergen del transcript + adrenaline + GPS.
> El usuario dijo "épico mezclado con lo que exista" — usar lo que aparezca.

1. TBD — emerger de adrenaline.json / story.json
2. TBD — emerger de transcripts (frases de Yeco)
3. TBD — emerger de paisaje_premium / cinematic.json

---

## 3. B-roll esperado (post-hoc, verificar con clip_annotation)

- [ ] **Rollout** — moto arrancando en Tarrazú
- [ ] **Establecimiento** — wide del Valle Central (Santa Ana / Atenas)
- [ ] **Detalle** — POV manubrio / odómetro
- [ ] **Cara** — Yeco hablando POV
- [ ] **Despedida** — moto alejándose, road shot
- [ ] **Reveal** — primer plano del Pacífico (Jacó / Carara)
- [ ] **Cocodrilos del Tárcoles** — si grabó el puente
- [ ] **Retorno por Puriscal** — atardecer / golden hour

---

## 4. Ruta GPS preview (a validar con extract_gps_batch.py)

- Origen: Tarrazú (~1700 msnm)
- Waypoints: Santa Ana → Atenas (~700 msnm) → Orotina → **Carara (Parque Nacional, ~0-200 msnm)** → Jacó (0 msnm) → Puriscal (~1100 msnm)
- Destino: Tarrazú (loop cerrado)
- Elevación neta: 0 (loop) · cambio bruto estimado: ~1700 m bajada + 1700 m subida
- Highlights GPS esperados: Puente del Tárcoles, costa Jacó, paso por Puriscal

---

## 5. Atardecer / clima esperado

- Fecha: 2025-10-13 (temporada lluviosa Costa Rica, esperar lluvia tarde)
- Hora atardecer estimado: ~17:35
- Clima esperado: mañana despejada Valle Central, lluvia probable tarde Puriscal-Tarrazú
- Ventana dorada: ~16:30-17:30 (probable que toque el retorno por Puriscal)

---

## 6. Music mood preview

Ver `docs/MUSIC_CATALOG.md`. Mood épico-documental mixto:

- Apertura (cold open + salida Tarrazú): adventure / build-up
- Bajada al Valle (Santa Ana → Atenas): rolling road / mid-tempo
- Reveal Pacífico (Carara / Jacó): cinematic / reveal mar
- Climax offroad (si aparece): epic / percussive
- Retorno Puriscal: reflective / golden hour
- Outro: ambient / cierre

---

## 7. Title placeholders

**Provisional del usuario**: `PASEO ATA ATENAS CARARA` (interpreto "ATA" = "hasta")

**Variantes para `suggest_titles.py`**:

1. "Tarrazú al Pacífico · Loop en un Día"
2. "PASEO HASTA CARARA · ATENAS, JACÓ Y VUELTA"
3. "De La Montaña al Mar (Y de Regreso) · 300 KM"
4. "Bajé a Carara en CRF250L · Loop Completo"
5. "Offroad de Tarrazú hasta Jacó · Por Carara"

Decidir en Fase 4 + thumbnail Fase 10.

---

## Notas en ruta

- Loop completo en un día (offroad).
- "Épico mezclado con lo que exista" — usar el contenido natural, no forzar drama.
- Sin restricciones de placas/caras/audio (usuario confirmó "todo puede salir").
- Posible material: Puente del Tárcoles (cocodrilos), Parque Nacional Carara, costa Jacó.

