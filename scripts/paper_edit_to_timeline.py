"""Construye timeline_v3.json desde un paper_edit.md aprobado.

CIERRA EL GAP del flujo: clip_annotation_to_timeline.py genera un timeline
cronológico simple (por filename); este script genera uno NARRATIVE-DRIVEN
respetando los 28 beats del paper_edit (incluye cold open, climax al 78%, etc).

El paper_edit.md debe contener un bloque YAML estructurado con los beats:

  ```yaml beats
  beats:
    - n: 1
      src: GX013971.MP4
      in: 157           # segundos absolutos
      out: 160
      rol: hook         # rol_editorial
      note: "cold open uy uy uy"
      # opcionales:
      # pull_quote: "frase literal del transcript"
      # quote_offset: 0.5   # segundos desde `in` donde aparece el quote
      # quote_dur: 4.0      # duración del quote en pantalla
  chapters:
    - title: "Cold open"
      start: 0
      end: 33
    ...
  ```

Si el paper_edit no tiene ese bloque (proyectos viejos), el script falla con
instrucciones. Para que `build_paper_edit.py` lo emita por default, ver la
sección final de ese script.

Uso:
  python scripts/paper_edit_to_timeline.py <viaje>
  python scripts/paper_edit_to_timeline.py projects/<viaje>
  python scripts/paper_edit_to_timeline.py <viaje> --force      # sobrescribe timeline_v3.json
  python scripts/paper_edit_to_timeline.py <viaje> --output other.json
"""
import sys, io, json, re, argparse
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    print("[ERR] Falta PyYAML. pip install pyyaml")
    sys.exit(1)

PROJ = Path(__file__).resolve().parent.parent


def extract_yaml_block(md_text: str) -> dict:
    """Extrae el bloque ```yaml beats ... ``` del paper_edit.md.
    Acepta ``` ```yaml beats``` o ```yaml o ```yaml beats```."""
    patterns = [
        r"```yaml beats\s*\n(.*?)```",
        r"```yaml\s+beats\s*\n(.*?)```",
        r"```yaml\s*\n(beats:.*?)```",
    ]
    for pat in patterns:
        m = re.search(pat, md_text, re.DOTALL)
        if m:
            return yaml.safe_load(m.group(1))
    return None


def normalize_beat(beat: dict) -> dict:
    """Valida y normaliza un beat."""
    required = {"src", "in", "out", "rol"}
    missing = required - set(beat.keys())
    if missing:
        raise ValueError(f"beat #{beat.get('n','?')} falta campos: {missing}")
    return {
        "n": beat.get("n"),
        "src": beat["src"],
        "in": float(beat["in"]),
        "out": float(beat["out"]),
        "rol": beat["rol"],
        "note": beat.get("note", ""),
        "pull_quote": beat.get("pull_quote"),
        "quote_offset": beat.get("quote_offset"),
        "quote_dur": beat.get("quote_dur", 4.0),
    }


def build_timeline(data: dict, title: str) -> dict:
    """Convierte beats + chapters parseados a estructura timeline_v3.json."""
    beats = [normalize_beat(b) for b in data.get("beats", [])]
    chapters = data.get("chapters", [])
    if not beats:
        raise ValueError("Sin beats en el paper_edit YAML")

    clips = []
    for b in beats:
        dur = b["out"] - b["in"]
        if dur <= 0:
            raise ValueError(f"beat #{b['n']} ({b['src']}): out ({b['out']}) <= in ({b['in']})")
        clip = {
            "src": b["src"],
            "in": b["in"],
            "out": b["out"],
            "rotate180": True,    # GoPro chin mount default; orientation_combine ya validó
            "speed": 1.0,
            "act": b["rol"],
            "rol_editorial": b["rol"],
            "note": b["note"],
        }
        if b["pull_quote"]:
            clip["pull_quote"] = b["pull_quote"]
            if b["quote_offset"] is not None:
                clip["quote_start"] = float(b["quote_offset"])
                clip["quote_end"] = float(b["quote_offset"]) + min(float(b["quote_dur"]), dur - float(b["quote_offset"]))
        clips.append(clip)

    # Total + verificar climax
    total = sum(c["out"] - c["in"] for c in clips)
    climax_idx = next((i for i, b in enumerate(beats) if b["rol"] == "climax" and "climax" in b["note"].lower()), None)
    if climax_idx is None:
        # fallback: el ÚLTIMO clip con rol=climax es el principal
        climax_indices = [i for i, b in enumerate(beats) if b["rol"] == "climax"]
        climax_idx = climax_indices[-1] if climax_indices else None
    if climax_idx is not None:
        climax_start = sum(c["out"] - c["in"] for c in clips[:climax_idx])
        climax_end = climax_start + (clips[climax_idx]["out"] - clips[climax_idx]["in"])
        climax_pct = 100 * climax_start / total
        print(f"Climax principal en beat #{beats[climax_idx]['n']} ({clips[climax_idx]['src']})")
        print(f"  posicion: {climax_start:.0f}s-{climax_end:.0f}s = {climax_pct:.1f}% (G5 sano: 55-85%)")
        if not (55 <= climax_pct <= 85):
            print(f"  [WARN] G5 fuera de rango — validate_pacing lo flageara")

    # Chapters: si están en YAML, usarlos; si no, derivar de los beats
    if not chapters:
        chapters = [{"start": 0, "end": total, "title": "Video"}]
    else:
        # Ajustar último end al total real
        if chapters[-1].get("end") != total:
            print(f"[INFO] Ultimo chapter end ajustado: {chapters[-1].get('end')} -> {total}")
            chapters[-1]["end"] = total

    # render_v3.py espera output como STRING (nombre del .mp4),
    # no como dict de config (fps/width se manejan internamente).
    safe = "".join(c if c.isalnum() else "_" for c in title.lower()).strip("_")
    return {
        "version": "v3",
        "title": title,
        "_built_from": "work/paper_edit.md (bloque yaml beats)",
        "_built_by": "scripts/paper_edit_to_timeline.py",
        "music_tracks": [],  # music_scheduler los completa
        "chapters": chapters,
        "clips": clips,
        "output": f"vlog_v3_{safe}.mp4",
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje", help="Slug del viaje (ej. providencia_v3) o path al proyecto (projects/providencia_v3)")
    ap.add_argument("--force", action="store_true", help="Sobrescribe timeline_v3.json existente")
    ap.add_argument("--output", default=None, help="Path al timeline.json output (default: <pdir>/work/timeline_v3.json)")
    ap.add_argument("--paper-edit", default=None, help="Path al paper_edit.md alternativo (ej. paper_edit_v4.md para iteración paralela). Default: <pdir>/work/paper_edit.md")
    args = ap.parse_args()

    # Resolver slug O path (mismo patrón que el resto del flujo)
    arg_path = Path(args.viaje)
    pdir = arg_path.resolve() if arg_path.is_dir() else (PROJ / "projects" / args.viaje)
    if not pdir.exists():
        sys.exit(f"[ERR] No existe: {pdir}")

    if args.paper_edit:
        pe = Path(args.paper_edit)
        paper_edit = pe if pe.is_absolute() else (pdir / "work" / pe.name)
    else:
        paper_edit = pdir / "work" / "paper_edit.md"
    if not paper_edit.exists():
        sys.exit(f"[ERR] Falta {paper_edit}. Correr primero build_paper_edit.py")
    print(f"Paper edit: {paper_edit.relative_to(PROJ) if PROJ in paper_edit.parents else paper_edit}")

    md_text = paper_edit.read_text(encoding="utf-8")

    # approved: true?
    if "approved: true" not in md_text.lower().replace(" ", ""):
        # Pueden existir variaciones con espacio: `approved: true`
        approved_match = re.search(r'approved\s*:\s*true', md_text, re.IGNORECASE)
        if not approved_match:
            sys.exit("[ERR] paper_edit.md no esta aprobado (approved: false). Aprobar antes.")

    data = extract_yaml_block(md_text)
    if not data:
        sys.exit(
            "[ERR] paper_edit.md no contiene un bloque ```yaml beats``` estructurado.\n"
            "      Agregar al final del paper_edit un bloque como:\n"
            "      ```yaml beats\n"
            "      beats:\n"
            "        - n: 1\n"
            "          src: GX012345.MP4\n"
            "          in: 157\n"
            "          out: 160\n"
            "          rol: hook\n"
            "          note: 'cold open'\n"
            "      chapters:\n"
            "        - title: 'Cold open'\n"
            "          start: 0\n"
            "          end: 3\n"
            "      ```"
        )

    # Title: from status.yaml or fallback
    title = pdir.name
    status_path = pdir / "status.yaml"
    if status_path.exists():
        try:
            status = yaml.safe_load(status_path.read_text(encoding="utf-8"))
            title = status.get("project", {}).get("title", pdir.name)
        except Exception:
            pass

    timeline = build_timeline(data, title)

    out_path = Path(args.output) if args.output else (pdir / "work" / "timeline_v3.json")
    # Siempre preserva enriquecimientos del timeline existente (music_scheduler,
    # sfx_mapper, auto_mark_ken_burns ya pueden haber corrido).
    # --force no afecta preservación; solo está por compat con otros scripts.
    if out_path.exists():
        prev = json.loads(out_path.read_text(encoding="utf-8"))
        # Keys que enriquecen el timeline downstream:
        #   music_scheduler: music_tracks, music_schedule
        #   sfx_mapper / snap_sfx_to_beats: sfx
        #   assign_ambient_track: ambient_track, ambient_volume
        for k in ("music_tracks", "music_schedule", "sfx",
                  "ambient_track", "ambient_volume"):
            if k in prev and not timeline.get(k):
                timeline[k] = prev[k]
                n = len(prev[k]) if isinstance(prev[k], (list, dict)) else 1
                print(f"[INFO] Preservado {k} ({n}) del timeline anterior")
        # Preserva ken_burns por clip (match por src+in)
        prev_by_src = {(c["src"], c["in"]): c for c in prev.get("clips", [])}
        kb_count = 0
        for c in timeline["clips"]:
            key = (c["src"], c["in"])
            if key in prev_by_src and "ken_burns" in prev_by_src[key]:
                c["ken_burns"] = prev_by_src[key]["ken_burns"]
                kb_count += 1
        if kb_count:
            print(f"[INFO] Preservado ken_burns en {kb_count} clips")

    total = sum(c["out"] - c["in"] for c in timeline["clips"])
    out_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        display = out_path.relative_to(PROJ)
    except ValueError:
        display = out_path
    print(f"\n[OK] {display}")
    print(f"     clips: {len(timeline['clips'])} | chapters: {len(timeline['chapters'])} | duracion: {total:.1f}s = {total/60:.2f} min")


if __name__ == "__main__":
    main()
