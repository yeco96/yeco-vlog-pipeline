# CLAUDE.md — Reglas del proyecto vlog moto @yecoCR

Este archivo se carga automáticamente en cada sesión. Si rompés alguna regla
de acá, vas a romper el pipeline. Lee primero, después actuá.

---

## 🚨 ANTES DE TODO: leer la fuente oficial del proceso

Si la tarea involucra **video** (analizar clips, generar timeline, renderizar,
post-render, anotaciones, scoring), leé estos dos en orden:

1. **👉 [`docs/FLUJO_COMPLETO.md`](docs/FLUJO_COMPLETO.md)** — versión canonical
   resumida (1 página escaneable). Empezá acá para el panorama end-to-end:
   12 fases, pausas humanas, hard-stops, retention gates G1-G7, taxonomía
   editorial, qué es del repo vs decisiones nuevas.

2. **👉 [`docs/COMO_HACER_UN_VIDEO.md`](docs/COMO_HACER_UN_VIDEO.md)** — playbook
   maestro completo. La fuente detallada con comandos, ETAs, decisiones
   creativas, troubleshooting. Cuando necesités profundidad, vení acá.

Si hay conflicto entre ambos, **el playbook manda** (más detallado y
mantenido). FLUJO_COMPLETO es la versión escaneable.

Lo que cubren entre los dos:
- Protocolo de primera interacción (qué leer en qué orden)
- 12 fases del pipeline con scripts + inputs/outputs + ETAs
- Story report editorial (Fase 4) y paper edit (Fase 5)
- Retention gates G1-G7 + audio safety
- 14 roles editoriales (taxonomía nueva)
- Índice de los 60+ scripts en `scripts/manifest.yaml`
- 7 árboles de decisión creativos
- Schema de `status.yaml` con `decisions[]`
- Troubleshooting de errores reales

Las reglas de este `CLAUDE.md` son **restricciones globales** del proyecto;
los playbooks son **cómo se hace el trabajo**. Ambos aplican siempre.

---

## 1. Topología del repo (mapa mental)

```
video/
├── scripts/          ← ÚNICA fuente de scripts compartidos. NO duplicar en otro lado.
├── docs/             ← 19 .md numerados. 00_SETUP → 16_ADRENALINE_SCORING.
├── templates/        ← clip_annotation.yaml, status_skeleton.yaml, timeline_skeleton.json.
├── examples/         ← Anotaciones y build_timeline reales de referencia (montana).
├── reference/        ← LUT, fonts, branding, rnnoise, videos/yeco_ref. SE commitea (chico).
├── music/ sfx/       ← Pixabay royalty-free (gitignored).
├── projects/<viaje>/ ← UN viaje self-contained — único modelo válido:
│   ├── raw/          ← hardlinks a clips originales (cero costo de disco)
│   ├── raw_proxy/    ← proxies 480p (build_proxies.py)
│   ├── work/         ← JSONs (timeline, inventory, gps, geocode) + sub-dirs
│   │   ├── _archive/<fecha>_<desc>/  ← versiones viejas (timelines, scratch)
│   │   └── _tmp/     ← ephemeral, gitignored, borrar libremente
│   ├── output/       ← entregables (mp4, srt, shorts, thumb, desc)
│   ├── scripts/      ← scripts CUSTOM de este viaje (build_timeline, post_render)
│   ├── clip_annotation.yaml
│   ├── README.md
│   └── status.yaml   ← machine-readable: stage, decisions[], pending, outputs
└── .venv/            ← Python 3.12
```

**Regla cero**: cada viaje vive **completo** en `projects/<viaje>/`. Ya **no
existe** scratch raíz compartido (`raw/`, `work/`, `output/` en la raíz están
deprecados — si encontrás scripts que los asumen, migralos al patrón
`PROJECT_DIR / "raw"` con `argparse`). Lo que comparten TODOS los viajes vive
en la raíz: `scripts/`, `docs/`, `templates/`, `reference/`, `music/`, `sfx/`.

---

## 2. Scripts: una sola copia, nunca duplicar

- **`scripts/`** es la **única** fuente. No existe ya `seed/scripts/` ni hardlinks
  entre carpetas (se aplanaron en commits `8c6e25a` y `de2b39a`).
- Antes de crear un script nuevo, leé el índice completo en
  `docs/COMO_HACER_UN_VIDEO.md` § "Índice de scripts" y `scripts/manifest.yaml`.
  Probablemente ya existe.
- **`scripts/legacy/`** = obsoletos. No los uses, no los importes, no los edites.
- **Regla superior**: TODO script nuevo se diseña **genérico desde el día 1**.
  Vive en `scripts/` raíz, toma `--project <slug>` (o `--genre`, `--target`,
  etc.) por argparse, es reusable por cualquier viaje futuro. NO crear scripts
  hardcoded para un proyecto específico ni siquiera "rápido" — duplica trabajo
  en el siguiente viaje (`scripts/legacy/` es la prueba).
- `projects/<viaje>/scripts/` queda como **excepción muy rara**, solo si la
  lógica es literalmente única e irreusable (caso muy poco común). Default
  siempre `scripts/` raíz.

---

## 3. Raw clips: hardlinks, no copias

GoPro raw pesa 25-50 GB por viaje. NO se copian, se **hardlinkean** desde
`raw/` raíz a `projects/<viaje>/raw/`. Mismo inode, cero costo.

```python
import os
os.link(src, dst)   # NO usar mklink desde bash — falla silente en Windows
```

`scripts/self_contain_project.py <viaje>` lo hace en bloque.

**Gotcha hardlink + Edit**: editar un archivo hardlinkeado con la tool `Edit`
o `Write` rompe el inode (tool escribe a temp + rename → nuevo inode). Para
clips de video esto es irrelevante (no se editan), pero si alguna vez
hardlinkeás un script, después del edit re-linkealo.

---

## 4. Render: `render_v3.py` es el único canonical

```bash
python scripts/render_v3.py projects/<viaje>/work/timeline_v3_<viaje>.json
```

- `render_v5.py`, `render_pipeline.py` → **legacy/**. No usar.
- Preview rápido: `--proxy` (usa `raw_proxy/` 480p, skip LUT/grain).
- Loudnorm target: `--target=youtube` (default) o `--target=shorts`.
- Filter complex va por archivo (`filter_complex.txt`) por límite Windows 32K chars.

Pre-requisito: **`build_proxies.py`** preferir LRV nativos GoPro antes de
encodear (commit `e1809dd`).

---

## 5. Pull-quotes: NO robóticos

En pantalla aparecen frases que dijo Yeco. **No** banners de noticiero.

- **Literal del transcript** (`transcripts_v3/` o re-transcribir con large-v3).
  No parafrasear, no inventar.
- **Minúsculas / sentence case** con puntuación viva (`¡!`, `…`, `,`).
- MAYÚSCULAS **solo 1-2 veces** en todo el video (reveal pico).
- Acento tico: "qué chiva", "diay", "mae", "pura vida". Whisper los neutraliza
  — verificar de oído los clips clave.
- Máximo **1 pull-quote cada ~90 s**. Si el paisaje es épico, **silencio** de
  texto, no banner.

Detalle: ver `docs/PREFERENCES.md` y memoria `feedback_pull_quotes.md`.

---

## 6. Defaults del canal (no preguntar)

| Cosa | Valor |
|---|---|
| LUT | `reference/luts/yecoCR_Orange_and_teal.cube` |
| Fonts | Bebas Neue (título), Anton (subtítulo) |
| Color título | Blanco + borde negro |
| Acento | Amarillo `#FFD500` |
| Format | 1080p H264 CRF 23-24, AAC |
| Loudness | -16 LUFS YouTube · -14 Shorts |
| Voiceover | NO (el usuario no graba VO) |
| Estructura narrativa | `C+ Documental Itinerario` (Sinewan / Itchy Boots) |

Full detalle en `docs/PREFERENCES.md`. **Si cambia algo, actualizar ese doc**.

---

## 7. Qué se commitea y qué NO

Ver `.gitignore` para reglas exactas. Resumen:

✅ Commit: scripts, docs, templates, reference (fonts/LUT/branding/rnnoise),
   timeline JSONs por viaje, `clip_annotation.yaml`, `.srt` finales, READMEs,
   `status.yaml`.

❌ Gitignore: `raw/`, `raw_proxy/`, `output/`, `music/`, `sfx/`, transcripts
   masivos, contact sheets, `.venv/`, `__pycache__/`, `node_modules/`,
   `projects/archive/`, secrets.

**Auto-commit por etapa** (regla global del usuario):
- Solo stagear archivos que YO toqué (la conversación es la fuente, no
  `git status -A`).
- `git status` solo para CONFIRMAR que no se cuela nada ajeno.
- Mensaje 1-2 líneas en español, estilo del repo.
- Trailer `Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>`.
- NUNCA `--no-verify`, NUNCA `git push` sin autorización.

---

## 8. Estado de cada viaje: leer `status.yaml`

Cada `projects/<viaje>/status.yaml` dice en qué etapa está, qué falta, último
render. Antes de proponer algo, leelo. Antes de cerrar trabajo, actualizalo.

Schema: ver `templates/status_skeleton.yaml`.

---

## 9. Antes de correr análisis pesado

`whisper_batch.py`, `extract_gps_batch.py`, `analyze_intensity.py` toman
~30-60 min cada uno. Antes de re-correrlos:

1. Revisar si ya existe el output (`work/transcripts/`, `work/gps_track.json`).
2. Si existe, reusar. Si está incompleto, correr solo lo que falta.
3. `scripts/manifest.yaml` declara inputs/outputs — usalo para validar.

---

## 10. Stack y rutas (no buscar cada vez)

- `ffmpeg` / `ffprobe`: bundle `yt-dlp.FFmpeg` (master con libzimg).
- `yt-dlp`: winget `yt-dlp.yt-dlp`.
- Python venv: `.venv/` (Python 3.12, faster-whisper, scenedetect, librosa,
  Pillow, folium).
- Activar venv (bash): `source .venv/Scripts/activate`.
- Helper de env: `source scripts/env.sh` exporta `FFMPEG`, `FFPROBE`, `YTDLP`,
  `RAW_DIR`, `WORK_DIR`, etc.
- Hardware: Intel UHD iGPU. Render CPU x264. **No** asumir CUDA/NVENC.

---

## 11. Cuando te pidan algo

Orden de operaciones para CUALQUIER tarea no trivial:

1. Leer este archivo (ya hecho — es automático).
2. **Si la tarea involucra video**: leer `docs/COMO_HACER_UN_VIDEO.md` (master playbook).
3. Leer `projects/<viaje>/status.yaml` para ver en qué fase está + decisiones previas.
4. Leer `README.md` del viaje activo.
5. Leer `scripts/manifest.yaml` si vas a correr scripts (declara inputs/outputs).
6. Leer `docs/OBJETIVO.md` si vas a tomar decisiones editoriales (norte del canal).
7. Leer `docs/PREFERENCES.md` para defaults técnicos.
8. Confirmar el plan con el usuario antes de cambios destructivos (borrar
   `work/`, re-render full, mover archivos entre proyectos).
9. Ejecutar, **actualizar `status.yaml`** con la decisión tomada (date, phase,
   decision, rationale, made_by), commitear por etapa.

---

**Más contexto**:
- 🔴 `docs/COMO_HACER_UN_VIDEO.md` — master playbook (entry point para video)
- 🔴 `docs/OBJETIVO.md` — norte editorial absoluto del canal
- 🟡 `README.md` — overview público del repo
- 🟡 `docs/TROUBLESHOOTING.md` — errores conocidos + fix
- ⚪ Resto de docs/ — referencias profundas (indexadas en COMO_HACER_UN_VIDEO §"Índice de docs")
