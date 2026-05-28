r"""Pre-clasifica `rol_editorial` por clip en clip_annotation.yaml.

Por qué importa: que el humano tenga que ir clip por clip eligiendo entre
14 roles editoriales es trabajo pesado. Mejor que la AI haga una primera
pasada con criterio (adrenaline, transcripts, geocode, notas del usuario)
y el humano sólo corrija excepciones, descartes o errores.

Reglas de la propuesta:
  1. **Preserva** rol_editorial existente en el YAML (NO sobrescribe ediciones humanas).
  2. **Top adrenaline del viaje** → climax.
  3. **Primer clip cronológico con place** → salida.
  4. **Último clip cronológico con place** → payoff.
  5. Resto: heurística sobre notas + transcript + adrenaline + duración + place.

Imprime resumen al final: cuántos clips por rol + lista de roles ASIGNADOS
por la AI (con 🤖) vs. mantenidos del usuario (con 👤).

Inputs:
  - work/inventory.json
  - work/adrenaline.json
  - work/geocode.json
  - work/transcripts*/
  - clip_annotation.yaml (lee + escribe)

Uso:
  python scripts/propose_clip_roles.py <viaje>
  python scripts/propose_clip_roles.py <viaje> --dry-run    # solo imprime
  python scripts/propose_clip_roles.py <viaje> --force      # reescribe roles existentes
"""
import sys, io, json, argparse
from pathlib import Path
from datetime import datetime
from collections import Counter

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    print("[ERR] requiere PyYAML")
    sys.exit(1)

PROJ = Path(__file__).resolve().parent.parent

# Mismas keyword pools que build_story_report.classify_role
TENSION_WORDS = {"cuidado", "chocá", "choca", "se me", "casi", "no se que",
                 "peligroso", "peligro", "se cayó", "caída", "qué susto",
                 "se jode", "se descarga"}
WONDER_WORDS = {"qué bonito", "qué chiva", "mirá", "tremendo", "wow",
                "increíble", "espectacular", "qué lugar", "qué vista"}
HUMOR_WORDS = {"jaja", "jajaja", "ay no", "pura vida", "mae"}
PROBLEM_WORDS = {"llanta", "batería", "se quedó", "se apagó", "lluvia",
                 "barro", "se atascó", "se pinchó", "se nos paró",
                 "mecánico", "taller", "reparar"}
HUMAN_WORDS = {"señora", "señor", "muchachos", "gracias", "muchas gracias",
               "buenas", "saludos", "pura vida"}

VALID_ROLES = {
    "hook", "contexto", "salida", "ruta", "paisaje_premium",
    "problema_tecnico", "momento_humano", "humor_caida", "offroad",
    "climax", "payoff", "cierre", "broll", "descarte",
}


def load_json(p):
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def load_transcripts(pdir):
    out = {}
    for sub in ("transcripts_v3", "transcripts"):
        d = pdir / "work" / sub
        if not d.exists():
            continue
        for p in d.glob("*.json"):
            if p.stem in out:
                continue
            try:
                out[p.stem] = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                pass
    return out


def parse_dt(s):
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt if dt.year >= 2020 else None
    except Exception:
        return None


def get_place(name, geocode):
    if not geocode:
        return None
    stem = name.replace(".MP4", "")
    info = geocode.get(stem) or geocode.get(name) or {}
    p = info.get("place")
    return None if p in (None, "?", "") else p


def transcript_text_for(stem, transcripts):
    tr = transcripts.get(stem)
    if not tr:
        return ""
    return " ".join((s.get("text") or "").strip() for s in tr.get("segments", []))


def adrenaline_by_clip(adr):
    out = {}
    for s in (adr or {}).get("top_segments", []):
        c = s.get("clip")
        out[c] = max(out.get(c, 0), s.get("score", 0))
    return out


def classify_role(name, dur, adr_max, place, user_note, transcript_txt):
    note = (user_note or "").lower()
    tx = (transcript_txt or "").lower()
    combined = note + " " + tx

    # Pistas explícitas del usuario primero (notas)
    if any(w in note for w in ("caída", "caida", "se cayó", "se cae")):
        return "humor_caida"
    if any(w in note for w in ("entrevista", "encuentro", "señora", "señor", "conversación")):
        return "momento_humano"
    if any(w in note for w in ("paisaje", "vista", "mirador", "wide")):
        return "paisaje_premium"
    if any(w in note for w in ("salida", "inicio", "arrancamos")):
        return "salida"
    if any(w in note for w in ("llegada", "final", "destino")):
        return "payoff"
    if any(w in note for w in ("trillo", "barro", "lastre", "rio", "río", "offroad")):
        return "offroad"
    if any(w in note for w in ("descartar", "no usar", "malo", "borrar")):
        return "descarte"

    # Heurística sobre señales
    if adr_max >= 45:
        if any(w in combined for w in PROBLEM_WORDS):
            return "problema_tecnico"
        return "climax"
    if adr_max >= 30:
        return "offroad"
    if any(w in tx for w in HUMAN_WORDS):
        return "momento_humano"
    if any(w in tx for w in PROBLEM_WORDS):
        return "problema_tecnico"
    if dur >= 30 and place:
        return "paisaje_premium"
    if dur >= 20:
        return "ruta"
    if dur < 8 and not tx:
        return "broll"
    return "ruta"


def chronological_with_place(inv, geocode):
    items = []
    for c in inv.get("clips", []):
        ct = parse_dt(c.get("creation_time"))
        items.append((ct or datetime.max, c))
    items.sort(key=lambda x: x[0])
    return [(ct, c) for ct, c in items if get_place(c.get("name", ""), geocode)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--dry-run", action="store_true",
                    help="No escribe el YAML, solo imprime propuesta")
    ap.add_argument("--force", action="store_true",
                    help="Sobrescribe rol_editorial existente (default: preserva)")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    if not pdir.exists():
        print(f"[ERR] {pdir} no existe")
        sys.exit(1)

    ann_path = pdir / "clip_annotation.yaml"
    inv = load_json(pdir / "work" / "inventory.json") or {"clips": []}
    adr = load_json(pdir / "work" / "adrenaline.json") or {}
    geocode = load_json(pdir / "work" / "geocode.json") or {}
    transcripts = load_transcripts(pdir)
    ann = yaml.safe_load(ann_path.read_text(encoding="utf-8")) if ann_path.exists() else {}
    ann = ann or {}
    ann.setdefault("clips", {})

    adr_per = adrenaline_by_clip(adr)
    top_clip = max(adr_per, key=adr_per.get) if adr_per else None
    chrono_p = chronological_with_place(inv, geocode)
    salida_clip = chrono_p[0][1]["name"] if chrono_p else None
    payoff_clip = chrono_p[-1][1]["name"] if chrono_p else None

    proposed_ai = 0
    preserved = 0
    overridden = 0
    role_counts = Counter()
    skipped_invalid = 0
    proposals = []  # (clip, role, source)

    for c in inv.get("clips", []):
        name = c.get("name", "")
        stem = name.rsplit(".", 1)[0]
        dur = c.get("duration_s", 0)
        adr_max = adr_per.get(name, 0)
        place = get_place(name, geocode)

        # Convenio: clip_annotation usa STEM (sin .MP4). Buscamos en ambos
        # por compat y normalizamos write a stem.
        existing_by_stem = ann["clips"].get(stem) or {}
        existing_by_name = ann["clips"].get(name) or {}
        existing = existing_by_stem if existing_by_stem else existing_by_name
        write_key = stem if existing_by_stem or not existing_by_name else name
        # Si ninguno existe, default a stem (alineado con convenio)
        if not existing_by_stem and not existing_by_name:
            write_key = stem
        user_note = (existing.get("contenido") or "").strip()
        existing_role = (existing.get("rol_editorial") or "").strip()

        if existing_role and existing_role in VALID_ROLES and not args.force:
            preserved += 1
            role_counts[existing_role] += 1
            proposals.append((name, existing_role, "👤 humano"))
            continue
        if existing_role and existing_role not in VALID_ROLES:
            print(f"[WARN] {name}: rol_editorial='{existing_role}' no es válido (no en taxonomía). Reasigno.")
            skipped_invalid += 1

        tx = transcript_text_for(stem, transcripts)
        # Macro overrides primero
        if name == top_clip and adr_max >= 30:
            role = "climax"
        elif name == salida_clip and name != top_clip:
            role = "salida"
        elif name == payoff_clip and name not in (top_clip, salida_clip):
            role = "payoff"
        else:
            role = classify_role(name, dur, adr_max, place, user_note, tx)

        if existing_role and existing_role != role and args.force:
            overridden += 1
        else:
            proposed_ai += 1

        target = ann["clips"].get(write_key)
        if not isinstance(target, dict):
            target = {}
        target["rol_editorial"] = role
        ann["clips"][write_key] = target
        role_counts[role] += 1
        proposals.append((write_key, role, "🤖 AI"))

    print(f"=== Roles editoriales — {args.viaje} ===\n")
    print(f"Total clips        : {len(proposals)}")
    print(f"Pre-existentes 👤  : {preserved}")
    print(f"Propuestos por AI🤖: {proposed_ai}")
    if overridden:
        print(f"Sobrescritos (force): {overridden}")
    if skipped_invalid:
        print(f"Inválidos reasignados: {skipped_invalid}")
    print()
    print("Distribución por rol:")
    for role, count in sorted(role_counts.items(), key=lambda kv: -kv[1]):
        bar = "█" * count
        print(f"  {role:<18} {count:>3}  {bar}")
    print()
    print("Top 12 asignaciones (revisar y corregir excepciones en el YAML):")
    for clip, role, source in proposals[:12]:
        print(f"  {source}  {clip:<18} → {role}")
    if len(proposals) > 12:
        print(f"  ... ({len(proposals)-12} más en clip_annotation.yaml)")

    if args.dry_run:
        print(f"\n--dry-run: no se escribió el YAML. Quitar para aplicar.")
        return

    ann_path.write_text(
        yaml.safe_dump(ann, allow_unicode=True, sort_keys=False, width=120),
        encoding="utf-8"
    )
    print(f"\n[OK] {ann_path.relative_to(PROJ)} actualizado.")
    print(f"     Revisá los roles 🤖 y corregí los que no calcen.")
    print(f"     Después: scripts/clip_summary.py {args.viaje} --generate")


if __name__ == "__main__":
    main()
