"""Mueve los 20 per-project scripts de scripts/ raíz a sus respectivos
projects/<viaje>/scripts/ o a scripts/legacy/.

Reglas:
  - IDENTICAL al de projects/<viaje>/scripts/: borrar el de scripts/ (no info pérdida)
  - DIFF y projects/ es más nuevo: borrar el de scripts/ (superseded)
  - No existe en projects/<viaje>/scripts/: mover scripts/ → projects/<viaje>/scripts/
  - poas_v3 y montana no tienen scripts/ → crear

Después: scripts/ raíz queda solo con 22 shared hardlinks + legacy/.
"""
import os, sys, io, shutil, filecmp
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
SCRIPTS = PROJ / "scripts"
PROJECTS = PROJ / "projects"
LEGACY = SCRIPTS / "legacy"

# (filename, target_project, kind)
# kind = "move" o "delete-if-dup"
MAPPING = [
    # PROVIDENCIA
    ("analyze_intensity_providencia.py",   "providencia_v3",     "delete-if-dup"),
    ("build_timeline_providencia.py",      "providencia_v3",     "delete-if-dup"),
    ("post_render_providencia.py",         "providencia_v3",     "delete-if-dup"),
    ("score_adrenaline_providencia.py",    "providencia_v3",     "delete-if-dup"),
    ("extract_clips_providencia_v2.py",    "providencia_v3",     "move"),
    ("post_render_providencia_v2.py",      "providencia_v3",     "move"),
    # QUEPOS (todos identicos, solo borrar)
    ("analyze_intensity_quepos.py",        "quepos_2025-06-22",  "delete-if-dup"),
    ("build_timeline_quepos.py",           "quepos_2025-06-22",  "delete-if-dup"),
    ("post_render_quepos.py",              "quepos_2025-06-22",  "delete-if-dup"),
    ("score_adrenaline_quepos.py",         "quepos_2025-06-22",  "delete-if-dup"),
    # POAS (crear carpeta + mover)
    ("generate_poas_timeline.py",          "poas_v3",            "move"),
    ("post_render_poas.py",                "poas_v3",            "move"),
    # MONTANA (crear carpeta + mover)
    ("build_timeline_v2.py",               "montana",            "move"),
    ("build_timeline_v3.py",               "montana",            "move"),
    ("build_timeline_v4.py",               "montana",            "move"),
    ("post_render_v3.py",                  "montana",            "move"),
    ("generate_thumbnail.py",              "montana",            "move"),
    ("timeline_builder.py",                "montana",            "move"),
]

# Estos van a legacy (utilities one-off no asociadas a un proyecto vivo)
TO_LEGACY = [
    "whisper_poc.py",
    "retranscribe_collapsed.py",
]


def handle(name, project, kind):
    src = SCRIPTS / name
    if not src.exists():
        return ("skip-missing", name)
    proj_dir = PROJECTS / project / "scripts"
    proj_dir.mkdir(parents=True, exist_ok=True)
    dst = proj_dir / name

    if kind == "delete-if-dup":
        if dst.exists():
            if filecmp.cmp(str(src), str(dst), shallow=False):
                src.unlink()
                return ("deleted-identical", name)
            # DIFF: el de scripts/ es más viejo (verificado), borrar
            src.unlink()
            return ("deleted-older", name)
        # No existe en projects/, fallback a move
        shutil.move(str(src), str(dst))
        return ("moved-fallback", name)

    if kind == "move":
        if dst.exists():
            if filecmp.cmp(str(src), str(dst), shallow=False):
                src.unlink()
                return ("deleted-identical", name)
            return ("conflict-skip", name)  # ambos existen y son distintos, abortar
        shutil.move(str(src), str(dst))
        return ("moved", name)

    return ("unknown-kind", name)


def main():
    print(f"SCRIPTS/: {SCRIPTS}")
    print()
    print("=== Redistribuir 18 per-project ===")
    stats = {}
    for name, project, kind in MAPPING:
        status, n = handle(name, project, kind)
        stats[status] = stats.get(status, 0) + 1
        print(f"  {status:>20}  {project:<22}  {n}")

    print()
    print("=== Mover utilities one-off a scripts/legacy/ ===")
    LEGACY.mkdir(exist_ok=True)
    for name in TO_LEGACY:
        src = SCRIPTS / name
        if not src.exists():
            print(f"  {'skip-missing':>20}  {name}")
            continue
        dst = LEGACY / name
        if dst.exists():
            dst.unlink()
        shutil.move(str(src), str(dst))
        stats["legacy-moved"] = stats.get("legacy-moved", 0) + 1
        print(f"  {'legacy-moved':>20}  {name}")

    print()
    print("=== Resumen ===")
    for k, v in sorted(stats.items()):
        print(f"  {k:>22}: {v}")

    print()
    print("=== scripts/ root después ===")
    files = sorted([p.name for p in SCRIPTS.iterdir() if p.is_file()])
    dirs  = sorted([p.name + "/" for p in SCRIPTS.iterdir() if p.is_dir()])
    print(f"  Archivos ({len(files)}): " + (", ".join(files) if len(files) < 30 else f"{len(files)} archivos"))
    print(f"  Subdirs:  {dirs}")


if __name__ == "__main__":
    main()
