r"""Score narrativo por clip: diálogo útil, cambios de ruta, problemas, llegadas.

Distinto a adrenaline (energía) y cinematic (visual). Mide qué tan
"contadora" es la voz/contexto del clip: explicaciones, preguntas,
descripciones de lugar, transiciones narrativas (cambios de geocode entre clips).

Inputs (en <project>/work/):
  - transcripts/<clip>.json    (Whisper segments; prefer transcripts_v3/ si existe)
  - geocode.json               (lugar por clip — detectar transición ruta)
  - inventory.json             (clips ordenados cronológicamente)

Output:
  <project>/work/story.json    (clips rankeados + breakdown por clip)

Score por clip (0-100):
  30 * speech_density_z       (fracción del clip con voz, capped a [0.2, 0.7] ideal)
  25 * vocabulary_richness    (palabras únicas / total — narrativa rica vs ranting)
  20 * dramatic_markers       (?, !, ¿, ¡, palabras como "mira", "increíble", "cuidado")
  15 * place_transition       (cambia geocode vs clip previo = avance ruta)
  10 * key_words_density      (lugares, nombres propios, números — densidad por minuto)

Uso:
  python scripts/score_story.py projects/<viaje>
"""
import os, sys, json, io, re, argparse
from pathlib import Path
from collections import Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

DRAMATIC_RE = re.compile(
    r"(\bmir[áa]\b|\bvi[ée]ndolo\b|\bincreíble\b|\bcuidado\b|\bnunca\b|"
    r"\bjamás\b|\bprimera vez\b|\b(este|esto|esa|aquí) es\b|"
    r"\bdebemos\b|\bvamos a\b|\bllegamos\b|\bsalimos\b|"
    # Slang tica auténtica (per docs/OBJETIVO.md — la firma de voz del canal)
    r"\bpura vida\b|\bdiay\b|\btuanis\b|\bqu[éeé] chiva\b|\bmae\b|\bmaje\b|"
    r"\bjueputa\b|\bsalado\b|\bbrete\b|\btodo bien\b|"
    # Micro-conflictos (los títulos que funcionan)
    r"\bme ca[íi]\b|\bno logramos\b|\bme dio miedo\b|\bun carro\b|"
    r"\bse atasc[óo]\b|\bse cay[óo]\b|\bnos perdimos\b|"
    r"\?+|!+|¿+|¡+)",
    re.IGNORECASE
)
KEYWORD_RE = re.compile(r"\b[A-Z][a-záéíóúñ]+\b|\b\d+\s*(km|metros|m|kilómetros|minutos|horas|hr|h)\b", re.IGNORECASE)


def load_transcript(work_dir, clip_basename):
    for sub in ("transcripts_v3", "transcripts"):
        p = work_dir / sub / f"{clip_basename}.json"
        if p.exists():
            return json.loads(p.read_text(encoding='utf-8'))
    return None


def compute_clip_score(clip, transcript, geocode, prev_geocode):
    """Devuelve dict con métricas + score 0-100."""
    duration = clip.get("duration_s", 0) or 1.0
    segments = (transcript.get("segments", []) if transcript else [])
    full_text = " ".join(s.get("text", "").strip() for s in segments)

    speech_s = sum((s.get("end", 0) - s.get("start", 0)) for s in segments)
    speech_density = speech_s / duration  # 0-1

    # Speech density sweet spot: [0.2, 0.7]. Penalizar fuera.
    if 0.2 <= speech_density <= 0.7:
        sd_score = 1.0
    elif speech_density < 0.2:
        sd_score = speech_density / 0.2
    else:  # >0.7
        sd_score = max(0, 1.0 - (speech_density - 0.7) * 2)

    # Vocabulary richness (palabras únicas / total)
    words = re.findall(r"\b[\wáéíóúñ]+\b", full_text.lower())
    n_words = len(words)
    n_unique = len(set(words))
    vocab_richness = (n_unique / n_words) if n_words >= 10 else 0

    # Dramatic markers density (matches per 100 chars)
    n_dramatic = len(DRAMATIC_RE.findall(full_text))
    dramatic_density = (n_dramatic / max(len(full_text), 1)) * 1000  # per 1000 chars
    dramatic_score = min(1.0, dramatic_density / 5)  # 5 markers per 1000 chars = max

    # Place transition (vs clip previo)
    cur_place = (geocode or {}).get("place", "") if geocode else ""
    prev_place = (prev_geocode or {}).get("place", "") if prev_geocode else ""
    place_transition = 1.0 if (cur_place and prev_place and cur_place != prev_place) else 0.0

    # Key words density (lugares/nombres propios/números por minuto)
    n_keywords = len(KEYWORD_RE.findall(full_text))
    keywords_per_min = n_keywords / (duration / 60) if duration > 0 else 0
    kw_score = min(1.0, keywords_per_min / 8)  # 8 keywords/min = max

    score = (30 * sd_score
             + 25 * vocab_richness
             + 20 * dramatic_score
             + 15 * place_transition
             + 10 * kw_score)

    return {
        "clip": clip["name"],
        "duration_s": round(duration, 1),
        "speech_density": round(speech_density, 2),
        "vocab_richness": round(vocab_richness, 2),
        "dramatic_density": round(dramatic_density, 2),
        "place_transition": bool(place_transition),
        "keywords_per_min": round(keywords_per_min, 1),
        "place": cur_place,
        "place_prev": prev_place,
        "score": round(score, 1),
        "preview_text": full_text[:150],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir", help="Path al proyecto")
    ap.add_argument("--top-n", type=int, default=30)
    args = ap.parse_args()

    project_dir = Path(args.project_dir).resolve()
    work_dir = project_dir / "work"
    inventory_path = work_dir / "inventory.json"
    geocode_path = work_dir / "geocode.json"
    out_path = work_dir / "story.json"

    if not inventory_path.exists():
        print(f"[ERR] No existe inventory: {inventory_path}")
        sys.exit(1)

    inv = json.loads(inventory_path.read_text(encoding='utf-8'))
    geocode = json.loads(geocode_path.read_text(encoding='utf-8')) if geocode_path.exists() else {}

    # Orden cronológico por creation_time
    clips_ordered = sorted(inv["clips"], key=lambda c: c.get("creation_time") or "")

    print(f"Proyecto: {project_dir.name}  |  Clips: {len(clips_ordered)}")

    results = []
    prev_geo = None
    for c in clips_ordered:
        base = c["name"].replace(".MP4", "").replace(".mp4", "")
        tr = load_transcript(work_dir, base)
        cur_geo = geocode.get(c["name"])
        scored = compute_clip_score(c, tr, cur_geo, prev_geo)
        results.append(scored)
        prev_geo = cur_geo

    results.sort(key=lambda x: -x["score"])

    out = {"top_clips": results[:args.top_n], "total": len(results)}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"\nGuardado JSON: {out_path}")

    # Markdown report legible
    md_path = work_dir / "story_score_top.md"
    lines = [
        f"# Top clips narrativos — {project_dir.name}",
        f"",
        f"_Generado por `score_story.py`. {len(results)} clips evaluados._",
        f"",
        f"**Métricas**: speech_density (% con voz, sweet 20-70%), vocab_richness (palabras únicas/total), dramatic_density (¿!¡? + frases clave), keywords_per_min (lugares/números/nombres), place_transition (cambia ubicación vs clip previo).",
        f"",
        f"## Top 30",
        f"",
        f"| # | Clip | Score | dur | sd | voc | drm | kw/min | trans | lugar | preview |",
        f"|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(results[:30], 1):
        trans = "→" if r["place_transition"] else "·"
        place = r["place"][:20] if r.get("place") else "-"
        preview = r["preview_text"][:80].replace("|", "\\|").replace("\n", " ")
        dur_mmss = f"{int(r['duration_s']//60)}:{int(r['duration_s']%60):02d}"
        lines.append(f"| {i} | `{r['clip']}` | {r['score']} | {dur_mmss} | {r['speech_density']:.2f} | "
                     f"{r['vocab_richness']:.2f} | {r['dramatic_density']:.1f} | "
                     f"{r['keywords_per_min']:.1f} | {trans} | {place} | {preview} |")
    md_path.write_text("\n".join(lines), encoding='utf-8')
    print(f"Guardado MD:   {md_path}")

    print(f"\nTOP 20 clips narrativos:")
    print(f"{'#':<3}{'clip':<14}{'score':>6}  {'sd':>4} {'voc':>4} {'drm':>4} {'kw':>4}  trans  texto")
    print("-" * 130)
    for i, r in enumerate(results[:20], 1):
        trans = "→" if r["place_transition"] else " "
        print(f"{i:<3}{r['clip']:<14}{r['score']:>6.1f}  "
              f"{r['speech_density']:>4.2f} {r['vocab_richness']:>4.2f} "
              f"{r['dramatic_density']:>4.1f} {r['keywords_per_min']:>4.1f}  {trans:^5}  "
              f"{r['preview_text'][:60]}")


if __name__ == "__main__":
    main()
