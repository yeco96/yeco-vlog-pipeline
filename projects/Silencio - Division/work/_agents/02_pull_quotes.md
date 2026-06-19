# 02 · Pull-quotes candidatos — Silencio y División (PILOT v5)

```yaml
from: 02_guionista
to: 04_estratega-retencion, 05_arquitecto-escenas, 06_editor
project: Silencio - Division
stage: guion
status: done
confidence: 0.82
created_at: 2026-06-18
```

> Candidatos a texto en pantalla, **literales del transcript** (`transcripts_master.json`), cada uno
> con clip + timecode. Audio grabado SIN micrófono → varios van con ⚠️verificar de oído (no se
> hornean hasta confirmar; van como marcadores azules en el XML de Premiere). Economía del canal:
> máx ~1 pull-quote cada ~90 s; MAYÚSCULAS solo el título. El paper edit del PILOT vive en
> `work/paper_edit_pilot.md`; el legacy `paper_edit.md` queda intacto.

## Título (única vez en MAYÚSCULAS)
- **SILENCIO Y DIVISIÓN** — sobre GX014263 in 2.0 (cara de Yeco, 6am). Title card temprano (<15 s).

## Pull-quotes confirmados (audio claro, sin flag)
| # | clip | quote_start–end | cita literal | función |
|---|---|---|---|---|
| 1 | GX014263 | 12–16 | "esta vez sí sé para dónde vamos" | hook / promesa |
| 2 | GX014265 | 2–5 | "el famoso Pifo" | ruta (corrige "Pito"→"Pifo" del legacy) |
| 3 | GX014271 | 8–12 | "no es un barro, es un mar de barro" | barro |
| 4 | GX014272 | 1–5 | "hemos llegado a la Costanera" | payoff costa |
| 5 | GX014289 | 25–29 | "mira cómo se mueve esto" | clímax puente |
| 6 | GX014292 | 1–4 | "estamos en Silencio" | waypoint = título |
| 7 | GX014296 | 2–5 (sobre in 206) | "qué lindo este aire" | reveal altura |
| 8 | GX014305 | 1–4 | "se ve como azul" | quebrada azul |
| 9 | GX014307 | 18–21 | "qué linda catarata" | catarata |
| 10 | GX014319 | 20–23 | "huellas de anta" | fauna única (clímax) |

## Pull-quotes NUEVOS / clave del PILOT
| # | clip | quote_start–end | cita literal | función | flag |
|---|---|---|---|---|---|
| **G1** | GX014318 | ~13–17 (sobre in 200, ver nota) | **"a mí lo que me preocupa es que no tengo gasolina"** | **PLANTA el loop de gasolina temprano** | ⚠️verificar de oído |
| G1b | GX014318 | (mismo clip, ~219–222 abs) | "yo de gasolina tengo 100km… yo tengo como para 30km" | refuerza la apuesta (opcional, en nota no horneada) | ⚠️verificar de oído |
| C1 | GX014326 | 5–9 | **"yo llevo reservas ya"** | paga el loop de gasolina (cierre) | ⚠️verificar de oído |
| C2 | GX014327 | 4–6 | "voy bajando" | callback "volver a casa" | ⚠️verificar de oído |

> **Nota técnica G1 (para el editor 06):** la frase de gasolina está en GX014318 en tiempo absoluto
> ~213.4–216.4 s. En el PILOT este momento se usa como un clip EARLY corto e independiente
> (`in≈200 / out≈232`), con `pull_quote` y `quote_start`/`quote_end` calculados como **offset
> relativo al `in`** (igual que el legacy hace con GX014296: in 206, quote_start 2). Con `in=200`,
> la frase a abs 213.4 cae en quote_start ≈ 13.4. Confirmar de oído antes de hornear.

## Cierre emocional (sin pull-quote forzado)
El beat de reflexión va sobre **GX014310** (silencio deliberado, motor calla, neblina) — **sin texto**
en pantalla: el silencio es el instrumento. El payoff de gasolina llega justo después con C1, y el
callback a casa con C2. Esto cumple "silencio antes del payoff" (guía §8).

## Handoff
- Para **04 (Retención)**: el hook abre con la quote #1 antes del seg 15; el loop de gasolina (G1) se
  planta en el bloque 2–3 y se cobra en C1. Mapear payoff.
- Para **06 (Editor)**: respetar offsets relativos al `in`; G1 y los C* van como `pull_quote` con flag
  en la `note` ("⚠️verificar de oído") para que NO se horneen sin confirmación.
- Reglas: nada inventado; todas las citas son literales del transcript. MAYÚSCULAS solo el título.
