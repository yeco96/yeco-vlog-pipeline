"""Timeline v4 - fixes específicos sobre v3:
  1. GX023009 (Bejuco) NO debe rotarse 180 (metadata equivocada, era false positive)
  2. Cortes más rápidos: clips largos partidos en 2 sub-clips
  3. Reducir sección "vuelta carretera día 2" (era aburrida según user)
  4. Volumen de GX033020 normalizado individualmente (audio era 3x más alto)
  5. Más pull-quotes y stats en sección final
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

def rot(name, override=None):
    """Override rotation for clips where my CV/metadata was wrong."""
    if override is not None:
        return override
    return bool(orient.get(name, {}).get("final_flip", False))

# FIX RESPALDADO POR INSPECCION VISUAL:
# GX023009 (Bejuco): metadata=-180 dice flip, pero VISUALMENTE el raw ya está
# right-side up (camera pointing UP at palm canopy, naturally inverts sky position).
# CV dijo flip=False. CV tenía razón. Override a False.
ROTATION_OVERRIDES = {
    "GX023009.MP4": False,  # NO flip (era false positive de metadata)
}

# VOLUME OVERRIDES por clip (para fix audio inconsistencies):
# GX033020 segs 280-310 tiene audio 3x más alto que resto del video.
# Aplicar reduction antes del master loudnorm.
VOLUME_OVERRIDES = {
    "GX033020.MP4": 0.4,  # 40% del normal (compensar audio louder)
}

def make_clip(src, in_s, out_s, **kwargs):
    """Helper para crear clip con overrides aplicados."""
    clip = {
        "src": src,
        "in": in_s,
        "out": out_s,
        "rotate180": rot(src, ROTATION_OVERRIDES.get(src)),
        "speed": kwargs.get("speed", 1.0),
        "act": kwargs.get("act", "interlude"),
        "note": kwargs.get("note", ""),
    }
    # Audio volume override
    if src in VOLUME_OVERRIDES:
        clip["audio_volume_mult"] = VOLUME_OVERRIDES[src]
    # Optional fields
    for k in ["title", "timestamp", "chapter", "pull_quote", "quote_start", "quote_end", "stats", "mute_audio"]:
        if k in kwargs:
            clip[k] = kwargs[k]
    return clip

# ═════════════════════════════════════════════════════════════
# v4 — Cortes más rápidos, ending tighter, Bejuco fixed, audio balanced
# ═════════════════════════════════════════════════════════════
CLIPS = [
    # COLD OPEN (sin cambio, funcionaba)
    make_clip("GX022997.MP4", 18, 24, speed=0.65, act="cold_open",
              note="COLD OPEN - impacto caida"),

    # INTRO MONTAJE - acortar cuts a 3s c/u (era 4s) - más punchy
    make_clip("GX012994.MP4", 5, 8, act="intro", title="DE LA MONTAÑA AL PACIFICO",
              note="INTRO 1/6"),
    make_clip("GX012987.MP4", 2, 5, act="intro", note="INTRO 2/6 pueblos"),
    make_clip("GX012988.MP4", 75, 78, act="intro", note="INTRO 3/6 offroad"),
    make_clip("GX022997.MP4", 60, 63, act="intro", note="INTRO 4/6 post-caida"),
    make_clip("GX013016.MP4", 366, 369, act="intro", note="INTRO 5/6 rio epico"),
    make_clip("GX013014.MP4", 30, 33, act="intro", note="INTRO 6/6 playa"),

    # CAPITULO I - Salida (sin cambio)
    make_clip("GX012969.MP4", 0, 18, act="ch1", title="LOS SANTOS", timestamp="8:53 AM",
              chapter="I. La Salida", note="Toma de cara Yeco"),

    # CAPITULO II - El Desvío (split en 2 cuts más cortos)
    make_clip("GX012972.MP4", 0, 12, act="ch2", title="EL DESVIO", timestamp="9:24 AM",
              chapter="II. El Desvio al Offroad",
              pull_quote="YA NOS SALIMOS DEL ASFALTO",
              quote_start=1.5, quote_end=6.0,
              note="Inicio lastre"),
    make_clip("GX012974.MP4", 12, 28, act="ch2",
              pull_quote="PERDIDOS · VIENDO EL MAPA",
              quote_start=1.0, quote_end=5.0,
              note="Perdidos viendo mapa"),

    # CAPITULO III - Cordillera (acortar de 95s a ~75s)
    make_clip("GX012987.MP4", 105, 130, act="ch3", title="LA CORDILLERA", timestamp="10:22 AM",
              chapter="III. Cruzando la Cordillera",
              pull_quote="QUE BONITO ESTOS PUEBLITOS · TAN SANO",
              quote_start=2.0, quote_end=7.0,
              note="que bonito pueblitos"),
    make_clip("GX012988.MP4", 65, 95, act="ch3", stats="1,400 MSNM",
              note="cruce puente"),
    make_clip("GX012988.MP4", 125, 145, act="ch3",
              pull_quote="PUENTE NEGRO SE LLAMA AQUI",
              quote_start=0.5, quote_end=4.5,
              note="puente negro"),

    # CAPITULO IV - Los Puentes (acortar)
    make_clip("GX012989.MP4", 0, 25, act="ch4", title="DOS MOTOS", timestamp="10:31 AM",
              chapter="IV. Los Puentes",
              pull_quote="NO SE DONDE ESTAMOS · PERO AQUI SEGUIMOS",
              quote_start=1.0, quote_end=6.5,
              note="frase clave del viaje"),
    make_clip("GX012989.MP4", 195, 225, act="ch4",
              note="ambas motos suben + DEIBY"),
    make_clip("GX012997.MP4", 40, 58, act="ch4",
              pull_quote="MIRA · QUE RICO AQUI",
              quote_start=3.0, quote_end=6.5,
              note="tomas rio"),

    # CAPITULO V - Foreshadow caida
    make_clip("GX012997.MP4", 386, 396, speed=0.75, act="ch5",
              chapter="V. La Pasada Dificil",
              note="foreshadow caida"),

    # CAPITULO VI - LA CAIDA (acortar slow-mo impact, mantener dialogo)
    make_clip("GX022997.MP4", 16, 26, speed=0.55, act="ch6",
              title="LA CAIDA", timestamp="11:30 AM",
              chapter="VI. La Caida",
              note="IMPACTO callback cold open"),
    make_clip("GX022997.MP4", 35, 80, act="ch6",
              pull_quote="SEGUNDA VEZ TE TOCA PISO",
              quote_start=48.0, quote_end=54.0,
              note="Deiby llega + dialogo"),
    make_clip("GX022997.MP4", 100, 135, act="ch6",
              note="revisar danos"),

    # CAPITULO VII - Recuperación
    make_clip("GX012999.MP4", 0, 24, act="ch7", title="EL RIACHUELO", timestamp="11:45 AM",
              chapter="VII. La Recuperacion",
              pull_quote="ESTOS MALETOS PROTEGEN UN MONTON",
              quote_start=14.0, quote_end=21.0,
              note="refrescarse + danos"),

    # CAPITULO VIII - La Señora (acortar de 89s a ~60s)
    make_clip("GX013001.MP4", 78, 115, act="ch8", title="ZAPATON", timestamp="12:25 PM",
              chapter="VIII. La Señora del Camino",
              pull_quote="TODOS LOS AÑOS PASO POR AQUI",
              quote_start=32.0, quote_end=37.0,
              note="senora local"),
    make_clip("GX013001.MP4", 150, 185, act="ch8",
              pull_quote="PINTO · HUEVO · PLATANO MADURO",
              quote_start=20.0, quote_end=26.0,
              note="senora ofrece desayuno"),

    # CAPITULO IX - Puriscal (acortar)
    make_clip("GX012991.MP4", 55, 85, act="ch9", title="PURISCAL", timestamp="1:00 PM",
              chapter="IX. Puriscal · Foto en la Iglesia",
              note="iglesia + motos"),

    # CAPITULO X - Descenso al Pacífico (acortar significativamente — era aburrido)
    make_clip("GX013003.MP4", 25, 45, act="ch10", title="DESCENSO PACIFICO", timestamp="2:00 PM",
              chapter="X. Bajando al Pacifico",
              stats="BAJANDO 1,500 MSNM",
              note="salimos lastre"),
    make_clip("GX013007.MP4", 5, 22, act="ch10",
              pull_quote="DE VUELTA AL PAVIMENTO",
              quote_start=1.0, quote_end=5.0,
              note="pavimento"),
    make_clip("GX013008.MP4", 0, 12, act="ch10", stats="COSTANERA SUR",
              note="costanera"),

    # CAPITULO XI - Playa Bejuco (FIX: GX023009 NO rotar)
    make_clip("GX023009.MP4", 30, 55, act="ch11",
              title="PLAYA BEJUCO", timestamp="3:30 PM",
              chapter="XI. La Playa y la Tormenta",
              mute_audio=True,
              note="Bejuco - audio nativo con musica, mute"),
    make_clip("GX013011.MP4", 0, 9, act="ch11",
              pull_quote="LA TORMENTA",
              quote_start=1.0, quote_end=4.5,
              note="escampando lluvia"),

    # CAPITULO XII - Quepos (acortar)
    make_clip("GX013013.MP4", 5, 22, act="ch12",
              title="QUEPOS", timestamp="4:00 PM",
              chapter="XII. Llegada a Quepos",
              stats="234 KM RECORRIDOS",
              note="llegada Quepos"),
    make_clip("GX013014.MP4", 30, 55, act="ch12",
              title="MANUEL ANTONIO",
              note="llegada Manuel Antonio"),

    # CAPITULO XIII - Ríos al atardecer (mantener, es highlight)
    make_clip("GX013015.MP4", 0, 16, act="ch13",
              title="CAMINO AL CAMPING", timestamp="5:30 PM",
              chapter="XIII. Los Rios al Atardecer",
              stats="BAJO LA LLUVIA",
              note="camino camping con lluvia"),
    make_clip("GX013016.MP4", 358, 393, speed=0.75, act="ch13",
              pull_quote="Y ESA ERA LA MAS BAJITA DE TODAS",
              quote_start=7.0, quote_end=12.0,
              note="pasada rio epica - speed 0.75x"),
    make_clip("GX013016.MP4", 435, 455, act="ch13",
              pull_quote="VAS A PASAR MOJADO TODA LA NOCHE",
              quote_start=0.5, quote_end=4.5,
              note="segunda pasada"),

    # CAPITULO XIV - Camping (acortar)
    make_clip("GX023016.MP4", 220, 250, act="ch14",
              title="EL CAMPAMENTO", timestamp="7:30 PM",
              chapter="XIV. Campamento con Amigos",
              stats="DIA 1 COMPLETO",
              note="llegada camping + amigos"),

    # CAPITULO XV - Día 2 / Regreso (REDUCIR DRÁSTICAMENTE - era ABURRIDO)
    # Era: 14s + 30s + 30s = 74s. Nuevo: 10s + 18s + 18s = 46s (-38%)
    make_clip("GX013018.MP4", 0, 10, act="ch15",
              title="DIA 2", timestamp="10:10 AM",
              chapter="XV. Dia 2 · Regreso",
              pull_quote="BUENOS DIAS",
              quote_start=6.0, quote_end=9.5,
              note="dia 2 alistar"),
    make_clip("GX013019.MP4", 170, 188, act="ch15",
              pull_quote="ANDAMOS DANDO VUELTAS LARGAS",
              quote_start=15.0, quote_end=18.0,
              stats="VOLVIENDO A TARRAZU",
              note="vuelta + saludo"),
    make_clip("GX033020.MP4", 280, 298, act="ch15",
              note="asfalto vuelta (audio volume reducido)"),

    # OUTRO + callback
    make_clip("GX013021.MP4", 0, 11, act="outro",
              title="300 KM", timestamp="11:29 AM",
              chapter="XVI. 300 KM · Pura Vida",
              pull_quote="300 KILOMETROS · YA EN CASA · PURA VIDA",
              quote_start=2.0, quote_end=9.0,
              stats="300 KM · 2 DIAS · 1 CAIDA · PURA VIDA",
              note="cierre + callback"),
]

# Build chapters
def build_chapters(clips):
    chapters = []
    cursor = 0
    for c in clips:
        d = (c["out"] - c["in"]) / c.get("speed", 1.0)
        if c.get("chapter"):
            chapters.append({"start": round(cursor,1), "end": round(cursor+d,1), "title": c["chapter"]})
        elif chapters:
            chapters[-1]["end"] = round(cursor+d, 1)
        cursor += d
    if not chapters or chapters[0]["start"] != 0.0:
        chapters.insert(0, {"start": 0.0, "end": chapters[0]["start"] if chapters else cursor, "title": "Intro"})
    return chapters

chapters = build_chapters(CLIPS)
total_dur = sum((c["out"]-c["in"])/c.get("speed",1.0) for c in CLIPS)

MUSIC_PROGRESSION = [
    "01_intro_adventure.mp3",
    "05_main_alive.mp3",
    "07_caida_dramatic.mp3",
    "12_regreso_reflective.mp3",
    "05_main_alive.mp3",
    "09_reveal_mar.mp3",
    "11_camping_ambient.mp3",
    "06_epic_adventure.mp3",
]

timeline = {
    "version": 4,
    "title": "DE LA MONTAÑA AL PACIFICO v4 - Tighter cuts + fixes",
    "duration_target_s": round(total_dur, 1),
    "music_tracks": MUSIC_PROGRESSION,
    "chapters": chapters,
    "clips": CLIPS,
    "output": "vlog_v4_DeLaMontana_alPacifico.mp4",
    "fixes_from_v3": [
        "GX023009 NOT rotated 180 (was false positive)",
        "Faster cuts globally (~25% shorter)",
        "ch15 Día 2 reduced from 74s to 46s (boring section)",
        "GX033020 audio volume reduced 40% (was 3x louder than rest)",
        "ch10 Descenso compressed",
    ]
}

out_path = WORK / "timeline_v4.json"
out_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding='utf-8')

print(f"v4 Timeline: {len(CLIPS)} clips, {total_dur:.1f}s ({total_dur/60:.1f} min)")
print(f"Vs v3: {total_dur:.0f}s vs 961s ({100*(total_dur-961)/961:+.0f}%)")
print(f"Chapters: {len(chapters)}")
print(f"Music: {len(MUSIC_PROGRESSION)} tracks")
print()
print("FIXES aplicados:")
for f in timeline["fixes_from_v3"]:
    print(f"  ✓ {f}")
print(f"\n{out_path}")
