r"""Propone una extensión del timeline actual sumando clips top-score que no
están en el cut, hasta alcanzar duración target. NO sobrescribe el timeline
original — genera `timeline_v3_proposed_<target>min.json` como propuesta.

Estrategia:
  1. Lee timeline actual + 3 scores (adr/cin/sto)
  2. Identifica clips top NOT en timeline
  3. Para cada candidato, infiere segmento (in/out) basado en pico de score
  4. Inserta cronológicamente en timeline (por orden de nombre/creation_time)
  5. Marca cada clip nuevo con flag `_proposed: true` para que el humano
     vea cuáles son propuestos
  6. Escribe `timeline_v3_proposed_<target>min.json`

Uso:
  python scripts/propose_timeline_extension.py projects/<viaje> --target=25
"""
import json, sys, io, argparse, re
from pathlib import Path
from collections import defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def load_json(p):
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding='utf-8'))


def detect_timeline(work):
    for p in sorted(work.glob("timeline_v3*.json")):
        if "_snapped" in p.name or "_shorts" in p.name or "_BACKUP" in p.name or "_proposed" in p.name:
            continue
        return p
    return None


def best_segment_for_clip(clip_name, adr_segs, cin_segs, sto_clips, inv_clips):
    """Para un clip, decide el segmento (in/out) más representativo basado en pico
    de score. Devuelve (in_s, out_s, peak_score, peak_kind)."""
    # Buscar picos en adrenaline y cinematic (ambos tienen start_s por segundo)
    picks = []
    for seg in adr_segs:
        if seg["clip"] == clip_name:
            picks.append(("ADR", seg["start_s"], seg["score"]))
    for seg in cin_segs:
        if seg["clip"] == clip_name:
            picks.append(("CIN", seg["start_s"], seg["score"]))

    duration = next((c.get("duration_s", 60) for c in inv_clips if c["name"] == clip_name), 60)

    if picks:
        # Usar el pico más alto
        picks.sort(key=lambda p: -p[2])
        kind, t_peak, peak_score = picks[0]
        # Crear ventana de 25-35s alrededor del pico
        in_s = max(0, t_peak - 8)
        out_s = min(duration, t_peak + 22)
        # Si la ventana es muy corta, expandir
        if out_s - in_s < 20:
            out_s = min(duration, in_s + 25)
        return (round(in_s, 1), round(out_s, 1), peak_score, kind)
    else:
        # Story-only clip: usar segmento del medio
        if duration <= 30:
            return (0, duration, 0, "STO")
        mid = duration / 2
        return (max(0, mid - 15), min(duration, mid + 15), 0, "STO")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--target", type=float, default=25.0, help="Duración target en minutos (default 25)")
    ap.add_argument("--max-add", type=int, default=20, help="Máximo clips a agregar")
    args = ap.parse_args()

    pd = Path(args.project_dir).resolve()
    work = pd / "work"

    tl_path = detect_timeline(work)
    if not tl_path:
        print(f"[ERR] No encontré timeline_v3*.json en {work}")
        sys.exit(1)
    timeline = load_json(tl_path)

    adr = load_json(work / "adrenaline.json")
    cin = load_json(work / "cinematic.json")
    sto = load_json(work / "story.json")
    inv = load_json(work / "inventory.json")

    if not (adr and cin and sto and inv):
        print(f"[ERR] Faltan inputs. adr={bool(adr)} cin={bool(cin)} sto={bool(sto)} inv={bool(inv)}")
        sys.exit(1)

    current_dur = sum((c["out"] - c["in"]) / c.get("speed", 1.0) for c in timeline["clips"])
    target_dur = args.target * 60
    need_dur = target_dur - current_dur

    print(f"Timeline actual: {tl_path.name}")
    print(f"Duración actual: {current_dur:.0f}s ({current_dur/60:.1f} min)")
    print(f"Target:          {target_dur:.0f}s ({args.target:.0f} min)")
    print(f"Necesitamos:     +{need_dur:.0f}s ({need_dur/60:.1f} min más)")
    if need_dur <= 0:
        print("Timeline ya alcanza o supera target. Nada que agregar.")
        sys.exit(0)

    tl_clips_set = {c["src"] for c in timeline["clips"]}

    # Construir lista de candidatos: clips NOT en timeline, ordenados por agregación de scores
    adr_top = adr["top_segments"]
    cin_top = cin["top_segments"]
    sto_top = sto["top_clips"]

    candidate_scores = defaultdict(lambda: {"adr": 0, "cin": 0, "sto": 0, "dims": set()})
    for s in adr_top[:50]:
        candidate_scores[s["clip"]]["adr"] = max(candidate_scores[s["clip"]]["adr"], s["score"])
        candidate_scores[s["clip"]]["dims"].add("ADR")
    for s in cin_top[:50]:
        candidate_scores[s["clip"]]["cin"] = max(candidate_scores[s["clip"]]["cin"], s["score"])
        candidate_scores[s["clip"]]["dims"].add("CIN")
    for s in sto_top[:30]:
        candidate_scores[s["clip"]]["sto"] = s["score"]
        candidate_scores[s["clip"]]["dims"].add("STO")

    # Filtrar solo los que NO están en timeline
    candidates = []
    for clip, scores in candidate_scores.items():
        if clip in tl_clips_set:
            continue
        # Score agregado: bonus por multi-dim
        agg = scores["adr"] + scores["cin"] + scores["sto"]
        if len(scores["dims"]) >= 2:
            agg *= 1.5  # bonus multi-dim
        candidates.append((clip, agg, scores["dims"], scores))
    candidates.sort(key=lambda x: -x[1])

    # Agregar candidatos hasta alcanzar target o max-add
    added = []
    added_dur = 0
    for clip, agg, dims, scores in candidates:
        if len(added) >= args.max_add:
            break
        in_s, out_s, peak_score, peak_kind = best_segment_for_clip(
            clip, adr_top, cin_top, sto_top, inv["clips"]
        )
        seg_dur = out_s - in_s
        if added_dur + seg_dur > need_dur * 1.1:  # 10% slack
            continue
        added.append({
            "src": clip,
            "in": in_s,
            "out": out_s,
            "rotate180": False,  # default — humano debe ajustar
            "speed": 1.0,
            "act": "proposed_extension",
            "_proposed": True,
            "_proposed_dims": sorted(dims),
            "_proposed_agg_score": round(agg, 1),
            "_proposed_peak_kind": peak_kind,
            "note": f"PROPOSED: {' + '.join(sorted(dims))} | agg={agg:.0f} | peak={peak_kind}={peak_score:.0f}",
        })
        added_dur += seg_dur

    # Insertar cronológicamente al timeline existente
    new_clips = list(timeline["clips"])
    for proposal in added:
        new_clips.append(proposal)
    # Ordenar por nombre de clip (cronológico GoPro)
    new_clips.sort(key=lambda c: c["src"])

    timeline["clips"] = new_clips
    timeline["_proposed_extension"] = {
        "added_count": len(added),
        "added_duration_s": round(added_dur, 1),
        "original_duration_s": round(current_dur, 1),
        "new_total_s": round(current_dur + added_dur, 1),
        "target_min": args.target,
        "human_review_required": True,
        "notes": "Clips con _proposed: true necesitan revisión humana de in/out, rotación, act, music, narrative fit",
    }

    out_path = work / f"timeline_v3_proposed_{int(args.target)}min.json"
    out_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding='utf-8')

    # Generar reporte markdown
    md_lines = [
        f"# Propuesta de extensión a {args.target:.0f} min — {pd.name}",
        f"",
        f"_Generado por `propose_timeline_extension.py`. **Requiere revisión humana.**_",
        f"",
        f"## Resumen",
        f"",
        f"- Duración actual: {current_dur:.0f}s ({current_dur/60:.1f} min) — {len(timeline['clips']) - len(added)} clips",
        f"- Propuesta: +{added_dur:.0f}s ({added_dur/60:.1f} min) en {len(added)} clips nuevos",
        f"- Total propuesto: **{(current_dur + added_dur)/60:.1f} min** (target {args.target:.0f})",
        f"",
        f"## Clips propuestos (en orden cronológico GoPro)",
        f"",
        f"| Clip | in | out | dur | Dims | Agg | Peak | Razón |",
        f"|---|---|---|---|---|---|---|---|",
    ]
    for p in sorted(added, key=lambda x: x["src"]):
        dur = p["out"] - p["in"]
        md_lines.append(f"| `{p['src']}` | {p['in']} | {p['out']} | {dur:.0f}s | "
                        f"{' + '.join(p['_proposed_dims'])} | {p['_proposed_agg_score']:.0f} | "
                        f"{p['_proposed_peak_kind']} | propuesto |")
    md_lines += [
        f"",
        f"## Revisión humana requerida",
        f"",
        f"Para cada clip propuesto, validar:",
        f"1. **in/out** — los rangos se infirieron del pico de score ±8s pre / ±22s post. Ajustar manualmente.",
        f"2. **rotate180** — default `false`. Verificar con `orientation_cv.json` o visual.",
        f"3. **act/chapter** — todos marcados `proposed_extension`. Asignar a chapter correcto.",
        f"4. **narrative fit** — el orden cronológico es default; reorder si la narrativa lo pide.",
        f"5. **overlays** — clips propuestos no tienen title/timestamp/stats/pull_quote. Agregar si aporta.",
        f"6. **music_schedule** — al cambiar duración total, los volume changes de música pueden necesitar ajuste.",
        f"",
        f"## Rendering",
        f"",
        f"```bash",
        f"# Preview rápido (proxies)",
        f"python scripts/render_v3.py {out_path.relative_to(pd.parent.parent)} --proxy",
        f"",
        f"# Full",
        f"python scripts/render_v3.py {out_path.relative_to(pd.parent.parent)} --target=youtube",
        f"```",
        f"",
        f"## Validation",
        f"",
        f"```bash",
        f"python scripts/validate_pacing.py {out_path.relative_to(pd.parent.parent)}",
        f"```",
    ]
    md_path = work / f"timeline_v3_proposed_{int(args.target)}min.md"
    md_path.write_text("\n".join(md_lines), encoding='utf-8')

    print(f"\n=== Resultado ===")
    print(f"Clips agregados: {len(added)}")
    print(f"Duración agregada: {added_dur:.0f}s ({added_dur/60:.1f} min)")
    print(f"Total nuevo: {(current_dur + added_dur)/60:.1f} min")
    print(f"\nGuardado timeline: {out_path}")
    print(f"Guardado reporte:  {md_path}")
    print("\n⚠️  Requiere revisión humana antes de renderizar.")


if __name__ == "__main__":
    main()
