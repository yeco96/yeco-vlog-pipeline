"""Reorganiza work/ ROOT → projects/<viaje>/work/ y archiva drafts viejos.

Phase A: Para cada JSON en work/ ROOT:
  - Si idéntico al de projects/<viaje>/work/<X> → DELETE root
  - Si root es más nuevo → OVERWRITE en project, DELETE root
  - Si no existe en project → MOVE con git mv (preserva history)
  - Nombres exactos (no renombrar): respetar las convenciones existentes

Phase B: Mover drafts de projects/montana/work/ a projects/montana/work/_drafts/:
  timeline.json, timeline_v2.json, timeline_v4.json, timeline_v5.json,
  timeline_v5_shorts.json, timeline_v3_BACKUP.json, test_timeline.json

Phase C: Reporte de resultados.

NO toca código de scripts — eso es un paso aparte (Edit per archivo).
"""
import os, sys, io, filecmp, subprocess
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
WORK_ROOT = PROJ / "work"
PROJECTS = PROJ / "projects"

# Mapping JSON → proyecto destino
OWN = {
    "adrenaline_providencia.json":          "providencia_v3",
    "adrenaline_quepos.json":               "quepos_2025-06-22",
    "intensity_providencia_master.json":    "providencia_v3",
    "intensity_quepos_master.json":         "quepos_2025-06-22",
    "poas_visual_class.json":               "poas_v3",
    "timeline_short_providencia.json":      "providencia_v3",
    "timeline_short_quepos.json":           "quepos_2025-06-22",
    "timeline_v3_poas.json":                "poas_v3",
    "timeline_v3_providencia_v3.json":      "providencia_v3",
    "timeline_v3_quepos.json":              "quepos_2025-06-22",
    "inventory.json":                       "montana",
    "geocode.json":                         "montana",
    "gps_track.json":                       "montana",
    "orientation_cv.json":                  "montana",
    "rotation.json":                        "montana",
    "script_analysis.json":                 "montana",
    "timeline_v3.json":                     "montana",
}

# Drafts viejos en montana — mover a _drafts/
MONTANA_DRAFTS = [
    "timeline.json",
    "timeline_v2.json",
    "timeline_v4.json",
    "timeline_v5.json",
    "timeline_v5_shorts.json",
    "timeline_v3_BACKUP.json",
    "test_timeline.json",
]


def git_mv(src, dst):
    """Mueve preservando git history."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        dst.unlink()
    rel_src = src.relative_to(PROJ)
    rel_dst = dst.relative_to(PROJ)
    r = subprocess.run(["git", "mv", str(rel_src), str(rel_dst)], cwd=str(PROJ), capture_output=True)
    if r.returncode != 0:
        # Fallback: rm + add
        src.rename(dst)
        return f"renamed (git mv falló: {r.stderr.decode()[:60]})"
    return "git mv ok"


def git_rm(p):
    """Borra preservando git history."""
    rel = p.relative_to(PROJ)
    r = subprocess.run(["git", "rm", str(rel)], cwd=str(PROJ), capture_output=True)
    if r.returncode != 0:
        p.unlink()
        return "rm directo"
    return "git rm ok"


def phase_a():
    print("=" * 60)
    print("PHASE A: limpiar work/ ROOT")
    print("=" * 60)
    stats = {"deleted_identical": 0, "deleted_root_newer_copied": 0, "moved": 0, "skip_unknown": 0}

    for f in sorted(WORK_ROOT.glob("*.json")):
        bn = f.name
        proj = OWN.get(bn)
        if not proj:
            print(f"  ?? UNKNOWN  {bn}  (sin mapping — skip, manual)")
            stats["skip_unknown"] += 1
            continue
        proj_work = PROJECTS / proj / "work"
        target = proj_work / bn

        if target.exists():
            if filecmp.cmp(str(f), str(target), shallow=False):
                # Idéntico → borrar root
                act = git_rm(f)
                print(f"  ✓  IDENTICAL_DELETE  {bn}  ({act})")
                stats["deleted_identical"] += 1
            else:
                # Root más nuevo (la auditoría ya lo confirmó) → overwrite project, delete root
                import shutil
                proj_work.mkdir(parents=True, exist_ok=True)
                shutil.copy2(str(f), str(target))
                # git add the changed target + git rm the root
                subprocess.run(["git", "add", str(target.relative_to(PROJ))], cwd=str(PROJ), capture_output=True)
                act = git_rm(f)
                print(f"  ✓  OVERWRITE+DELETE  {bn}  → projects/{proj}/work/  ({act})")
                stats["deleted_root_newer_copied"] += 1
        else:
            # No existe en project — git mv preserva history
            act = git_mv(f, target)
            print(f"  ↪  MOVED            {bn}  → projects/{proj}/work/  ({act})")
            stats["moved"] += 1

    print()
    print("Resumen Phase A:")
    for k, v in stats.items():
        print(f"  {k:>30}: {v}")
    return stats


def phase_b():
    print()
    print("=" * 60)
    print("PHASE B: archivar drafts viejos en projects/montana/work/_drafts/")
    print("=" * 60)
    drafts_dir = PROJECTS / "montana" / "work" / "_drafts"
    drafts_dir.mkdir(parents=True, exist_ok=True)
    moved = 0
    for name in MONTANA_DRAFTS:
        src = PROJECTS / "montana" / "work" / name
        if not src.exists():
            print(f"  -  SKIP_MISSING  {name}")
            continue
        dst = drafts_dir / name
        act = git_mv(src, dst)
        print(f"  ↪  MOVED  {name}  → _drafts/  ({act})")
        moved += 1
    print(f"\n  Total drafts archivados: {moved}")
    return moved


def main():
    if not (PROJ / ".git").exists():
        print(f"[ERR] {PROJ} no es repo git — abortar para preservar history")
        sys.exit(1)

    a = phase_a()
    b = phase_b()
    print()
    print("=" * 60)
    print("TOTAL")
    print("=" * 60)
    print(f"  Phase A operations: {sum(a.values())}")
    print(f"  Phase B drafts moved: {b}")
    print()
    print("Próximo paso: refactor de scripts per-project para usar projects/<viaje>/work/")
    print("Después: git status + commit.")


if __name__ == "__main__":
    main()
