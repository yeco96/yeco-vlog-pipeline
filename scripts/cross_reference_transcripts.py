"""Cruza anotaciones del usuario (clip + timestamp) con transcripts reales para
extraer las frases EXACTAS dichas en cada momento clave.

Uso:
  python scripts/cross_reference_transcripts.py projects/<viaje>
  python scripts/cross_reference_transcripts.py projects/<viaje> --queries=path.json
  python scripts/cross_reference_transcripts.py                      # legacy montana defaults

Formato de queries.json opcional:
  [{"clip": "GX...", "t_start": 0, "t_end": 30, "desc": "..."}]
"""
import json, sys, io, argparse
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", nargs="?", default=str(PROJ))
_ap.add_argument("--queries", default=None, help="JSON con lista de queries (default: legacy montana)")
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()
TR = PROJECT_DIR / "work" / "transcripts"

# Lista de queries: --queries CLI o default legacy montana
if _args.queries:
    _q = json.loads(Path(_args.queries).read_text(encoding='utf-8'))
    QUERIES = [(q["clip"], q.get("t_start", 0), q.get("t_end"), q.get("desc", "")) for q in _q]
else:
    QUERIES = [
        # Default legacy montana — formato (clip, t_start, t_end, descripcion)
        ("GX012974.MP4", 0,   None, "PERDIDOS viendo mapa"),
    ("GX012987.MP4", -90, None, "Final del video - offroad real empieza"),
    ("GX012988.MP4", 60,  130,  "Punto importante + pasada puente"),
    ("GX012989.MP4", 0,   30,   "Preparacion cruce puente"),
    ("GX012989.MP4", 30,  40,   "CRUZA el puente"),
    ("GX012989.MP4", 190, 230,  "Ambas motos suben + paran a hablar (DEIBY visible)"),
    ("GX012989.MP4", 280, 300,  "Mas offroad"),
    ("GX012991.MP4", 50,  80,   "Llegada a Puriscal - iglesia"),
    ("GX012992.MP4", 0,   None, "Explica desvio"),
    ("GX012997.MP4", 30,  60,   "Tomas tranquilas rio y puente"),
    ("GX012997.MP4", 390, 397,  "Pasada DIFICIL (foreshadow caida)"),
    ("GX022997.MP4", 0,   30,   "Voz post-caida moto apagada"),
    ("GX022997.MP4", 15,  25,   "EL IMPACTO"),
    ("GX022997.MP4", 35,  50,   "Llega Deiby a ver que pase"),
    ("GX022997.MP4", 55,  80,   "Inicia manejar de vuelta"),
    ("GX022997.MP4", 100, 130,  "Llegada a quebrada"),
    ("GX022997.MP4", 115, 130,  "Quitamos equipo"),
    ("GX012999.MP4", 0,   None, "Refrescarse + danos + riachuelo"),
    ("GX013000.MP4", 0,   None, "ENTREVISTA SENORA local elogia moto + ofrece cataratas"),
    ("GX013002.MP4", 0,   None, "GALLO PINTO desayuno tipico"),
    ("GX013010.MP4", 0,   None, "Encuentro COLOCHIMBA youtuber en playa"),
    ("GX013011.MP4", 0,   None, "Escampando bajo LLUVIA parada bus"),
    ("GX013015.MP4", 0,   None, "Camino camping 5:30 PM con agua"),
    ("GX013016.MP4", 358, 393,  "Pasada rio 6:00-6:31 (casi caigo Yeco + Deiby)"),
    ("GX013016.MP4", 435, 447,  "Pasada rio 7:15-7:27 - segunda"),
    ("GX023016.MP4", 220, None, "Llegada camping + saludo amigos"),
    ("GX013018.MP4", 0,   None, "Buenos dias dia 2 alistar"),
    ("GX013019.MP4", 160, 190,  "Saluda a alguien en camino vuelta"),
        ("GX013021.MP4", 0,   None, "Despedida 300km pura vida"),
    ]

print("="*80)
print("CRUCE DE ANOTACIONES vs TRANSCRIPCIONES")
print("="*80)

for clip, t_start, t_end, desc in QUERIES:
    tr_path = TR / clip.replace(".MP4",".json")
    if not tr_path.exists():
        print(f"\n[!] {clip}  SIN TRANSCRIPT")
        continue
    d = json.loads(tr_path.read_text(encoding='utf-8'))
    segs = d.get("segments", [])
    if t_end is None:
        t_end = d.get("duration", 9999)
    if t_start < 0:
        t_start = d.get("duration", 0) + t_start
    # Filtrar segmentos que caen en el rango
    matching = [s for s in segs if not (s["end"] <= t_start or s["start"] >= t_end)]
    if not matching:
        print(f"\n>>> {clip}  [{t_start:.0f}-{t_end:.0f}s]  ({desc})")
        print(f"    [SIN VOZ DETECTADA]")
    else:
        print(f"\n>>> {clip}  [{t_start:.0f}-{t_end:.0f}s]  ({desc})")
        for s in matching:
            print(f"    [{s['start']:.1f}-{s['end']:.1f}] {s['text'].strip()}")
