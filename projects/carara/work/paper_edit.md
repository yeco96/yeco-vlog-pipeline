# Paper edit — projects/carara

> Estructura textual del video. Aprobar este doc ANTES de generar el timeline JSON.
> Editar libremente: mover beats, cambiar clips, agregar notas. Después marcar `approved: true` abajo.

**Historia elegida**: B (problema/reto: caida del companero + Yeco casi le pasa por encima)
**Título provisional**: Casi le paso por encima — De Tarrazu a Carara
**Duración objetivo**: 14 min (840s)
**Climax**: GX014196.MP4 (segmento narrado entero, no un instante)
**Hook**: 1 (GX014196 @1:44 — "ya lo pase por encima")

---

## Beats

| # | Tiempo | Beat | Clip | Descripción |
|---:|---:|---|---|---|
| 1 | **00:00** | Hook narrativo (alto stakes) | `GX014196.MP4` 60-78s | "Mami, a este juegon de tener el otojo botado ya lo pase por encima" — frase fria, sin contexto. Tension inmediata. |
| 2 | **00:18** | Title card | `GX014178.MP4` 5-25s | Wide premium 1398m, montaña. Title "casi le paso por encima" en minusculas, fade lento. |
| 3 | **00:38** | Contexto temporal | `GX014174.MP4` 0-29s | "Son las ocho y cuarenta… aqui sigo detras de ellos" — ubica hora y grupo. |
| 4 | **01:07** | Salida (outsider) | `GX014173.MP4` 0-55s | "Yo no se ni con quien voy, jala un grupo y me voy" — establece el outsider. |
| 5 | **02:02** | Paisaje 1 — San Mateo | `GX014180.MP4` 0-30s | "De la derecha, es demasiado lindo, estamos en parte de San Mateo" |
| 6 | **02:32** | Geografia Tarcoles | `GX014181.MP4` 0-23s | "de San Mateo, pasamos por Orortira, ahora por el Tarcoles" — barrido de lugares. |
| 7 | **02:55** | Entrada a Carara | `GX014187.MP4` 0-60s | "es el famoso Carrara entonces" — llegada al destino nominal. |
| 8 | **03:55** | Llavin perdido (drama menor) | `GX014189.MP4` 0-60s | "se le quedo el llavin, pero ya lo solucionamos" — primer roce. |
| 9 | **04:55** | Parada con caida light | `GX014177.MP4` 85-185s | "Puta yo aqui si quede feo" + risas + charla equipamiento. Establece cansancio + grupo. |
| 10 | **06:35** | CLIMAX A — reserva | `GX014196.MP4` 0-115s | "Estoy en reserva yo, ya" — sin gasolina, lejos de Jaco. |
| 11 | **08:30** | CLIMAX B — la caida del companero | `GX014196.MP4` 200-330s | "este maldito despichon… las costillas si es las costillas… vamos a caminar 3 km" — companero se cayo, posibles costillas quebradas. |
| 12 | **10:40** | CLIMAX C — casi le paso por encima | `GX014196.MP4` 432-490s | "literalmente yo crei que le habia pasado por encima… me cayeron exactamente… yo le pite asi" — Yeco confiesa. Pull-quote oro. |
| 13 | **11:38** | Pinchazo + ayuda | `GX014200.MP4` 0-60s | "al final a mi me ayudaron a montar la llanta" — otro problema, resuelto con locales. |
| 14 | **12:38** | Llegada Tulin | `GX014198.MP4` 0-25s | "Bueno, hemos llegado a Tulin" — confirma que el viaje siguió, llegaron. |
| 15 | **13:03** | Cierre fatiga | `GX014201.MP4` 0-27s | "faltan 15 para las 5, estoy a 3 horas de la casa" — peso real del dia. |
| 16 | **13:30** | Outro paisaje | `GX014197.MP4` 60-90s | "que bonito" — paisaje quieto, fade. |

> Ediciones manuales acá son normales. La AI sólo propone estructura inicial — vos decidís el orden.

## Checklist retención YouTube

Revisar manualmente — `validate_pacing.py` lo va a chequear automático después.

- [x] Hook visual/emocional **antes de 0:05** (frase "ya lo pase por encima" sin contexto en 0:00)
- [x] Promesa clara del video **antes de 0:20** (title card + frase confirman drama)
- [x] Contexto (de dónde / a dónde) **antes de 1:00** (beat 3+4: hora + grupo)
- [ ] No hay más de **30s de carretera seguida** sin variación — REVISAR: beats 5-7 son ruta consecutiva, puede necesitar cortes
- [x] Payoff (climax o llegada) **entre 55-80%** del video (climax C en 76%)
- [x] Cierre **< 1:00** (beats 15+16 = 57s)

---

## Aprobación

```yaml
approved: true
aprobado_por: "AI (recomendacion); confirmado por usuario"
fecha: "2026-06-02"
```

Cuando esté `approved: true`, corré:
```bash
python scripts/paper_edit_to_timeline.py projects/carara
```
(lee el bloque YAML de abajo y genera `work/timeline_v3.json`)

---

## Beats estructurados (auto-procesable)

> Bloque YAML que `paper_edit_to_timeline.py` parsea.
> Los `in`/`out` son segundos absolutos en el clip fuente.

```yaml beats
beats:
  - n: 1
    src: GX014196.MP4
    in: 60
    out: 78
    rol: hook
    note: "Mami, a este juegon de tener el otojo botado ya lo pase por encima (frase fria)"
    pull_quote: "ya lo pase por encima"
    quote_offset: 2.0
    quote_dur: 5.0
  - n: 2
    src: GX014178.MP4
    in: 5
    out: 25
    rol: contexto
    note: "Wide premium 1398m + title card minusculas"
  - n: 3
    src: GX014174.MP4
    in: 0
    out: 29
    rol: contexto
    note: "Son las ocho y cuarenta, atras del grupo"
    pull_quote: "8:40 am"
    quote_offset: 2.0
    quote_dur: 3.0
  - n: 4
    src: GX014173.MP4
    in: 0
    out: 55
    rol: salida
    note: "Yo no se ni con quien voy, jala un grupo y me voy"
  - n: 5
    src: GX014180.MP4
    in: 0
    out: 30
    rol: paisaje_premium
    note: "San Mateo wide de la derecha"
    pull_quote: "demasiado lindo, parte de San Mateo"
    quote_offset: 4.0
    quote_dur: 4.0
  - n: 6
    src: GX014181.MP4
    in: 0
    out: 23
    rol: ruta
    note: "Barrido geografico San Mateo - Orotina - Tarcoles"
    pull_quote: "San Mateo, Orotina, Tarcoles"
    quote_offset: 2.0
    quote_dur: 4.0
  - n: 7
    src: GX014187.MP4
    in: 0
    out: 60
    rol: ruta
    note: "Entrada al famoso Carrara"
    pull_quote: "el famoso Carrara"
    quote_offset: 3.0
    quote_dur: 4.0
  - n: 8
    src: GX014189.MP4
    in: 0
    out: 60
    rol: problema_tecnico
    note: "Llavin perdido (drama menor)"
    pull_quote: "se le quedo el llavin"
    quote_offset: 2.0
    quote_dur: 4.0
  - n: 9
    src: GX014177.MP4
    in: 85
    out: 185
    rol: momento_humano
    note: "Puta yo aqui si quede feo + risas + charla equipamiento"
  - n: 10
    src: GX014196.MP4
    in: 0
    out: 115
    rol: problema_tecnico
    note: "Tension A: Estoy en reserva yo, ya — sin gasolina lejos de Jaco"
    pull_quote: "estoy en reserva"
    quote_offset: 1.0
    quote_dur: 4.0
  - n: 11
    src: GX014196.MP4
    in: 200
    out: 330
    rol: momento_humano
    note: "Tension B: companero cayo, costillas, grupo decide caminar 3 km"
    pull_quote: "las costillas si es las costillas"
    quote_offset: 20.0
    quote_dur: 5.0
  - n: 12
    src: GX014196.MP4
    in: 432
    out: 490
    rol: climax
    note: "CLIMAX: yo crei que le habia pasado por encima (pull-quote oro)"
    pull_quote: "yo le pase por encima"
    quote_offset: 8.0
    quote_dur: 5.0
  - n: 13
    src: GX014200.MP4
    in: 0
    out: 60
    rol: problema_tecnico
    note: "Pinchazo + ayudaron a montar la llanta"
    pull_quote: "me ayudaron a montar la llanta"
    quote_offset: 3.0
    quote_dur: 4.0
  - n: 14
    src: GX014198.MP4
    in: 0
    out: 25
    rol: payoff
    note: "Hemos llegado a Tulin"
  - n: 15
    src: GX014201.MP4
    in: 0
    out: 27
    rol: cierre
    note: "Faltan 15 para las 5, 3 horas de la casa"
    pull_quote: "3 horas de la casa"
    quote_offset: 14.0
    quote_dur: 5.0
  - n: 16
    src: GX014197.MP4
    in: 60
    out: 90
    rol: cierre
    note: "Que bonito (paisaje fade)"
    pull_quote: "que bonito"
    quote_offset: 4.0
    quote_dur: 4.0
chapters:
  - title: "Hook + contexto"
    start: 0
    end: 67
  - title: "Salida y ruta"
    start: 67
    end: 295
  - title: "Primeros problemas"
    start: 295
    end: 595
  - title: "Climax (reserva + caida + casi le paso por encima)"
    start: 595
    end: 758
  - title: "Cierre"
    start: 758
    end: 840
```
