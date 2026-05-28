"""Build timeline_v3.json para vlog Providencia de Dota.

Estructura:
- Cold open: blur GX013973 con título "PROVIDENCIA DE DOTA"
- Act 1 La Salida (Copey, 8:15 AM, presentación grupo)
- Act 2 Carretera (jeep apoyo, paisaje pedregoso, Nacho)
- Act 3 El Encuentro (taller, "Vamos al cielo")
- Act 4 Trail técnico (cabaña, padrón, barranco 100m)
- Act 5 Climax (cuidado choca x14 + "la llanta no se jode")
- Act 6 Cambio de Plan (Dei, Nacho mula, neblina, bajamos)
- Outro (foto grupal + stats)

Target ~12-13 min, 1080p H264 CRF 23, LUT yecoCR, fonts Bebas/Anton, audio -16 LUFS.
"""
import json
from pathlib import Path

# === PATH BOILERPLATE (self-contained project) ===
HERE = Path(__file__).resolve().parent          # projects/<viaje>/scripts/
PROJECT_DIR = HERE.parent                        # projects/<viaje>/
WORK = PROJECT_DIR / "work"
WORK.mkdir(parents=True, exist_ok=True)
# =================================================

OUT = WORK / "timeline_v3.json"

clips = [
    # ============ COLD OPEN (0:00-0:25) ============
    {
        "src": "GX013973.MP4", "in": 25, "out": 38, "rotate180": True, "speed": 0.55,
        "act": "cold_open",
        "pull_quote": "PROVIDENCIA DE DOTA",
        "quote_start": 3.0, "quote_end": 18.0,
        "mute_audio": True,
        "note": "Blur extremo + silencio. Pull-quote como title hook."
    },
    # ============ VISTA INTRO (0:25-0:50) ============
    {
        "src": "GX013968.MP4", "in": 38, "out": 60, "rotate180": True, "speed": 0.9,
        "act": "intro_vista",
        "title": "COPEY DE DOTA",
        "timestamp": "COPEY DE DOTA · 2000M",
        "stats": "ZONA 7 y 27",
        "note": "Establishing shot del valle"
    },
    # ============ ACT 1 — LA SALIDA (0:50-2:00) ============
    {
        "src": "GX013941.MP4", "in": 0, "out": 18, "rotate180": True, "speed": 1.0,
        "act": "ch1",
        "title": "LA SALIDA",
        "chapter": "I. La Salida",
        "pull_quote": "VIAJACITO RECREATIVO",
        "quote_start": 7.0, "quote_end": 14.0,
        "note": "hoy vamos para providencia, zona 7 y 27"
    },
    {
        "src": "GX013944.MP4", "in": 0, "out": 14, "rotate180": True, "speed": 1.0,
        "act": "ch1",
        "note": "vamos saliendo"
    },
    {
        "src": "GX013945.MP4", "in": 0, "out": 22, "rotate180": True, "speed": 1.0,
        "act": "ch1",
        "pull_quote": "DEMASIADO SALIR CON TANTA GENTE",
        "quote_start": 5.0, "quote_end": 13.0,
        "note": "son las 8 y 15"
    },
    # ============ ACT 2 — CARRETERA (2:00-4:30) ============
    {
        "src": "GX013947.MP4", "in": 0, "out": 24, "rotate180": True, "speed": 1.0,
        "act": "ch2",
        "title": "RUMBO A COPEY",
        "chapter": "II. Carretera",
        "pull_quote": "QUE BONITO · NO CONOCIA YO",
        "quote_start": 4.0, "quote_end": 12.0,
        "note": "esto es parte del camino"
    },
    {
        "src": "GX013961.MP4", "in": 30, "out": 60, "rotate180": True, "speed": 1.0,
        "act": "ch2",
        "note": "POV desde cabina 4x4 / vehículo apoyo, paisaje montaña"
    },
    {
        "src": "GX013949.MP4", "in": 144, "out": 168, "rotate180": True, "speed": 1.0,
        "act": "ch2",
        "pull_quote": "LLENO SIEMPRE DE PIEDRAS",
        "quote_start": 6.0, "quote_end": 14.0,
        "note": "pedregoso que bonito"
    },
    {
        "src": "GX013950.MP4", "in": 12, "out": 32, "rotate180": True, "speed": 1.0,
        "act": "ch2",
        "title": "JEEP DE APOYO",
        "note": "La Jeep esta mau"
    },
    {
        "src": "GX013951.MP4", "in": 0, "out": 16, "rotate180": True, "speed": 1.0,
        "act": "ch2",
        "pull_quote": "ESTO ES LA ZORTI",
        "quote_start": 2.0, "quote_end": 9.0,
        "note": "introduce la Zorti (lugar)"
    },
    {
        "src": "GX013949.MP4", "in": 335, "out": 355, "rotate180": True, "speed": 1.0,
        "act": "ch2",
        "pull_quote": "EL CANAZO DE NACHO",
        "quote_start": 5.0, "quote_end": 12.0,
        "note": "le anda picando el culo a Nacho"
    },
    # ============ ACT 3 — LLEGADA + LOCALES (4:30-6:30) ============
    {
        "src": "GX013966.MP4", "in": 0, "out": 19, "rotate180": True, "speed": 1.0,
        "act": "ch3",
        "title": "EN EL TALLER",
        "chapter": "III. El Encuentro",
        "pull_quote": "PON UNA FOTO AQUI",
        "quote_start": 4.0, "quote_end": 12.0,
        "note": "vengan todos pon una foto en el taller"
    },
    {
        "src": "GX013969.MP4", "in": 0, "out": 18, "rotate180": True, "speed": 1.0,
        "act": "ch3",
        "note": "muchas gracias, cual es su nombre"
    },
    {
        "src": "GX013969.MP4", "in": 55, "out": 80, "rotate180": True, "speed": 0.9,
        "act": "ch3",
        "title": "VAMOS AL CIELO",
        "pull_quote": "VAMOS AL CIELO",
        "quote_start": 6.0, "quote_end": 18.0,
        "note": "frase epica - cierre Act 3"
    },
    {
        "src": "GX013968.MP4", "in": 65, "out": 88, "rotate180": True, "speed": 1.0,
        "act": "ch3",
        "note": "Vista panorámica del valle desde mirador"
    },
    # ============ ACT 4 — TRAIL TECNICO (6:30-9:00) ============
    {
        "src": "GX013970.MP4", "in": 138, "out": 168, "rotate180": True, "speed": 1.0,
        "act": "ch4",
        "title": "EL TRAIL",
        "chapter": "IV. Trail Tecnico",
        "pull_quote": "MUCHA VUELTA Y ROSCA",
        "quote_start": 12.0, "quote_end": 20.0,
        "note": "la cabaña arriba vuelta y rosca"
    },
    {
        "src": "GX013971.MP4", "in": 75, "out": 100, "rotate180": True, "speed": 1.0,
        "act": "ch4",
        "pull_quote": "SE VA A BATALLAR",
        "quote_start": 8.0, "quote_end": 15.0,
        "note": "que habra ahi, batallar con la moto"
    },
    {
        "src": "GX013971.MP4", "in": 130, "out": 154, "rotate180": True, "speed": 1.0,
        "act": "ch4",
        "title": "EL BARRANCO",
        "pull_quote": "HAY UN PADRON",
        "quote_start": 6.0, "quote_end": 13.0,
        "note": "hay un padron en esa hoja"
    },
    {
        "src": "GX013971.MP4", "in": 175, "out": 202, "rotate180": True, "speed": 1.0,
        "act": "ch4",
        "pull_quote": "100 METROS DE BARRANCO",
        "quote_start": 8.0, "quote_end": 18.0,
        "note": "100 metros barranco - tension peak"
    },
    {
        "src": "GX013970.MP4", "in": 420, "out": 448, "rotate180": True, "speed": 1.0,
        "act": "ch4",
        "note": "trail puro, mucha vuelta"
    },
    {
        "src": "GX013962.MP4", "in": 230, "out": 258, "rotate180": True, "speed": 1.0,
        "act": "ch4",
        "title": "RUMBO AL MIRADOR",
        "note": "subida pre-climax, paisaje montaña"
    },
    # ============ ACT 5 — CLIMAX (9:00-10:45) ============
    {
        "src": "GX013962.MP4", "in": 555, "out": 600, "rotate180": True, "speed": 1.0,
        "act": "climax",
        "title": "CUIDADO CHOCA",
        "chapter": "V. Cuidado Choca",
        "pull_quote": "CUIDADO CHOCA",
        "quote_start": 18.0, "quote_end": 32.0,
        "stats": "EL MOMENTO MAS TENSO",
        "note": "9:15-10:00 cuidado choca x14 - climax bloque completo"
    },
    {
        "src": "GX013962.MP4", "in": 600, "out": 622, "rotate180": True, "speed": 1.0,
        "act": "climax",
        "pull_quote": "LA LLANTA NO SE JODE",
        "quote_start": 4.0, "quote_end": 13.0,
        "note": "10:00-10:22 ah la llanta no se jode (alivio)"
    },
    # ============ ACT 6 — CAMBIO DE PLAN (10:45-12:30) ============
    {
        "src": "GX023962.MP4", "in": 0, "out": 28, "rotate180": True, "speed": 1.0,
        "act": "ch6",
        "title": "CAMBIO DE PLAN",
        "chapter": "VI. Cambio de Plan",
        "pull_quote": "IGUAL NO ESTA LLOVIENDO",
        "quote_start": 6.0, "quote_end": 14.0,
        "note": "Dei no se, cambiamos aqui, igual no esta lloviendo"
    },
    {
        "src": "GX023962.MP4", "in": 42, "out": 65, "rotate180": True, "speed": 1.0,
        "act": "ch6",
        "pull_quote": "NACHO SE FUE A DECIR",
        "quote_start": 9.0, "quote_end": 16.0,
        "note": "Nacho se fue a decir a los mas de la mula"
    },
    {
        "src": "GX023962.MP4", "in": 75, "out": 100, "rotate180": True, "speed": 1.0,
        "act": "ch6",
        "pull_quote": "ESTO NO SUENA",
        "quote_start": 12.0, "quote_end": 18.0,
        "note": "preocupacion del bike, esto no suena"
    },
    {
        "src": "GX013979.MP4", "in": 3, "out": 19, "rotate180": True, "speed": 0.9,
        "act": "ch6",
        "title": "NEBLINA",
        "note": "neblina densa"
    },
    {
        "src": "GX023962.MP4", "in": 114, "out": 124, "rotate180": True, "speed": 1.0,
        "act": "ch6",
        "pull_quote": "VAMOS · BAJAMOS DE AQUI",
        "quote_start": 1.0, "quote_end": 8.0,
        "note": "vamos bajamos de aqui (decision)"
    },
    # ============ OUTRO (12:30-13:15) ============
    {
        "src": "GX013962.MP4", "in": 258, "out": 280, "rotate180": True, "speed": 1.0,
        "act": "outro",
        "title": "PURA VIDA",
        "chapter": "VII. Pura Vida",
        "stats": "54 CLIPS · 84 MIN RAW · COPEY DE DOTA · 5+ RIDERS",
        "note": "Vista mirador final - grupo en parada panoramica"
    },
    {
        "src": "GX013966.MP4", "in": 5, "out": 18, "rotate180": True, "speed": 0.85,
        "act": "outro",
        "pull_quote": "SI MAMI · SIN LLUVIA SI",
        "quote_start": 4.0, "quote_end": 13.0,
        "note": "callback foto grupal"
    },
]


# Calculate accumulated time per clip output and build chapters dynamically
def compute_chapters(clips):
    """Walk clips and emit chapter markers at clip boundaries where chapter field is set."""
    chapters = []
    cur_time = 0.0
    for c in clips:
        dur_real = c["out"] - c["in"]
        dur_out = dur_real / c.get("speed", 1.0)
        if "chapter" in c:
            chapters.append({"start": round(cur_time, 2), "title": c["chapter"]})
        cur_time += dur_out
    # Now set end times
    for i, ch in enumerate(chapters):
        ch["end"] = chapters[i+1]["start"] if i+1 < len(chapters) else round(cur_time, 2)
    return chapters, cur_time


chapters, total = compute_chapters(clips)

# Add a synthetic "0:00 Intro" chapter if not first
if chapters and chapters[0]["start"] > 0:
    intro = {"start": 0.0, "end": chapters[0]["start"], "title": "Intro"}
    chapters.insert(0, intro)

timeline = {
    "version": 3,
    "title": "Providencia de Dota — Vamos al Cielo",
    "duration_target_s": round(total),
    # Music selection: dramatic→intro→midtempo→inspiration→adventure→climax→reflective→ambient
    "music_tracks": [
        "07_caida_dramatic.mp3",        # cold open
        "01_intro_adventure.mp3",       # act 1 salida
        "04_midtempo_background.mp3",   # act 2 carretera
        "03_scenic_inspiration.mp3",    # act 3 llegada
        "06_epic_adventure.mp3",        # act 4 trail
        "02_epic_climax.mp3",           # act 5 climax
        "12_regreso_reflective.mp3",    # act 6 descenso
        "11_camping_ambient.mp3",       # outro
    ],
    "chapters": chapters,
    "clips": clips,
    "output": "vlog_v3_Providencia.mp4",
}

OUT.parent.mkdir(exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(timeline, f, ensure_ascii=False, indent=2)

print(f"Timeline: {OUT}")
print(f"Total duracion: {total:.1f}s ({total/60:.1f} min)")
print(f"Total clips: {len(clips)}")
print(f"Chapters: {len(chapters)}")
print()
print("CHAPTERS:")
for ch in chapters:
    mm = int(ch['start']//60); ss = int(ch['start']%60)
    print(f"  {mm}:{ss:02d}  {ch['title']}")
