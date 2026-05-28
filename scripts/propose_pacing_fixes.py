r"""Propone FIXES concretos a los gaps de pacing (no solo reporta).

Por qué importa: `validate_pacing.py` detecta gaps > 12s pero te deja
adivinar qué hacer. Este script analiza CADA gap y propone:
  - "agregá overlay timestamp en t=X.Xs" (si gap > 15s)
  - "cortá clip Y de 25s a 12s" (si el gap está adentro de un clip largo)
  - "insertá B-roll del clip Z (adrenaline 47) entre A y B" (si gap entre clips)
  - "trimmeá el inicio del clip W" (si dialogue plano al arrancar)

Conservador: NO toca el timeline por default. `--apply-safe` aplica solo
los fixes "agregar overlay" (lo más bajo riesgo). El resto siempre human.

Uso:
  python scripts/propose_pacing_fixes.py <viaje>
  python scripts/propose_pacing_fixes.py <viaje> --apply-safe
  python scripts/propose_pacing_fixes.py <viaje> --gap-threshold 10
"""
import sys, io, json, argparse
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PROJ = Path(__file__).resolve().parent.parent
DEFAULT_GAP_THRESHOLD = 12.0


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def find_timeline(viaje: str):
    arg_path = Path(viaje)
    pdir = arg_path.resolve() if arg_path.is_dir() else (PROJ / "projects" / viaje)
    slug = pdir.name
    for name in [f"timeline_v3_{slug}.json", "timeline_v3.json"]:
        p = pdir / "work" / name
        if p.exists():
            return p, load_json(p)
    return None, None


def build_events(timeline: dict) -> list:
    """Lista de eventos (t_abs, type, data) ordenados."""
    events = []
    t = 0.0
    for ci, clip in enumerate(timeline.get("clips", [])):
        dur = (clip["out"] - clip["in"]) / clip.get("speed", 1.0)
        events.append((t, "cut", {"clip": clip.get("src"), "idx": ci, "duration": dur, "t_end": t + dur}))
        # title overlay aparece al inicio del clip
        if clip.get("title"):
            events.append((t, "title", clip["title"]))
        if clip.get("timestamp"):
            events.append((t, "timestamp", clip["timestamp"]))
        if clip.get("stats"):
            events.append((t, "stats", clip["stats"]))
        if clip.get("pull_quote"):
            qs = clip.get("quote_start", 0)
            events.append((t + qs, "quote", clip["pull_quote"]))
        t += dur
    # Chapters
    for ch in timeline.get("chapters", []):
        events.append((ch.get("start", 0), "chapter", ch.get("title", "")))
    # SFX
    for s in timeline.get("sfx", []):
        events.append((s.get("at", 0), "sfx", s.get("src", "")))
    events.sort(key=lambda e: e[0])
    return events


def find_gaps(events: list, threshold: float) -> list:
    """Devuelve [(t_gap_start, t_gap_end, gap_dur, prev_event, next_event)]."""
    gaps = []
    for i in range(len(events) - 1):
        a, b = events[i], events[i + 1]
        gap = b[0] - a[0]
        if gap >= threshold:
            gaps.append((a[0], b[0], gap, a, b))
    return gaps


def find_clip_at(events: list, t: float):
    """Devuelve el evento cut que cubre t (clip.t_start <= t < clip.t_end)."""
    for ev in events:
        if ev[1] == "cut":
            data = ev[2]
            if ev[0] <= t < data["t_end"]:
                return data
    return None


def propose_fix(gap, events, adr_segs):
    """Devuelve dict {kind, description, action_data}."""
    t_start, t_end, dur, prev_ev, next_ev = gap
    mid = (t_start + t_end) / 2
    clip_at_mid = find_clip_at(events, mid)

    # Strategy 1: gap dentro de un clip largo → agregar overlay en el medio
    if clip_at_mid and clip_at_mid["duration"] >= 20:
        return {
            "kind": "overlay_in_clip",
            "desc": f"Agregar overlay (timestamp o stat) en t={mid:.1f}s "
                    f"(dentro de clip {clip_at_mid['clip']}, dur {clip_at_mid['duration']:.1f}s)",
            "data": {"t": mid, "clip": clip_at_mid["clip"]},
            "risk": "low",
        }

    # Strategy 2: gap entre 2 clips chicos → insertar b-roll
    if not clip_at_mid or clip_at_mid["duration"] < 20:
        # Buscar candidatos adrenaline NO usados aún (fuera del clip de prev/next)
        used_clips = set()
        for ev in events:
            if ev[1] == "cut":
                used_clips.add(ev[2]["clip"])
        candidates = [s for s in adr_segs
                      if s.get("score", 0) >= 25
                      and s.get("clip") not in used_clips]
        candidates.sort(key=lambda s: -s["score"])
        if candidates:
            top = candidates[0]
            return {
                "kind": "insert_broll",
                "desc": f"Insertar 3s de B-roll: {top['clip']} @ {top['start_s']}s "
                        f"(adr {top['score']:.0f} {top.get('transcript_hint','')!r})",
                "data": {"t_insert": t_start, "src": top["clip"], "in": top["start_s"]},
                "risk": "med",
            }

    # Strategy 3: gap muy largo y nada candidato → recomendar trim
    if clip_at_mid and dur > 20:
        return {
            "kind": "trim_clip",
            "desc": f"Cortar clip {clip_at_mid['clip']} de {clip_at_mid['duration']:.1f}s a "
                    f"{clip_at_mid['duration'] - dur + 8:.1f}s (acercar siguiente evento)",
            "data": {"clip": clip_at_mid["clip"], "new_duration": clip_at_mid['duration'] - dur + 8},
            "risk": "high",
        }

    return {
        "kind": "manual",
        "desc": f"Gap de {dur:.1f}s sin fix automático. Revisar manualmente.",
        "data": {},
        "risk": "unknown",
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--gap-threshold", type=float, default=DEFAULT_GAP_THRESHOLD)
    ap.add_argument("--apply-safe", action="store_true",
                    help="Aplica fixes 'overlay_in_clip' (riesgo bajo)")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    tl_path, tl = find_timeline(args.viaje)
    if not tl:
        print(f"[ERR] sin timeline para {args.viaje}")
        sys.exit(1)

    adr = (load_json(pdir / "work" / "adrenaline.json") or {}).get("top_segments", [])
    events = build_events(tl)
    gaps = find_gaps(events, args.gap_threshold)

    if not gaps:
        print(f"✅ Sin gaps > {args.gap_threshold}s. Pacing OK.")
        return

    print(f"=== {len(gaps)} gaps > {args.gap_threshold}s · proposed fixes ===\n")
    fixes_by_kind = {}
    applied_overlay = 0
    for gap in gaps:
        t_start, t_end, dur, prev_ev, next_ev = gap
        fix = propose_fix(gap, events, adr)
        risk_marker = {"low": "🟢", "med": "🟡", "high": "🔴", "unknown": "⚪"}.get(fix["risk"], "")
        m, s = divmod(int(t_start), 60)
        print(f"  {risk_marker} {m:>2}:{s:02d} · gap {dur:>5.1f}s · {fix['kind']:<18} → {fix['desc']}")
        fixes_by_kind[fix["kind"]] = fixes_by_kind.get(fix["kind"], 0) + 1

        if args.apply_safe and fix["kind"] == "overlay_in_clip":
            # Inyectar timestamp overlay sintético en el clip
            clip = next((c for c in tl["clips"]
                          if c.get("src") == fix["data"]["clip"]), None)
            if clip and not clip.get("_pacing_overlay"):
                # No tocamos el clip directamente — agregamos marker para que auto_populate_overlays lo respete
                clip["_pacing_overlay"] = round(fix["data"]["t"], 2)
                applied_overlay += 1

    print(f"\nResumen por tipo: {fixes_by_kind}")
    if args.apply_safe:
        if applied_overlay:
            tl_path.write_text(json.dumps(tl, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"\n[OK] aplicados {applied_overlay} markers `_pacing_overlay` a clips.")
            print(f"     Correr auto_populate_overlays.py después para materializar.")
        else:
            print(f"\n[INFO] sin overlays low-risk para aplicar")


if __name__ == "__main__":
    main()
