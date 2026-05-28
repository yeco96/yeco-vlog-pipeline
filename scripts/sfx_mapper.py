r"""Genera `timeline.sfx[]` automáticamente: whoosh en chapter ends,
ding en chapter starts, impact en picos de adrenalina dentro de los clips.

Por qué importa: `render_v3.py` ya consume `timeline.sfx[]` (adelay+amix),
pero ninguno de los 4 viajes lo usa. Mapear con esta lógica determinista
sube polish "amateur→producido" sin tocar editorial.

Reglas:
  - whoosh_<N>.mp3   en chapter.end - 0.4s (anticipa transición)
  - ding_<N>.mp3     en chapter.start + 0.05s (skip si chapter "Intro")
  - impact_<N>.mp3   en pico adrenaline dentro de clip, si score >= threshold
                     y el segmento cae en [clip.in, clip.out]
  - Rotación round-robin sobre los archivos disponibles del kind
  - Density caps: ≤1 SFX cada 3s, máx 4 impacts en todo el vlog (sino satura)
  - Idempotente: si timeline.sfx ya existe y --force no se pasa, no toca

Uso:
  python scripts/sfx_mapper.py <viaje>                # imprime preview
  python scripts/sfx_mapper.py <viaje> --write        # graba in-place
  python scripts/sfx_mapper.py <viaje> --write --force # sobreescribe sfx existente
  python scripts/sfx_mapper.py <viaje> --timeline <path>   # timeline custom
  python scripts/sfx_mapper.py <viaje> --impact-threshold 45
"""
import sys, io, json, argparse
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PROJ = Path(__file__).resolve().parent.parent
SFX_DIR = PROJ / "sfx"

DEFAULT_IMPACT_THRESHOLD = 45.0   # adrenaline.score
MIN_GAP_SECONDS = 3.0             # entre SFX consecutivos
MAX_IMPACTS = 4                   # cap global para no saturar


def load_timeline(viaje: str, override: Path = None) -> tuple[Path, dict]:
    if override:
        p = override
    else:
        arg_path = Path(viaje)
        pdir = arg_path.resolve() if arg_path.is_dir() else (PROJ / "projects" / viaje)
        slug = pdir.name
        candidates = [
            pdir / "work" / f"timeline_v3_{slug}.json",
            pdir / "work" / "timeline_v3.json",
        ]
        p = next((c for c in candidates if c.exists()), None)
    if not p or not p.exists():
        print(f"[ERR] No encontré timeline para {viaje}. Probé:")
        for c in (candidates if not override else [override]):
            print(f"  - {c}")
        sys.exit(1)
    return p, json.loads(p.read_text(encoding="utf-8"))


def load_adrenaline(viaje: str) -> list:
    p = (Path(viaje).resolve() if Path(viaje).is_dir() else (PROJ / "projects" / viaje)) / "work" / "adrenaline.json"
    if not p.exists():
        print(f"[WARN] No hay adrenaline.json — solo whoosh+ding (sin impacts).")
        return []
    data = json.loads(p.read_text(encoding="utf-8"))
    return data.get("top_segments", [])


def available_sfx(kind: str) -> list:
    if not SFX_DIR.exists():
        return []
    return sorted(p.name for p in SFX_DIR.glob(f"{kind}_*.mp3"))


def compute_clip_positions(clips: list) -> list:
    """[{'src','in','out','speed','t_start','t_end'}, ...] en s absolutos."""
    out = []
    t = 0.0
    for c in clips:
        speed = c.get("speed", 1.0) or 1.0
        dur_render = (c["out"] - c["in"]) / speed
        out.append({
            "src": c["src"],
            "in": c["in"],
            "out": c["out"],
            "speed": speed,
            "t_start": t,
            "t_end": t + dur_render,
        })
        t += dur_render
    return out


def map_impacts(clip_pos, adrenaline, threshold):
    """Para cada peak adrenaline dentro del rango de un clip → segundo absoluto."""
    by_clip = {}
    for seg in adrenaline:
        if seg.get("score", 0) < threshold:
            continue
        by_clip.setdefault(seg["clip"], []).append(seg)

    events = []
    for cp in clip_pos:
        peaks = by_clip.get(cp["src"], [])
        for seg in peaks:
            s = seg["start_s"]
            if not (cp["in"] <= s <= cp["out"]):
                continue
            t_abs = cp["t_start"] + (s - cp["in"]) / cp["speed"]
            events.append({"t": t_abs, "score": seg["score"], "hint": seg.get("transcript_hint", "")})
    events.sort(key=lambda e: -e["score"])
    return events[:MAX_IMPACTS]


def round_robin(items, idx):
    return items[idx % len(items)] if items else None


def thin_by_gap(events: list, gap: float) -> list:
    """Garantiza ≥gap segundos entre eventos (mantiene el primero de cada cluster)."""
    events = sorted(events, key=lambda e: e["at"])
    out = []
    last_t = -1e9
    for e in events:
        if e["at"] - last_t < gap:
            continue
        out.append(e)
        last_t = e["at"]
    return out


def build_sfx(timeline: dict, adrenaline: list, threshold: float) -> list:
    chapters = timeline.get("chapters", [])
    clips = timeline.get("clips", [])
    clip_pos = compute_clip_positions(clips)

    whooshes = available_sfx("whoosh")
    dings = available_sfx("ding")
    impacts = available_sfx("impact")

    if not (whooshes or dings or impacts):
        print(f"[ERR] sfx/ vacía. Corré scripts/download_sfx.py primero.")
        sys.exit(1)

    events = []

    # Chapter transitions: whoosh antes del end (no en el último)
    if whooshes:
        for i, ch in enumerate(chapters[:-1]):
            t = ch["end"] - 0.4
            if t < 0.5:
                continue
            events.append({
                "src": round_robin(whooshes, i),
                "at": round(t, 2),
                "volume": 0.55,
                "_why": f"chapter_end {ch.get('title','?')}",
            })

    # Chapter starts: ding (skip "Intro" y el primero)
    if dings:
        for i, ch in enumerate(chapters[1:], start=1):
            title = (ch.get("title") or "").lower()
            if "intro" in title:
                continue
            t = ch["start"] + 0.05
            events.append({
                "src": round_robin(dings, i),
                "at": round(t, 2),
                "volume": 0.45,
                "_why": f"chapter_start {ch.get('title','?')}",
            })

    # Impacts en picos adrenaline
    if impacts:
        impact_events = map_impacts(clip_pos, adrenaline, threshold)
        for i, ev in enumerate(impact_events):
            events.append({
                "src": round_robin(impacts, i),
                "at": round(ev["t"], 2),
                "volume": 0.7,
                "_why": f"adr_score={ev['score']:.1f} hint={ev['hint'][:40]!r}",
            })

    events = thin_by_gap(events, MIN_GAP_SECONDS)
    return events


def print_preview(events: list):
    print(f"=== {len(events)} eventos SFX propuestos ===\n")
    for e in events:
        why = e.get("_why", "")
        print(f"  {e['at']:>7.2f}s  vol={e['volume']:.2f}  {e['src']:<18}  # {why}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--write", action="store_true",
                    help="Grabar timeline.sfx[] (default solo preview)")
    ap.add_argument("--force", action="store_true",
                    help="Sobreescribir sfx[] existente")
    ap.add_argument("--timeline", default=None, help="Path custom al timeline.json")
    ap.add_argument("--impact-threshold", type=float, default=DEFAULT_IMPACT_THRESHOLD)
    args = ap.parse_args()

    tl_path, timeline = load_timeline(args.viaje, Path(args.timeline) if args.timeline else None)
    print(f"Timeline: {tl_path.relative_to(PROJ)}")
    print(f"  chapters={len(timeline.get('chapters', []))} clips={len(timeline.get('clips', []))}")

    if timeline.get("sfx") and not args.force:
        print(f"[SKIP] timeline.sfx ya tiene {len(timeline['sfx'])} eventos. Usa --force.")
        sys.exit(0)

    adr = load_adrenaline(args.viaje)
    events = build_sfx(timeline, adr, args.impact_threshold)
    print_preview(events)

    if not args.write:
        print(f"\n(preview only — pasá --write para grabar in-place)")
        return

    # Strip _why antes de grabar (es solo para preview)
    clean = [{k: v for k, v in e.items() if not k.startswith("_")} for e in events]
    timeline["sfx"] = clean
    tl_path.write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[OK] grabado en {tl_path.relative_to(PROJ)} ({len(clean)} eventos)")


if __name__ == "__main__":
    main()
