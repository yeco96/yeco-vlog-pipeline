# scripts/legacy/

Archivos preservados como **referencia para implementar features futuras**. No usar en producción directa.

| Archivo | Para qué se preserva |
|---|---|
| `render_v5.py` | Reference implementation de features pendientes en `render_v3.py`: **SFX timing** (`adelay+amix` per evento), **music crossfade** entre tracks, **ambient track**, **chromatic aberration**. Cuando se implementen J-cuts reales o xfade entre chapters, ver acá primero. Ken Burns NO portado por bug de memory crash (`zoompan` con ~40 clips → "Cannot allocate memory" al 16%) — ver comentario en `render_v5.py:54`. |
| `retranscribe_collapsed.py` | Template para re-transcribir clips críticos con `large-v3` + `word_timestamps`. La lista de clips actual es data-specific de mayo 2026 (providencia + quepos) — copiar y adaptar `CLIPS` para nuevos proyectos. Hoy `scripts/whisper_retranscribe_largev3.py --clip=X` hace lo mismo parametrizado, pero esto sirve si querés hardcoded list. |
| `build_shorts_timeline.py` | Template del primer Shorts del canal — `SHORTS_CLIPS` hardcodea clips de un viaje específico (`GX022997`, `GX012987`…) + paths a `C:\…\video\work` raíz (estructura vieja, pre-`projects/<viaje>/`). Para Shorts nuevos usar `scripts/build_reels_timeline.py` (genérico, lee `adrenaline.json` del viaje). Vale como referencia de la receta de 7 cortes de 8-10s con HOOK + pueblos + climax + final. |
| `audio_analysis.py` | Waveform PNG + LUFS + BPM + clip-issue detection por clip. **Solapa con `scripts/analyze_intensity.py`** (loudness ebur128 + frame diff) y `scripts/analyze_music_beats.py` (BPM). Sólo el waveform PNG no está cubierto — si en algún momento se necesita visualizar amplitud por clip, portar esa función a un script chiquito independiente. Resto del código es duplicado. |
| `auto_detect_peaks.py` | Combina optical-flow magnitude + RMS audio + onset detection → `work/peak_moments.json`. **Solapa con `scripts/analyze_intensity.py` + `scripts/score_adrenaline.py`** (ambos detectan picos multi-señal con metodología más sofisticada — score_adrenaline incluye GPS speed + voice exclamación). El JSON output con `motion_score`/`audio_score`/`combined` por segundo puede inspirar formato de debug si hace falta. |

## Política de esta carpeta

- **Mantener solo lo que tiene valor de referencia futuro** (implementación a portar, template, decisión arquitectural documentada).
- **Borrar one-shots ejecutados** (migraciones, scripts de cleanup que corrieron y no se reusarán). Estos se commitearon en el momento que sirvieron y quedan trazables en `git log`.
- **Si se porta un feature de acá al render canonical**, agregar nota en este README y borrar el legacy.

## Borrado en cleanup 2026-05-28

Eliminados porque eran one-shots ya ejecutados (rescuables via `git log` si hace falta):

- `_consolidate_scripts.py`, `_unify_scripts.py`, `_redistribute_per_project.py`, `_reorganize_workdirs.py`, `_refactor_project_scripts.py`, `_fix_refactor_bugs.py`, `_flatten_seed.py`, `_move_raw_output.py` — migraciones estructurales del cleanup de mayo 2026
- `overnight_chain.sh` — chain runner de una corrida nocturna histórica
- `render_pipeline.py`, `whisper_poc.py` — versiones obsoletas borradas en sesiones previas
