"""Genera un timeline.json proponiendo el guion del vlog.

Estrategia narrativa para Los Santos -> Puriscal -> Quepos:
  1. HOOK (15s): mejor toma del viaje
  2. ACT 1 SALIDA (90s): Los Santos, pueblos, camara echando a andar
  3. ACT 2 CORDILLERA (~3 min): off-road, paisajes, momentos duros
  4. ACT 3 PURISCAL (~2 min): cruce Chires, transicion
  5. ACT 4 DESCENSO (~3 min): bajada Pacifico, "todo se ve montaña tras montaña"
  6. ACT 5 LLEGADA (~2 min): Quepos / playa
  7. OUTRO (45s): teaser + CTA

Cada clip seleccionado:
  - elige rango (in/out) buscando segmento con voz si la hay, sino el medio del clip
  - aplica rotacion segun orientation_cv.json
  - asigna track musical segun acto
"""
import os, sys, json, io, re
from pathlib import Path
from collections import defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# === PATH BOILERPLATE (self-contained project) ===
HERE = Path(__file__).resolve().parent          # projects/montana/scripts/
PROJECT_DIR = HERE.parent                        # projects/montana/
WORK = PROJECT_DIR / "work"
WORK.mkdir(parents=True, exist_ok=True)
# =================================================
RAW = Path(r"C:\Users\Usuario\Videos\video\raw")  # active raw/ at repo root (hardlinks)

def load(p): return json.loads((WORK/p).read_text(encoding='utf-8')) if (WORK/p).exists() else None

def main():
    inv      = load("inventory.json")
    orient   = load("orientation_cv.json") or {}
    geocode  = load("geocode.json") or {}
    master   = load("transcripts_master.json") or {"clips": {}}
    analysis = load("script_analysis.json") or {}

    clips = analysis.get("clips", {})
    if not clips:
        print("[ERR] script_analysis.json sin clips; corre build_script.py primero")
        return

    # Clasificar clips por LUGAR (segun geocode — keys sin .MP4)
    by_place = defaultdict(list)
    for name, c in clips.items():
        gkey = name.replace(".MP4","").replace(".mp4","")
        place = geocode.get(gkey, {}).get("place", "?")
        c["place"] = place
        by_place[place].append(c)

    # Orden cronologico
    def sort_key(name):
        m = re.match(r"GX(\d{2})(\d{4})", name)
        return (int(m.group(2)), int(m.group(1))) if m else (9999, 0)
    chronological = sorted(clips.keys(), key=sort_key)

    # === ESTRATEGIA NARRATIVA POR ACTOS ===
    # Detectar transiciones geograficas (cambio de lugar)
    transitions = []
    last_place = None
    for n in chronological:
        p = clips[n]["place"]
        if p != last_place and p != "?":
            transitions.append((n, p))
            last_place = p

    print(f"=== TRANSICIONES GEOGRAFICAS ({len(transitions)}) ===")
    for n, p in transitions:
        print(f"  {n} -> {p}")
    print()

    # Heuristica: agrupar por acto segun bbox de lugares
    # Acto 1 (Los Santos): San Pablo, San Andres, San Isidro, Santiago, Monterrey
    # Acto 2 (Cordillera): San Gabriel, Mercedes Sur
    # Acto 3 (Puriscal): Chires, Candelarita, Guaitil
    # Acto 4 (Descenso): Naranjito, San Lorenzo, Parrita
    # Acto 5 (Playa): Quepos
    ACT_PLACES = {
        "act1_salida":    {"San Pablo","San Andrés","San Isidro","Santiago","Monterrey","Tarrazú","Dota","San Marcos"},
        "act2_cordillera":{"San Gabriel","Mercedes Sur","Acosta"},
        "act3_puriscal":  {"Chires","Candelarita","Guaitil","Puriscal"},
        "act4_descenso":  {"Naranjito","San Lorenzo","Aguirre"},
        "act5_playa":     {"Parrita","Quepos","Manuel Antonio"},
    }
    def act_of(place):
        for act, pset in ACT_PLACES.items():
            if place in pset: return act
        return "interlude"

    # Agrupar clips por acto en orden cronologico
    by_act = defaultdict(list)
    for n in chronological:
        c = clips[n]
        act = act_of(c["place"])
        by_act[act].append(c)

    print(f"=== CLIPS POR ACTO ===")
    for act in ["act1_salida","act2_cordillera","act3_puriscal","act4_descenso","act5_playa","interlude"]:
        items = by_act.get(act, [])
        total = sum(c["duration"] for c in items)
        print(f"  {act}: {len(items)} clips, {total/60:.1f} min raw")
    print()

    # === SELECCION DE FRAGMENTOS ===
    # Target: 13 min de vlog
    # Reparto: Hook 15s + Act1 90s + Act2 180s + Act3 120s + Act4 180s + Act5 120s + Outro 45s = ~12.5 min
    TARGETS_S = {
        "hook": 15,
        "act1_salida": 90,
        "act2_cordillera": 180,
        "act3_puriscal": 120,
        "act4_descenso": 180,
        "act5_playa": 120,
        "outro": 45,
    }

    def choose_segment(clip, max_sec):
        """Elige el mejor [in,out] del clip con duracion max_sec."""
        segs = clip.get("transcript_segments", [])
        quotes = clip.get("quotes", [])
        if quotes:
            # Centrar en la mejor quote
            q = quotes[0]
            mid = (q["start"]+q["end"])/2
            start = max(0, mid - max_sec/2)
            end = min(clip["duration"], start + max_sec)
            return round(start,2), round(end,2)
        elif segs:
            # Tomar el segmento de voz mas largo y construir ventana alrededor
            best = max(segs, key=lambda s: s["end"]-s["start"])
            mid = (best["start"]+best["end"])/2
            start = max(0, mid - max_sec/2)
            end = min(clip["duration"], start + max_sec)
            return round(start,2), round(end,2)
        else:
            # Sin voz: tomar fragmento del centro del clip (mas estable)
            mid = clip["duration"]/2
            start = max(0, mid - max_sec/2)
            end = min(clip["duration"], start + max_sec)
            return round(start,2), round(end,2)

    timeline_clips = []
    # v1: musica simple, una pista principal cinematica + un intro
    # (en v2 con feedback podemos hacer una asignacion por acto con crossfades)
    music_assignment = {
        "hook":          "01_intro_adventure.mp3",
        "act1_salida":   "01_intro_adventure.mp3",
        "act2_cordillera":"05_main_alive.mp3",
        "act3_puriscal": "05_main_alive.mp3",
        "act4_descenso": "05_main_alive.mp3",
        "act5_playa":    "05_main_alive.mp3",
        "outro":         "06_epic_adventure.mp3",
    }

    # HOOK: la mejor toma absoluta (score mas alto)
    top_clip = max(clips.values(), key=lambda c: c["score"])
    s, e = choose_segment(top_clip, TARGETS_S["hook"])
    timeline_clips.append({
        "src": top_clip["name"],
        "in": s, "out": e,
        "rotate180": bool(top_clip["rotation_180"]),
        "act": "hook",
        "title": "",
        "note": f"HOOK - top score {top_clip['score']}",
    })

    # Cada acto: seleccionar los 2-4 mejores clips de ese acto y dividir el target
    PLACE_TITLES = {
        "act1_salida":   "LOS SANTOS",
        "act2_cordillera":"CORDILLERA",
        "act3_puriscal": "PURISCAL",
        "act4_descenso": "DESCENSO PACIFICO",
        "act5_playa":    "QUEPOS",
    }
    for act in ["act1_salida","act2_cordillera","act3_puriscal","act4_descenso","act5_playa"]:
        candidates = sorted(by_act.get(act, []), key=lambda c: -c["score"])
        # Limit: 4 clips por acto maximo (cortes mas dinamicos)
        chosen = candidates[:4] if candidates else []
        if not chosen:
            print(f"  [WARN] {act} sin clips disponibles")
            continue
        target = TARGETS_S[act]
        per_clip = target / len(chosen)
        first_in_act = True
        for c in chosen:
            s, e = choose_segment(c, per_clip)
            timeline_clips.append({
                "src": c["name"],
                "in": s, "out": e,
                "rotate180": bool(c["rotation_180"]),
                "act": act,
                "title": PLACE_TITLES.get(act, "") if first_in_act else "",
                "note": f"{c['place']} | score {c['score']} | speech {c['speech_density']:.0%}",
            })
            first_in_act = False

    # OUTRO: tomar un clip corto del final cronologico
    outro_candidates = [clips[n] for n in chronological[-10:]]
    outro = max(outro_candidates, key=lambda c: c["score"]) if outro_candidates else None
    if outro:
        s, e = choose_segment(outro, TARGETS_S["outro"])
        timeline_clips.append({
            "src": outro["name"],
            "in": s, "out": e,
            "rotate180": bool(outro["rotation_180"]),
            "act": "outro",
            "title": "PROXIMO VIAJE...",
            "note": f"OUTRO - {outro['place']}",
        })

    # === BUILD TIMELINE JSON ===
    total_dur = sum(c["out"]-c["in"] for c in timeline_clips)
    music_set = []
    for c in timeline_clips:
        m = music_assignment.get(c["act"])
        if m and m not in music_set:
            music_set.append(m)

    timeline = {
        "version": 1,
        "title": "Los Santos a Quepos - Vlog Moto",
        "duration_target_s": int(sum(TARGETS_S.values())),
        "duration_actual_s": round(total_dur, 1),
        "music_tracks": music_set,
        "clips": timeline_clips,
        "output": "vlog_LosSantos_Quepos_v1.mp4",
    }

    out_path = WORK / "timeline.json"
    out_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding='utf-8')

    print(f"=== TIMELINE PROPUESTO ===")
    print(f"  Clips: {len(timeline_clips)}")
    print(f"  Duracion total: {total_dur/60:.1f} min ({total_dur:.0f}s)")
    print(f"  Target: {sum(TARGETS_S.values())/60:.1f} min")
    print(f"  Music tracks: {len(music_set)}")
    print()
    print(f"=== DESGLOSE ===")
    for c in timeline_clips:
        d = c["out"]-c["in"]
        title = c.get("title","")
        title_str = f"  [{title}]" if title else ""
        rot = " R" if c["rotate180"] else ""
        print(f"  {c['act']:<16} {c['src']:<14} {c['in']:>6.1f}-{c['out']:>6.1f} ({d:>4.1f}s){rot}{title_str}")
        print(f"    {c.get('note','')}")
    print()
    print(f"Timeline guardado: {out_path}")

if __name__ == "__main__":
    main()
