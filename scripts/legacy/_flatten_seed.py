r"""One-shot: aplana seed/ a docs/ + templates/ + examples/ + requirements.txt root.

Movimientos via git mv:
  seed/00-16_*.md, README.md, MUSIC_CATALOG.md  -> docs/
  seed/templates/                                -> templates/
  seed/examples/                                 -> examples/
  seed/requirements.txt                          -> requirements.txt
  seed/.gitignore                                -> elimino (root .gitignore cubre)

Despues actualiza refs en codigo/docs:
  seed/<NN>_<NAME>.md     -> docs/<NN>_<NAME>.md
  seed/README.md          -> docs/README.md
  seed/MUSIC_CATALOG.md   -> docs/MUSIC_CATALOG.md
  seed/templates/         -> templates/
  seed/examples/          -> examples/
  seed/requirements.txt   -> requirements.txt

Finalmente: rmdir seed/
"""
import os, sys, io, re, subprocess
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
SEED = PROJ / "seed"


def git(cmd):
    return subprocess.run(["git"] + cmd, cwd=str(PROJ), capture_output=True, text=True)


def git_mv(src_rel, dst_rel):
    dst = PROJ / dst_rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    r = git(["mv", src_rel, dst_rel])
    return r.returncode == 0, r.stderr


def main():
    if not SEED.exists():
        print("seed/ no existe — nada que hacer")
        return

    print("=== PHASE A: Movimientos via git mv ===")
    (PROJ / "docs").mkdir(exist_ok=True)

    # 19 numbered docs + README + MUSIC_CATALOG -> docs/
    md_files = sorted(SEED.glob("*.md"))
    for md in md_files:
        ok, err = git_mv(f"seed/{md.name}", f"docs/{md.name}")
        print(f"  {'OK ' if ok else 'FAIL'}  seed/{md.name}  ->  docs/{md.name}")
        if not ok:
            print(f"      {err[:80]}")

    # requirements.txt -> root
    req = SEED / "requirements.txt"
    if req.exists():
        ok, err = git_mv("seed/requirements.txt", "requirements.txt")
        print(f"  {'OK ' if ok else 'FAIL'}  seed/requirements.txt  ->  requirements.txt")

    # templates/ -> root (cada archivo)
    tpl_dir = SEED / "templates"
    if tpl_dir.exists():
        (PROJ / "templates").mkdir(exist_ok=True)
        for f in sorted(tpl_dir.iterdir()):
            if f.is_file():
                ok, err = git_mv(f"seed/templates/{f.name}", f"templates/{f.name}")
                print(f"  {'OK ' if ok else 'FAIL'}  seed/templates/{f.name}  ->  templates/{f.name}")

    # examples/ -> root
    ex_dir = SEED / "examples"
    if ex_dir.exists():
        (PROJ / "examples").mkdir(exist_ok=True)
        for f in sorted(ex_dir.iterdir()):
            if f.is_file():
                ok, err = git_mv(f"seed/examples/{f.name}", f"examples/{f.name}")
                print(f"  {'OK ' if ok else 'FAIL'}  seed/examples/{f.name}  ->  examples/{f.name}")

    # .gitignore de seed -> eliminar (root cubre)
    seed_gi = SEED / ".gitignore"
    if seed_gi.exists():
        r = git(["rm", "seed/.gitignore"])
        print(f"  {'OK ' if r.returncode == 0 else 'FAIL'}  seed/.gitignore  ->  ELIMINADO")

    # rmdir subdirs vacios
    for sub in ("templates", "examples"):
        d = SEED / sub
        if d.exists() and not list(d.iterdir()):
            d.rmdir()
            print(f"  rmdir  seed/{sub}/")

    # rmdir seed/ si vacio
    if SEED.exists() and not list(SEED.iterdir()):
        SEED.rmdir()
        print(f"\n  ✓ seed/ eliminado (vacio)")
    elif SEED.exists():
        print(f"\n  ⚠️ seed/ aun tiene contenido:")
        for x in SEED.iterdir():
            print(f"     {x.name}")

    print()
    print("=== PHASE B: Actualizar refs en codigo/docs ===")
    # Encontrar archivos con refs a seed/
    files_with_refs = subprocess.run(
        ["grep", "-rln", "seed/", "--include=*.py", "--include=*.md", "--include=*.sh", "--include=*.yaml", "."],
        cwd=str(PROJ), capture_output=True, text=True
    ).stdout.strip().splitlines()
    files_with_refs = [f for f in files_with_refs if "/.git/" not in f and "/.venv/" not in f]

    replacements = [
        # seed/<NN>_<NAME>.md  -> docs/<NN>_<NAME>.md
        (re.compile(r'seed/([0-9]{2}_[A-Z_]+\.md)'), r'docs/\1'),
        # seed/README.md, seed/MUSIC_CATALOG.md
        (re.compile(r'seed/(README|MUSIC_CATALOG)\.md'), r'docs/\1.md'),
        # seed/templates/...
        (re.compile(r'seed/templates/'), 'templates/'),
        # seed/examples/...
        (re.compile(r'seed/examples/'), 'examples/'),
        # seed/requirements.txt
        (re.compile(r'seed/requirements\.txt'), 'requirements.txt'),
        # Casos generales remanentes — sin slash final, p.ej. "seed/" como dir reference
        # (lo dejamos sin tocar — context-specific)
    ]

    for rel in files_with_refs:
        p = PROJ / rel.lstrip("./").replace("\\", "/")
        if not p.exists():
            continue
        # Skip legacy historic docs
        if "/legacy/" in str(p).replace("\\", "/"):
            print(f"  skip-legacy  {rel}")
            continue
        text = p.read_text(encoding='utf-8')
        original = text
        n_total = 0
        for pat, repl in replacements:
            new_text, n = pat.subn(repl, text)
            text = new_text
            n_total += n
        if text != original:
            p.write_text(text, encoding='utf-8')
            print(f"  patched  {rel}  ({n_total} refs)")
        else:
            print(f"  no-match {rel}")


if __name__ == "__main__":
    main()
