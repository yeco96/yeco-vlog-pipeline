"""One-shot helper: unifica scripts/ y seed/scripts/ via hardlinks.

Para cada script duplicado:
  1. Compara mtime — promueve el más nuevo a seed/scripts/ como canonical
  2. Borra el de scripts/
  3. Crea hardlink scripts/<name> → seed/scripts/<name> (mismo inode)

render_v3.py se asume YA escrito en seed/scripts/ (mergeado).
render_v5.py y render_pipeline.py se mueven a scripts/legacy/.

Imprime resumen. NO toca per-project scripts (los que solo están en scripts/).
"""
import os, sys, shutil, io
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
SCRIPTS = PROJ / "scripts"
SEED = PROJ / "seed" / "scripts"
LEGACY = SCRIPTS / "legacy"

# Lista de los 22 shared (sin render_v3.py que se maneja aparte porque ya fue mergeado)
SHARED_DUPLICATES = [
    "build_contact_sheet.py", "build_per_clip_sheets.py", "build_route_map.py",
    "build_script.py", "build_shorts_timeline.py", "build_thumb_bestof.py",
    "build_thumb_gallery.py", "cross_reference_transcripts.py",
    "detect_orientation_cv.py", "detect_rotation.py", "download_music_v3.py",
    "extract_gps_batch.py", "extract_samples.py", "generate_final_thumbnail.py",
    "generate_srt.py", "generate_thumbnail_variants.py",
    "generate_youtube_description.py", "geocode_route.py", "inventory.py",
    "summarize_channel.py", "whisper_batch.py", "whisper_retranscribe_largev3.py",
]

LEGACY_TO_MOVE = ["render_v5.py", "render_pipeline.py"]


def same_inode(a, b):
    try:
        return os.stat(a).st_ino == os.stat(b).st_ino and os.stat(a).st_ino != 0
    except FileNotFoundError:
        return False


def hardlink_with_promotion(name):
    """Para un shared script:
    1. Compara mtime entre scripts/<name> y seed/scripts/<name>
    2. Promueve el más nuevo a seed/scripts/<name> (copy over)
    3. Borra scripts/<name> y crea hardlink scripts/<name> → seed/scripts/<name>
    """
    s = SCRIPTS / name
    e = SEED / name
    if not s.exists() and not e.exists():
        return ("skip-missing", name, None)
    if not s.exists():
        return ("skip-only-seed", name, None)
    if not e.exists():
        # Solo en scripts/ — promover a seed/, luego hardlink
        shutil.copy2(s, e)
        promoted_from = "scripts"
    else:
        if same_inode(s, e):
            return ("already-hardlinked", name, None)
        s_m = s.stat().st_mtime
        e_m = e.stat().st_mtime
        if s_m > e_m:
            shutil.copy2(s, e)  # promote scripts/ → seed/
            promoted_from = "scripts"
        else:
            promoted_from = "seed"  # seed/ ya es el más nuevo
    # Reemplazar scripts/<name> con hardlink al de seed/
    s.unlink()
    os.link(str(e), str(s))
    return ("hardlinked", name, promoted_from)


def move_to_legacy(name):
    src = SCRIPTS / name
    if not src.exists():
        return ("skip-missing", name)
    LEGACY.mkdir(exist_ok=True)
    dst = LEGACY / name
    if dst.exists():
        dst.unlink()
    shutil.move(str(src), str(dst))
    return ("moved", name)


def main():
    print(f"PROJ: {PROJ}")
    print(f"SCRIPTS: {SCRIPTS}")
    print(f"SEED:    {SEED}")
    print()

    # PASO 2: hardlink render_v3.py (canonical ya mergeado en seed/)
    print("=== PASO 2: hardlink render_v3.py ===")
    s = SCRIPTS / "render_v3.py"
    e = SEED / "render_v3.py"
    if same_inode(s, e):
        print("  ✓ ya es hardlink")
    else:
        if not e.exists():
            print("  [ERR] seed/scripts/render_v3.py no existe — abortar")
            sys.exit(1)
        if s.exists():
            s.unlink()
        os.link(str(e), str(s))
        print(f"  ✓ scripts/render_v3.py → hardlink de seed/scripts/render_v3.py")
        print(f"    inode = {os.stat(s).st_ino}")

    # PASO 3: mover legacy
    print()
    print("=== PASO 3: mover legacy a scripts/legacy/ ===")
    for name in LEGACY_TO_MOVE:
        status, n = move_to_legacy(name)
        print(f"  {status:>10}  {n}")

    # PASO 4: hardlink 22 shared scripts
    print()
    print(f"=== PASO 4: hardlink {len(SHARED_DUPLICATES)} shared scripts ===")
    stats = {"hardlinked": 0, "already-hardlinked": 0, "skip-missing": 0, "skip-only-seed": 0}
    promotions = {"scripts": 0, "seed": 0}
    for name in SHARED_DUPLICATES:
        status, n, promoted_from = hardlink_with_promotion(name)
        stats[status] = stats.get(status, 0) + 1
        if promoted_from:
            promotions[promoted_from] = promotions.get(promoted_from, 0) + 1
        marker = "✓" if status in ("hardlinked", "already-hardlinked") else "·"
        promo_note = f" [promoted from {promoted_from}]" if promoted_from == "scripts" else ""
        print(f"  {marker}  {status:>18}  {n}{promo_note}")

    print()
    print(f"=== Resumen ===")
    print(f"  hardlinked nuevos:      {stats['hardlinked']}")
    print(f"  ya eran hardlink:       {stats['already-hardlinked']}")
    print(f"  promovidos scripts→seed: {promotions['scripts']}  (seed quedó atrás)")
    print(f"  seed era el más nuevo:   {promotions['seed']}")
    print(f"  no encontrados:          {stats['skip-missing']}")


if __name__ == "__main__":
    main()
