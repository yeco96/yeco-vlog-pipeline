# 13 · AI Capabilities & Gaps

Análisis honesto de qué puedo y NO puedo hacer yo (Claude/AI) para editar el video, y cómo compensarlo con scripts/tools.

## 🟢 Lo que SÍ puedo hacer (natively)

| Capability | Cómo |
|---|---|
| **Leer texto** | Transcripts, anotaciones, código, docs |
| **Ver imágenes estáticas** | Frames extraídos, thumbnails, contact sheets |
| **Razonar narrativa** | Estructurar guiones, identificar arcos |
| **Escribir código** | Python, ffmpeg filters, shell scripts |
| **Buscar web** | Trends, técnicas, mejores prácticas |
| **Ejecutar comandos** | Via Bash/scripts |
| **Cruzar datos** | Combinar transcripts + GPS + scoring |

## 🔴 Lo que NO puedo hacer (gaps críticos)

### 1. NO puedo "ver" videos en movimiento
**Problema**: solo veo frames estáticos. No percibo:
- Velocidad / suavidad de movimiento
- Drama de una caída en tiempo real
- Pacing de una escena
- Calidad de la estabilización
- Motion blur / jitter

**Workaround**: extraer 6-10 frames por clip a tiempos clave + montaje como "strip visual"
→ **Script propuesto**: `extract_motion_strip.py` (ver abajo)

### 2. NO puedo "escuchar" audio
**Problema**: dependo 100% de Whisper transcripts. Pierdo:
- Tono / emoción (sarcasmo, excitación, miedo)
- Risas, suspiros, gritos no verbales
- Calidad música / mood
- Picos de audio (gritos = drama)
- Niveles (clipping, audio bajo)

**Workaround**: análisis de audio con librosa → waveforms PNG + energy peaks + BPM
→ **Script propuesto**: `audio_analysis.py` (ver abajo)

### 3. NO puedo evaluar el render FINAL
**Problema**: el .mp4 final lo veo solo por frames sampleados. No sé:
- Si las transiciones se ven bien
- Si el audio suena bien
- Si el pacing global funciona
- Si hay glitches/artifacts

**Workaround**: extraer MÁS frames sample + análisis audio del render + comparar con clips originales
→ **Script propuesto**: `validate_render.py`

### 4. NO puedo detectar movimiento / acción automáticamente
**Problema**: necesito el usuario me diga "la caída fue en X:XX". Por mi solo no veo eventos.

**Workaround**: OpenCV optical flow → detectar peaks de movimiento + cruzar con audio peaks
→ **Script propuesto**: `auto_detect_peaks.py` (ver abajo)

### 5. NO puedo reconocer caras / personas
**Problema**: no puedo distinguir Yeco de Deiby, ni saber cuándo cada uno habla.

**Workaround**: face_recognition library + identificar caras + speaker diarization en audio
→ **Script propuesto**: `identify_speakers.py`

### 6. NO puedo evaluar composición visual / cinematografía
**Problema**: puedo decir "se ve bien" pero no medir regla de tercios, leading lines, contraste.

**Workaround**: análisis de saliency + reglas de composición programáticas
→ **Script propuesto**: `composition_score.py`

### 7. NO puedo "sentir" el ritmo de la edición
**Problema**: no percibo si cuts cada 8s vs 12s vs 4s — el flow.

**Workaround**: análisis de duración por clip + heatmap visual del timeline
→ **Script propuesto**: `pacing_visualizer.py`

### 8. NO puedo detectar artifacts visuales
**Problema**: overexposure, focus loss, motion blur, lens flares no deseados, compresión visible — los miro pero no los catalogo.

**Workaround**: OpenCV histograma + análisis de blur + flag clips problemáticos
→ **Script propuesto**: `video_quality_audit.py`

### 9. NO puedo identificar música / mood de tracks
**Problema**: tengo tracks descargados pero no sé cuál es "happy" vs "melancólico" sin que el nombre del archivo lo diga.

**Workaround**: librosa para análisis MFCC + clustering por mood
→ **Script propuesto**: `music_classifier.py`

### 10. NO puedo aprender de mis ediciones pasadas automáticamente
**Problema**: cada video parto de cero, no acumulo "qué funcionó / qué no".

**Workaround**: feedback loop estructurado guardado como memoria
→ **Script propuesto**: `post_publish_metrics.py` + memoria de aprendizajes

---

## 🛠️ Scripts a agregar al seed para bridgear gaps

### Tier 1 — Máximo impacto, esfuerzo medio

#### `auto_detect_peaks.py` ⭐⭐⭐⭐⭐
**Qué hace**: por cada clip, combina:
- OpenCV optical flow para magnitude de movimiento por frame
- librosa onset detection para audio energy peaks
- Marca timestamps donde AMBOS están en p90+ → momentos clave

**Output**: `work/peak_moments.json`
```json
{
  "GX022997.MP4": [
    {"t": 21.5, "motion": 9.2, "audio": 8.7, "score": 8.9},
    {"t": 89.0, "motion": 2.1, "audio": 7.5, "score": 4.8}
  ]
}
```

**Por qué game-changer**: elimina 80% del trabajo manual de revisión de clips. El usuario solo valida/corrige sugerencias.

#### `extract_motion_strip.py` ⭐⭐⭐⭐
**Qué hace**: para cada clip, extrae 8 frames distribuidos + arma una imagen tipo "strip" que muestra evolución temporal del clip.

**Output**: `work/strips/<clip>.jpg` (1 imagen por clip mostrando 8 momentos)

**Por qué útil**: me permite "ver" el contenido del clip en una sola imagen, mucho mejor que sample suelto.

#### `audio_analysis.py` ⭐⭐⭐⭐
**Qué hace**: por cada clip:
- Genera waveform PNG (visualización amplitud vs tiempo)
- Detecta peaks de energía
- Mide LUFS / loudness
- Detecta BPM si hay música audible
- Flags: clipping, audio muy bajo, viento dominante

**Output**: `work/audio_analysis/<clip>.json` + `work/audio_analysis/<clip>_waveform.png`

**Por qué útil**: yo puedo "ver" la forma del audio. Picos = drama / habla emotiva.

### Tier 2 — Polish, esfuerzo medio

#### `identify_speakers.py` ⭐⭐⭐
**Qué hace**:
- face_recognition para detectar y comparar caras entre clips
- pyannote.audio para speaker diarization
- Mapeo: este clip tiene cara A (Yeco) + voz X (Yeco), cara B (Deiby) + voz Y (Deiby)

**Output**: `work/speakers.json` indicando qué clip tiene qué speaker

**Por qué útil**: para pull-quotes saber "esto lo dijo Deiby" → poder atribuir.

#### `validate_render.py` ⭐⭐⭐
**Qué hace**: sobre el .mp4 final renderizado:
- Extrae 1 frame por segundo
- Análisis de orientación (todos OK?)
- Análisis de color consistency (LUT aplicado igual?)
- Análisis de audio levels (-16 LUFS achieved?)
- Detecta drops/glitches/black frames

**Output**: `work/render_validation_report.md`

**Por qué útil**: validación automática vs sample manual.

#### `video_quality_audit.py` ⭐⭐⭐
**Qué hace**: por cada clip raw:
- Mide brightness average (muy oscuro / sobreexpuesto)
- Mide blur metric (out of focus)
- Detecta shake/jitter
- Histograma de colores (extrema saturation)
- Flags clips problemáticos

**Output**: `work/quality_audit.json` con score 0-100 y warnings por clip

**Por qué útil**: identifico clips que necesitan corrección antes del render.

### Tier 3 — Nice to have

#### `composition_score.py` ⭐⭐
**Qué hace**: saliency map → mide regla de tercios, leading lines, balance.
**Útil para**: priorizar clips visualmente fuertes.

#### `music_classifier.py` ⭐⭐
**Qué hace**: por cada track de música, MFCC features → cluster en moods (epic, calm, dramatic, happy).
**Útil para**: asignación automática música→escena.

#### `pacing_visualizer.py` ⭐⭐
**Qué hace**: dado un timeline, genera heatmap visual de cuts/min, duración promedio por sección.
**Útil para**: validar que el pacing es dinámico.

#### `post_publish_metrics.py` ⭐⭐
**Qué hace**: integra con YouTube Data API → trae CTR, retention curve, top moments.
**Útil para**: feedback loop sobre qué funciona.

---

## 🎯 Roadmap priorizado

**Fase A (próximo viaje)**:
1. `auto_detect_peaks.py` — game changer, lo primero
2. `extract_motion_strip.py` — me ayuda a "ver" sin sampling manual
3. `audio_analysis.py` — me ayuda a "escuchar" picos

**Fase B (en 1-2 viajes más)**:
4. `validate_render.py`
5. `video_quality_audit.py`
6. `identify_speakers.py`

**Fase C (long term)**:
7. `music_classifier.py`
8. `composition_score.py`
9. `pacing_visualizer.py`
10. `post_publish_metrics.py`

---

## 🤖 Modelo mental: cómo "veo" un video sin verlo

Sin estos scripts, mi proceso actual:
1. Whisper me da palabras
2. Yo confío en anotaciones del usuario
3. Extracto frames sampleados → "veo" estática

Con estos scripts, mi proceso ideal:
1. **Motion strip por clip** → veo evolución temporal
2. **Audio waveform por clip** → "escucho" forma del audio
3. **Peak moments auto-detected** → me dicen DÓNDE buscar
4. **Speaker identification** → sé quién habla cuándo
5. **Quality audit** → flags lo problemático
6. Whisper transcripts → contenido textual
7. Anotaciones usuario → validación + contexto humano

Combinado, puedo casi "ver" el video sin verlo. La precisión sube de 70% a 95%.

---

## 💡 Más allá de scripts: capabilities futuras

### Modelos AI a integrar (cuando estén disponibles)

#### Para "ver" video real
- **Video LLMs** (Gemini 1.5 Pro Video, GPT-4V Video, Claude Vision Video):
  - Tomar 1-2 min clip y describir lo que pasa
  - Detectar momentos emocionales por contexto visual
- **OpenSora / Sora API**: futuro

#### Para "escuchar"
- **AudioGPT / WavLM**: análisis de audio semántico
- **Whisper con emotion detection** (variantes recientes)
- **Music understanding models**: clasifican mood, género, BPM

#### Para auto-edit completo
- **Runway Gen-3** / similar: ya hace edits automáticos pero genéricos
- **Adobe Firefly Quick Cut** (2026): mejor para narrative structure

### Cuándo migrar a estos
- Si están en API affordable
- Si superan a la combinación de mis scripts actuales
- Si reducen wall-clock de 4 hrs a <1 hr

Actualmente: stack DIY de scripts es **más controlable y reproducible**. Para 2027+ revisitar.

---

## 📊 Auto-evaluación de mi confianza actual

Por cada decisión que tomo en edición, mi confianza %:

| Decisión | Mi confianza | Por qué |
|---|---|---|
| Estructura narrativa global | 90% | Excelente con transcripts |
| Qué clips son importantes | 70% | Dependo de anotaciones usuario |
| Timing exacto de cortes | 60% | No puedo "sentir" el ritmo |
| Selección de música | 75% | Por nombre/mood label |
| Color grade | 85% | LUT aplicado automático |
| Audio mastering | 80% | Estándares aplicados, pero no "escucho" resultado |
| Detección de orientación | 95% | CV + metadata combinado |
| Detección de momentos virales | 50% | Necesito hint del usuario |
| Pull-quotes adecuados | 85% | Cross-ref transcripts es bueno |

**Promedio**: 76%. Con los scripts propuestos: subiría a ~92%.
