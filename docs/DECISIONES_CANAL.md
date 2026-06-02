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

**Procedimiento**:
1. Para cada clip que `orientation_final.json` marque `final_flip: true`,
   samplear un frame con ffmpeg antes de aceptar el flip:
   ```bash
   ffmpeg -ss 1 -i projects/<viaje>/raw/GXXXXX.MP4 -frames:v 1 work/_tmp/check_GXXXXX.jpg
   ```
2. Abrir la imagen:
   - Yeco / paisaje al derecho → `rotate180: false` (falso positivo del CV).
   - Invertido → `rotate180: true` (CV correcto).
3. Si no se valida visualmente, **default seguro** = `rotate180: false`. Es más
   fácil corregir 1-2 clips post-render que descubrir que todo el video está
   al revés.
4. **Reportar al usuario** los clips con `final_flip: true` que se incluyan
   en el timeline, para que pueda revisar específicamente esos en el proxy.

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
