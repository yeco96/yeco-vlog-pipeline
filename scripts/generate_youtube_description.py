r"""Descripción YouTube per-viaje: capítulos + ruta + equipo + música + tags.

Por qué cambió: la versión anterior estaba 100% hardcoded a montana (texto
fijo "Los Santos a Quepos / 300km / señora", paths a `work/` raíz deprecado,
17 hashtags fijos). Iba a romper o sacar texto de montana para cualquier
otro viaje. Ahora todo se deriva de:
  - projects/<viaje>/clip_annotation.yaml (meta, datos_viaje, motos, highlights)
  - projects/<viaje>/work/timeline_v3.json (chapters, music_tracks)
  - projects/<viaje>/work/geocode.json (lugares ordenados de la ruta)

Política hashtags: máx 12 (YouTube castiga >15). 4 genéricos del canal +
3 contextuales (terreno, vehículo) + N específicos del viaje (lugares).

Uso:
  python scripts/generate_youtube_description.py <viaje>
  python scripts/generate_youtube_description.py <viaje> --timeline <path>
  python scripts/generate_youtube_description.py <viaje> --dry-run    # stdout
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

# Hashtags base del canal (siempre incluidos)
TAGS_CANAL = ["motoaventura", "costarica", "puravida", "motovlog"]


def load_json(p: Path):
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def load_yaml(p: Path):
    if not p.exists():
        return None
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def find_timeline(project_dir: Path, override: Path = None) -> Path:
    if override:
        return override
    for name in [
        f"timeline_v3_{project_dir.name}.json",
        "timeline_v3.json",
    ]:
        p = project_dir / "work" / name
        if p.exists():
            return p
    return None


def deduce_places_from_geocode(geocode: dict, timeline_clips: list) -> list:
    """Lugares en orden de aparición en el timeline (sin duplicados consecutivos)."""
    if not geocode:
        return []
    seen = []
    for clip in timeline_clips:
        src = clip.get("src", "").rsplit(".", 1)[0]
        info = geocode.get(src) or {}
        place = (info.get("place") or "").strip()
        if place and place != "?" and (not seen or seen[-1] != place):
            seen.append(place)
    return seen


def normalize_tag(s: str) -> str:
    """Slugify a hashtag: 'Manuel Antonio' → 'manuelantonio'."""
    s = s.lower()
    s = re.sub(r"[áàä]", "a", s)
    s = re.sub(r"[éèë]", "e", s)
    s = re.sub(r"[íìï]", "i", s)
    s = re.sub(r"[óòö]", "o", s)
    s = re.sub(r"[úùü]", "u", s)
    s = re.sub(r"ñ", "n", s)
    s = re.sub(r"[^a-z0-9]+", "", s)
    return s


def build_hashtags(meta: dict, datos: dict, places: list, max_tags: int = 12) -> list:
    """4 canal + contextuales + lugares específicos. Dedupe + cap."""
    tags = list(TAGS_CANAL)

    # Contextuales por terreno
    terreno = (datos.get("tipo_terreno") or "").lower()
    if "off" in terreno or "off-road" in terreno:
        tags.append("offroad")
    if "asfalto" in terreno or "pavimento" in terreno:
        tags.append("touring")
    if "lluvia" in terreno or "barro" in terreno:
        tags.append("enduro")

    # Vehículo (solo si está en meta o highlights)
    text_blob = " ".join([str(x) for x in (meta.get("highlights") or [])]).lower()
    if "crf250" in text_blob or "crf 250" in text_blob:
        tags.append("hondacrf")
    if "klr" in text_blob:
        tags.append("kawasakiklr")

    # Lugares (primeros N para no saturar)
    for place in places[:5]:
        tag = normalize_tag(place)
        if tag and len(tag) > 2:
            tags.append(tag)

    # Dedupe preservando orden + cap
    seen = set()
    out = []
    for t in tags:
        if t not in seen:
            seen.add(t)
            out.append(t)
        if len(out) >= max_tags:
            break
    return out


def format_chapter_time(seconds: float) -> str:
    m, s = int(seconds // 60), int(seconds % 60)
    return f"{m:>2}:{s:02d}"


def render_description(viaje: str, ann: dict, timeline: dict, geocode: dict) -> str:
    meta = (ann or {}).get("meta", {}) or {}
    datos = (ann or {}).get("datos_viaje", {}) or {}
    highlights = meta.get("highlights") or []
    title = meta.get("viaje") or timeline.get("title") or viaje

    # Hook narrativo (1-2 frases)
    intro_lines = []
    ruta = meta.get("ruta", "")
    if ruta:
        intro_lines.append(f"{title} — {ruta}.")
    elif title:
        intro_lines.append(f"{title}.")
    if highlights:
        intro_lines.append(" ".join(highlights[:2]))

    out = []
    out.extend(intro_lines)
    out.append("")

    # Capítulos
    chapters = timeline.get("chapters", [])
    if chapters:
        out.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        out.append("📌 CAPÍTULOS")
        out.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        for ch in chapters:
            out.append(f"{format_chapter_time(ch['start'])}  {ch.get('title', '')}")
        out.append("")

    # Equipo (motos + riders + cámara)
    motos = meta.get("motos") or meta.get("vehiculos") or []
    riders = meta.get("personas") or []
    if motos or riders:
        out.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        out.append("🏍️ EQUIPO")
        out.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        for m in motos:
            out.append(f"• {m}")
        if riders:
            out.append(f"• Riders: {', '.join(riders)}")
        out.append("• Cámara: GoPro Hero")
        out.append("")

    # Ruta detallada (del geocode si existe)
    clips = timeline.get("clips", [])
    places = deduce_places_from_geocode(geocode or {}, clips)
    if places:
        out.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        out.append("🗺️ RUTA")
        out.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        out.append(" → ".join(places))
        out.append("")
    elif ruta:
        out.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        out.append("🗺️ RUTA")
        out.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        out.append(ruta)
        out.append("")

    # Música (tracks del timeline + atribución Pixabay)
    tracks = timeline.get("music_tracks", [])
    if tracks:
        out.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        out.append("🎵 MÚSICA")
        out.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        out.append("Royalty-free de Pixabay Music:")
        for t in tracks:
            name = t.replace(".mp3", "").replace("_", " ")
            out.append(f"• {name}")
        out.append("Licencia: Pixabay Content License (uso comercial)")
        out.append("")

    # CTA
    out.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    out.append("👍 SI TE GUSTÓ")
    out.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    out.append("Suscribite al canal y dejame en comentarios cuál sería el próximo viaje.")
    out.append("")

    # Hashtags
    tags = build_hashtags(meta, datos, places)
    out.append(" ".join(f"#{t}" for t in tags))

    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--timeline", default=None)
    ap.add_argument("--dry-run", action="store_true", help="Imprime sin escribir")
    args = ap.parse_args()

    project_dir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    if not project_dir.exists():
        print(f"[ERR] {project_dir} no existe")
        sys.exit(1)

    ann = load_yaml(project_dir / "clip_annotation.yaml")
    tl_path = find_timeline(project_dir, Path(args.timeline) if args.timeline else None)
    if not tl_path:
        print(f"[ERR] no encontré timeline en {project_dir}/work/")
        sys.exit(2)
    timeline = load_json(tl_path)
    geocode = load_json(project_dir / "work" / "geocode.json")

    text = render_description(args.viaje, ann, timeline, geocode)

    if args.dry_run:
        print(text)
        return

    out_dir = project_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "youtube_description.txt"
    out_file.write_text(text, encoding="utf-8")
    print(f"[OK] {out_file.relative_to(PROJ)} ({len(text)} chars)")
    print(f"     ({timeline.get('chapters', []).__len__()} chapters · "
          f"{len(timeline.get('music_tracks', []))} tracks · "
          f"{len([l for l in text.splitlines() if l.startswith('#')])} hashtag lines)")


if __name__ == "__main__":
    main()
