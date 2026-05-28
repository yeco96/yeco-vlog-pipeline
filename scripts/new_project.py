r"""Bootstrap de un nuevo proyecto de vlog.

Crea la estructura canónica self-contained bajo projects/<slug>/ y copia los
templates base (clip_annotation.yaml, status.yaml, skeleton README).

Uso:
    python scripts/new_project.py "nombre_viaje"

Output:
    projects/<slug>/
        raw/                  -> hardlinkear/copiar clips GoPro aquí
        raw_proxy/            -> proxies 480p (build_proxies.py)
        work/                 -> intermedios JSON + sub-dirs
        work/_archive/        -> versiones viejas con fecha
        work/_tmp/            -> ephemeral, gitignored
        output/               -> entregables finales
        scripts/              -> scripts custom de este viaje
        clip_annotation.yaml  -> plantilla a llenar
        status.yaml           -> estado (schema v3 con gates + decisions[])
        style_override.yaml   -> overrides al style_profile global (todo comentado)
        README.md             -> overview del proyecto

Convención: ver docs/reference/MULTI_PROJECT.md y CLAUDE.md §1.
"""
import io
import re
import shutil
import sys
from datetime import date
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

if len(sys.argv) < 2:
    print("Uso: python scripts/new_project.py <slug>")
    print("Ejemplo: python scripts/new_project.py nicoya_loop_2026")
    sys.exit(1)

raw_name = sys.argv[1].strip()
slug = re.sub(r"[^a-z0-9_\-]", "_", raw_name.lower().replace(" ", "_"))

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"
PROJ = ROOT / "projects" / slug

if PROJ.exists():
    print(f"[ERR] Ya existe: {PROJ}")
    print("Borralo manualmente o usá otro slug.")
    sys.exit(1)

# Estructura canónica
for sub in ["raw", "raw_proxy", "work", "work/_archive", "work/_tmp",
            "output", "scripts"]:
    (PROJ / sub).mkdir(parents=True)
    (PROJ / sub / ".gitkeep").touch()

# clip_annotation.yaml desde template
shutil.copy(TEMPLATES / "clip_annotation.yaml", PROJ / "clip_annotation.yaml")

# style_override.yaml desde template (todo comentado por default)
shutil.copy(TEMPLATES / "style_override.yaml", PROJ / "style_override.yaml")

# status.yaml desde template con slug + fecha rellenos
today = date.today().isoformat()
status_text = (TEMPLATES / "status_skeleton.yaml").read_text(encoding="utf-8")
status_text = status_text.replace("<slug>", slug)
status_text = status_text.replace("2026-MM-DD", today)
(PROJ / "status.yaml").write_text(status_text, encoding="utf-8")

# README.md skeleton
readme = f"""# {slug}

<una línea describiendo el viaje>

## Detalles

- **Ruta**: <origen> → <destino>
- **Fecha**: {today}
- **Motos**: <modelo + modelo>
- **Riders**: <nombres>
- **Material**: <N clips, ~X GB>

## Estado actual

Ver `status.yaml`.

## Re-renderizar

```bash
python scripts/render_v3.py projects/{slug}/work/timeline_v3.json
```

## Drafts / archivado

Versiones viejas de timeline/scratch viven en `work/_archive/<fecha>_<desc>/`.
Scratch ephemeral en `work/_tmp/` (gitignored).
"""
(PROJ / "README.md").write_text(readme, encoding="utf-8")

print(f"[OK] Proyecto creado: {PROJ.relative_to(ROOT)}")
print()
print("Próximos pasos:")
print(f"  1. Hardlinkear/copiar clips GoPro a: projects/{slug}/raw/")
print(f"  2. Editar: projects/{slug}/clip_annotation.yaml")
print(f"  3. (Opcional) Override editorial: projects/{slug}/style_override.yaml")
print(f"     Ver style efectivo: python scripts/show_style.py projects/{slug}")
print(f"  4. Seguir docs/COMO_HACER_UN_VIDEO.md (master playbook)")
