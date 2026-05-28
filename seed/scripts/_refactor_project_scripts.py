r"""Refactor de scripts per-project para usar projects/<viaje>/work/ en vez de
work/ ROOT (que ahora está vacío después de la reorganización).

Patrón a aplicar:
  - Insertar boilerplate después de imports:
        HERE = Path(__file__).resolve().parent      # projects/<viaje>/scripts/
        PROJECT_DIR = HERE.parent                   # projects/<viaje>/
        WORK = PROJECT_DIR / "work"
        WORK.mkdir(parents=True, exist_ok=True)
  - Reemplazar patrones:
        ROOT / "work" / X   -> WORK / X
        PROJ / "work" / X   -> WORK / X
        PROJ_ROOT / "work" / X -> WORK / X
        r"C:\Users\Usuario\Videos\video\work\X" -> str(WORK / "X")

Imprime diff resumen por script y lista los que requieren atención manual.
"""
import os, sys, io, re, shutil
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

BOILERPLATE = """
# === PATH BOILERPLATE (self-contained project) ===
from pathlib import Path as _Path
HERE = _Path(__file__).resolve().parent          # projects/<viaje>/scripts/
PROJECT_DIR = HERE.parent                        # projects/<viaje>/
WORK = PROJECT_DIR / "work"
WORK.mkdir(parents=True, exist_ok=True)
# =================================================
"""


def refactor_script(script_path):
    """Devuelve (n_replacements, list[change], inserted_boilerplate)."""
    text = script_path.read_text(encoding='utf-8')
    original = text
    changes = []

    # 1. Insertar boilerplate después del último import (si no está ya)
    inserted_bp = False
    if "PROJECT_DIR = HERE.parent" not in text:
        # Buscar última línea de import
        lines = text.splitlines()
        last_import_idx = -1
        for i, line in enumerate(lines):
            stripped = line.strip()
            if (stripped.startswith("import ") or stripped.startswith("from ")
                    or stripped.startswith("sys.stdout")):
                last_import_idx = i
        if last_import_idx >= 0:
            lines.insert(last_import_idx + 1, BOILERPLATE)
            text = "\n".join(lines)
            inserted_bp = True
            changes.append("inserted PROJECT_DIR boilerplate")

    # 2. Reemplazos de patrones (regex)
    # ROOT / "work" / X
    p1 = re.compile(r'\bROOT\s*/\s*"work"')
    n1 = len(p1.findall(text))
    if n1:
        text = p1.sub('WORK', text)
        changes.append(f'ROOT / "work" → WORK ({n1}x)')

    p2 = re.compile(r'\bPROJ\s*/\s*"work"')
    n2 = len(p2.findall(text))
    if n2:
        text = p2.sub('WORK', text)
        changes.append(f'PROJ / "work" → WORK ({n2}x)')

    p3 = re.compile(r'\bPROJ_ROOT\s*/\s*"work"')
    n3 = len(p3.findall(text))
    if n3:
        text = p3.sub('WORK', text)
        changes.append(f'PROJ_ROOT / "work" → WORK ({n3}x)')

    # 3. Hardcoded paths estilo r"C:\Users\Usuario\Videos\video\work\X.json"
    p4 = re.compile(r'r"C:\\\\Users\\\\Usuario\\\\Videos\\\\video\\\\work\\\\([^"]+)"')
    matches = p4.findall(text)
    if matches:
        for m in matches:
            text = text.replace(f'r"C:\\Users\\Usuario\\Videos\\video\\work\\{m}"',
                                f'str(WORK / "{m}")')
        changes.append(f'hardcoded work/ paths → WORK ({len(matches)}x)')

    # Verificar que no queden patrones rebeldes
    leftover_patterns = []
    if re.search(r'ROOT\s*/\s*"work"', text):
        leftover_patterns.append("ROOT / 'work'")
    if re.search(r'PROJ\s*/\s*"work"', text):
        leftover_patterns.append("PROJ / 'work'")
    # work/<file>.json en strings literales (hint, no error)
    work_refs = re.findall(r'\bwork/([a-z_]+\.json)', text)
    if work_refs:
        # Estos son referencias en docstrings/comments — informativo solamente
        pass

    if text != original:
        script_path.write_text(text, encoding='utf-8')
        return (len(changes), changes, inserted_bp, leftover_patterns, len(set(work_refs)))
    return (0, [], False, leftover_patterns, len(set(work_refs)))


def main():
    print(f"Refactorizando {len(TARGETS)} scripts per-project...")
    print()
    total_changes = 0
    manual_attention = []
    for rel in TARGETS:
        p = PROJ / rel
        if not p.exists():
            print(f"  ?? MISSING  {rel}")
            continue
        n, changes, bp, leftover, n_doc_refs = refactor_script(p)
        if n == 0 and not bp:
            print(f"  -  no changes  {rel}")
            continue
        total_changes += n
        print(f"  ✓  {rel}")
        for c in changes:
            print(f"        · {c}")
        if leftover:
            print(f"        ⚠️  patrones residuales: {leftover}")
            manual_attention.append((rel, leftover))
        if n_doc_refs:
            print(f"        (i {n_doc_refs} refs work/<x>.json en docstrings/comments, OK informativos)")

    print()
    print(f"=== Total: {total_changes} cambios aplicados ===")
    if manual_attention:
        print()
        print("⚠️  Archivos con patrones que requieren revisión manual:")
        for f, leftover in manual_attention:
            print(f"  {f}: {leftover}")


if __name__ == "__main__":
    main()
