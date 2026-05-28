# 06 · Mejoras futuras + ideas de investigación

Investigación 2026 de qué hacen los grandes (Sinewan, Itchy Boots, FortNine) y herramientas nuevas que vale la pena explorar.

## 🎨 Cinematografía / Color

### Hance (ffmpeg cinematic engine)
**Qué**: motor GPU-accelerated que da halation, bloom, chromatic aberration, vignette, split-tone, grain, camera shake en una sola pasada con ffmpeg.
**Por qué importa**: el LUT solo da color. Hance agrega el "look físico" de película real.
**Cómo evaluar**: probar en una scene del v3 para comparar con sin Hance.
**Riesgo**: requires GPU, puede no ir en Intel UHD.
**Prioridad**: ⭐⭐ media

### Film grain (ya disponible en ffmpeg)
**Qué**: filtro `noise=alls=10:allf=t` simula grano de película.
**Por qué**: añade textura "premium" a video digital limpio.
**Cómo**: agregar `noise=alls=8:allf=t` al final del color chain.
**Prioridad**: ⭐⭐⭐ alta (fácil, sutil)

### Chromatic aberration sutil
**Qué**: leve separación RGB en bordes simula lente vintage.
**Cómo en ffmpeg**:
```
split[a][b];
[a]format=gbrp,extractplanes=r+g+b[ar][ag][ab];
[ar]translate=2:0[arx];
[ab]translate=-2:0[abx];
[arx][ag][abx]mergeplanes=0x001020:gbrp,format=yuv420p
```
**Prioridad**: ⭐ baja (efecto muy sutil, riesgo de overprocessing)

## 🎬 Edición / Pacing

### Auto peak-action detection (CV + audio)
**Qué**: combinar optical flow (movimiento) + spectral energy (audio spikes) para auto-identificar momentos clave.
**Por qué**: ahorra 60-80% del tiempo de revisión manual de clips.
**Implementación**:
- OpenCV `cv2.calcOpticalFlowFarneback` para magnitude por frame
- librosa para detect onset events (spectral energy spikes)
- Marcar timestamps donde **ambos** están altos = momento ALTO
**Prioridad**: ⭐⭐⭐⭐ alta — sería un game-changer para automatizar el cross-reference

### Beat-matched cuts
**Qué**: detectar BPM de música + cuadrar cortes en beats fuertes.
**Por qué**: lo hace GoPro Quik. Sensación "premium" sin que se note.
**Implementación**: librosa beat tracking → ajustar `out` de cada clip al beat más cercano.
**Prioridad**: ⭐⭐⭐ media

### YAML → timeline.json automatizado
**Qué**: script que lee `clip_annotation.yaml` y emite `timeline_v3.json` automáticamente.
**Por qué**: actualmente yo (Claude) lo escribo a mano. Esto haría el proceso 100% automático.
**Implementación**: parser de yaml + reglas de transformación (timestamps_clave → clip entries con in/out, importancia → score, etc.)
**Prioridad**: ⭐⭐⭐⭐⭐ máxima — pieza faltante para que el seed sea verdaderamente self-running.

## 📊 YouTube algoritmo 2026 (insights nuevos)

### El "15-second hook" es CRÍTICO (no 30)
**Dato**: videos que retienen al espectador en los primeros **15 segundos** retienen 65% al minuto 3. Si pierdes en los primeros 15s, retention cae <45% en todo el video.
**Implicación**: el COLD OPEN debe pegar duro en los primeros 5-15s, no esperar al minuto 1.
**Acción**: validar que tu cold open + intro montage cumplen esto.

### Paradoja CTR vs Retention
**Dato**: thumbnails con alta CTR pero baja retention = penalización del algoritmo.
**Implicación**: no clickbait. Si decís "EL ACCIDENTE" en el thumbnail, el video DEBE entregar accidente real significativo en los primeros 30s.
**Acción**: mantener el thumbnail veraz, no exagerar.

### Chapters: ⚠️ paradoja en contenido narrativo
**Dato 2026**: para contenido story-driven (documentales, vlogs narrativos), los chapters pueden **HURT** retention porque la gente salta secciones.
**Implicación**: nuestros vlogs son narrativos → considerar **NO usar chapters explícitos** O usar chapters muy genéricos que NO inviten a saltar (ej: "Parte 1" en vez de "La Caída").
**Tradeoff**: chapters dan +SEO pero -retention. Hay que balancear.
**Recomendación nueva**: hacer A/B testing — subir mismo vlog 2 veces con/sin chapters y comparar retention.

### Thumbnail Best Practices 2026
- **Simplicidad**: 1 elemento dominante + 1 secundario. Más de 4 elementos = caos.
- **Contraste**: rojo, amarillo, azul brillante destacan sobre el gris de YouTube.
- **Impacto emocional**: cara humana > paisaje > texto.
- **Texto legible a mobile** (<200x113 px ideal).
- **Test**: ver el thumbnail al 25% tamaño — ¿se entiende?

## 🤖 Herramientas AI nuevas para evaluar

### Adobe Firefly Quick Cut (2026)
**Qué**: auto rough cut + color grading + long-form narrative structuring.
**Costo**: suscripción Adobe.
**Prioridad**: si tenés CC, vale la pena evaluar. Sino, skip.

### GoPro Quik Auto-Edit
**Qué**: auto highlight + beat match a música.
**Costo**: free.
**Limitación**: muy genérico, sin control narrativo fino.
**Cuándo usar**: para Shorts/Reels rápidos cuando no quieres customizar.

### CapCut
**Qué**: auto-captions + auto-silence-removal + auto-reframe (horizontal→vertical).
**Costo**: free / freemium.
**Caso de uso ideal**: generar Shorts vertical desde long-form (mejor que mi script actual de blur background).
**Prioridad**: ⭐⭐⭐ media — vale la pena evaluar para Shorts

### Whisper-X (timestamps por palabra mejorados)
**Qué**: fork de Whisper que da timestamps por palabra más precisos.
**Por qué**: para pull-quotes perfectos con duración exacta de cada palabra.
**Cómo**: `pip install whisperx`
**Prioridad**: ⭐⭐ media — `large-v3 + word_timestamps=True` ya da bueno; este sería 5% mejor

## 🗺️ Características visuales no implementadas aún

### Minimap animado (no solo snapshot)
**Qué actual**: snapshot estático en transiciones geográficas.
**Mejora**: animación CSS-style de la línea GPS dibujándose en tiempo real.
**Implementación**: generar 30-60 PNGs por segundo de animación con folium + composite con overlay.
**Costo computacional**: alto.
**Prioridad**: ⭐⭐ media — bonito pero no esencial.

### Stats real-time durante riding
**Qué**: speedo, RPM, elevación que se actualizan continuamente en esquina.
**Implementación**: usar `gopro-overlay` que ya genera estos overlays.
**Prioridad**: ⭐⭐⭐ alta — diferenciador real vs vlogs típicos.

### Drone-fake Ken Burns mejorado
**Qué actual**: zoompan básico.
**Mejora**: combinar zoom + pan en direcciones que sigan composición de la foto.
**Implementación**: usar opencv saliency map para encontrar centro de interés + animar pan hacia él.
**Prioridad**: ⭐⭐ media.

## 🎼 Audio mejoras

### RX (iZotope) de-noise (no es free)
**Qué**: AI de-noise específico para wind noise en motovlogs.
**Costo**: $399-$1500.
**Alternativa free**: `arnndn` filter en ffmpeg con modelo pre-entrenado.

### Voz: AI cloning para narración (sin grabar)
**Qué**: usar ElevenLabs / OpenAI TTS para narración no-grabada.
**Riesgo**: detectable, puede sentirse artificial.
**Cuándo**: solo si el usuario rechaza grabar voiceover Y la narración aporta mucho.
**Prioridad**: ⭐ baja.

### Auto music remix por tempo
**Qué**: cambiar tempo de música automáticamente para que coincida con velocidad de cortes.
**Implementación**: ffmpeg `atempo` ajustado dinámicamente.
**Prioridad**: ⭐ baja — muy técnico, beneficio incremental.

## 📱 Distribución multi-plataforma

### Optimal vertical Shorts (vs blur background)
**Limitación actual**: blur background es "lazy", se ve como "video horizontal forzado".
**Mejora**: auto-reframe inteligente con CapCut o `ffmpeg cropdetect` que sigue el sujeto.
**Implementación**: detectar handlebar/center action + crop dinámico que se mueve.
**Prioridad**: ⭐⭐⭐⭐ alta — mejor experiencia para audiencia móvil.

### TikTok-specific edits (1:1 cuadrado)
**Qué**: versión 1:1 para Instagram Feed + TikTok feed.
**Implementación**: similar a Shorts pero crop a cuadrado.
**Prioridad**: ⭐⭐ media.

### Stories teaser (15 seg + texto vertical)
**Qué**: 15-segundo teaser para Instagram Stories que linkea al video completo.
**Implementación**: cold open + question hook + "VER COMPLETO EN YOUTUBE".
**Prioridad**: ⭐⭐⭐ alta — distribuir = más views.

## 🧠 Storytelling / narrativa

### Estudiar más a Sinewan (técnicas específicas)
**Patrones identificados**:
- Apertura con paisaje + voiceover reflexivo (5-10 seg)
- "Hoy es el día X de mi viaje número Y" — context inicial
- Personajes locales con bocadillos de nombre + ubicación
- Cierre con next-episode teaser

**No identificados aún**:
- Frecuencia exacta de cortes (cuts/min)
- Tipo de transición preferida
- Longitud típica de monólogos

**Plan**: descargar 3 videos suyos a 720p, hacer scene detection con PySceneDetect, medir cuts/min y duración promedio de toma.

### Estudio formal de yecoCR (canal propio)
**Por qué**: el mejor referente es el propio. Identificar:
- Frases recurrentes / catchphrases
- Patrones de apertura/cierre
- Estilo de overlays
- Estructura típica de episodio

**Plan**: análisis similar al de Sinewan sobre los 3 videos top de yeco.

## 🏗️ Pipeline / infraestructura

### Multi-project support real
**Qué**: scripts deberían aceptar `--project-dir` argument en vez de hardcoded path.
**Implementación**:
- Crear `config.py` con `get_paths(project_dir)` factory
- Refactorizar los 22 scripts para usar config
**Esfuerzo**: ~4 hrs.
**Prioridad**: ⭐⭐⭐⭐ alta si planeás muchos viajes.

### Cache inteligente de análisis
**Qué actual**: re-correr `inventory.py` etc. siempre que se invoca el orquestador.
**Mejora**: detectar si raw/ cambió desde el último run; si no, skip.
**Implementación**: hash de filenames + sizes → comparar con cached state.
**Prioridad**: ⭐⭐ media.

### Render preview rápido (proxy)
**Qué**: re-encode raw a 480p proxies + renderizar timeline sobre proxies para validar rápido. Si OK → render full 1080p.
**Por qué**: render full toma 30 min, proxy toma 5 min.
**Implementación**: pre-step de `ffmpeg ... scale=854:480` por clip.
**Prioridad**: ⭐⭐⭐ alta — agiliza iteraciones.

## 📈 Métricas a trackear post-upload

Para validar qué está funcionando, después de subir cada vlog medir:
- **CTR (click-through rate)** — meta: >5%
- **Average view duration** — meta: >50% del total
- **Audience retention curve** — buscar drops grandes para iterar
- **Top traffic source** — orgánico vs suggested vs search
- **Comments engagement** — cuántos preguntan por la ruta/equipo

**Action**: si CTR<5% → revisar thumbnail. Si retention<50% → revisar hook/pacing.

---

## 🎯 Priorización sugerida (orden de implementación)

1. **YAML → timeline.json automatizado** (#1 game changer)
2. **Multi-project support real** (#1 escalabilidad)
3. **Film grain en color chain** (#1 polish quick win)
4. **Auto peak-action detection** (CV + audio)
5. **Beat-matched cuts**
6. **Render preview proxy** (acelera iteración)
7. **Stats real-time GPS overlay**
8. **Auto-reframe inteligente para Shorts**
9. **Stories teaser version**
10. Probar Hance para look cinematográfico premium

## 📚 Fuentes consultadas

- [Hance - Film-grade footage CLI](https://github.com/Orva-Studio/hance)
- [Best Free LUTs for Color Grading in 2026](https://www.presetpro.com/best-free-luts-color-grading-2026/)
- [YouTube Chapters strategy 2026 (Humble and Brag)](https://humbleandbrag.com/blog/youtube-chapters)
- [YouTube Thumbnail Best Practices 2026 (Ampifire)](https://ampifire.com/blog/best-youtube-thumbnail-guide-examples-best-practices-2026-for-high-ctr/)
- [YouTube CTR Optimization 2026 (Tube Analytics)](https://www.tubeanalytics.net/blog/youtube-ctr-optimization)
- [AI Video Editing Tools 2026 (Digen)](https://resource.digen.ai/best-automated-ai-video-editing-software-2026/)
- [GoPro AI auto-edit motion + audio analysis](https://www.alibaba.com/product-insights/how-to-use-ai-to-auto-edit-gopro-footage-by-detecting-peak-action-moments-using-motion-audio-spike-analysis.html)
- [OSL-ActionSpotting library](https://arxiv.org/pdf/2407.01265)
