# DECISIONES_CANAL.md — Gotchas operativos validados en producción

Este doc consolida feedback y decisiones que se descubrieron editando vlogs
reales del canal @yecoCR. Son **reglas validadas en producción**, no teoría.
Cualquier agente AI (Claude Code, Cursor, Aider, Codex, etc.) debe leerlas
antes de tomar decisiones automáticas.

Si descubrís un nuevo gotcha producción, agregalo acá con: contexto, ejemplo
real (proyecto + fecha + clip si aplica), y cómo aplicar.

---

## 1. `orientation_final.json` puede dar falsos positivos

**Regla**: NUNCA aplicar `rotate180: true` en `timeline_v3.json` basándose solo
en `work/orientation_final.json`. Validar visualmente primero. Default seguro
si no se valida: `rotate180: false`.

**Por qué**: la detección automática de flip en `scripts/orientation_combine.py`
(Fase 3) combina CV (`orientation_cv.json`) + metadata GoPro y **no es 100%
confiable**.

**Caso real** — proyecto `poas_v3` v4 (2026-05-29): `orientation_final.json`
marcó `GX011867` y `GX011859` con `cv_flip: true`. Al setear `rotate180: true`
en `timeline_v4.json`, ambos clips aparecieron **dados vuelta** en el render
proxy. La realidad: el raw ya estaba al derecho. El usuario lo flageó al ver
el proxy (min 10:58 catarata 011867, min 11:39 despedida vacas 011859).

**Cómo distinguir falso positivo de detección correcta**:
- Si `rotate180: true` hace que el clip se vea **invertido en el render** → el raw ya estaba bien → `rotate180: false`
- Si `rotate180: false` hace que el clip se vea **invertido en el render** → el raw está flipped → `rotate180: true`

**🚨 TRAMPA CRÍTICA — validar con `-noautorotate`** (caso `Silencio-Division`, 2026-06-18):
extraer un frame con `ffmpeg -i ... -frames:v 1` **SIN `-noautorotate` ENGAÑA**. Las GoPro
guardan un flag de rotación en metadata (`rotation=-180` cuando van invertidas) y ffmpeg lo
**auto-aplica** al decodificar → el frame sale **al derecho aunque el render lo saque invertido**.
`render_v3.py` usa `-noautorotate` (ignora el flag, trabaja el pixel crudo). Por eso la
validación TIENE que imitar al render. En Silencio los 18... (51 clips) tenían `rotation=-180`
y `orientation_final.flip=true` era **CORRECTO**; casi se renderiza todo al revés por validar
con auto-rotate y "corregir" a false. **Conclusión: el "default seguro = false" NO siempre
aplica** — depende del flag de metadata.

**Procedimiento (confiable)**:
1. Chequear el flag de metadata primero:
   ```bash
   ffprobe -v error -show_streams projects/<viaje>/raw_proxy/GXXXXX.MP4 | grep -i rotat
   ```
   `rotation=-180` (o 180) ⇒ cámara invertida ⇒ el render necesita `rotate180: true`.
2. Si querés verlo, extraé **como lo ve el render** (con `-noautorotate`):
   ```bash
   ffmpeg -noautorotate -ss 5 -i projects/<viaje>/raw_proxy/GXXXXX.MP4 -frames:v 1 work/_tmp/chk.jpg
   ```
   Eso = lo que sale con `rotate180: false`. Si ahí el manubrio/RENTHAL está ARRIBA → invertido → `rotate180: true`.
3. Aún más directo: extraé un frame del **proxy ya renderizado** y mirá el manubrio (abajo = OK).
4. `orientation_final.flip=true` suele ser CORRECTO cuando hay `rotation=±180`; NO override-es a false sin confirmar con -noautorotate.
5. **Reportar al usuario** los clips con `final_flip: true` para que revise el proxy.

---

## 2. Validar duplicación semántica de diálogo antes de cerrar timeline

**Regla**: antes de aprobar `paper_edit.md` / `timeline_v3.json`, comparar el
**contenido semántico** (no texto literal) de todos los clips de diálogo.
Yeco graba 2-3 takes del mismo evento y los takes suenan distintos pero dicen
lo mismo.

**Por qué**: caso real `poas_v3` v4 — se incluyeron en timeline:
- `GX011764`: "estamos en Bajos del Toro son las 11:45 sábado y vamos para el Poás"
- `GX011762`: "estoy en Bajos del Toro, vamos a subir el volcán Poás, son las 11:45"

Ambos clips entraron al timeline pensando que reforzaban contexto. El usuario
los flageó: misma información dos veces → **baja retención**. Pasó **incluso
teniendo los transcripts a la vista** porque el texto literal era distinto pero
la información semántica era idéntica (lugar + hora + intención).

**Procedimiento obligatorio antes de cerrar cualquier timeline (v3, v4, vN)**:
1. Leer los transcripts de TODOS los clips elegidos y comparar contenido
   semántico, no solo texto literal.
2. Cuando dos clips comparten info clave (mismo lugar+hora, misma intención,
   mismo saludo, misma queja sobre el clima), elegir **uno solo** — el de
   mejor toma visual o más natural.
3. **Vigilar especialmente** estos clusters de takes duplicados:
   - Saludo inicial / contexto setup ("hola gente que tal estamos en X, son las Y")
   - Marcadores temporales repetidos ("son las 3:40", "son las 5:15", "son las 8:10")
   - Cierres / outros ("gracias por ver el video", "suscríbete al canal") — Yeco los graba en CADA clip casi
   - Anuncios de intención ("vamos a hacer X", "ahora les muestro Y")
4. **Reportar al usuario los pares detectados** antes de incluirlos. Si
   aparecen dos takes del mismo evento, mencionarlo explícitamente con cuál
   se sugiere usar y por qué.
5. Hacer este paso parte del flujo: después de construir el set de clips
   candidatos y **antes** de generar el paper_edit, validar duplicación
   semántica.

---

## 3. Validar frames del proxy antes del render final

**Regla**: después de cada `render_v3.py --proxy`, extraer ~6-8 frames en
timestamps de transición/capítulo + middle de cada bloque y montarlos en
mosaico vstack/hstack. Inspeccionar antes de lanzar render final (CPU
significativo).

**Por qué**: caso real `camping_asmr` (2026-05-29) — `GX013929` (clip largo
1:28 usado como espina dorsal de bloque meditativo) contenía dos zonas
radicalmente distintas:
- `[0-40s]`: hija + laguna + pato → ORO
- `[40-88s]`: cámara apuntando al suelo (hojas+zapato) + reflejos invertidos del agua → se lee como bug visual

Sin validar el proxy con mosaico, el render final habría entregado 48s de
contenido raro/roto en medio del clímax. Ajustar timeline ANTES del render
final ahorró ~25 min de re-encoding 1080p.

**Procedimiento**:
1. Después de `render_v3.py --proxy` exitoso → extraer ~6-8 frames con
   `ffmpeg -ss <t> -i proxy.mp4 -frames:v 1 -vf scale=480:-1 frame.jpg`.
2. Timestamps recomendados: 2-3 por chapter (inicio, medio, fin) + bordes de
   transiciones críticas.
3. Montar en mosaico `vstack[hstack[],hstack[]]` para inspección visual de
   un solo Read.
4. Buscar: rotación accidental, cámara al suelo, content inesperado mid-clip,
   encuadres rotos.
5. Si algo falla → ajustar `clips[].in/out` en `timeline_v3.json`, NO
   re-renderizar el clip problemático.
6. Aplica especialmente a clips largos (>30s) — son los que más probable
   tienen "subzonas" con contenido distinto.

---

## 4. GoPro chapter naming (`GX02NNNN`, `GX03NNNN`)

**Regla**: tratar clips `GX02XXXX.MP4` y `GX03XXXX.MP4` como **continuación
natural** del mismo evento que `GX01XXXX.MP4`, no como clips independientes.

**Por qué**: GoPro Hero corta el archivo cada ~4GB y crea un "chapter". El
nombre conserva el ID del clip pero cambia el primer par de dígitos:

- `GX01XXXX.MP4` = chapter 1 (primera parte de la grabación)
- `GX02XXXX.MP4` = chapter 2 (continuación, mismo evento sin corte real)
- `GX03XXXX.MP4` = chapter 3, etc.

Donde `XXXX` es el ID del clip (4 dígitos), compartido entre chapters.

**Implicación editorial**: si ves `GX02NNNN.MP4` en `raw/`, anotalo como
`chapter 2 de GX01NNNN` en `clip_annotation.yaml`. El "tiempo del evento"
cruza ambos archivos (importante para timestamps en notas tipo "a los 5:53
pasa X").

**Cómo aparece**: típicamente cuando el evento es largo (>~20 min en 4K, o
~25 min en 2.7K). **Indicador de momento importante** del viaje (el usuario
dejó la cámara grabando porque algo estaba pasando).

**Caso real**: `projects/providencia_v3/raw/GX023962.MP4` es chapter 2 de
`GX013962.MP4` (estallido de llanta de Tobías — evento largo).

**Procedimiento**: en Fase 0/1, verificar si hay clips `GX02*` / `GX03*` en
`raw/` y documentarlos como `overrides[]` en `status.yaml`.

---

## 5. Pull-quotes: criterios validados

Ver [`PULL_QUOTES_GUIDE.md`](PULL_QUOTES_GUIDE.md) — los criterios canonical
viven ahí. Resumen:

- **Literal** del transcript, no parafrasear.
- **Minúsculas / sentence case** con puntuación viva (`¡!`, `…`, `,`).
- MAYÚSCULAS solo 1-2 veces en todo el video.
- Acento tico se respeta y se verifica de oído.
- Máximo **1 pull-quote cada ~90 s**. Paisaje épico = silencio de texto.

---

## 6. Render OOM con muchos clips → render por bloques (chunking)

**Regla**: si un timeline tiene **~50+ clips**, el one-pass de `render_v3.py` puede hacer
**OOM** (`ffmpeg exit 4294967284` = -12 = `AVERROR(ENOMEM)`) y dejar el mp4 **truncado**
(output más corto que el timeline, video y audio cortados en el mismo punto). Con ~45 clips
funciona; con 51 reventó. A 1080p el umbral es **más bajo** que a 480p (más RAM por clip).

**Caso real** — `Silencio-Division` (51 clips, 25 min), 2026-06-18.

**Diagnóstico**: si el output sale más corto que `sum((out-in)/speed)`, buscar `[ERR] ffmpeg
exit` en el log. -12 = OOM. (El two-pass `xfade_chapters` NO es solución: tiene bug de audio,
ver gotcha de abajo / memoria.)

**Procedimiento (fix)**:
1. Partir `timeline_v4_prod.json` en N timelines de ≤~13-25 clips (≤13 para 1080p, ≤25 para proxy).
2. Renderizar cada chunk por separado (cada uno bajo el umbral → no OOM).
3. Concatenar con concat demuxer **stream-copy** (sin re-encode, audio intacto):
   ```bash
   ffmpeg -f concat -safe 0 -i list.txt -c copy out.mp4
   ```
   - `list.txt` con **paths Windows `C:/...`** (NO `/c/...` estilo Git Bash — ffmpeg no los abre).
4. **Verificar SIEMPRE** la duración del output vs el timeline tras renders de muchos clips.

---

## 7. LUT del canal muy naranja → reducir intensidad con `blend_lut.py`

**Regla**: si el usuario dice que el grade quedó "muy naranja/rojo", NO se cambia el LUT
global del canal. Se genera una versión a intensidad reducida y se aplica **solo a ese viaje**.

**Caso real** — `Silencio-Division`, 2026-06-18: el `yecoCR_Orange_and_teal.cube` full quedó
muy naranja; el usuario eligió **65%**.

**Procedimiento**:
1. `python scripts/blend_lut.py reference/luts/yecoCR_Orange_and_teal.cube 0.65`
   → genera `..._s065.cube` (= LUT al 65% + 35% identidad, idéntico a `blend=all_opacity=0.65`).
2. En el timeline del viaje: `"lut": "reference/luts/yecoCR_Orange_and_teal_s065.cube"`.
   `render_v3.py` toma `timeline["lut"]` como override (default = LUT del canal).
3. Para que el **thumbnail** matchee: `generate_final_thumbnail.py ... --lut <cube>`.
4. Validar el nivel con una comparación de frames ANTES de renderizar 25 min (no adivinar).

---

## 8. Transcripts sin micrófono = con errores → reconstruir, no inventar

**Regla**: Yeco narra a la cámara **sin micrófono externo**; `whisper_batch` sale con MUCHOS
errores (palabras mal, lugares deformados: "Sabegre"=Savegre, "Pito" mal oído, "dos noches"
**alucinado**). Tratar el transcript como **guía aproximada**.

**Procedimiento**:
- Reconstruir frases garbled por **contexto** (moto/offroad/CR + lo que se ve).
- Pull-quotes en pantalla: la regla es NO inventar → marcar los dudosos `⚠️verificar de oído`
  y dejarlos como **marcadores** (en el XML de Premiere) para que el usuario confirme, o
  re-transcribir el clip con `whisper_retranscribe_largev3.py --clip=X`.
- El SRT auto-generado necesita **revisión manual** antes de subir.

---

## Cómo agregar un nuevo gotcha

Cuando un viaje en producción te enseñe algo que no estaba documentado:

1. Validar que es **reproducible** (no fue un fluke del proyecto).
2. Agregar nueva sección numerada acá con:
   - **Regla** (1 oración)
   - **Por qué** (contexto técnico/editorial)
   - **Caso real** (proyecto + fecha + clip si aplica)
   - **Procedimiento** (pasos accionables)
3. Si la regla aplica al pipeline en `scripts/`, actualizar también el script
   relevante para automatizarla (mejor que confiar en el agente la recuerde).
4. Mencionar el nuevo gotcha en `AGENTS.md §12` (reglas no-negociables) si es
   crítico.
