r"""Story report: vista editorial resumida del material ANTES del timeline.

Por qué importa: la AI no debe saltar directo a `clip_annotation` clip-por-clip
y después al JSON. El humano necesita primero una lectura corta (1 página) de
qué hay en el viaje — top momentos, top frases, paisajes, climax candidatos,
descartes recomendados — y 2-3 propuestas de historia para elegir una.

Es el insumo para el `paper_edit.md` y para todas las decisiones de Fase 4-5.

Pensado para LEER en 2-3 minutos, NO para dump técnico. Si querés todo el
detalle, ya existe `clip_summary.md`. Este doc es resumen editorial.

Inputs (todos opcionales — usa lo que haya):
  - work/adrenaline.json       (top_segments con score, clip, hint)
  - work/inventory.json        (clips + creation_time + duration)
  - work/geocode.json          (place per clip)
  - work/transcripts*/         (frases literales)
  - work/intensity_master.json (densidad de motion+audio)
  - clip_annotation.yaml       (meta, climax, datos_viaje si existe)
  - pretrip_brief.md           (intent editorial si existe)

Output: projects/<viaje>/work/story_report.md

Uso:
  python scripts/build_story_report.py <viaje>
  python scripts/build_story_report.py <viaje> --force   # sobrescribe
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

# Triggers para detectar valores narrativos en transcripts
TENSION_WORDS = {"cuidado", "chocá", "choca", "se me", "casi", "no se",
                 "peligroso", "peligro", "mierda", "puta", "se cayó",
                 "caída", "diay", "qué susto"}
WONDER_WORDS = {"qué bonito", "qué chiva", "mirá", "tremendo", "wow",
                "increíble", "espectacular", "qué lugar", "qué vista"}
HUMOR_WORDS = {"jaja", "jajaja", "ay no", "pura vida", "mae", "qué cosa"}
QUESTION_WORDS = {"vamos a ver", "llegaremos", "se podrá", "será que",
                  "dónde", "cómo será", "¿"}


def load_json(p: Path):
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def load_yaml(p: Path):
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


def load_transcripts(pdir):
    """Devuelve {clip_stem: transcript_data} preferiendo v3 sobre base."""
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


def score_phrase(text):
    """Heurística simple: marca frases con valor narrativo (tensión, asombro,
    humor, pregunta). Score 0-100 — no para ranking fino, solo para filtrar
    ruido de carretera."""
    t = (text or "").lower()
    score = 0
    for w in TENSION_WORDS:
        if w in t:
            score += 30
            break
    for w in WONDER_WORDS:
        if w in t:
            score += 25
            break
    for w in HUMOR_WORDS:
        if w in t:
            score += 20
            break
    for w in QUESTION_WORDS:
        if w in t:
            score += 15
            break
    # Frase corta y directa (5-15 palabras) suma — más editable que párrafos
    words = t.split()
    if 4 <= len(words) <= 18:
        score += 10
    return min(100, score)


def top_phrases(transcripts, limit=5):
    """Devuelve [{clip, t, text, score}] top-N por score narrativo."""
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
                "clip": stem,
                "t": seg.get("start", 0),
                "text": text,
                "score": sc,
            })
    # Dedupe textos casi iguales
    seen = set()
    deduped = []
    for c in sorted(cands, key=lambda x: -x["score"]):
        key = re.sub(r"\s+", " ", c["text"].lower())[:40]
        if key in seen:
            continue
        seen.add(key)
        deduped.append(c)
        if len(deduped) >= limit:
            break
    return deduped


def top_moments(adr_segments, limit=10):
    """Top adrenaline segments deduplicando ventana temporal por clip."""
    if not adr_segments:
        return []
    # Si hay varios segments en el mismo clip cerca, quedarse con el mayor
    by_clip_window = {}
    for s in adr_segments:
        clip = s.get("clip")
        start = s.get("start_s", 0)
        bucket = (clip, start // 10)  # bucket de 10s
        prev = by_clip_window.get(bucket)
        if prev is None or s.get("score", 0) > prev.get("score", 0):
            by_clip_window[bucket] = s
    deduped = sorted(by_clip_window.values(), key=lambda s: -s.get("score", 0))
    return deduped[:limit]


def top_landscapes(inv, intensity_master, geocode, limit=5):
    """Paisajes premium: clips con baja intensidad media (no movimiento),
    duración razonable (>20s, soporta ver), y geocode con place real (no '?').
    Heurística — ni perfecta ni necesaria, suficiente para que el humano elija.
    """
    if not inv:
        return []
    intensity_per_clip = {}
    if intensity_master:
        # intensity_master: {clip: {mean_motion, mean_audio, ...}} o {clips:[...]}
        clips_im = intensity_master.get("clips") if isinstance(intensity_master, dict) else None
        if isinstance(clips_im, dict):
            for k, v in clips_im.items():
                if isinstance(v, dict):
                    intensity_per_clip[k] = v.get("mean_motion") or v.get("mean_score") or 0
    cands = []
    for c in inv.get("clips", []):
        name = c.get("name", "")
        stem = name.rsplit(".", 1)[0]
        dur = c.get("duration_s", 0)
        if dur < 20:
            continue
        place = (geocode.get(stem) or geocode.get(name) or {}).get("place") if geocode else None
        if place in (None, "?", ""):
            place = None
        mean_int = intensity_per_clip.get(name) or intensity_per_clip.get(stem) or 0
        # Score paisaje = duración (pesa más si el clip es largo, ergo wide
        # estática contemplativa) menos intensidad
        score = dur - mean_int * 0.5
        if place:
            score += 20  # geocode resuelto = ubicación nombrable
        cands.append({"clip": name, "place": place or "?", "dur": dur, "score": score})
    cands.sort(key=lambda x: -x["score"])
    return cands[:limit]


def discard_candidates(inv, adr_segments, transcripts, limit=8):
    """Sugiere clips probables descarte: cortos sin contenido, sin transcript
    relevante, sin pico adrenaline. Solo SUGERENCIAS — el humano confirma."""
    if not inv:
        return []
    scores_by_clip = defaultdict(float)
    for s in adr_segments or []:
        scores_by_clip[s.get("clip")] = max(scores_by_clip[s.get("clip")], s.get("score", 0))
    cands = []
    for c in inv.get("clips", []):
        name = c.get("name", "")
        stem = name.rsplit(".", 1)[0]
        dur = c.get("duration_s", 0)
        adr = scores_by_clip.get(name, 0)
        tr = transcripts.get(stem)
        has_speech = bool(tr and any((seg.get("text") or "").strip()
                                     for seg in tr.get("segments", [])))
        # Descarte si: corto + sin adrenalina + sin voz
        if dur < 12 and adr < 15 and not has_speech:
            cands.append({"clip": name, "dur": dur, "reason": "corto, sin pico, sin voz"})
        elif 12 <= dur < 40 and adr < 10 and not has_speech:
            cands.append({"clip": name, "dur": dur, "reason": "medio sin contenido detectado"})
    return cands[:limit]


def climax_candidates(adr_segments, top=3):
    """2-3 candidatos a climax: top adrenaline por clip distinto."""
    if not adr_segments:
        return []
    seen_clips = set()
    out = []
    for s in sorted(adr_segments, key=lambda x: -x.get("score", 0)):
        clip = s.get("clip")
        if clip in seen_clips:
            continue
        seen_clips.add(clip)
        out.append(s)
        if len(out) >= top:
            break
    return out


def propose_stories(adr_segments, transcripts, geocode, brief_text, top_phrases_list):
    """3 propuestas de historia A/B/C con hook tentativo.

    No es magia — la AI hace una lectura simple del material:
      A. Tensión/aventura  → si hay picos altos + frases de tensión
      B. Paisaje/contempla → si hay geocode rico + clips largos
      C. Ruta/itinerario   → cronológico, varios lugares

    Cada una sugiere hook (frase literal del transcript si existe).
    """
    has_tension = any(score_phrase(p["text"]) >= 30
                      and any(w in p["text"].lower() for w in TENSION_WORDS)
                      for p in top_phrases_list)
    has_wonder = any(any(w in p["text"].lower() for w in WONDER_WORDS)
                     for p in top_phrases_list)
    has_question = any(any(w in p["text"].lower() for w in QUESTION_WORDS)
                       for p in top_phrases_list)

    places = []
    if geocode:
        seen = set()
        for k, v in geocode.items():
            place = (v or {}).get("place")
            if place and place != "?" and place not in seen:
                places.append(place)
                seen.add(place)

    def pick_hook(predicate):
        for p in top_phrases_list:
            if predicate(p["text"].lower()):
                return f'"{p["text"].strip()}"  ({p["clip"]} @ {fmt_clip_time(p["t"])})'
        return None

    stories = []
    # A. Tensión
    hook_a = pick_hook(lambda t: any(w in t for w in TENSION_WORDS))
    if not hook_a and has_question:
        hook_a = pick_hook(lambda t: any(w in t for w in QUESTION_WORDS))
    stories.append({
        "label": "A — Aventura con tensión",
        "logline": "Hay un momento que estuvo a punto de salir mal. La historia se construye "
                   "alrededor de esa tensión y la resolución.",
        "hook": hook_a or "(falta una frase con tensión clara en transcript)",
        "fits_well": has_tension,
    })
    # B. Contemplativo
    hook_b = pick_hook(lambda t: any(w in t for w in WONDER_WORDS))
    stories.append({
        "label": "B — Ruta contemplativa",
        "logline": "Paisaje y atmósfera son el protagonista. Pocos textos, música, "
                   "silencios con vista. Tono Sinewan.",
        "hook": hook_b or "(usar plano wide del mejor paisaje sin frase)",
        "fits_well": has_wonder and len(places) >= 2,
    })
    # C. Itinerario
    if places:
        route = " → ".join(places[:3])
    else:
        route = "(definir ruta — geocode incompleto)"
    stories.append({
        "label": "C — Itinerario por etapas",
        "logline": f"Cronológico estilo Itchy Boots: {route}. Cada lugar es un capítulo. "
                   "Mezcla micro-conflictos + encuentros + paisajes.",
        "hook": pick_hook(lambda t: any(w in t for w in QUESTION_WORDS))
                or "(abrir con vista del punto de salida + voz de Yeco diciendo destino)",
        "fits_well": len(places) >= 3,
    })
    return stories


def propose_titles_basic(meta, places, climax_desc):
    """3 títulos sencillos. Si querés más, hay `suggest_titles.py`.

    Mantenemos esto LIGERO para no duplicar — sólo 3 propuestas básicas
    para arrancar la conversación editorial.
    """
    lugar = places[-1] if places else "Costa Rica"
    inicio = places[0] if places else ""
    titles = []
    titles.append(f"{lugar} — En Moto Hasta el Final")
    if inicio and inicio != lugar:
        titles.append(f"De {inicio} a {lugar} en Moto")
    else:
        titles.append(f"Camino a {lugar} — Costa Rica Off-Road")
    if climax_desc:
        titles.append(f"{climax_desc[:50]} — No Sabíamos lo que Venía")
    else:
        titles.append(f"Ruta Escondida a {lugar}")
    return titles


def render_md(viaje, ann, inv, transcripts, geocode, adr, intensity_master,
              brief_text):
    """Arma el .md final. Estilo: corto, escaneable, sin volcar datos crudos."""
    meta = (ann or {}).get("meta", {}) or {}
    datos = (ann or {}).get("datos_viaje", {}) or {}
    title = meta.get("viaje") or viaje
    total_clips = len(inv.get("clips", [])) if inv else 0
    total_dur = sum(c.get("duration_s", 0) for c in (inv or {}).get("clips", []))

    adr_segments = (adr or {}).get("top_segments", [])
    phrases = top_phrases(transcripts, limit=5)
    moments = top_moments(adr_segments, limit=10)
    landscapes = top_landscapes(inv, intensity_master, geocode, limit=5)
    discards = discard_candidates(inv, adr_segments, transcripts, limit=8)
    climaxes = climax_candidates(adr_segments, top=3)

    places = []
    if geocode:
        seen = set()
        for k, v in geocode.items():
            place = (v or {}).get("place")
            if place and place != "?" and place not in seen:
                places.append(place)
                seen.add(place)

    stories = propose_stories(adr_segments, transcripts, geocode, brief_text, phrases)
    climax_desc = (ann or {}).get("climax", {}).get("descripcion", "")
    titles = propose_titles_basic(meta, places, climax_desc)

    L = []
    L.append(f"# Story report — {title}")
    L.append("")
    L.append("> Resumen editorial para decidir QUÉ video se va a contar **antes** de tocar el timeline.")
    L.append("> Leer en 2-3 min. Después elegí historia + hook + climax abajo y corré `build_paper_edit.py`.")
    L.append("")
    L.append(f"**Material**: {total_clips} clips · {fmt_hms(total_dur)} raw")
    if places:
        L.append(f"**Lugares detectados**: {', '.join(places[:6])}{' …' if len(places)>6 else ''}")
    if brief_text:
        L.append(f"**Brief editorial**: ver `pretrip_brief.md` (existe)")
    L.append("")
    L.append("---")
    L.append("")

    # Top momentos
    L.append("## Top 10 momentos candidatos")
    L.append("")
    if moments:
        L.append("Picos detectados automáticamente (movimiento + audio + voz). El humano confirma.")
        L.append("")
        for i, m in enumerate(moments, 1):
            clip = m.get("clip", "?")
            t = fmt_clip_time(m.get("start_s", 0))
            score = m.get("score", 0)
            hint = (m.get("transcript_hint") or "").strip()
            hint_str = f' — "{hint}"' if hint else ""
            L.append(f"{i}. **{clip} @ {t}**  score {score:.0f}{hint_str}")
    else:
        L.append("_(sin adrenaline.json — correr `score_adrenaline.py` antes)_")
    L.append("")

    # Top frases
    L.append("## Top 5 frases (literales del transcript)")
    L.append("")
    if phrases:
        L.append("Para pull-quotes en pantalla. Minúsculas, puntuación viva, máx 1 cada ~90s.")
        L.append("")
        for i, p in enumerate(phrases, 1):
            L.append(f"{i}. _\"{p['text'].strip()}\"_  ({p['clip']} @ {fmt_clip_time(p['t'])})")
    else:
        L.append("_(sin transcripts o sin frases con suficiente valor narrativo)_")
    L.append("")

    # Top paisajes
    L.append("## Top 5 paisajes")
    L.append("")
    if landscapes:
        L.append("Wide premium para respiración visual / cierre / cold open contemplativo.")
        L.append("")
        for i, c in enumerate(landscapes, 1):
            L.append(f"{i}. **{c['clip']}**  ({c['place']})  · {c['dur']:.0f}s")
    else:
        L.append("_(no se pudieron identificar — falta inventory/geocode/intensity)_")
    L.append("")

    # Climax candidatos
    L.append("## Posibles climax")
    L.append("")
    if climaxes:
        L.append("2-3 candidatos a momento más fuerte del video. Elegí UNO en la decisión editorial abajo.")
        L.append("")
        for i, c in enumerate(climaxes, 1):
            clip = c.get("clip", "?")
            t = fmt_clip_time(c.get("start_s", 0))
            score = c.get("score", 0)
            hint = (c.get("transcript_hint") or "").strip()
            hint_str = f' — "{hint}"' if hint else ""
            L.append(f"{i}. **{clip} @ {t}**  score {score:.0f}{hint_str}")
    else:
        L.append("_(sin adrenaline data)_")
    L.append("")

    # Descartes
    L.append("## Descartes recomendados")
    L.append("")
    if discards:
        L.append("Sugerencia AI — confirmá. Bajan duración total sin perder historia.")
        L.append("")
        for d in discards:
            L.append(f"- {d['clip']} ({d['dur']:.0f}s) — {d['reason']}")
    else:
        L.append("_(no se detectaron clips claramente descartables)_")
    L.append("")

    # Historias
    L.append("---")
    L.append("")
    L.append("## Propuestas de historia (elegí UNA)")
    L.append("")
    for s in stories:
        marker = "  ⭐ encaja con el material" if s["fits_well"] else ""
        L.append(f"### {s['label']}{marker}")
        L.append("")
        L.append(s["logline"])
        L.append("")
        L.append(f"**Hook tentativo**: {s['hook']}")
        L.append("")

    # Títulos
    L.append("## 3 títulos candidatos")
    L.append("")
    L.append("(versión rápida — para más opciones: `python scripts/suggest_titles.py <viaje>`)")
    L.append("")
    for i, t in enumerate(titles, 1):
        L.append(f"{i}. {t}")
    L.append("")
    L.append("**Thumbnail idea**: frame del mejor paisaje + texto corto (3-5 palabras) "
             "que prometa lo del título. Reusar `generate_thumbnail_variants.py`.")
    L.append("")

    # Decisión editorial
    L.append("---")
    L.append("")
    L.append("## Decisión editorial (llená esto y guardá el archivo)")
    L.append("")
    L.append("```yaml")
    L.append("historia: A   # A | B | C")
    L.append("hook: \"...\"   # frase o descripción visual del primer corte")
    L.append("climax: GX0XXXXX   # nombre del clip elegido como climax")
    L.append("titulo_provisional: \"...\"")
    L.append("duracion_objetivo_min: 10   # 8-14 típico")
    L.append("descartes_confirmados: []   # lista de clips a excluir, copia de arriba")
    L.append("notas: |")
    L.append("  Cualquier ajuste / matiz que la AI no pudo detectar")
    L.append("```")
    L.append("")
    L.append("Siguiente paso: `python scripts/build_paper_edit.py " + viaje + "`")
    L.append("")

    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--force", action="store_true",
                    help="Sobrescribe story_report.md si existe")
    args = ap.parse_args()

    pdir = PROJ / "projects" / args.viaje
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
    print(f"\nLeé el doc, llená el bloque 'Decisión editorial' al final, después:")
    print(f"  python scripts/build_paper_edit.py {args.viaje}")


if __name__ == "__main__":
    main()
