r"""Genera/mergea un summary narrativo legible clip-por-clip.

Por qué importa: `clip_annotation.yaml` es denso (anidación + comillas) y
difícil de leer corrido. El humano piensa en prosa cronológica
("GX012997 cruce de puente, después caída"), no en YAML. Este script
cierra ese gap:

  - `--generate` arma `projects/<viaje>/clip_summary.md` con TODO lo que
    sabemos auto (transcript, peaks, geocode, faces, rotación, score)
    + sugerencias 💡 + espacio "Tu nota:" para edits humanos.
  - Humano edita el .md (agrega ⭐❌🎯🎬🔒🎵 y notas en texto libre).
  - `--merge` re-parsea el .md editado y mergea al clip_annotation.yaml
    (idempotente: NO sobreescribe lo que ya está bien).

Marcadores que el parser entiende (en líneas de "Tu nota"):
  ⭐ <texto>                    → timestamps_clave[].tag = "importante", nota=texto
  ❌ <razón>                    → excluir el clip completo, razon=texto
  ❌ <hh:mm>-<hh:mm> <razón>    → excluir rango específico
  🎯                            → climax.clip = <este clip>
  🎬                            → climax.usar_en_cold_open = true (requiere 🎯 también)
  🔒 <persona/razón>            → privacidad.no_mostrar_clips += <este clip>
  🎵 <nota>                     → mute_audio = true

Idempotente. Si volvés a generar después de editar, preserva tus notas
(detecta bloque "Tu nota:" y no lo regenera).

Uso:
  python scripts/clip_summary.py <viaje> --generate
  python scripts/clip_summary.py <viaje> --generate --force   # regen completo
  python scripts/clip_summary.py <viaje> --merge              # parsea edits → YAML
  python scripts/clip_summary.py <viaje> --merge --dry-run    # preview cambios
"""
import sys, io, json, argparse, re
from pathlib import Path
from datetime import datetime
from collections import defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    print("[ERR] requiere PyYAML")
    sys.exit(1)

PROJ = Path(__file__).resolve().parent.parent

USER_NOTE_MARKER = "**Tu nota** (editable):"
USER_NOTE_END = "<!-- end-tu-nota -->"


def load_json(p: Path):
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def load_yaml(p: Path):
    if not p.exists():
        return None
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def parse_ct(s: str):
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt if dt.year >= 2020 else None
    except Exception:
        return None


def fmt_hms(seconds: float) -> str:
    if not seconds:
        return "?"
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h}h {m:02d}min" if h else f"{m}min {s:02d}s"


def fmt_clip_time(seconds: float) -> str:
    """0:45 format para mostrar timestamps dentro de un clip."""
    m, s = int(seconds // 60), int(seconds % 60)
    return f"{m}:{s:02d}"


def score_color(score: float) -> str:
    if score >= 40:
        return "🔴"
    if score >= 25:
        return "🟡"
    return "🟢"


def collect_transcript(transcript_data) -> str:
    if not transcript_data:
        return ""
    segs = transcript_data.get("segments", [])
    text = " ".join(s.get("text", "").strip() for s in segs)
    return text[:240] + ("…" if len(text) > 240 else "")


def collect_peaks_for_clip(clip_name: str, adr_segments: list, top_n=4) -> list:
    """Devuelve segments del adrenaline.top_segments que correspondan a este clip."""
    matches = [s for s in adr_segments if s.get("clip") == clip_name]
    matches.sort(key=lambda s: -s["score"])
    return matches[:top_n]


def get_top_score(clip_name: str, adr_segments: list) -> float:
    matches = [s["score"] for s in adr_segments if s.get("clip") == clip_name]
    return max(matches) if matches else 0.0


def order_clips_by_creation(inventory) -> list:
    """Lista de (creation_time, clip_dict) en orden cronológico."""
    ordered = []
    for c in inventory.get("clips", []):
        ct = parse_ct(c.get("creation_time"))
        if ct:
            ordered.append((ct, c))
        else:
            ordered.append((datetime.max, c))  # sin ct al final
    ordered.sort(key=lambda x: x[0])
    return ordered


def detect_climax_candidate(adr_segments: list) -> tuple:
    if not adr_segments:
        return None, 0
    top = max(adr_segments, key=lambda s: s["score"])
    return top["clip"], top["score"]


def render_summary_md(viaje: str, ann: dict, inv: dict, transcripts: dict,
                      geocode: dict, adr: dict, orientation: dict,
                      existing_notes: dict) -> str:
    """Construye el markdown completo."""
    meta = (ann or {}).get("meta", {}) or {}
    title = meta.get("viaje") or viaje
    fecha = meta.get("fecha_inicio", "")
    total_clips = len(inv.get("clips", []))
    total_dur = sum(c.get("duration_s", 0) for c in inv.get("clips", []))

    adr_segments = (adr or {}).get("top_segments", [])
    climax_clip, climax_score = detect_climax_candidate(adr_segments)
    orient_map = {}
    if orientation:
        for clip_name, info in (orientation.get("clips") or orientation).items():
            if isinstance(info, dict):
                orient_map[clip_name] = info.get("final_flip") or info.get("flip", False)

    blacklist = set(((ann or {}).get("privacidad") or {}).get("no_mostrar_clips") or [])

    lines = []
    lines.append(f"# Clip summary — {viaje}")
    lines.append("")
    lines.append(f"**Viaje**: {title}")
    if fecha:
        lines.append(f"**Fecha**: {fecha}")
    lines.append(f"**Clips totales**: {total_clips} · **Duración raw**: {fmt_hms(total_dur)}")
    lines.append("")

    # Marcadores legend
    lines.append("## Marcadores (editá `**Tu nota**` con estos símbolos)")
    lines.append("")
    lines.append("| Símbolo | Significado |")
    lines.append("|---|---|")
    lines.append("| ⭐ | importante — incluir como `timestamps_clave` |")
    lines.append("| ❌ | excluir clip o rango (`❌ 0:00-2:30 audio malo`) |")
    lines.append("| 🎯 | marcar este clip como `climax` del viaje |")
    lines.append("| 🎬 | usar en cold open / highlight reel (requiere 🎯 también) |")
    lines.append("| 🔒 | privacidad — no mostrar (suma a `no_mostrar_clips`) |")
    lines.append("| 🎵 | tiene audio nativo, mutear (`mute_audio: true`) |")
    lines.append("")

    # Arco narrativo sugerido
    lines.append("## Arco narrativo sugerido (AI)")
    lines.append("")
    if climax_clip:
        lines.append(f"- **Cold open / highlight reel**: top adrenaline = `{climax_clip}` "
                     f"(score {climax_score:.1f})")
    chrono = order_clips_by_creation(inv)
    if chrono:
        first = chrono[0][1]["name"]
        last = chrono[-1][1]["name"]
        lines.append(f"- **Salida**: `{first}` (primer clip cronológico)")
        if climax_clip:
            lines.append(f"- **Climax**: `{climax_clip}` (caída/pico narrativo)")
        lines.append(f"- **Outro / callback**: `{last}` (último clip cronológico)")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Clips en orden cronológico")
    lines.append("")

    for ct, clip in chrono:
        clip_name = clip["name"]
        stem = clip_name.rsplit(".", 1)[0]
        ct_str = ct.strftime("%H:%M:%S") if ct != datetime.max else "??:??"

        place = (geocode.get(stem) or geocode.get(clip_name) or {}).get("place", "")
        place_str = place if place and place != "?" else "?"

        top_score = get_top_score(clip_name, adr_segments)
        color = score_color(top_score)

        flags = []
        if clip_name == climax_clip and top_score > 0:
            flags.append("🎯 CLIMAX-AUTO")
            flags.append("🎬 COLD-OPEN-CAND")
        if clip_name in blacklist:
            flags.append("🔒 BLACKLISTED")
        if orient_map.get(clip_name):
            flags.append("↩️ rotate180")
        flags_str = " ".join(flags)

        dur = clip.get("duration_s", 0)

        lines.append(f"### {clip_name} · {ct_str} · {place_str} {color} score={top_score:.1f} {flags_str}".rstrip())
        lines.append(f"**Duración**: {dur:.1f}s · **Codec**: {clip.get('vcodec','?')} {clip.get('width','?')}x{clip.get('height','?')}@{clip.get('fps','?')}fps")

        # Transcript
        t = collect_transcript(transcripts.get(stem) or transcripts.get(clip_name))
        if t:
            lines.append(f"**Transcript**: \"{t}\"")
        else:
            lines.append(f"**Transcript**: _(sin transcripción)_")

        # Peaks
        peaks = collect_peaks_for_clip(clip_name, adr_segments)
        if peaks:
            peak_strs = [f"{fmt_clip_time(p['start_s'])} score {p['score']:.0f}" for p in peaks]
            lines.append(f"**Peaks intensity**: " + " · ".join(peak_strs))

        # Sugerencias
        sugg = []
        if clip_name == climax_clip and top_score > 0:
            sugg.append(f"💡 Climax detectado por adrenaline.score = {top_score:.1f}")
        if peaks and peaks[0]["score"] >= 40:
            hint = peaks[0].get("transcript_hint", "")
            if hint:
                sugg.append(f"💡 Pull-quote candidato: \"{hint}\"")
        if sugg:
            lines.append("")
            for s in sugg:
                lines.append(s)

        # Tu nota — preserva si ya existe
        lines.append("")
        lines.append(USER_NOTE_MARKER)
        existing = existing_notes.get(clip_name, "")
        if existing.strip():
            lines.append(existing.rstrip())
        else:
            lines.append("- ")
        lines.append(USER_NOTE_END)
        lines.append("")
        lines.append("---")
        lines.append("")

    return "\n".join(lines)


def extract_existing_notes(summary_md: str) -> dict:
    """Lee un summary.md previo y devuelve {clip_name: nota_text}."""
    if not summary_md:
        return {}
    notes = {}
    current_clip = None
    in_note = False
    buf = []
    for line in summary_md.splitlines():
        m = re.match(r"###\s+([A-Z0-9_]+\.MP4)", line)
        if m:
            if current_clip and buf:
                notes[current_clip] = "\n".join(buf).strip()
            current_clip = m.group(1)
            buf = []
            in_note = False
            continue
        if line.strip() == USER_NOTE_MARKER:
            in_note = True
            continue
        if in_note:
            if line.strip() == USER_NOTE_END or line.startswith("---"):
                if current_clip:
                    notes[current_clip] = "\n".join(buf).strip()
                in_note = False
                buf = []
            else:
                buf.append(line)
    return notes


# ─── PARSE markdown editado → merge al clip_annotation.yaml ────────────────

RANGE_RE = re.compile(r"(\d{1,2}:\d{2})\s*[-–]\s*(\d{1,2}:\d{2})")


def parse_time_str(s: str) -> str:
    """Normaliza '1:23' a '1:23' (validación)."""
    m = re.match(r"^\d{1,2}:\d{2}$", s.strip())
    return s.strip() if m else None


def parse_clip_actions(notes: dict) -> dict:
    """Convierte {clip: nota_text} → {clip: {actions...}}."""
    actions = {}
    for clip, note in notes.items():
        ent = {
            "stars": [],          # [(range_or_none, text)]
            "excludes": [],       # [(range_or_none, razon)]
            "climax": False,
            "cold_open": False,
            "privacy": [],        # razones
            "mute": False,
        }
        for raw_line in note.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            # Strip leading "- "
            if line.startswith("- "):
                line = line[2:].strip()
            if line.startswith("⭐"):
                payload = line[1:].strip()
                rng = RANGE_RE.search(payload)
                ent["stars"].append((rng.group(0) if rng else None, payload))
            elif line.startswith("❌"):
                payload = line[1:].strip()
                rng = RANGE_RE.search(payload)
                ent["excludes"].append((rng.group(0) if rng else None, payload))
            elif line.startswith("🎯"):
                ent["climax"] = True
            elif line.startswith("🎬"):
                ent["cold_open"] = True
            elif line.startswith("🔒"):
                ent["privacy"].append(line[1:].strip())
            elif line.startswith("🎵"):
                ent["mute"] = True
        if any([ent["stars"], ent["excludes"], ent["climax"],
                ent["cold_open"], ent["privacy"], ent["mute"]]):
            actions[clip] = ent
    return actions


def merge_actions_to_yaml(ann: dict, actions: dict) -> tuple[dict, dict]:
    """Aplica las actions del summary al ann (idempotente). Devuelve (ann_new, stats)."""
    ann = ann or {}
    ann.setdefault("clips", {})
    stats = defaultdict(int)

    climax_clips = []
    for clip, ent in actions.items():
        if ent["climax"]:
            climax_clips.append(clip)

        cdata = ann["clips"].get(clip) or {}

        # Stars → timestamps_clave
        if ent["stars"]:
            cdata.setdefault("timestamps_clave", [])
            for rng, text in ent["stars"]:
                already = any(t.get("nota") == text for t in cdata["timestamps_clave"])
                if already:
                    continue
                entry = {"tag": "importante", "nota": text}
                if rng:
                    rin, rout = rng.split("-") if "-" in rng else rng.split("–")
                    entry["in"] = rin.strip()
                    entry["out"] = rout.strip()
                cdata["timestamps_clave"].append(entry)
                stats["stars_added"] += 1

        # Excludes → excluir[]
        if ent["excludes"]:
            cdata.setdefault("excluir", [])
            for rng, razon in ent["excludes"]:
                if rng:
                    rin, rout = rng.split("-") if "-" in rng else rng.split("–")
                    e = {"desde": rin.strip(), "hasta": rout.strip(), "razon": razon}
                else:
                    e = {"desde": "0:00", "hasta": "end", "razon": razon}
                already = any(x.get("desde") == e["desde"] and x.get("hasta") == e["hasta"]
                              for x in cdata["excluir"])
                if not already:
                    cdata["excluir"].append(e)
                    stats["excludes_added"] += 1

        if ent["mute"] and not cdata.get("mute_audio"):
            cdata["mute_audio"] = True
            stats["muted"] += 1

        if cdata:
            ann["clips"][clip] = cdata

        # Privacy
        if ent["privacy"]:
            ann.setdefault("privacidad", {}).setdefault("no_mostrar_clips", [])
            if clip not in ann["privacidad"]["no_mostrar_clips"]:
                ann["privacidad"]["no_mostrar_clips"].append(clip)
                stats["privacy_added"] += 1

    # Climax: solo el primero que tenga 🎯 (humano elige 1; si marca varios, warning)
    if len(climax_clips) > 1:
        print(f"[WARN] Múltiples clips marcados 🎯: {climax_clips}. Uso el primero.")
    if climax_clips:
        chosen = climax_clips[0]
        ann.setdefault("climax", {})
        if ann["climax"].get("clip") != chosen:
            ann["climax"]["clip"] = chosen
            stats["climax_set"] += 1
        if actions[chosen]["cold_open"] and not ann["climax"].get("usar_en_cold_open"):
            ann["climax"]["usar_en_cold_open"] = True
            stats["cold_open_set"] += 1

    return ann, dict(stats)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--generate", action="store_true", help="Escribe clip_summary.md")
    g.add_argument("--merge", action="store_true", help="Lee clip_summary.md (editado) y mergea al YAML")
    ap.add_argument("--force", action="store_true",
                    help="--generate: regenera notas existentes; --merge: skip warning de YAML editado")
    ap.add_argument("--dry-run", action="store_true",
                    help="--merge: muestra cambios sin escribir el YAML")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    if not pdir.exists():
        print(f"[ERR] {pdir} no existe")
        sys.exit(1)

    summary_path = pdir / "clip_summary.md"
    yaml_path = pdir / "clip_annotation.yaml"

    if args.generate:
        ann = load_yaml(yaml_path) or {}
        inv = load_json(pdir / "work" / "inventory.json")
        if not inv:
            print(f"[ERR] sin inventory.json. Corré scripts/inventory.py primero.")
            sys.exit(2)
        adr = load_json(pdir / "work" / "adrenaline.json") or {}
        geocode = load_json(pdir / "work" / "geocode.json") or {}
        orientation = load_json(pdir / "work" / "orientation_final.json") or {}

        # Cargar transcripts (preferir v3 sobre base)
        transcripts = {}
        for sub in ("transcripts_v3", "transcripts"):
            d = pdir / "work" / sub
            if not d.exists():
                continue
            for p in d.glob("*.json"):
                stem = p.stem
                if stem in transcripts:
                    continue
                try:
                    transcripts[stem] = json.loads(p.read_text(encoding="utf-8"))
                except Exception:
                    pass

        existing_notes = {}
        if summary_path.exists() and not args.force:
            existing_notes = extract_existing_notes(summary_path.read_text(encoding="utf-8"))
            if existing_notes:
                print(f"[INFO] preservando {sum(1 for v in existing_notes.values() if v.strip() and v.strip()!='-')} notas existentes")

        md = render_summary_md(args.viaje, ann, inv, transcripts, geocode, adr,
                                orientation, existing_notes)
        summary_path.write_text(md, encoding="utf-8")
        print(f"[OK] {summary_path.relative_to(PROJ)} ({len(md):,} chars · {len(inv.get('clips',[]))} clips)")
        print(f"\nSiguiente: editá `{summary_path.name}` agregando ⭐❌🎯🎬🔒🎵 en")
        print(f"           cada bloque '**Tu nota**'. Después corré:")
        print(f"             python scripts/clip_summary.py {args.viaje} --merge")

    elif args.merge:
        if not summary_path.exists():
            print(f"[ERR] {summary_path.relative_to(PROJ)} no existe. Corré --generate primero.")
            sys.exit(2)
        md = summary_path.read_text(encoding="utf-8")
        notes = extract_existing_notes(md)
        actions = parse_clip_actions(notes)
        if not actions:
            print(f"[WARN] No detecté ningún marcador (⭐❌🎯🎬🔒🎵) en el summary. Nada que mergear.")
            sys.exit(0)

        ann = load_yaml(yaml_path) or {}
        ann_new, stats = merge_actions_to_yaml(ann, actions)

        print(f"=== Merge a clip_annotation.yaml ===\n")
        print(f"  Clips con actions: {len(actions)}")
        for k, v in sorted(stats.items()):
            print(f"  {k}: {v}")

        if args.dry_run:
            print(f"\n--dry-run: no se escribió. Quitar para aplicar.")
            return

        yaml_path.write_text(
            yaml.safe_dump(ann_new, allow_unicode=True, sort_keys=False, width=120),
            encoding="utf-8"
        )
        print(f"\n[OK] {yaml_path.relative_to(PROJ)} actualizado")
        print(f"     siguiente: python scripts/clip_annotation_to_timeline.py projects/{args.viaje}")


if __name__ == "__main__":
    main()
