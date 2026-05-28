# 15 · Multi-proyecto: `projects/<viaje>/` self-contained

Hay **un único** modelo válido: cada viaje vive completo bajo
`projects/<viaje>/` y los scripts compartidos en `scripts/` raíz toman
`--project <viaje>` como argumento.

> Los modelos viejos (raw/work raíz compartidos o "scratch del viaje activo en
> la raíz") están **deprecados**. Si encontrás scripts o docs que asumen eso,
> actualizalos para que usen `projects/<viaje>/`. Ver `CLAUDE.md §1` y
> `docs/COMO_HACER_UN_VIDEO.md §"Layout esperado"`.

## Estructura canónica

```
projects/<viaje>/
├── raw/              ← hardlinks de los clips originales (no copias)
├── raw_proxy/        ← proxies 480p (preferir LRV nativo GoPro)
├── work/             ← intermedios JSON + sub-dirs (transcripts/, gpx/, intensity/, …)
│   ├── _archive/     ← versiones viejas con fecha (timelines, scratch obsoleto)
│   └── _tmp/         ← ephemeral, gitignored
├── output/           ← entregables finales (mp4, srt, shorts, thumb, descripción)
├── scripts/          ← scripts custom de este viaje (build_timeline, post_render)
├── clip_annotation.yaml
├── status.yaml
└── README.md
```

Detalle de qué se commitea y qué no: `.gitignore` + `CLAUDE.md §7`.

## Hardlinks (cero costo de disco)

Los clips GoPro pesan 25-50 GB por viaje. **No se copian**, se hardlinkean
desde un master a `projects/<viaje>/raw/`:

```python
import os
os.link(str(src), str(dst))   # mismo inode, no duplica espacio
```

No usar `subprocess.run(['cmd', '/c', 'mklink', '/H', ...])` desde bash —
el quoting falla silenciosamente.

Helper en bloque: `scripts/self_contain_project.py <viaje>`.

**Gotcha**: hardlinks viven en el mismo volumen físico. Si el master vive en
disco distinto al repo, usar `shutil.copy2` (pagás el doble).

## Bootstrap de un viaje nuevo

```bash
python scripts/new_project.py <slug>
```

Crea la estructura canónica completa (todas las carpetas + `clip_annotation.yaml`
+ `status.yaml` desde template + `README.md` skeleton). Luego:

1. Hardlinkear/copiar clips a `projects/<slug>/raw/`.
2. Llenar `clip_annotation.yaml` (puede partir del auto-draft, ver `build_annotation_draft.py`).
3. Seguir el pipeline en `docs/COMO_HACER_UN_VIDEO.md`.

## Archivado de versiones viejas

Cuando iteres timelines o quemes scratch obsoleto, **no** lo dejes suelto en
`work/`. Movelo a `work/_archive/<YYYY-MM-DD>_<descripcion>/`:

```
projects/DeLaMontana_alPacifico/work/_archive/
├── 2026-05-23_timeline_drafts/    ← timeline_v2/v4/v5 viejos
└── 2026-05-23_old_root_scratch/   ← scratch heredado del modelo viejo
```

Política: `_archive/<fecha>/` >30 días son candidatos a borrado cuando se
corre `scripts/archive_project.py` con `--prune-old`.

## Carpeta `_tmp/`

Para scratch ephemeral de la sesión (logs intermedios, frames de debug,
filter_complex generados por render). Gitignored por convención `_tmp/`
global. Se puede borrar entero sin pérdida.

## Comprobar si un archivo es hardlink

```bash
stat -c '%h' projects/<viaje>/raw/GX013878.MP4
# >1 = hay otros hardlinks. Bajará a 1 cuando se borre el último.
```
