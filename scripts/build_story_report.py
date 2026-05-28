r"""Story report editorial — documento PRINCIPAL del viaje (12 secciones).

NO es un resumen rápido. Es la decisión editorial central:
qué historia se cuenta, con qué hook, qué climax, qué descartar.
Todo lo que viene después (paper_edit, timeline, render) se construye
sobre este doc. Hacerlo superficial = video sin alma.

El script corre en ~1s pero el documento requiere lectura + criterio
editorial — típicamente 20-40 min entre revisar las 12 secciones,
ajustar la propuesta de la AI y llenar la sección 12 (decisión).

Genera `projects/<viaje>/work/story_report.md` para que el humano apruebe
QUÉ video se va a contar ANTES de tocar guión, paper edit o timeline JSON.

Toma como input las notas del usuario (clip_annotation.yaml.clips[X].contenido)
+ señales automáticas (adrenaline, transcripts, geocode, intensity) y las
convierte en una propuesta editorial limpia.

Secciones del reporte (todas obligatorias):
  1.  Resumen del video           (ruta, tipo, tono, duración, promesa, payoff)
  2.  Historia recomendada        (5-8 líneas — la AI elige UNA y la justifica)
  3.  Propuestas de enfoque       (A acción / B problema / C ruta escénica)
  4.  Hooks propuestos            (3 opciones: acción / problema / paisaje)
  5.  Momentos clave por rol      (tabla de taxonomía editorial)
  6.  Top 10 momentos
  7.  Momentos que requieren mi aprobación  (dudas editoriales)
  8.  Clips para descartar / usar mínimo
  9.  Estructura narrativa propuesta  (minutado preliminar)
  10. Títulos + thumbnails        (3 combinaciones)
  11. Candidatos para Shorts
  12. Decisión que necesito aprobar (bloque YAML al final)

Uso:
  python scripts/build_story_report.py <viaje>
  python scripts/build_story_report.py <viaje> --force

Después: editar el doc, llenar Sección 12 (decisión), correr build_paper_edit.py
"""
import sys, io, json, argparse, re
from pathlib import Path
from datetime import datetime
from collections import defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    yaml = None

PROJ = Path(__file__).resolve().parent.parent

# Triggers narrativos
TENSION_WORDS = {"cuidado", "chocá", "choca", "se me", "casi", "no se que",
                 "peligroso", "peligro", "mierda", "puta", "se cayó",
                 "caída", "qué susto", "se jode", "se descarga"}
WONDER_WORDS = {"qué bonito", "qué chiva", "mirá", "tremendo", "wow",
                "increíble", "espectacular", "qué lugar", "qué vista"}
HUMOR_WORDS = {"jaja", "jajaja", "ay no", "pura vida", "mae"}
QUESTION_WORDS = {"vamos a ver", "llegaremos", "se podrá", "será que",
                  "dónde", "cómo será"}
PROBLEM_WORDS = {"llanta", "batería", "se quedó", "se apagó", "lluvia",
                 "barro", "se atascó", "se pinchó", "se nos paró",
                 "mecánico", "taller", "reparar"}
HUMAN_WORDS = {"señora", "señor", "muchachos", "gracias", "muchas gracias",
               "buenas", "saludos", "pura vida"}


# ─── loaders ────────────────────────────────────────────────────────────────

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


def collect_user_notes(ann):
    """Notas del usuario por clip desde clip_annotation.yaml. Devuelve
    {clip_name_o_stem: contenido_str}. Solo entradas con texto real."""
    out = {}
    if not ann:
        return out
    for k, v in (ann.get("clips") or {}).items():
        if not isinstance(v, dict):
            continue
        c = (v.get("contenido") or v.get("content") or "").strip()
        if c:
            out[k] = c
    return out


def collect_user_roles(ann):
    """Roles editoriales asignados manualmente por el usuario en
    clip_annotation.yaml.clips[X].rol_editorial. Devuelve {clip: rol}."""
    out = {}
    if not ann:
        return out
    for k, v in (ann.get("clips") or {}).items():
        if not isinstance(v, dict):
            continue
        r = (v.get("rol_editorial") or "").strip()
        if r:
            out[k] = r
    return out


def fmt_clip_time(s):
    s = int(round(s))
    return f"{s//60}:{s%60:02d}"


def fmt_hms(seconds):
    if not seconds:
        return "?"
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h}h {m:02d}min" if h else f"{m}min {s:02d}s"


# ─── señales editoriales ────────────────────────────────────────────────────

def score_phrase(text):
    t = (text or "").lower()
    score = 0
    if any(w in t for w in TENSION_WORDS):
        score += 30
    if any(w in t for w in WONDER_WORDS):
        score += 25
    if any(w in t for w in HUMOR_WORDS):
        score += 20
    if any(w in t for w in QUESTION_WORDS):
        score += 15
    if any(w in t for w in PROBLEM_WORDS):
        score += 25
    if any(w in t for w in HUMAN_WORDS):
        score += 15
    words = t.split()
    if 4 <= len(words) <= 18:
        score += 10
    return min(100, score)


def top_phrases(transcripts, limit=10):
    cands = []
    for stem, tr in transcripts.items():
        for seg in tr.get("segments", []):
            text = (seg.get("text") or "").strip()
            if len(text) < 5:
                continue
            sc = score_phrase(text)
            if sc < 25:
                continue
            cands.append({
                "clip": stem, "t": seg.get("start", 0),
                "text": text, "score": sc,
            })
    seen, out = set(), []
    for c in sorted(cands, key=lambda x: -x["score"]):
        key = re.sub(r"\s+", " ", c["text"].lower())[:40]
        if key in seen:
            continue
        seen.add(key)
        out.append(c)
        if len(out) >= limit:
            break
    return out


def top_moments(adr_segments, limit=10):
    if not adr_segments:
        return []
    by_bucket = {}
    for s in adr_segments:
        bucket = (s.get("clip"), s.get("start_s", 0) // 10)
        prev = by_bucket.get(bucket)
        if prev is None or s.get("score", 0) > prev.get("score", 0):
            by_bucket[bucket] = s
    return sorted(by_bucket.values(), key=lambda s: -s.get("score", 0))[:limit]


def get_place(name, geocode):
    if not geocode:
        return None
    stem = name.replace(".MP4", "")
    info = geocode.get(stem) or geocode.get(name) or {}
    p = info.get("place")
    return None if p in (None, "?", "") else p


def adrenaline_by_clip(adr):
    out = {}
    for s in (adr or {}).get("top_segments", []):
        c = s.get("clip")
        out[c] = max(out.get(c, 0), s.get("score", 0))
    return out


def chronological(inv):
    if not inv:
        return []
    items = []
    for c in inv.get("clips", []):
        ct = parse_dt(c.get("creation_time"))
        items.append((ct or datetime.max, c))
    items.sort(key=lambda x: x[0])
    return items


def transcript_text_for(name, transcripts):
    """Concatena texto del transcript del clip."""
    stem = name.replace(".MP4", "")
    tr = transcripts.get(stem)
    if not tr:
        return ""
    return " ".join((seg.get("text") or "").strip() for seg in tr.get("segments", []))


def classify_role(clip_name, dur, adr_max, place, user_note, transcript_txt):
    """Asigna un rol editorial a un clip. Heurística simple — el humano corrige.
    Roles: hook, contexto, salida, ruta, paisaje_premium, problema_tecnico,
    momento_humano, humor_caida, offroad, climax, payoff, cierre, broll, descarte.
    """
    note = (user_note or "").lower()
    tx = (transcript_txt or "").lower()
    combined = note + " " + tx

    # Pistas explícitas del usuario primero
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


def is_discardable(dur, adr_max, has_speech, user_note):
    if user_note and any(w in user_note.lower() for w in ("descartar", "no usar", "malo")):
        return ("explicito_usuario", "el usuario marcó descartar")
    if dur < 10 and adr_max < 15 and not has_speech:
        return ("corto_vacio", "corto, sin pico, sin voz")
    if 10 <= dur < 40 and adr_max < 8 and not has_speech and not user_note:
        return ("medio_vacio", "duración media sin contenido detectado")
    return None


def vertical_candidates(inv, adr_segments, transcripts, user_notes, geocode,
                        limit=8):
    """Clips marcables como Shorts/Reels. Detecta reacción fuerte, paisaje
    espectacular, frase graciosa, problema, llegada."""
    if not inv:
        return []
    adr_per = adrenaline_by_clip({"top_segments": adr_segments})
    out = []
    for c in inv.get("clips", []):
        name = c.get("name", "")
        stem = name.rsplit(".", 1)[0]
        dur = c.get("duration_s", 0)
        adr = adr_per.get(name, 0)
        note = user_notes.get(name) or user_notes.get(stem) or ""
        tx = transcript_text_for(name, transcripts)
        place = get_place(name, geocode)

        kind, reason = None, None
        if adr >= 40 and any(w in (tx + " " + note).lower() for w in TENSION_WORDS):
            kind, reason = "reacción / tensión", "pico adrenaline con frase tensa"
        elif any(w in (tx + " " + note).lower() for w in PROBLEM_WORDS):
            kind, reason = "problema técnico", "mención mecánica / falla"
        elif any(w in (tx + " " + note).lower() for w in HUMAN_WORDS):
            kind, reason = "encuentro humano", "saludo / conversación"
        elif dur >= 40 and place and adr < 20:
            kind, reason = "paisaje espectacular", f"wide largo en {place}"
        elif any(w in (tx + " " + note).lower() for w in HUMOR_WORDS):
            kind, reason = "humor / risa", "risa o expresión espontánea"
        if kind:
            out.append({
                "clip": name, "t": "00:00", "kind": kind, "reason": reason,
            })
    return out[:limit]


# ─── infer macro signals ────────────────────────────────────────────────────

def infer_tipo_tono(adr_segments, phrases, transcripts):
    has_tension = any(any(w in p["text"].lower() for w in TENSION_WORDS)
                      for p in phrases)
    has_problem = any(any(w in p["text"].lower() for w in PROBLEM_WORDS)
                      for p in phrases)
    has_wonder = any(any(w in p["text"].lower() for w in WONDER_WORDS)
                     for p in phrases)
    high_adr = sum(1 for s in adr_segments if s.get("score", 0) >= 40)

    if has_tension and high_adr >= 3:
        return "aventura / offroad", "tenso con momentos de adrenalina"
    if has_problem:
        return "ruta con problemas", "documental con micro-conflictos"
    if has_wonder:
        return "ruta escénica", "relajado y exploratorio"
    if high_adr >= 5:
        return "offroad fuerte", "épico"
    return "mixto", "documental relajado"


def best_phrase_for_kind(phrases, kind):
    """kind: 'tension', 'problem', 'wonder', 'human', 'question'."""
    pools = {
        "tension": TENSION_WORDS, "problem": PROBLEM_WORDS,
        "wonder": WONDER_WORDS, "human": HUMAN_WORDS,
        "question": QUESTION_WORDS,
    }
    pool = pools.get(kind, set())
    for p in phrases:
        if any(w in p["text"].lower() for w in pool):
            return p
    return None


# ─── render del .md ─────────────────────────────────────────────────────────

def render_section_1(places, tipo, tono, dur_min, hook_phrase, payoff_clip,
                     payoff_place):
    L = ["## 1. Resumen del video", ""]
    ruta = " → ".join(places[:5]) if places else "(geocode incompleto — ver pretrip_brief)"
    L.append(f"- **Ruta / destino principal:** {ruta}")
    L.append(f"- **Tipo de video:** {tipo}")
    L.append(f"- **Tono recomendado:** {tono}")
    L.append(f"- **Duración sugerida:** {dur_min} min")
    if hook_phrase:
        L.append(f'- **Promesa del video:** "{hook_phrase["text"].strip()}" '
                 f'({hook_phrase["clip"]} @ {fmt_clip_time(hook_phrase["t"])})')
    else:
        L.append("- **Promesa del video:** (TBD — falta frase clave en transcript)")
    if payoff_clip:
        L.append(f"- **Payoff final:** llegada visual / cierre con `{payoff_clip}`"
                 + (f" ({payoff_place})" if payoff_place else ""))
    else:
        L.append("- **Payoff final:** (TBD)")
    L.append("")
    return L


def render_section_2(tipo, tono, places, climax_clip, climax_hint, problem_phrase,
                     wonder_phrase):
    L = ["## 2. Historia recomendada", ""]
    parts = []
    if places:
        parts.append(f"Salimos hacia {places[-1]} pasando por "
                     f"{', '.join(places[:-1]) if len(places) > 1 else 'la ruta de salida'}.")
    else:
        parts.append("Arrancamos el viaje con la energía típica de salida.")
    if "relajado" in tono or "escénic" in tipo:
        parts.append("El ritmo es contemplativo, dejando que el paisaje cuente la historia.")
    else:
        parts.append("Lo que arranca tranquilo se complica a mitad de camino.")
    if problem_phrase:
        parts.append(f'Aparece un momento que cambia el viaje: "{problem_phrase["text"].strip()}".')
    if climax_hint:
        parts.append(f'El pico llega en `{climax_clip}` con "{climax_hint}".')
    elif climax_clip:
        parts.append(f"El pico llega en `{climax_clip}`, el momento que define el viaje.")
    if wonder_phrase:
        parts.append(f'Después baja la energía con el paisaje: "{wonder_phrase["text"].strip()}".')
    parts.append("El cierre vuelve a la calma — llegada o reflexión breve, sin alargar.")
    for line in parts[:8]:
        L.append("> " + line)
    L.append("")
    return L


def render_section_3(phrases, places, climaxes, tipo):
    L = ["## 3. Propuestas de enfoque", ""]

    # A. Aventura principal
    L.append("### Opción A — Aventura principal")
    L.append("")
    a_climax = climaxes[0] if climaxes else None
    a_hook = best_phrase_for_kind(phrases, "tension") or best_phrase_for_kind(phrases, "wonder")
    L.append(f"- **Idea:** seguir la aventura completa de la ruta como flow continuo, "
             f"sin foco en un solo problema.")
    if a_hook:
        L.append(f'- **Hook:** "{a_hook["text"].strip()}" ({a_hook["clip"]} @ {fmt_clip_time(a_hook["t"])})')
    else:
        L.append("- **Hook:** wide de salida + voz diciendo el destino")
    if a_climax:
        L.append(f"- **Climax:** `{a_climax['clip']}` @ {fmt_clip_time(a_climax['start_s'])}")
    L.append("- **Por qué funciona:** mantiene la atención si hay buena variedad de paisaje + acción.")
    L.append("")

    # B. Problema / reto
    L.append("### Opción B — Problema / reto")
    L.append("")
    b_hook = best_phrase_for_kind(phrases, "problem") or best_phrase_for_kind(phrases, "tension")
    b_climax = next((c for c in climaxes if any(w in (c.get("transcript_hint") or "").lower()
                                                for w in PROBLEM_WORDS)), None) or (climaxes[0] if climaxes else None)
    L.append("- **Idea:** estructurar el video alrededor del problema (mecánico / clima / ruta) "
             "y su resolución.")
    if b_hook:
        L.append(f'- **Hook:** "{b_hook["text"].strip()}" ({b_hook["clip"]} @ {fmt_clip_time(b_hook["t"])})')
    else:
        L.append("- **Hook:** primer aviso del problema (mecánico, ruta cerrada, lluvia)")
    if b_climax:
        L.append(f"- **Climax:** `{b_climax['clip']}` @ {fmt_clip_time(b_climax['start_s'])} "
                 "(momento crítico)")
    L.append("- **Por qué funciona:** estructura clásica problema → tensión → resolución; "
             "alta retención en YouTube.")
    L.append("")

    # C. Ruta escénica / documental
    L.append("### Opción C — Ruta escénica / documental")
    L.append("")
    c_hook = best_phrase_for_kind(phrases, "wonder") or best_phrase_for_kind(phrases, "question")
    L.append("- **Idea:** tono Sinewan / documental tranquilo, dejando el paisaje y la ruta "
             "ser protagonistas.")
    if c_hook:
        L.append(f'- **Hook:** "{c_hook["text"].strip()}" ({c_hook["clip"]} @ {fmt_clip_time(c_hook["t"])})')
    else:
        L.append("- **Hook:** wide premium sin voz, sólo ambiente")
    if places and len(places) >= 2:
        L.append(f"- **Climax:** llegada al lugar visualmente más fuerte de la ruta ({places[-1]})")
    elif climaxes:
        L.append(f"- **Climax:** `{climaxes[0]['clip']}` (mejor wide del viaje)")
    L.append("- **Por qué funciona:** alineado con el norte editorial @yecoCR; mejor afín a la audiencia "
             "que busca paisaje y atmósfera.")
    L.append("")

    # Recomendación
    if "aventura" in tipo or "offroad" in tipo:
        rec = "A"
    elif "problema" in tipo:
        rec = "B"
    else:
        rec = "C"
    L.append(f"**Recomendación AI**: Opción **{rec}** (basado en la densidad y tipo de momentos "
             "detectados). Vos decidís.")
    L.append("")
    return L


def render_section_4(phrases, climaxes, landscapes):
    L = ["## 4. Hooks propuestos", ""]

    # Hook 1 Acción
    L.append("### Hook 1 — Acción")
    L.append("")
    if climaxes:
        c = climaxes[0]
        hint = (c.get("transcript_hint") or "").strip()
        L.append(f"- **Clip:** `{c['clip']}`")
        L.append(f"- **Timecode:** {fmt_clip_time(c.get('start_s', 0))}")
        L.append(f"- **Qué se ve:** pico de adrenaline (score {c.get('score', 0):.0f}). "
                 f"{'Frase: ' + repr(hint) if hint else 'Acción visual del momento.'}")
        L.append(f"- **Frase sugerida o texto en pantalla:** \"{hint or '...'}\""
                 + (" (literal del clip)" if hint else " (definir)"))
    else:
        L.append("- _(sin candidato — no hay picos de adrenaline)_")
    L.append("")

    # Hook 2 Problema
    L.append("### Hook 2 — Problema")
    L.append("")
    pp = best_phrase_for_kind(phrases, "problem")
    if pp:
        L.append(f"- **Clip:** `{pp['clip']}`")
        L.append(f"- **Timecode:** {fmt_clip_time(pp['t'])}")
        L.append(f"- **Qué se ve:** mención del problema (mecánico / clima / ruta).")
        L.append(f"- **Frase sugerida o texto en pantalla:** \"{pp['text'].strip()}\"")
    else:
        L.append("- _(no detecté frase con problema en el transcript)_")
    L.append("")

    # Hook 3 Paisaje
    L.append("### Hook 3 — Paisaje / destino")
    L.append("")
    if landscapes:
        ls = landscapes[0]
        L.append(f"- **Clip:** `{ls['clip']}`")
        L.append(f"- **Timecode:** 0:00 (primeros segundos del wide)")
        L.append(f"- **Qué se ve:** {ls['place']} — wide premium, {ls['dur']:.0f}s disponibles.")
        L.append(f"- **Frase sugerida o texto en pantalla:** "
                 f"\"camino a {ls['place']}\" (sentence case)")
    else:
        L.append("- _(no se identificaron paisajes premium claros)_")
    L.append("")
    return L


def render_section_5(inv, user_notes, adr_per, geocode, transcripts,
                     user_roles=None):
    L = ["## 5. Momentos clave por rol editorial", ""]
    L.append("Clasificación AI (heurística sobre notas + transcript + adrenaline). "
             "Confirmar / corregir manualmente.")
    L.append("")
    L.append("| Rol editorial | Clip / timecode | Descripción | Prioridad |")
    L.append("|---|---|---|---|")

    chrono = chronological(inv)
    # Top adrenaline clip = climax canónico (override de heurísticas locales)
    top_clip = max(adr_per, key=adr_per.get) if adr_per else None
    # Primer y último cronológicos (con place) = salida y cierre/payoff candidatos
    chrono_with_place = [(ct, c) for ct, c in chrono
                         if get_place(c.get("name", ""), geocode)]
    salida_clip = chrono_with_place[0][1]["name"] if chrono_with_place else (
        chrono[0][1]["name"] if chrono else None)
    cierre_clip = chrono_with_place[-1][1]["name"] if chrono_with_place else (
        chrono[-1][1]["name"] if chrono else None)

    by_role = defaultdict(list)
    for _, c in chrono:
        name = c.get("name", "")
        stem = name.rsplit(".", 1)[0]
        dur = c.get("duration_s", 0)
        adr = adr_per.get(name, 0)
        place = get_place(name, geocode)
        note = user_notes.get(name) or user_notes.get(stem) or ""
        tx = transcript_text_for(name, transcripts)
        # Prioridad: rol explícito del usuario > macro override > heurística
        user_role = (user_roles or {}).get(name) or (user_roles or {}).get(stem)
        if user_role:
            role = user_role
        elif name == top_clip and adr >= 30:
            role = "climax"
        elif name == salida_clip and name != top_clip:
            role = "salida"
        elif name == cierre_clip and name not in (top_clip, salida_clip):
            role = "payoff"
        else:
            role = classify_role(name, dur, adr, place, note, tx)
        desc = note or (place or "")
        if not desc and tx:
            desc = tx.strip()[:60] + ("…" if len(tx) > 60 else "")
        prioridad = "Alta" if adr >= 40 or note else ("Media" if adr >= 20 or place else "Baja")
        by_role[role].append((name, desc, prioridad, adr))

    # Orden semántico de roles (no alfabético)
    role_order = ["hook", "contexto", "salida", "ruta", "paisaje_premium",
                  "problema_tecnico", "momento_humano", "humor_caida",
                  "offroad", "climax", "payoff", "cierre", "broll", "descarte"]
    role_labels = {
        "hook": "Hook", "contexto": "Contexto", "salida": "Salida",
        "ruta": "Ruta / avance", "paisaje_premium": "Paisaje premium",
        "problema_tecnico": "Problema técnico", "momento_humano": "Momento humano",
        "humor_caida": "Humor / caída", "offroad": "Offroad fuerte",
        "climax": "Climax", "payoff": "Payoff", "cierre": "Cierre",
        "broll": "B-roll útil", "descarte": "Descartar o usar poco",
    }
    for role in role_order:
        items = sorted(by_role.get(role, []), key=lambda x: -x[3])[:3]
        if not items:
            L.append(f"| **{role_labels[role]}** | _(sin candidato claro)_ | — | — |")
            continue
        for i, (name, desc, prio, _) in enumerate(items):
            label = f"**{role_labels[role]}**" if i == 0 else ""
            d = (desc or "")[:60]
            L.append(f"| {label} | `{name}` 0:00 | {d} | {prio} |")
    L.append("")
    return L


def render_section_6(moments, user_notes):
    L = ["## 6. Top momentos recomendados", ""]
    L.append("| # | Clip | Timecode | Momento | Motivo para usarlo |")
    L.append("|---|---|---|---|---|")
    for i, m in enumerate(moments, 1):
        clip = m.get("clip", "?")
        stem = clip.replace(".MP4", "")
        t = fmt_clip_time(m.get("start_s", 0))
        hint = (m.get("transcript_hint") or "").strip()
        score = m.get("score", 0)
        note = user_notes.get(clip) or user_notes.get(stem) or ""
        momento = hint or note or "(pico de movimiento + audio)"
        motivo = f"adrenaline score {score:.0f}"
        if note:
            motivo += f" + nota del usuario"
        L.append(f"| {i} | `{clip}` | {t} | {momento[:60]} | {motivo} |")
    L.append("")
    L.append("Prioriza: caídas · barro · trillos · cruces de río · problemas mecánicos · "
             "conversaciones naturales · paisajes fuertes · momentos con emoción real · llegada.")
    L.append("")
    return L


def render_section_7(ann, transcripts, user_notes, vertical_cands):
    L = ["## 7. Momentos que requieren mi aprobación", ""]
    dudas = []
    # Caídas
    for k, n in user_notes.items():
        if any(w in n.lower() for w in ("caída", "caida", "se cayó")):
            dudas.append(f"¿La caída en `{k}` va completa o solo el momento divertido?")
            break
    # Música nativa
    for k, v in (ann or {}).get("clips", {}).items():
        if isinstance(v, dict) and v.get("mute_audio"):
            dudas.append(f"`{k}` tiene audio nativo (posible copyright). ¿Mutear y poner música encima?")
    # Privacidad
    priv = ((ann or {}).get("privacidad") or {})
    if priv.get("no_mostrar_personas"):
        for persona in priv["no_mostrar_personas"]:
            dudas.append(f"Persona '{persona}' marcada como NO mostrar — confirmar exclusión total.")
    # Conversación humana
    for v in vertical_cands:
        if v["kind"] == "encuentro humano":
            dudas.append(f"`{v['clip']}` tiene encuentro humano. ¿Va como escena central o se recorta?")
            break
    # Promociones
    for n in user_notes.values():
        if any(w in n.lower() for w in ("taller", "promoción", "patrocinio")):
            dudas.append("Hay mención de taller/promoción. ¿Va completa, resumida o se descarta?")
            break
    if not dudas:
        L.append("_(sin dudas editoriales detectadas — confirmar al revisar)_")
    else:
        for d in dudas[:10]:
            L.append(f"- {d}")
    L.append("")
    return L


def render_section_8(inv, adr_per, transcripts, user_notes):
    L = ["## 8. Clips recomendados para descartar o usar mínimo", ""]
    L.append("| Clip | Razón |")
    L.append("|---|---|")
    rows = []
    for _, c in chronological(inv):
        name = c.get("name", "")
        stem = name.rsplit(".", 1)[0]
        dur = c.get("duration_s", 0)
        adr = adr_per.get(name, 0)
        note = user_notes.get(name) or user_notes.get(stem) or ""
        tx = transcript_text_for(name, transcripts)
        has_speech = bool(tx.strip())
        verdict = is_discardable(dur, adr, has_speech, note)
        if verdict:
            _, reason = verdict
            rows.append((name, reason))
    if not rows:
        L.append("| _(ninguno detectado)_ | — |")
    else:
        for name, reason in rows[:12]:
            L.append(f"| `{name}` | {reason} |")
    L.append("")
    return L


def render_section_9(historia_rec, climax_clip, places, dur_min):
    L = ["## 9. Estructura narrativa propuesta", ""]
    L.append("Minutado preliminar. El `paper_edit.md` lo refinará después de tu aprobación.")
    L.append("")
    L.append("| Tiempo aprox. | Sección | Clips sugeridos | Objetivo |")
    L.append("|---|---|---|---|")
    dur_s = dur_min * 60
    def at(p):
        s = int(dur_s * p)
        return f"{s//60:02d}:{s%60:02d}"
    salida_clip = "(primer cronológico)"
    paisaje_clip = "(primer paisaje premium)"
    climax_str = f"`{climax_clip}`" if climax_clip else "(climax candidato)"
    cierre_clip = f"`{places[-1]}` (destino)" if places else "(último cronológico)"
    L.append(f"| 00:00–{at(0.025)} | Cold open | {climax_str} | enganchar |")
    L.append(f"| {at(0.025)}–{at(0.075)} | Contexto | {salida_clip} | explicar ruta |")
    L.append(f"| {at(0.075)}–{at(0.18)} | Salida | {salida_clip} | iniciar viaje |")
    L.append(f"| {at(0.18)}–{at(0.36)} | Desarrollo | (varios) | avanzar ruta |")
    L.append(f"| {at(0.36)}–{at(0.54)} | Primer problema / tensión | (build-up) | subir interés |")
    L.append(f"| {at(0.54)}–{at(0.70)} | Offroad / aventura fuerte | (varios) | climax parcial |")
    L.append(f"| {at(0.70)}–{at(0.85)} | Climax principal | {climax_str} | mejor momento |")
    L.append(f"| {at(0.85)}–{at(1.0)} | Payoff / cierre | {cierre_clip} | cerrar con satisfacción |")
    L.append("")
    return L


def render_section_10(places, climax_hint):
    L = ["## 10. Títulos y thumbnails provisionales", ""]
    lugar = places[-1] if places else "Costa Rica"
    inicio = places[0] if places else ""

    def block(n, title, thumb_idea, thumb_text):
        L.append(f"### Título {n}")
        L.append("")
        L.append(f"- **Título:** {title}")
        L.append(f"- **Thumbnail idea:** {thumb_idea}")
        L.append(f"- **Texto corto en thumbnail:** {thumb_text}")
        L.append("")

    t1 = f"{lugar} — En Moto Hasta el Final"
    if inicio and inicio != lugar:
        t2 = f"De {inicio} a {lugar} en Moto"
    else:
        t2 = f"Camino a {lugar} | Costa Rica Off-Road"
    if climax_hint:
        t3 = f"\"{climax_hint[:30]}\" — Lo que Pasó en {lugar}"
    else:
        t3 = f"Ruta Escondida a {lugar} 🌄"
    block(1, t1, f"wide premium de la ruta hacia {lugar}, texto amarillo arriba", lugar.upper())
    block(2, t2, "cara de Yeco + horizonte detrás, contraste alto", "RUTA REAL")
    block(3, t3, "frame del momento clave + Yeco al borde del cuadro", "CASI...")
    return L


def render_section_11(vertical_cands):
    L = ["## 11. Candidatos para Shorts", ""]
    if not vertical_cands:
        L.append("_(no se detectaron candidatos claros — revisar manualmente clips wide/reacción)_")
        L.append("")
        return L
    L.append("| Clip | Timecode | Tipo de short | Motivo |")
    L.append("|---|---|---|---|")
    for v in vertical_cands:
        L.append(f"| `{v['clip']}` | {v.get('t', '00:00')} | {v['kind']} | {v['reason']} |")
    L.append("")
    return L


def render_section_12():
    L = ["## 12. Decisión que necesito aprobar", ""]
    L.append("> No generar `paper_edit.md` ni timeline hasta que esta sección esté llena y aprobada.")
    L.append("")
    L.append("```yaml")
    L.append("historia: \"\"                 # A | B | C")
    L.append("hook: \"\"                     # 1 | 2 | 3  (del listado arriba)")
    L.append("climax_principal: \"\"         # clip name (ej. GX013962)")
    L.append("momentos_obligatorios: []    # lista de clips que SÍ o SÍ van")
    L.append("momentos_prohibidos: []      # clips o personas a excluir")
    L.append("titulo_provisional: \"\"")
    L.append("duracion_objetivo_min: 0")
    L.append("aprobado: false              # poner true cuando esté listo")
    L.append("aprobado_por: \"\"")
    L.append("fecha: \"\"")
    L.append("```")
    L.append("")
    L.append("Cuando `aprobado: true`, corré:")
    L.append("```bash")
    L.append("python scripts/build_paper_edit.py <viaje>")
    L.append("```")
    L.append("")
    return L


def render_md(viaje, ann, inv, transcripts, geocode, adr, intensity_master,
              brief_text):
    meta = (ann or {}).get("meta", {}) or {}
    title = meta.get("viaje") or viaje
    total_clips = len(inv.get("clips", [])) if inv else 0
    total_dur = sum(c.get("duration_s", 0) for c in (inv or {}).get("clips", []))

    adr_segments = (adr or {}).get("top_segments", [])
    adr_per = adrenaline_by_clip(adr)
    phrases = top_phrases(transcripts, limit=10)
    moments = top_moments(adr_segments, limit=10)
    climaxes_raw = sorted(adr_segments, key=lambda s: -s.get("score", 0))
    seen, climaxes = set(), []
    for s in climaxes_raw:
        if s.get("clip") in seen:
            continue
        seen.add(s.get("clip"))
        climaxes.append(s)
        if len(climaxes) >= 3:
            break

    places = []
    if geocode:
        seen_p = set()
        for k, v in geocode.items():
            place = (v or {}).get("place")
            if place and place != "?" and place not in seen_p:
                places.append(place)
                seen_p.add(place)

    # Landscapes para hooks
    landscapes = []
    intensity_per_clip = {}
    if intensity_master and isinstance(intensity_master, dict):
        clips_im = intensity_master.get("clips")
        if isinstance(clips_im, dict):
            for k, v in clips_im.items():
                if isinstance(v, dict):
                    intensity_per_clip[k] = v.get("mean_motion") or v.get("mean_score") or 0
    for c in (inv or {}).get("clips", []):
        name = c.get("name", "")
        dur = c.get("duration_s", 0)
        if dur < 20:
            continue
        place = get_place(name, geocode)
        if not place:
            continue
        mean_int = intensity_per_clip.get(name, 0)
        landscapes.append({"clip": name, "place": place, "dur": dur,
                           "score": dur - mean_int * 0.5})
    landscapes.sort(key=lambda x: -x["score"])
    landscapes = landscapes[:5]

    user_notes = collect_user_notes(ann)
    user_roles = collect_user_roles(ann)
    vertical_cands = vertical_candidates(inv, adr_segments, transcripts,
                                          user_notes, geocode)
    tipo, tono = infer_tipo_tono(adr_segments, phrases, transcripts)
    hook_phrase = best_phrase_for_kind(phrases, "wonder") or \
                  best_phrase_for_kind(phrases, "question") or \
                  (phrases[0] if phrases else None)
    problem_phrase = best_phrase_for_kind(phrases, "problem")
    wonder_phrase = best_phrase_for_kind(phrases, "wonder")
    climax_clip = climaxes[0]["clip"] if climaxes else None
    climax_hint = (climaxes[0].get("transcript_hint") or "").strip() if climaxes else ""
    payoff_clip = landscapes[-1]["clip"] if landscapes else None
    payoff_place = landscapes[-1]["place"] if landscapes else None
    # Estimar duración objetivo
    if total_dur > 0:
        dur_min = max(8, min(18, round(total_dur / 60 / 8)))
    else:
        dur_min = 10

    L = []
    L.append(f"# Story report — {title}")
    L.append("")
    L.append("> **Documento editorial principal del viaje.** Acá se decide qué video se cuenta.")
    L.append("> Todo lo que viene después (paper_edit, timeline, render) depende de este doc.")
    L.append("> Leé las 12 secciones con criterio (típico: 20-40 min). Llená la sección 12 al final con tu decisión.")
    L.append("> No tratés esto como un resumen rápido — si lo aprobás superficial, el video sale superficial.")
    L.append("")
    L.append(f"**Material**: {total_clips} clips · {fmt_hms(total_dur)} raw  ")
    if places:
        L.append(f"**Lugares**: {', '.join(places[:6])}{' …' if len(places)>6 else ''}  ")
    notes_count = sum(1 for v in user_notes.values() if v.strip())
    L.append(f"**Notas del usuario por clip**: {notes_count}/{total_clips}"
             + ("  _(notas vacías — el reporte usa señales automáticas; agregá notas para "
                "afinar la sección 5)_" if notes_count == 0 else ""))
    L.append("")
    L.append("---")
    L.append("")

    L += render_section_1(places, tipo, tono, dur_min, hook_phrase, payoff_clip,
                          payoff_place)
    L += render_section_2(tipo, tono, places, climax_clip, climax_hint,
                          problem_phrase, wonder_phrase)
    L += render_section_3(phrases, places, climaxes, tipo)
    L += render_section_4(phrases, climaxes, landscapes)
    L += render_section_5(inv, user_notes, adr_per, geocode, transcripts,
                          user_roles)
    L += render_section_6(moments, user_notes)
    L += render_section_7(ann, transcripts, user_notes, vertical_cands)
    L += render_section_8(inv, adr_per, transcripts, user_notes)
    L += render_section_9(None, climax_clip, places, dur_min)
    L += render_section_10(places, climax_hint)
    L += render_section_11(vertical_cands)
    L += render_section_12()

    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    if not pdir.exists():
        print(f"[ERR] {pdir} no existe")
        sys.exit(1)

    out_path = pdir / "work" / "story_report.md"
    if out_path.exists() and not args.force:
        print(f"[WARN] {out_path.relative_to(PROJ)} ya existe. --force para sobrescribir.")
        sys.exit(0)

    ann = load_yaml(pdir / "clip_annotation.yaml")
    inv = load_json(pdir / "work" / "inventory.json")
    adr = load_json(pdir / "work" / "adrenaline.json") or {}
    geocode = load_json(pdir / "work" / "geocode.json") or {}
    intensity_master = load_json(pdir / "work" / "intensity_master.json")
    transcripts = load_transcripts(pdir)

    brief_path = pdir / "pretrip_brief.md"
    brief_text = brief_path.read_text(encoding="utf-8") if brief_path.exists() else ""

    md = render_md(args.viaje, ann, inv, transcripts, geocode, adr,
                   intensity_master, brief_text)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(md, encoding="utf-8")
    print(f"[OK] {out_path.relative_to(PROJ)} ({len(md):,} chars)")
    print(f"\nEste es el documento editorial principal del viaje.")
    print(f"Leélo con criterio (típico: 20-40 min). Llená la sección 12 con tu decisión.")
    print(f"Después: python scripts/build_paper_edit.py {args.viaje}")


if __name__ == "__main__":
    main()
