# Proyecto providencia_2025-07-03

## Estructura self-contained

```
providencia_2025-07-03/
├── raw/              54 MP4 + LRV (hardlinks a originales en raw/)
├── work/
│   ├── inventory.json            metadata clips
│   ├── rotation.json             flips por clip
│   ├── gps_track.json            GPS bbox + first/last
│   ├── geocode.json              lugares (Nominatim)
│   ├── transcripts/              54 transcripts Whisper medium
│   ├── gpx/                      54 GPX por clip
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

## Hallazgos posteriores (large-v3 verification, 2026-05-23)

- **Local del taller (GX013969 0:15-0:20)**: nombre completo es **Armando Céspedes** de **Zapotal** (medium solo agarró "Armando")
- Si re-editás este vlog, considerar extender GX013969 en:0 out:24 con pull_quote "ARMANDO CESPEDES · ZAPOTAL" para honrar al local
- Re-transcripts large-v3 en `work/transcripts_v3/` para 5 clips críticos
