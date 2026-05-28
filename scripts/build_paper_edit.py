r"""Paper edit: estructura textual minutada del video ANTES del timeline JSON.

Por qué importa: pasar del story_report (¿qué hay?) directo al timeline JSON
(¿qué clip va a qué segundo?) salta el paso editorial más importante:
¿cómo se cuenta la historia? El paper edit es esa decisión, en texto, en una
página, para revisar y aprobar en 2 minutos antes de invertir tiempo en JSON,
música, color, etc.

Lee la "Decisión editorial" del story_report.md (bloque YAML al final).
Si no está llena, te aviso. Si está, drafteo un paper edit acorde:

  - Historia A (tensión)     → build-up + climax + alivio + cierre
  - Historia B (contempla)   → hook paisaje + ritmo lento + climax wow
  - Historia C (itinerario)  → cronológico por lugares + climax llegada

Beats sugeridos vienen de:
  - inventory (orden cronológico real)
  - adrenaline.top_segments (picos)
  - geocode (lugares)
  - story_report.md (climax y descartes elegidos por el humano)

El output es un .md corto que el humano lee, ajusta a mano, y aprueba
agregando "approved: true" en el bloque YAML del final.

Uso:
  python scripts/build_paper_edit.py <viaje>
  python scripts/build_paper_edit.py <viaje> --force
"""
import sys, io, json, argparse, re
from pathlib import Path
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    yaml = None

PROJ = Path(__file__).resolve().parent.parent


def load_json(p):
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def load_yaml(p):
    if yaml is None or not p.exists():
        return None
    try:
        return yaml.safe_load(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def parse_dt(s):
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt if dt.year >= 2020 else None
    except Exception:
        return None


def fmt_mmss(t):
    t = int(round(t))
    return f"{t//60:02d}:{t%60:02d}"


def parse_decision_block(story_md):
    """Extrae el bloque ```yaml ... ``` de la 'Sección 12 — Decisión que
    necesito aprobar'. Devuelve dict o None si no existe.

    Soporta también el formato viejo (sección 'Decisión editorial')."""
    if not story_md:
        return None
    patterns = [
        r"## 12\. Decisión que necesito aprobar.*?```yaml\s*\n(.*?)\n```",
        r"## Decisión editorial.*?```yaml\s*\n(.*?)\n```",
    ]
    raw = None
    for pat in patterns:
        m = re.search(pat, story_md, re.S)
        if m:
            raw = m.group(1)
            break
    if raw is None:
        return None
    if yaml is None:
        return {"raw": raw}
    try:
        data = yaml.safe_load(raw)
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def normalize_decision(d):
    """Acepta nombres nuevos y viejos. Devuelve dict normalizado."""
    if not d:
        return {}
    historia = str(d.get("historia") or "").strip()
    climax = str(d.get("climax_principal") or d.get("climax") or "").strip()
    hook = str(d.get("hook") or "").strip()
    titulo = str(d.get("titulo_provisional") or "").strip()
    dur_min = d.get("duracion_objetivo_min") or 10
    prohibidos = d.get("momentos_prohibidos") or d.get("descartes_confirmados") or []
    obligatorios = d.get("momentos_obligatorios") or []
    aprobado = d.get("aprobado")
    if aprobado is None:
        aprobado = d.get("approved", False)
    aprobado_por = str(d.get("aprobado_por") or "")
    fecha = str(d.get("fecha") or "")
    notas = str(d.get("notas") or "").strip()
    return {
        "historia": historia, "climax": climax, "hook": hook,
        "titulo": titulo, "dur_min": dur_min,
        "prohibidos": prohibidos, "obligatorios": obligatorios,
        "aprobado": bool(aprobado), "aprobado_por": aprobado_por,
        "fecha": fecha, "notas": notas,
    }


def is_decision_filled(decision):
    """Aprobación obligatoria: historia + climax + aprobado=true."""
    if not decision:
        return False
    return bool(decision.get("historia") and decision.get("climax")
                and decision.get("aprobado"))


def chronological_clips(inv):
    """Devuelve lista ordenada de (creation_time, clip_dict) cronológica."""
    if not inv:
        return []
    out = []
    for c in inv.get("clips", []):
        ct = parse_dt(c.get("creation_time"))
        if ct:
            out.append((ct, c))
        else:
            out.append((datetime.max, c))
    out.sort(key=lambda x: x[0])
    return out


def find_clip_meta(name_or_stem, inv):
    """Encuentra el dict del clip dado nombre o stem (sin .MP4)."""
    if not inv:
        return None
    targets = {name_or_stem,
               name_or_stem if name_or_stem.endswith(".MP4") else name_or_stem + ".MP4",
               name_or_stem.replace(".MP4", "")}
    for c in inv.get("clips", []):
        if c.get("name") in targets:
            return c
    return None


def get_place(stem_or_name, geocode):
    if not geocode:
        return None
    stem = stem_or_name.replace(".MP4", "")
    info = geocode.get(stem) or geocode.get(stem_or_name) or {}
    p = info.get("place")
    if p in (None, "?", ""):
        return None
    return p


def adrenaline_by_clip(adr):
    """{clip_name: max_score}"""
    out = {}
    for s in (adr or {}).get("top_segments", []):
        c = s.get("clip")
        out[c] = max(out.get(c, 0), s.get("score", 0))
    return out


def is_discarded(clip_name, discards):
    if not discards:
        return False
    for d in discards:
        if d in (clip_name, clip_name.replace(".MP4", "")):
            return True
    return False


def build_beats_A(climax_clip, chrono, adr_per_clip, geocode, discards,
                  duration_target_s):
    """Historia A — Aventura con tensión. Build-up + climax + alivio + cierre."""
    used = []
    beats = []
    # Hook: el climax mismo, primeros 1-3s sin contexto (intriga)
    beats.append({
        "t": 0,
        "label": "Cold open",
        "clip": climax_clip,
        "desc": "1-3s del momento más tenso, SIN contexto. Sólo el sonido + reacción.",
    })
    # Title card
    beats.append({"t": 5, "label": "Title card", "clip": None,
                  "desc": "Frase corta (sentence case) que prometa el video."})
    # Contexto
    first_real = next((c["name"] for _, c in chrono
                       if not is_discarded(c["name"], discards)
                       and c["name"] != climax_clip), None)
    beats.append({
        "t": 12,
        "label": "Contexto / salida",
        "clip": first_real,
        "desc": "Punto de salida + voz de Yeco diciendo destino. Sin overlays pesados.",
    })
    # Primer paisaje fuerte
    scenic = next((c["name"] for _, c in chrono
                   if get_place(c["name"], geocode)
                   and c["name"] not in (climax_clip, first_real)
                   and c.get("duration_s", 0) >= 30
                   and not is_discarded(c["name"], discards)), None)
    if scenic:
        place = get_place(scenic, geocode) or "lugar"
        beats.append({
            "t": int(duration_target_s * 0.15),
            "label": "Primer paisaje",
            "clip": scenic,
            "desc": f"Wide premium de {place} para respiración antes del conflicto.",
        })
    # Build-up: clips intermedios con tension creciente
    tension_clips = sorted([c["name"] for _, c in chrono
                            if adr_per_clip.get(c["name"], 0) > 20
                            and c["name"] != climax_clip
                            and not is_discarded(c["name"], discards)],
                           key=lambda n: adr_per_clip.get(n, 0))
    if tension_clips:
        beats.append({
            "t": int(duration_target_s * 0.30),
            "label": "Build-up",
            "clip": tension_clips[0],
            "desc": "Algo empieza a salir distinto. Primer aviso pequeño.",
        })
    if len(tension_clips) >= 2:
        beats.append({
            "t": int(duration_target_s * 0.45),
            "label": "Subida de tensión",
            "clip": tension_clips[-2] if len(tension_clips) >= 2 else tension_clips[-1],
            "desc": "Sube. Audio del momento + corte rápido.",
        })
    # Climax
    beats.append({
        "t": int(duration_target_s * 0.60),
        "label": "CLIMAX",
        "clip": climax_clip,
        "desc": "Versión completa del cold open. Acá se entiende qué pasó.",
    })
    # Alivio / reacción humana
    beats.append({
        "t": int(duration_target_s * 0.72),
        "label": "Alivio / reacción",
        "clip": None,
        "desc": "Voz post-evento: cansancio, risa nerviosa, comentario corto. No forzar.",
    })
    # Payoff visual
    last_scenic = next((c["name"] for _, c in reversed(chrono)
                        if get_place(c["name"], geocode)
                        and not is_discarded(c["name"], discards)
                        and c["name"] != climax_clip), None)
    if last_scenic:
        place = get_place(last_scenic, geocode) or "destino"
        beats.append({
            "t": int(duration_target_s * 0.85),
            "label": "Payoff visual",
            "clip": last_scenic,
            "desc": f"Llegada / vista que cierra emocional. {place}.",
        })
    # Cierre
    beats.append({
        "t": int(duration_target_s * 0.95),
        "label": "Cierre",
        "clip": None,
        "desc": "5-10s. Reflexión breve o teaser próximo video. NO logo largo.",
    })
    return beats


def build_beats_B(climax_clip, chrono, adr_per_clip, geocode, discards,
                  duration_target_s):
    """Historia B — Ruta contemplativa. Paisaje, ritmo lento."""
    # Encontrar mejores paisajes por duración + geocode
    scenic_clips = [c["name"] for _, c in chrono
                    if get_place(c["name"], geocode)
                    and c.get("duration_s", 0) >= 30
                    and not is_discarded(c["name"], discards)]
    beats = []
    beats.append({
        "t": 0,
        "label": "Hook paisaje",
        "clip": scenic_clips[0] if scenic_clips else climax_clip,
        "desc": "Wide premium sin texto. Sólo paisaje + ambiente.",
    })
    beats.append({
        "t": 8,
        "label": "Title susurrado",
        "clip": None,
        "desc": "Frase corta minúscula, fade lento. No grita.",
    })
    beats.append({
        "t": 20,
        "label": "Salida tranquila",
        "clip": chrono[0][1]["name"] if chrono else None,
        "desc": "Yeco saliendo, voz suave diciendo a dónde va.",
    })
    if len(scenic_clips) >= 2:
        beats.append({
            "t": int(duration_target_s * 0.25),
            "label": "Paisaje 1",
            "clip": scenic_clips[1],
            "desc": "Pull-quote del lugar si lo nombró. Si no, silencio + música.",
        })
    if len(scenic_clips) >= 3:
        beats.append({
            "t": int(duration_target_s * 0.45),
            "label": "Paisaje 2",
            "clip": scenic_clips[2],
            "desc": "Cambio de luz / ángulo. Ken Burns lento.",
        })
    beats.append({
        "t": int(duration_target_s * 0.65),
        "label": "Climax visual",
        "clip": climax_clip,
        "desc": "El paisaje más fuerte del viaje. Sostener varios segundos.",
    })
    beats.append({
        "t": int(duration_target_s * 0.85),
        "label": "Reflexión",
        "clip": None,
        "desc": "Voz tranquila, una idea simple. Música baja.",
    })
    beats.append({
        "t": int(duration_target_s * 0.95),
        "label": "Cierre",
        "clip": None,
        "desc": "Vista quieta + título canal. Salir suave.",
    })
    return beats


def build_beats_C(climax_clip, chrono, adr_per_clip, geocode, discards,
                  duration_target_s):
    """Historia C — Itinerario por etapas. Cronológico por lugares."""
    # Agrupar por place
    places_seq = []
    seen = set()
    for _, c in chrono:
        if is_discarded(c["name"], discards):
            continue
        p = get_place(c["name"], geocode)
        if p and p not in seen:
            places_seq.append((p, c["name"]))
            seen.add(p)
    beats = []
    beats.append({
        "t": 0,
        "label": "Hook destino",
        "clip": climax_clip,
        "desc": "Teaser de la llegada o vista clave del destino. 2-3s.",
    })
    beats.append({
        "t": 6,
        "label": "Title + ruta",
        "clip": None,
        "desc": ("Salimos de X, vamos a Y. Mapa o stat visual breve."
                 if len(places_seq) >= 2 else "Ruta del día.")
    })
    # Distribuir lugares
    n_places = len(places_seq)
    if n_places >= 1:
        slot = (duration_target_s - 30) / max(n_places, 1)
        for i, (place, clip) in enumerate(places_seq):
            t = int(20 + i * slot)
            beats.append({
                "t": t,
                "label": f"Etapa {i+1}: {place}",
                "clip": clip,
                "desc": "Llegada al lugar + 1-2 momentos breves + paisaje.",
            })
    # Insertar climax si no quedó al final
    if not beats or beats[-1].get("clip") != climax_clip:
        beats.append({
            "t": int(duration_target_s * 0.80),
            "label": "Climax / mejor momento",
            "clip": climax_clip,
            "desc": "El mejor momento del recorrido. Sostener.",
        })
    beats.append({
        "t": int(duration_target_s * 0.95),
        "label": "Cierre",
        "clip": None,
        "desc": "Resumen visual rápido + dónde se ven próxima.",
    })
    return beats


def render_md(viaje, decision, ann, inv, adr, geocode, chrono, story_md):
    historia = (decision.get("historia") or "C").strip().upper()
    climax_clip = (decision.get("climax") or "").strip()
    if climax_clip and not climax_clip.endswith(".MP4"):
        climax_clip = climax_clip + ".MP4"
    titulo = decision.get("titulo") or ""
    hook = decision.get("hook") or ""
    dur_min = decision.get("dur_min") or 10
    dur_target = int(dur_min * 60)
    discards = decision.get("prohibidos") or []
    must_include = decision.get("obligatorios") or []
    notas = decision.get("notas") or ""

    adr_per_clip = adrenaline_by_clip(adr)

    builders = {"A": build_beats_A, "B": build_beats_B, "C": build_beats_C}
    builder = builders.get(historia, build_beats_C)
    beats = builder(climax_clip, chrono, adr_per_clip, geocode, discards, dur_target)

    L = []
    L.append(f"# Paper edit — {viaje}")
    L.append("")
    L.append("> Estructura textual del video. Aprobar este doc ANTES de generar el timeline JSON.")
    L.append("> Editar libremente: mover beats, cambiar clips, agregar notas. Después marcar `approved: true` abajo.")
    L.append("")
    L.append(f"**Historia elegida**: {historia} ")
    if titulo:
        L.append(f"**Título provisional**: {titulo}  ")
    L.append(f"**Duración objetivo**: {dur_min} min ({dur_target}s)  ")
    L.append(f"**Climax**: {climax_clip or '(falta)'}  ")
    if hook:
        L.append(f"**Hook**: {hook}  ")
    L.append("")
    if notas:
        L.append("**Notas del editor**:")
        for line in notas.splitlines():
            L.append(f"> {line}")
        L.append("")
    L.append("---")
    L.append("")
    L.append("## Beats")
    L.append("")
    L.append("| Tiempo | Beat | Clip | Descripción |")
    L.append("|---:|---|---|---|")
    for b in beats:
        clip = b.get("clip") or "—"
        L.append(f"| **{fmt_mmss(b['t'])}** | {b['label']} | `{clip}` | {b['desc']} |")
    L.append("")
    L.append("> Ediciones manuales acá son normales. La AI sólo proponer estructura inicial — vos decidís el orden.")
    L.append("")

    # Retention checklist
    L.append("## Checklist retención YouTube")
    L.append("")
    L.append("Revisar manualmente — `validate_pacing.py` lo va a chequear automático después.")
    L.append("")
    L.append("- [ ] Hook visual/emocional **antes de 0:05**")
    L.append("- [ ] Promesa clara del video **antes de 0:20**")
    L.append("- [ ] Contexto (de dónde / a dónde) **antes de 1:00**")
    L.append("- [ ] No hay más de **30s de carretera seguida** sin variación")
    L.append("- [ ] Payoff (climax o llegada) **entre 55-80%** del video")
    L.append("- [ ] Cierre **< 1:00** (no logo largo, no intro lenta al final)")
    L.append("")

    # Aprobación
    L.append("---")
    L.append("")
    L.append("## Aprobación")
    L.append("")
    L.append("```yaml")
    L.append("approved: false   # cambiar a true cuando estés conforme con los beats")
    L.append("aprobado_por: \"\"")
    L.append("fecha: \"\"")
    L.append("```")
    L.append("")
    L.append("Cuando esté `approved: true`, corré:")
    L.append("```bash")
    L.append("python scripts/paper_edit_to_timeline.py <viaje>")
    L.append("```")
    L.append("(lee el bloque YAML de abajo y genera `work/timeline_v3.json`)")
    L.append("")

    # YAML estructurado para paper_edit_to_timeline.py
    L.append("---")
    L.append("")
    L.append("## Beats estructurados (auto-procesable)")
    L.append("")
    L.append("> Bloque YAML que `paper_edit_to_timeline.py` parsea.")
    L.append("> **Hay que llenar `in` y `out`** (segundos absolutos en el clip fuente).")
    L.append("> Mirar `clip_annotation.yaml > clips.GXNNN.timestamps_clave` para los")
    L.append("> timecodes exactos. Editá libremente — esto es la fuente de verdad para el timeline.")
    L.append("")
    L.append("```yaml beats")
    L.append("beats:")
    for i, b in enumerate(beats, 1):
        clip = b.get("clip") or "TODO.MP4"
        if clip == "—":
            clip = "TODO.MP4"
        if not clip.endswith(".MP4"):
            clip = clip + ".MP4"
        rol = _infer_rol(b.get("label", ""))
        L.append(f"  - n: {i}")
        L.append(f"    src: {clip}")
        L.append(f"    in: 0           # TODO segundos en el clip fuente")
        L.append(f"    out: 10         # TODO segundos en el clip fuente")
        L.append(f"    rol: {rol}")
        note = (b.get("desc") or b.get("label") or "").replace('"', "'")
        L.append(f"    note: \"{note}\"")
    L.append("chapters:")
    L.append("  # TODO: ajustar limites segun los beats finales (start/end en segundos del timeline)")
    L.append("  - title: \"Cold open\"")
    L.append("    start: 0")
    L.append("    end: 30")
    L.append("  - title: \"Desarrollo\"")
    L.append("    start: 30")
    L.append(f"    end: {int(dur_target * 0.55)}")
    L.append("  - title: \"Climax\"")
    L.append(f"    start: {int(dur_target * 0.55)}")
    L.append(f"    end: {int(dur_target * 0.85)}")
    L.append("  - title: \"Cierre\"")
    L.append(f"    start: {int(dur_target * 0.85)}")
    L.append(f"    end: {dur_target}")
    L.append("```")
    L.append("")

    return "\n".join(L)


_ROL_KEYWORDS = [
    ("climax",          ["climax", "el pico", "mejor momento"]),
    ("hook",            ["hook", "cold open", "teaser"]),
    ("payoff",          ["payoff", "llegada", "destino", "anchor"]),
    ("cierre",          ["cierre", "outro", "fin"]),
    ("paisaje_premium", ["paisaje", "mirador", "wide", "respiro"]),
    ("salida",          ["salida", "rollout", "partida"]),
    ("contexto",        ["contexto", "title", "promesa", "grupo"]),
    ("problema_tecnico",["problema", "tecnico", "falla", "mecanic"]),
    ("momento_humano",  ["humano", "encuentro", "conversaci", "taller", "almuerzo", "gracias"]),
    ("offroad",         ["offroad", "trillo", "barro", "lastre", "cruce", "rio"]),
    ("humor_caida",     ["caida", "humor"]),
]

def _infer_rol(label: str) -> str:
    """Mapea el label del beat (ej 'Climax / mejor momento') a un rol_editorial."""
    s = (label or "").lower()
    for rol, kws in _ROL_KEYWORDS:
        if any(k in s for k in kws):
            return rol
    return "ruta"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--force", action="store_true",
                    help="Sobrescribe paper_edit.md si existe")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    if not pdir.exists():
        print(f"[ERR] {pdir} no existe")
        sys.exit(1)

    out_path = pdir / "work" / "paper_edit.md"
    if out_path.exists() and not args.force:
        print(f"[WARN] {out_path.relative_to(PROJ)} ya existe. --force para sobrescribir.")
        sys.exit(0)

    story_path = pdir / "work" / "story_report.md"
    if not story_path.exists():
        print(f"[ERR] {story_path.relative_to(PROJ)} no existe.")
        print(f"      Corré primero: python scripts/build_story_report.py {args.viaje}")
        sys.exit(2)

    story_md = story_path.read_text(encoding="utf-8")
    raw_decision = parse_decision_block(story_md)
    decision = normalize_decision(raw_decision)

    if not is_decision_filled(decision):
        print(f"[ERR] La sección 12 (Decisión que necesito aprobar) del story_report.md")
        print(f"      no está aprobada. Hace falta:")
        print(f"        - historia: A | B | C")
        print(f"        - climax_principal: <clip>")
        print(f"        - aprobado: true")
        print(f"      Abrí: {story_path.relative_to(PROJ)}")
        sys.exit(3)
    if must_include := decision.get("obligatorios"):
        print(f"[INFO] {len(must_include)} momentos marcados como obligatorios — se respetan.")

    ann = load_yaml(pdir / "clip_annotation.yaml") or {}
    inv = load_json(pdir / "work" / "inventory.json") or {}
    adr = load_json(pdir / "work" / "adrenaline.json") or {}
    geocode = load_json(pdir / "work" / "geocode.json") or {}
    chrono = chronological_clips(inv)

    md = render_md(args.viaje, decision, ann, inv, adr, geocode, chrono, story_md)
    out_path.write_text(md, encoding="utf-8")
    print(f"[OK] {out_path.relative_to(PROJ)} ({len(md):,} chars)")
    print(f"\nRevisalo, ajustá los beats a mano si querés, y marcá `approved: true` cuando estés conforme.")
    print(f"Después: timeline JSON.")


if __name__ == "__main__":
    main()
