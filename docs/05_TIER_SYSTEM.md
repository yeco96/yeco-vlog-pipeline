# 05 · Sistema de Tiers — catálogo de mejoras

18 técnicas probadas, agrupadas por esfuerzo/impacto. Basado en estudios de Charly Sinewan, Itchy Boots, y benchmarks de retention YouTube 2026.

## 📊 Tier 1 — Quick wins (15-30 min procesamiento extra)

### #1 J-cuts en audio
**Qué**: el audio del clip siguiente entra 0.3s antes del corte visual.
**Por qué**: anticipa y conecta. Cerebro no detecta el corte como tal.
**Cómo**: en el filter chain, hacer `[audio_n+1]asetpts=PTS-0.3/TB[audio_n+1_jcut]` y mezclar.
**Default**: ✅ aplicar siempre.

### #2 Crossfade xfade entre actos
**Qué**: dissolve de 1s al cambiar de capítulo.
**Por qué**: marca transición temporal sin texto explícito.
**Cómo**: filter `xfade=transition=fade:duration=1:offset=X`.
**Default**: ✅ aplicar entre capítulos principales (no todos los clips).

### #3 Music drops en momentos críticos
**Qué**: silencio o caída brusca de música en momentos dramáticos.
**Por qué**: silencio = atención. La caída con silencio cae 10x más fuerte.
**Cómo**: dividir música en segmentos + volume=0 en momento clave.
**Default**: ✅ aplicar en cold open, caída, primera vista del mar/destino.

### #4 Speed ramps
**Qué**: cambio de velocidad (0.5x a 1.5x) en momentos clave.
**Por qué**: saborea la revelación o intensifica acción.
**Cómo**: `setpts=2*PTS` (slow) o `setpts=0.5*PTS` (fast). Audio: `atempo=0.5` o `2.0`.
**Default**: ✅ 0.5-0.65x en caída/impacto, 0.75x en reveal mar.

### #5 Timestamps en pantalla
**Qué**: hora real del día ("8:53 AM · LOS SANTOS") esquina inf derecha.
**Por qué**: sentido de realidad/diario de viaje (estilo Sinewan).
**Cómo**: drawtext con fade in/out.
**Default**: ✅ uno por capítulo nuevo (no en cada clip).

### #6 Capítulos YouTube
**Qué**: metadata mp4 con [CHAPTER] entries.
**Por qué**: +15-20% retention (data pública). Gratis, sólo metadata.
**Cómo**: archivo metadata + `ffmpeg -map_metadata 1`.
**Default**: ✅ siempre. ~1 capítulo cada 1-3 min (sweet spot validado por `validate_upload_readiness.py`; thresholds en `style_profile.yaml` § `pacing.chapter_length_min_s/max_s`).

## 🟡 Tier 2 — Medium effort (1-2 hr procesamiento extra)

### #7 Minimap en esquina
**Qué**: mini mapa con ruta GPS animada.
**Por qué**: visualiza progreso del viaje.
**Cómo**:
- Generar PNG snapshot con folium o staticmap (Google Maps style)
- Overlay con `filter_complex overlay=W-w-20:20`
**Default**: ✅ pero solo en 2-3 transiciones geográficas importantes (no en cada capítulo).
**Pendiente**: aún no implementado en pipeline, sumar en v3.1.

### #8 Stats overlay
**Qué**: "234 KM · -1,500 MSNM · 4:30 PM" en momento clave.
**Por qué**: contexto físico al viaje.
**Cómo**: drawtext con datos extraídos de GPS + creation_time.
**Default**: ✅ en reveal destino, outro, momentos de stats interesantes.

### #9 Sound effects pack
**Qué**: whoosh transitions, motor rev, ding arrival, impact bass.
**Por qué**: profesionalismo audio.
**Cómo**:
- Whoosh/ding/impact: bajar de Pixabay
- Motor rev: extraer de tus clips (auténtico, mejor)
- Lluvia/río: extraer de tus clips
**Default**: ✅ pero solo en cortes principales y momentos clave.
**Pendiente**: aún no implementado en pipeline, sumar en v3.1.

### #10 Color por hora del día
**Qué**: tint warm en mañana, cool en noche, golden en atardecer.
**Por qué**: sutil pero el ojo lo percibe.
**Default**: ❌ NO aplicar (el LUT ya hace heavy lift, agrega complejidad).

### #11 Pull-quotes en pantalla
**Qué**: frases memorables aparecen como gran texto blanco animado.
**Por qué**: refuerza la frase clave (Itchy Boots usa esto mucho).
**Cómo**: drawtext con `enable='between(t,X,Y)'` + fade.
**Default**: ✅ 6-15 pull-quotes por video (las frases más memorables identificadas en transcripciones).

### #12 Question hook intro
**Qué**: superpone pregunta sobre primera toma del intro (4-5s).
**Por qué**: cerebro retiene mientras busca la respuesta.
**Default**: ✅ siempre. Texto cortó dramático tipo `DE LA MONTAÑA AL PACÍFICO`, `¿LOGRAREMOS?`, `300 KM EN MOTO`.

## 🔵 Tier 3 — Big swings (cambios estructurales)

### #13 Re-estructurar Story Arc
**Qué**: cambiar de cronológico a setup→conflicto→clímax→resolución.
**Por qué**: estructura Hollywood más adictiva.
**Default**: ❌ NO aplicar (perdés autenticidad documental, preferís cronológico).

### #14 Introducir personajes explícito
**Qué**: presentar al compañero en primeros 60s con voiceover/texto.
**Por qué**: da con quién identificarse.
**Default**: ❌ NO aplicar (Deiby aparece naturalmente, no fuerces).

### #15 Cold open con momento dramático
**Qué**: 3-5s del momento más fuerte (caída, drama climatológico) sin contexto, corte a negro, intro.
**Por qué**: técnica trailer Netflix. "¿Qué pasó?" → quedan enganchados.
**Cómo**: primer clip del timeline = momento fuerte con speed ramp 0.5-0.65x.
**Default**: ✅ siempre que haya un momento dramático claro (caída, casi-caída, tormenta, etc.).

### #16 Callbacks narrativos
**Qué**: abrir con pregunta/imagen, cerrar mostrando la respuesta + misma imagen.
**Por qué**: cierre narrativo emocional.
**Cómo**: usar la primera toma del intro nuevamente en el outro contextualizada.
**Default**: ✅ siempre que haya question hook (#12).

### #17 Drone-fake con Ken Burns
**Qué**: zoom-out lento sobre paisajes amplios para simular dron.
**Por qué**: si no tenés dron, este simula el shot épico.
**Cómo**: `zoompan=z='min(zoom+0.0015,1.3)':d=125:s=1920x1080`.
**Default**: ✅ en reveal del destino + paisajes importantes (2-4 momentos).
**Pendiente**: implementar en pipeline, sumar en v3.1.

### #18 Cultural moments
**Qué**: encuentros con locales, frases típicas regionales, comida típica.
**Por qué**: marca Charly Sinewan. Conecta con audiencia local + internacional.
**Cómo**: identificar en transcripciones (regex "pura vida", "tuanis", "mae", "diay") + clips de encuentros.
**Default**: ✅ incluir 2-4 cultural moments por video. Pueden ser de 5-30s cada uno.

---

## 🎯 Configuración default (yeco)

| Tier | Mejora | Default |
|---|---|---|
| 1 | #1 J-cuts | ✅ |
| 1 | #2 Xfade entre actos | ✅ |
| 1 | #3 Music drops | ✅ |
| 1 | #4 Speed ramps | ✅ |
| 1 | #5 Timestamps | ✅ |
| 1 | #6 Capítulos YouTube | ✅ |
| 2 | #7 Minimap | ✅ selectivo |
| 2 | #8 Stats overlay | ✅ selectivo |
| 2 | #9 SFX pack | ✅ |
| 2 | #10 Color por hora | ❌ |
| 2 | #11 Pull-quotes | ✅ |
| 2 | #12 Question hook | ✅ |
| 3 | #13 Story Arc | ❌ |
| 3 | #14 Presentar personajes | ❌ |
| 3 | #15 Cold open dramático | ✅ |
| 3 | #16 Callbacks | ✅ |
| 3 | #17 Drone-fake Ken Burns | ✅ |
| 3 | #18 Cultural moments | ✅ |

**Total aplicados**: 15 de 18.

## 📐 Reglas de retention probadas

- **Hook strength** (primeros 15s): medido por `score_hook_strength.py`. Thresholds en `style_profile.yaml` § `hook` (min_score, window_s).
- **Pattern interrupts**: cuts/overlays/music changes a intervalo regular. Threshold de gap en `style_profile.yaml` § `pacing.gap_threshold_s`. Validado por `validate_pacing.py`.
- **Cold open con sonido + visual sincronizado** = mejor apertura para adventure. Patrón implementado en `build_highlight_intro.py`.

## 📚 Estilo referentes

| | Charly Sinewan | Itchy Boots |
|---|---|---|
| Pacing | Lento intencional con bursts | Variable, sigue emoción |
| Narrativa | Primera persona reflexiva | Cándida, sin filtros |
| Inmersión cultural | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Cinematografía | ⭐⭐⭐⭐⭐ (drone+slider) | ⭐⭐⭐ (simple GoPro+drone) |
| Editing | Profesional, polished | Trial-and-error visible |
| Pull-quotes en pantalla | Raro | Frecuente |
| Voiceover | Frecuente | Raro |
| Encuentros con locales | Central | Frecuente |
| Mejor para emular si... | Tenés tiempo y patience | Querés autenticidad raw |
