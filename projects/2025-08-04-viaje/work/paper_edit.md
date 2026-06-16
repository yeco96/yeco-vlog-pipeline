# Paper edit — 2025-08-04-viaje (Enduro Acosta) · HÍBRIDO

> Estructura textual del video. **Aprobar este doc ANTES de generar el timeline JSON.**
> Editar libremente: mover beats, cambiar clips, ajustar in/out. Después `approved: true`.

**Historia**: enduro de grupo por la **ruta avanzada** en Acosta — eligen lo difícil, llueve,
terreno técnico, un descenso donde alguien resbala, y al final navegan medio perdidos.
**Tono**: HÍBRIDO — abre y cierra contemplativo (paisaje + la reflexión "no le puse cuidado a
los paisajes"), centro de acción (el filtro → obstáculo → descenso técnico).
**Hook**: eligen la ruta avanzada ("vamos por la avanzada, a ver qué tal nos va") + flash del descenso.
**Clímax**: `GX014239` 0:25-2:00 — el descenso técnico + "uno resbaló y ahí nos quedamos… no voy más".
**Duración objetivo**: ~10-11 min (single).
**Filosofía**: pull-quotes literales del transcript (sin inventar). GPS=0.0 → sin badges de ubicación por GPS; el lugar se dice por voz (Acosta / Seca Grabilias).

---

## Beats (17 beats, ~10:30)

| # | Tiempo | Beat | Clip | in-out | Rol | Pull-quote |
|---:|---:|---|---|---|---|---|
| 1 | 00:00 | Cold open contemplativo | `GX014233` 33-52 | 19s | paisaje | "no le he puesto cuidado a los paisajes… todo bonito" |
| 2 | 00:19 | Flash de acción + título | `GX014239` 68-75 | 7s | hook | (grito "¡aquí abajo, la piedra!") |
| 3 | 00:26 | Hook: la ruta avanzada | `GX014228` 148-184 | 36s | contexto | "vamos por la avanzada, a ver qué tal nos va" |
| 4 | 01:02 | Ubicación + foreshadow lluvia | `GX014242` 0-18 | 18s | contexto | "saliendo de Aguas Buenas de Acosta… va a llover" |
| 5 | 01:20 | Paisaje / respiración | `GX014235` 70-90 | 20s | paisaje | "qué bonito" |
| 6 | 01:40 | Rodando en grupo | `GX014230` 25-58 | 33s | offroad | (riding, "¡casi casi!" risas) |
| 7 | 02:13 | Camaradería bajo lluvia | `GX014235` 290-312 | 22s | momento_humano | "¿está lloviendo? — no, todo bien" |
| 8 | 02:35 | El "filtro" | `GX014237` 0-28 | 28s | offroad | "eso era un filtro: quién llegaba arriba y quién no" |
| 9 | 03:03 | Anticipación | `GX014235` 355-378 | 23s | offroad | "vienen muchos, quién sabe cómo les irá" |
| 10 | 03:26 | Obstáculo: intentos | `GX014233` 188-222 | 34s | offroad | "está facilísimo caerse aquí" |
| 11 | 04:00 | Casi-caída | `GX014233` 248-290 | 42s | offroad | "se me fue para un lado y me tiró para el otro… qué rico" |
| 12 | 04:42 | Build del descenso | `GX014238` 118-170 | 52s | offroad | "está muy parada, a ver si me va" |
| 13 | 05:34 | 🔥 CLÍMAX: el descenso + resbalón | `GX014239` 25-120 | 95s | climax | "uno resbaló y ahí nos quedamos… no voy más" |
| 14 | 07:09 | Final de la carrilla | `GX014240` 445-490 | 45s | ruta | "ya por el final de la carrilla" |
| 15 | 07:54 | Navegando medio perdidos | `GX014240` 530-550 + `GX024240` 155-185 | 50s | problema_tecnico | "¿aquí es? ¿es aquí?" · "quedará lleno, Pato" |
| 16 | 08:44 | Reflexión | `GX014234` 0-18 | 18s | cierre | "no sé para dónde vamos ni qué vamos a hacer" |
| 17 | 09:02 | Cierre contemplativo + fade | `GX014243` 105-130 | 25s | cierre | "muy bonito" |

> **Total ~9:30.** Hay ~3 min extra de riding/paisaje (`GX014231`, `GX014230`, `GX014240`)
> disponibles para estirar la respiración contemplativa a ~11-12 min si querés más aire.

> **Notas de descarte**: `GX014229` (0:03), `GX014241` (1:24 "no se ve nada"), `GX014244`
> (0:05 "¡Alejandro!") y los 8 min de logística de `GX014239` (post-2:00: charla de birras /
> quién se cayó) → NO van. `GX014236` (precios/charla) → opcional, no aporta a la historia.

## Decisiones que quiero confirmar con vos
1. **Clímax = el descenso técnico** (`GX014239`, el resbalón). ¿OK o preferís otro momento?
2. **Apertura contemplativa** (paisaje + "no le puse cuidado a los paisajes") antes del flash de acción. ¿Te gusta ese arranque o querés entrar directo a la acción?
3. **Duración**: ~9:30 ajustado vs ~11-12 estirando paisaje. ¿Cuál preferís?
4. El beat 7 ("¿estás llorando? — no, todo bien") es cómico-tierno; ¿lo dejo o lo saco por tono?

---

## Aprobación

```yaml
approved: true
aprobado_por: "Usuario (dale, 2026-06-15)"
fecha: "2026-06-15"
```

Cuando esté `approved: true`, genero el timeline con la capa de producción (color, música híbrida,
slow-mo en el resbalón, ambiente, pull-quotes) y rindo un proxy para validar — igual que carara.

---

## Beats estructurados (auto-procesable)

> Bloque YAML para `paper_edit_to_timeline.py`. `in`/`out` en segundos absolutos del clip fuente.

```yaml beats
beats:
  - n: 1
    src: GX014233.MP4
    in: 33
    out: 52
    rol: paisaje_premium
    note: "Cold open contemplativo: paisaje + reflexion"
    pull_quote: "no le he puesto cuidado a los paisajes, pero todo bonito"
    quote_offset: 6.0
    quote_dur: 5.0
  - n: 2
    src: GX014239.MP4
    in: 68
    out: 75
    rol: hook
    note: "Flash de accion (descenso) + title card"
  - n: 3
    src: GX014228.MP4
    in: 148
    out: 184
    rol: contexto
    note: "Hook: eligen la ruta avanzada"
    pull_quote: "vamos por la avanzada, a ver qué tal nos va"
    quote_offset: 22.0
    quote_dur: 5.0
  - n: 4
    src: GX014242.MP4
    in: 0
    out: 18
    rol: contexto
    note: "Ubicacion + foreshadow lluvia"
    pull_quote: "saliendo de Aguas Buenas de Acosta"
    quote_offset: 1.0
    quote_dur: 5.0
  - n: 5
    src: GX014235.MP4
    in: 70
    out: 90
    rol: paisaje_premium
    note: "Paisaje / respiracion"
    pull_quote: "qué bonito"
    quote_offset: 9.0
    quote_dur: 3.0
  - n: 6
    src: GX014230.MP4
    in: 25
    out: 58
    rol: offroad
    note: "Rodando en grupo, risas"
  - n: 7
    src: GX014235.MP4
    in: 290
    out: 312
    rol: momento_humano
    note: "Camaraderia bajo lluvia"
    pull_quote: "¿está lloviendo? — no, todo bien"
    quote_offset: 3.0
    quote_dur: 5.0
  - n: 8
    src: GX014237.MP4
    in: 0
    out: 28
    rol: offroad
    note: "El filtro"
    pull_quote: "eso era un filtro: quién llegaba arriba y quién no"
    quote_offset: 1.0
    quote_dur: 6.0
  - n: 9
    src: GX014235.MP4
    in: 355
    out: 378
    rol: offroad
    note: "Anticipacion"
    pull_quote: "vienen muchos, quién sabe cómo les irá"
    quote_offset: 5.0
    quote_dur: 4.0
  - n: 10
    src: GX014233.MP4
    in: 188
    out: 222
    rol: offroad
    note: "Obstaculo: intentos"
    pull_quote: "está facilísimo caerse aquí"
    quote_offset: 31.0
    quote_dur: 4.0
  - n: 11
    src: GX014233.MP4
    in: 248
    out: 290
    rol: offroad
    note: "Casi-caida"
    pull_quote: "se me fue para un lado y me tiró para el otro"
    quote_offset: 40.0
    quote_dur: 5.0
  - n: 12
    src: GX014238.MP4
    in: 118
    out: 170
    rol: offroad
    note: "Build del descenso (empinada, traccion)"
    pull_quote: "está muy parada, a ver si me va"
    quote_offset: 43.0
    quote_dur: 4.0
  - n: 13
    src: GX014239.MP4
    in: 25
    out: 120
    rol: climax
    note: "CLIMAX: descenso tecnico + resbalon. Slow-mo en el resbalon."
    pull_quote: "uno resbaló y ahí nos quedamos"
    quote_offset: 87.0
    quote_dur: 4.0
  - n: 14
    src: GX014240.MP4
    in: 445
    out: 490
    rol: ruta
    note: "Final de la carrilla"
    pull_quote: "ya por el final de la carrilla"
    quote_offset: 5.0
    quote_dur: 4.0
  - n: 15
    src: GX014240.MP4
    in: 530
    out: 550
    rol: problema_tecnico
    note: "Navegando medio perdidos"
    pull_quote: "¿aquí es? ¿es aquí?"
    quote_offset: 5.0
    quote_dur: 4.0
  - n: 16
    src: GX024240.MP4
    in: 155
    out: 185
    rol: payoff
    note: "Llegan las motos del grupo"
    pull_quote: "quedará lleno, Pato"
    quote_offset: 9.0
    quote_dur: 3.0
  - n: 17
    src: GX014234.MP4
    in: 0
    out: 18
    rol: cierre
    note: "Reflexion"
    pull_quote: "no sé para dónde vamos ni qué vamos a hacer"
    quote_offset: 0.5
    quote_dur: 5.0
  - n: 18
    src: GX014243.MP4
    in: 105
    out: 130
    rol: cierre
    note: "Cierre contemplativo + fade"
    pull_quote: "muy bonito"
    quote_offset: 0.0
    quote_dur: 3.0
chapters:
  - title: "Cold open + la ruta avanzada"
    start: 0
    end: 80
  - title: "Salida y paisaje (Acosta)"
    start: 80
    end: 215
  - title: "El filtro"
    start: 215
    end: 266
  - title: "Obstáculo y casi-caída"
    start: 266
    end: 342
  - title: "Clímax: el descenso técnico"
    start: 342
    end: 489
  - title: "Final de la carrilla + navegación"
    start: 489
    end: 584
  - title: "Cierre contemplativo"
    start: 584
    end: 627
```
