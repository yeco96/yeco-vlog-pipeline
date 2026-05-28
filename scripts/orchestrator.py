"""Orquestador del pipeline. Corre los scripts en orden sobre un proyecto.

Cada viaje vive self-contained en `projects/<viaje>/`. El orquestador acepta
el slug del viaje y le pasa `projects/<viaje>` como argumento a cada script
de la cadena (los scripts modernos lo aceptan; los pocos que no — se omiten
con [SKIP] y se anotan en docs/04_TROUBLESHOOTING.md si hace falta).

Uso:
    python orchestrator.py <viaje> --stage analysis    # Fase 3: análisis (~45-90 min CPU)
    python orchestrator.py <viaje> --stage assets      # post-render: música + thumbs
    python orchestrator.py <viaje> --stage render      # render (timeline_v3.json ya hecho)
    python orchestrator.py <viaje> --stage all
    python orchestrator.py --list                      # listar cadenas sin proyecto

Pasos manuales (no van acá):
    - whisper_retranscribe_largev3.py    re-transcripción de clips críticos
    - render_v3.py <timeline>            render principal (toma timeline como arg)
    - generate_srt.py / generate_youtube_description.py / generate_final_thumbnail.py
"""
import sys, subprocess, time, argparse, io
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
PYTHON = sys.executable

# Fase 3: análisis automático (~45-90 min CPU). Cada script recibe
# `projects/<viaje>` como primer arg. Orden refleja docs/COMO_HACER_UN_VIDEO.md.
ANALYSIS_CHAIN = [
    ("inventory.py",                 "Inventario ffprobe de los clips raw"),
    ("detect_rotation.py",           "Detección de rotación por metadata"),
    ("detect_orientation_cv.py",     "Detección de rotación por brillo CV"),
    ("orientation_combine.py",       "Combina rotación meta + CV (CRÍTICO)"),
    ("extract_gps_batch.py",         "Extracción GPS de metadata GoPro"),
    ("geocode_route.py",             "Reverse-geocode 1 punto por clip"),
    ("build_route_map.py",           "Mapa HTML interactivo (folium)"),
    ("whisper_batch.py",             "Transcripción Whisper medium (LENTO ~30 min)"),
    ("analyze_intensity.py",         "Loudness ebur128 + frame diff + visual metrics"),
    ("score_adrenaline.py",          "Score acción + voz exclamativa + GPS speed"),
    ("score_cinematic.py",           "Score paisajes + contraste + altitud"),
    ("score_story.py",               "Score densidad speech + drama markers"),
    ("build_creative_summary.py",    "EDITORIAL_REVIEW.md con multi-dim gems"),
]

# Post-render: música + thumbs. Asume render_v3.py ya corrió.
ASSETS_CHAIN = [
    ("download_music_v3.py",         "Descarga tracks Pixabay (si no están en music/)"),
    ("analyze_music_beats.py",       "Beats/BPM/downbeats por track (cache)"),
    ("find_face_frames.py",          "Detecta frames con cara para thumbnail"),
    ("generate_thumbnail_variants.py","5 thumbnails con texto distinto"),
]

# Render: validaciones que SÍ van en cadena. El render_v3.py y los post-render
# (srt, description, thumb final) se corren aparte porque toman flags.
RENDER_CHAIN = [
    ("validate_pacing.py",           "5 chequeos de pacing sobre timeline_v3.json"),
    ("validate_upload_readiness.py", "Checklist pre-upload (aspect, loudness, SRT…)"),
]

CHAINS = {
    "analysis": ANALYSIS_CHAIN,
    "assets":   ASSETS_CHAIN,
    "render":   RENDER_CHAIN,
    "all":      ANALYSIS_CHAIN + ASSETS_CHAIN + RENDER_CHAIN,
}

# Scripts que NO toman `projects/<viaje>` como primer arg (sin args / globales).
NO_PROJECT_ARG = {
    "download_music_v3.py",   # opera sobre music/ raíz
    "analyze_music_beats.py", # opera sobre music/ raíz, cachea .beats.json
}


def project_dir(viaje):
    """Resuelve y valida projects/<viaje>/."""
    pdir = REPO_ROOT / "projects" / viaje
    if not pdir.exists():
        sys.exit(f"[ERR] No existe: {pdir}\n      Crear con: python scripts/new_project.py {viaje}")
    return pdir


def run_script(script_name, description, proj_arg, dry_run=False):
    script_path = SCRIPTS_DIR / script_name
    if not script_path.exists():
        print(f"[SKIP] No existe: {script_path}")
        return True
    args = [PYTHON, str(script_path)]
    if proj_arg and script_name not in NO_PROJECT_ARG:
        args.append(str(proj_arg))
    print(f"\n{'='*70}")
    print(f"▶  {script_name}  — {description}")
    if proj_arg and script_name not in NO_PROJECT_ARG:
        print(f"   arg: {proj_arg}")
    print(f"{'='*70}")
    if dry_run:
        print("   (dry-run, no se ejecuta)")
        return True
    t0 = time.time()
    r = subprocess.run(args)
    elapsed = time.time() - t0
    status = "OK" if r.returncode == 0 else "FAIL"
    print(f"\n[{status}] {script_name} ({elapsed:.1f}s, exit={r.returncode})")
    return r.returncode == 0


def print_listing():
    for stage_name, chain in CHAINS.items():
        if stage_name == "all":
            continue
        print(f"\n=== {stage_name.upper()} ===")
        for s, d in chain:
            tag = "  " if s not in NO_PROJECT_ARG else "≠ "  # ≠ = no toma viaje
            print(f"  {tag}{s:<32} {d}")
    print()
    print("Leyenda:  ≠ = script global, no recibe projects/<viaje>")
    print()
    print("Scripts NO en chain (correr manualmente con sus argumentos):")
    print("  - whisper_retranscribe_largev3.py    re-transcribir clips críticos")
    print("  - render_v3.py <timeline.json>       render principal")
    print("  - generate_srt.py                    subtítulos")
    print("  - generate_final_thumbnail.py        thumbnail final")
    print("  - generate_youtube_description.py    description YouTube")
    print()
    print("Uso:  python orchestrator.py <viaje> --stage analysis|assets|render|all")


def main():
    parser = argparse.ArgumentParser(description="Orquestador del pipeline de un viaje.")
    parser.add_argument("viaje", nargs="?", help="Slug del viaje (carpeta en projects/)")
    parser.add_argument("--stage", choices=["analysis", "assets", "render", "all"],
                        help="Qué cadena ejecutar")
    parser.add_argument("--list", action="store_true",
                        help="Listar cadenas sin ejecutar (no requiere viaje)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Mostrar qué se ejecutaría sin correr nada")
    args = parser.parse_args()

    if args.list or (not args.viaje and not args.stage):
        print_listing()
        return

    if not args.viaje:
        sys.exit("[ERR] Falta el slug del viaje.\n      python orchestrator.py <viaje> --stage analysis")
    if not args.stage:
        sys.exit("[ERR] Falta --stage.\n      python orchestrator.py <viaje> --stage analysis")

    proj_arg = project_dir(args.viaje)
    chain = CHAINS[args.stage]
    failed = []
    for script, desc in chain:
        ok = run_script(script, desc, proj_arg, dry_run=args.dry_run)
        if not ok:
            failed.append(script)
            print(f"\n[WARN] {script} falló. Continuando...")

    print()
    print("=" * 70)
    print(f"RESUMEN {args.viaje} / {args.stage}: {len(chain)-len(failed)}/{len(chain)} OK")
    if failed:
        print(f"FALLARON: {failed}")
    print("=" * 70)


if __name__ == "__main__":
    main()
