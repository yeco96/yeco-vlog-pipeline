r"""Pre-llena overlays (timestamps + chapter titles + stats) en un timeline
existente. Idempotente: NO sobrescribe campos que el humano ya editó.

Por qué importa: el agent de audit cinematográfico identificó que los 4 viajes
activos tienen 1-8 stats/timestamps cuando los referentes (Nicoya hit 17K)
usan 10+. La feature está implementada en render_v3, sólo faltaba poblar.

Reglas:

  1. timestamp: para el PRIMER clip de cada capítulo + cada clip largo (>30s)
     sin timestamp, derivado de `creation_time` del inventory.
     Formato "HH:MM AM/PM · LUGAR" (lugar desde geocode).

  2. title: para el PRIMER clip de cada capítulo, usar el nombre del chapter.

  3. stats: para el clip marcado climax + outro: derivar de datos_viaje del YAML
     ("123 KM · 2 DÍAS · 1 CAÍDA"). Opcional, solo si datos_viaje está en YAML.

NO toca clips que ya tienen el field. Marca cada inserción con `_overlay_auto: true`.

Uso:
  python scripts/auto_populate_overlays.py projects/<viaje>/work/timeline_v3.json
  python scripts/auto_populate_overlays.py <timeline> --dry-run
"""
import json, sys, io, argparse
from pathlib import Path
from datetime import datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def load_json(p):
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding='utf-8'))


def derive_project_dir(timeline_path):
    parts = Path(timeline_path).resolve().parts
    if "projects" in parts:
        idx = parts.index("projects")
        if idx + 1 < len(parts):
            return Path(*parts[:idx + 2])
    return None


def parse_creation_time(t_str):
    """ffprobe creation_time: '2026-05-19T13:24:01.000000Z' → datetime."""
    if not t_str:
        return None
    try:
        return datetime.fromisoformat(t_str.replace("Z", "+00:00"))
    except Exception:
        return None


def format_hour(dt):
    """13:24 → '1:24 PM'."""
    if not dt:
        return ""
    return dt.strftime("%I:%M %p").lstrip("0")


def derive_horas_from_gps(gps_track):
    """Horas totales del viaje desde gps_track: max(last.time) - min(first.time).

    Filtra timestamps GoPro inválidos (años <2020). Devuelve int o None.
    """
    if not gps_track or "clips" not in gps_track:
        return None
    times = []
    for info in gps_track["clips"].values():
        for slot in ("first", "last"):
            t_str = (info.get(slot) or {}).get("time")
            if not t_str:
                continue
            try:
                dt = datetime.fromisoformat(t_str.replace("Z", "+00:00"))
                if dt.year >= 2020:
                    times.append(dt)
            except Exception:
                pass
    if len(times) < 2:
        return None
    delta = max(times) - min(times)
    horas = int(round(delta.total_seconds() / 3600))
    if horas < 1 or horas > 72:
        return None
    return horas


def derive_lugares_from_geocode(geocode):
    """Count distinct places del geocode (excluye '?' y vacíos)."""
    if not geocode:
        return 0
    seen = set()
    for entry in geocode.values():
        place = (entry or {}).get("place", "").strip()
        if place and place != "?":
            seen.add(place)
    return len(seen)


def chapter_for_clip_idx(clip_idx, n_clips, chapters):
    """Devuelve nombre del chapter al que pertenece el clip por orden cronológico."""
    if not chapters:
        return None
    # Approximación: chapter por posición proporcional
    pos = clip_idx / max(n_clips - 1, 1)
    for ch in chapters:
        ch_start_pct = ch.get("start", 0) / max(chapters[-1].get("end", 1), 1)
        ch_end_pct = ch.get("end", 0) / max(chapters[-1].get("end", 1), 1)
        if ch_start_pct <= pos < ch_end_pct + 0.01:
            return ch.get("title")
    return chapters[-1].get("title") if chapters else None


def first_clip_of_each_chapter(clips, chapters):
    """Devuelve set de índices que son el PRIMER clip de cada chapter."""
    if not chapters:
        return set()
    total_dur = sum((c["out"] - c["in"]) / c.get("speed", 1.0) for c in clips)
    if total_dur <= 0:
        return set()
    first_idxs = set()
    t_abs = 0.0
    last_chapter = None
    for i, clip in enumerate(clips):
        dur = (clip["out"] - clip["in"]) / clip.get("speed", 1.0)
        # Cual chapter cubre t_abs
        cur_chapter = None
        for ch in chapters:
            if ch["start"] <= t_abs < ch["end"]:
                cur_chapter = ch.get("title")
                break
        if cur_chapter and cur_chapter != last_chapter:
            first_idxs.add(i)
            last_chapter = cur_chapter
        t_abs += dur
    return first_idxs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline")
    ap.add_argument("--dry-run", action="store_true", help="Reportar cambios sin escribir")
    args = ap.parse_args()

    tl_path = Path(args.timeline).resolve()
    timeline = load_json(tl_path)
    if not timeline:
        print(f"[ERR] no se pudo leer {tl_path}")
        sys.exit(1)

    project_dir = derive_project_dir(tl_path)
    inventory = load_json(project_dir / "work" / "inventory.json") if project_dir else None
    geocode = load_json(project_dir / "work" / "geocode.json") if project_dir else {}
    gps_track = load_json(project_dir / "work" / "gps_track.json") if project_dir else None
    # YAML no es JSON — leer como yaml si está disponible
    annotation_yaml = None
    if project_dir:
        ann_path = project_dir / "clip_annotation.yaml"
        if ann_path.exists():
            try:
                import yaml
                annotation_yaml = yaml.safe_load(ann_path.read_text(encoding='utf-8'))
            except Exception:
                annotation_yaml = None

    if not inventory:
        print(f"[ERR] no se encontró inventory.json en {project_dir}/work/")
        sys.exit(2)

    # Index clip name → inventory entry
    inv_by_name = {c["name"]: c for c in inventory["clips"]}
    geocode = geocode or {}

    clips = timeline["clips"]
    chapters = timeline.get("chapters", [])
    first_idxs = first_clip_of_each_chapter(clips, chapters)

    n_timestamp_added = 0
    n_title_added = 0
    n_stats_added = 0

    for i, clip in enumerate(clips):
        src = clip.get("src", "")
        inv_entry = inv_by_name.get(src) or {}
        creation_time = parse_creation_time(inv_entry.get("creation_time"))
        place = (geocode.get(src) or {}).get("place", "")

        # 1. TIMESTAMP — agregar si no existe y tenemos creation_time
        if not clip.get("timestamp", "").strip() and creation_time:
            # Decisión: agregar si es first-of-chapter o si el clip dura >30s
            dur = (clip["out"] - clip["in"]) / clip.get("speed", 1.0)
            if i in first_idxs or dur > 30:
                hour = format_hour(creation_time)
                ts = f"{hour} · {place.upper()}" if place else hour
                if ts.strip():
                    clip["timestamp"] = ts
                    clip["_overlay_auto"] = True
                    n_timestamp_added += 1

        # 2. TITLE — agregar a los first-of-chapter
        if i in first_idxs and not clip.get("title", "").strip():
            ch_title = chapter_for_clip_idx(i, len(clips), chapters)
            if ch_title:
                # Strip prefijos comunes ("I. ", "II. ") para overlay
                import re
                clean = re.sub(r"^[IVX]+\.\s*", "", ch_title).upper()
                clip["title"] = clean
                clip["_overlay_auto"] = True
                n_title_added += 1

        # 3. STATS — para el clip marcado climax y outro
        is_outro = (i == len(clips) - 1)
        is_climax = clip.get("act") == "climax"
        if (is_climax or is_outro) and not clip.get("stats", "").strip() and annotation_yaml:
            datos = annotation_yaml.get("datos_viaje", {}) or {}
            km = datos.get("km_real") or datos.get("km_estimados")
            dias = annotation_yaml.get("meta", {}).get("dias")
            caidas = datos.get("caidas")
            horas = derive_horas_from_gps(gps_track)
            lugares = derive_lugares_from_geocode(geocode)
            parts = []
            if km:
                parts.append(f"{km} KM")
            if horas:
                parts.append(f"{horas} HORA{'S' if horas != 1 else ''}")
            elif dias:
                parts.append(f"{dias} DÍA{'S' if dias != 1 else ''}")
            if caidas is not None and caidas > 0:
                parts.append(f"{caidas} CAÍDA{'S' if caidas != 1 else ''}")
            if lugares and lugares >= 2:
                parts.append(f"{lugares} LUGARES")
            if parts:
                clip["stats"] = " · ".join(parts)
                clip["_overlay_auto"] = True
                n_stats_added += 1

    print(f"Timeline: {tl_path.name}")
    print(f"  Clips: {len(clips)}")
    print(f"  Chapters: {len(chapters)}")
    print(f"  First-of-chapter clips: {len(first_idxs)}")
    print(f"")
    print(f"  Timestamps agregados: {n_timestamp_added}")
    print(f"  Titles agregados:     {n_title_added}")
    print(f"  Stats agregados:      {n_stats_added}")
    print(f"  TOTAL overlays nuevos: {n_timestamp_added + n_title_added + n_stats_added}")

    if args.dry_run:
        print(f"\n--dry-run: NO se escribió. Quitar --dry-run para aplicar.")
        return

    # Guardar timeline_v3_overlaid.json para no sobrescribir el original
    out_path = tl_path.with_name(tl_path.stem + "_overlaid.json")
    out_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"\nGuardado: {out_path}")
    print(f"Para usar: python scripts/render_v3.py {out_path}")
    print(f"O reemplazar el original: mv {out_path} {tl_path}")


if __name__ == "__main__":
    main()
