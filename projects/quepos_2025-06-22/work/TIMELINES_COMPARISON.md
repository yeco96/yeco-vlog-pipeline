# Comparación de timelines — quepos_2025-06-22

_Generado por `compare_timelines.py`. 3 timelines comparados._

## Stats side-by-side

| Métrica | timeline_v3_auto.json | timeline_v3_proposed_25min.json | timeline_v3_quepos.json |
|---|---|---|---|
| Duración (min) | 14.7 | 17.3 | 11.4 |
| Entries | 39 | 43 | 27 |
| Clips únicos | 39 | 35 | 19 |
| Overlays (entries con title/ts/stats/quote) | 16 | 20 | 20 |
| Pull quotes | 16 | 18 | 18 |
| Music tracks | 4 | 8 | 8 |
| Chapters | 8 | 8 | 8 |
| Climax marcado | ✓ GX013888.MP4 | ✗ | ✗ |

## Distribución de acts

| Act | timeline_v3_auto.json | timeline_v3_proposed_25min.json | timeline_v3_quepos.json |
|---|---|---|---|
| ch1 | 0 | 4 | 4 |
| ch2 | 0 | 6 | 6 |
| ch3 | 0 | 2 | 2 |
| ch4 | 0 | 5 | 5 |
| ch5 | 0 | 3 | 3 |
| ch6 | 0 | 4 | 4 |
| climax | 1 | 0 | 0 |
| cold_open | 0 | 1 | 1 |
| interlude | 27 | 0 | 0 |
| intro | 0 | 1 | 1 |
| key_moment | 11 | 0 | 0 |
| outro | 0 | 1 | 1 |
| proposed_extension | 0 | 16 | 0 |

## Set comparison de clips únicos

### `timeline_v3_auto.json` vs `timeline_v3_proposed_25min.json`

- En **ambos**: 35
- Solo en `timeline_v3_auto.json`: 4 ['GX013887.MP4', 'GX013899.MP4', 'GX013900.MP4', 'GX013901.MP4']
- Solo en `timeline_v3_proposed_25min.json`: 0 

### `timeline_v3_auto.json` vs `timeline_v3_quepos.json`

- En **ambos**: 19
- Solo en `timeline_v3_auto.json`: 20 ['GX013878.MP4', 'GX013879.MP4', 'GX013880.MP4', 'GX013882.MP4', 'GX013883.MP4', 'GX013884.MP4', 'GX013885.MP4', 'GX013887.MP4']
- Solo en `timeline_v3_quepos.json`: 0 

## Diff de in/out para clips compartidos (primeros 10)

_Útil para ver qué tan distinta es la selección de cada timeline sobre el mismo clip._

| Clip | timeline_v3_auto.json (in–out) | timeline_v3_proposed_25min.json (in–out) | timeline_v3_quepos.json (in–out) |
|---|---|---|---|
| `GX013881.MP4` | (0–21) | (0–20) | (0–20) |
| `GX013886.MP4` | (15.76–75.76) | (0–30), (40–65) | (0–30), (40–65) |
| `GX013888.MP4` | (405–435) | (40–65), (150–175), (280–310), (500–528) | (40–65), (150–175), (280–310), (500–528) |
| `GX013889.MP4` | (78–108) | (0–25) | (0–25) |
| `GX013890.MP4` | (195–205.67) | (120–150) | (120–150) |
| `GX013891.MP4` | (0–26) | (0–22), (120–150) | (0–22), (120–150) |
| `GX013892.MP4` | (80–110) | (85–115) | (85–115) |
| `GX013894.MP4` | (9–37.2) | (0–18) | (0–18) |
| `GX013895.MP4` | (63–82.55) | (22–50) | (22–50) |
| `GX013896.MP4` | (0–20.65) | (0–20) | (0–20) |

## Lectura editorial

- **Spread de duración**: 11.4 → 17.3 min (5.9 min de diferencia)
- **2 timeline(s) sin climax marcado**: ['timeline_v3_proposed_25min.json', 'timeline_v3_quepos.json']. validate_pacing los señalará.
- **Clips solo en `timeline_v3_auto.json`** (no en ningún otro): 4. Si los otros son extensiones/refinamientos, considerá por qué `timeline_v3_auto.json` los incluye pero el resto no.

## Stats raw JSON

```json
[
  {
    "label": "timeline_v3_auto.json",
    "n_entries": 39,
    "n_unique": 39,
    "duration_s": 879.4,
    "duration_min": 14.7,
    "acts": {
      "interlude": 27,
      "climax": 1,
      "key_moment": 11
    },
    "overlay_count": 16,
    "pull_quotes_count": 16,
    "climax_clips": [
      "GX013888.MP4"
    ],
    "music_tracks": 4,
    "chapters": 8
  },
  {
    "label": "timeline_v3_proposed_25min.json",
    "n_entries": 43,
    "n_unique": 35,
    "duration_s": 1038.9,
    "duration_min": 17.3,
    "acts": {
      "proposed_extension": 16,
      "ch1": 4,
      "intro": 1,
      "ch2": 6,
      "outro": 1,
      "cold_open": 1,
      "ch3": 2,
      "ch4": 5,
      "ch5": 3,
      "ch6": 4
    },
    "overlay_count": 20,
    "pull_quotes_count": 18,
    "climax_clips": [],
    "music_tracks": 8,
    "chapters": 8
  },
  {
    "label": "timeline_v3_quepos.json",
    "n_entries": 27,
    "n_unique": 19,
    "duration_s": 682.7,
    "duration_min": 11.4,
    "acts": {
      "cold_open": 1,
      "intro": 1,
      "ch1": 4,
      "ch2": 6,
      "ch3": 2,
      "ch4": 5,
      "ch5": 3,
      "ch6": 4,
      "outro": 1
    },
    "overlay_count": 20,
    "pull_quotes_count": 18,
    "climax_clips": [],
    "music_tracks": 8,
    "chapters": 8
  }
]
```