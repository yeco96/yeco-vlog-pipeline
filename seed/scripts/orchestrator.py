"""Orquestador del pipeline completo. Corre los scripts en orden.

Diseñado para WORKFLOW SINGLE-PROJECT:
  Los scripts asumen que los datos están en C:\\Users\\Usuario\\Videos\\video\\
  (raw/, work/, output/, music/, reference/).
  Para trabajar en un nuevo viaje:
    - Mover viaje anterior a projects/<nombre>/ (backup)
    - Limpiar raw/, work/, output/
    - Copiar clips nuevos a raw/
    - Correr orquestador

Uso:
    python orchestrator.py --stage analysis    # Fase 2: análisis automático
    python orchestrator.py --stage assets      # Fase 7: assets (música, etc.)
    python orchestrator.py --stage render      # Fase 8: render (necesita timeline_v3.json hecho)
    python orchestrator.py --stage all         # todo (excepto pasos manuales)
"""
import sys, subprocess, os, time, argparse, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from pathlib import Path

SCRIPTS_DIR = Path(__file__).parent
PYTHON = sys.executable

# Fase 2: análisis automático (no necesita inputs del usuario)
ANALYSIS_CHAIN = [
    ("inventory.py",                "Inventario ffprobe de los clips raw"),
    ("detect_rotation.py",          "Detección de rotación por metadata"),
    ("extract_samples.py",          "Extraer frame muestra de cada clip (raw, no rotado)"),
    ("detect_orientation_cv.py",    "Detección de rotación por brillo CV"),
    ("build_contact_sheet.py",      "Contact sheet de orientación final (validar visualmente)"),
    ("whisper_batch.py",            "Transcripción Whisper medium (LENTO ~30 min)"),
    ("extract_gps_batch.py",        "Extracción GPS de metadata GoPro"),
    ("geocode_route.py",            "Reverse-geocode 1 punto por clip (~1 min)"),
    ("build_route_map.py",          "Mapa HTML interactivo con folium"),
    ("build_script.py",             "Análisis de scoring + cross-data"),
]

# Fase 7: assets (asumiendo que ya hay timeline_v3.json hecho a mano)
ASSETS_CHAIN = [
    ("download_music_v3.py",        "Descarga tracks Pixabay (si no están)"),
    ("build_thumb_gallery.py",      "Galería 148 frames para escoger thumb"),
    ("build_thumb_bestof.py",       "16 best-of para inspección rápida"),
    ("generate_thumbnail_variants.py", "5 thumbnails con texto distinto"),
]

# Fase 8: render (necesita timeline_v3.json llenado)
RENDER_CHAIN = [
    ("cross_reference_transcripts.py", "Validar quotes en timestamps anotados"),
    # render_v3.py se corre aparte (toma timeline.json como arg)
    # generate_srt.py se corre aparte
    # generate_youtube_description.py se corre aparte
    # generate_final_thumbnail.py se corre aparte
]

def run_script(script_name, description, dry_run=False):
    script_path = SCRIPTS_DIR / script_name
    if not script_path.exists():
        print(f"[ERR] No existe: {script_path}")
        return False
    print(f"\n{'='*70}")
    print(f"▶  {script_name}  — {description}")
    print(f"{'='*70}")
    if dry_run:
        print(f"   (dry-run, no se ejecuta)")
        return True
    t0 = time.time()
    r = subprocess.run([PYTHON, str(script_path)])
    elapsed = time.time() - t0
    status = "✅" if r.returncode == 0 else "❌"
    print(f"\n{status} {script_name} ({elapsed:.1f}s, exit={r.returncode})")
    return r.returncode == 0

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=["analysis", "assets", "render", "all", "list"],
                        default="list", help="Qué fase ejecutar")
    parser.add_argument("--dry-run", action="store_true",
                        help="Solo listar, no ejecutar")
    args = parser.parse_args()

    chains = {
        "analysis": ANALYSIS_CHAIN,
        "assets":   ASSETS_CHAIN,
        "render":   RENDER_CHAIN,
        "all":      ANALYSIS_CHAIN + ASSETS_CHAIN + RENDER_CHAIN,
    }

    if args.stage == "list":
        for stage_name, chain in chains.items():
            if stage_name == "all": continue
            print(f"\n=== {stage_name.upper()} ===")
            for s, d in chain:
                print(f"  • {s:<40} {d}")
        print()
        print("Scripts NO en chain (correr manualmente con sus argumentos):")
        print(f"  • whisper_retranscribe_largev3.py     (re-transcribir clips críticos)")
        print(f"  • render_v3.py <timeline.json>        (render principal)")
        print(f"  • generate_srt.py                     (subtítulos)")
        print(f"  • generate_final_thumbnail.py         (thumbnail final)")
        print(f"  • generate_youtube_description.py     (description)")
        print()
        print("Uso:  python orchestrator.py --stage analysis|assets|render|all")
        return

    chain = chains[args.stage]
    failed = []
    for script, desc in chain:
        ok = run_script(script, desc, dry_run=args.dry_run)
        if not ok:
            failed.append(script)
            print(f"\n[WARN] {script} falló. Continuando...")

    print()
    print("="*70)
    print(f"RESUMEN: {len(chain)-len(failed)}/{len(chain)} OK")
    if failed:
        print(f"FALLARON: {failed}")
    print("="*70)

if __name__ == "__main__":
    main()
