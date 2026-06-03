# Paper edit — projects/carara (v2)

> Estructura textual del video. Aprobar este doc ANTES de generar el timeline JSON.
> Editar libremente: mover beats, cambiar clips, agregar notas. Después marcar `approved: true` abajo.

**Historia elegida**: B (problema/reto: caida YECO + caida companero + Yeco casi le pasa por encima)
**Título provisional**: Casi le paso por encima — De Tarrazu a Carara
**Duración objetivo**: 16 min (955s)
**Climax**: GX014196.MP4 (segmento narrado del "casi le paso por encima")
**Hook**: visual caida Yeco + voz "ya lo pase por encima" (overlap)
**Filosofia**: cada escena visible = barro o adrenalina. Contexto/transicion minimo.

---

## Beats (v2 — 23 beats, 15:55)

| # | Tiempo | Beat | Clip | in-out | Notas |
|---:|---:|---|---|---|---|
| 1 | **00:00** | Hook visual CAIDA + voz | `GX014187.MP4` 145-157s | (12s) Frame caida + voz overlay "ya lo pase por encima" |
| 2 | **00:12** | Title card sobre paisaje | `GX014178.MP4` 5-18s | (13s) Wide 1398m + titulo minusculas |
| 3 | **00:25** | Salida outsider | `GX014173.MP4` 0-25s | (25s) "yo no se ni con quien voy" |
| 4 | **00:50** | Foreshadow ironico | `GX014176.MP4` 0-15s | (15s) "no me he caido ni nada" — irónico antes de caer |
| 5 | **01:05** | Geografia rapida | `GX014181.MP4` 0-20s | (20s) "San Mateo, Orotina, Tarcoles" |
| 6 | **01:25** | Lastre arranca | `GX014183.MP4` 60-85s | (25s) "viene lo bonito" |
| 7 | **01:50** | 🔥 MAJADITOS (barro) | `GX014184.MP4` 0-30s | (30s) "que rico andar asi majaditos" |
| 8 | **02:20** | 🔥 Pique selva | `GX014192.MP4` 88-110s | (22s) "que lindo pique" |
| 9 | **02:42** | 🔥 Barriales | `GX014193.MP4` 0-25s | (25s) "Malastre + barriales pero todo bajo control" |
| 10 | **03:12** | 🔥 CRUCE DE POZA | `GX014176.MP4` 200-260s | (60s) "estan sacando uno + por la poza pasan" |
| 11 | **04:12** | 🔥 Cuadron solo | `GX014199.MP4` 0-19s | (20s) "ellos se fueron adelante" |
| 12 | **04:32** | 🔥 **TU CAIDA** | `GX014187.MP4` 135-173s | (38s) pre + caida + parar moto |
| 13 | **05:10** | Narracion post-caida | `GX024177.MP4` 25-115s | (90s) "esa es la cagada, ya tenia el barro bajo" |
| 14 | **06:40** | Rodillera revision | `GX014188.MP4` 88-118s | (30s) "la rodillera de la perna, que riesgo" |
| 15 | **07:10** | Llavin perdido | `GX014189.MP4` 0-60s | (60s) "se le quedo el llavin, pero ya solucionamos" |
| 16 | **08:10** | CLIMAX A — reserva | `GX014196.MP4` 0-110s | (110s) "estoy en reserva, lejos de Jaco" |
| 17 | **10:00** | CLIMAX B — costillas | `GX014196.MP4` 200-300s | (100s) "las costillas si es las costillas" |
| 18 | **11:40** | CLIMAX C — casi le paso por encima | `GX014196.MP4` 432-487s | (55s) "yo crei que le habia pasado por encima" |
| 19 | **12:35** | Resolucion Jaco | `GX024196.MP4` 60-90s | (30s) "ocupa comida pues" — llegaron, comieron |
| 20 | **13:05** | Pinchazo + ayuda | `GX014200.MP4` 0-60s | (60s) "me ayudaron a montar la llanta" |
| 21 | **14:05** | Llegada Tulin | `GX014198.MP4` 0-60s | (60s) "hemos llegado a Tulin" |
| 22 | **15:05** | Cierre fatiga | `GX014201.MP4` 0-27s | (27s) "3 horas de la casa" |
| 23 | **15:32** | Outro paisaje | `GX014197.MP4` 60-83s | (23s) "que bonito" + fade |

> Diferencias vs v1: +foreshadow ironico, +bloque offroad (majaditos/pique/barriales/cruce/cuadron),
> +**caida Yeco** (beat 12 — el momento mismo), +narracion post-caida (GX024177),
> +rodillera (GX014188), +resolucion Jaco (GX024196). Eliminado paisaje contemplativo
> GX014180. Hook ahora es visual+voz overlay en vez de talking head puro.

## Checklist retencion YouTube

- [x] Hook visual (caida en pantalla) **antes de 0:05**
- [x] Promesa (voz "ya lo pase por encima") **antes de 0:12**
- [x] Contexto (titulo + outsider) **antes de 1:00**
- [x] No hay carretera seguida >30s — bloque offroad alterna cada 20-30s con pull-quote
- [x] Payoff (climax C) **entre 73-78%**
- [x] Cierre **<60s** (beats 22+23 = 50s)

---

## Aprobación

```yaml
approved: true
aprobado_por: "Usuario (re-arme v2 con foco barro+adrenalina y caida Yeco)"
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
    src: GX014187.MP4
    in: 145
    out: 157
    rol: hook
    note: "Hook visual: caida Yeco (frames 2:25-2:37) + voz overlay 'ya lo pase por encima'"
    pull_quote: "ya lo pase por encima"
    quote_offset: 2.0
    quote_dur: 5.0
  - n: 2
    src: GX014178.MP4
    in: 5
    out: 18
    rol: contexto
    note: "Wide 1398m + title card minusculas 'casi le paso por encima'"
    pull_quote: "casi le paso por encima"
    quote_offset: 2.0
    quote_dur: 5.0
  - n: 3
    src: GX014173.MP4
    in: 0
    out: 25
    rol: salida
    note: "Outsider: yo no se ni con quien voy"
    pull_quote: "yo no se ni con quien voy"
    quote_offset: 2.0
    quote_dur: 4.0
  - n: 4
    src: GX014176.MP4
    in: 0
    out: 15
    rol: salida
    note: "Foreshadow ironico antes de la caida"
    pull_quote: "no me he caido ni nada"
    quote_offset: 8.0
    quote_dur: 4.0
  - n: 5
    src: GX014181.MP4
    in: 0
    out: 20
    rol: ruta
    note: "Geografia rapida: San Mateo - Orotina - Tarcoles"
    pull_quote: "San Mateo, Orotina, Tarcoles"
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
    pull_quote: "que rico andar asi, majaditos"
    quote_offset: 2.0
    quote_dur: 4.0
  - n: 8
    src: GX014192.MP4
    in: 88
    out: 110
    rol: offroad
    note: "Pique selva con grito"
    pull_quote: "que lindo pique"
    quote_offset: 2.0
    quote_dur: 3.0
  - n: 9
    src: GX014193.MP4
    in: 0
    out: 25
    rol: offroad
    note: "Malastre + barriales narrados"
    pull_quote: "barriales pero todo bajo control"
    quote_offset: 12.0
    quote_dur: 5.0
  - n: 10
    src: GX014176.MP4
    in: 200
    out: 260
    rol: offroad
    note: "CRUCE DE POZA — estan sacando uno + por la poza pasan"
    pull_quote: "por la poza estan pasando"
    quote_offset: 47.0
    quote_dur: 5.0
  - n: 11
    src: GX014199.MP4
    in: 0
    out: 19
    rol: offroad
    note: "Cuadron solo, abandonado por el grupo"
    pull_quote: "ellos se fueron adelante"
    quote_offset: 10.0
    quote_dur: 4.0
  - n: 12
    src: GX014187.MP4
    in: 135
    out: 173
    rol: climax
    note: "🔥 CAIDA YECO: pre 2:15 + caida 2:27 + moto piso 2:28 + me paro 2:32 + paro moto 2:39"
    pull_quote: "rumbo al piso"
    quote_offset: 12.0
    quote_dur: 4.0
  - n: 13
    src: GX024177.MP4
    in: 25
    out: 115
    rol: momento_humano
    note: "Narracion post-caida: esa es la cagada, ya tenia el barro bajo"
    pull_quote: "ya tenia el barro bajo"
    quote_offset: 8.0
    quote_dur: 5.0
  - n: 14
    src: GX014188.MP4
    in: 88
    out: 118
    rol: momento_humano
    note: "Revision rodillera post-golpe"
    pull_quote: "la rodillera de la perna, que riesgo"
    quote_offset: 5.0
    quote_dur: 5.0
  - n: 15
    src: GX014189.MP4
    in: 0
    out: 60
    rol: problema_tecnico
    note: "Llavin perdido (drama menor, alivio comico)"
    pull_quote: "se le quedo el llavin"
    quote_offset: 2.0
    quote_dur: 4.0
  - n: 16
    src: GX014196.MP4
    in: 0
    out: 110
    rol: problema_tecnico
    note: "CLIMAX A: Estoy en reserva yo, ya — sin gasolina lejos de Jaco"
    pull_quote: "estoy en reserva"
    quote_offset: 1.0
    quote_dur: 4.0
  - n: 17
    src: GX014196.MP4
    in: 200
    out: 300
    rol: momento_humano
    note: "CLIMAX B: companero cayo, costillas, grupo decide caminar"
    pull_quote: "las costillas si es las costillas"
    quote_offset: 20.0
    quote_dur: 5.0
  - n: 18
    src: GX014196.MP4
    in: 432
    out: 487
    rol: climax
    note: "CLIMAX C: yo crei que le habia pasado por encima (pull-quote oro)"
    pull_quote: "yo le pase por encima"
    quote_offset: 8.0
    quote_dur: 5.0
  - n: 19
    src: GX024196.MP4
    in: 60
    out: 90
    rol: payoff
    note: "Resolucion Jaco: ocupa comida pues — llegaron, comieron"
    pull_quote: "ocupa comida pues"
    quote_offset: 2.0
    quote_dur: 4.0
  - n: 20
    src: GX014200.MP4
    in: 0
    out: 60
    rol: problema_tecnico
    note: "Pinchazo + ayudaron a montar la llanta"
    pull_quote: "me ayudaron a montar la llanta"
    quote_offset: 3.0
    quote_dur: 4.0
  - n: 21
    src: GX014198.MP4
    in: 0
    out: 60
    rol: payoff
    note: "Llegada a Tulin"
    pull_quote: "hemos llegado a Tulin"
    quote_offset: 2.0
    quote_dur: 4.0
  - n: 22
    src: GX014201.MP4
    in: 0
    out: 27
    rol: cierre
    note: "Cierre: faltan 15 para las 5, 3 horas de la casa"
    pull_quote: "3 horas de la casa"
    quote_offset: 14.0
    quote_dur: 5.0
  - n: 23
    src: GX014197.MP4
    in: 60
    out: 83
    rol: cierre
    note: "Outro: que bonito + fade"
    pull_quote: "que bonito"
    quote_offset: 4.0
    quote_dur: 4.0
chapters:
  - title: "Hook + cold open"
    start: 0
    end: 65
  - title: "Salida y descenso al Pacifico"
    start: 65
    end: 85
  - title: "Offroad: lastre, barro, barriales, cruce, cuadron"
    start: 85
    end: 272
  - title: "Caida Yeco + narracion post-caida"
    start: 272
    end: 430
  - title: "Llavin + climax compañero (reserva + costillas + casi le paso por encima)"
    start: 430
    end: 755
  - title: "Resolucion Jaco + pinchazo + Tulin"
    start: 755
    end: 905
  - title: "Cierre"
    start: 905
    end: 955
```
