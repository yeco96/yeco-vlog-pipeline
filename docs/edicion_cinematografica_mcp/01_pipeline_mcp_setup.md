# 01 · Setup del MCP + GOTCHAS críticos

## El sistema

Servidor MCP (`Adobe_Premiere_Pro_MCP`, en `C:\Users\Usuario\Documents\Adobe_Premiere_Pro_MCP`) que
genera ExtendScript, lo escribe como `command-{uuid}.json` en un temp dir, y un **panel CEP dentro de
Premiere** hace polling, lo ejecuta y devuelve `response-{uuid}.json`.

- Temp dir: `C:\Users\Usuario\AppData\Local\Temp\premiere-mcp-bridge`
- Registrado en Claude Code como server `premiere-pro` (apunta a `dist\index.js`).
- En Premiere: **Ventana → Extensiones → MCP Bridge → Start Bridge** debe estar activo.

## ⚠️ GOTCHAS CRÍTICOS (oro puro — leer antes de tocar)

### Render / Export
- **NO hay Adobe Media Encoder instalado.** `export_sequence` y `add_to_render_queue` **encolan en AME**
  → devuelven `success:true` + jobID pero **NUNCA renderizan** (el archivo no aparece).
- **Para renderizar: a mano** en Premiere → `File > Export > Media (Ctrl+M)` → preset H.264 → Export.
  Bloquea Premiere mientras rinde.
- Preset H.264 1080p: `C:\Program Files\Adobe\Adobe Premiere Pro 2021\MediaIO\systempresets\4E49434B_48323634\YouTube 1080p HD.epr`
  (el folder `4E49434B_48323634` = "H264"). También Vimeo / Match Source ahí.
- `export_sequence` con `format:"h264"` falla → exige `presetPath` a un `.epr`.
- Para instalar AME en el futuro = poder renderizar por la IA sin bloquear Premiere.

### El bridge se cae / no responde
- **Durante un export directo en Premiere, el panel CEP deja de responder** (timeouts) hasta que termina.
- Si da `Bridge response timeout`: revisar que Premiere esté abierto, **sin diálogo modal abierto**, y
  re-clickear **Start Bridge**. Verificar acumulación de `command-*.json` sin `response` en el temp dir
  (si se acumulan, el panel no está leyendo).
- Tras hibernar/dormir la PC, el bridge se reconecta solo en segundos.

### Herramientas no-op / buggy (NO confiar en `success:true`)
- `export_frame` → no escribe el archivo. Extraer frames con **ffmpeg** de los `.MP4` fuente.
- `apply_lut` → no cambia el color (no-op).
- `delete_track` (caption) → unsupported.
- `trim_clip` → **buggy en clips de audio** (no aplica outPoint ni duration). En su lugar: **hornear la
  duración + fades con ffmpeg** antes de importar (ver doc 04/06).
- `razor_timeline_at_time` con `videoTrackIndices:[]` → **corta TODAS las pistas de video** (interpreta
  vacío = todas). Para cortar solo audio: pasar `videoTrackIndices:[<una pista vacía, ej. 2>]` +
  `audioTrackIndices:[<la pista>]`. Si te equivocás, `undo` (puede requerir 2 undos: video y audio son
  pasos separados).
- `apply_audio_effect` → params **normalizados 0–1, NO Hz/unidades reales**. Ej: Highpass `Cutoff` 0–1;
  pedir "90" se clampea a 1.0 (máximo = corta hasta la voz). Riesgoso a ciegas → preferí setear con
  cuidado o dejarlo para revisión con oído.

### Cosas que SÍ funcionan bien
- `color_correct` (Lumetri básico). **GOTCHA: `saturation` es ABSOLUTO (100=normal), NO relativo.**
  Valores bajos → casi B&N. Para natural usar 100; para desaturar páramo ~85–90. Highlights/shadows/
  contrast/temperature sí parten de 0=neutral. Re-aplicar SOBREESCRIBE.
- `add_transition_to_clip` (Cross Dissolve, Dip to Black). Re-aplicar en el mismo borde **reemplaza**
  (sirve para acortar). **No hay tool para QUITAR** una transición → borrar a mano en Premiere.
- `adjust_audio_levels` (dB, con `calibrationOffset 15`).
- `setup_ducking` (ver doc 04).
- `import_media` + `add_to_timeline`. Para overlays `.mov` (títulos): `linkAudio:false` (evita pisar
  audio con PCM silencioso). Audio en `trackIndex` de su pista (0-based).
- `save_project` — **llamar después de CADA cambio** (la PC puede caerse / el bridge colgarse).

## Estructura de pistas del proyecto de referencia
- **V1**: el corte (52 clips). **V2**: Adjustment Layer con LUT global. **V3**: títulos viejos (oculta).
  **V4**: títulos cinematográficos nuevos (intro + quotes + cierre).
- **A1**: diálogo. **A2**: ambientes. **A4**: música.
- Los títulos en V4 van **arriba** del Adjustment Layer (V2) → el LUT NO los grada (quedan limpios). ✔
