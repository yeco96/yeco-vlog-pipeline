r"""Valida post-viaje si capturaste el b-roll obligatorio del pretrip_brief.md.

Por qué importa: la lista del brief existe pero hoy se ignora silenciosamente.
Sin validación, "no grabé ese plano externo" sale a la luz en la edición —
demasiado tarde. Este script corre al volver del viaje + opcional al cerrar
el timeline para confirmar que esos shots están en la edición.

Lógica:
  1. Parse `projects/<viaje>/pretrip_brief.md` § "3. B-roll obligatorio" —
     extrae líneas con formato `- [ ] **Nombre** — descripción`.
  2. Por cada item busca evidencia en:
     - clip_annotation.yaml: keys.timestamps_clave[].tag y .nota
     - timeline_v3.json: clip.act, clip.note, clip.pull_quote
     - transcripts (si --deep): match de keywords en lo que dijo Yeco
  3. Reporta por item: ✅ encontrado en clip X | ❌ falta | ⚠️ ambiguo

Uso:
  python scripts/validate_broll.py <viaje>
  python scripts/validate_broll.py <viaje> --deep    # incluye transcripts
"""
import sys, io, json, argparse, re
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    print("[ERR] requiere PyYAML")
    sys.exit(1)

PROJ = Path(__file__).resolve().parent.parent

# Keywords adicionales por categoría conocida del template
KEYWORDS_HINTS = {
    "rollout":       ["motor", "arrancar", "encender", "arranque"],
    "establecimiento": ["wide", "establecimiento", "paisaje", "vista"],
    "detalle":       ["manubrio", "manos", "casco", "odometro", "odómetro", "tablero"],
    "cara":          ["selfie", "pov", "cara", "habla", "reacción", "reaccion"],
    "despedida":     ["alejándose", "alejandose", "despedida", "fade", "lejos"],
}


def parse_broll_items(brief_md: str) -> list[dict]:
    """Extrae items de §3. Cada item: {raw, name, hints[]}."""
    items = []
    # Captura sección §3
    m = re.search(r"## 3\.[^\n]+\n([\s\S]+?)(?=\n## 4\.)", brief_md)
    if not m:
        return items
    block = m.group(1)
    for line in block.splitlines():
        line = line.strip()
        if not line.startswith("- ["):
            continue
        # Form: - [ ] **Nombre** — descripción
        m2 = re.match(r"-\s*\[[ x]\]\s*\*\*([^*]+)\*\*\s*(?:—|--)?\s*(.*)$", line)
        if m2:
            name = m2.group(1).strip()
            desc = m2.group(2).strip()
        else:
            m3 = re.match(r"-\s*\[[ x]\]\s*(.+)", line)
            if not m3:
                continue
            name = m3.group(1).strip()
            desc = ""
        # Stripear placeholders <...>
        desc_clean = re.sub(r"<[^>]+>", "", desc).strip()
        # Keywords desde nombre + desc + hints conocidos
        hints = set()
        name_lc = name.lower()
        hints.add(name_lc)
        for word in re.findall(r"[a-záéíóúñ]{4,}", desc_clean.lower()):
            hints.add(word)
        for k, extras in KEYWORDS_HINTS.items():
            if k in name_lc:
                hints.update(extras)
        items.append({"name": name, "desc": desc_clean, "hints": sorted(hints)})
    return items


def search_in_annotation(item: dict, ann: dict) -> list[str]:
    """Busca evidencia en clip_annotation.yaml.clips[].timestamps_clave[].tag/nota."""
    hits = []
    if not ann or not ann.get("clips"):
        return hits
    for clip_name, clip_info in (ann.get("clips") or {}).items():
        tags_text = " ".join(
            f"{ts.get('tag','')} {ts.get('nota','')}"
            for ts in (clip_info.get("timestamps_clave") or [])
        ).lower()
        content = (clip_info.get("contenido") or "").lower()
        blob = f"{tags_text} {content}"
        for h in item["hints"]:
            if h in blob:
                hits.append(clip_name)
                break
    return hits


def search_in_timeline(item: dict, tl: dict) -> list[str]:
    """Busca en timeline.clips[].act/note/pull_quote/title."""
    hits = []
    for clip in tl.get("clips", []):
        blob = " ".join(str(clip.get(k, "")) for k in
                        ("act", "note", "pull_quote", "title", "stats")).lower()
        for h in item["hints"]:
            if h in blob:
                hits.append(clip.get("src", "?"))
                break
    return hits


def search_in_transcripts(item: dict, pdir: Path) -> list[str]:
    """Busca en transcripts/*.json (lazy load: solo si --deep)."""
    hits = []
    for sub in ("transcripts_v3", "transcripts"):
        d = pdir / "work" / sub
        if not d.exists():
            continue
        for p in d.glob("*.json"):
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                continue
            text = " ".join(s.get("text", "") for s in data.get("segments", [])).lower()
            for h in item["hints"]:
                if h in text:
                    hits.append(p.stem)
                    break
    return hits


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--deep", action="store_true",
                    help="Incluir búsqueda en transcripts (más lento)")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    brief = pdir / "pretrip_brief.md"
    if not brief.exists():
        print(f"[ERR] {brief.relative_to(PROJ)} no existe.")
        print(f"       Corré: python scripts/pretrip_brief.py {args.viaje}")
        sys.exit(1)

    brief_md = brief.read_text(encoding="utf-8")
    items = parse_broll_items(brief_md)
    if not items:
        print(f"[WARN] No detecté items de b-roll en §3 del brief.")
        sys.exit(2)

    ann_path = pdir / "clip_annotation.yaml"
    ann = yaml.safe_load(ann_path.read_text(encoding="utf-8")) if ann_path.exists() else None

    tl = None
    for name in [f"timeline_v3_{args.viaje}.json", "timeline_v3.json"]:
        tp = pdir / "work" / name
        if tp.exists():
            tl = json.loads(tp.read_text(encoding="utf-8"))
            break

    print(f"Brief: {brief.relative_to(PROJ)} | {len(items)} items de b-roll\n")

    n_ok = n_falta = n_amb = 0
    for item in items:
        ann_hits = search_in_annotation(item, ann or {}) if ann else []
        tl_hits = search_in_timeline(item, tl) if tl else []
        deep_hits = search_in_transcripts(item, pdir) if args.deep else []
        all_hits = sorted(set(ann_hits + tl_hits + deep_hits))

        if not all_hits:
            print(f"  ❌ FALTA   {item['name']}  (hints: {item['hints'][:4]}...)")
            n_falta += 1
        elif len(all_hits) == 1:
            print(f"  ✅ OK      {item['name']}  → {all_hits[0]}")
            n_ok += 1
        else:
            print(f"  ⚠️ AMBIG   {item['name']}  → {all_hits[:4]}{'...' if len(all_hits)>4 else ''}")
            n_amb += 1

    print()
    print(f"Resumen: ✅{n_ok}  ❌{n_falta}  ⚠️{n_amb}  (total {len(items)})")
    if n_falta:
        print(f"\n→ Los {n_falta} faltantes: o no se grabaron, o el clip_annotation no")
        print(f"  los tipa con tag/contenido reconocible. Revisar manualmente.")


if __name__ == "__main__":
    main()
