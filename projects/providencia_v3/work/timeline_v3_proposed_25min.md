# Propuesta de extensión a 25 min — providencia_v3

_Generado por `propose_timeline_extension.py`. **Requiere revisión humana.**_

## Resumen

- Duración actual: 694s (11.6 min) — 30 clips
- Propuesta: +193s (3.2 min) en 17 clips nuevos
- Total propuesto: **14.8 min** (target 25)

## Clips propuestos (en orden cronológico GoPro)

| Clip | in | out | dur | Dims | Agg | Peak | Razón |
|---|---|---|---|---|---|---|---|
| `GX013953.MP4` | 0 | 5.94 | 6s | STO | 40 | STO | propuesto |
| `GX013955.MP4` | 0 | 7.94 | 8s | STO | 46 | STO | propuesto |
| `GX013956.MP4` | 0 | 5.67 | 6s | STO | 63 | STO | propuesto |
| `GX013957.MP4` | 0 | 7.94 | 8s | STO | 53 | STO | propuesto |
| `GX013958.MP4` | 0 | 5.97 | 6s | STO | 60 | STO | propuesto |
| `GX013960.MP4` | 0 | 8.91 | 9s | STO | 60 | STO | propuesto |
| `GX013963.MP4` | 6.855 | 36.855000000000004 | 30s | STO | 54 | STO | propuesto |
| `GX013964.MP4` | 0.21499999999999986 | 30.215 | 30s | STO | 81 | STO | propuesto |
| `GX013965.MP4` | 0 | 14.45 | 14s | STO | 61 | STO | propuesto |
| `GX013967.MP4` | 30 | 40.5 | 10s | CIN + STO | 199 | CIN | propuesto |
| `GX013975.MP4` | 0 | 7.81 | 8s | STO | 60 | STO | propuesto |
| `GX013981.MP4` | 6.504999999999999 | 36.504999999999995 | 30s | STO | 83 | STO | propuesto |
| `GX013983.MP4` | 0 | 3.77 | 4s | STO | 40 | STO | propuesto |
| `GX013986.MP4` | 0 | 5.97 | 6s | STO | 63 | STO | propuesto |
| `GX013987.MP4` | 0 | 5.97 | 6s | STO | 40 | STO | propuesto |
| `GX013991.MP4` | 0 | 5.97 | 6s | STO | 40 | STO | propuesto |
| `GX013992.MP4` | 0 | 5.97 | 6s | STO | 40 | STO | propuesto |

## Revisión humana requerida

Para cada clip propuesto, validar:
1. **in/out** — los rangos se infirieron del pico de score ±8s pre / ±22s post. Ajustar manualmente.
2. **rotate180** — default `false`. Verificar con `orientation_cv.json` o visual.
3. **act/chapter** — todos marcados `proposed_extension`. Asignar a chapter correcto.
4. **narrative fit** — el orden cronológico es default; reorder si la narrativa lo pide.
5. **overlays** — clips propuestos no tienen title/timestamp/stats/pull_quote. Agregar si aporta.
6. **music_schedule** — al cambiar duración total, los volume changes de música pueden necesitar ajuste.

## Rendering

```bash
# Preview rápido (proxies)
python scripts/render_v3.py projects\providencia_v3\work\timeline_v3_proposed_25min.json --proxy

# Full
python scripts/render_v3.py projects\providencia_v3\work\timeline_v3_proposed_25min.json --target=youtube
```

## Validation

```bash
python scripts/validate_pacing.py projects\providencia_v3\work\timeline_v3_proposed_25min.json
```