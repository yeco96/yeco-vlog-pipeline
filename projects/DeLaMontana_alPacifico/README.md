# Montana — "De La Montaña al Pacífico"

Vlog del primer viaje editado (Los Santos → Quepos vía Puriscal). **Publicado en YouTube**.

## Detalles del viaje

- **Ruta**: Los Santos (Dota/Tarrazú) → cordillera offroad → Puriscal → bajada Pacífico → Quepos / Manuel Antonio (camping) → regreso día 2 a Tarrazú
- **Duración**: 2 días, 2 motos
- **Motos**: Honda CRF250L + Honda CRF230
- **Riders**: Yeco (narrador) + Deiby (compañero)
- **Material**: 71 clips GoPro Hero, ~23GB
- **Climax**: caída GX022997 0:19-0:24 + encuentro con señora que ofrece cataratas + cruces de río 6:00-6:31 GX013016

## Outputs

En `output/`:
- `vlog_v3_*.mp4` (long-form 11-16 min)
- `*.srt` (subtítulos español quemados en primeros 90s + completo)
- `*_SHORTS.mp4` (vertical 9:16, 60-90s)
- `thumbnail.jpg` (1920x1080)
- `*_description.txt` (capítulos YouTube + atribuciones + hashtags)

## Re-renderizar

```bash
python scripts/render_v3.py projects/montana/work/timeline_v3.json
```

Output va a `projects/montana/output/` (self-contained).

Para Shorts y thumbnail variantes:
```bash
python scripts/auto_reframe_shorts.py projects/montana/output/vlog_v3_*.mp4
python scripts/generate_thumbnail_variants.py projects/montana/output/vlog_v3_*.mp4
```

## Drafts históricos (archivados)

`work/_archive/2026-05-23_timeline_drafts/` contiene versiones intermedias del timeline (v2, v4, v5, BACKUP). NO usar — son iteraciones previas que llevaron a `work/timeline_v3.json` final.

`work/_archive/2026-05-23_old_root_scratch/` contiene contact sheets, intensity análisis, transcripts y vidstab demos generados durante producción cuando todavía existía el modelo de scratch raíz compartido. Incluye material que pertenecía a otros viajes (intensity_quepos, intensity_providencia, poas_thumb_candidates) y quedó barrido aquí al separar projects/. Política: candidato a borrado >30 días con `archive_project.py --prune-old`.
