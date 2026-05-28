# AGENTS.md — Instrucciones para agentes AI

Convención [AGENTS.md](https://agentsmd.org/) — algunos tools cargan este
archivo automáticamente además de `CLAUDE.md` y `README.md`.

## Repo en una línea

Pipeline de producción de vlogs moto para el canal @yecoCR — convierte clips
GoPro crudos en vlogs YouTube de 22-30 min + Shorts + thumbnail + SRT +
descripción, con scoring multi-dimensional (adrenaline + cinematic + story),
auto-generación de timeline desde anotación YAML, y validación de pacing.

## Orden de lectura obligatorio

1. **`CLAUDE.md`** (raíz) — restricciones globales del proyecto (auto-loaded por Claude Code)
2. **`docs/COMO_HACER_UN_VIDEO.md`** — master playbook con pipeline 10 fases + índice scripts/docs + decision trees
3. **`docs/OBJETIVO.md`** — norte editorial del canal (manda sobre cualquier otro doc en decisiones creativas)
4. **`projects/<viaje>/status.yaml`** del proyecto activo — estado actual + decisiones previas

Si no leíste esos 4 archivos completos, **no toques nada**.

## Workflow por sesión (8 pasos)

```
1. Identificar proyecto activo (ls projects/ o pregunta al usuario)
2. Leer status.yaml del proyecto → identificar stage actual
3. Leer COMO_HACER_UN_VIDEO.md para la fase que sigue
4. Validar pre-requisitos (disco libre, orientation_final, etc.)
5. Ejecutar la fase (comando exacto del playbook)
6. Validar outputs intermedios
7. Actualizar status.yaml:
   - stages.<fase>: done
   - decisions: + entry (date, phase, decision, rationale, made_by)
   - last_updated: hoy
   - outputs: marcar present:true los nuevos
8. Commit en español (1-2 líneas) + reportar al humano qué hizo + qué falta
```

## Reglas no-negociables

- **NUNCA `git push`** sin autorización explícita del usuario.
- **NUNCA `--no-verify`** ni `--no-gpg-sign`.
- **NUNCA `git add .`** literal — stagear file-by-file lo que tocaste.
- **NUNCA destruir** `raw/`, `output/`, `work/` sin confirmar.
- **NUNCA renderizar** sin verificar `df -h /c` ≥ 5GB (causa ENOSPC = crash raro).
- **NUNCA proponer** un climax sin validar contra `score_adrenaline` o sin que el usuario lo marque.
- **NUNCA inventar pull-quotes** — siempre del transcript literal.
- **NUNCA cambiar** defaults del canal (LUT, fonts, audio targets) sin documentar `overrides[]` en `status.yaml`.

## Capacidades disponibles

55 scripts en `scripts/` agrupados por fase del pipeline. Catalogados en
`COMO_HACER_UN_VIDEO.md` §"Índice de scripts". Highlights:

- **Análisis**: `inventory.py`, `whisper_batch.py`, `analyze_intensity.py`, `extract_gps_batch.py`
- **Scoring**: `score_adrenaline.py`, `score_cinematic.py`, `score_story.py`, `build_creative_summary.py`
- **Timeline**: `build_annotation_draft.py` (auto-pre-fill YAML), `clip_annotation_to_timeline.py`, `propose_timeline_extension.py`
- **Validación**: `validate_pacing.py` (5 chequeos creativos)
- **Render**: `render_v3.py` (canonical, con `--proxy`, `--target`, `--no-rnnoise`)
- **Post**: `generate_srt.py`, `auto_reframe_shorts.py`, `generate_thumbnail_variants.py`

## Límites conocidos (no inventar fix, documentar y escalar)

- Sin GPU NVIDIA — render CPU x264 (~25-40 min full 1080p).
- ffmpeg crashea con muchos arnndn instances → auto-disable RNNoise cuando >3 clips con audio (ya implementado).
- Whisper medium colapsa clips >7 min → re-correr `whisper_retranscribe_largev3.py --clip=X` para los críticos.
- Sin acceso a YouTube Analytics — no se puede cerrar feedback loop de retention.

## Cuando dudes

Pregunta al usuario en lugar de inventar. Especialmente:
- ¿Es serie o single vlog? (afecta duración + cortes)
- ¿Marcar este clip como climax? (decisión narrativa)
- ¿Liberar disco / borrar `work/_old_root_scratch/`? (acción potencialmente destructiva)
- ¿Subir a YouTube? (acción irreversible visible al público)

---

**Última actualización**: 2026-05-28. Si cambia el playbook, actualizar acá también.
