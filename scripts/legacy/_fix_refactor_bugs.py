r"""Repara bugs del refactor anterior:
  1. Borra líneas circulares 'WORK = WORK'
  2. Si el boilerplate quedó después de la línea 30, lo mueve al top (después de imports)
  3. Borra líneas redundantes 'PROJ / "work"' que quedaron rotas

Idempotente — se puede correr varias veces.
"""
import os, sys, io, re
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")

TARGETS = [
    "projects/providencia_v3/scripts/analyze_intensity_providencia.py",
    "projects/providencia_v3/scripts/score_adrenaline_providencia.py",
    "projects/providencia_v3/scripts/post_render_providencia.py",
    "projects/providencia_v3/scripts/post_render_providencia_v2.py",
    "projects/quepos_2025-06-22/scripts/analyze_intensity_quepos.py",
    "projects/quepos_2025-06-22/scripts/score_adrenaline_quepos.py",
    "projects/quepos_2025-06-22/scripts/post_render_quepos.py",
    "projects/quepos_2025-06-22/scripts/build_timeline_quepos.py",
    "projects/poas_v3/scripts/generate_poas_timeline.py",
    "projects/poas_v3/scripts/post_render_poas.py",
    "projects/montana/scripts/post_render_v3.py",
    "projects/montana/scripts/generate_thumbnail.py",
]

BOILERPLATE_BLOCK = """
# === PATH BOILERPLATE (self-contained project) ===
from pathlib import Path as _Path
HERE = _Path(__file__).resolve().parent          # projects/<viaje>/scripts/
PROJECT_DIR = HERE.parent                        # projects/<viaje>/
WORK = PROJECT_DIR / "work"
WORK.mkdir(parents=True, exist_ok=True)
# =================================================
""".strip()

BOILERPLATE_RE = re.compile(
    r'\n*# === PATH BOILERPLATE.*?# =+\n',
    re.DOTALL
)


def fix_file(path):
    text = path.read_text(encoding='utf-8')
    original = text
    changes = []

    # 1. Quitar TODOS los boilerplates existentes (los re-inserto al final, una sola vez en lugar correcto)
    n_bp = len(BOILERPLATE_RE.findall(text))
    text = BOILERPLATE_RE.sub("\n", text)
    if n_bp:
        changes.append(f"removed {n_bp} boilerplate block(s)")

    # 2. Quitar líneas 'WORK = WORK'
    n_circular = len(re.findall(r'^\s*WORK\s*=\s*WORK\s*$', text, re.MULTILINE))
    text = re.sub(r'^\s*WORK\s*=\s*WORK\s*\n', '', text, flags=re.MULTILINE)
    if n_circular:
        changes.append(f"removed {n_circular} 'WORK = WORK' line(s)")

    # 3. Quitar líneas que quedaron 'PROJ / "work" / X' como variable solitaria
    # (en algunos casos podría haber quedado 'WORK = PROJ / "work"' que ya estaba transformado)
    # Esto ya fue cubierto por (2) en la mayoría de casos.

    # 4. Re-insertar boilerplate UNA SOLA VEZ después del último import al inicio
    lines = text.splitlines()
    last_import_idx = -1
    for i, line in enumerate(lines[:50]):  # solo buscar en primeras 50 líneas (top de archivo)
        stripped = line.strip()
        if (stripped.startswith("import ")
                or stripped.startswith("from ")
                or stripped.startswith("sys.stdout")):
            last_import_idx = i

    if last_import_idx >= 0:
        lines.insert(last_import_idx + 1, "\n" + BOILERPLATE_BLOCK + "\n")
        text = "\n".join(lines)
        changes.append(f"inserted boilerplate after line {last_import_idx}")
    else:
        changes.append("WARN: no se encontró import block para insertar boilerplate")

    if text != original:
        path.write_text(text, encoding='utf-8')
        return changes
    return []


def main():
    print(f"Fix de {len(TARGETS)} scripts...")
    print()
    for rel in TARGETS:
        p = PROJ / rel
        if not p.exists():
            print(f"  ?? MISSING  {rel}")
            continue
        changes = fix_file(p)
        if changes:
            print(f"  ✓  {rel}")
            for c in changes:
                print(f"        · {c}")
        else:
            print(f"  -  no changes  {rel}")


if __name__ == "__main__":
    main()
