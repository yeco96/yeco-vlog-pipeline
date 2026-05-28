# 02 · Preferencias confirmadas — @yecoCR

Decisiones del usuario que NO se preguntan de nuevo. Si cambian, actualizar este doc.

## 🎬 Guion preferido

**Estructura**: `C+ Documental Itinerario` (estilo Charly Sinewan + Itchy Boots).

Características:
- Cronológico con capítulos numerados (I, II, III, ...)
- Interludios reflexivos en momentos clave
- Cultural moments incluidos (encuentros con locales, comida típica)
- Cold open con momento dramático del viaje (caída, drama climatológico, etc.)
- Callback narrativo: la pregunta del intro se responde visualmente al final
- Outro con frase memorable + stats finales del viaje

**NO usar**:
- Story Arc clásico Hollywood (B) — perdés autenticidad
- Cronológico plano sin capítulos (A) — falta polish

## ⚙️ Tier improvements aplicar

Del catálogo de 18 (ver `05_TIER_SYSTEM.md`).

> **Nota (2026-05-28)**: este bloque se corrigió a partir del audit del
> código real de `scripts/render_v3.py`. Antes todo estaba marcado ✅ sin
> distinguir si el código realmente lo hacía. Ahora separamos en tres
> sub-listas honestas. Ver `PLAN_MEJORAS.md` § 2 para el detalle de la
> brecha y § 8 (M8) para la priorización de implementar lo faltante.

**A · Implementado en render_v3 y aplicar siempre** (el código lo hace, la
annotation por defecto lo lleva):

- ✅ #3 Music drops en momentos críticos — via `music_schedule`
- ✅ #4 Speed ramps en revelaciones/caídas — via `clip.speed`
- ✅ #6 Chapters YouTube (siempre, es gratis) — via 2ª pasada
- ✅ #11 Pull-quotes en pantalla — via `clip.pull_quote`
- ✅ #12 Question hook intro — via `title` overlay primer clip
- ✅ #16 Callbacks narrativos — manual, sin chequeo automático
- ✅ #18 Cultural moments — editorial + regex en `score_story.py`

**B · Implementado en render_v3 pero típicamente vacío en la annotation —
hay que poblarlo viaje por viaje**:

- ⚠️ #5 Timestamps en pantalla — feature OK, en los timelines actuales hay 1 por video (debería ser ≥1 por capítulo). Ver `PLAN_MEJORAS.md` M2.
- ⚠️ #8 Stats overlay — feature OK, 2-8 por video (subutilizado).
- ⚠️ #9 SFX pack — feature OK (timeline.sfx[] con adelay+amix), pero 0 SFX events en los 4 viajes activos. Bajar 6-8 stems a `sfx/` y citarlos. Ver `PLAN_MEJORAS.md` M3.
- ⚠️ #15 Cold open dramático — soportado parcialmente con `clip.mute_audio:true` (silencia). Falta el corte-a-negro entre cold open e intro. Ver `PLAN_MEJORAS.md` M8.

**C · Pendiente render v3.1 — marcado ✅ históricamente pero el código aún
no lo hace**:

- 🚧 #1 J-cuts audio anticipándose al corte visual — hoy sólo hay `audio_extend` que pad-ea silencio al final del clip; no es lo mismo.
- 🚧 #2 Crossfade xfade entre actos — el concat de clips es duro. El xfade entre tracks de música sí existe; entre clips de video no.
- 🚧 #7 Minimap PNG animado en esquina — `build_route_map.py` genera HTML interactivo, no PNG overlay. Workaround manual: snapshot Google Maps insertado como clip estático en el timeline.
- 🚧 #17 Drone-fake Ken Burns — no hay `zoompan` en `render_v3.py`. Se puede emular insertando clips zoomados ya re-encodeados.

Estimaciones y priorización de implementar el bloque C: ver
`PLAN_MEJORAS.md` § 3 M8.

**NO aplicar**:
- ❌ #10 Color por hora del día (el LUT ya hace heavy lift)
- ❌ #13 Re-estructurar story arc (preferimos cronológico)
- ❌ #14 Presentación explícita de personajes (Deiby aparece naturalmente)

## 🎨 Estilo visual

| Decisión | Valor |
|---|---|
| LUT | `reference/luts/yecoCR_Orange_and_teal.cube` siempre |
| Tipografía título | Bebas Neue Regular |
| Tipografía subtítulo | Anton Regular (Montserrat falla en Pillow) |
| Color título principal | Blanco con borde negro |
| Color subtítulo/accent | Amarillo `#FFD500` |
| Vignette | suave (`PI/5.5`) |
| Letterbox 21:9 | NO (moto necesita FOV vertical) |
| Format | 1080p H264 + AAC |
| Bitrate | CRF 23-24 (~15-20 Mbps) |

## 🎵 Música

| Decisión | Valor |
|---|---|
| Estilo | Cinematic-adventure (Pixabay) |
| Cantidad por video | 6-8 tracks distintos por mood |
| Atribución | Sí en YouTube description (Pixabay Content License) |
| Tracks ya descargados | 12 en `music/` reusables |
| Voiceover | NO (usuario no puede grabar) |

## 🎤 Audio

| Decisión | Valor |
|---|---|
| Highpass voz | 180 Hz (corta viento) |
| Lowpass voz | 4500 Hz (corta agudo) |
| Compresión | acompressor threshold=-20dB ratio=3 |
| Boost volumen voz | 1.6x |
| Sidechain duck | threshold=0.025 ratio=10 (música baja con voz) |
| Loudness target | -16 LUFS (YouTube standard) |
| De-esser | Sí |

## 🎯 Format / Duración

| Tipo | Duración | Aspect | Bitrate |
|---|---|---|---|
| Long-form | 22-30 min | 1920x1080 | CRF 23-24 |
| Shorts | 60-90s | 1080x1920 (blur background fit) | CRF 26 |
| Thumbnail | — | 1920x1080 | JPEG 92% |

> Duración revisada 2026-05-28 a partir del audit del canal: 7 de los top-10
> hits son >25 min. El "largo cuando hay tema" funciona. Ver `OBJETIVO.md`.

## 🗺️ Datos del canal

| Campo | Valor |
|---|---|
| Canal | https://www.youtube.com/@yecoCR |
| Logo | `reference/branding/channel.jpg` |
| Colores marca | Teal `#1a4d5c`, Naranja `#d97706`, Amarillo `#FFD500` |
| Idioma | Español Costa Rica (con slang: "pura vida", "mae", "diay", "tuanis") |
| País | Costa Rica |
| Tipo contenido | Moto-aventura long-form |
| Audiencia | Bilingüe (español/inglés via títulos bilingües) |

## 🏍️ Equipo (constantes)

| Item | Detalle |
|---|---|
| Moto 1 | Honda CRF250L |
| Moto 2 | Honda CRF230 |
| Cámara | GoPro Hero (1080p30, chin mount) |
| Ruta cámara | Mayoría rotada -180° (~85% chip mount upside down) |

## 👥 Personas recurrentes

| Nombre | Rol | Cómo aparece |
|---|---|---|
| **Yeco** | Narrador / dueño canal | POV principal, voz frecuente |
| **Deiby** | Compañero recurrente | Aparece naturalmente, NO presentar explícito |

## 🏷️ Hashtags estándar canal

```
#motoaventura #costarica #offroad #overland #motorcycle #vlogviaje
#hondacrf #puravida #adventure #motorcycletravel #adventureriding
#motovlog #costaricaadventure
```

Agregar por video: lugares específicos (`#puriscal #quepos #tarrazu` etc).

## 📝 Convenciones de naming

| Archivo | Patrón |
|---|---|
| Vlog principal | `vlog_v3_<NombreViaje>.mp4` |
| Subtítulos | `vlog_v3_<NombreViaje>.srt` |
| Shorts | `vlog_v3_SHORTS.mp4` |
| Thumbnail | `thumbnail.jpg` |
| Description | `youtube_description.txt` |

## 🎞️ Estructura típica de timeline (referencia 22-30 min)

```
0:00-0:05    Cold open dramático (sin logo, sin intro pesada)
0:05-0:40    Intro montaje (6-8 cuts) + question hook
0:40-3:00    Capítulos I-III (salida + entrada al offroad + primera cordillera)
3:00-6:00    Capítulos IV-V (puentes + foreshadow drama)
6:00-10:00   Capítulo VI (LA CAÍDA o momento dramático principal)
10:00-13:00  Capítulos VII-VIII (recuperación + cultural moment local)
13:00-17:00  Capítulos IX-XII (descenso + reveal destino + llegada)
17:00-21:00  Capítulos XIII-XIV (atardecer + camping + comida)
21:00-25:00  Capítulo XV-XVI (Día 2 / exploración / regreso)
25:00-26:00  Outro + callback final + stats
```

Para vlog corto (single de un día, sin segundo día) reducir a 18-22 min
comprimiendo cap XV-XVI o eliminándolos. **No forzar a 30 si el material
no da** — mejor 20 min apretados que 28 con relleno.

## ✅ Defaults que aplico SIN preguntar

> **Nota (2026-05-28)**: defaults de thumbnail re-alineados con
> `OBJETIVO.md` § 6.5 ("thumbnail con cara + texto 3 palabras"). El default
> anterior (16 best-of, #3, "<KM> KM EN MOTO") venía del primer vlog y no
> matchea el patrón de los referentes (Lexie Limitless, Pows, MagaaaBassMan).
> Ver `PLAN_MEJORAS.md` M7.

Si el usuario delega, aplico:
- Thumbnail: extraigo 16 best-of, **priorizo frames con cara detectable +
  selfie del rider con paisaje atrás**. Si no hay cara clara, fallback al
  #3 (suele ser dos motos en off-road).
- Texto thumbnail: **3 palabras grandes** con un micro-conflicto o sorpresa
  (`ME CAÍ`, `NO LOGRAMOS`, `MUCHO MIEDO`, `SOLOS EN MONTAÑA`). Si no hay
  micro-conflicto del transcript, fallback a `<KM> KM EN MOTO`.
- Música: bajo según mood de cada capítulo
- SFX: extraigo motor de tus clips + bajo whoosh/impact de Pixabay
- Minimap: snapshot Google Maps satelital en 2-3 transiciones geográficas grandes
- Stats: aparecen en reveal mar (`<km> KM RECORRIDOS`), outro (`<km> KM · <días> DÍAS · <eventos>`)
- Cleanup: borrar versiones viejas v1/v2 al final, dejar solo el v3 final
- File size target: 800 MB - 2 GB según duración
