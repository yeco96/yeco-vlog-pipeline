r"""Detecta momentos humanos: lo que las métricas de adrenaline no capturan.

Por qué importa: el pipeline actual identifica picos (motion + audio + voz fuerte)
pero pierde lo que muchas veces más conecta con la audiencia:
una risa corta, una frase espontánea, una duda, un silencio con paisaje.
Esos momentos no son "intensos" — son humanos.

Detecta:
  risa                 — markers "jaja"/"jajaja" o utterances cortas con humor
  frase_espontanea     — segments cortos (1-3s, 3-8 palabras) con energía emocional
  reaccion_paisaje     — wonder words + clip con place
  duda                 — hesitación ("eh", "este", "no sé") en momento bajo
  conversacion         — 2+ segments cortos en mismo clip (probable diálogo)
  equivocacion         — auto-corrección, perdón
  cansancio            — frases de fatiga + audio bajo
  emocion_llegada      — wonder + clip en último cuartil cronológico
  silencio_paisaje     — clip con place, dur ≥20s, sin transcript, audio bajo

Inputs:
  - work/transcripts*/
  - work/intensity_master.json (audio mean per clip)
  - work/geocode.json (place per clip)
  - work/inventory.json (orden cronológico)

Output: work/human_moments.json

Uso:
  python scripts/detect_human_moments.py <viaje>
  python scripts/detect_human_moments.py <viaje> --limit 20
"""
import sys, io, json, argparse, re
from pathlib import Path
from datetime import datetime
from collections import defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PROJ = Path(__file__).resolve().parent.parent

LAUGH_MARKERS = ["jajaja", "jaja", "jeje", "jiji"]
WONDER = ["qué bonito", "qué chiva", "tremendo", "wow", "increíble",
          "espectacular", "qué lugar", "qué vista", "mirá", "qué bello"]
HESITATION = ["eh", "este", "no sé", "no se", "como que", "tal vez", "quizá"]
APOLOGY = ["perdón", "perdon", "lo siento", "ay", "no quería decir"]
FATIGUE = ["cansado", "cansada", "qué calor", "tengo sed", "hambre",
           "estoy quemado", "ya no doy"]
ARRIVAL = ["llegamos", "ya llegamos", "estamos aquí", "lo logramos",
           "ya está", "hicimos"]


def load_json(p):
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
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


def audio_mean_for(name, intensity_master):
    if not isinstance(intensity_master, dict):
        return None
    clips_im = intensity_master.get("clips")
    if isinstance(clips_im, dict):
        info = clips_im.get(name) or clips_im.get(name.replace(".MP4", ""))
        if isinstance(info, dict):
            return info.get("mean_audio") or info.get("audio_mean")
    return None


def is_last_quartile_clip(name, inv_clips_sorted):
    """¿El clip cae en el último 25% cronológico del viaje?"""
    idx = next((i for i, c in enumerate(inv_clips_sorted)
                if c.get("name") == name), -1)
    if idx < 0:
        return False
    return idx >= int(len(inv_clips_sorted) * 0.75)


def detect_in_clip(clip_dict, transcript, place, audio_mean, in_last_quartile):
    """Devuelve lista de momentos humanos detectados en un clip."""
    name = clip_dict.get("name", "")
    dur = clip_dict.get("duration_s", 0)
    segments = (transcript or {}).get("segments", [])
    moments = []

    # SILENCIO PAISAJE — clip con place, dur ≥20s, sin transcript significativo
    has_speech = bool(segments) and any((s.get("text") or "").strip()
                                         for s in segments)
    if place and dur >= 20 and not has_speech:
        moments.append({
            "type": "silencio_paisaje",
            "start_s": 0, "end_s": min(dur, 15),
            "score": 65, "snippet": "",
            "reason": f"wide silencioso en {place}",
        })

    # CONVERSACION — múltiples segments cortos seguidos en mismo clip
    short_segs = [s for s in segments
                  if (s.get("end", 0) - s.get("start", 0)) < 3.5
                  and 2 <= len((s.get("text") or "").split()) <= 10]
    if len(short_segs) >= 3:
        first = short_segs[0]
        last = short_segs[2]
        moments.append({
            "type": "conversacion",
            "start_s": first.get("start", 0),
            "end_s": last.get("end", first.get("start", 0) + 3),
            "score": 60,
            "snippet": (first.get("text") or "").strip()[:60],
            "reason": f"{len(short_segs)} utterances cortas seguidas",
        })

    for seg in segments:
        text = (seg.get("text") or "").strip()
        if not text:
            continue
        low = text.lower()
        sdur = seg.get("end", 0) - seg.get("start", 0)
        wc = len(text.split())

        # RISA
        if any(m in low for m in LAUGH_MARKERS):
            moments.append({
                "type": "risa", "start_s": seg.get("start", 0),
                "end_s": seg.get("end", 0), "score": 80,
                "snippet": text[:60], "reason": "marker de risa en transcript",
            })
            continue

        # WONDER en clip con place — reacción paisaje o emoción llegada
        if any(w in low for w in WONDER) and place:
            kind = "emocion_llegada" if in_last_quartile else "reaccion_paisaje"
            moments.append({
                "type": kind, "start_s": seg.get("start", 0),
                "end_s": seg.get("end", 0),
                "score": 75 if in_last_quartile else 70,
                "snippet": text[:60],
                "reason": f"asombro en {place}" + (" (final del viaje)" if in_last_quartile else ""),
            })
            continue

        # APOLOGY / equivocación
        if any(w in low for w in APOLOGY) and wc <= 8:
            moments.append({
                "type": "equivocacion", "start_s": seg.get("start", 0),
                "end_s": seg.get("end", 0), "score": 50,
                "snippet": text[:60], "reason": "auto-corrección breve",
            })
            continue

        # FATIGUE
        if any(w in low for w in FATIGUE):
            moments.append({
                "type": "cansancio", "start_s": seg.get("start", 0),
                "end_s": seg.get("end", 0), "score": 55,
                "snippet": text[:60], "reason": "expresión de fatiga / clima",
            })
            continue

        # ARRIVAL
        if any(w in low for w in ARRIVAL) and in_last_quartile:
            moments.append({
                "type": "emocion_llegada", "start_s": seg.get("start", 0),
                "end_s": seg.get("end", 0), "score": 80,
                "snippet": text[:60], "reason": "frase de llegada al final del viaje",
            })
            continue

        # FRASE ESPONTÁNEA — corta + emocional sin trigger fuerte
        if 1.0 <= sdur <= 3.5 and 3 <= wc <= 10:
            # Solo cuenta si tiene signos de exclamación o palabras emocionales
            if any(c in text for c in "¡!") or "?" in text or "¿" in text:
                moments.append({
                    "type": "frase_espontanea", "start_s": seg.get("start", 0),
                    "end_s": seg.get("end", 0), "score": 45,
                    "snippet": text[:60], "reason": "utterance corta con emoción",
                })
                continue

        # DUDA — hesitación + audio bajo
        if any(h in low for h in HESITATION) and wc <= 8:
            if audio_mean is None or audio_mean < 30:
                moments.append({
                    "type": "duda", "start_s": seg.get("start", 0),
                    "end_s": seg.get("end", 0), "score": 40,
                    "snippet": text[:60], "reason": "hesitación en momento bajo",
                })
    return [{**m, "clip": name} for m in moments]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    if not pdir.exists():
        print(f"[ERR] {pdir} no existe")
        sys.exit(1)

    out_path = pdir / "work" / "human_moments.json"
    if out_path.exists() and not args.force:
        print(f"[WARN] {out_path.relative_to(PROJ)} ya existe. --force.")
        sys.exit(0)

    inv = load_json(pdir / "work" / "inventory.json") or {"clips": []}
    geocode = load_json(pdir / "work" / "geocode.json") or {}
    intensity_master = load_json(pdir / "work" / "intensity_master.json")
    transcripts = load_transcripts(pdir)

    clips_sorted = sorted(inv.get("clips", []),
                           key=lambda c: parse_dt(c.get("creation_time")) or datetime.max)

    all_moments = []
    for c in clips_sorted:
        name = c.get("name", "")
        stem = name.rsplit(".", 1)[0]
        tr = transcripts.get(stem)
        place = get_place(name, geocode)
        am = audio_mean_for(name, intensity_master)
        lq = is_last_quartile_clip(name, clips_sorted)
        all_moments.extend(detect_in_clip(c, tr, place, am, lq))

    # Dedupe por clip+type+start_s (cercanos): quedarse con mayor score
    deduped = {}
    for m in all_moments:
        key = (m["clip"], m["type"], int(m["start_s"]) // 5)
        if key not in deduped or m["score"] > deduped[key]["score"]:
            deduped[key] = m
    final = sorted(deduped.values(), key=lambda m: -m["score"])[:args.limit]

    for m in final:
        m["start_mmss"] = fmt_mmss(m["start_s"])

    out = {
        "generated_at": datetime.now().isoformat(),
        "viaje": args.viaje,
        "count": len(final),
        "moments": final,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False),
                        encoding="utf-8")
    print(f"[OK] {out_path.relative_to(PROJ)} ({len(final)} momentos)")
    if final:
        print()
        for m in final[:12]:
            print(f"  {m['type']:<20} {m['clip']:<18} @ {m['start_mmss']}  "
                  f"score {m['score']:>3}  {m['snippet'][:40]!r}")


if __name__ == "__main__":
    main()
