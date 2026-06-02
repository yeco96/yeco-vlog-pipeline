# AGENTS.md — Reglas para cualquier agente AI

Este archivo es la **fuente canónica portable** de las reglas del proyecto.
Lo cargan automáticamente Cursor, Aider, Codex CLI, Cline, GitHub Copilot CLI
y otros harnesses que siguen la convención [AGENTS.md](https://agentsmd.org/).
Claude Code lee `CLAUDE.md`, que delega a este archivo.

Si rompés alguna regla de acá, vas a romper el pipeline. Leé primero, después
actuá.

---

## 0. Repo en una línea

Pipeline de producción de vlogs moto para el canal [@yecoCR](https://www.youtube.com/@yecoCR)
— convierte clips GoPro crudos en vlogs YouTube de 22-30 min + Shorts +
thumbnail + SRT + descripción, con scoring multi-dimensional (adrenaline +
cinematic + story), auto-generación de timeline desde anotación YAML, y
validación de pacing.

---

## 1. ANTES DE TODO: leer la fuente oficial del proceso

Si la tarea involucra **video** (analizar clips, generar timeline, renderizar,
post-render, anotaciones, scoring), leé estos dos en orden:

1. **👉 [`docs/FLUJO_COMPLETO.md`](docs/FLUJO_COMPLETO.md)** — versión canonical
   resumida (1 página escaneable). Panorama end-to-end: 12 fases, pausas
   humanas, hard-stops, retention gates G1-G7, taxonomía editorial.

2. **👉 [`docs/COMO_HACER_UN_VIDEO.md`](docs/COMO_HACER_UN_VIDEO.md)** — playbook
   maestro completo. Fuente detallada con comandos, ETAs, decisiones creativas,
   troubleshooting. Cuando necesités profundidad, vení acá.

Si hay conflicto entre ambos, **el playbook manda** (más detallado y mantenido).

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

Las reglas de este `AGENTS.md` son **restricciones globales** del proyecto;
los playbooks son **cómo se hace el trabajo**. Ambos aplican siempre.

---

## 2. Topología del repo (mapa mental)

```
video/
├── scripts/          ← ÚNICA fuente de scripts compartidos. NO duplicar en otro lado.
├── docs/             ← Documentación. COMO_HACER_UN_VIDEO + FLUJO_COMPLETO + OBJETIVO + PREFERENCES + DECISIONES_CANAL.
├── templates/        ← clip_annotation.yaml, status_skeleton.yaml, timeline_skeleton.json.
├── examples/         ← Anotaciones y build_timeline reales de referencia.
├── reference/        ← LUT, fonts, branding, rnnoise, videos/yeco_ref. SE commitea (chico).
├── music/ sfx/       ← Pixabay royalty-free (gitignored).
├── projects/<viaje>/ ← UN viaje self-contained — único modelo válido:
│   ├── raw/          ← hardlinks a clips originales (cero costo de disco)
│   ├── raw_proxy/    ← proxies 480p (build_proxies.py)
│   ├── work/         ← JSONs (timeline, inventory, gps, geocode) + sub-dirs
│   │   ├── _archive/<fecha>_<desc>/  ← versiones viejas (timelines, scratch)
│   │   └── _tmp/     ← ephemeral, gitignored, borrar libremente
│   ├── output/       ← entregables (mp4, srt, shorts, thumb, desc)
│   ├── scripts/      ← scripts CUSTOM de este viaje (excepción rara)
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

**Docs raíz NUNCA mencionan nombres reales de viajes** — siempre `<viaje>` como
placeholder. Los nombres reales viven solo dentro de `projects/<viaje>/` y en
`docs/postmortems/`.

---

## 3. Scripts: una sola copia, nunca duplicar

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
  lógica es literalmente única e irreusable. Default siempre `scripts/` raíz.

---

## 4. Raw clips: hardlinks, no copias

GoPro raw pesa 25-50 GB por viaje. NO se copian, se **hardlinkean** desde
`raw/` raíz a `projects/<viaje>/raw/`. Mismo inode, cero costo.

```python
import os
os.link(src, dst)   # NO usar mklink desde bash — falla silente en Windows
```

`scripts/self_contain_project.py <viaje>` lo hace en bloque.

**Gotcha hardlink + reescritura**: editar un archivo hardlinkeado con una
herramienta que escribe a temp + rename (Edit/Write de Claude Code, write_file
de Cursor, etc.) **rompe el inode** y desvincula la copia. Para clips de video
es irrelevante (no se editan), pero si alguna vez hardlinkeás un script,
después del edit re-linkealo.

**GoPro chapters** (`GX02NNNN`, `GX03NNNN`): cuando GoPro corta archivo por
límite de 4GB, el chapter 2 se llama `GX02XXXX.MP4` donde `XXXX` es el ID
compartido con `GX01XXXX.MP4`. Tratalos como **continuación natural** del mismo
evento, no como clips independientes. Indicador de momento importante (el
usuario dejó cámara grabando). Anotar como `chapter 2 de GX01NNNN` en
`clip_annotation.yaml`. Detalle en `docs/DECISIONES_CANAL.md`.

---

## 5. Render: `render_v3.py` es el único canonical

```bash
python scripts/render_v3.py projects/<viaje>/work/timeline_v3_<viaje>.json
```

- `render_v5.py`, `render_pipeline.py` → **legacy/**. No usar.
- Preview rápido: `--proxy` (usa `raw_proxy/` 480p, skip LUT/grain).
- Loudnorm target: `--target=youtube` (default) o `--target=shorts`.
- Filter complex va por archivo (`filter_complex.txt`) por límite Windows 32K chars.

Pre-requisito: **`build_proxies.py`** preferir LRV nativos GoPro antes de
encodear (commit `e1809dd`).

**Validar proxy antes de render final**: después de `--proxy` exitoso, extraer
~6-8 keyframes en boundaries de chapter + mid-block, montarlos en mosaico
vstack/hstack, y verificar visualmente que no hay cámara al suelo, rotaciones
accidentales, ni "subzonas" inesperadas dentro de clips largos. Render final
consume ~25-40 min de CPU; un mosaico de 30 segundos ahorra eso. Detalle en
`docs/DECISIONES_CANAL.md`.

---

## 6. Pull-quotes: NO robóticos

En pantalla aparecen frases que dijo Yeco. **No** banners de noticiero.

- **Literal del transcript** (`transcripts_v3/` o re-transcribir con large-v3).
  No parafrasear, no inventar.
- **Minúsculas / sentence case** con puntuación viva (`¡!`, `…`, `,`).
- MAYÚSCULAS **solo 1-2 veces** en todo el video (reveal pico).
- Acento tico: "qué chiva", "diay", "mae", "pura vida". Whisper los neutraliza
  — verificar de oído los clips clave.
- Máximo **1 pull-quote cada ~90 s**. Si el paisaje es épico, **silencio** de
  texto, no banner.

Detalle: `docs/PULL_QUOTES_GUIDE.md` y `docs/PREFERENCES.md`.

---

## 7. Defaults del canal (no preguntar)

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

## 8. Qué se commitea y qué NO

Ver `.gitignore` para reglas exactas. Resumen:

✅ Commit: scripts, docs, templates, reference (fonts/LUT/branding/rnnoise),
   timeline JSONs por viaje, `clip_annotation.yaml`, `.srt` finales, READMEs,
   `status.yaml`.

❌ Gitignore: `raw/`, `raw_proxy/`, `output/`, `music/`, `sfx/`, transcripts
   masivos, contact sheets, `.venv/`, `__pycache__/`, `node_modules/`,
   `projects/archive/`, secrets.

**Auto-commit por etapa** (regla del proyecto):
- Solo stagear archivos que el agente **tocó en la sesión actual** (la
  conversación es la fuente de verdad, no `git status -A`).
- `git status` solo para CONFIRMAR que no se cuela nada ajeno (settings
  locales, version.json bumps ajenos, .sql sueltos, .zip, builds, credenciales).
- **NUNCA `git add .`** ni `git add -A` literales. Stagear file-by-file.
- Mensaje 1-2 líneas en español, estilo del repo (`git log --oneline -5` para
  ver el estilo). Enfocar en el "qué/porqué", no en el "cómo".
- NUNCA `--no-verify`, NUNCA `--no-gpg-sign`, NUNCA amendar commits publicados.
- NUNCA `git push` sin autorización explícita del usuario.
- Si el pre-commit hook falla, arreglar la causa y crear un commit NUEVO (no
  amendar).
- Trailer del commit identifica al agente (ejemplos):
  - Claude Code: `Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>`
  - Cursor: `Co-Authored-By: Cursor <noreply@cursor.sh>`
  - Aider: `Co-Authored-By: Aider <noreply@aider.chat>`
  - Otro harness: usar el identificador del modelo/tool.

**Cuándo NO auto-commitear**:
- Código incompleto / mid-refactor / typecheck rojo.
- Si el usuario dice "no commits por ahora".
- Merge conflicts sin resolver.
- Si el repo está en medio de un rebase / cherry-pick.

---

## 9. Estado de cada viaje: leer `status.yaml`

Cada `projects/<viaje>/status.yaml` dice en qué etapa está, qué falta, último
render. Antes de proponer algo, leelo. Antes de cerrar trabajo, actualizalo.

Schema: ver `templates/status_skeleton.yaml`.

---

## 10. Antes de correr análisis pesado

`whisper_batch.py`, `extract_gps_batch.py`, `analyze_intensity.py` toman
~30-60 min cada uno. Antes de re-correrlos:

1. Revisar si ya existe el output (`work/transcripts/`, `work/gps_track.json`).
2. Si existe, reusar. Si está incompleto, correr solo lo que falta.
3. `scripts/manifest.yaml` declara inputs/outputs — usalo para validar.

---

## 11. Stack y rutas (no buscar cada vez)

- `ffmpeg` / `ffprobe`: bundle `yt-dlp.FFmpeg` (master con libzimg).
- `yt-dlp`: winget `yt-dlp.yt-dlp`.
- Python venv: `.venv/` (Python 3.12, faster-whisper, scenedetect, librosa,
  Pillow, folium).
- Activar venv (bash): `source .venv/Scripts/activate`.
- Helper de env: `source scripts/env.sh` exporta `FFMPEG`, `FFPROBE`, `YTDLP`,
  `RAW_DIR`, `WORK_DIR`, etc.
- Hardware: Intel UHD iGPU. Render CPU x264. **No** asumir CUDA/NVENC.
- Plataforma: Windows 11. Bash shell vía Git Bash o WSL. Paths Unix-style
  (`/c/Users/...`), no `C:\`.

---

## 12. Reglas no-negociables (resumen)

- **NUNCA `git push`** sin autorización explícita del usuario.
- **NUNCA `--no-verify`** ni `--no-gpg-sign`.
- **NUNCA `git add .`** ni `git add -A` literales — stagear file-by-file lo que se tocó.
- **NUNCA destruir** `raw/`, `output/`, `work/` sin confirmar.
- **NUNCA renderizar** sin verificar `df -h /c` ≥ 5GB (causa ENOSPC = crash raro).
- **NUNCA proponer** un climax sin validar contra `score_adrenaline` o sin que el usuario lo marque.
- **NUNCA inventar pull-quotes** — siempre del transcript literal.
- **NUNCA cambiar** defaults del canal (LUT, fonts, audio targets) sin documentar `overrides[]` en `status.yaml`.
- **NUNCA aplicar** `rotate180=true` basándose solo en `orientation_final.json` — validar visualmente primero (default seguro = `false`). Detalle en `docs/DECISIONES_CANAL.md`.

---

## 13. Cuando te pidan algo (orden de operaciones)

1. Leer este archivo (ya hecho — es automático si tu harness soporta AGENTS.md).
2. **Si la tarea involucra video**: leer `docs/COMO_HACER_UN_VIDEO.md` (master playbook).
3. Leer `projects/<viaje>/status.yaml` para ver en qué fase está + decisiones previas.
4. Leer `README.md` del viaje activo.
5. Leer `scripts/manifest.yaml` si vas a correr scripts (declara inputs/outputs).
6. Leer `docs/OBJETIVO.md` si vas a tomar decisiones editoriales (norte del canal).
7. Leer `docs/PREFERENCES.md` para defaults técnicos.
8. Leer `docs/DECISIONES_CANAL.md` para gotchas validados (orientation, duplicación de diálogo, validación de proxy).
9. Confirmar el plan con el usuario antes de cambios destructivos (borrar
   `work/`, re-render full, mover archivos entre proyectos, subir a YouTube).
10. Ejecutar, **actualizar `status.yaml`** con la decisión tomada (date, phase,
    decision, rationale, made_by), commitear por etapa.

---

## 14. Cuando dudes

Pregunta al usuario en lugar de inventar. Especialmente:
- ¿Es serie o single vlog? (afecta duración + cortes)
- ¿Marcar este clip como climax? (decisión narrativa)
- ¿Liberar disco / borrar `work/_old_root_scratch/`? (acción potencialmente destructiva)
- ¿Subir a YouTube? (acción irreversible visible al público)

---

## 15. Límites conocidos (no inventar fix, documentar y escalar)

- Sin GPU NVIDIA — render CPU x264 (~25-40 min full 1080p).
- ffmpeg crashea con muchos arnndn instances → auto-disable RNNoise cuando >3 clips con audio (ya implementado).
- Whisper medium colapsa clips >7 min → re-correr `whisper_retranscribe_largev3.py --clip=X` para los críticos.
- Sin acceso a YouTube Analytics — no se puede cerrar feedback loop de retention.

---

**Más contexto**:
- 🔴 `docs/COMO_HACER_UN_VIDEO.md` — master playbook (entry point para video)
- 🔴 `docs/OBJETIVO.md` — norte editorial absoluto del canal
- 🔴 `docs/DECISIONES_CANAL.md` — gotchas operativos validados en producción
- 🟡 `README.md` — overview público del repo
- 🟡 `docs/TROUBLESHOOTING.md` — errores conocidos + fix
- ⚪ Resto de `docs/` — referencias profundas (indexadas en COMO_HACER_UN_VIDEO §"Índice de docs")

---

**Última actualización**: 2026-06-02. Si cambia el playbook, actualizar acá también.
