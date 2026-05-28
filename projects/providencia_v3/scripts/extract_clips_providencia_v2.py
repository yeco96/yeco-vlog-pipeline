"""Pre-extracta todos los segmentos para el render Remotion v2 de Providencia.
Cada segmento: rotación + LUT + scale 1920x1080 con audio AAC.
Output: projects/providencia_v2_remotion/public/clips/*.mp4
"""
import subprocess, sys, io
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
SRC = Path("projects/providencia_2025-07-03/raw")  # relativo desde cwd C:\Users\Usuario\Videos\video
LUT = "projects/providencia_v2_remotion/public/data/lut.cube"  # path RELATIVO desde cwd, evita escape colon
DEST = Path("projects/providencia_v2_remotion/public/clips")  # relativo
DEST.mkdir(parents=True, exist_ok=True)

# Segmentos en orden cronológico. (id, src, in, out, label)
# Marcadores del usuario en MAYUS; b-roll de transición en minus.
SEGMENTS = [
    # ACTO I — La Salida
    ("01_intro",        "GX013941", 0,   26,   "INTRO 'hoy vamos para providencia, zona 7 y 27'"),
    ("02_t42",          "GX013942", 0,   18,   "transicion: organizando salida"),
    ("03_t43",          "GX013943", 0,    8,   "transicion: clip corto"),
    ("04_salida",       "GX013944", 0,   30,   "SALIDA 'vamos saliendo entonces'"),
    ("05_carretera",    "GX013945", 0,   45,   "CARRETERA '8:15 demasiado salir con tanta gente'"),
    # ACTO II — Camino Alterno
    ("06_lastre1",      "GX013946", 0,   30,   "INICIO LASTRE: camino alterno Dota -> Copey"),
    ("07_copey",        "GX013947", 0,   35,   "SALIDA CAMINO ALTERNO + COPEY DE DOTA"),
    ("08_t48",          "GX013948", 0,   18,   "transicion en Copey"),
    # ACTO III — Camino a Providencia
    ("09_lastre2",      "GX013949", 0,   45,   "INICIO LASTRE 2: Copey -> Providencia"),
    ("10_mirador1",     "GX013950", 0,   25,   "MIRADOR 'la jeep esta mau'"),
    ("11_mirador2",     "GX013951", 0,   22,   "MIRADOR 2 'esto es la Zorti'"),
    ("12_grupo",        "GX013952", 0,   28,   "PARTE: motos, mulas, carros del ride"),
    ("13_ruta",         "GX013953", 0,   22,   "MAS RUTA"),
    ("14_t54",          "GX013954", 0,   12,   "transicion ruta"),
    ("15_gopro1",       "GX013955", 0,   18,   "PROBLEMA TECNICO GOPRO 1"),
    ("16_gopro2",       "GX013956", 0,   18,   "PROBLEMA TECNICO GOPRO 2"),
    ("17_t57",          "GX013957", 0,   12,   "transicion"),
    ("18_t59",          "GX013959", 0,   14,   "transicion"),
    ("19_bar",          "GX013960", 0,   28,   "LLEGADA BAR/CANTINA/RESTAURANTE en Providencia"),
    # ACTO IV — El Incidente de Tobias
    ("20_tobias_a",     "GX013962", 220, 260,  "TOBIAS estallo - se queda atras"),
    ("21_tobias_b",     "GX013962", 555, 600,  "TOBIAS pierde aire de nuevo - cuidado choca"),
    ("22_tobias_c",     "GX013962", 600, 620,  "ALIVIO 'la llanta no se jode'"),
    ("23_taller_init",  "GX013963", 0,   30,   "CAMBIO DE NEUMATICO en taller pueblo"),
    ("24_t64",          "GX013964", 0,   12,   "transicion taller"),
    ("25_t65",          "GX013965", 0,   14,   "transicion taller"),
    ("26_armando",      "GX013966", 0,   19,   "PROMOCION DEL TALLER 'pon una foto aqui'"),
    ("27_gracias",      "GX013967", 0,   18,   "GRACIAS al que nos ayudo - Armando Cespedes"),
    # ACTO V — Trillo y Caidas
    ("28_t68",          "GX013968", 0,   18,   "transicion - vista valle"),
    ("29_offroad",      "GX013969", 0,   25,   "VOLVEMOS A RUTA"),
    ("30_offroad_in",   "GX013969", 350, 395,  "OFFROAD Y BARRO INICIA (5:53 del clip)"),  # 5:53=353s, tomar 350-395
    ("31_trillo_in",    "GX013970", 220, 260,  "ENTRO AL TRILLO (3:56 del clip = 236s)"),
    ("32_caida_a",      "GX013970", 270, 304,  "TRILLO + CAIDA 1 (4:30-5:04 = caida 4:35, moto cae 4:50, levanta 4:55)"),
    ("33_t_solo",       "GX013971", 0,    35,   "YO SOLO verificando cuadra (0:46 llego)"),
    ("34_aviso",        "GX013971", 90,  140,  "ME DEVUELVO a avisar (1:37) + DIGO no batalle (2:13)"),
    ("35_caida_b",      "GX013971", 320, 360,  "CAIDA SINGRACIAS (5:27 del clip)"),
    ("36_reunion",      "GX013971", 405, 440,  "REUNION grupo (6:53 del clip)"),
    # ACTO VI — Barro, Lluvia, Velocidad
    ("37_barro_lluvia", "GX013972", 0,    25,   "BARRO Y LLUVIA cayendo (0:09 visible)"),
    ("38_persigo",      "GX013973", 0,    20,   "VOY DETRAS DE COMPANERO (0:08+)"),
    ("39_t75",          "GX013975", 0,    14,   "transicion"),
    ("40_dos_motos",    "GX013978", 0,    20,   "DOS MOTOS PEGADAS (0:07)"),
    ("41_cuadra_derr",  "GX013979", 0,    18,   "CUADRACICLO DERRAPANDO (0:04)"),
    ("42_moto_mula",    "GX013980", 0,    22,   "OTRA MOTO Y LA MULA"),
    ("43_camino_otro",  "GX013981", 0,    22,   "CAMINO A OTRO LUGAR"),
    # ACTO VII — Catarata, Almuerzo, Regreso
    ("44_t83",          "GX013983", 0,    8,   "transicion"),
    ("45_t84",          "GX013984", 0,    9,   "transicion"),
    ("46_catarata",     "GX013985", 0,    25,   "CATARATA Y POZA en Providencia de Dota"),
    ("47_camara_meta",  "GX013986", 0,    18,   "META: explico problemas con la camara"),
    ("48_t88",          "GX013988", 0,    9,   "transicion"),
    ("49_almuerzo",     "GX013990", 0,    20,   "ALMUERZO"),
    ("50_t91",          "GX013991", 0,    8,   "transicion"),
    ("51_salida_reg",   "GX013992", 0,    18,   "SALIDA DEL REGRESO"),
    ("52_fin",          "GX013993", 0,    8,   "FIN"),
]

def main():
    total_dur = 0
    for sid, src_name, in_s, out_s, label in SEGMENTS:
        dur = out_s - in_s
        total_dur += dur
        out_file = DEST / f"{sid}.mp4"
        if out_file.exists():
            print(f"[skip] {sid} ({dur}s)  ya existe")
            continue
        src = SRC / f"{src_name}.MP4"
        if not src.exists():
            print(f"[ERR] no existe {src}")
            continue
        cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
               "-noautorotate", "-ss", str(in_s), "-t", str(dur), "-i", str(src),
               "-vf", f"transpose=2,transpose=2,scale=1920:1080,lut3d={LUT}",
               "-c:v", "libx264", "-preset", "fast", "-crf", "20",
               "-c:a", "aac", "-b:a", "160k",
               str(out_file)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        ok = "OK" if out_file.exists() else "FAIL"
        print(f"[{ok}] {sid} ({src_name}: {in_s}->{out_s}, {dur}s)  {label[:50]}")
        if not out_file.exists():
            print(f"   rc={r.returncode}  stderr_tail={r.stderr[-300:]}")
    print(f"\nTotal segments: {len(SEGMENTS)}, total dur: {total_dur}s ({total_dur/60:.1f} min)")


if __name__ == "__main__":
    main()
