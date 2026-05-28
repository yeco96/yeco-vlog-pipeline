"""[STUB / WORK IN PROGRESS]
Lee clip_annotation.yaml y emite un timeline_v3.json automáticamente.

Pieza CRÍTICA pendiente del seed. Por ahora skeleton que documenta la
transformación esperada. Cuando esté completo, elimina el paso manual de
Claude codeando build_timeline_v3.py por viaje.

Uso futuro:
    python clip_annotation_to_timeline.py clip_annotation.yaml > timeline_v3.json
"""
import sys, os, json, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    import yaml
except ImportError:
    print("[ERR] Falta PyYAML. Instalar: pip install PyYAML")
    sys.exit(1)

PROJ_ROOT = os.environ.get("VLOG_PROJECT_ROOT", r"C:\Users\Usuario\Videos\video")
WORK = os.path.join(PROJ_ROOT, "work")

def parse_time(t):
    """Convierte 'M:SS' o 'H:MM:SS' o seconds a float seconds."""
    if isinstance(t, (int, float)): return float(t)
    if isinstance(t, str):
        parts = t.split(":")
        if len(parts) == 2:
            return int(parts[0])*60 + float(parts[1])
        if len(parts) == 3:
            return int(parts[0])*3600 + int(parts[1])*60 + float(parts[2])
        if t == "end": return None
        return float(t)
    return 0

def annotation_to_timeline(annot, orient=None):
    """Convierte anotación YAML a timeline dict.

    Estrategia (TODO refinar):
    1. Filtrar clips con importancia != "baja" y sin excluir total
    2. Por cada clip importante, generar entry(ies) del timeline:
       - Si tiene timestamps_clave: una entry por cada tag relevante
       - Si no: una entry usando todo el clip (recortado al medio si muy largo)
    3. Aplicar exclusiones
    4. Marcar climax si está señalado
    5. Auto-asignar timestamps narrativos en chapter intros
    6. Auto-asignar pull-quotes desde transcripts cross-ref
    7. Asignar música por mood según acto/orden
    """
    orient = orient or {}
    meta = annot.get("meta", {})
    clips_annot = annot.get("clips", {})
    climax = annot.get("climax", {})
    privacidad = annot.get("privacidad", {})
    no_show_clips = set(privacidad.get("no_mostrar_clips", []))

    timeline_clips = []

    # Cold open desde climax
    if climax and climax.get("usar_en_cold_open"):
        clip_name = climax.get("clip", "") + ".MP4" if not climax.get("clip","").endswith(".MP4") else climax.get("clip")
        t = parse_time(climax.get("timestamp", 0))
        timeline_clips.append({
            "src": clip_name,
            "in": max(0, t - 1),
            "out": t + 5,
            "rotate180": orient.get(clip_name, {}).get("final_flip", False),
            "speed": 0.65,
            "act": "cold_open",
            "note": f"COLD OPEN - climax {climax.get('descripcion','')}",
        })

    # Procesar clips por orden alfabético (TODO: cronológico real con creation_time)
    for name, info in sorted(clips_annot.items()):
        src = name if name.endswith(".MP4") else name + ".MP4"
        if src in no_show_clips: continue
        if info.get("importancia") == "baja": continue
        if info.get("excluir") and any(e.get("desde") == "0:00" and e.get("hasta") == "end"
                                       for e in info.get("excluir",[])): continue

        # TODO: usar timestamps_clave si existen
        # TODO: aplicar excluir ranges
        # TODO: tomar quote del cross_reference output

        # Por ahora: skeleton entry simple
        timeline_clips.append({
            "src": src,
            "in": 0,
            "out": 30,  # TODO: usar duración real / clip
            "rotate180": orient.get(src, {}).get("final_flip", False),
            "speed": 1.0,
            "act": "interlude",
            "note": info.get("contenido", ""),
        })

    timeline = {
        "version": 3,
        "title": meta.get("viaje", "Untitled"),
        "music_tracks": ["01_intro_adventure.mp3", "05_main_alive.mp3", "06_epic_adventure.mp3"],
        "chapters": [{"start": 0.0, "end": 30.0, "title": "Intro"}],
        "clips": timeline_clips,
        "output": f"vlog_v3_{meta.get('viaje','untitled').lower().replace(' ','_')}.mp4",
    }
    return timeline

def main():
    if len(sys.argv) < 2:
        print("Uso: python clip_annotation_to_timeline.py clip_annotation.yaml [output.json]")
        sys.exit(1)

    yaml_path = sys.argv[1]
    if not os.path.exists(yaml_path):
        print(f"[ERR] No existe: {yaml_path}")
        sys.exit(1)

    with open(yaml_path, encoding='utf-8') as f:
        annot = yaml.safe_load(f)

    # Cargar orientation si existe
    orient_path = os.path.join(WORK, "orientation_final.json")
    orient = {}
    if os.path.exists(orient_path):
        with open(orient_path, encoding='utf-8') as f:
            orient = json.load(f)

    timeline = annotation_to_timeline(annot, orient)

    out = sys.argv[2] if len(sys.argv) >= 3 else os.path.join(WORK, "timeline_v3.json")
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(timeline, f, ensure_ascii=False, indent=2)

    print(f"⚠️  ESTE ES UN STUB. Output: {out}")
    print(f"   {len(timeline['clips'])} clips generados (esquema mínimo)")
    print()
    print("PENDIENTE para producción:")
    print("  - Ordenamiento cronológico real (creation_time + chapter)")
    print("  - Aplicación de excluir ranges")
    print("  - Pull-quotes desde cross_reference output")
    print("  - Distribución de chapters automática")
    print("  - Asignación de música por mood/escena")
    print("  - Stats/timestamps automáticos")
    print()
    print("Mientras eso esté listo: usar como base, Claude refina manualmente.")

if __name__ == "__main__":
    main()
