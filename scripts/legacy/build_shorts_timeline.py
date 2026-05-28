"""Genera timeline para version SHORTS 60s vertical 9:16 (1080x1920).
Selecciona los 5-7 cuts mas epicos del vlog principal.
"""
import json
from pathlib import Path
WORK = Path(r"C:\Users\Usuario\Videos\video\work")
orient = json.loads((WORK/"orientation_final.json").read_text(encoding='utf-8'))
def rot(name): return bool(orient.get(name, {}).get("final_flip", False))

# 7 cortes de 8-10s cada uno = ~55-60s total
SHORTS_CLIPS = [
    # HOOK: la caida con impacto fuerte
    {"src": "GX022997.MP4", "in": 17, "out": 25, "rotate180": rot("GX022997.MP4"),
     "speed": 0.6,  # slow-mo impacto
     "title": "300 KM EN MOTO", "subtitle": "DE LA MONTAÑA AL MAR",
     "note": "HOOK - caida"},
    # PUEBLOS
    {"src": "GX012987.MP4", "in": 105, "out": 113, "rotate180": rot("GX012987.MP4"),
     "speed": 1.0,
     "pull_quote": "QUE BONITO ESTOS PUEBLITOS",
     "quote_start": 1.0, "quote_end": 5.0,
     "note": "pueblos"},
    # OFFROAD CRUCE PUENTE
    {"src": "GX012989.MP4", "in": 28, "out": 38, "rotate180": rot("GX012989.MP4"),
     "speed": 1.0,
     "pull_quote": "NO SE DONDE ESTAMOS",
     "quote_start": 0.5, "quote_end": 5.0,
     "note": "puente"},
    # POST CAIDA + DEIBY
    {"src": "GX022997.MP4", "in": 83, "out": 91, "rotate180": rot("GX022997.MP4"),
     "speed": 1.0,
     "pull_quote": "SEGUNDA VEZ TE TOCA PISO",
     "quote_start": 1.0, "quote_end": 6.0,
     "note": "post caida"},
    # PASADA RIO EPICA
    {"src": "GX013016.MP4", "in": 364, "out": 374, "rotate180": rot("GX013016.MP4"),
     "speed": 0.8,
     "note": "pasada rio epica"},
    # PLAYA REVEAL
    {"src": "GX013014.MP4", "in": 28, "out": 36, "rotate180": rot("GX013014.MP4"),
     "speed": 1.0,
     "title": "QUEPOS",
     "note": "playa reveal"},
    # OUTRO CIERRE
    {"src": "GX013021.MP4", "in": 0, "out": 8, "rotate180": rot("GX013021.MP4"),
     "speed": 1.0,
     "title": "300 KM", "subtitle": "PURA VIDA",
     "pull_quote": "PURA VIDA",
     "quote_start": 3.0, "quote_end": 7.0,
     "note": "outro"},
]

total_dur = sum((c["out"]-c["in"])/c.get("speed",1.0) for c in SHORTS_CLIPS)

timeline = {
    "version": 3,
    "format": "shorts_9_16",
    "title": "DE LA MONTAÑA AL PACIFICO - Shorts",
    "duration_target_s": round(total_dur, 1),
    "music_tracks": ["09_reveal_mar.mp3"],  # un solo track epic
    "clips": SHORTS_CLIPS,
    "output": "vlog_v3_SHORTS.mp4",
}

out = WORK / "timeline_v3_shorts.json"
out.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding='utf-8')
print(f"Shorts: {len(SHORTS_CLIPS)} clips, {total_dur:.1f}s")
print(f"Guardado: {out}")
