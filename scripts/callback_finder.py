r"""Propone clips de callback final: cierre que "responde" la pregunta del
pretrip_brief.md.

Por qué importa: el patrón Sinewan / Itchy Boots planta una pregunta en
el cold open y la responde con un clip o pull-quote al final. Sin callback,
el cierre se siente plano. Este script lee la pregunta del brief y muestra
los transcripts del último 20% del timeline para que el humano elija.

Lógica:
  1. Parse `projects/<viaje>/pretrip_brief.md` § "1. La pregunta del viaje"
     extrayendo la línea que arranca con `**Pregunta**:` (o el primer bullet).
  2. Calcula el rango de los últimos `--last-pct` clips del timeline (default 20%).
  3. Lee transcripts de esos clips (work/transcripts/*.json o transcripts_v3/).
  4. Para cada clip muestra: src, dur, transcripto en bruto (max 200 chars),
     score = overlap con keywords de la pregunta.
  5. Top-N ranked por score (default 5).

NO escribe nada al timeline: la elección de callback es editorial humana.

Uso:
  python scripts/callback_finder.py <viaje>
  python scripts/callback_finder.py <viaje> --last-pct 30 --top 8
  python scripts/callback_finder.py <viaje> --question "¿llegamos al mar?"
"""
import sys, io, json, argparse, re
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PROJ = Path(__file__).resolve().parent.parent

STOPWORDS = {
    "el", "la", "los", "las", "un", "una", "unos", "unas", "de", "del", "al",
    "a", "en", "y", "o", "pero", "que", "se", "lo", "le", "les", "su", "sus",
    "es", "son", "fue", "fueron", "ser", "esta", "este", "estos", "estas",
    "para", "por", "con", "sin", "como", "donde", "cuando", "quien", "cual",
    "me", "te", "nos", "os", "yo", "vos", "tu", "el", "ella", "ellos", "ellas",
    "muy", "mas", "menos", "tan", "tanto", "ya", "no", "si", "sí",
}


def extract_question(brief_md: str, override: str = None) -> str:
    if override:
        return override
    if not brief_md:
        return ""
    # Buscar línea "**Pregunta**: <texto>"
    m = re.search(r"\*\*Pregunta\*\*\s*:\s*(.+)", brief_md)
    if m:
        q = m.group(1).strip()
        # Stripear placeholders <...>
        q = re.sub(r"<[^>]+>", "", q).strip()
        if q:
            return q
    # Fallback: primer bullet de §1
    m = re.search(r"## 1\.[^\n]+\n([\s\S]+?)(?=\n## 2\.)", brief_md)
    if m:
        block = m.group(1)
        m2 = re.search(r"-\s*_?(.+?)_?$", block, re.MULTILINE)
        if m2:
            return m2.group(1).strip()
    return ""


def keywords_of(text: str) -> set:
    toks = re.findall(r"[a-záéíóúñ]{3,}", text.lower())
    return {t for t in toks if t not in STOPWORDS}


def load_transcripts(pdir: Path) -> dict:
    """Cargo todos los transcripts disponibles (v3 first, fallback a base)."""
    out = {}
    for sub in ("transcripts_v3", "transcripts"):
        d = pdir / "work" / sub
        if not d.exists():
            continue
        for p in d.glob("*.json"):
            stem = p.stem
            if stem in out:
                continue
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                continue
            text = " ".join(s.get("text", "") for s in data.get("segments", []))
            out[stem] = text.strip()
    return out


def find_timeline(pdir: Path):
    for name in [f"timeline_v3_{pdir.name}.json", "timeline_v3.json"]:
        p = pdir / "work" / name
        if p.exists():
            return p, json.loads(p.read_text(encoding="utf-8"))
    return None, None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--last-pct", type=int, default=20,
                    help="Porcentaje final del timeline a escanear (default 20)")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--question", default=None,
                    help="Override de la pregunta (si no hay pretrip_brief.md)")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    brief = pdir / "pretrip_brief.md"
    brief_md = brief.read_text(encoding="utf-8") if brief.exists() else ""

    question = extract_question(brief_md, args.question)
    if not question:
        print(f"[WARN] No pude extraer pregunta. Pasá --question \"...\" o llená el brief.")
        question = ""

    tl_path, tl = find_timeline(pdir)
    if not tl:
        print(f"[ERR] sin timeline en {pdir}/work/")
        sys.exit(1)

    clips = tl.get("clips", [])
    n = len(clips)
    cutoff = max(1, int(n * (100 - args.last_pct) / 100))
    last_clips = clips[cutoff:]

    transcripts = load_transcripts(pdir)
    q_keys = keywords_of(question)

    print(f"Pregunta: {question or '(no detectada)'}")
    print(f"Timeline: {tl_path.name} | clips totales={n} | escaneando últimos {len(last_clips)}")
    if q_keys:
        print(f"Keywords pregunta: {sorted(q_keys)}")
    print()

    candidates = []
    for clip in last_clips:
        src = clip.get("src", "")
        stem = src.rsplit(".", 1)[0]
        txt = transcripts.get(stem, "")
        if not txt:
            continue
        c_keys = keywords_of(txt)
        overlap = len(q_keys & c_keys) if q_keys else 0
        candidates.append({
            "src": src,
            "in": clip.get("in", 0),
            "out": clip.get("out", 0),
            "overlap": overlap,
            "text": txt[:240] + ("…" if len(txt) > 240 else ""),
            "matched": sorted(q_keys & c_keys) if q_keys else [],
        })

    if not candidates:
        print("[WARN] ningún clip del rango final tiene transcript. Corré whisper_batch.")
        sys.exit(2)

    # Sort: overlap desc, después por longitud transcripta (más texto = más probable callback hablado)
    candidates.sort(key=lambda c: (-c["overlap"], -len(c["text"])))

    print(f"=== Top {min(args.top, len(candidates))} candidatos callback ===\n")
    for i, c in enumerate(candidates[:args.top], 1):
        matched_txt = f"matches={c['matched']}" if c["matched"] else "matches=∅"
        print(f"  #{i}  {c['src']:<16} {c['in']}-{c['out']}s  overlap={c['overlap']:<2} {matched_txt}")
        print(f"        \"{c['text']}\"")
        print()


if __name__ == "__main__":
    main()
