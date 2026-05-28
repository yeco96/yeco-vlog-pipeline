r"""Predice retention 0-15s del video (hook strength score).

Por qué importa: YouTube castiga retention <50% en los primeros 15s.
Es el factor #1 de visibility. Sin métrica predictiva, `build_highlight_intro`
y `cold_open_picker` son heurísticos ciegos.

Heurística scoring (0-100):
  +25  cantidad de cuts en primeros 15s (≥5 cortes = full score)
  +20  cara humana detectada en primeros 5s (POV/selfie clip)
  +15  hook verbal (pregunta o frase corta de impacto en transcript)
  +15  adrenaline.score promedio de clips en primeros 15s (>40 = full)
  +10  cambio visual significativo (color/brightness jump entre cuts)
  +10  pull_quote / title overlay visible en primer cut
   +5  speed-ramp en primer cut (cinematográfico)

Lectura: ≥70 sano · 50-69 débil (revisar) · <50 reescribir intro.

Uso:
  python scripts/score_hook_strength.py <viaje>
  python scripts/score_hook_strength.py <viaje> --verbose
"""
import sys, io, json, argparse, re
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    yaml = None

PROJ = Path(__file__).resolve().parent.parent
HOOK_WINDOW = 15.0
FACE_WINDOW = 5.0


def load_json(p: Path):
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def find_timeline(viaje: str):
    arg_path = Path(viaje)
    pdir = arg_path.resolve() if arg_path.is_dir() else (PROJ / "projects" / viaje)
    slug = pdir.name
    for name in [f"timeline_v3_{slug}.json", "timeline_v3.json"]:
        p = pdir / "work" / name
        if p.exists():
            return p, json.loads(p.read_text(encoding="utf-8"))
    return None, None


def clips_in_window(clips: list, window_s: float):
    """Devuelve (clips_dentro_de_window, t_acumulado_de_cada_uno)."""
    out = []
    t = 0.0
    for c in clips:
        dur = (c["out"] - c["in"]) / c.get("speed", 1.0)
        if t >= window_s:
            break
        out.append((c, t, min(t + dur, window_s)))
        t += dur
    return out


def looks_like_question(text: str) -> bool:
    t = (text or "").lower()
    if "?" in t or "¿" in t:
        return True
    triggers = ["llegaremos", "lograremos", "veremos", "quién", "qué", "cuánto",
                "dónde", "cómo", "vamos a ver", "vamos a saber"]
    return any(k in t for k in triggers)


def get_top_score(clip_name: str, adr_segs) -> float:
    matches = [s["score"] for s in (adr_segs or []) if s.get("clip") == clip_name]
    return max(matches) if matches else 0.0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    tl_path, tl = find_timeline(args.viaje)
    if not tl:
        print(f"[ERR] sin timeline en {pdir}/work/")
        sys.exit(1)

    clips = tl.get("clips", [])
    if not clips:
        print(f"[ERR] timeline sin clips")
        sys.exit(2)

    adr = load_json(pdir / "work" / "adrenaline.json") or {}
    adr_segs = adr.get("top_segments", [])

    # Transcripts del primer clip
    transcripts = {}
    for sub in ("transcripts_v3", "transcripts"):
        d = pdir / "work" / sub
        if d.exists():
            for p in d.glob("*.json"):
                if p.stem not in transcripts:
                    try:
                        transcripts[p.stem] = json.loads(p.read_text(encoding="utf-8"))
                    except Exception:
                        pass

    # Face frames (opcional)
    face_frames = load_json(pdir / "work" / "face_frames.json") or {}

    # Calcular
    in_window = clips_in_window(clips, HOOK_WINDOW)
    n_cuts = len(in_window)
    breakdown = {}

    # +25 cuts
    cut_score = min(25, n_cuts * 5)
    breakdown["cuts"] = (cut_score, f"{n_cuts} cuts en {HOOK_WINDOW}s (≥5 = full)")

    # +20 face en primeros 5s
    face_score = 0
    face_clip = None
    for clip, t0, t1 in in_window:
        if t0 >= FACE_WINDOW:
            break
        # face_frames es {clip_name: [{frame_s, face_size_pct, ...}]} si existe
        faces = face_frames.get(clip.get("src", ""))
        if faces and any(f.get("face_size_pct", 0) > 0.05 for f in faces):
            face_score = 20
            face_clip = clip.get("src")
            break
    breakdown["face"] = (face_score, f"cara en {face_clip or 'no detectada en primeros 5s'}")

    # +15 hook verbal
    verbal_score = 0
    verbal_quote = ""
    for clip, t0, t1 in in_window:
        stem = clip.get("src", "").rsplit(".", 1)[0]
        tr = transcripts.get(stem)
        if not tr:
            continue
        for seg in tr.get("segments", [])[:3]:
            text = seg.get("text", "")
            if looks_like_question(text) or (clip.get("pull_quote") or ""):
                verbal_score = 15
                verbal_quote = (clip.get("pull_quote") or text)[:60]
                break
        if verbal_score:
            break
    breakdown["verbal_hook"] = (verbal_score, f"hook: {verbal_quote!r}" if verbal_quote else "sin pregunta ni pull_quote")

    # +15 adrenaline promedio
    adr_scores = [get_top_score(c.get("src", ""), adr_segs) for c, _, _ in in_window]
    adr_scores = [s for s in adr_scores if s > 0]
    adr_avg = sum(adr_scores) / len(adr_scores) if adr_scores else 0
    adr_score = min(15, round(adr_avg / 40 * 15))
    breakdown["adrenaline"] = (adr_score, f"avg score {adr_avg:.1f} (40 = full)")

    # +10 cambio visual (proxy: variedad de clips src distintos)
    distinct_clips = len(set(c.get("src") for c, _, _ in in_window))
    visual_score = min(10, distinct_clips * 2)
    breakdown["visual_variety"] = (visual_score, f"{distinct_clips} clips distintos en window")

    # +10 pull_quote / title visible
    has_overlay = any(c.get("pull_quote") or c.get("title") for c, _, _ in in_window[:2])
    overlay_score = 10 if has_overlay else 0
    breakdown["overlay"] = (overlay_score, "pull_quote/title presente" if has_overlay else "sin overlay")

    # +5 speed-ramp
    has_ramp = any(c.get("speed", 1.0) != 1.0 for c, _, _ in in_window[:2])
    ramp_score = 5 if has_ramp else 0
    breakdown["speed_ramp"] = (ramp_score, "speed-ramp detectado" if has_ramp else "sin ramp")

    total = sum(v[0] for v in breakdown.values())

    health = "🟢 SANO" if total >= 70 else ("🟡 DÉBIL" if total >= 50 else "🔴 REESCRIBIR INTRO")

    print(f"=== Hook strength: {total}/100  {health} ===\n")
    print(f"Window: {HOOK_WINDOW}s · clips analizados: {n_cuts}")
    if args.verbose or total < 70:
        print()
        for k, (score, why) in breakdown.items():
            print(f"  {score:>3} pts  {k:<18} — {why}")
    print()
    if total < 70:
        recs = []
        if breakdown["cuts"][0] < 25:
            recs.append("Agregar más cortes (build_highlight_intro --cuts 8)")
        if breakdown["verbal_hook"][0] == 0:
            recs.append("Inyectar pull_quote en primer clip (pregunta del pretrip_brief)")
        if breakdown["face"][0] == 0:
            recs.append("Buscar clip con cara (find_face_frames) y colocarlo en primeros 5s")
        if breakdown["adrenaline"][0] < 10:
            recs.append("Reel intro tiene picos débiles — revisar --impact-threshold")
        for r in recs:
            print(f"  → {r}")


if __name__ == "__main__":
    main()
