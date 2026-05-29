# Pre-trip Brief — Turrialba (Primer Viaje con mi CRF250L)

**Fase 0 del flujo v1**. Brief editorial ANTES de tocar pipeline.
Define norte narrativo para que story_report.md (Fase 4) y paper_edit.md
(Fase 5) no salgan desalineados.

---

## 1. Contexto del viaje

| | |
|---|---|
| Moto | Honda **CRF250L** (la del usuario) |
| Hito | **Primer viaje** con esa moto |
| Fecha | **2022-03-13** (1 día — 4 clips del 16-mar archivados como intrusos) |
| Piloto | Yeco (solo, por confirmar) |
| Origen | Cartago |
| Destino final | Turrialba |
| Distancia | A medir en Fase 1 (`extract_gps_batch.py`) |
| Terreno | **100 % asfalto** |
| Incidentes | Ninguno reportado |
| Recuerdo del usuario | "Todo pacífico, nada épico. Tal vez narré algo, no recuerdo." |

## 2. Ruta declarada

```
Cartago → La Pastora → Guayabo → Santa Teresita → Peralta → Turrialba
                                                    ↑
                                             trenes abandonados
                                            (beat visual fuerte)
```

A validar contra GPS en Fase 1.

## 3. Norte editorial

> **No es un vlog de aventura. Es un vlog de *primera vez*.**
> El cliché "salida épica + caída + payoff" no aplica acá.
> El cliché que SÍ aplica: **"mi primera moto, mi primer viaje, lo que sentí".**

### Tono
- Contemplativo, nostálgico, honesto.
- Música más acústica/lo-fi que rock épico.
- Ritmo medio-bajo. No cortes rapidísimos.
- Pull-quotes cortos y vulnerables si Whisper rescata algo aprovechable.

### Lo que NO hacer
- ❌ Forzar drama inexistente (no hubo caída, no hay villano, no hay clímax obvio).
- ❌ Music drop épico estilo "mae se viene la lluvia".
- ❌ Cold open con falsa promesa de aventura.
- ❌ Texto en pantalla tipo banner ("LA AVENTURA EMPIEZA AQUÍ").

### Lo que SÍ hacer
- ✅ Hook honesto: "esta es la primera vez que viajé con esta moto" + cara/POV.
- ✅ Establecer la moto como personaje (planos detalle CRF250L, ralenti motor).
- ✅ Trenes Peralta como **única locación visualmente única** → tratarla como
  beat fuerte (zoom in, silencio breve, foto-cine, no apurar).
- ✅ Si Whisper rescata narración: usar como narrador interno en off,
  no como pull-quote banner.
- ✅ Cierre suave (llegada Turrialba) — no épica, no payoff de drama.

## 4. Estructura narrativa tentativa

`C+ Documental Itinerario` con sesgo a **memoria personal**:

1. **Cold open** (0:00–0:25)
   Plano POV camino + voz tipo "esta fue la primera vez…".
   No mostrar todavía dónde llegamos.
2. **Setup** (0:25–1:30)
   La moto. Salida Cartago. Quién soy, qué moto es, qué significaba.
3. **Subida** (1:30–4:00)
   La Pastora, Guayabo, Santa Teresita. Paisaje cartagués, ritmo de viaje.
4. **Beat Peralta** (4:00–6:00)
   Trenes abandonados. Cambio de tono. Locación con identidad.
5. **Llegada Turrialba** (6:00–7:30)
   Cierre suave. Reflexión "y así arrancó todo".

Duración tentativa: **6:30–8:00**. Confirmar con paper_edit (Fase 5).

## 5. Riesgos / preguntas abiertas

- **¿Hay narración aprovechable?** Whisper sobre clips clave decide si
  abrimos canal de pull-quotes o vamos 100 % musical + texto mínimo.
- **¿Cuál es el momento más fuerte visual?** Hipótesis: trenes Peralta.
  Confirmar contra `analyze_intensity.py` + revisión humana de top-N clips.
- **¿GoPro en UTC o hora local?** Ventana metadatos 08:41 → 16:26 UTC.
  Si UTC real → viaje de madrugada (raro). Si tag UTC pero hora local →
  salida 08:41 CR (normal). Lo aclara el cruce con GPS (Fase 1).

## 6. Defaults del canal aplican (sin cambio)

LUT yecoCR_Orange_and_teal · Bebas/Anton · 1080p CRF 23 · -16 LUFS · sin VO.
Ver `docs/PREFERENCES.md`. Posible **excepción**: música menos rock /
más acústica/cinematic dada la naturaleza del viaje.

---

**Próximo paso bloqueado por aprobación humana**: arrancar Fase 1
(inventory + análisis). Tiempo estimado: ~45–60 min en background.
