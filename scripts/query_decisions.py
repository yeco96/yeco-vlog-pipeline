r"""Audit del decision log: lee decisions[] de todos los status.yaml y
permite filtrar/agregar/contar.

Por qué importa: `status.yaml.decisions[]` (schema v2) captura toda
decisión editorial con fecha + fase + rationale + made_by. Pero hoy
no hay query — hay que abrir cada YAML. Este script convierte ese
log distribuido en algo consultable.

Uso:
  python scripts/query_decisions.py                          # todas, tabla
  python scripts/query_decisions.py --viaje providencia_v3   # solo 1
  python scripts/query_decisions.py --phase 5                # solo fase 5
  python scripts/query_decisions.py --made-by ai             # solo AI
  python scripts/query_decisions.py --grep climax            # texto en decision/rationale
  python scripts/query_decisions.py --json                   # machine-readable
  python scripts/query_decisions.py --since 2026-05-01       # desde fecha
"""
import sys, io, json, argparse
from pathlib import Path
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    print("[ERR] requiere PyYAML")
    sys.exit(1)

PROJ = Path(__file__).resolve().parent.parent


def collect_decisions():
    pdir = PROJ / "projects"
    if not pdir.exists():
        return []
    out = []
    for d in sorted(pdir.iterdir()):
        if not d.is_dir() or d.name == "archive":
            continue
        sp = d / "status.yaml"
        if not sp.exists():
            continue
        try:
            data = yaml.safe_load(sp.read_text(encoding="utf-8")) or {}
        except Exception:
            continue
        for dec in (data.get("decisions") or []):
            if not isinstance(dec, dict):
                continue
            out.append({
                "viaje": d.name,
                "date": str(dec.get("date", "")),
                "phase": dec.get("phase"),
                "decision": str(dec.get("decision", ""))[:200],
                "rationale": str(dec.get("rationale", ""))[:200],
                "made_by": str(dec.get("made_by", "?")),
                "references": dec.get("references") or [],
            })
    return out


def parse_date(s: str):
    try:
        return datetime.fromisoformat(s[:10])
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--viaje", default=None)
    ap.add_argument("--phase", type=int, default=None)
    ap.add_argument("--made-by", default=None, choices=["ai", "human"])
    ap.add_argument("--grep", default=None, help="texto a buscar en decision/rationale (case-insensitive)")
    ap.add_argument("--since", default=None, help="YYYY-MM-DD desde")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    decisions = collect_decisions()

    # Filtros
    if args.viaje:
        decisions = [d for d in decisions if d["viaje"] == args.viaje]
    if args.phase is not None:
        decisions = [d for d in decisions if d["phase"] == args.phase]
    if args.made_by:
        decisions = [d for d in decisions if d["made_by"] == args.made_by]
    if args.grep:
        g = args.grep.lower()
        decisions = [d for d in decisions
                     if g in d["decision"].lower() or g in d["rationale"].lower()]
    if args.since:
        cutoff = parse_date(args.since)
        if cutoff:
            decisions = [d for d in decisions
                         if (parse_date(d["date"]) or datetime.min) >= cutoff]

    # Sort by date desc, then viaje
    decisions.sort(key=lambda d: (str(d.get("date", "")), d.get("viaje", "")), reverse=True)

    if args.json:
        print(json.dumps(decisions, indent=2, ensure_ascii=False))
        return

    print(f"=== {len(decisions)} decisiones ===\n")
    if not decisions:
        print("(sin resultados con filtros aplicados)")
        return

    # Agrupar por viaje para legibilidad
    by_viaje = {}
    for d in decisions:
        by_viaje.setdefault(d["viaje"], []).append(d)

    for viaje, ds in sorted(by_viaje.items()):
        print(f"📁 {viaje}  ({len(ds)} decisiones)")
        for d in ds:
            by = "🤖" if d["made_by"] == "ai" else "👤"
            phase = f"F{d['phase']}" if d["phase"] is not None else "F?"
            print(f"  {d['date']:<11} {by} {phase:<3} · {d['decision']}")
            if d["rationale"]:
                print(f"                 → {d['rationale']}")
        print()

    # Stats
    by_phase = {}
    by_who = {"ai": 0, "human": 0, "?": 0}
    for d in decisions:
        p = d.get("phase") or "?"
        by_phase[p] = by_phase.get(p, 0) + 1
        by_who[d.get("made_by", "?")] = by_who.get(d.get("made_by", "?"), 0) + 1
    print(f"Stats: por fase {dict(sorted(by_phase.items(), key=lambda x: str(x[0])))} · "
          f"por autor 🤖{by_who.get('ai',0)} 👤{by_who.get('human',0)} ?{by_who.get('?',0)}")


if __name__ == "__main__":
    main()
