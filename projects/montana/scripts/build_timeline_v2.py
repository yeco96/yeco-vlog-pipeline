"""Timeline v2 con cambios pedidos por usuario:
  1. Orden cronologico real (por creation_time + chapter)
  2. INTRO EPICO con 6-7 cuts de los mejores momentos (~20s)
  3. Incluye la CAIDA (GX022997 ~70-95s)
  4. EXCLUYE GX033020 segs 0-260 (segun usuario, ese fragmento no le gusto)
"""
import json
from pathlib import Path

# === PATH BOILERPLATE (self-contained project) ===
HERE = Path(__file__).resolve().parent          # projects/montana/scripts/
PROJECT_DIR = HERE.parent                        # projects/montana/
WORK = PROJECT_DIR / "work"
WORK.mkdir(parents=True, exist_ok=True)
# =================================================

inv = json.loads((WORK/"inventory.json").read_text(encoding='utf-8'))
orient = json.loads((WORK/"orientation_final.json").read_text(encoding='utf-8'))

def rot(name):
    return bool(orient.get(name, {}).get("final_flip", False))

# === INTRO EPICO (6 cuts rapidos, ~22s) ===
# Mostrar lo mejor del viaje en montage
intro = [
    # Reveal MAR/MONTANA - frase mas memorable
    {"src": "GX012994.MP4", "in": 5.0,  "out": 9.0,  "rotate180": rot("GX012994.MP4"),
     "act": "intro", "title": "", "subtitle": "", "note": "INTRO 1/6 - vista mar montana"},
    # Pueblo bonito - frase opening del canal
    {"src": "GX012987.MP4", "in": 0.5,  "out": 4.5,  "rotate180": rot("GX012987.MP4"),
     "act": "intro", "title": "", "subtitle": "", "note": "INTRO 2/6 - que bonito pueblos"},
    # Off-road accion - GX012996 con accion
    {"src": "GX012996.MP4", "in": 250,  "out": 254,  "rotate180": rot("GX012996.MP4"),
     "act": "intro", "title": "", "subtitle": "", "note": "INTRO 3/6 - cordillera offroad"},
    # CAIDA o reaccion - GX022997 momento mas dramatico
    {"src": "GX022997.MP4", "in": 76,   "out": 80,   "rotate180": rot("GX022997.MP4"),
     "act": "intro", "title": "", "subtitle": "", "note": "INTRO 4/6 - momento caida"},
    # PLAYA reveal - una de las primeras vistas de Quepos
    {"src": "GX013014.MP4", "in": 30,   "out": 33,   "rotate180": rot("GX013014.MP4"),
     "act": "intro", "title": "", "subtitle": "", "note": "INTRO 5/6 - playa Quepos"},
    # FRASE FINAL como teaser
    {"src": "GX013021.MP4", "in": 0.5,  "out": 4.0,  "rotate180": rot("GX013021.MP4"),
     "act": "intro", "title": "", "subtitle": "", "note": "INTRO 6/6 - 300km pura vida (teaser)"},
]

# === ACTO 1: SALIDA LOS SANTOS (08:44-10:14) ===
# San Isidro -> San Pablo -> San Andres -> Monterrey -> San Gabriel
act1 = [
    {"src": "GX012969.MP4", "in": 0,    "out": 15,   "rotate180": rot("GX012969.MP4"),
     "act": "act1", "title": "LOS SANTOS", "subtitle": "8:53 AM", "note": "Salida San Isidro"},
    {"src": "GX012972.MP4", "in": 0,    "out": 12,   "rotate180": rot("GX012972.MP4"),
     "act": "act1", "title": "", "subtitle": "", "note": "Monterrey - apenas empezando"},
    {"src": "GX012975.MP4", "in": 50,   "out": 65,   "rotate180": rot("GX012975.MP4"),
     "act": "act1", "title": "SAN GABRIEL", "subtitle": "9:33 AM", "note": "San Gabriel"},
]

# === ACTO 2: CRUZANDO LA CORDILLERA (10:18-11:00) ===
# San Gabriel -> Guaitil -> Santiago, con la frase memorable de los pueblitos
act2 = [
    {"src": "GX012986.MP4", "in": 60,   "out": 95,   "rotate180": rot("GX012986.MP4"),
     "act": "act2", "title": "CORDILLERA", "subtitle": "Hacia Puriscal", "note": "San Gabriel - exploration"},
    {"src": "GX012987.MP4", "in": 0,    "out": 30,   "rotate180": rot("GX012987.MP4"),
     "act": "act2", "title": "", "subtitle": "", "note": "qué bonito estos pueblitos"},
    {"src": "GX012988.MP4", "in": 20,   "out": 50,   "rotate180": rot("GX012988.MP4"),
     "act": "act2", "title": "", "subtitle": "", "note": "Guaitil - haciendo mas feo el camino, lo bonito"},
]

# === ACTO 3: LA CAIDA (11:08-11:30) ===
# Mercedes Sur / Candelarita - momento dramatico
act3 = [
    {"src": "GX012994.MP4", "in": 0,    "out": 22,   "rotate180": rot("GX012994.MP4"),
     "act": "act3", "title": "", "subtitle": "", "note": "vista mar y montanas"},
    # La caida y reaccion
    {"src": "GX022997.MP4", "in": 60,   "out": 100,  "rotate180": rot("GX022997.MP4"),
     "act": "act3", "title": "LA CAIDA", "subtitle": "Mercedes Sur", "note": "Caida + ay no no + ay ma"},
    {"src": "GX012996.MP4", "in": 515,  "out": 560,  "rotate180": rot("GX012996.MP4"),
     "act": "act3", "title": "", "subtitle": "", "note": "la vez que se cayo un compa - reflection"},
]

# === ACTO 4: PURISCAL (12:24-13:47) ===
# Chires + centro de Puriscal
act4 = [
    {"src": "GX012990.MP4", "in": 148,  "out": 175,  "rotate180": rot("GX012990.MP4"),
     "act": "act4", "title": "PURISCAL", "subtitle": "Centro - 12:00 PM", "note": "vamos a pasar por el centro"},
    {"src": "GX012991.MP4", "in": 0,    "out": 30,   "rotate180": rot("GX012991.MP4"),
     "act": "act4", "title": "", "subtitle": "", "note": "foto a las motos en la iglesia"},
    {"src": "GX013001.MP4", "in": 80,   "out": 130,  "rotate180": rot("GX013001.MP4"),
     "act": "act4", "title": "", "subtitle": "", "note": "Chires - despues de Puriscal"},
    {"src": "GX013004.MP4", "in": 60,   "out": 90,   "rotate180": rot("GX013004.MP4"),
     "act": "act4", "title": "", "subtitle": "", "note": "Chires - off-road continuation"},
]

# === ACTO 5: BAJADA AL PACIFICO (14:12-16:11) ===
# Parrita -> Quepos (la PLAYA)
act5 = [
    {"src": "GX013009.MP4", "in": 580,  "out": 620,  "rotate180": rot("GX013009.MP4"),
     "act": "act5", "title": "DESCENSO PACIFICO", "subtitle": "Parrita - 2:30 PM", "note": "Bajada"},
    {"src": "GX013014.MP4", "in": 140,  "out": 175,  "rotate180": rot("GX013014.MP4"),
     "act": "act5", "title": "QUEPOS", "subtitle": "El mar", "note": "Quepos - llegando"},
    {"src": "GX013012.MP4", "in": 300,  "out": 330,  "rotate180": rot("GX013012.MP4"),
     "act": "act5", "title": "", "subtitle": "", "note": "Parrita - segundo pase"},
]

# === ACTO 6: REGRESO (Dia 2: 10:10-11:29) ===
# Naranjito (Day 2 morning) -> San Lorenzo -> home
# OJO: usuario pidio EXCLUIR GX033020 [0-260s]. Lo uso desde 260s en adelante.
act6 = [
    {"src": "GX013019.MP4", "in": 170,  "out": 215,  "rotate180": rot("GX013019.MP4"),
     "act": "act6", "title": "REGRESO", "subtitle": "Día 2 - 10:13 AM", "note": "ayer salimos tempranos"},
    {"src": "GX013020.MP4", "in": 100,  "out": 140,  "rotate180": rot("GX013020.MP4"),
     "act": "act6", "title": "", "subtitle": "", "note": "subida de regreso"},
    {"src": "GX033020.MP4", "in": 280,  "out": 320,  "rotate180": rot("GX033020.MP4"),
     "act": "act6", "title": "", "subtitle": "", "note": "GX033020 DESPUES de 4:20 (usuario excluyo 0-260s)"},
]

# === OUTRO ===
outro = [
    {"src": "GX013021.MP4", "in": 0,    "out": 11,   "rotate180": rot("GX013021.MP4"),
     "act": "outro", "title": "300 KM", "subtitle": "PURA VIDA", "note": "Cierre - 300km y ya en casa"},
]

# Ensamblar
all_clips = intro + act1 + act2 + act3 + act4 + act5 + act6 + outro

total_dur = sum(c["out"]-c["in"] for c in all_clips)
print(f"Total clips: {len(all_clips)}")
print(f"Duracion total: {total_dur:.1f}s ({total_dur/60:.1f} min)")
print()
print(f"=== ESTRUCTURA ===")
acts_summary = {}
for c in all_clips:
    a = c["act"]
    acts_summary.setdefault(a, []).append(c["out"]-c["in"])
for a, durs in acts_summary.items():
    print(f"  {a:<10}: {len(durs)} clips, {sum(durs):.1f}s ({sum(durs)/60:.1f} min)")

timeline = {
    "version": 2,
    "title": "Los Santos a Quepos - Vlog Moto v2",
    "duration_total_s": round(total_dur, 1),
    "music_tracks": ["01_intro_adventure.mp3", "05_main_alive.mp3", "06_epic_adventure.mp3"],
    "clips": all_clips,
    "output": "vlog_LosSantos_Quepos_v2.mp4",
}
(WORK/"timeline_v2.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding='utf-8')
print(f"\nTimeline v2: {WORK/'timeline_v2.json'}")
print()
print("=== TIMELINE ===")
cursor = 0
for c in all_clips:
    d = c["out"]-c["in"]
    title = f" [{c['title']}]" if c.get("title") else ""
    rot_str = " ROT" if c["rotate180"] else ""
    print(f"  t={cursor/60:>4.1f}m  {c['src']:<14}  {c['in']:>6.1f}-{c['out']:>6.1f} ({d:>4.1f}s){rot_str}{title}")
    print(f"             > {c['note']}")
    cursor += d
