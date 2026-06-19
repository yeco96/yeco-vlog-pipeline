# 🎬 Finishing manual en Premiere — Silencio y División

> Pasos concretos para terminar ESTE video en Adobe Premiere a nivel profesional, partiendo
> del corte ya armado. El XML te da el montaje; vos hacés color, audio y títulos.
> Para el "cómo" detallado de cada técnica, ver **`docs/premier/GUIA_EDICION_PREMIERE.md`**.
>
> **Archivos en `output/`:**
> - `Silencio - Division_premiere.xml` — el corte (importás esto)
> - `Silencio_-_Division_pull_quotes.csv` — los 11 títulos con su tiempo
> - `Silencio_-_Division_chapters.txt` — capítulos para la descripción de YouTube
> - `yecoCR_Orange_and_teal_s065.cube` — el LUT al 65% (el color que aprobaste)
> - `vlog_v4_silencio.srt` — subtítulos (revisar a mano por el audio sin mic)

---

## 1. Importar y relinkear (5 min)
1. `File > Import` → elegí `Silencio - Division_premiere.xml`.
2. Si pide media, **Locate** la carpeta `projects/Silencio - Division/raw/` (los MP4 full-res).
3. Abrí la secuencia importada. Vas a ver: el corte de 51 clips, los **8 capítulos** como marcadores,
   y **71 marcadores** con los pull-quotes/notas en el timeline.
4. (Opcional) Si tu PC sufre: seleccioná los clips en el Project → click derecho → `Proxy > Create Proxies`
   (H.264 540p), o usá los `.LRV`. Editás con proxy, exportás con full-res.

## 2. Color — aplicar el look 65% (10 min)
> El XML no trae color. Lo aplicás una vez para todo el video.
1. `New Item > Adjustment Layer` (en el Project) → arrastralo a **V2** (o la pista de arriba),
   estiralo sobre TODO el video.
2. Seleccioná el Adjustment Layer → `Lumetri Color`.
3. **Creative > Look** → `Browse` → elegí `output/yecoCR_Orange_and_teal_s065.cube`.
   - (Ese cube ya está al 65%. Si querés afinar, movés el slider **Intensity**.)
4. **Basic Correction**: ajustá Exposure/Contrast si algún tramo quedó oscuro; White Balance
   (Temperature/Tint) con el cuentagotas sobre algo gris.
5. Mirá los **Lumetri Scopes** (`Window > Lumetri Scopes`): negros cerca de 0, blancos cerca de
   100 sin clip; piel natural en el vectorscope (no sobre-naranja).
6. Algún clip muy distinto (ej. interiores, sombra fuerte) → corregilo individual con su propio Lumetri.

## 3. Audio — limpiar tu voz (sin mic) y nivelar (20 min)
> Tu mayor ganancia de calidad. Hacelo en `Essential Sound`.
1. Seleccioná los clips donde **hablás** → `Essential Sound` → tipo **Dialogue**.
2. Activá:
   - **Reduce Noise** ~4-5 (no más, o suena robótico).
   - **Reduce Rumble** (corta el viento grave).
   - **Loudness > Auto Match** (empareja niveles).
   - **Clarity / EQ** "Improve Clarity".
3. Si un clip tiene viento fuerte: agregale `Effects > Highpass`, cutoff **100-150 Hz**.
4. **Tramos ventosos a vigilar** (los que pediste de-wind): cerca de **min ~4** y **~11:13**
   (el cruce de río) — escuchá con audífonos y subí Reduce Noise solo ahí.
5. **Ambiente**: en los planos de paisaje (sin voz), tipo **Ambience**, subí un poco para inmersión.
   En el **silencio del Páramo** (cerca del clímax), dejalo respirar (motor/viento natural).
6. **Loudness final**: apuntá el master a **-14 LUFS**, picos ≤ **-1 dBTP** (que el medidor no clippee en rojo).

> ⚠️ Este video va **0 música** (decisión tuya). No agregues música.

## 4. Títulos / pull-quotes (15 min)
> El XML no importa títulos (limitación FCP7). Los pegás vos siguiendo el CSV — son solo 11.
1. Abrí `output/Silencio_-_Division_pull_quotes.csv` al lado.
2. Para cada fila: poné el playhead en el **tiempo** indicado, herramienta **Texto (T)**, escribí el
   **texto exacto**, centrado-abajo.
3. Estilo del canal: font **Bebas Neue**, blanco + borde negro, fade in/out (animá Opacity ~12 frames).
4. Guardá el primer título como **Master Style** (Essential Graphics) y aplicalo a los demás → consistencia.
5. **Title card de apertura**: "SILENCIO Y DIVISIÓN" sobre el primer plano (segundo ~3, ya está como marcador).
6. Regla: máximo 1 cada ~90s (los 11 ya están dosificados); MAYÚSCULAS solo en el título.

Los 11 títulos y sus tiempos:
| Tiempo | Texto |
|---|---|
| 0:17 | esta vez sí sé para dónde vamos |
| 1:30 | el famoso Pito |
| 2:23 | no es un barro, es un mar de barro |
| 3:33 | hemos llegado a la Costanera |
| 7:00 | mira cómo se mueve esto |
| 8:55 | estamos en Silencio |
| 10:35 | qué lindo este aire |
| 11:13 | venga, yo le ayudo |
| 16:05 | se ve como azul |
| 17:29 | qué linda catarata |
| 21:34 | huellas de anta |

> ⚠️ Por el audio sin mic, **verificá de oído** cada frase antes de hornearla (puede haber error de transcripción).

## 5. Ritmo / pulido final (15 min)
1. Recorré el timeline buscando tramos que se hagan largos (carretera seguida, charla de logística)
   → recortá. Cada plano debe aportar.
2. Aplicá **J/L cuts** en las uniones A-roll → B-roll para fluidez (ver guía maestra §7).
3. Confirmá que el **cold-open** (los primeros ~13s) engancha: cara + título + acción.

## 6. Exportar para YouTube (5 min)
`File > Export > Media` (`Ctrl+M`):
- Format **H.264** · Preset *Match Source High* o *YouTube 1080p*.
- Bitrate **VBR 2-pass, Target ~16 / Max ~24 Mbps**.
- 1920×1080, 29.97 fps (igual al timeline).
- Audio AAC 320 kbps 48 kHz.
- Marcá **Use Maximum Render Quality**.

## 7. Publicación
- **Miniatura**: ya tenés `output/thumbnail_v3.jpg` (color 65%). Cambiá frame/texto si querés.
- **Descripción**: usá `output/youtube_description.txt` + pegá los **capítulos** de `Silencio_-_Division_chapters.txt`.
- **Subtítulos**: subí `vlog_v4_silencio.srt` **después de revisarlo** (audio sin mic = errores).
- **Shorts**: subí `silencio_SHORT1_puente.mp4` y `silencio_SHORT2_rio.mp4`.

## Checklist rápido
- [ ] XML importado + media relinkeada
- [ ] Color 65% en Adjustment Layer sobre todo
- [ ] Voz limpia (Reduce Noise + Highpass en ventosos) · master -14 LUFS
- [ ] 11 títulos pegados (verificados de oído) + title card
- [ ] Tramos largos recortados + J/L cuts
- [ ] Export H.264 ~16 Mbps
- [ ] Miniatura + descripción con capítulos + SRT revisado + 2 Shorts

> Tiempo estimado total de finishing: ~1.5 h. Con esto el video queda a nivel profesional.
