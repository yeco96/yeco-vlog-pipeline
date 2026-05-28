"""Build timeline_v3_quepos.json para vlog Día 1 — De Tarrazú a Quepos.

Narrativa: "Entre más abajo más bonito" — ruta bajando de la montaña al Pacífico.
Lugares: Naranjillo → Esquipulas → alzorropanda → Manuel Antonio → Quepos → San Isidro de Tarrazú (regreso).

Target ~12-13 min, 1080p H264 CRF 23.
"""
import json
from pathlib import Path

# === PATH BOILERPLATE (self-contained project) ===
from pathlib import Path as _Path
HERE = _Path(__file__).resolve().parent          # projects/<viaje>/scripts/
PROJECT_DIR = HERE.parent                        # projects/<viaje>/
WORK = PROJECT_DIR / "work"
WORK.mkdir(parents=True, exist_ok=True)
# =================================================



OUT = WORK / "timeline_v3_quepos.json"

clips = [
    # ============ COLD OPEN (0:00-0:25) ============
    {
        "src": "GX013894.MP4", "in": 0, "out": 18, "rotate180": True, "speed": 0.7,
        "act": "cold_open",
        "pull_quote": "ENTRE MAS ABAJO · MAS BONITO",
        "quote_start": 4.0, "quote_end": 22.0,
        "mute_audio": True,
        "note": "Hook poetico - paisaje naturaleza"
    },
    # ============ TITLE / ESTABLECIMIENTO (0:25-0:50) ============
    {
        "src": "GX013888.MP4", "in": 40, "out": 65, "rotate180": True, "speed": 1.0,
        "act": "intro",
        "title": "RUMBO AL PACIFICO",
        "timestamp": "TARRAZU - QUEPOS",
        "stats": "JUNIO 2025",
        "note": "Establishing shot carretera"
    },
    # ============ ACT 1 — LA SALIDA (0:50-2:00) ============
    {
        "src": "GX013881.MP4", "in": 0, "out": 20, "rotate180": True, "speed": 1.0,
        "act": "ch1",
        "title": "LA SALIDA",
        "chapter": "I. La Salida",
        "note": "Bueno, vamos llegando aqui"
    },
    {
        "src": "GX013886.MP4", "in": 0, "out": 30, "rotate180": True, "speed": 1.0,
        "act": "ch1",
        "pull_quote": "ENTRE MAS ABAJO MAS BONITO",
        "quote_start": 5.0, "quote_end": 13.0,
        "note": "frase clave - entre mas abajo mas bonito"
    },
    {
        "src": "GX013886.MP4", "in": 40, "out": 65, "rotate180": True, "speed": 1.0,
        "act": "ch1",
        "pull_quote": "PRIMERA VEZ EN MOTO",
        "quote_start": 8.0, "quote_end": 16.0,
        "note": "siempre he andado en moto pero es la primera vez en moto"
    },
    {
        "src": "GX013889.MP4", "in": 0, "out": 25, "rotate180": True, "speed": 1.0,
        "act": "ch1",
        "pull_quote": "OTRA VEZ VOY A HACER UN VIDEO",
        "quote_start": 2.0, "quote_end": 9.0,
        "note": "otra vez voy a hacer un video por aqui - meta"
    },
    # ============ ACT 2 — CARRETERA / NARANJILLO (2:00-4:00) ============
    {
        "src": "GX013888.MP4", "in": 150, "out": 175, "rotate180": True, "speed": 1.0,
        "act": "ch2",
        "title": "CARRETERA",
        "chapter": "II. Bajando la Montana",
        "pull_quote": "EL CULO MAS ATRAS MEJOR",
        "quote_start": 5.0, "quote_end": 14.0,
        "note": "tecnica bajando, hay que ir mas rapido"
    },
    {
        "src": "GX013888.MP4", "in": 280, "out": 310, "rotate180": True, "speed": 1.0,
        "act": "ch2",
        "note": "carretera media, b-roll cafetales"
    },
    {
        "src": "GX013890.MP4", "in": 120, "out": 150, "rotate180": True, "speed": 1.0,
        "act": "ch2",
        "title": "NARANJILLO",
        "pull_quote": "AQUI EN NARANJILLO",
        "quote_start": 8.0, "quote_end": 15.0,
        "note": "aqui en naranjillo, manzanas de agua"
    },
    {
        "src": "GX013891.MP4", "in": 0, "out": 22, "rotate180": True, "speed": 1.0,
        "act": "ch2",
        "pull_quote": "COMER MANZANAS DE AGUA",
        "quote_start": 3.0, "quote_end": 11.0,
        "note": "para la estrategia, comer manzanas de agua"
    },
    {
        "src": "GX013892.MP4", "in": 85, "out": 115, "rotate180": True, "speed": 1.0,
        "act": "ch2",
        "note": "agua cae en la media calle"
    },
    {
        "src": "GX013891.MP4", "in": 120, "out": 150, "rotate180": True, "speed": 1.0,
        "act": "ch2",
        "note": "b-roll de la carretera continuacion"
    },
    # ============ ACT 3 — ESQUIPULAS + DESCENSO (4:00-5:30) ============
    {
        "src": "GX013895.MP4", "in": 22, "out": 50, "rotate180": True, "speed": 1.0,
        "act": "ch3",
        "title": "ESQUIPULAS",
        "chapter": "III. Esquipulas",
        "pull_quote": "LA PLAZA DE ESQUIPULAS",
        "quote_start": 6.0, "quote_end": 14.0,
        "note": "aqui es la plaza de Esquipulas"
    },
    {
        "src": "GX013896.MP4", "in": 0, "out": 20, "rotate180": True, "speed": 1.0,
        "act": "ch3",
        "pull_quote": "DE AQUI TODO ASFALTO",
        "quote_start": 4.0, "quote_end": 12.0,
        "note": "llegamos a alzorropanda, todo es asfalto"
    },
    # ============ ACT 4 — QUEPOS / MANUEL ANTONIO (5:30-7:30) ============
    {
        "src": "GX013898.MP4", "in": 0, "out": 18, "rotate180": True, "speed": 1.0,
        "act": "ch4",
        "title": "MANUEL ANTONIO",
        "chapter": "IV. Manuel Antonio - Quepos",
        "pull_quote": "PASAMOS AL CENTRO DE QUEPOS",
        "quote_start": 3.0, "quote_end": 12.0,
        "note": "subiendo Manuel Antonio, centro de Quepos"
    },
    {
        "src": "GX013902.MP4", "in": 0, "out": 7, "rotate180": True, "speed": 1.0,
        "act": "ch4",
        "pull_quote": "QUE BONITO",
        "quote_start": 0.5, "quote_end": 5.0,
        "note": "que bonito - corto"
    },
    {
        "src": "GX013903.MP4", "in": 0, "out": 30, "rotate180": True, "speed": 1.0,
        "act": "ch4",
        "note": "b-roll quepos"
    },
    {
        "src": "GX013903.MP4", "in": 120, "out": 150, "rotate180": True, "speed": 1.0,
        "act": "ch4",
        "note": "b-roll quepos continuacion"
    },
    {
        "src": "GX013903.MP4", "in": 180, "out": 215, "rotate180": True, "speed": 1.0,
        "act": "ch4",
        "note": "b-roll Manuel Antonio extended"
    },
    # ============ ACT 5 — DESVIO / REGRESO POR ARRIBA (7:30-9:30) ============
    {
        "src": "GX013905.MP4", "in": 0, "out": 22, "rotate180": True, "speed": 1.0,
        "act": "ch5",
        "title": "DESVIO POR ARRIBA",
        "chapter": "V. Desvio - Regreso",
        "pull_quote": "AQUI NOS DESVIAMOS",
        "quote_start": 4.0, "quote_end": 12.0,
        "note": "media carretera, nos vamos por arriba"
    },
    {
        "src": "GX013906.MP4", "in": 0, "out": 18, "rotate180": True, "speed": 1.0,
        "act": "ch5",
        "pull_quote": "QUE DIA MAS OSCURO",
        "quote_start": 3.0, "quote_end": 11.0,
        "note": "dia oscuro, frio, agarro alergia"
    },
    {
        "src": "GX013909.MP4", "in": 120, "out": 152, "rotate180": True, "speed": 1.0,
        "act": "ch5",
        "title": "SAN ISIDRO DE TARRAZU",
        "pull_quote": "SAN ISIDRO DE TARRAZU",
        "quote_start": 4.0, "quote_end": 14.0,
        "note": "este es el camino normal, vamos a San Isidro"
    },
    # ============ ACT 6 — CAMINO VIEJO (9:30-11:30) ============
    {
        "src": "GX013910.MP4", "in": 0, "out": 25, "rotate180": True, "speed": 1.0,
        "act": "ch6",
        "title": "CAMINO VIEJO",
        "chapter": "VI. Camino Viejo",
        "pull_quote": "ANOS DE NO PASAR POR AQUI",
        "quote_start": 2.0, "quote_end": 12.0,
        "note": "llevo anos de no pasar, 10 y 20"
    },
    {
        "src": "GX013911.MP4", "in": 0, "out": 25, "rotate180": True, "speed": 1.0,
        "act": "ch6",
        "pull_quote": "ESTA BIEN BONITO",
        "quote_start": 5.0, "quote_end": 13.0,
        "note": "ojala este abierto, esta bien bonito"
    },
    {
        "src": "GX013911.MP4", "in": 120, "out": 145, "rotate180": True, "speed": 1.0,
        "act": "ch6",
        "pull_quote": "ESTA BONITO",
        "quote_start": 6.0, "quote_end": 14.0,
        "note": "esta bonito repeticion"
    },
    {
        "src": "GX013912.MP4", "in": 0, "out": 22, "rotate180": True, "speed": 1.0,
        "act": "ch6",
        "note": "haciendo como ocho - regreso continuacion"
    },
    # ============ OUTRO (11:30-12:30) ============
    {
        "src": "GX013888.MP4", "in": 500, "out": 528, "rotate180": True, "speed": 1.0,
        "act": "outro",
        "title": "PURA VIDA",
        "chapter": "VII. Pura Vida",
        "stats": "39 CLIPS · 75 MIN RAW · DE TARRAZU AL PACIFICO",
        "pull_quote": "ENTRE MAS ABAJO MAS BONITO",
        "quote_start": 8.0, "quote_end": 22.0,
        "note": "Outro - callback frase clave"
    },
]


def compute_chapters(clips):
    chapters = []
    cur_time = 0.0
    for c in clips:
        dur_real = c["out"] - c["in"]
        dur_out = dur_real / c.get("speed", 1.0)
        if "chapter" in c:
            chapters.append({"start": round(cur_time, 2), "title": c["chapter"]})
        cur_time += dur_out
    for i, ch in enumerate(chapters):
        ch["end"] = chapters[i+1]["start"] if i+1 < len(chapters) else round(cur_time, 2)
    return chapters, cur_time


chapters, total = compute_chapters(clips)
if chapters and chapters[0]["start"] > 0:
    chapters.insert(0, {"start": 0.0, "end": chapters[0]["start"], "title": "Intro"})

timeline = {
    "version": 3,
    "title": "De Tarrazu a Quepos — Entre Mas Abajo Mas Bonito",
    "duration_target_s": round(total),
    "music_tracks": [
        "03_scenic_inspiration.mp3",     # cold open hook poetico
        "01_intro_adventure.mp3",        # act 1 salida
        "04_midtempo_background.mp3",    # act 2 carretera/naranjillo
        "05_main_alive.mp3",             # act 3 esquipulas
        "09_reveal_mar.mp3",             # act 4 quepos reveal mar/manuel antonio
        "12_regreso_reflective.mp3",     # act 5 desvio regreso
        "06_epic_adventure.mp3",         # act 6 camino viejo
        "11_camping_ambient.mp3",        # outro
    ],
    "chapters": chapters,
    "clips": clips,
    "output": "vlog_v3_Quepos.mp4",
}

OUT.parent.mkdir(exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(timeline, f, ensure_ascii=False, indent=2)

print(f"Timeline: {OUT}")
print(f"Total duracion: {total:.1f}s ({total/60:.1f} min)")
print(f"Total clips: {len(clips)}")
print(f"Chapters: {len(chapters)}")
print()
for ch in chapters:
    mm = int(ch['start']//60); ss = int(ch['start']%60)
    print(f"  {mm}:{ss:02d}  {ch['title']}")