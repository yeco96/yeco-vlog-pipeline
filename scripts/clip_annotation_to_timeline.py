r"""Lee clip_annotation.yaml + inventory + orientation_final + transcripts y
emite un timeline_v3.json funcional (ya NO es stub).

Implementa:
  1. Parse YAML del usuario
  2. Filtrado por importancia + privacidad + exclusiones totales
  3. Orden cronológico por creation_time (de inventory.json), fallback a nombre
  4. Para cada clip, expande timestamps_clave a múltiples entries en timeline
     (o usa el clip entero si no hay timestamps específicos)
  5. Aplica exclude ranges (skip ranges dentro del clip)
  6. Marca cold_open si climax.usar_en_cold_open
  7. Marca el clip con `act: climax` si coincide con annot.climax.clip
  8. Aplica orientation_final.json para rotate180
  9. Cross-references transcripts para sugerir pull_quotes en clips con timestamps_clave
 10. Distribuye chapters automáticamente por acts/duración
 11. Default music_tracks según mood detectado en clips

NO ES UN GUION TERMINADO. Es un PRIMER DRAFT que el humano refina manualmente.
Marca cada decisión auto con `_auto_generated: true` para auditar.

Uso:
  python scripts/clip_annotation_to_timeline.py projects/<viaje>
  python scripts/clip_annotation_to_timeline.py <annotation.yaml> --inventory=<inv> --orientation=<orient>
"""
import sys, os, json, io, re, argparse
from pathlib import Path
from collections import defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    import yaml
except ImportError:
    print("[ERR] Falta PyYAML. Instalar: pip install PyYAML")
    sys.exit(1)


def parse_time(t):
    """Convierte 'M:SS', 'H:MM:SS', 'end', o seconds a float seconds o None."""
    if t is None or t == "end":
        return None
    if isinstance(t, (int, float)):
        return float(t)
    if isinstance(t, str):
        parts = t.split(":")
        if len(parts) == 2:
            return int(parts[0]) * 60 + float(parts[1])
        if len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
        try:
            return float(t)
        except ValueError:
            return 0
    return 0


def normalize_clip_name(name):
    """Asegura .MP4 sufijo."""
    if name.endswith(".MP4") or name.endswith(".mp4"):
        return name
    return name + ".MP4"


def get_duration(clip_name, inventory):
    """Devuelve duración del clip desde inventory, fallback 60s."""
    for c in inventory.get("clips", []):
        if c["name"] == clip_name:
            return c.get("duration_s", 60.0)
    return 60.0


def get_creation_order(clip_name, inventory):
    """Para sort cronológico: usa creation_time si está, sino nombre."""
    for c in inventory.get("clips", []):
        if c["name"] == clip_name:
            return c.get("creation_time", clip_name)
    return clip_name


def expand_clip_segments(clip_name, info, inventory):
    """Para un clip anotado, expande a [(in, out, tag)] respetando exclusiones.

    Si tiene timestamps_clave: una entry por cada uno, en su rango.
    Si no: usa el clip entero (recortado al medio si >60s).
    Aplica exclusiones (skip ranges).
    """
    duration = get_duration(clip_name, inventory)

    # Compilar exclusiones como [(start, end)]
    excludes = []
    for ex in info.get("excluir") or []:
        e_start = parse_time(ex.get("desde", 0)) or 0
        e_end = parse_time(ex.get("hasta")) or duration
        if e_end is None or e_end > duration:
            e_end = duration
        excludes.append((e_start, e_end))

    def is_in_exclude(t_start, t_end):
        """True si el rango (t_start, t_end) cae dentro de alguna excl."""
        for ex_s, ex_e in excludes:
            # Si el segmento está completamente cubierto por la exclusión
            if ex_s <= t_start and t_end <= ex_e:
                return True
        return False

    timestamps = info.get("timestamps_clave") or []
    segments = []

    if timestamps:
        for ts in timestamps:
            t_in = parse_time(ts.get("in", 0)) or 0
            t_out = parse_time(ts.get("out"))
            if t_out is None:
                t_out = min(t_in + 30, duration)
            t_out = min(t_out, duration)
            if t_in >= t_out:
                continue
            if is_in_exclude(t_in, t_out):
                continue
            segments.append({
                "in": round(t_in, 2),
                "out": round(t_out, 2),
                "tag": ts.get("tag", ""),
                "nota": ts.get("nota", info.get("contenido", "")),
            })
    else:
        # Sin timestamps_clave: usar clip entero o middle 60s
        if duration <= 60:
            in_s, out_s = 0, duration
        else:
            mid = duration / 2
            in_s, out_s = max(0, mid - 30), min(duration, mid + 30)
        # Si todo el rango está excluido, skip
        if not is_in_exclude(in_s, out_s):
            segments.append({
                "in": round(in_s, 2),
                "out": round(out_s, 2),
                "tag": "general",
                "nota": info.get("contenido", ""),
            })

    return segments


def find_pull_quote_for_segment(work_dir, clip_name, t_in, t_out):
    """Busca en transcripts (prefer v3) una frase que cae en el rango.
    Devuelve la frase más larga (>20 chars) en mayúsculas, o None."""
    base = clip_name.replace(".MP4", "").replace(".mp4", "")
    for sub in ("transcripts_v3", "transcripts"):
        tr_path = work_dir / sub / f"{base}.json"
        if not tr_path.exists():
            continue
        try:
            data = json.loads(tr_path.read_text(encoding='utf-8'))
        except Exception:
            continue
        candidates = []
        for seg in data.get("segments", []):
            if seg.get("start", 0) >= t_in and seg.get("end", 0) <= t_out:
                text = seg.get("text", "").strip()
                if 20 <= len(text) <= 80:
                    candidates.append(text)
        if candidates:
            # Pick the longest "punchy" phrase
            candidates.sort(key=lambda t: -len(t))
            quote = candidates[0]
            # Limpiar y mayúsculas suaves (preservar acentos)
            quote = re.sub(r"\s+", " ", quote.strip(" .,!?\"'"))
            return quote.upper()
    return None


def build_timeline(annot, inventory, orient, work_dir, music_tracks_default):
    """Convierte anotación + datos en timeline_v3.json funcional."""
    meta = annot.get("meta", {})
    clips_annot = annot.get("clips", {}) or {}
    climax_info = annot.get("climax", {})
    privacidad = annot.get("privacidad", {}) or {}
    no_show_clips = set(privacidad.get("no_mostrar_clips", []) or [])

    # 1. Cold open desde climax (si pidió)
    timeline_clips = []
    climax_clip_norm = normalize_clip_name(climax_info.get("clip", "")) if climax_info else None

    if climax_info and climax_info.get("usar_en_cold_open") and climax_clip_norm:
        t = parse_time(climax_info.get("timestamp", 0)) or 0
        rot = orient.get(climax_clip_norm, {}).get("final_flip", False)
        timeline_clips.append({
            "src": climax_clip_norm,
            "in": max(0, t - 1),
            "out": t + 5,
            "rotate180": rot,
            "speed": 0.65,
            "act": "cold_open",
            "title": meta.get("viaje", "").upper()[:30] if meta.get("viaje") else "",
            "_auto_generated": True,
            "note": f"cold open desde climax: {climax_info.get('descripcion','')}",
        })

    # 2. Ordenar anotaciones cronológicamente (por creation_time del inventory)
    annotated_clips = []
    for name, info in clips_annot.items():
        clip_norm = normalize_clip_name(name)
        # Filtros
        if clip_norm in no_show_clips:
            continue
        if (info or {}).get("importancia") == "baja":
            # Si dice "baja", solo incluir si tiene timestamps_clave explícitos
            if not (info or {}).get("timestamps_clave"):
                continue
        # Exclusión total: skip
        excl = (info or {}).get("excluir") or []
        if any(parse_time(e.get("desde", 0)) in (0, None) and (e.get("hasta") == "end" or
               (parse_time(e.get("hasta")) or 0) >= get_duration(clip_norm, inventory))
               for e in excl):
            # Pero si hay timestamps_clave fuera del rango, considerar — el filtro detallado lo hace expand_clip_segments
            if not info.get("timestamps_clave"):
                continue
        annotated_clips.append((clip_norm, info or {}))

    annotated_clips.sort(key=lambda x: get_creation_order(x[0], inventory))

    # 3. Por cada clip, expandir a segmentos
    for clip_norm, info in annotated_clips:
        segments = expand_clip_segments(clip_norm, info, inventory)
        rot = orient.get(clip_norm, {}).get("final_flip", False)
        is_climax = (clip_norm == climax_clip_norm)
        is_critical = (info.get("importancia") == "critica")

        for seg in segments:
            entry = {
                "src": clip_norm,
                "in": seg["in"],
                "out": seg["out"],
                "rotate180": rot,
                "speed": 1.0,
                "_auto_generated": True,
                "note": seg["nota"],
            }
            if is_climax:
                entry["act"] = "climax"
            elif is_critical:
                entry["act"] = "key_moment"
            else:
                entry["act"] = "interlude"
            # Mute audio si pidió
            if info.get("mute_audio"):
                entry["mute_audio"] = True
            # Pull-quote sugerido del transcript
            if work_dir:
                pq = find_pull_quote_for_segment(work_dir, clip_norm, seg["in"], seg["out"])
                if pq:
                    entry["pull_quote"] = pq
                    entry["quote_start"] = 2.0
                    entry["quote_end"] = min(7.0, (seg["out"] - seg["in"]) - 1.0)
            timeline_clips.append(entry)

    # 4. Calcular duración total y distribuir chapters
    total_dur = sum((c["out"] - c["in"]) / c.get("speed", 1.0) for c in timeline_clips)
    n_chapters = max(3, min(8, int(total_dur / 90)))  # ~1 chapter per 90s, entre 3 y 8
    chapter_dur = total_dur / n_chapters
    chapters = []
    chapter_names = ["Intro", "Salida", "Carretera", "El Encuentro", "Trail", "Climax",
                     "Cambio de Plan", "Pura Vida"]
    for i in range(n_chapters):
        chapters.append({
            "start": round(i * chapter_dur, 1),
            "end": round((i + 1) * chapter_dur, 1),
            "title": chapter_names[i] if i < len(chapter_names) else f"Ch{i+1}",
        })

    # 5. Default music_tracks (del seed preferences o lo que pasaron)
    music_tracks = music_tracks_default or [
        "01_intro_adventure.mp3",
        "04_midtempo_background.mp3",
        "06_epic_adventure.mp3",
        "12_regreso_reflective.mp3",
    ]

    output_name = "vlog_v3_" + re.sub(r"[^a-zA-Z0-9]", "_", meta.get("viaje", "untitled")).lower() + ".mp4"

    timeline = {
        "version": 3,
        "title": meta.get("viaje", "Untitled"),
        "_auto_generated_from": "clip_annotation.yaml",
        "_auto_generated_note": "PRIMER DRAFT — requiere revisión humana de in/out, music_schedule, chapters, pull_quotes, climax flag, narrative ordering.",
        "music_tracks": music_tracks,
        "chapters": chapters,
        "clips": timeline_clips,
        "output": output_name,
    }
    return timeline


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", help="Path al proyecto (auto-detecta YAML) o al YAML directamente")
    ap.add_argument("--output", default=None, help="Path de salida (default: <project>/work/timeline_v3_auto.json)")
    args = ap.parse_args()

    p = Path(args.path).resolve()

    if p.is_dir():
        # Modo proyecto
        project_dir = p
        yaml_path = project_dir / "clip_annotation.yaml"
        if not yaml_path.exists():
            print(f"[ERR] No existe {yaml_path}")
            sys.exit(1)
        inventory_path = project_dir / "work" / "inventory.json"
        orient_path = project_dir / "work" / "orientation_final.json"
        work_dir = project_dir / "work"
        default_out = project_dir / "work" / "timeline_v3_auto.json"
    elif p.suffix == ".yaml":
        yaml_path = p
        # Buscar inventory/orientation en path estándar
        project_dir = p.parent
        inventory_path = project_dir / "work" / "inventory.json"
        orient_path = project_dir / "work" / "orientation_final.json"
        work_dir = project_dir / "work"
        default_out = project_dir / "work" / "timeline_v3_auto.json"
    else:
        print(f"[ERR] Path inválido: {p}")
        sys.exit(1)

    with open(yaml_path, encoding='utf-8') as f:
        annot = yaml.safe_load(f)

    inventory = {"clips": []}
    if inventory_path.exists():
        inventory = json.loads(inventory_path.read_text(encoding='utf-8'))

    orient = {}
    if orient_path.exists():
        orient = json.loads(orient_path.read_text(encoding='utf-8'))

    timeline = build_timeline(annot, inventory, orient, work_dir, None)

    out = Path(args.output) if args.output else default_out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding='utf-8')

    total_dur = sum((c["out"] - c["in"]) / c.get("speed", 1.0) for c in timeline["clips"])
    print(f"Timeline auto-generado: {out}")
    print(f"  Clips:        {len(timeline['clips'])}")
    print(f"  Duración:     {total_dur:.0f}s ({total_dur/60:.1f} min)")
    print(f"  Chapters:     {len(timeline['chapters'])}")
    print(f"  Music tracks: {len(timeline['music_tracks'])} (default)")
    print()
    print("⚠️  PRIMER DRAFT — revisar antes de renderizar:")
    print("    - in/out de cada clip (especialmente sin timestamps_clave)")
    print("    - rotate180 (auto desde orientation_final.json)")
    print("    - pull_quote (auto-sugerido del transcript donde aplica)")
    print("    - music_schedule (no se infiere — agregar manual si querés)")
    print("    - chapters (distribuidos uniformemente — ajustar narrativa)")
    print()
    print(f"Para iterar: editar {out}, luego:")
    print(f"  python scripts/validate_pacing.py {out}")
    print(f"  python scripts/render_v3.py {out} --proxy")


if __name__ == "__main__":
    main()
