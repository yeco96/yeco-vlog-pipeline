r"""5 propuestas de título estilo @yecoCR.

Aprende el patrón leyendo `reference/metadata/channel_recent.jsonl` (titulares
publicados del canal) y lo cruza con la anotación del viaje activo
(`clip_annotation.yaml`: ruta, climax, datos_viaje).

Patrones observados en hits reales del canal:
  - Frase corta + lugar específico ("RUTA SIN SALIDA - Las Rejas de Dota")
  - Pregunta implícita o desafío ("Es mas dificil de lo que crei")
  - Lugar emocional + emoji moderado (Volcano 🌋, Off-Road 🏕)
  - Es bilingüe ES/EN (mayoría ES, ~30% EN para alcance internacional)

Uso:
  python scripts/suggest_titles.py <viaje>
  python scripts/suggest_titles.py <viaje> --lang en      # solo inglés
  python scripts/suggest_titles.py <viaje> --append       # appendar al brief
"""
import sys, io, json, argparse, re
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    print("[ERR] requiere PyYAML. pip install pyyaml")
    sys.exit(1)

PROJ = Path(__file__).resolve().parent.parent
CHANNEL_JSONL = PROJ / "reference" / "metadata" / "channel_recent.jsonl"


def load_hits():
    """Lee titulares del canal. Si no existe el archivo, devuelve [] (no es crítico)."""
    if not CHANNEL_JSONL.exists():
        return []
    out = []
    for line in CHANNEL_JSONL.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
            out.append({"title": obj.get("title", ""), "duration": obj.get("duration", 0)})
        except json.JSONDecodeError:
            pass
    return out


def load_annotation(viaje: str):
    p = PROJ / "projects" / viaje / "clip_annotation.yaml"
    if not p.exists():
        return None
    return yaml.safe_load(p.read_text(encoding="utf-8"))


EMPTY_SIG = {
    "viaje": "", "ruta": "", "lugares": [], "km": 0, "caidas": 0,
    "terreno": "", "climax_desc": "", "highlights": [],
    "encuentros": 0, "msnm_bajado": 0,
}


def extract_signals(ann: dict) -> dict:
    """Pull señales semánticas del clip_annotation. Siempre devuelve todas las keys."""
    sig = dict(EMPTY_SIG)
    if not ann:
        return sig
    meta = ann.get("meta", {}) or {}
    datos = ann.get("datos_viaje", {}) or {}
    climax = ann.get("climax", {}) or {}
    highlights = meta.get("highlights", []) or []
    ruta = meta.get("ruta", "")
    lugares = [s.strip() for s in re.split(r"[→\-]", ruta) if s.strip()]
    sig.update({
        "viaje": meta.get("viaje", ""),
        "ruta": ruta,
        "lugares": lugares,
        "km": datos.get("km_real") or meta.get("km_estimados", 0),
        "caidas": datos.get("caidas", 0),
        "terreno": datos.get("tipo_terreno", ""),
        "climax_desc": climax.get("descripcion", ""),
        "highlights": highlights,
        "encuentros": datos.get("encuentros_memorables", 0),
        "msnm_bajado": datos.get("msnm_total_bajado", 0),
    })
    return sig


def has_emoji(s: str) -> bool:
    return any(ord(c) > 0x2600 for c in s)


def style_stats(hits):
    """Analiza patrones de los hits del canal."""
    if not hits:
        return {"avg_len": 60, "emoji_rate": 0.6, "uses_pipes": False, "lang": "es"}
    titles = [h["title"] for h in hits if h["title"]]
    return {
        "avg_len": sum(len(t) for t in titles) / max(1, len(titles)),
        "emoji_rate": sum(1 for t in titles if has_emoji(t)) / max(1, len(titles)),
        "uses_pipes": sum(1 for t in titles if "|" in t) / max(1, len(titles)) > 0.3,
        "lang": "mixto",
    }


def propose_titles(sig: dict, style: dict, lang: str = "auto") -> list:
    """Genera 5 propuestas usando templates aprendidos del canal."""
    lugar_principal = sig["lugares"][-1] if sig["lugares"] else "Costa Rica"
    lugar_inicio = sig["lugares"][0] if sig["lugares"] else ""
    km = sig["km"]
    climax = (sig["climax_desc"] or "").strip()
    caidas = sig["caidas"]

    es = []
    en = []

    # T1: Lugar + emoción (estilo "Vamos al Cielo")
    if lugar_principal:
        es.append(f"{lugar_principal} — En Moto Hasta el Final 🏍")
    # T2: Stats + lugar (estilo "234 KM Hasta El Mar")
    if km and lugar_principal:
        es.append(f"{km} KM Hasta {lugar_principal} | Solo en Moto")
    # T3: Desafío implícito (estilo "Es mas dificil de lo que crei")
    if climax:
        es.append(f"{climax.capitalize()} — No Sabíamos lo que Venía")
    # T4: Ruta completa (estilo "De La Montaña al Pacífico")
    if lugar_inicio and lugar_principal and lugar_inicio != lugar_principal:
        es.append(f"De {lugar_inicio} al {lugar_principal} en Moto")
    # T5: Costo emocional (estilo "Entre Más Abajo Más Bonito")
    if sig.get("msnm_bajado") and sig["msnm_bajado"] > 800:
        es.append(f"Bajamos {sig['msnm_bajado']}m en Moto — Entre Más Abajo Más Bonito")
    elif sig["encuentros"] and sig["encuentros"] > 0:
        es.append(f"{lugar_principal}: La Gente que Encontramos en el Camino")
    else:
        es.append(f"Camino a {lugar_principal} 🌄 — Costa Rica Off-Road")

    # EN variants (canal usa ~30% inglés)
    if lugar_principal:
        en.append(f"Riding to {lugar_principal} 🏍 | Costa Rica 🇨🇷")
    if km and lugar_principal:
        en.append(f"{km} KM to {lugar_principal} on Two Wheels")
    if climax:
        en.append(f"We Didn't Expect This — {lugar_principal} Off-Road")

    if lang == "en":
        return en[:5] if len(en) >= 5 else en + es[: 5 - len(en)]
    if lang == "es":
        return es[:5]
    # auto: 3 ES + 2 EN (mix del canal)
    return es[:3] + en[:2]


def render_block(viaje: str, titles: list, sig: dict, style: dict) -> str:
    lines = [f"## Title proposals — {viaje}", ""]
    lines.append(f"_(generado por suggest_titles.py · ruta: {sig.get('ruta', 'TBD')} · "
                 f"hits del canal len_promedio={int(style['avg_len'])} chars, "
                 f"emoji_rate={int(style['emoji_rate']*100)}%)_")
    lines.append("")
    for i, t in enumerate(titles, 1):
        lines.append(f"{i}. {t}")
    lines.append("")
    lines.append("> Elegí 1, ajustá a lo REAL que pasó, pegalo en `meta.viaje` "
                 "del `clip_annotation.yaml` (será el title del YouTube final).")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--lang", choices=["auto", "es", "en"], default="auto")
    ap.add_argument("--append", action="store_true",
                    help="Appendar al pretrip_brief.md del proyecto")
    args = ap.parse_args()

    ann = load_annotation(args.viaje)
    if not ann:
        print(f"[WARN] No hay clip_annotation.yaml para {args.viaje}. "
              "Las propuestas serán genéricas.")
    sig = extract_signals(ann or {})
    hits = load_hits()
    style = style_stats(hits)
    titles = propose_titles(sig, style, lang=args.lang)

    print(f"=== {len(titles)} propuestas para {args.viaje} ===\n")
    for i, t in enumerate(titles, 1):
        print(f"  {i}. {t}")
    print()
    print(f"(Estilo aprendido de {len(hits)} titulares en channel_recent.jsonl)")

    if args.append:
        brief = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje)) / "pretrip_brief.md"
        if not brief.exists():
            print(f"[ERR] {brief} no existe. Correr primero scripts/pretrip_brief.py")
            sys.exit(1)
        block = "\n---\n\n" + render_block(args.viaje, titles, sig, style)
        with brief.open("a", encoding="utf-8") as f:
            f.write(block)
        print(f"\n[OK] appended a {brief.relative_to(PROJ)}")


if __name__ == "__main__":
    main()
