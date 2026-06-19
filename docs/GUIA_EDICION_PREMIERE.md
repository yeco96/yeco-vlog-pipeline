# 🎬 Guía Maestra — Editar vlogs de moto-aventura en Adobe Premiere Pro

> Guía práctica para que **vos** edites tus propios videos (moto-viajes, camping, hiking,
> mecánica, vida en ruta) a nivel profesional. Combina **criterio editorial** (qué debe
> tener, por qué funciona, cómo decidirlo) con **ejecución técnica** paso a paso en Premiere.
> Contexto: GoPro, sin micrófono externo, narrás a cámara, canal @yecoCR.
>
> **Cómo leer los datos**: `✓` = verificado contra fuente confiable (Adobe / frame.io /
> verificación adversarial). `~` = buena práctica establecida (no hay una "fuente oficial"
> única). Al final hay sección de **Fuentes y confianza** + qué mitos descartar.

---

## 0. Mentalidad del editor (lo que separa amateur de pro)

1. **El video se decide en el paper edit, no en el timeline.** Primero la historia en texto,
   después tocás Premiere. (En este repo eso es `work/paper_edit.md`.)
2. **Menos es más.** De 1-2 h de raw salen 10-25 min. Si un plano no aporta info o emoción nueva, **se va**.
3. **El espectador decide quedarse o irse en los primeros segundos** ✓. Todo el peso está en el arranque.
4. **El sonido importa más que la imagen.** Audio malo = la gente se va aunque la imagen sea linda.
5. **Editá para una persona**, no para "la audiencia". Hablale a un mae.

---

## 1. Organización del proyecto (antes de cortar nada)

**Estructura de bins** (panel `Project`, click derecho → New Bin, atajo nada por defecto):
```
00_RAW          (todo el material GoPro, sin tocar)
01_SELECTS      (los mejores clips marcados)
02_AROLL        (tu cara/voz a cámara)
03_BROLL        (paisaje, detalle, ruta, mecánica)
04_AUDIO        (ambiente, sfx, música si va)
05_GFX          (títulos, lower-thirds, logo, miniatura)
06_SEQUENCES    (timelines)
07_EXPORTS
```

**Secuencias** (`File > New > Sequence`): para GoPro 1080p usá **1920×1080, 29.97 fps**
(o 23.976 si grabás cine; respetá el fps de tu raw). Preset base: *Digital SLR > 1080p > DSLR 1080p30*,
o creá custom con `Editing Mode: Custom`, `Frame Size 1920×1080`, `Pixel Aspect Square`,
`Fields: No Fields`, `Audio Sample Rate 48000 Hz`.

**Nomenclatura**: `viaje_v01`, `viaje_v02`… para versiones del timeline. Nunca sobreescribas
la versión aprobada — duplicá (`Ctrl+C/Ctrl+V` sobre la secuencia en el bin).

**Proxies** (clave si tu PC sufre con GoPro):
- `Project panel` → seleccioná los clips → click derecho → `Proxy > Create Proxies`.
- Formato sugerido: **H.264 Low / 540p** (o GoPro ya te da los `.LRV` que sirven de proxy).
- Para alternar: botón `Toggle Proxies` en el monitor (engranaje `+` → Button Editor → arrastrá "Toggle Proxies").
- Editás con proxy (fluido), exportás con el full-res automáticamente.

**Atajos de organización**: `\` (mostrar todo el clip), `Ctrl+K` (cortar/razor en playhead),
`I`/`O` (marcar in/out), `,` (insert), `.` (overwrite).

---

## 2. Narrativa y estructura — los 3 actos ✓

La **estructura de 3 actos aplica a video documental/no-ficción** ✓. Para una travesía moto:

| Acto | Qué hace ✓ | En tu viaje (ej. Silencio→División) |
|---|---|---|
| **I — Setup** (10-15%) | establece el mundo, el personaje, la **misión** | 6 AM, frío, "esta vez sí sé a dónde voy: Quepos, Savegre, División" |
| **II — Confrontación** (70%) | obstáculos crecientes, el "no sabíamos qué nos esperaba" | barro, puente que se mueve, cruces de río, "hay que volvernos", gasolina |
| **III — Resolución** (15%) | payoff + **callback** al setup | bajar en reserva, "y volví a casa" |

**Tesis / hilo conductor**: una sola idea que atraviesa todo (ej. *"el día que sí sabía a
dónde iba"*). Si no podés resumir tu video en una frase, todavía no tenés la historia.

**Open loops** (lo que retiene): plantá una pregunta temprano y resolvela tarde
("¿aguantará la gasolina?", "¿pasaremos el puente?"). Sembrá en Acto I, pagá en Acto II/III.

**Cómo decidirlo**: escribí un **paper edit** (lista de beats: clip + qué pasa + qué dice).
Ordená por historia, no por cronología estricta (se permite romper cronología en el cold-open
y el callback final).

---

## 3. Hook + primeros 30 segundos (lo más importante)

**Qué dice la evidencia** ✓:
- La mayoría decide en los primeros segundos si sigue o se va ✓.
- **Meta: 70%+ de retención al segundo 0:30** ✓ (mirá esto en YouTube Studio).
- Un **hook fuerte en los primeros 30s tiene que responder/prometer** algo: qué van a ver y por qué importa ✓.
- Si **perdés >40% en la intro**, la intro está mal → reestructurala para entregar valor antes ✓.

**⚠️ Mitos que NO son reales** (refutados en la investigación): "cortá cada 15-25s", "poné un
pattern-interrupt al segundo 25-35", "la retención promedio es 23.7%". **No edites por reloj** —
editá por energía e información.

**Qué SÍ funciona para tu canal**:
- **Cold-open / highlight reel** (8-15s): 4-7 cortes rápidos de los momentos más fuertes del
  video (el puente, el barro, un cruce de río, una caída) **antes** de empezar la historia.
  Arrancá con tu **cara hablando** + el **título** en pantalla (cara en los primeros 5s ayuda).
- Después del reel: la **promesa** ("hoy vamos a X, va a estar bravo").
- **Cómo en Premiere**: en `06_SEQUENCES` armá el reel al inicio del timeline; el primer clip
  con el título (ver §13 Gráficos); cortes secos (no transiciones) para energía.

---

## 4. Intro / títulos de apertura

- **Title card** sobre el primer plano del reel: nombre del viaje (ej. "SILENCIO Y DIVISIÓN").
- Mantenelo **corto** (<4s) y **branding consistente** (mismo font, color, posición siempre).
- Font sugerido del canal: Bebas Neue (título) / Anton (badge). Blanco + borde negro, acento amarillo `#FFD500`.
- **NO** intros largas tipo "bienvenidos a mi canal, suscríbanse" antes del contenido → mata retención.

---

## 5. A-roll y B-roll

- **A-roll** = tu cara/voz a cámara, lo que cuenta la historia (el "esqueleto").
- **B-roll** = paisaje, ruta, detalle, mecánica, manos en la moto (la "carne"). 
- **El B-roll es un recurso dramático y emocional** ✓, no solo "relleno bonito". Usalo para:
  cubrir cortes de A-roll (J/L cuts), ilustrar lo que decís, y dar respiración.
- **Ratio práctico para travesía**: ~40% A-roll / 60% B-roll (el paisaje es protagonista).
- **Cómo cortar**: poné el A-roll en `V1` (la narración manda el ritmo). El B-roll en `V2`
  encima, tapando los cortes y los "eh…". Cuando hables de algo, **mostralo** (decís "el río
  estaba crecido" → B-roll del río).

---

## 6. Voz: narración a cámara vs voz en off (VO)

- **A cámara** (lo tuyo): inmediato, auténtico, conecta. Problema: audio sucio (viento, sin mic).
- **VO** (grabar narración después): control total de audio + podés guionizar. Para tu canal,
  un híbrido funciona: A-roll a cámara para los momentos vivos + VO puntual para puentes
  narrativos donde el audio original es inservible.
- **Grabar VO en Premiere**: `Window > Audio Track Mixer` → en una pista de audio click el ícono
  de micrófono (Voice-over record) → grabás directo al timeline. O usá `Essential Sound > Dialogue`.

---

## 7. Ritmo, pacing y retención

**Principios (no reglas de reloj)**:
- Cortá un plano **cuando deja de aportar** info o energía nueva, no a los X segundos (✗ mito).
- Variá la **longitud de plano según la energía**: acción = cortes cortos; contemplación/paisaje
  = planos largos que respiran.
- **50%+ del video visto en promedio = fuerte** ✓; usalo como norte general.

**J-cuts y L-cuts** (el truco #1 de fluidez):
- **J-cut**: el audio del próximo clip entra **antes** que su video (escuchás el río antes de verlo).
- **L-cut**: el audio del clip actual sigue **después** de cortar su video (tu voz sigue mientras
  ya muestra B-roll).
- **Cómo en Premiere**: desvinculá audio/video (`Ctrl+L` toggle Link, o `Alt`+arrastrar para mover
  solo el audio). Arrastrá el borde del audio en su pista para adelantarlo/atrasarlo respecto al video.

**Para arreglar drop-off de intro** ✓: reestructurá para entregar valor/promesa antes (no historia de fondo).

---

## 8. Transiciones (cuáles SÍ, cuáles NO)

- **El 90% de tus cortes deben ser cortes secos (hard cuts).** Es lo profesional.
- **Cross Dissolve** (`Effects > Video Transitions > Dissolve`): solo para **pasos de tiempo**
  o cambios de capítulo. Atajo: `Ctrl+D` (transición de video default sobre el corte seleccionado).
- **Dip to Black**: cierre de capítulo o final.
- **EVITAR**: zooms/whip/glitch/spin de paquetes — gritan "amateur" si se abusan. Un whoosh
  ocasional en el cold-open está OK; en el cuerpo, no.
- Para una travesía contemplativa, los **cortes secos + algún dissolve en boundaries de capítulo**
  son todo lo que necesitás.

---

## 9. Música y la decisión de 0 música

- **0 música / audio natural** es una decisión **válida y potente** para documental de ruta
  (motor, río, viento, tu voz). La usás en el canal y funciona — deja respirar el paisaje.
- Si usás música: **instrumental, sin voz cantada**, royalty-free. **Ducking** (que la música baje
  bajo tu voz):
  - `Essential Sound` → seleccioná los clips de música → tipo **Music** → activá **Ducking** →
    "Duck against: Dialogue" → `Generate Keyframes`. Premiere baja la música automáticamente donde hablás.
- **Regla**: música arriba en el intro/acción, abajo o **fuera** en diálogo y paisaje épico.

---

## 10. Audio: viento sin micrófono, diálogo, loudness

Tu mayor problema: **grabás sin mic externo** → viento y voz pobre. No se arregla 100%, pero mejora mucho.

**Reducción de viento** ~ (orden en la cadena):
1. **High-pass filter**: `Effects > Audio Effects > Highpass` → cutoff **~80-150 Hz** (el viento
   vive en graves; cortás el rumble sin matar la voz). Para viento fuerte subí hacia 150-200 Hz.
2. **Essential Sound > Dialogue** → activá **Reduce Noise** (empezá ~3-5, subí con cuidado; mucho
   = voz robótica/"underwater") y **Reduce Rumble**.
3. Efecto **DeNoise** (`Audio Effects > Noise Reduction/Restoration > DeNoise`) para ruido constante.
4. Si hay reverb/eco: **DeReverb**.
- **Caveat real**: si el viento tapó totalmente la voz, ningún filtro lo recupera → ahí usás
  subtítulo o VO. (Para tu próximo viaje: un mic de solapa barato cambia todo.)

**Diálogo / claridad de voz** (Essential Sound > Dialogue):
- **Loudness > Auto Match** (lleva el diálogo a un nivel estándar).
- **Clarity / EQ** preset "Improve Clarity" o un EQ realzando 2-5 kHz (presencia de voz).
- **Compresión dinámica** (Dynamics) para emparejar fuerte/suave.

**Loudness para YouTube** ~:
- YouTube normaliza alrededor de **-14 LUFS integrados**. Apuntá el **master a -14 LUFS** con
  **True Peak ≤ -1 dBTP** para evitar clipping.
- En Premiere: `Essential Sound` mide loudness; o exportá y verificá. Regla práctica: que los
  picos de tu **diálogo** ronden **-6 a -3 dBFS** en el medidor y el mix general no clippee (rojo).

---

## 11. Sonido ambiente / diseño sonoro

- El **ambiente natural** (motor, río, aves, viento suave) es tu banda sonora si vas 0-música.
- **Subí el ambiente** en los planos de paisaje (donde no hablás) para inmersión; **bajalo** bajo
  el diálogo.
- Essential Sound → tipo **Ambience** → ajustá nivel; podés agregar **Stereo Width** para abrir el campo.
- **Silencio deliberado**: en un clímax, dejá 3-5s de puro ambiente (motor apagado) — en un video
  sin música, el silencio ES un instrumento.
- SFX puntuales (whoosh en el reel, impacto en una caída): pista de audio aparte, volumen moderado.

---

## 12. Colorimetría y LUTs (GoPro Protune)

**El flujo de color pro** (Lumetri Color, `Window > Lumetri Color`; el panel tiene **6 secciones** ✓):
`Basic Correction → Creative → Curves → Color Wheels → HSL Secondary → Vignette`.

**Paso 0 — GoPro Protune "Flat"** ✓: si grabaste en Protune Flat, el material sale plano/desaturado
(para tener rango para gradear). **NO** es log real, así que el **"Auto Detect Log" de Premiere
puede NO detectarlo** (caveat ✓). Manejalo manual:

**Paso 1 — Primaria (Basic Correction)**:
- **Input LUT** (en *Basic Correction*): cargá un LUT de conversión **Flat→Rec709** (o tu LUT del
  canal) con `Browse`. *(También se puede cargar un look en `Creative > Look`; ambos sirven —
  Basic > Input LUT es el lugar técnico, Creative > Look el estético.)*
- **White Balance**: ajustá **Temperature** (azul↔amarillo) y **Tint** (verde↔magenta) ✓ hasta que
  los blancos/grises sean neutros (usá el cuentagotas WB Selector sobre algo gris).
- **Tone**: Exposure, Contrast, Highlights/Shadows, Whites/Blacks. Subí blancos hasta ~100 IRE sin
  clip, negros hasta ~0-5 sin aplastar (mirá el Waveform).
- **Saturation**: base ~100-110.

**Paso 2 — Creative (look)**:
- **Look**: tu LUT estético (ej. el "orange & teal" del canal).
- **Intensity**: ⚠️ **bajá la intensidad del LUT** si queda muy naranja/teal. En el canal usamos
  **65%** (en este repo se genera un `.cube` reducido con `blend_lut.py`; en Premiere lo hacés
  bajando el slider **Intensity** del Look, ej. a **65**).
- **Faded Film / Sharpen / Vibrance** con mano ligera.

**Paso 3 — Curves / Color Wheels**: contraste fino (curva S suave) + separar shadows (frío) /
highlights (cálido) en los Color Wheels para el look cinematográfico **sin exagerar**.

**Paso 4 — HSL Secondary**: aislar un color (ej. bajar el naranja de la piel si quedó muy fuerte):
seleccioná el rango con el cuentagotas, refiná, y corregí solo ese rango.

**Lumetri Scopes** (`Window > Lumetri Scopes`) — cómo leerlos:
- **Waveform (Luma)**: brillo. Negros cerca de 0, blancos cerca de 100, sin tocar los topes (clip).
- **Parade (RGB)**: balance de color. Los 3 canales parejos en negros/blancos = WB neutro.
- **Vectorscope**: saturación y matiz. Los puntos hacia el centro = poco saturado; la línea a
  "skin tone" (entre rojo y amarillo) te dice si la piel está natural.

**Consistencia**: aplicá la corrección en un **Adjustment Layer** sobre todo el video, o copiá/pegá
atributos Lumetri (`Ctrl+C` en el clip corregido → seleccioná los demás → `Ctrl+Alt+V` Paste Attributes).

**Fisheye GoPro** ✓: `Effects > Video Effects > Distort > Lens Distortion` → **Curvature ~ -30 a -50**
(achata el ojo de pez). ⚠️ **No** existe un "preset automático GoPro" confiable en el panel
(refutado) — hacelo manual. Aplicá **antes** que el Warp Stabilizer.

**Warp Stabilizer** (GoPro shaky): `Effects > Distort > Warp Stabilizer`. ⚠️ Aplicalo **antes** de
Lumetri (estabilizar después del color es mucho más lento ✓). Mejor aún: usá la estabilización de
la GoPro (HyperSmooth) al grabar.

---

## 13. Textos, lower-thirds, gráficos (Essential Graphics)

- `Window > Essential Graphics` → pestaña **Edit** → `New Layer > Text` (o herramienta `T` en el monitor).
- **Pull-quotes** (frases tuyas en pantalla): texto centrado-abajo, fade in/out (animá Opacity en
  `Effect Controls` con keyframes, o usá un preset). Máximo ~1 cada 90s; MAYÚSCULAS solo 1-2 veces.
- **Lower-thirds de ubicación**: badge abajo-izquierda con el lugar ("QUEBRADA ARROYO").
- **Responsive Design**: en Essential Graphics, "Responsive Design - Position" pinea el texto al
  borde aunque cambie el tamaño; "Responsive Design - Time" protege los keyframes de in/out al recortar.
- **Guardá tus títulos como estilos** (Track Styles / Master Styles) para reusar el branding.
- **Adjustment Layer** (`New Item > Adjustment Layer` en Project): para efectos/color que afecten
  todas las pistas debajo (color global, viñeta, LUT).

---

## 14. Exportación para YouTube

`File > Export > Media` (`Ctrl+M`). Settings recomendados ~ (1080p):
- **Format**: **H.264**.
- **Preset base**: *Match Source – High bitrate* y luego ajustá, o *YouTube 1080p Full HD*.
- **Bitrate**: `VBR, 2 pass`, **Target ~16 Mbps**, **Max ~24 Mbps** (1080p). Para 4K: target ~40, max ~50.
- **Resolution/fps**: igual al timeline (1920×1080, 29.97). NO cambies el fps en export.
- **Audio**: AAC, 320 kbps, 48 kHz, Stereo.
- **Render at Maximum Depth** + **Use Maximum Render Quality** (si tu PC aguanta, mejora reescalados).
- **Captions**: si tenés SRT, podés exportar/subir aparte (recomendado para tu canal por el audio sucio).
- Marca **Use Previews** si pre-renderizaste para acelerar.

---

## 15. Miniaturas y títulos (CTR)

- **Miniatura**: cara con emoción + objeto/escena clave + **texto de 3-4 palabras** grande y legible
  en celular. Alto contraste, regla de tercios. (En el canal salieron bien "SE ME FUE LA MOTO",
  "RUTA AVANZADA".) Hacela a **1280×720**.
- En Premiere podés exportar un frame (`Export Frame`, ícono de cámara en el monitor, o `Ctrl+Shift+E`)
  y componerle el texto en Photoshop o en una secuencia gráfica.
- **Título de YouTube**: concreto + curiosidad, natural (no robótico). Frente del beneficio/conflicto.
- **Miniatura y título cuentan la MISMA historia** y se refuerzan (CTR).

---

## 16. Análisis posterior en YouTube Studio

Qué mirar y cómo actuar:
- **Retención de audiencia** (curva): 
  - Caída fuerte en **0:00-0:30** → tu hook/intro falla (>40% perdido = arreglar ✓). Acortá la intro, prometé antes.
  - Valles en el medio → ahí aburre (tramo largo, sin info nueva) → en el próximo, cortá eso.
  - Picos/relecturas → ese momento gustó → hacé más de eso.
- **% promedio visto**: **50%+ = fuerte** ✓. Es tu KPI de edición.
- **CTR (Click-Through Rate)**: bajo = miniatura/título débiles → probá variantes.
- **Cerrá el loop**: cada video te dice qué editar distinto en el siguiente. Anotá 1 aprendizaje por video.

---

## 17. Tabla de herramientas (panel → para qué → cuándo)

| Panel / Herramienta | Para qué | Cuándo |
|---|---|---|
| Project + Bins | organizar material | al ingestar |
| Source/Program Monitor | marcar in/out, previsualizar | al armar selects |
| Timeline | montaje | toda la edición |
| **Lumetri Color** | corrección + look | fase de color (al final) |
| **Lumetri Scopes** | medir luma/color objetivamente | mientras gradeás |
| **Essential Sound** | limpiar voz, ducking, ambiente, loudness | fase de audio |
| **Essential Graphics** | títulos, lower-thirds, pull-quotes | fase de gráficos |
| **Effect Controls** | keyframes (opacity, escala, posición, audio) | fades, ken-burns, animar texto |
| **Effects Panel** | buscar/aplicar efectos | color, estabilizar, audio |
| **Audio Track Mixer** | mezclar pistas, grabar VO | mezcla final |
| Adjustment Layer | efecto/color global | corrección pareja en todo el video |
| Markers | notas, capítulos, "verificar audio", "b-roll aquí" | todo el proceso |
| Proxies | editar fluido con GoPro pesado | si la PC sufre |

---

## 18. Tabla de efectos (efecto → uso → valores típicos)

| Efecto | Uso | Valores típicos ~ |
|---|---|---|
| Highpass (audio) | quitar rumble/viento | cutoff 80-150 Hz |
| DeNoise / Reduce Noise | ruido constante de fondo | empezar 3-5, no pasarse |
| DeReverb | eco/reverb | leve |
| Lens Distortion | quitar fisheye GoPro ✓ | Curvature -30 a -50 |
| Warp Stabilizer | shaky | aplicar ANTES de Lumetri |
| Lumetri (Basic) | exposición/WB | blancos ~100 IRE, negros ~0-5 |
| Lumetri (Creative Look) | LUT estético | **Intensity ~65** si queda muy naranja |
| Cross Dissolve | paso de tiempo/capítulo | 15-30 frames |
| Gaussian Blur | fondo de lower-third | leve, en capa de gráfico |
| Opacity (Effect Controls) | fade in/out de texto | keyframes 10-15 frames |

---

## 19. Atajos útiles (Premiere)

`Space` play/pause · `J/K/L` shuttle (atrás/stop/adelante) · `I`/`O` in/out · `,` insert · `.` overwrite
· `Ctrl+K` razor en playhead · `Q`/`W` ripple trim al playhead (inicio/fin) · `Ctrl+L` link/unlink
· `Alt`+arrastrar = mover solo audio o solo video · `Ctrl+D` transición de video default · `Ctrl+Shift+D`
audio default · `M` marker · `Ctrl+M` export · `Ctrl+S` guardar · `\` ver clip completo · `+`/`-` zoom timeline.

---

## 20. Checklists

**Pre-edición**
- [ ] Material respaldado (no editar sobre el único copy)
- [ ] Proyecto con bins + secuencia con el fps correcto
- [ ] Proxies creados si la PC sufre
- [ ] Paper edit escrito (historia en texto, aprobado)

**Edición**
- [ ] Cold-open/hook armado (cara + título + promesa en <30s)
- [ ] A-roll en V1 marca el ritmo; B-roll en V2 cubre cortes
- [ ] J/L cuts en las uniones para fluidez
- [ ] Capítulos definidos (para descripción de YouTube)
- [ ] Sin tramos muertos (cada plano aporta)

**Pre-export (color + audio)**
- [ ] Corrección primaria + look consistente (Adjustment Layer)
- [ ] Scopes ok (negros/blancos sin clip, piel natural)
- [ ] LUT a intensidad correcta (no sobre-naranja)
- [ ] Voz limpia (highpass + reduce noise), niveles parejos
- [ ] Master ~-14 LUFS, picos ≤ -1 dBTP
- [ ] Ambiente arriba en paisaje, abajo en diálogo

**Publicación**
- [ ] Export H.264, ~16 Mbps, AAC 320k
- [ ] Miniatura 1280×720 (cara + 3 palabras)
- [ ] Título natural + descripción con capítulos
- [ ] SRT revisado (por el audio sin mic)

---

## 21. Plantilla de guion / paper edit

```
# Paper edit — <viaje>
Tesis: <una frase>
Hook: <clip + frase + por qué engancha>
Clímax: <clip + por qué es el pico>
Callback final: <cómo cierra el loop del inicio>

| # | Tiempo | Beat | Clip | in-out | Rol | Frase en pantalla |
|---|--------|------|------|--------|-----|-------------------|
| 1 | 0:00   | cold-open reel | ... | ... | hook | TÍTULO |
| 2 | 0:15   | la misión | ... | ... | contexto | "vamos a..." |
| ...
Open loops: <preguntas sembradas y dónde pagan>
Descartes: <qué NO va>
```

---

## 22. Shot lists (qué filmar para tener material que editar)

**Moto / ruta**: POV manillar (continuo), planos del grupo adelante/atrás, salida/llegada,
detalle de la moto (instrumentos, rueda), tu cara hablando antes/después de un tramo bravo,
el camino "antes y después" de un obstáculo.

**Camping**: armado de carpa (time-lapse), fogata, comida, amanecer/atardecer (paisaje premium
largo), detalle (manos, café), el entorno wide.

**Hiking**: el sendero hacia adelante, pies caminando, el reveal de la vista (clímax), fauna/flora,
tu cara cansada/feliz en la cima.

**Mecánica**: el problema (qué se rompió), manos trabajando (detalle), herramientas, el "antes/después",
tu explicación a cámara de qué hiciste y por qué.

> Regla de oro: por cada momento, filmá **A-roll (lo contás) + B-roll (lo mostrás) + detalle**.

---

## 23. Problemas comunes y soluciones

| Problema | Solución |
|---|---|
| **Viento tapa la voz** | Highpass 80-150 Hz + Reduce Noise (Essential Sound). Si no se recupera → subtítulo/VO. Para el futuro: mic de solapa. |
| **GoPro shaky** | Warp Stabilizer ANTES de Lumetri; o HyperSmooth al grabar. |
| **Color plano (Protune)** | Input LUT flat→Rec709 en Basic; WB con cuentagotas; contraste en Curves. |
| **Muy naranja/teal** | Bajá **Intensity** del Look (~65); HSL Secondary sobre la piel. |
| **Drop-off en la intro** ✓ | Acortá la intro, entregá la promesa/valor antes; cold-open con lo más fuerte. |
| **Video se hace largo/aburre** | Cortá tramos sin info nueva; J/L cuts; menos planos de carretera seguida. |
| **PC lenta con GoPro** | Proxies (H.264 540p) o usá los `.LRV` nativos. |
| **Audio clippea (rojo)** | Bajá ganancia; Auto Match en Dialogue; limitá picos a -1 dBTP. |
| **Fisheye exagerado** | Lens Distortion Curvature -30 a -50 (manual; no hay preset auto confiable). |
| **Títulos no se leen en celular** | Más grandes, borde negro, alto contraste, menos palabras. |

---

## 24. Ejercicios prácticos

1. **El reto del minuto 1**: editá SOLO los primeros 60s de un viaje 5 veces distintas. Compará retención mental.
2. **J/L cut drill**: tomá 3 cortes y convertilos en J o L cuts. Sentí la diferencia de fluidez.
3. **Color match**: gradeá un clip, copiá Lumetri, pegá en otros 3 y emparejá con los Scopes.
4. **Audio rescue**: agarrá tu clip más ventoso y limpialo lo máximo posible. Anotá qué cadena usaste.
5. **Cortá a la mitad**: tomá un video tuyo terminado y sacale 30% sin perder historia. Casi siempre mejora.
6. **Sin música**: editá un tramo solo con audio natural + ambiente. Aprendé a usar el silencio.

---

## 25. Glosario

- **A-roll / B-roll**: narración principal / cobertura.
- **J-cut / L-cut**: audio entra antes del video / sigue después del corte.
- **LUT (.cube)**: tabla de color (conversión o look).
- **LUFS / dBTP**: medida de loudness integrada / pico real (true peak).
- **Lumetri**: sistema de color de Premiere.
- **Proxy**: copia liviana para editar fluido.
- **Adjustment Layer**: capa que aplica efectos a todo lo que está debajo.
- **CST**: Color Space Transform (manejo de color/log).
- **Retención**: % del video que la gente realmente mira.
- **CTR**: % que clickea tu miniatura al verla.
- **Cold-open**: arranque de impacto antes de la intro.
- **Ducking**: bajar la música automáticamente bajo la voz.

---

## 26. Plan de mejora de 30 días

**Semana 1 — Fundamentos y orden**
- D1: armá tu template de proyecto (bins, secuencia, presets de export).
- D2: aprendé 15 atajos (lista §19) editando un viaje viejo.
- D3: escribí un paper edit antes de tocar el timeline.
- D4: practicá J/L cuts (ejercicio 2).
- D5-7: re-editá un video viejo aplicando estructura de 3 actos + cold-open.

**Semana 2 — Audio (tu punto débil)**
- D8-9: cadena de limpieza de voz/viento (ejercicio 4) hasta que te salga de memoria.
- D10: ducking de música con Essential Sound.
- D11: loudness -14 LUFS, picos -1 dBTP.
- D12: diseño de sonido ambiente + silencio deliberado.
- D13-14: editá un tramo 0-música y otro con música; compará.

**Semana 3 — Color**
- D15-16: flujo Lumetri completo en un viaje (Basic→Creative→Curves).
- D17: leer Scopes (waveform/parade/vectorscope) hasta entenderlos.
- D18: LUT + bajar intensidad; HSL Secondary en la piel.
- D19: color match entre clips (ejercicio 3).
- D20-21: gradeá un viaje entero consistente con Adjustment Layer.

**Semana 4 — Retención, gráficos y publicación**
- D22: hook/cold-open (ejercicio 1).
- D23: títulos y lower-thirds branded en Essential Graphics.
- D24: miniatura + título que cuenten la misma historia.
- D25: export óptimo para YouTube.
- D26: publicá y a las 48h leé la curva de retención en Studio.
- D27: anotá 3 aprendizajes de esa curva.
- D28-30: editá un viaje nuevo de punta a punta aplicando TODO + checklist.

> **Meta a 30 días**: editar un viaje completo sin guía, con hook fuerte, audio limpio,
> color consistente y retención >50% promedio.

---

## 27. Fuentes y nivel de confianza

**Verificado** (✓, fuentes confiables + verificación adversarial 2024-2026):
- Estructura 3 actos en no-ficción — videomaker.com; Acto I establece mundo/personaje.
- Lumetri = 6 secciones; White Balance por Temperature/Tint; Auto Detect Log (CST) — frame.io (color guide 2024).
- Essential Sound = 4 tipos (Dialogue/Music/SFX/Ambience), flujo "clasificar primero" — Adobe helpx (oficial).
- B-roll como recurso dramático — insidetheedit.
- Hook 30s responde una promesa; meta **70% a 0:30**; **50%+ visto = fuerte**; **>40% perdido en intro = arreglar** — verificado.
- GoPro Protune Flat = plano para gradear; fisheye con Lens Distortion **-30 a -50**; Warp Stabilizer antes de Lumetri — verificado.

**Buena práctica / conocimiento estándar** (~, no "fuente única"): export H.264 ~16 Mbps + AAC 320k;
-14 LUFS para YouTube; cadena de viento (highpass + reduce noise); atajos; nomenclatura de bins.

**⚠️ Mitos descartados** (refutados en la investigación — NO los sigas):
- "Cortá cada 15-25s / 20-30s" / "poné pattern-interrupt al seg 25-35" → falso; editá por energía, no por reloj.
- Stats de retención inventados ("promedio 23.7%", "45% a los 30s") → no confiables.
- "Premiere tiene preset automático de fisheye GoPro" y el método exacto "Creative > Look para Flat→Rec709" → no se confirmaron; usá los métodos manuales descritos arriba.

---

*Generado con investigación multi-fuente verificada (deep-research, 2026-06-18) + el playbook del
canal. Mantené esta guía: cuando aprendas algo nuevo editando, agregalo acá.*
