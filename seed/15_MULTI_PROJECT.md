# 15 · Multi-proyecto con hardlinks

El seed asume single-project (raw/, work/, output/ al root). Para trabajar **varios viajes** sin duplicar 25-50 GB cada uno, usar **hardlinks**.

## Estructura

```
C:\Users\Usuario\Videos\video\
├── raw/                          ← hardlinks del proyecto ACTIVO (los scripts seed leen aqui)
│   └── (subcarpetas con originals: providencia/, quepos/, etc.)
├── work/                         ← análisis pesado COMPARTIDO (transcripts, gpx, rotation, inventory)
├── output/                       ← buffer de render del proyecto activo (vaciar entre proyectos)
└── projects/
    ├── <viaje>/
    │   ├── raw/                  ← hardlinks SOLO de los clips de este viaje
    │   ├── work/                 ← subset clip-specifico de root work/ + timeline/scoring/sheets
    │   ├── output/               ← entregables finales del viaje
    │   ├── scripts/              ← scripts custom del viaje
    │   └── README.md             ← instrucciones re-edicion
```

## Crear hardlinks (Python, no `mklink /H` que tiene bugs en Git Bash)

```python
import os
from pathlib import Path
src_dir = Path('raw/providencia')
dst_dir = Path('raw')  # o projects/<viaje>/raw
for src in src_dir.glob('*.MP4'):
    dst = dst_dir / src.name
    if not dst.exists():
        os.link(str(src), str(dst))   # hardlink, costo cero
```

**No usar `subprocess.run(['cmd', '/c', 'mklink', '/H', ...])` desde bash**: el quoting de cmd con variables bash falla silencioso para muchos archivos.

## Workflow recomendado

1. **Capturar nuevos clips** en `raw/<viaje>/` (subcarpeta).
2. **Hardlinkear al root** `raw/` para que los scripts del seed los vean.
3. **Correr análisis pesado** (`orchestrator.py --stage analysis`) — los outputs van a root `work/`.
4. **Crear `projects/<viaje>/`** con sub-raw + sub-work + sub-output + sub-scripts.
5. **Hardlinkear clips también a `projects/<viaje>/raw/`** (incluye LRV proxies si los hay).
6. **Build timeline custom** en `projects/<viaje>/scripts/build_timeline_<viaje>.py` → `projects/<viaje>/work/timeline_v3_<viaje>.json`.
7. **Render**: `render_v3.py projects/<viaje>/work/timeline_v3_<viaje>.json` (sale a root `output/`).
8. **Post-render**: SRT + thumbnail + Shorts + description (scripts en `projects/<viaje>/scripts/`).
9. **Mover root output/** → `projects/<viaje>/output/`.
10. **Copiar artefactos clip-specific** de root work/ → `projects/<viaje>/work/` (inventory, rotation, gps, geocode subset + transcripts y gpx por clip).

## Snippet self-contain (ejecutar después de cada vlog terminado)

Ver `seed/scripts/self_contain_project.py` — copia subset clip-specific al folder del proyecto para que sea re-editable.

## Trampas

- **No correr 2 análisis pesados a la vez** sobre el mismo `raw/` (Whisper compite por CPU).
- **Recordar limpiar `raw/` root** entre proyectos: borrar hardlinks viejos (`rm raw/*.MP4` no afecta originales, solo links).
- **`output/` root es temporal**: NO acumular ahí entre proyectos.
- **El `work/` root puede mezclar transcripts de varios viajes** — separar por nombre de clip al snapshot a project work/.

## Comprobar si un archivo es hardlink

```bash
stat -c '%h' raw/GX013878.MP4   # >1 = hay hardlinks; bajará a 1 cuando se borre el último
```

## ¿Cuándo NO usar hardlinks?

- Si los proyectos van a discos distintos (hardlinks solo en mismo volumen).
- Si querés que borrar uno NO afecte al original — usa `shutil.copy2` (cuesta el doble en espacio).
