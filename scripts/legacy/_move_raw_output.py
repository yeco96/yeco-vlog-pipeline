r"""One-shot: mueve contenido de raw/ ROOT a sus projects/<viaje>/raw/ correspondientes.

Hardlinks (no copia, mismo inode, cero costo disco).

Acciones:
  1. 71 .MP4 de raw/ ROOT (montana clips) -> projects/montana/raw/ via os.link
  2. raw/camping/        -> projects/camping/raw/        (nuevo proyecto)
  3. raw/turrialba/      -> projects/turrialba/raw/      (nuevo proyecto)
  4. raw/POAS/           -> SKIP (poas_v3 ya existe, ambiguo si es upgrade o fuente)
  5. output/vlog_v3.1_Poas.mp4 -> projects/poas_v3/output/  (orphan)
  6. Reporta lo que queda en raw/ y output/ ROOT
"""
import os, sys, io, json, shutil
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
RAW_ROOT = PROJ / "raw"
OUTPUT_ROOT = PROJ / "output"
PROJECTS = PROJ / "projects"


def hardlink_file(src, dst):
    """Crea hardlink; si dst existe lo borra antes."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        dst.unlink()
    os.link(str(src), str(dst))


def move_montana_clips():
    """Lee inventory.json de montana, hardlinkea cada clip a projects/montana/raw/."""
    print("=" * 60)
    print("1. Montana: hardlink 71 clips raw/ -> projects/montana/raw/")
    print("=" * 60)
    inv_path = PROJECTS / "montana" / "work" / "inventory.json"
    inv = json.loads(inv_path.read_text(encoding='utf-8'))
    montana_clips = {c['name'] for c in inv['clips']}

    target_dir = PROJECTS / "montana" / "raw"
    target_dir.mkdir(parents=True, exist_ok=True)

    linked = 0
    skipped = 0
    missing = []
    for clip_name in sorted(montana_clips):
        src = RAW_ROOT / clip_name
        dst = target_dir / clip_name
        if not src.exists():
            missing.append(clip_name)
            continue
        # Check si ya está hardlinkeado (mismo inode)
        if dst.exists() and os.stat(src).st_ino == os.stat(dst).st_ino:
            skipped += 1
            continue
        try:
            hardlink_file(src, dst)
            linked += 1
        except Exception as e:
            print(f"  FAIL {clip_name}: {e}")

    print(f"  linked: {linked}, ya hardlink: {skipped}, missing: {len(missing)}")
    if missing[:5]:
        print(f"  primeros missing: {missing[:5]}")

    # Borrar los archivos del raw/ ROOT (solo los que están en montana inventory)
    print()
    print("  Borrando los 71 hardlinks de raw/ ROOT (ya están en projects/montana/raw/)...")
    deleted = 0
    for clip_name in sorted(montana_clips):
        src = RAW_ROOT / clip_name
        if src.exists():
            src.unlink()
            deleted += 1
    print(f"  borrados de raw/ ROOT: {deleted}")


def move_dir_to_project(dir_name, project_name):
    """Mueve raw/<dir_name>/ -> projects/<project_name>/raw/. Usa os.rename si mismo volumen."""
    print()
    print("=" * 60)
    print(f"  raw/{dir_name}/ -> projects/{project_name}/raw/")
    print("=" * 60)
    src = RAW_ROOT / dir_name
    if not src.exists():
        print(f"  SKIP: raw/{dir_name}/ no existe")
        return
    dst_project = PROJECTS / project_name
    dst_project.mkdir(exist_ok=True)
    dst_raw = dst_project / "raw"
    if dst_raw.exists():
        # Si hay contenido, no overwrite. Reportar.
        existing = list(dst_raw.iterdir())
        if existing:
            print(f"  ⚠️  projects/{project_name}/raw/ ya tiene {len(existing)} archivos. ABORT — manual.")
            return
        dst_raw.rmdir()  # vacío, ok borrar para que rename funcione
    src.rename(dst_raw)
    n_files = len(list(dst_raw.iterdir()))
    print(f"  OK: movido {n_files} archivos")


def move_orphan_output():
    print()
    print("=" * 60)
    print("5. output/vlog_v3.1_Poas.mp4 -> projects/poas_v3/output/")
    print("=" * 60)
    src = OUTPUT_ROOT / "vlog_v3.1_Poas.mp4"
    if not src.exists():
        print(f"  SKIP: {src} no existe")
        return
    dst_dir = PROJECTS / "poas_v3" / "output"
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / "vlog_v3.1_Poas.mp4"
    if dst.exists():
        print(f"  SKIP: ya existe en destino")
        return
    src.rename(dst)
    sz_mb = dst.stat().st_size / 1024 / 1024
    print(f"  OK: movido ({sz_mb:.0f} MB)")


def report_state():
    print()
    print("=" * 60)
    print("FINAL: estado de raw/ y output/ ROOT")
    print("=" * 60)
    raw_items = list(RAW_ROOT.iterdir()) if RAW_ROOT.exists() else []
    out_items = list(OUTPUT_ROOT.iterdir()) if OUTPUT_ROOT.exists() else []
    print(f"  raw/ ROOT:    {len(raw_items)} items")
    for x in raw_items[:10]:
        sz = "DIR" if x.is_dir() else f"{x.stat().st_size//1024//1024}MB"
        print(f"    {sz:>6}  {x.name}")
    print(f"  output/ ROOT: {len(out_items)} items")
    for x in out_items[:5]:
        sz = "DIR" if x.is_dir() else f"{x.stat().st_size//1024//1024}MB"
        print(f"    {sz:>6}  {x.name}")


def main():
    move_montana_clips()
    move_dir_to_project("camping", "camping")
    move_dir_to_project("turrialba", "turrialba")
    print()
    print("=" * 60)
    print("4. raw/POAS/ — SKIP (ambiguo)")
    print("=" * 60)
    print("  poas_v3/raw/ ya tiene 142 archivos (subset). raw/POAS/ tiene 241.")
    print("  Reportar al usuario:")
    print("    - ¿raw/POAS/ es la fuente master de la cual poas_v3 sacó su subset?")
    print("    - ¿O es material para un poas_v4 futuro?")
    print("    - Manual decision needed.")
    move_orphan_output()
    report_state()


if __name__ == "__main__":
    main()
