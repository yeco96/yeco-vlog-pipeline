r"""Marca candidatos verticales (Shorts / Reels / TikTok) durante análisis.

Por qué importa: los Shorts no deberían ser opt-in tardío después del render.
Si los marcamos en Fase 3 (análisis), están disponibles para que el editor los
considere en el video largo (cold open, callbacks) y para auto_reframe_shorts
después.

Detecta categorías:
  caida              — golpe / impacto + frase de tensión
  rio                — cruce de río (transcript / nota)
  barro              — barro / patinada
  trillo             — offroad técnico (motion alto + voz exclamativa)
  problema_mecanico  — llanta, batería, mecánico, taller
  paisaje            — wide largo con place + baja intensidad
  entrevista         — encuentro humano (saludo, conversación, gracias)
  reaccion           — humor / risa / susto / "ay no"
  llegada            — payoff visual al final del viaje

Cada candidato lleva clip + timecode + tipo + score + razón.

Inputs:
  - work/inventory.json
  - work/adrenaline.json
  - work/transcripts*/  (preferir v3)
  - work/geocode.json   (para paisaje + llegada)
  - clip_annotation.yaml (notas del usuario, prioridad)

Output: work/vertical_candidates.json

Uso:
  python scripts/mark_vertical_candidates.py <viaje>
  python scripts/mark_vertical_candidates.py <viaje> --limit 12
"""
import sys, io, json, argparse, re
from pathlib import Path
from datetime import datetime
from collections import defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    yaml = None

PROJ = Path(__file__).resolve().parent.parent

KEYWORDS = {
    "caida":              ["caída", "caida", "se cayó", "se cae", "impacto",
                           "se la pegó", "se la dio"],
    "rio":                ["río", "rio", "cruce de río", "el río", "agua"],
    "barro":              ["barro", "patiné", "se atascó", "fango"],
    "trillo":             ["trillo", "rejas", "técnico", "tecnico", "complicado"],
    "problema_mecanico":  ["llanta", "batería", "bateria", "se descarga",
                           "se quedó", "mecánico", "taller", "se pinchó",
                           "se apagó", "reparar", "se nos paró"],
    "entrevista":         ["señora", "señor", "gracias", "muchas gracias",
                           "muchachos", "buenas", "saludos"],
    "reaccion":           ["jajaja", "ay no", "qué susto", "tremendo",
                           "no puede ser", "mae", "uy"],
}

TENSION_HINTS = {"cuidado", "choca", "casi", "se la come", "mierda", "puta"}


def load_json(p):
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def load_yaml(p):
    if yaml is None or not p.exists():
        return None
    try:
        return yaml.safe_load(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def load_transcripts(pdir):
    out = {}
    for sub in ("transcripts_v3", "transcripts"):
        d = pdir / "work" / sub
        if not d.exists():
            continue
        for p in d.glob("*.json"):
            if p.stem in out:
                continue
            try:
                out[p.stem] = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                pass
    return out


def parse_dt(s):
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt if dt.year >= 2020 else None
    except Exception:
        return None


def get_place(name, geocode):
    if not geocode:
        return None
    stem = name.replace(".MP4", "")
    info = geocode.get(stem) or geocode.get(name) or {}
    p = info.get("place")
    return None if p in (None, "?", "") else p


def fmt_mmss(s):
    s = int(round(s))
    return f"{s//60:02d}:{s%60:02d}"


def adrenaline_peaks_by_clip(adr):
    """{clip: [(start_s, score, hint)]}"""
    out = defaultdict(list)
    for s in (adr or {}).get("top_segments", []):
        out[s.get("clip", "")].append((
            s.get("start_s", 0), s.get("score", 0),
            (s.get("transcript_hint") or "").strip(),
        ))
    return out


def find_keyword_segments(transcript, keywords):
    """Devuelve [(start_s, text)] de segments del transcript que matchean alguna keyword."""
    if not transcript:
        return []
    hits = []
    for seg in transcript.get("segments", []):
        text = (seg.get("text") or "").lower()
        if any(k in text for k in keywords):
            hits.append((seg.get("start", 0), seg.get("text", "").strip()))
    return hits


def detect_for_clip(clip_dict, transcript, adr_peaks, place, user_note):
    """Devuelve lista de candidatos verticales para un clip. Cada uno tiene
    {type, start_s, score, reason}."""
    name = clip_dict.get("name", "")
    dur = clip_dict.get("duration_s", 0)
    out = []
    note = (user_note or "").lower()
    peaks = adr_peaks  # [(start_s, score, hint)]
    top_peak = max(peaks, key=lambda p: p[1]) if peaks else (0, 0, "")

    # CAIDA: keyword en transcript o nota + pico adrenaline cerca
    kw_hits = find_keyword_segments(transcript, KEYWORDS["caida"])
    if kw_hits or any(k in note for k in KEYWORDS["caida"]):
        t = kw_hits[0][0] if kw_hits else top_peak[0]
        out.append({"type": "caida", "start_s": t,
                    "score": 90, "reason": "mención de caída/impacto"})

    # PROBLEMA MECÁNICO
    kw_hits = find_keyword_segments(transcript, KEYWORDS["problema_mecanico"])
    if kw_hits or any(k in note for k in KEYWORDS["problema_mecanico"]):
        t = kw_hits[0][0] if kw_hits else top_peak[0]
        out.append({"type": "problema_mecanico", "start_s": t,
                    "score": 70, "reason": "mención mecánica / falla"})

    # TENSIÓN / REACCIÓN — alta adrenaline + frase tensa
    if top_peak[1] >= 40 and any(t in top_peak[2].lower() for t in TENSION_HINTS):
        out.append({"type": "reaccion", "start_s": top_peak[0],
                    "score": 85, "reason": f"pico adrenaline {top_peak[1]:.0f} + tensión"})
    else:
        kw_hits = find_keyword_segments(transcript, KEYWORDS["reaccion"])
        if kw_hits:
            out.append({"type": "reaccion", "start_s": kw_hits[0][0],
                        "score": 55, "reason": "risa o expresión espontánea"})

    # ENTREVISTA / ENCUENTRO HUMANO
    kw_hits = find_keyword_segments(transcript, KEYWORDS["entrevista"])
    if kw_hits:
        out.append({"type": "entrevista", "start_s": kw_hits[0][0],
                    "score": 65, "reason": "saludo / conversación con local"})

    # RIO / BARRO / TRILLO
    for cat in ("rio", "barro", "trillo"):
        kw_hits = find_keyword_segments(transcript, KEYWORDS[cat])
        if kw_hits or any(k in note for k in KEYWORDS[cat]):
            t = kw_hits[0][0] if kw_hits else 0
            out.append({"type": cat, "start_s": t,
                        "score": 60, "reason": f"mención de {cat}"})

    # PAISAJE: wide largo con place + baja intensidad sostenida
    if dur >= 40 and place and (not peaks or top_peak[1] < 25):
        out.append({"type": "paisaje", "start_s": 0,
                    "score": 50, "reason": f"wide {dur:.0f}s en {place}"})

    return out


def is_last_quartile(name, inv):
    """¿El clip cae en el último 25% cronológico del viaje?"""
    clips = sorted(inv.get("clips", []),
                   key=lambda c: parse_dt(c.get("creation_time")) or datetime.max)
    if not clips:
        return False
    idx = next((i for i, c in enumerate(clips) if c.get("name") == name), -1)
    return idx >= int(len(clips) * 0.75)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--limit", type=int, default=15,
                    help="Máximo de candidatos a guardar (default 15)")
    ap.add_argument("--force", action="store_true",
                    help="Sobrescribe vertical_candidates.json si existe")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    if not pdir.exists():
        print(f"[ERR] {pdir} no existe")
        sys.exit(1)

    out_path = pdir / "work" / "vertical_candidates.json"
    if out_path.exists() and not args.force:
        print(f"[WARN] {out_path.relative_to(PROJ)} ya existe. --force para sobrescribir.")
        sys.exit(0)

    inv = load_json(pdir / "work" / "inventory.json") or {}
    adr = load_json(pdir / "work" / "adrenaline.json") or {}
    geocode = load_json(pdir / "work" / "geocode.json") or {}
    ann = load_yaml(pdir / "clip_annotation.yaml") or {}
    transcripts = load_transcripts(pdir)

    adr_peaks_by_clip = adrenaline_peaks_by_clip(adr)
    user_notes = {}
    for k, v in (ann.get("clips") or {}).items():
        if isinstance(v, dict):
            c = (v.get("contenido") or "").strip()
            if c:
                user_notes[k] = c
                user_notes[k.replace(".MP4", "")] = c

    candidates = []
    for c in inv.get("clips", []):
        name = c.get("name", "")
        stem = name.rsplit(".", 1)[0]
        tr = transcripts.get(stem)
        place = get_place(name, geocode)
        note = user_notes.get(name) or user_notes.get(stem) or ""
        for cand in detect_for_clip(c, tr, adr_peaks_by_clip.get(name, []),
                                    place, note):
            cand["clip"] = name
            cand["start_mmss"] = fmt_mmss(cand["start_s"])
            # Bonus si está en el último cuartil — llegada / payoff visual
            if cand["type"] == "paisaje" and is_last_quartile(name, inv):
                cand["type"] = "llegada"
                cand["score"] += 10
                cand["reason"] = f"último cuartil + wide en {place}"
            candidates.append(cand)

    # Dedupe: misma combinación clip+type → quedarse con mayor score
    deduped = {}
    for c in candidates:
        key = (c["clip"], c["type"])
        if key not in deduped or c["score"] > deduped[key]["score"]:
            deduped[key] = c
    final = sorted(deduped.values(), key=lambda c: -c["score"])[:args.limit]

    out = {
        "generated_at": datetime.now().isoformat(),
        "viaje": args.viaje,
        "count": len(final),
        "candidates": final,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False),
                        encoding="utf-8")
    print(f"[OK] {out_path.relative_to(PROJ)} ({len(final)} candidatos)")
    if final:
        print()
        for c in final[:10]:
            print(f"  {c['type']:<20} {c['clip']:<18} @ {c['start_mmss']}  "
                  f"score {c['score']:>3}  ({c['reason']})")


if __name__ == "__main__":
    main()
