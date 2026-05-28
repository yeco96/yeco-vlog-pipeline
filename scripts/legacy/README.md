# scripts/legacy/

Archivos obsoletos preservados como referencia histórica. **No usar en producción.**

| Archivo | Qué era | Por qué está aquí |
|---|---|---|
| `render_v5.py` | "Kitchen sink edition" experimental con film grain, SFX timing, music crossfade, ambient track, compand, CRF 20, AAC 256k, chromatic aberration | Sus features útiles fueron **portadas al `render_v3.py` canonical** en el merge de mayo 2026. Ken Burns NO portado porque `zoompan` crashea con `Cannot allocate memory` al 16% con ~40 clips (ver comentario en `render_v5.py:54`). Reimplementar como pre-render por clip + concat antes de habilitar. |
| `retranscribe_collapsed.py` | Script one-off para re-transcribir 8 clips colapsados de Providencia + Quepos con `large-v3` + `word_timestamps=True` | Útil como **template** de cómo invocar large-v3 sobre clips críticos. La lista de clips es data-specific (mayo 2026). Para uso futuro: copiar y adaptar la lista `CLIPS`. |
| `overnight_chain.sh` | Cadena overnight one-shot que ejecutó render Providencia v2 + post-render + POAS pipeline completo en una corrida nocturna | Histórico — corrió exitosamente, ya no se reusa porque las cadenas overnight ahora son ad-hoc. |
| `_*.py` (varios) | Helpers one-shot de migraciones estructurales (mayo 2026): unify scripts, redistribute per-project, reorganize work, refactor scripts, fix refactor bugs, consolidate scripts, flatten seed, move raw/output | Ya ejecutados. Preservados como **documentación de los pasos** del cleanup en caso de necesitar entender qué se movió/cambió. |

**Eliminados (truly dead)**:
- `render_pipeline.py` — primera versión sin LUT, 100% supersedida. No volverá a correr.
- `whisper_poc.py` — proof of concept de 1 clip, reemplazado por `whisper_batch.py`.

## Por qué no se borra

1. **Referencia histórica**: documenta decisiones de diseño previas
2. **Templates**: algunos (como `retranscribe_collapsed.py`) son útiles como base
3. **Recuperación**: si una feature portada está bugged, podemos comparar con el original
4. **Tamaño insignificante**: <50KB total

## Promoción a canonical

Si alguna feature de aquí se necesita en producción, portar al script canonical
en `scripts/` (no editar legacy). Los renders canonicales son:

- **`scripts/render_v3.py`** (= `scripts/render_v3.py` por hardlink) — único render
  vigente con todas las features mergeadas.
