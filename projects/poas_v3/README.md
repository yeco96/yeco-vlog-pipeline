# Poás v3 — Volcán Poás

Vlog del Volcán Poás. **Renderizado, pendiente review antes de subir a YouTube.**

## Detalles del viaje

- **Material**: 71 clips, ~22GB (subset de `raw/POAS/` master con 241 archivos)
- Anotación humana: pendiente de llenar en `clip_annotation.yaml`

## Outputs en `output/`

- `poas_v3.mp4` — long-form principal
- `poas_v3.srt` — subtítulos
- `poas_v3_SHORTS.mp4` + `poas_v3_SHORT_landscape.mp4` — vertical + master horizontal
- `thumbnail_poas_v3.jpg`
- `poas_v3_description.txt` — descripción YouTube
- `vlog_v3.1_Poas.mp4` — versión adicional (probable test/iteración)

## Re-renderizar

```bash
python scripts/render_v3.py projects/poas_v3/work/timeline_v3_poas.json
```

## Pendiente

- Llenar `clip_annotation.yaml` (template en `templates/clip_annotation.yaml`)
- Decidir si `raw/POAS/` (master 241 archivos en `raw/` ROOT) reemplaza o complementa el subset actual de 142 archivos
- Validar render + subir a YouTube
