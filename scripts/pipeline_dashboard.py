r"""Dashboard del estado de todos los viajes (lee projects/*/status.yaml).

Por que importa: con varios viajes simultaneos, abrir cada status.yaml manualmente
no escala. Este script da una vista rapida de:
- stage actual
- outputs presentes
- gates de aprobacion
- cantidad de decisiones y pendientes

Uso:
  python scripts/pipeline_dashboard.py
  python scripts/pipeline_dashboard.py --filter render
  python scripts/pipeline_dashboard.py --json
  python scripts/pipeline_dashboard.py --verbose
"""

import argparse
import io
import json
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

try:
    import yaml
except ImportError:
    print("[ERR] requiere PyYAML")
    sys.exit(1)

PROJ = Path(__file__).resolve().parent.parent

STAGE_ORDER = [
    "not_started",
    "annotation",
    "analysis",
    "timeline",
    "render",
    "post_render",
    "pending_approval",
    "published",
]
STAGE_PCT = {s: i * 100 // (len(STAGE_ORDER) - 1) for i, s in enumerate(STAGE_ORDER)}


def stage_to_pct(stage: str) -> int:
    return STAGE_PCT.get(stage, 0)


def stage_icon(stage: str) -> str:
    return {
        "not_started": "O",
        "annotation": "N",
        "analysis": "A",
        "timeline": "T",
        "render": "R",
        "post_render": "P",
        "pending_approval": "H",
        "published": "D",
    }.get(stage, "?")


def collect_projects():
    pdir = PROJ / "projects"
    if not pdir.exists():
        return []
    out = []
    for d in sorted(pdir.iterdir()):
        if not d.is_dir() or d.name == "archive":
            continue
        status_path = d / "status.yaml"
        if not status_path.exists():
            out.append({"name": d.name, "status": None, "path": d})
            continue
        try:
            status = yaml.safe_load(status_path.read_text(encoding="utf-8")) or {}
        except Exception as exc:
            out.append({"name": d.name, "status": None, "error": str(exc), "path": d})
            continue
        out.append({"name": d.name, "status": status, "path": d})
    return out


def count_outputs_present(status: dict, project_path: Path) -> tuple[int, int]:
    outputs = (status or {}).get("outputs", []) or []
    total = len(outputs)
    present = 0
    for o in outputs:
        path_str = o.get("path", "")
        if not path_str:
            continue
        full = project_path / path_str
        if full.exists():
            present += 1
            continue
        parent = full.parent
        if parent.exists():
            pattern = full.name.replace("<viaje>", project_path.name).replace("<NOMBRE_VIAJE>", project_path.name)
            matches = list(parent.glob(pattern))
            if matches:
                present += 1
    return present, total


def gate_counts(status: dict) -> tuple[int, int, int, int]:
    gates = (status or {}).get("approval_gates") or []
    total = len([g for g in gates if isinstance(g, dict) and g.get("id")])
    approved = len([g for g in gates if isinstance(g, dict) and str(g.get("status", "")).lower() == "approved"])
    pending = len([g for g in gates if isinstance(g, dict) and str(g.get("status", "")).lower() == "pending"])
    rejected = len([g for g in gates if isinstance(g, dict) and str(g.get("status", "")).lower() == "rejected"])
    return total, approved, pending, rejected


def format_pending(pending: list, max_n: int = 3) -> str:
    if not pending:
        return ""
    items = [p for p in pending if isinstance(p, str) and p.strip() and not p.startswith("<")]
    if not items:
        return ""
    out = []
    for it in items[:max_n]:
        out.append(f"    - {it[:80]}{'...' if len(it) > 80 else ''}")
    if len(items) > max_n:
        out.append(f"    - ...(+{len(items) - max_n} mas)")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--filter", default=None, help="Stage a filtrar (ej: render, post_render, published)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    projects = collect_projects()
    if not projects:
        print("[INFO] sin proyectos en projects/")
        return

    if args.filter:
        projects = [p for p in projects if (p.get("status") or {}).get("stage") == args.filter]

    if args.json:
        out = []
        for p in projects:
            s = p["status"] or {}
            pres, total = count_outputs_present(s, p["path"])
            gates_total, gates_ok, gates_pending, gates_rejected = gate_counts(s)
            out.append(
                {
                    "name": p["name"],
                    "stage": s.get("stage", "?"),
                    "pct": stage_to_pct(s.get("stage", "?")),
                    "last_updated": s.get("last_updated"),
                    "last_render": s.get("last_render"),
                    "decisions_count": len(s.get("decisions") or []),
                    "outputs_present": f"{pres}/{total}",
                    "gates_approved": f"{gates_ok}/{gates_total}" if gates_total else "-",
                    "gates_pending": gates_pending,
                    "gates_rejected": gates_rejected,
                    "pending_count": len([x for x in (s.get("pending") or []) if isinstance(x, str) and not x.startswith("<")]),
                }
            )
        print(json.dumps(out, indent=2, ensure_ascii=False, default=str))
        return

    print(f"=== Pipeline dashboard - {len(projects)} viajes ===\n")
    print(f"  {'STAGE':<18} {'%':>4}  {'VIAJE':<28}  {'OUTPUTS':>8}  {'GATES':>8}  {'DECISIONS':>9}  LAST UPDATE")
    print(f"  {'-'*18} {'-'*4}  {'-'*28}  {'-'*8}  {'-'*8}  {'-'*9}  {'-'*10}")
    for p in projects:
        s = p["status"] or {}
        if not s:
            print(f"  {'NO STATUS':<18} {'?':>4}  {p['name']:<28}  {'?':>8}  {'?':>8}  {'?':>9}  -")
            continue
        stage = s.get("stage", "?")
        pct = stage_to_pct(stage)
        pres, total = count_outputs_present(s, p["path"])
        gates_total, gates_ok, gates_pending, gates_rejected = gate_counts(s)
        gates_str = f"{gates_ok}/{gates_total}" if gates_total else "-"
        n_decisions = len(s.get("decisions") or [])
        last_upd = str(s.get("last_updated", "-"))[:10]
        icon = stage_icon(stage)
        print(
            f"  {icon} {stage:<16} {pct:>3}%  {p['name']:<28}  {pres:>3}/{total:<4}  {gates_str:>8}  {n_decisions:>9}  {last_upd}"
        )
        if args.verbose:
            if gates_total:
                print(f"    gates: approved={gates_ok} pending={gates_pending} rejected={gates_rejected}")
            pending_lines = format_pending(s.get("pending") or [])
            if pending_lines:
                print("    pending:")
                print(pending_lines)
            blockers = s.get("blockers") or []
            for b in blockers:
                if isinstance(b, str) and b.strip():
                    print(f"    blocker: {b[:90]}")

    print()
    stages_count = {}
    for p in projects:
        st = (p["status"] or {}).get("stage", "?")
        stages_count[st] = stages_count.get(st, 0) + 1
    print("Por stage: " + " | ".join(f"{k}={v}" for k, v in sorted(stages_count.items())))


if __name__ == "__main__":
    main()
