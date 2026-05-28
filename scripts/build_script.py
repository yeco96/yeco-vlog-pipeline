"""Constructor del análisis editorial. Cruza señales y propone scoring por clip.

Inputs (todos en <project>/work/):
  - inventory.json, orientation_cv.json, transcripts_master.json, gps_track.json

Output:
  - script_analysis.json: scoring por clip + quotes destacadas

Uso:
  python scripts/build_script.py projects/<viaje>
  python scripts/build_script.py                            # legacy: work/ ROOT
"""
import os, sys, json, io, re, argparse
from datetime import datetime
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", nargs="?", default=str(PROJ))
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()
WORK = PROJECT_DIR / "work"

def load_json(name):
    p = WORK / name
    if not p.exists(): return None
    return json.loads(p.read_text(encoding='utf-8'))

def main():
    inv = load_json("inventory.json")
    orient = load_json("orientation_cv.json")
    gps = load_json("gps_track.json")
    master = load_json("transcripts_master.json") or {"clips": {}}

    if not inv:
        print("[ERR] inventory.json no existe. Corre inventory.py primero.")
        return

    # 1. Construir tabla unificada
    clips = {}
    for entry in inv["clips"]:
        n = entry["name"]
        clips[n] = {
            "name": n,
            "duration": entry["duration_s"],
            "width": entry["width"],
            "height": entry["height"],
            "fps": entry["fps"],
            "size_mb": entry["size_mb"],
            "creation_time": entry.get("creation_time"),
            "rotation_180": (orient or {}).get(n, {}).get("cv_upside_down", False),
            "gps_pts": (gps or {}).get("clips", {}).get(n, {}).get("points", 0),
            "first_gps": (gps or {}).get("clips", {}).get(n, {}).get("first"),
            "transcript_segments": (master.get("clips", {}).get(n, {}) or {}).get("segments", []),
        }

    # 2. Ordenar cronologicamente (creation_time + chapter inference para GX02/GX03)
    def sort_key(name):
        # GX <chapter:2> <id:4>.MP4  ej GX012986 -> chapter 01, id 2986
        m = re.match(r"GX(\d{2})(\d{4})", name)
        if m:
            chap, vid = int(m.group(1)), int(m.group(2))
            return (vid, chap)  # primero por video id (continuo), despues chapter
        return (9999, 0)
    ordered = sorted(clips.keys(), key=sort_key)

    # 3. Clasificar cada clip por:
    #    a) Tipo (short_filler <30s, normal 30s-3m, long_take >3m)
    #    b) Speech-density (segundos de voz / duracion)
    #    c) Action-rich (heuristica: clip largo + voz minima = riding / paisaje)
    #    d) Conversational (segmentos voz multiples y largos)
    #    e) Standout quotes (frases memorables)

    QUOTABLE_PATTERNS = [
        r"qu[éeé] (bonito|bello|hermoso|lindo|pura vida)",
        r"mir[áa](te|n) (esto|esta|eso|aquello)",
        r"no puedo creer",
        r"increíble",
        r"esto est[áa] (brutal|hermoso|lindo|pesado|jodido)",
        r"ya casi (llegamos|estamos)",
        r"qu[éeé] (suave|cool|chiva)",
        r"pura vida",
        r"diay",
        r"maje|mae",
        r"vamos a (subir|bajar|pasar|cruzar)",
        r"cuidado",
        r"se cay[óo]",
        r"se atasc[óo]",
        r"otra ca[íi]da",
        r"se la jug[óo]",
        r"vale la pena",
    ]
    quote_re = re.compile("|".join(QUOTABLE_PATTERNS), re.IGNORECASE)

    for n, c in clips.items():
        segs = c["transcript_segments"]
        speech_s = sum(s["end"] - s["start"] for s in segs) if segs else 0
        c["speech_density"] = round(speech_s / max(c["duration"], 0.1), 2)
        # Quotables: segmentos cuyo texto matchea patrones memorables
        quotes = []
        for s in segs:
            if quote_re.search(s.get("text", "")):
                quotes.append({"start": s["start"], "end": s["end"], "text": s["text"]})
        c["quotes"] = quotes

        # Tipo
        if c["duration"] < 30:
            c["type"] = "short_filler"
        elif c["duration"] < 180:
            c["type"] = "normal"
        else:
            c["type"] = "long_take"

        # Score importancia (heuristica)
        score = 0
        score += min(len(quotes), 5) * 10            # quotes hasta 5
        score += min(len(segs), 8) * 2               # conversacion
        score += 5 if c["type"] == "long_take" else (2 if c["type"]=="normal" else 0)
        score += 5 if c["gps_pts"] > 100 else 0      # GPS denso = movimiento real
        c["score"] = score

    # 4. Resumen general
    total_dur = sum(c["duration"] for c in clips.values())
    total_speech = sum(c["speech_density"] * c["duration"] for c in clips.values())
    print(f"=== RESUMEN MATERIAL ===")
    print(f"Total clips: {len(clips)}")
    print(f"Duracion total raw: {total_dur/60:.1f} min ({total_dur/3600:.2f} hrs)")
    print(f"Audio con voz: {total_speech/60:.1f} min  ({100*total_speech/total_dur:.1f}%)")
    print(f"Clips rotados 180 (a flip): {sum(1 for c in clips.values() if c['rotation_180'])}")
    print()

    print(f"=== TOP 15 CLIPS POR SCORE ===")
    top = sorted(clips.values(), key=lambda c: -c["score"])[:15]
    for c in top:
        mmss = f"{int(c['duration']//60)}:{int(c['duration']%60):02d}"
        print(f"  [{c['score']:>3}] {c['name']:<14} {mmss:>5}  speech={c['speech_density']:.0%}  quotes={len(c['quotes'])}")
        for q in c["quotes"][:2]:
            print(f"           > \"{q['text'][:80]}\"")
    print()

    # 5. Identificar momentos clave (para hook, intro, climax, outro)
    print(f"=== QUOTES DESTACADAS GLOBALES ===")
    all_quotes = []
    for n, c in clips.items():
        for q in c["quotes"]:
            all_quotes.append((n, q))
    all_quotes.sort(key=lambda x: -len(x[1]["text"]))
    for n, q in all_quotes[:20]:
        print(f"  {n} [{q['start']:.0f}-{q['end']:.0f}s]: {q['text'][:100]}")

    # 6. Guardar guion intermedio
    out = WORK / "script_analysis.json"
    out.write_text(json.dumps({
        "summary": {"total_clips": len(clips), "total_duration_s": total_dur,
                    "speech_seconds": total_speech, "rotated_count": sum(1 for c in clips.values() if c['rotation_180'])},
        "clips_ordered": ordered,
        "clips": clips,
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"\nAnalisis guardado: {out}")

if __name__ == "__main__":
    main()
