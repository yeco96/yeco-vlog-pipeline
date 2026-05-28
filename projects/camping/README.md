# Camping — Proyecto pendiente

Material crudo recibido. Vlog **no producido aún**.

## Detalles del material

- **Clips**: 18 (GX013917, GX013918, GX013920-022, ...)
- **Tamaño**: 2.3 GB
- **Origen**: secuencia GoPro consecutiva sugiere camping/breve viaje
- **Ubicación**: `projects/camping/raw/`

## Próximos pasos

```bash
# 1. Análisis automático (~5 min)
python scripts/inventory.py
python scripts/detect_rotation.py projects/camping
python scripts/extract_gps_batch.py projects/camping
python scripts/whisper_batch.py projects/camping
python scripts/analyze_intensity.py projects/camping

# 2. Anotar clips manualmente
cp templates/clip_annotation.yaml projects/camping/clip_annotation.yaml
# Editar — describir cada clip, momentos clave, exclusiones

# 3. Build timeline custom
# (Claude lo escribe a mano según anotación + análisis)

# 4. Render
python scripts/render_v3.py projects/camping/work/timeline_v3.json
```

## Pendiente

- Confirmar ubicación/fecha del camping con el usuario
- Llenar clip_annotation.yaml
- Diseño narrativo (¿es vlog corto independiente o parte de serie?)
