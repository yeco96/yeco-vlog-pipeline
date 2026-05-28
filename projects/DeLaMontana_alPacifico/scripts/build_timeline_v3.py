"""Timeline v3 — Guion C+ "DE LA MONTAÑA AL PACÍFICO"
Aplica Tier 1+2+3 mejoras seleccionadas por el usuario.
Usa quotes EXACTOS del large-v3 + cross-reference con anotaciones manuales.
"""
import json
from pathlib import Path

# === PATH BOILERPLATE (self-contained project) ===
HERE = Path(__file__).resolve().parent          # projects/montana/scripts/
PROJECT_DIR = HERE.parent                        # projects/montana/
WORK = PROJECT_DIR / "work"
WORK.mkdir(parents=True, exist_ok=True)
# =================================================
orient = json.loads((WORK/"orientation_final.json").read_text(encoding='utf-8'))

def rot(name):
    return bool(orient.get(name, {}).get("final_flip", False))

# CLIPS - cada uno con todos los campos posibles:
#   src, in, out, rotate180, speed, title, timestamp, pull_quote, quote_start, quote_end,
#   stats, mute_audio, fade_out, music_idx (cual track), chapter (nombre del capitulo YouTube)

CLIPS = [
    # ═════════════════════════════════════════════════════════════
    # COLD OPEN (0-6s) — caida sin contexto, music drop, corte negro
    # ═════════════════════════════════════════════════════════════
    {"src": "GX022997.MP4", "in": 18, "out": 24, "rotate180": rot("GX022997.MP4"),
     "speed": 0.65, "act": "cold_open",
     "stats": "", "note": "COLD OPEN - impacto caida, speed ramp 0.65x"},

    # ═════════════════════════════════════════════════════════════
    # INTRO MONTAJE (6-28s) — Question hook + 6 cuts epicos
    # ═════════════════════════════════════════════════════════════
    {"src": "GX012994.MP4", "in": 5,  "out": 9, "rotate180": rot("GX012994.MP4"),
     "speed": 1.0, "act": "intro",
     "title": "DE LA MONTAÑA AL PACIFICO",
     "note": "INTRO 1/6 - vista carretera con question hook"},

    {"src": "GX012987.MP4", "in": 2,  "out": 5.5, "rotate180": rot("GX012987.MP4"),
     "speed": 1.0, "act": "intro",
     "note": "INTRO 2/6 - pueblos puriscal"},

    {"src": "GX012988.MP4", "in": 75, "out": 78, "rotate180": rot("GX012988.MP4"),
     "speed": 1.0, "act": "intro",
     "note": "INTRO 3/6 - offroad punto importante"},

    {"src": "GX022997.MP4", "in": 60, "out": 63.5, "rotate180": rot("GX022997.MP4"),
     "speed": 1.0, "act": "intro",
     "note": "INTRO 4/6 - momento post caida"},

    {"src": "GX013016.MP4", "in": 366, "out": 370, "rotate180": rot("GX013016.MP4"),
     "speed": 1.0, "act": "intro",
     "note": "INTRO 5/6 - pasada de rio epica"},

    {"src": "GX013014.MP4", "in": 30, "out": 33, "rotate180": rot("GX013014.MP4"),
     "speed": 1.0, "act": "intro",
     "note": "INTRO 6/6 - llegada playa"},

    # ═════════════════════════════════════════════════════════════
    # CAPITULO I - LA SALIDA (~28-50s)
    # ═════════════════════════════════════════════════════════════
    {"src": "GX012969.MP4", "in": 0,  "out": 20, "rotate180": rot("GX012969.MP4"),
     "speed": 1.0, "act": "ch1_salida",
     "title": "LOS SANTOS", "timestamp": "8:53 AM",
     "chapter": "I. La Salida",
     "note": "Toma de cara Yeco - intro real"},

    # ═════════════════════════════════════════════════════════════
    # CAPITULO II - ENTRANDO AL OFFROAD (~50-90s)
    # ═════════════════════════════════════════════════════════════
    {"src": "GX012972.MP4", "in": 0,  "out": 15, "rotate180": rot("GX012972.MP4"),
     "speed": 1.0, "act": "ch2_offroad",
     "title": "EL DESVIO", "timestamp": "9:24 AM",
     "chapter": "II. El Desvio al Offroad",
     "pull_quote": "YA NOS SALIMOS DEL ASFALTO",
     "quote_start": 1.5, "quote_end": 6.0,
     "note": "Inicio del lastre"},

    {"src": "GX012974.MP4", "in": 10, "out": 30, "rotate180": rot("GX012974.MP4"),
     "speed": 1.0, "act": "ch2_offroad",
     "pull_quote": "PERDIDOS · VIENDO EL MAPA",
     "quote_start": 1.0, "quote_end": 5.0,
     "note": "Perdidos viendo mapa - momento de duda"},

    # ═════════════════════════════════════════════════════════════
    # CAPITULO III - LA CORDILLERA (~90-180s)
    # ═════════════════════════════════════════════════════════════
    {"src": "GX012987.MP4", "in": 105, "out": 135, "rotate180": rot("GX012987.MP4"),
     "speed": 1.0, "act": "ch3_cordillera",
     "title": "LA CORDILLERA", "timestamp": "10:22 AM",
     "chapter": "III. Cruzando la Cordillera",
     "pull_quote": "QUE BONITO ESTOS PUEBLITOS · TAN SANO",
     "quote_start": 2.0, "quote_end": 8.0,
     "note": "que bonito estos pueblitos"},

    {"src": "GX012988.MP4", "in": 60, "out": 100, "rotate180": rot("GX012988.MP4"),
     "speed": 1.0, "act": "ch3_cordillera",
     "stats": "1,400 MSNM",
     "note": "punto importante + cruce puente"},

    {"src": "GX012988.MP4", "in": 120, "out": 145, "rotate180": rot("GX012988.MP4"),
     "speed": 1.0, "act": "ch3_cordillera",
     "pull_quote": "PUENTE NEGRO SE LLAMA AQUI",
     "quote_start": 0.5, "quote_end": 4.5,
     "note": "puente negro - rio crossing"},

    # ═════════════════════════════════════════════════════════════
    # CAPITULO IV - LOS PUENTES Y DEIBY (~180-280s)
    # ═════════════════════════════════════════════════════════════
    {"src": "GX012989.MP4", "in": 0, "out": 30, "rotate180": rot("GX012989.MP4"),
     "speed": 1.0, "act": "ch4_puentes",
     "title": "DOS MOTOS", "timestamp": "10:31 AM",
     "chapter": "IV. Los Puentes",
     "pull_quote": "NO SE DONDE ESTAMOS · PERO AQUI SEGUIMOS",
     "quote_start": 1.0, "quote_end": 7.0,
     "note": "preparacion puente + frase clave del viaje"},

    {"src": "GX012989.MP4", "in": 190, "out": 230, "rotate180": rot("GX012989.MP4"),
     "speed": 1.0, "act": "ch4_puentes",
     "note": "ambas motos subiendo + DEIBY visible + paran"},

    {"src": "GX012997.MP4", "in": 35, "out": 60, "rotate180": rot("GX012997.MP4"),
     "speed": 1.0, "act": "ch4_puentes",
     "pull_quote": "MIRA · QUE RICO AQUI",
     "quote_start": 4.0, "quote_end": 8.0,
     "note": "tomas tranquilas rio y puente"},

    # ═════════════════════════════════════════════════════════════
    # CAPITULO V - LA PASADA DIFICIL (~280-300s) — foreshadow
    # ═════════════════════════════════════════════════════════════
    {"src": "GX012997.MP4", "in": 386, "out": 397, "rotate180": rot("GX012997.MP4"),
     "speed": 0.75, "act": "ch5_foreshadow",
     "chapter": "V. La Pasada Dificil",
     "note": "foreshadow caida - speed ramp 0.75x"},

    # ═════════════════════════════════════════════════════════════
    # CAPITULO VI - LA CAIDA (~300-420s)
    # ═════════════════════════════════════════════════════════════
    {"src": "GX022997.MP4", "in": 14, "out": 28, "rotate180": rot("GX022997.MP4"),
     "speed": 0.5, "act": "ch6_caida",
     "title": "LA CAIDA", "timestamp": "11:30 AM",
     "chapter": "VI. La Caida",
     "note": "IMPACTO con speed ramp 0.5x (CALLBACK cold open)"},

    {"src": "GX022997.MP4", "in": 35, "out": 95, "rotate180": rot("GX022997.MP4"),
     "speed": 1.0, "act": "ch6_caida",
     "pull_quote": "SEGUNDA VEZ TE TOCA PISO",
     "quote_start": 47.0, "quote_end": 53.0,
     "note": "Deiby llega + dialogo post-caida"},

    {"src": "GX022997.MP4", "in": 100, "out": 145, "rotate180": rot("GX022997.MP4"),
     "speed": 1.0, "act": "ch6_caida",
     "note": "revisar danos + quitarse equipo"},

    # ═════════════════════════════════════════════════════════════
    # CAPITULO VII - RECUPERACION (~420-460s)
    # ═════════════════════════════════════════════════════════════
    {"src": "GX012999.MP4", "in": 0, "out": 29, "rotate180": rot("GX012999.MP4"),
     "speed": 1.0, "act": "ch7_recuperacion",
     "title": "EL RIACHUELO", "timestamp": "11:45 AM",
     "chapter": "VII. La Recuperacion",
     "pull_quote": "ESTOS MALETOS PROTEGEN UN MONTON",
     "quote_start": 14.0, "quote_end": 22.0,
     "note": "refrescarse + danos moto + reflexion"},

    # ═════════════════════════════════════════════════════════════
    # CAPITULO VIII - LA SEÑORA DEL CAMINO (~460-540s)
    # ═════════════════════════════════════════════════════════════
    {"src": "GX013001.MP4", "in": 78, "out": 120, "rotate180": rot("GX013001.MP4"),
     "speed": 1.0, "act": "ch8_senora",
     "title": "ZAPATON", "timestamp": "12:25 PM",
     "chapter": "VIII. La Señora del Camino",
     "pull_quote": "TODOS LOS AÑOS PASO POR AQUI",
     "quote_start": 32.0, "quote_end": 38.0,
     "note": "Llegada a Zapaton + saludo a senora"},

    {"src": "GX013001.MP4", "in": 148, "out": 195, "rotate180": rot("GX013001.MP4"),
     "speed": 1.0, "act": "ch8_senora",
     "pull_quote": "PINTO · HUEVO · PLATANO MADURO",
     "quote_start": 28.0, "quote_end": 34.0,
     "note": "senora ofrece desayuno y cataratas"},

    # ═════════════════════════════════════════════════════════════
    # CAPITULO IX - PURISCAL CENTRO (~540-590s)
    # ═════════════════════════════════════════════════════════════
    {"src": "GX012991.MP4", "in": 50, "out": 90, "rotate180": rot("GX012991.MP4"),
     "speed": 1.0, "act": "ch9_puriscal",
     "title": "PURISCAL", "timestamp": "1:00 PM",
     "chapter": "IX. Puriscal · Foto en la Iglesia",
     "note": "llegada centro + foto motos iglesia"},

    # ═════════════════════════════════════════════════════════════
    # CAPITULO X - DESCENSO AL PACIFICO (~590-680s)
    # ═════════════════════════════════════════════════════════════
    {"src": "GX013003.MP4", "in": 20, "out": 50, "rotate180": rot("GX013003.MP4"),
     "speed": 1.0, "act": "ch10_descenso",
     "title": "DESCENSO PACIFICO", "timestamp": "2:00 PM",
     "chapter": "X. Bajando al Pacifico",
     "stats": "BAJANDO 1,500 MSNM",
     "note": "Salimos de vuelta lastre"},

    {"src": "GX013007.MP4", "in": 5, "out": 30, "rotate180": rot("GX013007.MP4"),
     "speed": 1.0, "act": "ch10_descenso",
     "pull_quote": "DE VUELTA AL PAVIMENTO",
     "quote_start": 1.0, "quote_end": 5.0,
     "note": "Empieza pavimento"},

    {"src": "GX013008.MP4", "in": 0, "out": 15, "rotate180": rot("GX013008.MP4"),
     "speed": 1.0, "act": "ch10_descenso",
     "stats": "COSTANERA SUR",
     "note": "Costanera"},

    # ═════════════════════════════════════════════════════════════
    # CAPITULO XI - LA PLAYA Y LA TORMENTA (~680-780s)
    # ═════════════════════════════════════════════════════════════
    {"src": "GX023009.MP4", "in": 30, "out": 60, "rotate180": rot("GX023009.MP4"),
     "speed": 1.0, "act": "ch11_playa",
     "title": "PLAYA BEJUCO", "timestamp": "3:30 PM",
     "chapter": "XI. La Playa y la Tormenta",
     "mute_audio": True,
     "note": "Playa Bejuco - audio nativo tiene musica, lo silencio"},

    {"src": "GX013011.MP4", "in": 0, "out": 10, "rotate180": rot("GX013011.MP4"),
     "speed": 1.0, "act": "ch11_playa",
     "pull_quote": "LA TORMENTA",
     "quote_start": 1.0, "quote_end": 4.5,
     "note": "Escampando bajo lluvia"},

    # ═════════════════════════════════════════════════════════════
    # CAPITULO XII - QUEPOS Y MANUEL ANTONIO (~780-830s)
    # ═════════════════════════════════════════════════════════════
    {"src": "GX013013.MP4", "in": 5, "out": 25, "rotate180": rot("GX013013.MP4"),
     "speed": 1.0, "act": "ch12_quepos",
     "title": "QUEPOS", "timestamp": "4:00 PM",
     "chapter": "XII. Llegada a Quepos",
     "stats": "234 KM RECORRIDOS",
     "note": "Llegada Quepos"},

    {"src": "GX013014.MP4", "in": 30, "out": 60, "rotate180": rot("GX013014.MP4"),
     "speed": 1.0, "act": "ch12_quepos",
     "title": "MANUEL ANTONIO",
     "note": "Llegada Manuel Antonio"},

    # ═════════════════════════════════════════════════════════════
    # CAPITULO XIII - LOS RIOS AL ATARDECER (~830-940s)
    # ═════════════════════════════════════════════════════════════
    {"src": "GX013015.MP4", "in": 0, "out": 18, "rotate180": rot("GX013015.MP4"),
     "speed": 1.0, "act": "ch13_rios",
     "title": "CAMINO AL CAMPING", "timestamp": "5:30 PM",
     "chapter": "XIII. Los Rios al Atardecer",
     "stats": "BAJO LA LLUVIA",
     "note": "Camino camping bajo agua sin saber donde dormir"},

    {"src": "GX013016.MP4", "in": 355, "out": 395, "rotate180": rot("GX013016.MP4"),
     "speed": 0.75, "act": "ch13_rios",
     "pull_quote": "Y ESA ERA LA MAS BAJITA DE TODAS",
     "quote_start": 7.0, "quote_end": 12.0,
     "note": "Pasada rio epica 6:00-6:31 (casi caen ambos) - speed 0.75x"},

    {"src": "GX013016.MP4", "in": 435, "out": 460, "rotate180": rot("GX013016.MP4"),
     "speed": 1.0, "act": "ch13_rios",
     "pull_quote": "VAS A PASAR MOJADO TODA LA NOCHE",
     "quote_start": 0.5, "quote_end": 5.0,
     "note": "Segunda pasada rio"},

    # ═════════════════════════════════════════════════════════════
    # CAPITULO XIV - CAMPAMENTO Y AMIGOS (~940-980s)
    # ═════════════════════════════════════════════════════════════
    {"src": "GX023016.MP4", "in": 220, "out": 260, "rotate180": rot("GX023016.MP4"),
     "speed": 1.0, "act": "ch14_camping",
     "title": "EL CAMPAMENTO", "timestamp": "7:30 PM",
     "chapter": "XIV. Campamento con Amigos",
     "stats": "DIA 1 COMPLETO",
     "note": "Llegada camping + saludo amigos"},

    # ═════════════════════════════════════════════════════════════
    # CAPITULO XV - DIA 2 REGRESO (~980-1040s)
    # ═════════════════════════════════════════════════════════════
    {"src": "GX013018.MP4", "in": 0, "out": 14, "rotate180": rot("GX013018.MP4"),
     "speed": 1.0, "act": "ch15_dia2",
     "title": "DIA 2", "timestamp": "10:10 AM",
     "chapter": "XV. Dia 2 · Regreso",
     "pull_quote": "BUENOS DIAS",
     "quote_start": 6.0, "quote_end": 11.0,
     "note": "Buenos dias dia 2 alistar"},

    {"src": "GX013019.MP4", "in": 165, "out": 195, "rotate180": rot("GX013019.MP4"),
     "speed": 1.0, "act": "ch15_dia2",
     "pull_quote": "AYER SALIMOS TEMPRANOS · ANDAMOS DANDO VUELTAS LARGAS",
     "quote_start": 12.0, "quote_end": 19.0,
     "stats": "VOLVIENDO A TARRAZU",
     "note": "Vuelta + saludo en camino"},

    {"src": "GX033020.MP4", "in": 280, "out": 310, "rotate180": rot("GX033020.MP4"),
     "speed": 1.0, "act": "ch15_dia2",
     "note": "asfalto de vuelta (excluyo 0-260 como pediste)"},

    # ═════════════════════════════════════════════════════════════
    # OUTRO + CALLBACK (~1040-1055s)
    # ═════════════════════════════════════════════════════════════
    {"src": "GX013021.MP4", "in": 0, "out": 11, "rotate180": rot("GX013021.MP4"),
     "speed": 1.0, "act": "outro",
     "title": "300 KM", "timestamp": "11:29 AM",
     "chapter": "XVI. 300 KM · Pura Vida",
     "pull_quote": "300 KILOMETROS · YA EN CASA · PURA VIDA",
     "quote_start": 2.0, "quote_end": 9.0,
     "stats": "300 KM · 2 DIAS · 1 CAIDA · PURA VIDA",
     "note": "Cierre + callback final"},
]

# Construir chapters para YouTube (segundo de inicio en video final)
def build_chapters(clips):
    chapters = []
    cursor = 0.0
    for c in clips:
        d = (c["out"] - c["in"]) / c.get("speed", 1.0)
        if c.get("chapter"):
            chapters.append({"start": round(cursor, 1), "end": round(cursor+d, 1), "title": c["chapter"]})
        elif chapters:
            # Extender el chapter actual
            chapters[-1]["end"] = round(cursor + d, 1)
        cursor += d
    # YouTube requiere primer chapter empezar en 0
    if not chapters or chapters[0]["start"] != 0.0:
        chapters.insert(0, {"start": 0.0, "end": chapters[0]["start"] if chapters else cursor,
                            "title": "Intro"})
    return chapters

chapters = build_chapters(CLIPS)
total_dur = sum((c["out"]-c["in"])/c.get("speed",1.0) for c in CLIPS)

# Música: cada acto/zona tiene un track distinto, concatenados
# Por simplicidad usamos un solo track principal + drama track para caida
# (en el render, la sidechain duck baja en voz, sube en escena instrumental)
MUSIC_PROGRESSION = [
    "01_intro_adventure.mp3",   # intro
    "05_main_alive.mp3",        # main story (ch1-ch5)
    "07_caida_dramatic.mp3",    # caida (ch6)
    "12_regreso_reflective.mp3",# recuperacion senora (ch7-ch8)
    "05_main_alive.mp3",        # bajada (ch9-ch10)
    "09_reveal_mar.mp3",        # reveal mar (ch11-ch12)
    "11_camping_ambient.mp3",   # camping (ch13-ch14)
    "06_epic_adventure.mp3",    # dia 2 regreso + outro
]

timeline = {
    "version": 3,
    "title": "DE LA MONTAÑA AL PACIFICO - Los Santos a Quepos",
    "duration_target_s": round(total_dur, 1),
    "music_tracks": MUSIC_PROGRESSION,
    "chapters": chapters,
    "clips": CLIPS,
    "output": "vlog_v3_DeLaMontana_alPacifico.mp4",
}

out_path = WORK / "timeline_v3.json"
out_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding='utf-8')

# Resumen
print(f"Total clips: {len(CLIPS)}")
print(f"Duracion total: {total_dur:.1f}s ({total_dur/60:.1f} min)")
print(f"Capitulos YouTube: {len(chapters)}")
print(f"Music tracks: {len(MUSIC_PROGRESSION)}")
print()
print("=== CAPITULOS YOUTUBE ===")
for ch in chapters:
    m = int(ch["start"]//60); s = int(ch["start"]%60)
    print(f"  {m:>2}:{s:02d}  {ch['title']}")
print()
print(f"Guardado: {out_path}")
