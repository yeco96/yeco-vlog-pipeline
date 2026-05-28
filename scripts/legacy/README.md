# scripts/legacy/

Archivos obsoletos preservados como referencia histórica. **No usar en producción.**

| Archivo | Qué era | Por qué está aquí |
|---|---|---|
| `render_pipeline.py` | Primera versión del render (sin LUT, color con eq+colorbalance manual, fuente Montserrat) | Superseded por `seed/scripts/render_v3.py` desde mayo 2026. Mantenido por referencia histórica. |
| `render_v5.py` | "Kitchen sink edition" experimental con film grain, SFX timing, music crossfade, ambient track, compand, CRF 20, AAC 256k, chromatic aberration | Sus features útiles fueron **portadas al `render_v3.py` canonical** en el merge de mayo 2026. Ken Burns NO portado porque `zoompan` crashea con `Cannot allocate memory` al 16% con ~40 clips (ver comentario en `render_v5.py:54`). Reimplementar como pre-render por clip + concat antes de habilitar. |
| `whisper_poc.py` | Proof of concept de Whisper sobre un solo clip | Reemplazado por `whisper_batch.py` (batch processing + cache por clip). |
| `retranscribe_collapsed.py` | Script one-off para re-transcribir 8 clips colapsados de Providencia + Quepos con `large-v3` + `word_timestamps=True` | Útil como **template** de cómo invocar large-v3 sobre clips críticos. La lista de clips es data-specific (mayo 2026). Para uso futuro: copiar y adaptar la lista `CLIPS`. |
| `overnight_chain.sh` | Cadena overnight one-shot que ejecutó render Providencia v2 + post-render + POAS pipeline completo en una corrida nocturna | Histórico — corrió exitosamente, ya no se reusa porque las cadenas overnight ahora son ad-hoc. |

## Por qué no se borra

1. **Referencia histórica**: documenta decisiones de diseño previas
2. **Templates**: algunos (como `retranscribe_collapsed.py`) son útiles como base
3. **Recuperación**: si una feature portada está bugged, podemos comparar con el original
4. **Tamaño insignificante**: <50KB total

## Promoción a canonical

Si alguna feature de aquí se necesita en producción, portar al script canonical
en `seed/scripts/` (no editar legacy). Los renders canonicales son:

- **`seed/scripts/render_v3.py`** (= `scripts/render_v3.py` por hardlink) — único render
  vigente con todas las features mergeadas.
