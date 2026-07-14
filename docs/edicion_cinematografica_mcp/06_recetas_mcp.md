# 06 · Recetas paso a paso (herramientas MCP exactas)

> Flujo general de un video nuevo: **planificar** (agentes/doc) → **títulos** (render por código) →
> **colocar en timeline** (serie) → **sonido** → **color** → **export manual**. Guardar tras cada paso.

## 0. Conectar y ubicarse
- `get_project_info` (test del bridge + secuencia activa).
- `list_sequences`, `list_sequence_tracks {sequenceId}` (sacar clipIds, bordes de corte, pistas).
- `list_markers {sequenceId}` → los capítulos/beats vienen como markers `[CHxx]`/`[CLIMAX]`/`[SILENCIO]`.

## 1. Colocar un título/overlay (V4)
```
import_media {filePath:"...\\out\\cine_intro.mov", binName:"Titulos"}   → id
add_to_timeline {sequenceId, projectItemId:id, trackIndex:<V4>, time:<seg>,
                 insertMode:"overwrite", linkAudio:false}
save_project
```
- `linkAudio:false` evita que el PCM silencioso del .mov pise el audio.
- Para reemplazar un overlay: `remove_from_timeline {clipId, deleteMode:"lift"}` (lift = deja hueco, no
  corre los demás) y luego `add_to_timeline`.

## 2. Música + ducking
```
import_media {filePath:"...music\\acoustic\\01_dawn_sky_ambient.mp3", binName:"Musica"} → id
add_to_timeline {sequenceId, projectItemId:id, trackIndex:<pista música>, time:<seg>, insertMode:"overwrite"}
adjust_audio_levels {clipId, level:-16}          # dB
setup_ducking {clipId, baseDb:-16, clipStartTime:0, clipEndTime:<dur>, fadeSeconds:0.5,
               duckingWindows:[{startTime:<rel>, endTime:<rel>, duckedDb:-26}]}   # tiempos RELATIVOS al clip
save_project
```
- Si la música es más larga que su tramo y pisa un silencio: **hornearla más corta con ffmpeg** antes
  de importar (NO confiar en `trim_clip` para audio).

## 3. Ambiente (capa de sonido)
```bash
# 1) hornear con ffmpeg (duración + fades + volumen bajo)
ffmpeg -ss 8 -i sfx/ambient/ambient_river.mp3 -t 94 \
  -af "afade=t=in:d=3,afade=t=out:st=91:d=3,volume=0.12" -ar 48000 amb_river_94.mp3
```
```
# 2) importar + colocar en la pista de ambiente
import_media {filePath:"...amb_river_94.mp3", binName:"Ambientes"} → id
add_to_timeline {sequenceId, projectItemId:id, trackIndex:<pista ambiente>, time:696.5, insertMode:"overwrite"}
save_project
```

## 4. Transiciones (cortas y modernas)
```
add_transition_to_clip {clipId:<clip cuyo END = el corte>, transitionName:"Cross Dissolve",
                        position:"end", duration:0.3}   # re-aplicar reemplaza
save_project
```
- Quitar transición = a mano en Premiere (Delete). El MCP solo acorta/reemplaza.

## 5. Color local (sobre el LUT global)
```
color_correct {clipId, saturation:90, highlights:-10, temperature:-10}   # ej. páramo frío
```
- ⚠️ `saturation` ABSOLUTO: 100 = normal, <100 desatura, >100 NO sube (topa). Para payoffs cálidos:
  `temperature:+5, saturation:105` (ojo, no pasa de 100 efectivo). Re-aplicar SOBREESCRIBE.
- Tramos: páramo/altura = highlights− sat− temp− ; agua = proteger azul (HSL, limitado por MCP) ;
  payoffs/cierre = temp+ cálido.

## 6. Exportar (MANUAL — no hay AME)
1. `set_sequence_in_out_points {sequenceId, inPoint:0, outPoint:<dur total>}` (rango completo).
2. `save_project`.
3. En Premiere: `File > Export > Media (Ctrl+M)` → preset **YouTube 1080p HD** → Export.
   - (`export_sequence`/`add_to_render_queue` NO sirven: encolan en AME que no está instalado.)
   - Para previews rápidos: marcar in/out a un tramo (ej. 0–150) y exportar solo eso.

## 7. Verificación visual sin reproducir (la PC no previsualiza)
- Extraer frames del **render** o de los **.MP4 fuente** con ffmpeg y mirarlos.
- Chequeo de orientación (rotate180): extraer frame del raw → si sale al derecho y el corte aplica
  rotate180, ese clip quedaría invertido (revisar los `cv_flip:false`).

## Orden seguro de ejecución (evita rehacer)
1. **Recortes de ritmo** (si los hay) — cascadean a todo lo demás, van primero.
2. Títulos / overlays (aditivo).
3. Transiciones (aditivo).
4. Sonido (música + ducking + ambientes + silencios).
5. Color local.
6. Master de audio + **export**.
> Lo aditivo (títulos, transiciones, sonido en pistas nuevas) NO cambia el corte → seguro. Los trims
> destructivos cambian tiempos → romperían títulos/música ya colocados. Evitarlos o hacerlos primero.
