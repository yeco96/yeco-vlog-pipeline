# Propuesta de extensión a 25 min — quepos_2025-06-22

_Generado por `propose_timeline_extension.py`. **Requiere revisión humana.**_

## Resumen

- Duración actual: 683s (11.4 min) — 27 clips
- Propuesta: +356s (5.9 min) en 16 clips nuevos
- Total propuesto: **17.3 min** (target 25)

## Clips propuestos (en orden cronológico GoPro)

| Clip | in | out | dur | Dims | Agg | Peak | Razón |
|---|---|---|---|---|---|---|---|
| `GX013878.MP4` | 0 | 23 | 23s | CIN + STO | 173 | CIN | propuesto |
| `GX013879.MP4` | 0 | 24 | 24s | ADR + CIN | 122 | CIN | propuesto |
| `GX013880.MP4` | 0 | 23 | 23s | CIN + STO | 136 | CIN | propuesto |
| `GX013882.MP4` | 0 | 26 | 26s | CIN + STO | 168 | CIN | propuesto |
| `GX013883.MP4` | 0 | 12.65 | 13s | STO | 42 | STO | propuesto |
| `GX013884.MP4` | 12 | 42 | 30s | ADR + STO | 93 | ADR | propuesto |
| `GX013885.MP4` | 22 | 37.6 | 16s | ADR + STO | 93 | ADR | propuesto |
| `GX013893.MP4` | 261 | 276.0 | 15s | ADR + CIN | 143 | CIN | propuesto |
| `GX013897.MP4` | 0 | 10.5 | 10s | CIN + STO | 180 | CIN | propuesto |
| `GX013904.MP4` | 0 | 18.6 | 19s | CIN | 48 | CIN | propuesto |
| `GX013907.MP4` | 0 | 29.0 | 29s | STO | 25 | STO | propuesto |
| `GX013908.MP4` | 3 | 33 | 30s | ADR + STO | 90 | CIN | propuesto |
| `GX013913.MP4` | 85 | 115 | 30s | CIN + STO | 220 | CIN | propuesto |
| `GX013914.MP4` | 25 | 55 | 30s | CIN | 60 | CIN | propuesto |
| `GX013915.MP4` | 0 | 14.88 | 15s | STO | 60 | STO | propuesto |
| `GX013916.MP4` | 0 | 23.92 | 24s | STO | 58 | STO | propuesto |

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
python scripts/render_v3.py projects\quepos_2025-06-22\work\timeline_v3_proposed_25min.json --proxy

# Full
python scripts/render_v3.py projects\quepos_2025-06-22\work\timeline_v3_proposed_25min.json --target=youtube
```

## Validation

```bash
python scripts/validate_pacing.py projects\quepos_2025-06-22\work\timeline_v3_proposed_25min.json
```