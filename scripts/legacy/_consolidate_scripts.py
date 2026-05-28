r"""One-shot HISTORICO: consolido scripts en scripts/ (unica fuente) eliminando
el dir seed/scripts/ que tenia duplicados via hardlinks.

Reglas aplicadas:
  1. 28 hardlinks scripts/X <-> seed/scripts/X: borre el end en seed/scripts/
     (scripts/ retiene el contenido como unico path)
  2. 21 scripts solo en seed/scripts/: git mv -> scripts/
  3. 5 helpers _*.py (one-shots ejecutados): git mv -> scripts/legacy/
  4. Despues: seed/scripts/ quedo vacio -> rmdir

Actualizar referencias a 'seed/scripts/' -> 'scripts/' es paso separado (sed/Edit).
Ya ejecutado mayo 2026.
"""
import os, sys, io, subprocess
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
SEED_SCRIPTS = PROJ / "seed" / "scripts"
SCRIPTS = PROJ / "scripts"
LEGACY = SCRIPTS / "legacy"

# Helpers _*.py que ya cumplieron su rol — van a legacy
LEGACY_NAMES = {
    "_fix_refactor_bugs.py",
    "_redistribute_per_project.py",
    "_refactor_project_scripts.py",
    "_reorganize_workdirs.py",
    "_unify_scripts.py",
}


def git(cmd, **kw):
    return subprocess.run(["git"] + cmd, cwd=str(PROJ), capture_output=True, text=True, **kw)


def same_inode(a, b):
    try:
        return os.stat(a).st_ino == os.stat(b).st_ino
    except FileNotFoundError:
        return False


def main():
    stats = {"hardlink_removed": 0, "moved_to_scripts": 0, "moved_to_legacy": 0, "skip": 0}

    LEGACY.mkdir(exist_ok=True)

    seed_files = sorted([p for p in SEED_SCRIPTS.iterdir() if p.is_file() and p.suffix == ".py"])
    for sp in seed_files:
        name = sp.name
        target_in_scripts = SCRIPTS / name

        if name in LEGACY_NAMES:
            # Helper one-shot -> legacy
            dst = LEGACY / name
            if dst.exists():
                dst.unlink()
            r = git(["mv", str(sp.relative_to(PROJ)), str(dst.relative_to(PROJ))])
            if r.returncode == 0:
                print(f"  legacy   {name}")
                stats["moved_to_legacy"] += 1
            else:
                print(f"  FAIL legacy {name}: {r.stderr[:100]}")
            continue

        if target_in_scripts.exists() and same_inode(sp, target_in_scripts):
            # Hardlink — borrar el end en seed/, scripts/ retiene el contenido
            r = git(["rm", str(sp.relative_to(PROJ))])
            if r.returncode == 0:
                print(f"  unlinked {name}  (queda en scripts/)")
                stats["hardlink_removed"] += 1
            else:
                print(f"  FAIL unlink {name}: {r.stderr[:100]}")
            continue

        if target_in_scripts.exists() and not same_inode(sp, target_in_scripts):
            # Existe en ambos pero NO son hardlink — divergidos, skip
            print(f"  SKIP divergido {name} (manual review)")
            stats["skip"] += 1
            continue

        # Solo en seed — mover a scripts/
        dst = target_in_scripts
        r = git(["mv", str(sp.relative_to(PROJ)), str(dst.relative_to(PROJ))])
        if r.returncode == 0:
            print(f"  moved    {name}  -> scripts/")
            stats["moved_to_scripts"] += 1
        else:
            print(f"  FAIL move {name}: {r.stderr[:100]}")

    # Limpieza: borrar SCRIPTS_CATALOG.md de seed/scripts si existe
    catalog = SEED_SCRIPTS / "SCRIPTS_CATALOG.md"
    if catalog.exists():
        dst = SCRIPTS / "SCRIPTS_CATALOG.md"
        r = git(["mv", str(catalog.relative_to(PROJ)), str(dst.relative_to(PROJ))])
        if r.returncode == 0:
            print(f"  moved    SCRIPTS_CATALOG.md  -> scripts/")

    # Si scripts/ queda vacío, eliminar dir
    remaining = list(SEED_SCRIPTS.iterdir()) if SEED_SCRIPTS.exists() else []
    if not remaining:
        try:
            SEED_SCRIPTS.rmdir()
            print(f"\n  scripts/ eliminado (vacío)")
        except OSError as e:
            print(f"\n  scripts/ NO eliminado: {e}")
    else:
        print(f"\n  scripts/ aún tiene {len(remaining)} archivos:")
        for r in remaining[:10]:
            print(f"    {r.name}")

    print()
    print("=== Resumen ===")
    for k, v in stats.items():
        print(f"  {k:>20}: {v}")


if __name__ == "__main__":
    main()
