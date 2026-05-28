# 02 · Preferencias del canal — @yecoCR

Doc narrativo del **por qué editorial** detrás de los defaults técnicos. Para los **valores exactos** consultar el SSOT:

```bash
python scripts/show_style.py                    # ver todo
python scripts/show_style.py --section audio    # ver una sección
python scripts/show_style.py <viaje>            # con override per-viaje
```

Si un número aparece en este doc y también en `config/style_profile.yaml`, **el .yaml manda** — este doc puede estar desalineado. Reportar al humano si hay conflicto.

---

## 🎬 Guion preferido

**Estructura**: `C+ Documental Itinerario` (estilo Sinewan + Itchy Boots).

Características:
- Cronológico con capítulos numerados (I, II, III, ...)
- **Highlight reel intro obligatorio** — 5-8 cortes rápidos del top adrenaline al inicio (no un solo cold-open). Ver `scripts/build_highlight_intro.py`
- Interludios reflexivos en momentos clave
- Cultural moments incluidos (encuentros con locales, comida típica)
- Callback narrativo: la pregunta del `pretrip_brief.md` se responde visualmente al final
- Outro con frase memorable + stats finales del viaje

**NO usar**:
- Story Arc clásico Hollywood — perdés autenticidad
- Cronológico plano sin capítulos — falta polish
- Cold-open de 1 clip único — solo para viajes contemplativos sin picos (poas-style); usar `cold_open_picker.py` solo en ese caso

## ⚙️ Tier improvements

Catálogo completo en `editorial/TIER_SYSTEM.md`. El pipeline actual cubre la mayoría automáticamente:

- **Highlight reel intro** — `build_highlight_intro.py` (obligatorio)
- **Music drops por mood** — `music_scheduler.py` por chapter
- **SFX deterministas** — `sfx_mapper.py` + `snap_sfx_to_beats.py` (whoosh/ding/impact en downbeat)
- **Speed ramps** — `clip.speed` en cold open + climax
- **Chapters YouTube** — `render_v3` genera 2ª pasada
- **Pull-quotes literales** — `clip_annotation_to_timeline.py` + `PULL_QUOTES_GUIDE.md`
- **Question hook** — `pretrip_brief.md` §1 → `callback_finder.py` propone respuesta
- **Cultural moments** — editorial + regex en `score_story.py`
- **Timestamps + stats** — `auto_populate_overlays.py` por chapter + climax + outro
- **Ambient track** — `assign_ambient_track.py` por mood dominante
- **Ken Burns** — flag `ken_burns: true` per-clip (render_v3 zoompan). Auto: `auto_mark_ken_burns.py` lo activa en clips wide-paisaje (top cinematic score)
- **Xfade entre chapters** — opt-in via `timeline.xfade_chapters: true` + `xfade_chapters_duration_s` (default 1.0). render_v3 corre **two-pass**: pass 1 rinde cada chapter a un mp4 intermedio (`work/_tmp/chapters_xfade/chXX.mp4`), pass 2 los stitchea con xfade + acrossfade. ffprobea los intermedios para usar duraciones reales en los offsets (evita desfase si un clip rinde más corto de lo teórico). Comprime tiempo total en `(n_chapters - 1) × xfade_dur` s. **Caveat**: incompatible con `ken_burns` cuando un chapter tiene >1 clip con zoompan (heap OOM histórico de zoompan + concat). Si activás xfade_chapters, deshabilitá ken_burns en esos clips

**NO aplicar**:
- ❌ Color por hora del día — el LUT primario ya hace heavy lift
- ❌ Re-estructurar story arc — preferimos cronológico
- ❌ Presentación explícita de personajes — Deiby aparece naturalmente

## 🎨 Estilo visual

Valores en `config/style_profile.yaml` § `color`, `video`, `fonts`.

Decisiones editoriales (no cambian):
- **LUT primario**: Orange & Teal del canal (no swappear sin razón editorial)
- **Vignette suave** (no marketing-style heavy)
- **NO letterbox 21:9** — moto necesita FOV vertical completo
- **Tipografía título**: Bebas Neue (alta legibilidad small-screen)
- **Tipografía subtítulo**: Anton (Montserrat-Bold no se usa: bug Pillow variable font)
- **Color título**: blanco + borde negro (legible sobre cualquier paisaje)
- **Color accent**: amarillo `#FFD500` (stats, números, énfasis)

Multi-LUT por chapter mood — **pendiente render v3.1, NO usar todavía**. Estado real (audit 2026-05-28):

- `multi_lut_per_chapter.py` genera el plan + emite `chapter.lut` en el timeline,
  pero el render no consume ese campo.
- Las 4 LUT secundarias (`desaturated_cool`, `warm_sunset_boost`, `muted_warm`,
  `cool_teal`) están marcadas `TODO descargar` en el script — los `.cube` files
  **no existen** en `reference/luts/`.
- Ningún timeline activo tiene `chapter.lut` poblado.

Para implementarlo de verdad hay que: (a) descargar/crear las 4 LUTs, (b) extender
`render_v3.py` para parsear `chapter.lut` por capítulo + intercalarlas en el
filter_complex. Estimación 6-8 h. Mientras tanto sólo se usa el LUT primario
Orange & Teal del canal.

## 🎵 Música

Valores en `config/style_profile.yaml` § `music`. Catálogo en `docs/MUSIC_CATALOG.md`.

Decisiones editoriales:
- **Estilo**: cinematic-adventure de Pixabay (uso comercial OK con atribución)
- **Cantidad por video**: 5-8 tracks únicos asignados automáticamente por mood (intro/camino/drama/reveal/camping/outro) vía `music_scheduler.py`
- **Atribución**: siempre en YouTube description (auto-incluida por `generate_youtube_description.py`)
- **Voiceover**: NO. El usuario no graba VO en estudio. Toda la voz viene del audio crudo de las GoPro

## 🎤 Audio

Valores exactos en `config/style_profile.yaml` § `audio` (loudnorm, sidechain, voice processing chain).

Decisiones editoriales:
- **Voz prioritaria sobre música** — sidechain duck activo (música baja cuando habla)
- **RNNoise activado** para denoise (auto-disable cuando >3 clips para evitar memory crash ffmpeg)
- **De-esser activo** — el chin mount captura mucho sibilance
- **Highpass corta viento** + **lowpass corta agudo** (chain estándar voz GoPro)
- **Loudness target -14 LUFS** — spec actual YouTube/Shorts (no usar -16, es spec viejo de Spotify)

## 🎯 Duración

Valores en `config/style_profile.yaml` § `duration`.

**Regla**: data-driven, no rígida. Correr `recommend_duration.py` antes de decidir target.

- **Long-form**: sweet spot 18-25 min, hard range 8-40 (ver OBJETIVO.md sobre por qué)
- **Shorts**: 60-90s (vertical 9:16 vía `auto_reframe_shorts.py`, mejor que blur)
- **Anti-pattern**: forzar 22-30 min cuando el material da 15. Mejor 15 sólidos que 25 con relleno.

## 🗺️ Datos del canal

| Campo | Valor |
|---|---|
| Canal | https://www.youtube.com/@yecoCR |
| Logo | `reference/branding/channel.jpg` |
| Idioma principal | Español Costa Rica con slang (mae, diay, pura vida, tuanis, qué chiva) |
| País | Costa Rica |
| Tipo contenido | Moto-aventura long-form documental |
| Audiencia | Bilingüe — títulos mix ES/EN (~70/30) |

## 🏍️ Equipo (constantes)

| Item | Detalle |
|---|---|
| Moto 1 | Honda CRF250L |
| Moto 2 | Honda CRF230 |
| Cámara | GoPro Hero (1080p30, chin mount) |
| Orientación cámara | ~85% chip mount upside down — el pipeline lo detecta y corrige automáticamente (`orientation_combine.py`) |

## 👥 Personas recurrentes

| Nombre | Rol | Cómo aparece |
|---|---|---|
| **Yeco** | Narrador / dueño canal | POV principal, voz frecuente |
| **Deiby** | Compañero recurrente | Aparece naturalmente, NO presentar explícito |

Otras personas requieren autorización — capturadas en `clip_annotation.yaml.privacidad.no_mostrar_personas` o `no_mostrar_clips`.

## 🏷️ Hashtags

`generate_youtube_description.py` los genera automáticamente: 4 base del canal + contextuales por terreno/vehículo + lugares específicos del geocode. Cap 12 (YouTube castiga >15).

## 📝 Convenciones de naming

| Archivo | Patrón |
|---|---|
| Vlog principal | `vlog_v3_<NombreViaje>.mp4` |
| Subtítulos | `vlog_v3_<NombreViaje>.srt` |
| Shorts | `vlog_v3_SHORTS.mp4` |
| Thumbnail | `thumbnail.jpg` |
| Description | `youtube_description.txt` |

## ✅ Defaults que se aplican SIN preguntar

Si el usuario delega, el pipeline ejecuta:

- **Thumbnail**: extrae frames best-of, prioriza con cara detectable (`find_face_frames.py`) + selfie con paisaje atrás. Fallback: top adrenaline frame.
- **Texto thumbnail**: 3 palabras grandes con micro-conflicto (`ME CAÍ`, `NO LOGRAMOS`, `MUCHO MIEDO`). Fallback: `<KM> KM EN MOTO`.
- **Música**: asignada por mood de cada chapter (`music_scheduler.py`).
- **SFX**: whoosh chapter-end, ding chapter-start, impact en picos adrenaline, todos snappeados al downbeat (`sfx_mapper.py` + `snap_sfx_to_beats.py`).
- **Ambient track**: por mood dominante del viaje (`assign_ambient_track.py`).
- **Stats overlay**: en climax + outro, formato `<km> KM · <horas> HORAS · <caídas> CAÍDAS · <lugares> LUGARES`.
- **Timestamps overlay**: en primer clip de cada chapter, formato `HH:MM AM · LUGAR`.
- **Highlight reel intro**: 6 cortes del top adrenaline al inicio (`build_highlight_intro.py`).
- **YouTube description**: auto-generada con chapters + ruta + música + hashtags.
- **Validación pre-upload**: `validate_upload_readiness.py` debe pasar antes de subir.

## 🔧 Override per-viaje

Cualquier default editorial se puede overridear creando `projects/<viaje>/style_override.yaml` con las mismas keys que `config/style_profile.yaml`. Merge profundo. `new_project.py` ya copia el template vacío (todo comentado) — basta con descomentar las keys que querés cambiar.

Ejemplo: viaje contemplativo (sin caída, paisaje manda) → reel intro más calmo:

```yaml
# projects/<viaje>/style_override.yaml
intro:
  reel_cuts: 3
  reel_duration_per_cut: 2.0
sfx:
  max_impacts_global: 1   # menos impacto, más respiro
```

Verificar el style efectivo con `python scripts/show_style.py projects/<viaje>`.
