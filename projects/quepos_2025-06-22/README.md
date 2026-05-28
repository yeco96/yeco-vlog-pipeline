# Proyecto quepos_2025-06-22

## Estructura self-contained

```
quepos_2025-06-22/
├── raw/              39 MP4 + LRV (hardlinks a originales en raw/)
├── work/
│   ├── inventory.json            metadata clips
│   ├── rotation.json             flips por clip
│   ├── gps_track.json            GPS bbox + first/last
│   ├── geocode.json              lugares (Nominatim)
│   ├── transcripts/              39 transcripts Whisper medium
│   ├── gpx/                      39 GPX por clip
│   ├── intensity_*/              (si aplica) audio+visual per clip
│   ├── adrenaline_*.json         top momentos
│   ├── timeline_v3*.json         EDL principal + Shorts
│   └── contact_sheet_*.jpg       previews
├── output/                       entregables finales (mp4, srt, shorts, thumb, desc)
└── scripts/                      scripts custom de este proyecto
    ├── analyze_intensity_*.py
    ├── score_adrenaline_*.py
    ├── build_timeline_*.py
    └── post_render_*.py
```

## Re-editar este vlog

1. Editar `work/timeline_v3_*.json` (cambiar in/out, pull_quote, orden de clips)
2. Verificar que los hardlinks a `raw/` root estén vigentes (si no, recrearlos con Python `os.link`)
3. Re-renderizar: `python ../../seed/scripts/render_v3.py work/timeline_v3_*.json`
4. Re-correr post: `python scripts/post_render_*.py`

## Volver a generar timeline desde scratch

1. `python scripts/build_timeline_*.py` (modificar la lista `clips=[]` en el script)
2. Continúa desde paso 3 arriba

## Reanálisis intensidad

`python scripts/analyze_intensity_*.py` (cachea por clip, idempotente)
