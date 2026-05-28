r"""Pre-llena clip_annotation.yaml con data del análisis (transcripts + scores +
geocode + intensity). El humano refina, no parte de blanco.

Por cada clip del inventory genera entry pre-llenado:
  - contenido: derivado del transcript (primera frase con voz)
  - importancia: alta|media|baja según multi-dim score
  - timestamps_clave: si hay pico de score, ventana 25s alrededor
  - lugar: del geocode si disponible
  - cada campo auto-llenado lleva flag `_auto: true`

También sugiere:
  - climax.clip = top adrenaline overall
  - privacidad.no_mostrar_clips = vacío (humano define)

Uso:
  python scripts/build_annotation_draft.py projects/<viaje>

NO sobrescribe clip_annotation.yaml si ya existe (a menos --force).
"""
import os, sys, json, io, argparse, re
from pathlib import Path
from collections import defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def load_json(p):
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding='utf-8'))
    except Exception:
        return None


def first_meaningful_phrase(segments, max_chars=80):
    """Primera frase >15 chars del transcript."""
    if not segments:
        return None
    for seg in segments:
        text = (seg.get("text") or "").strip()
        if len(text) >= 15:
            return text[:max_chars].rstrip(" .,")
    return None


def score_peak_for_clip(clip_name, segments):
    """Devuelve (t_peak, score) del pico de score en este clip, o None."""
    picks = [(s["start_s"], s["score"]) for s in segments if s["clip"] == clip_name]
    if not picks:
        return None
    picks.sort(key=lambda p: -p[1])
    return picks[0]


def yaml_escape(s):
    """Escape mínimo para YAML inline. Quote si tiene chars problemáticos."""
    if s is None:
        return '""'
    s = str(s).replace("\\", "/").replace("\n", " ").replace('"', "'")
    if any(c in s for c in (":", "#", "[", "]", "{", "}", ",", "&", "*", "!", "|", ">", "%", "@", "`")):
        return f'"{s}"'
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--force", action="store_true",
                    help="Sobrescribir clip_annotation.yaml si ya existe")
    ap.add_argument("--output", default=None,
                    help="Path destino (default: <project>/clip_annotation.yaml)")
    args = ap.parse_args()

    pd = Path(args.project_dir).resolve()
    work = pd / "work"
    yaml_out = Path(args.output) if args.output else pd / "clip_annotation.yaml"

    if yaml_out.exists() and not args.force:
        print(f"[ERR] {yaml_out} ya existe. Usar --force para sobrescribir o --output=otro.yaml")
        sys.exit(1)

    inv = load_json(work / "inventory.json")
    if not inv:
        print(f"[ERR] Falta {work / 'inventory.json'}. Correr scripts/inventory.py primero.")
        sys.exit(2)

    geocode = load_json(work / "geocode.json") or {}

    # Scores opcionales
    adr = load_json(work / "adrenaline.json")
    cin = load_json(work / "cinematic.json")
    sto = load_json(work / "story.json")
    adr_segs = (adr or {}).get("top_segments", [])
    cin_segs = (cin or {}).get("top_segments", [])
    sto_clips = (sto or {}).get("top_clips", [])

    # Set de top clips por dimensión (top-15)
    adr_top15 = {s["clip"] for s in adr_segs[:30]}  # 30 segments ~ probably 5-15 unique clips
    cin_top15 = {s["clip"] for s in cin_segs[:30]}
    sto_top15 = {c["clip"] for c in sto_clips[:15]}

    # Auto-climax: top clip por sum adrenaline scores
    auto_climax_clip = None
    auto_climax_t = 0
    if adr_segs:
        clip_score_sum = defaultdict(float)
        for s in adr_segs:
            clip_score_sum[s["clip"]] += s["score"]
        auto_climax_clip = max(clip_score_sum, key=clip_score_sum.get)
        # Tomar el segundo del pico
        peak = score_peak_for_clip(auto_climax_clip, adr_segs)
        if peak:
            auto_climax_t = int(peak[0])

    # Orden cronológico clips
    clips_ordered = sorted(inv["clips"], key=lambda c: c.get("creation_time") or c["name"])

    # Cargar transcripts (sample para inferir contenido)
    def get_transcript(clip_name):
        base = clip_name.replace(".MP4", "").replace(".mp4", "")
        for sub in ("transcripts_v3", "transcripts"):
            p = work / sub / f"{base}.json"
            if p.exists():
                try:
                    return json.loads(p.read_text(encoding='utf-8'))
                except Exception:
                    return None
        return None

    # Build YAML manualmente (PyYAML pierde el orden y formato pretty)
    out = []
    out.append("# Anotación clip-por-clip — PRE-LLENADO automáticamente por build_annotation_draft.py")
    out.append("# Cada campo con `_auto: true` fue derivado del análisis. Revisá y eliminá el flag")
    out.append("# después de validarlo o ajustarlo. Lo no-auto es lo que el humano ya editó.")
    out.append("")
    out.append("meta:")
    out.append(f"  viaje: \"{pd.name.replace('_', ' ').title()}\"   # _auto — confirmar título narrativo")
    out.append(f"  ruta: \"\"   # PENDIENTE humano — describir ruta")
    out.append(f"  dias: 1   # PENDIENTE humano")
    out.append(f"  km_estimados: null   # PENDIENTE humano")
    out.append(f"  personas: [\"Yeco\"]   # _auto — ajustar")
    out.append(f"  fecha_inicio: null   # PENDIENTE humano — formato YYYY-MM-DD")
    out.append(f"  fecha_fin: null")
    out.append(f"  highlights: []   # PENDIENTE humano — momentos memorables")
    out.append("")
    out.append("clips:")
    out.append("")

    n_pre_filled = 0
    n_clips = 0
    for clip in clips_ordered:
        n_clips += 1
        name = clip["name"]
        base = name.replace(".MP4", "")
        duration = clip.get("duration_s", 60)

        # Contenido del transcript
        tr = get_transcript(name)
        first_phrase = first_meaningful_phrase((tr or {}).get("segments", []))
        contenido = first_phrase or f"(sin voz detectada — {duration:.0f}s)"

        # Lugar del geocode
        place = (geocode.get(name) or {}).get("place")

        # Multi-dim score
        score_dims = sum([name in adr_top15, name in cin_top15, name in sto_top15])
        if score_dims >= 2:
            importancia = "alta"
        elif score_dims == 1:
            importancia = "media"
        elif duration < 15:
            importancia = "baja"
        else:
            importancia = "media"

        # Pico de score para timestamps_clave
        peak_segments = []
        for label, segs in (("ADR", adr_segs), ("CIN", cin_segs)):
            peak = score_peak_for_clip(name, segs)
            if peak:
                t_peak, score = peak
                t_in = max(0, int(t_peak) - 8)
                t_out = min(int(duration), int(t_peak) + 22)
                peak_segments.append((label, t_in, t_out, score))

        out.append(f"  {base}:")
        out.append(f"    contenido: {yaml_escape(contenido)}   # _auto — refinar")
        if place:
            out.append(f"    lugar: {yaml_escape(place)}   # _auto desde geocode")
        out.append(f"    importancia: {importancia}   # _auto (score_dims={score_dims})")
        if peak_segments:
            out.append(f"    timestamps_clave:   # _auto — picos de score, ajustar in/out")
            for label, t_in, t_out, score in peak_segments[:2]:
                t_in_str = f"{t_in//60}:{t_in%60:02d}"
                t_out_str = f"{t_out//60}:{t_out%60:02d}"
                out.append(f"      - {{ in: \"{t_in_str}\", out: \"{t_out_str}\", tag: \"peak_{label.lower()}\" }}")
        # No agrego excluir/privacidad/audio_nota auto — humano debe revisar
        out.append("")
        n_pre_filled += 1

    out.append("")
    out.append("# === MOMENTO CLIMAX DEL VIAJE ===")
    if auto_climax_clip:
        cl_base = auto_climax_clip.replace(".MP4", "")
        out.append(f"climax:")
        out.append(f"  clip: \"{cl_base}\"   # _auto — top adrenaline")
        out.append(f"  timestamp: \"{auto_climax_t//60}:{auto_climax_t%60:02d}\"   # _auto — segundo del pico")
        out.append(f"  descripcion: \"\"   # PENDIENTE humano — describir qué pasa")
        out.append(f"  usar_en_cold_open: true   # _auto — desactivar si no aplica")
    else:
        out.append("climax: {}   # sin adrenaline data o sin clímax — humano define si lo hay")
    out.append("")
    out.append("# === RESTRICCIONES PRIVACIDAD ===")
    out.append("privacidad:")
    out.append("  no_mostrar_personas: []   # PENDIENTE humano")
    out.append("  no_mostrar_clips: []   # PENDIENTE humano")
    out.append("")
    out.append("# === DATOS DEL VIAJE PARA OVERLAYS ===")
    out.append("datos_viaje:")
    out.append("  km_real: null")
    out.append("  caidas: 0")
    out.append("  encuentros_memorables: 0")
    out.append("")
    out.append("# === MÚSICA (override si querés tracks específicos) ===")
    out.append("musica:")
    out.append("  usar_default: true   # default = elige catálogo según mood")
    out.append("")

    yaml_out.parent.mkdir(parents=True, exist_ok=True)
    yaml_out.write_text("\n".join(out), encoding='utf-8')

    print(f"Pre-llenado {n_pre_filled} clips de {n_clips} en {yaml_out}")
    print(f"Auto-climax sugerido: {auto_climax_clip} en {auto_climax_t//60}:{auto_climax_t%60:02d}")
    print(f"\n⚠️  REQUIERE REVISIÓN HUMANA:")
    print(f"   1. Llenar meta (viaje, ruta, fechas, km, personas, highlights)")
    print(f"   2. Validar climax — si no hay clímax claro, dejar climax: {{}}")
    print(f"   3. Definir privacidad.no_mostrar_clips si aplica")
    print(f"   4. Refinar contenido de cada clip (PRE-LLENADO con primera frase del transcript)")
    print(f"   5. Validar timestamps_clave (PRE-LLENADO con picos de score adr/cin)")
    print(f"   6. Quitar `_auto: true` de campos que validaste")
    print(f"\nDespués: python scripts/clip_annotation_to_timeline.py projects/{pd.name}")


if __name__ == "__main__":
    main()
