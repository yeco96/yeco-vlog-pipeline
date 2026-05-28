r"""Recomienda duración óptima del vlog basándose en la DENSIDAD DE CONTENIDO,
no en un target fijo.

Por qué importa: el OBJETIVO 22-30 min funciona para viajes ricos en contenido
(caída + cultural moments + paisajes + drama). Para un viaje meditativo
sin clímax (ej. quepos) forzar 25 min agrega relleno. Para un viaje denso
con 3 climaxes + 5 lugares distintos, 12 min queda corto.

Inputs (en projects/<viaje>/work/):
  - adrenaline.json  → picos físicos/emocionales
  - cinematic.json   → momentos visuales fuertes
  - story.json       → clips narrativos
  - geocode.json     → lugares únicos visitados
  - inventory.json   → duración total raw disponible

Output:
  - Recomendación de duración con desglose
  - Comparación vs el target rígido de OBJETIVO (22-30)
  - Veredicto: corto / OK / largo según contenido real

Fórmula (heurística refinable):

  base = 10 min                          # piso mínimo para cualquier vlog
  + n_adr_picos × 18s   (cada pico = ventana de impacto)
  + n_cin_top  × 30s    (cada paisaje fuerte = 30s wide)
  + n_sto_top  × 45s    (cada clip narrativo = 45s contexto)
  + n_places   × 90s    (cada lugar = 90s de exploración)
  + n_multi_dim × 30s   (bonus para gems multi-dim)
  + climax_bonus = 90s si existe clip marcado act:climax
  cap min: 8 min, max: 40 min

Uso:
  python scripts/recommend_duration.py projects/<viaje>
  python scripts/recommend_duration.py projects/<viaje> --verbose
"""
import os, sys, json, io, argparse
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def load_json(p):
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding='utf-8'))
    except Exception:
        return None


def fmt_min(seconds):
    m, s = divmod(int(seconds), 60)
    return f"{m}:{s:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--write", action="store_true",
                    help="Escribir recomendación al status.yaml del proyecto")
    args = ap.parse_args()

    pd = Path(args.project_dir).resolve()
    work = pd / "work"

    adr = load_json(work / "adrenaline.json")
    cin = load_json(work / "cinematic.json")
    sto = load_json(work / "story.json")
    geocode = load_json(work / "geocode.json") or {}
    inv = load_json(work / "inventory.json")

    if not all([adr, cin, sto, inv]):
        missing = [n for n, d in [("adrenaline", adr), ("cinematic", cin), ("story", sto), ("inventory", inv)] if not d]
        print(f"[ERR] Falta(n): {missing}")
        print(f"  Correr antes: analyze_intensity + score_adrenaline + score_cinematic + score_story")
        sys.exit(1)

    # --- Conteos ---
    # Adrenaline: contar picos UNIQUE clip-second que pasen umbral 30
    adr_segs = adr.get("top_segments", [])
    n_adr_picos = sum(1 for s in adr_segs if s["score"] >= 30)

    # Cinematic: clips únicos en top que pasen score 45
    cin_segs = cin.get("top_segments", [])
    cin_top_clips = {s["clip"] for s in cin_segs if s["score"] >= 45}
    n_cin_top = len(cin_top_clips)

    # Story: clips narrativos con score >= 40
    sto_clips = sto.get("top_clips", [])
    n_sto_top = sum(1 for c in sto_clips if c["score"] >= 40)

    # Lugares únicos
    places = set()
    for entry in geocode.values():
        place = (entry or {}).get("place")
        if place and place not in ("?", ""):
            places.add(place)
    n_places = len(places)

    # Multi-dim gems
    adr_top10 = {s["clip"] for s in adr_segs[:30]}  # ~top-10 unique clips
    cin_top10 = {s["clip"] for s in cin_segs[:30]}
    sto_top10 = {c["clip"] for c in sto_clips[:10]}
    multi_dim = sum(1 for clip in (adr_top10 | cin_top10 | sto_top10)
                    if sum([clip in adr_top10, clip in cin_top10, clip in sto_top10]) >= 2)

    # Climax presente?
    has_climax_data = adr.get("top_segments") and len(adr.get("top_segments", [])) > 0
    # Auto-climax sugerido (top adr) — siempre que haya adr_segs
    climax_bonus_s = 90 if has_climax_data and n_adr_picos > 5 else 0

    # Material raw total disponible (no podemos exceder lo grabado)
    raw_total_s = inv.get("total_duration_s", 0)

    # --- Fórmula ---
    components = {
        "base":           10 * 60,
        "adrenaline":     n_adr_picos * 18,
        "cinematic":      n_cin_top * 30,
        "story":          n_sto_top * 45,
        "places":         n_places * 90,
        "multi_dim":      multi_dim * 30,
        "climax_bonus":   climax_bonus_s,
    }
    recommended_s = sum(components.values())
    # Cap min 8, max 40 min, y nunca exceder raw disponible × 0.4
    recommended_s = max(8 * 60, recommended_s)
    recommended_s = min(40 * 60, recommended_s)
    if raw_total_s > 0:
        # No tiene sentido recomendar más del 50% del raw (selectividad mínima)
        max_from_raw = raw_total_s * 0.5
        recommended_s = min(recommended_s, max_from_raw)

    # --- Reporte ---
    rec_min = recommended_s / 60
    print(f"Proyecto: {pd.name}")
    print(f"")
    print(f"=== Densidad de contenido ===")
    print(f"  Picos adrenaline:    {n_adr_picos}  (segundos con score ≥30)")
    print(f"  Clips cinematic top: {n_cin_top}  (paisajes/composición fuerte)")
    print(f"  Clips narrativos:    {n_sto_top}  (story score ≥40)")
    print(f"  Lugares únicos:      {n_places}  (geocode distinct)")
    print(f"  Multi-dim gems:      {multi_dim}  (top en ≥2 dimensiones)")
    print(f"  Climax detectado:    {'sí' if climax_bonus_s else 'no/débil'}")
    print(f"  Raw disponible:      {fmt_min(raw_total_s)} ({raw_total_s/60:.1f} min)")
    print(f"")
    if args.verbose:
        print(f"=== Desglose contribución ===")
        for k, v in components.items():
            print(f"  {k:>14}: +{fmt_min(v)} ({v/60:.1f} min)")
        print(f"  {'TOTAL raw':>14}: +{fmt_min(sum(components.values()))}")
        print(f"  {'cap min':>14}: 8:00 min")
        print(f"  {'cap max':>14}: 40:00 min")
        print(f"  {'cap raw×0.5':>14}: {fmt_min(raw_total_s * 0.5)}")
        print(f"")

    print(f"=== Recomendación ===")
    print(f"  Duración sugerida: **{fmt_min(recommended_s)} ({rec_min:.1f} min)**")
    print(f"")

    # Comparación vs OBJETIVO 22-30
    obj_min, obj_max = 22, 30
    if rec_min < 12:
        verdict = f"⚠️  CONTENIDO POBRE — viaje sin riqueza editorial. Recomiendo no forzar duración. "\
                  f"Considerá: combinarlo con otro viaje, hacer Short en lugar de vlog, o ampliar análisis."
    elif rec_min < obj_min:
        verdict = f"📉 Por debajo del OBJETIVO ({obj_min}-{obj_max} min). El contenido sugiere {rec_min:.0f} min "\
                  f"— podés extender forzado pero tendrías que rellenar."
    elif obj_min <= rec_min <= obj_max:
        verdict = f"✅ Dentro del rango OBJETIVO ({obj_min}-{obj_max} min). Contenido y target alineados."
    elif rec_min <= obj_max + 5:
        verdict = f"📈 Ligeramente sobre OBJETIVO ({obj_min}-{obj_max} min). Contenido rico — vale la pena largo, "\
                  f"o cortar selectivo a {obj_max} min."
    else:
        verdict = f"⚠️  CONTENIDO MUY RICO — sugiere {rec_min:.0f} min vs OBJETIVO {obj_max}. "\
                  f"Considerá: serie 2 capítulos en lugar de un single largo (ver OBJETIVO § 4.3)."
    print(f"  vs OBJETIVO (22-30 min): {verdict}")
    print(f"")

    # Comparison con timeline actual si existe
    tl_files = sorted(work.glob("timeline_v3*.json"))
    tl_files = [p for p in tl_files if not any(suf in p.name for suf in ("_snapped", "_proposed", "_auto", "_BACKUP", "_overlaid"))]
    if tl_files:
        tl = load_json(tl_files[0])
        if tl:
            cur_dur = sum((c["out"] - c["in"]) / c.get("speed", 1.0) for c in tl["clips"])
            cur_min = cur_dur / 60
            delta = cur_min - rec_min
            print(f"=== Vs timeline actual ===")
            print(f"  Timeline actual ({tl_files[0].name}): {fmt_min(cur_dur)} ({cur_min:.1f} min)")
            if abs(delta) <= 2:
                print(f"  ✅ Alineado con recomendación (±2 min)")
            elif delta < 0:
                print(f"  ⚠️  Timeline está {abs(delta):.0f} min CORTO. Considerá agregar clips top-score.")
                print(f"      Ver: scripts/propose_timeline_extension.py {pd} --target={rec_min:.0f}")
            else:
                print(f"  ⚠️  Timeline está {delta:.0f} min LARGO vs contenido óptimo. Hay relleno.")
                print(f"      Considerá: revisar EDITORIAL_REVIEW.md para weak clips a recortar.")

    if args.write:
        # Escribir a status.yaml.notes
        status_path = pd / "status.yaml"
        if status_path.exists():
            import yaml
            d = yaml.safe_load(status_path.read_text(encoding='utf-8'))
            notes = d.get("notes") or ""
            tag_line = f"- Duración recomendada por content density: {fmt_min(recommended_s)} ({rec_min:.1f} min) — picos_adr={n_adr_picos}, lugares={n_places}, multi_dim={multi_dim}"
            if "Duración recomendada" not in notes:
                d["notes"] = (notes.rstrip() + f"\n  {tag_line}\n") if notes else f"  {tag_line}\n"
                status_path.write_text(yaml.dump(d, allow_unicode=True, sort_keys=False), encoding='utf-8')
                print(f"\n  Anotado en {status_path}")


if __name__ == "__main__":
    main()
