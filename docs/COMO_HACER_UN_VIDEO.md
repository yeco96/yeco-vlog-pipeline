# Cómo hacer un video desde cero — playbook @yecoCR

Guía paso a paso para producir un vlog del canal desde clips GoPro crudos hasta MP4 listo para subir a YouTube. Basado en lo aprendido produciendo "De La Montaña al Pacífico" (montana, mayo 2026) y validado en providencia_v3, quepos_2025-06-22.

**Audiencia**: vos mismo (Yeco) o Claude futuro. Cada paso tiene comando exacto, ETA, outputs y gotchas.

**Convención de paths**: todos los comandos asumen que estás parado en `C:\Users\Usuario\Videos\video\`. Cada proyecto vive en `projects/<viaje>/` y es self-contained.

---

## Pre-requisitos (una sola vez)

- Windows 11 + Python 3.12 + venv en `.venv/`
- ffmpeg (winget bundle `yt-dlp.FFmpeg`)
- yt-dlp para música Pixabay
- **20+ GB libres en C:** para renders + intermedios. Esto es CRÍTICO — un render del auto-timeline necesita ~3-5 GB de espacio temporal y outputs finales.

Verificar:
```bash
df -h /c   # debe mostrar ≥20G disponible
.venv/Scripts/python.exe -c "import faster_whisper, cv2, librosa, folium, PIL; print('OK deps')"
```

---

## Fase 0 — Bootstrap del proyecto (1 min)

```bash
python scripts/new_project.py "<nombre_viaje>"
```

Crea `projects/<viaje>/` con `raw/ raw_proxy/ work/ output/ scripts/`.

**Decisiones a tomar ANTES**:
- Nombre del viaje (corto, lowercase, sin espacios): `providencia_v3`, `quepos_2025-06-22`, `pueblos_costa_2026`
- ¿Es **single-vlog** o **serie**? Per `docs/OBJETIVO.md`: serie solo si hay 2+ días genuinamente distintos. Default = single 25 min.

---

## Fase 1 — Material crudo a `raw/` (5-15 min)

Copiar o hardlinkear los clips GoPro a `projects/<viaje>/raw/`. Si vienen de tarjeta SD, copiar el conjunto completo (.MP4 + .LRV + .THM):

```bash
# Manual (más control)
cp -r /path/to/sd/DCIM/100GOPRO/* projects/<viaje>/raw/

# O hardlink si los originales están en otro folder del mismo disco
python -c "import os; from pathlib import Path; src=Path('/path/to/originales'); dst=Path('projects/<viaje>/raw'); [os.link(str(s), str(dst/s.name)) for s in src.iterdir() if s.suffix in ('.MP4','.LRV')]"
```

**Outputs esperados**:
- `projects/<viaje>/raw/GX*.MP4` (los clips principales)
- `projects/<viaje>/raw/GL*.LRV` (proxies nativos GoPro Hero 7+, opcional pero recomendado — acelera análisis 5x)

**Gotcha**: si NO tenés LRV (Hero más viejo o se borraron), Fase 2 los genera con ffmpeg (~10-20s por clip).

---

## Fase 2 — Proxies 480p (1-25 min)

```bash
python scripts/build_proxies.py --dir=projects/<viaje>/raw
```

Genera `projects/<viaje>/raw_proxy/<clip>.MP4`. Si hay LRV nativos → hardlink instantáneo. Si no → encode 480p CRF 30 ultrafast.

**ETA**: <1s si todos LRV nativos; ~15s/clip si encode.

**Por qué importa**: el render `--proxy` usa estos para preview rápido (5x menos disco).

---

## Fase 3 — Análisis automático (45-90 min CPU, **sin atención humana**)

Orden importa — algunos dependen de outputs anteriores. Lanzar en secuencia (o el orchestrator):

```bash
PROJ=projects/<viaje>

# 3a. Inventory: specs de cada clip (ffprobe, ~3 min)
python scripts/inventory.py $PROJ

# 3b. Rotación metadata (~3 min)
python scripts/detect_rotation.py $PROJ

# 3c. Rotación CV (heurística brillo cielo/suelo, ~10 min)
python scripts/detect_orientation_cv.py $PROJ

# 3d. Combinar rotación final (~5 seg)  ⚠️ CRÍTICO
python scripts/orientation_combine.py $PROJ
# Output: orientation_final.json con final_flip por clip

# 3e. GPS extraction (gopro-overlay, ~10 min)
python scripts/extract_gps_batch.py $PROJ

# 3f. Geocoding inverso (~2 min, rate-limit Nominatim 1/seg)
python scripts/geocode_route.py $PROJ

# 3g. Mapa interactivo HTML (~30 seg)
python scripts/build_route_map.py $PROJ

# 3h. Whisper transcripción medium (~40 min CPU)
python scripts/whisper_batch.py $PROJ

# 3i. Re-transcribir clips críticos con large-v3 (opcional, ~30 min)
python scripts/whisper_retranscribe_largev3.py $PROJ --clip=GX012989.MP4 --clip=GX022997.MP4

# 3j. Scoring intensity (visual + audio loud por clip, ~15 min)
python scripts/analyze_intensity.py $PROJ

# 3k. Scoring multi-dimensional
python scripts/score_adrenaline.py $PROJ
python scripts/score_cinematic.py $PROJ
python scripts/score_story.py $PROJ

# 3l. Beats de música (~30 seg)
python scripts/analyze_music_beats.py
```

**Outputs en `projects/<viaje>/work/`**:
- `inventory.json` — specs por clip
- `rotation.json`, `orientation_cv.json`, **`orientation_final.json`** ← este se USA en el render
- `gpx/` (1 .gpx por clip) + `gps_track.json` + `geocode.json` + `route_map.html`
- `transcripts/` (1 .json por clip) + `transcripts_master.json`
- `transcripts_v3/` (large-v3 para clips críticos)
- `intensity/` (1 .json por clip) + `intensity_master.json`
- `adrenaline.json`, `cinematic.json`, `story.json` + `*_score_top.md` (legibles)

**Gotchas reales encontrados**:

1. ⚠️ **Si NO corrés `orientation_combine.py`**: `clip_annotation_to_timeline.py` no encuentra `orientation_final.json` → render saldrá con clips de cabeza. Pasó en providencia overnight. Verificar:
   ```bash
   ls projects/<viaje>/work/orientation_final.json   # debe existir antes del timeline
   ```

2. ⚠️ Whisper medium **colapsa clips >7 min** en un solo segmento. Identificar y re-correr con large-v3 (paso 3i).

3. ⚠️ `gopro-overlay` falla en algunos clips sin GPS metadata. No es crítico — el clip queda sin GPS pero el render sigue.

---

## Fase 4 — Anotación humana clip-por-clip (15-30 min, **vos**)

```bash
cp templates/clip_annotation.yaml projects/<viaje>/clip_annotation.yaml
# Editar con tu info
```

**Mínimo viable** (lo que el auto-script realmente USA):

```yaml
meta:
  viaje: "Vamos al Cielo"   # ← afecta nombre del output (vlog_v3_vamos_al_cielo.mp4)
  ruta: "Copey → Providencia → Cerro de la Muerte"
  fecha_inicio: "2025-07-03"

clips:
  GX012989:
    contenido: "Cruce de puente offroad + ambas motos hablan"
    importancia: "critica"      # alta/media/baja/critica
    timestamps_clave:           # rangos específicos del clip
      - { in: "0:30", out: "0:40", tag: "cruza_puente" }
      - { in: "3:10", out: "3:50", tag: "paran_a_hablar" }

  GX022997:
    contenido: "LA CAÍDA"
    importancia: "critica"

  GX033020:
    contenido: "Vuelta carretera asfalto"
    excluir:
      - { desde: "0:00", hasta: "4:20", razon: "fragmento aburrido" }

climax:
  clip: "GX022997"
  timestamp: "0:19"
  descripcion: "La caída"
  usar_en_cold_open: true     # toma 5s del clímax para cold open

privacidad:
  no_mostrar_clips: ["GX013010"]   # no incluir en render
```

**Por qué importa cada campo**:
- `importancia: critica` → marca `act: climax` o `key_moment` en timeline (afecta el chequeo de payoff_position)
- `timestamps_clave` → el auto-script genera UNA entry por timestamp en lugar de tomar el clip entero
- `excluir` → respeta exclusiones (skip rangos)
- `climax.clip` → usado para cold open (5s alrededor del timestamp)
- `privacidad.no_mostrar_clips` → completamente skipeado

**Ejemplo completo de calidad**: `examples/annotation_example_los_santos_quepos.yaml` (montana real).

---

## Fase 5 — Generar timeline (5 min auto + 30-60 min refinamiento humano)

```bash
python scripts/clip_annotation_to_timeline.py projects/<viaje> \
  --output=projects/<viaje>/work/timeline_v3_auto.json \
  --max-clips=35
```

**Qué hace**:
- Parsea YAML
- Aplica rotación de `orientation_final.json`
- Cross-references transcripts → sugiere pull_quotes
- Si hay scores → ventana 25-30s alrededor del pico de score por clip
- Marca `act: climax` si matchea YAML.climax.clip O si es top adrenaline (auto-sugiere)
- Marca `act: key_moment` para clips multi-dim (top en >=2 dimensiones)
- Distribuye 8 chapters auto

**Output**: `projects/<viaje>/work/timeline_v3_auto.json` con cada entry marcada `_auto_generated: true`.

**Refinamiento humano** (lo que vos hacés):
- Abrir el JSON y revisar in/out (especialmente clips sin timestamps_clave — el auto pone middle 60s)
- Confirmar/cambiar climax sugerido
- Agregar/reordenar chapters según narrativa real
- Agregar `pull_quote`, `title`, `timestamp`, `stats` overlays manuales
- Definir `music_schedule` si querés volumen variable por segmento

**Alternativa**: si querés extender un timeline EXISTENTE con clips top-score:
```bash
python scripts/propose_timeline_extension.py projects/<viaje> --target=25
# Output: timeline_v3_proposed_25min.json + .md report
```

---

## Fase 6 — Validar pacing (10 seg)

```bash
python scripts/validate_pacing.py projects/<viaje>/work/timeline_v3.json
```

**4 chequeos creativos auto**:
1. **Gaps base**: warn si hay >12s sin pattern interrupt (cut, overlay, music change, SFX)
2. **Dialogue density**: warn si <20% (mudo) o >85% (saturado). Target 30-70%.
3. **Road repetition**: warn si 3+ clips consecutivos con GPS speed similar + sin overlays
4. **Overlay overload**: warn si >5 overlays en ventana de 30s
5. **Payoff position**: el clip `act:climax` debe caer entre 55-85% del video (no muy temprano)

**Cómo arreglar warnings comunes**:
- Gap grande → agregar `pull_quote`, SFX o `stats` overlay en el medio
- Dialogue saturado → `music_schedule` con volume drop, o agregar paisaje sin voz
- Road repetition → insertar cultural moment / cambio de música
- Payoff muy temprano → re-ordenar clips o extender pre-climax

---

## Fase 7 — Preview con proxies (3-7 min CPU)

```bash
python scripts/render_v3.py projects/<viaje>/work/timeline_v3.json --proxy
```

Lee de `raw_proxy/`, skip LUT/grain, output `..._proxy.mp4` en `projects/<viaje>/output/`.

**Iterá hasta que el ritmo se sienta bien**. Editar timeline → re-correr proxy. Cada iteración cuesta 3-7 min.

**Gotcha real (overnight 2026-05-28)**:
- ⚠️ Si el render crashea con exit code `4294967268` o `4294967274` → **revisar disco libre primero** (`df -h /c`). ENOSPC se reporta como exit raro. Necesitás ≥3GB libres para proxy, ≥5GB para full.
- ⚠️ Si timeline tiene >40 clips → `--no-rnnoise` puede ayudar (auto-disable activa por default cuando >3 clips con audio).

---

## Fase 8 — Render full (25-40 min CPU)

```bash
python scripts/render_v3.py projects/<viaje>/work/timeline_v3.json --target=youtube
# o --target=shorts (LUFS -14 TP-1) para video vertical
```

Output: `projects/<viaje>/output/vlog_v3_<nombre>.mp4` (~1.5-2 GB para 12-25 min en 1080p H264 CRF 23).

Incluye:
- LUT yecoCR teal-orange
- Film grain temporal
- Primary correction antes del LUT
- Audio mastering: RNNoise (si <4 clips) o highpass+lowpass+afftdn (>=4 clips) + comp + sidechain duck + loudnorm I=-14 (YouTube standard 2024)
- Music crossfade entre tracks
- Chapters embedded (segunda pasada)

---

## Fase 9 — Post-render (10-20 min, mayormente automático)

```bash
# Cada uno es separado, pueden correr en paralelo
python scripts/generate_srt.py projects/<viaje>/work/timeline_v3.json   # subtítulos español
python scripts/generate_thumbnail_variants.py projects/<viaje>          # 5 variantes con LUT
python scripts/generate_final_thumbnail.py projects/<viaje>             # elegir + branding
python scripts/auto_reframe_shorts.py projects/<viaje>/output/vlog_v3_*.mp4  # vertical 9:16
python scripts/generate_youtube_description.py projects/<viaje>         # capítulos + hashtags
```

**Entregables finales en `projects/<viaje>/output/`**:
- `vlog_v3_<nombre>.mp4` (long-form 22-30 min recommended per OBJETIVO)
- `vlog_v3_<nombre>.srt` (subtítulos español)
- `vlog_v3_<nombre>_SHORTS.mp4` (vertical 9:16, 60-90s)
- `thumbnail_<nombre>.jpg` (1920×1080)
- `vlog_v3_<nombre>_description.txt` (chapters mm:ss + hashtags + atribuciones)

---

## Fase 10 — Validación previa upload (5 min, **vos**)

Antes de subir a YouTube:

1. **Watchear el video completo** una vez. Sí, todo. ¿Te aburre algún segmento? Re-iterar.
2. **Mirar el thumbnail al 25% del tamaño**. ¿Se entiende? Si no, regenerar.
3. **Leer la descripción YouTube**. ¿Capítulos están bien nombrados? Editar manual.
4. **Hook check**: primeros 15s deben tener frase/visual/acción fuerte. Si no, sumar pull_quote o adelantar climax light.
5. **Título**: per OBJETIVO — micro-conflicto ("me caí", "no logramos"), sin pipes excesivos, sin MAYÚSCULAS más de 1-2 palabras pico, sin tag `yecoCR` al final.

---

## Troubleshooting común

| Síntoma | Causa probable | Fix |
|---|---|---|
| Clips de cabeza en render | `orientation_final.json` no existe | Correr `orientation_combine.py` antes del timeline |
| Render crashea con exit 4294967268 | Disco lleno (ENOSPC) | `df -h /c`, liberar 5-10GB |
| Render crashea con exit 4294967274 | ffmpeg memory con muchos arnndn instances | `--no-rnnoise` o reducir clips |
| Whisper colapsa clip largo en un segmento | Modelo medium falla >7min clips | Re-correr con `whisper_retranscribe_largev3.py --clip=X` |
| `gopro-to-gpx` falla en un clip | Clip sin GPS metadata (GoPro estaba indoor o batería baja) | Skip — no es crítico |
| Pull-quote en pantalla se ve cortada | Texto >40 chars no entra en el ancho | Acortar en timeline manualmente |
| Snap_timeline_to_beats no snappea nada | `music_schedule` mal mapeado o sin beats cache | Correr `analyze_music_beats.py` primero |
| `validate_pacing` reporta payoff muy temprano | Climax cae en <55% del video | Re-ordenar clips o agregar contenido pre-climax |
| Render `--proxy` da clips negros | LRV sin audio combinado con arnndn | Activar `--no-rnnoise` |

---

## Decisiones del canal (no inventar — leer)

| Documento | Para qué |
|---|---|
| `docs/OBJETIVO.md` | Norte editorial: 22-30 min, micro-conflictos, slang tica, audiencia |
| `docs/02_PREFERENCES.md` | Defaults técnicos: LUT, fonts, music style, audio targets |
| `docs/05_TIER_SYSTEM.md` | 18 mejoras agrupadas por esfuerzo/impacto |
| `docs/10_REFERENCE_CREATORS.md` | Sinewan, Itchy Boots, FortNine — qué imitar / qué NO |
| `docs/15_MULTI_PROJECT.md` | Workflow de hardlinks raw multi-viaje |

---

## Tiempos típicos en hardware del proyecto (Intel UHD + 16GB)

| Fase | Tiempo |
|---|---|
| Bootstrap + raw → projects/ | 5-15 min (depende tamaño SD) |
| Build proxies (con LRV) | <1 seg |
| Build proxies (sin LRV) | 5-15 min |
| Análisis automático completo | 45-90 min CPU |
| Anotación humana | 15-30 min tuyos |
| Auto-timeline generation | 5 seg |
| Refinamiento timeline humano | 30-60 min tuyos |
| Validate pacing | 10 seg |
| Render preview proxy | 3-7 min CPU |
| Render full 1080p | 25-40 min CPU |
| Post-render (SRT + thumbs + Shorts + descripción) | 10-20 min CPU |
| Validación humana previa upload | 5-15 min tuyos |
| **TOTAL wall-clock** | **3-5 hrs** |
| **TOTAL atención humana** | **1.5-2 hrs** |

---

## Checklist antes de subir a YouTube

- [ ] `vlog_v3_<nombre>.mp4` watchado completo, sin clips cabeza, sin gaps muertos
- [ ] `vlog_v3_<nombre>.srt` revisado (Whisper a veces inventa frases)
- [ ] `thumbnail_<nombre>.jpg` legible al 25% tamaño
- [ ] Título con micro-conflicto, sin pipes excesivos
- [ ] Descripción con chapters mm:ss correctos
- [ ] Hashtags relevantes (#motoaventura #costarica #puravida + tipo terreno)
- [ ] Shorts vertical generado y watchado
- [ ] `status.yaml` del proyecto actualizado a `stage: published`

---

## Apéndice: archivos clave del proyecto al cierre

```
projects/<viaje>/
├── clip_annotation.yaml         # anotación humana (input)
├── README.md                    # qué es este proyecto
├── NEXT_STEPS.md                # qué falta
├── status.yaml                  # estado por stage
├── raw/                         # clips originales (gitignored)
├── raw_proxy/                   # LRV proxies (gitignored)
├── work/                        # análisis intermedio
│   ├── inventory.json
│   ├── orientation_final.json   ← CRÍTICO para render
│   ├── gps_track.json + gpx/
│   ├── geocode.json + route_map.html
│   ├── transcripts/ + transcripts_v3/
│   ├── intensity/ + intensity_master.json
│   ├── adrenaline.json + cinematic.json + story.json
│   ├── *_score_top.md           # tops legibles
│   ├── EDITORIAL_REVIEW.md      # cross-reference editorial
│   ├── TIMELINES_COMPARISON.md  # si comparaste timelines
│   ├── timeline_v3.json         # cut definitivo (human curated)
│   └── timeline_v3_auto.json    # primer draft auto (opcional)
└── output/                      # entregables (gitignored)
    ├── vlog_v3_<nombre>.mp4
    ├── *.srt
    ├── *_SHORTS.mp4
    ├── thumbnail_*.jpg
    └── *_description.txt
```

---

_Doc generado 2026-05-28 basado en aprendizajes de montana, providencia_v3, quepos_2025-06-22. Si algo cambia en el pipeline, actualizar este doc primero (es la fuente de verdad operativa)._
