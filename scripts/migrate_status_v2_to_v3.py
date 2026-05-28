r"""Migra status.yaml de schema v2 a schema v3 (gates AI<->humano).

Seguro por defecto: corre en dry-run, no escribe nada salvo que pases --write.

Uso:
  python scripts/migrate_status_v2_to_v3.py <viaje>
  python scripts/migrate_status_v2_to_v3.py --all
  python scripts/migrate_status_v2_to_v3.py --all --write
"""

import argparse
import copy
import io
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

try:
    import yaml
except ImportError:
    print("[ERR] requiere PyYAML")
    sys.exit(1)

ROOT = Path(__file__).resolve().parent.parent
PROJECTS_DIR = ROOT / "projects"

REQUIRED_GATES = [
    ("G1_CLIMAX_COLD_OPEN", 5, "REVIEW"),
    ("G2_EPISODE_STRUCTURE", 5, "REVIEW"),
    ("G3_TITLE_THUMBNAIL", 9, "APPROVE"),
    ("G4_PUBLISH_DECISION", 10, "APPROVE"),
]


def default_gate(gate_id: str, phase: int, level: str, stage: str) -> dict:
    is_published = stage == "published"
    return {
        "id": gate_id,
        "phase": phase,
        "level": level,
        "status": "approved" if is_published else "pending",
        "decided_by": "human" if is_published else None,
        "decided_at": None,
        "notes": "",
    }


def ensure_outputs(outputs: list) -> list:
    if not isinstance(outputs, list):
        outputs = []
    by_name = {str(o.get("name", "")).strip().lower(): o for o in outputs if isinstance(o, dict)}

    desired = [
        ("vlog principal", "output/vlog_v3_<viaje>.mp4"),
        ("subtitulos espanol", "output/vlog_v3_<viaje>.srt"),
        ("short 1 (hook conflicto)", "output/vlog_v3_<viaje>_SHORT1.mp4"),
        ("short 2 (payoff emocion)", "output/vlog_v3_<viaje>_SHORT2.mp4"),
        ("thumbnail final", "output/thumbnail.jpg"),
        ("descripcion YouTube", "output/youtube_description.txt"),
    ]

    out = list(outputs)
    for name, path in desired:
        if name.lower() in by_name:
            continue
        out.append({"name": name, "path": path, "present": False})
    return out


def migrate_status(data: dict) -> tuple[dict, list[str]]:
    notes = []
    out = copy.deepcopy(data if isinstance(data, dict) else {})

    old_schema = out.get("schema_version")
    out["schema_version"] = 3
    if old_schema != 3:
        notes.append(f"schema_version: {old_schema} -> 3")

    stage = str(out.get("stage", "not_started"))
    if not stage:
        stage = "not_started"
        out["stage"] = stage
        notes.append("stage faltante -> not_started")

    gates = out.get("approval_gates")
    if not isinstance(gates, list):
        gates = []
        out["approval_gates"] = gates
        notes.append("approval_gates creado")

    gate_map = {}
    for g in gates:
        if isinstance(g, dict) and g.get("id"):
            gate_map[g["id"]] = g

    for gid, phase, level in REQUIRED_GATES:
        if gid not in gate_map:
            gates.append(default_gate(gid, phase, level, stage))
            notes.append(f"gate agregado: {gid}")
        else:
            g = gate_map[gid]
            g.setdefault("phase", phase)
            g.setdefault("level", level)
            g.setdefault("status", "pending")
            g.setdefault("decided_by", None)
            g.setdefault("decided_at", None)
            g.setdefault("notes", "")

    if "decision_packets" not in out or not isinstance(out.get("decision_packets"), list):
        out["decision_packets"] = []
        notes.append("decision_packets creado")
    if "human_approvals" not in out or not isinstance(out.get("human_approvals"), list):
        out["human_approvals"] = []
        notes.append("human_approvals creado")

    out["outputs"] = ensure_outputs(out.get("outputs", []))

    return out, notes


def target_files(args) -> list[Path]:
    if args.all:
        files = []
        if PROJECTS_DIR.exists():
            for d in sorted(PROJECTS_DIR.iterdir()):
                if not d.is_dir() or d.name == "archive":
                    continue
                sp = d / "status.yaml"
                if sp.exists():
                    files.append(sp)
        return files

    if args.viaje:
        sp = PROJECTS_DIR / args.viaje / "status.yaml"
        return [sp]

    return []


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje", nargs="?", help="slug del viaje (ej: puriscal_2026)")
    ap.add_argument("--all", action="store_true", help="migrar todos los projects/*/status.yaml")
    ap.add_argument("--write", action="store_true", help="escribir cambios (default: dry-run)")
    args = ap.parse_args()

    if not args.all and not args.viaje:
        print("[ERR] indica <viaje> o usa --all")
        sys.exit(1)

    files = target_files(args)
    if not files:
        print("[INFO] no se encontraron status.yaml para migrar")
        return

    changed = 0
    for sp in files:
        if not sp.exists():
            print(f"[WARN] no existe: {sp}")
            continue

        try:
            before = yaml.safe_load(sp.read_text(encoding="utf-8")) or {}
        except Exception as exc:
            print(f"[ERR] no se pudo leer {sp}: {exc}")
            continue

        after, notes = migrate_status(before)
        is_changed = before != after
        mode = "WRITE" if args.write else "DRYRUN"
        rel = sp.relative_to(ROOT)

        if not is_changed:
            print(f"[{mode}] {rel}: sin cambios")
            continue

        changed += 1
        print(f"[{mode}] {rel}:")
        for n in notes:
            print(f"  - {n}")

        if args.write:
            text = yaml.safe_dump(after, sort_keys=False, allow_unicode=True, width=120)
            sp.write_text(text, encoding="utf-8")

    print()
    print(f"Resumen: {len(files)} archivo(s) revisados, {changed} con cambios.")
    if not args.write:
        print("Tip: agrega --write para persistir la migracion.")


if __name__ == "__main__":
    main()
