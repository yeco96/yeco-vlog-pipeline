# Paper edit — projects/carara (v3)

> Estructura textual del video. Aprobar este doc ANTES de generar el timeline JSON.
> Editar libremente: mover beats, cambiar clips, agregar notas. Después marcar `approved: true` abajo.

**Historia elegida**: B (caída Yeco + caída compañero + "casi le paso por encima")
**Título provisional**: Casi le paso por encima — De Tarrazú a Carara
**Duración objetivo**: ~14 min (855s)
**Climax**: GX014196.MP4 "casi le paso por encima" (beat 19)
**Hook v3**: GX014194 0-9s — *"hay unos barriales, hay unos barrancos"* (literal + visual barrial)
**Filosofía**: cada escena = barro o adrenalina; pull-quotes literales del transcript (sin inventos).

---

## Beats (v3 — 25 beats, ~14:15)

| # | Tiempo | Beat | Clip | in-out | Notas |
|---:|---:|---|---|---|---|
| 1 | **00:00** | Hook barriales (literal) | `GX014194.MP4` 0-9s | (9s) Visual: barrial profundo. Voz: "hay unos barriales, hay unos barrancos" |
| 2 | **00:09** | Title card | `GX014178.MP4` 5-18s | (13s) Wide 1398m + título overlay "tarrazú → carara" |
| 3 | **00:22** | Salida outsider | `GX014173.MP4` 0-25s | (25s) "yo no sé ni con quién voy" |
| 4 | **00:47** | Foreshadow irónico | `GX014176.MP4` 0-15s | (15s) "no me he caído ni nada" |
| 5 | **01:02** | Geografía rápida | `GX014181.MP4` 0-20s | (20s) "San Mateo, Orotina, Tárcoles" |
| 6 | **01:22** | Lastre puro | `GX014183.MP4` 60-85s | (25s) "viene lo bonito" |
| 7 | **01:47** | 🔥 MAJADITOS (barro) | `GX014184.MP4` 0-30s | (30s) "qué rico andar así, majaditos" |
| 8 | **02:17** | 🔥 Pique selva | `GX014192.MP4` 88-110s | (22s) "qué lindo pique" |
| 9 | **02:39** | 🔥 Barriales narrados | `GX014193.MP4` 0-25s | (25s) "se pica y se enfiebra" |
| 10 | **03:04** | 🔥 CRUCE DE POZA (extendido) | `GX014176.MP4` 200-290s | (90s) "por la poza están pasando" |
| 11 | **04:34** | 🔥 Cuadrón solo | `GX014199.MP4` 0-19s | (19s) "ellos se fueron adelante" |
| 12 | **04:53** | 🔥 **CAÍDA YECO** (sin pull-quote) | `GX014187.MP4` 135-173s | (38s) pre + caída + parar moto. Que hable la imagen. |
| 13 | **05:31** | Narración post-caída (acortada) | `GX024177.MP4` 25-55s | (30s) "ya tenía el barro bajo" |
| 14 | **06:01** | Rodillera revisión | `GX014188.MP4` 88-118s | (30s) "la rodillera de la pierna, qué riesgo" |
| 15 | **06:31** | Llavin perdido | `GX014189.MP4` 0-60s | (60s) "se le quedó el llavín" |
| 16 | **07:31** | CLIMAX A reserva (acortado) | `GX014196.MP4` 0-50s | (50s) "estoy en reserva" |
| 17 | **08:21** | B-roll respiración | `GX014190.MP4` 0-15s | (15s) Carretera de avance — corte de respiro entre climax A→B |
| 18 | **08:36** | CLIMAX B costillas (acortado) | `GX014196.MP4` 215-265s | (50s) "las costillas sí es las costillas" |
| 19 | **09:26** | CLIMAX C casi le paso (mantener) | `GX014196.MP4` 432-487s | (55s) "yo le pasé por encima" |
| 20 | **10:21** | Resolución Jacó (extendida) | `GX024196.MP4` 0-50s | (50s) Risas + llegada |
| 21 | **11:11** | Pinchazo + ayuda | `GX014200.MP4` 0-60s | (60s) "me ayudaron a montar la llanta" |
| 22 | **12:11** | Llegada Tulín | `GX014198.MP4` 0-60s | (60s) "hemos llegado a Tulín" |
| 23 | **13:11** | Cierre fatiga | `GX014201.MP4` 0-27s | (27s) "3 horas de la casa" |
| 24 | **13:38** | Outro paisaje | `GX014197.MP4` 60-83s | (23s) "qué bonito" + fade |

> Diferencias vs v2 (feedback usuario):
> - Hook nuevo: barriales con frase literal (no "casi le paso por encima" sin contexto)
> - Title sin pull-quote inventado
> - Beat 12 caída: sin pull-quote, deja hablar a la imagen
> - Narración post-caída: 90s → 30s (sentados conversando sobraba)
> - Climax compañero: 265s → 155s (A: 110→50, B: 100→50, C: 55 mantenido)
> - B-roll de respiración entre climax A y B (15s carretera)
> - Resolución Jacó: 30s → 50s
> - Cruce de poza: 60s → 90s
> - Pull-quotes con tildes correctas: "qué rico", "Tárcoles", "pasé", etc.

## Checklist retención YouTube

- [x] Hook visual + voz literal **en 0:00**
- [x] Promesa (offroad alto) clara **antes de 1:00**
- [x] Contexto (ruta + outsider) **antes de 1:30**
- [x] Carretera seguida ≤30s (bloque offroad alterna)
- [x] Payoff (climax C) **entre 65-75%**
- [x] Cierre **<60s** (beats 23+24 = 50s)

---

## Aprobación

```yaml
approved: true
aprobado_por: "Usuario (v3, feedback: hook + tildes + acortar relleno + b-roll)"
fecha: "2026-06-02"
```

Cuando esté `approved: true`, corré:
```bash
python scripts/paper_edit_to_timeline.py projects/carara
```

---

## Beats estructurados (auto-procesable)

> Bloque YAML que `paper_edit_to_timeline.py` parsea.
> Los `in`/`out` son segundos absolutos en el clip fuente.

```yaml beats
beats:
  - n: 1
    src: GX014194.MP4
    in: 0
    out: 9
    rol: hook
    note: "Hook barriales: visual barrial profundo + voz literal"
    pull_quote: "hay unos barriales, hay unos barrancos"
    quote_offset: 1.0
    quote_dur: 5.0
  - n: 2
    src: GX014178.MP4
    in: 5
    out: 18
    rol: contexto
    note: "Title card sobre wide 1398m"
    pull_quote: "tarrazú → carara"
    quote_offset: 2.0
    quote_dur: 6.0
  - n: 3
    src: GX014173.MP4
    in: 0
    out: 25
    rol: salida
    note: "Outsider: yo no sé ni con quién voy"
    pull_quote: "yo no sé ni con quién voy"
    quote_offset: 2.0
    quote_dur: 4.0
  - n: 4
    src: GX014176.MP4
    in: 0
    out: 15
    rol: salida
    note: "Foreshadow irónico antes de la caída"
    pull_quote: "no me he caído ni nada"
    quote_offset: 8.0
    quote_dur: 4.0
  - n: 5
    src: GX014181.MP4
    in: 0
    out: 20
    rol: ruta
    note: "Geografía rápida: San Mateo → Orotina → Tárcoles"
    pull_quote: "San Mateo, Orotina, Tárcoles"
    quote_offset: 2.0
    quote_dur: 4.0
  - n: 6
    src: GX014183.MP4
    in: 60
    out: 85
    rol: offroad
    note: "Lastre puro arranca"
    pull_quote: "viene lo bonito"
    quote_offset: 5.0
    quote_dur: 3.0
  - n: 7
    src: GX014184.MP4
    in: 0
    out: 30
    rol: offroad
    note: "BARRO majaditos"
    pull_quote: "qué rico andar así, majaditos"
    quote_offset: 2.0
    quote_dur: 4.0
  - n: 8
    src: GX014192.MP4
    in: 88
    out: 110
    rol: offroad
    note: "Pique selva con grito"
    pull_quote: "qué lindo pique"
    quote_offset: 2.0
    quote_dur: 3.0
  - n: 9
    src: GX014193.MP4
    in: 0
    out: 25
    rol: offroad
    note: "Málastre + barriales narrados"
    pull_quote: "se pica y se enfiebra"
    quote_offset: 6.0
    quote_dur: 4.0
  - n: 10
    src: GX014176.MP4
    in: 200
    out: 290
    rol: offroad
    note: "CRUCE DE POZA extendido — están sacando uno + por la poza pasan"
    pull_quote: "por la poza están pasando"
    quote_offset: 47.0
    quote_dur: 5.0
  - n: 11
    src: GX014199.MP4
    in: 0
    out: 19
    rol: offroad
    note: "Cuadrón solo, abandonado por el grupo"
    pull_quote: "ellos se fueron adelante"
    quote_offset: 10.0
    quote_dur: 4.0
  - n: 12
    src: GX014187.MP4
    in: 135
    out: 173
    rol: climax
    note: "🔥 CAÍDA YECO — sin pull-quote, que hable la imagen"
  - n: 13
    src: GX024177.MP4
    in: 25
    out: 55
    rol: momento_humano
    note: "Narración post-caída acortada: ya tenía el barro bajo"
    pull_quote: "ya tenía el barro bajo"
    quote_offset: 8.0
    quote_dur: 4.0
  - n: 14
    src: GX014188.MP4
    in: 88
    out: 118
    rol: momento_humano
    note: "Revisión rodillera post-golpe"
    pull_quote: "la rodillera de la pierna, qué riesgo"
    quote_offset: 5.0
    quote_dur: 5.0
  - n: 15
    src: GX014189.MP4
    in: 0
    out: 60
    rol: problema_tecnico
    note: "Llavin perdido (drama menor, alivio cómico)"
    pull_quote: "se le quedó el llavín"
    quote_offset: 2.0
    quote_dur: 4.0
  - n: 16
    src: GX014196.MP4
    in: 0
    out: 50
    rol: problema_tecnico
    note: "CLIMAX A acortado: estoy en reserva"
    pull_quote: "estoy en reserva"
    quote_offset: 1.0
    quote_dur: 4.0
  - n: 17
    src: GX014190.MP4
    in: 0
    out: 15
    rol: ruta
    note: "B-roll respiración: carretera de avance entre climax A → B"
  - n: 18
    src: GX014196.MP4
    in: 215
    out: 265
    rol: momento_humano
    note: "CLIMAX B acortado: las costillas sí es las costillas"
    pull_quote: "las costillas sí es las costillas"
    quote_offset: 5.0
    quote_dur: 5.0
  - n: 19
    src: GX014196.MP4
    in: 432
    out: 487
    rol: climax
    note: "CLIMAX C: yo le pasé por encima (pull-quote oro)"
    pull_quote: "yo le pasé por encima"
    quote_offset: 8.0
    quote_dur: 5.0
  - n: 20
    src: GX024196.MP4
    in: 0
    out: 50
    rol: payoff
    note: "Resolución Jacó: risas + llegada"
  - n: 21
    src: GX014200.MP4
    in: 0
    out: 60
    rol: problema_tecnico
    note: "Pinchazo + ayudaron a montar la llanta"
    pull_quote: "me ayudaron a montar la llanta"
    quote_offset: 3.0
    quote_dur: 4.0
  - n: 22
    src: GX014198.MP4
    in: 0
    out: 60
    rol: payoff
    note: "Llegada a Tulín"
    pull_quote: "hemos llegado a Tulín"
    quote_offset: 2.0
    quote_dur: 4.0
  - n: 23
    src: GX014201.MP4
    in: 0
    out: 27
    rol: cierre
    note: "Cierre: faltan 15 para las 5, 3 horas de la casa"
    pull_quote: "3 horas de la casa"
    quote_offset: 14.0
    quote_dur: 5.0
  - n: 24
    src: GX014197.MP4
    in: 60
    out: 83
    rol: cierre
    note: "Outro: qué bonito + fade"
    pull_quote: "qué bonito"
    quote_offset: 4.0
    quote_dur: 4.0
chapters:
  - title: "Hook + cold open"
    start: 0
    end: 62
  - title: "Salida y descenso"
    start: 62
    end: 82
  - title: "Offroad: lastre, barro, barriales, cruce, cuadrón"
    start: 82
    end: 293
  - title: "Caída Yeco + post-caída"
    start: 293
    end: 391
  - title: "Llavín + climax compañero + casi le paso por encima"
    start: 391
    end: 621
  - title: "Resolución Jacó + pinchazo + Tulín"
    start: 621
    end: 791
  - title: "Cierre"
    start: 791
    end: 855
```
