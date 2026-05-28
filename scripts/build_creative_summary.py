r"""Genera EDITORIAL_REVIEW.md cruzando los 3 scores + timeline actual.

Para un proyecto: lee adrenaline.json + cinematic.json + story.json +
timeline_v3.json, produce reporte con:

  1. Top 10 por dimensión (adrenaline, cinematic, story)
  2. Multi-dimensional gems (clips en top-10 de >=2 dimensiones)
  3. Clips en TIMELINE actual que NO están en top-30 de NINGÚN score
     (candidatos a re-evaluar — quizás llenando, no contando)
  4. Clips de TOP que NO están en timeline (candidatos a agregar)
  5. Pacing report compacto
  6. Recomendaciones de payoff/climax si no marcado

Uso:
  python scripts/build_creative_summary.py projects/<viaje>
"""
import json, sys, io, argparse
from pathlib import Path
from collections import defaultdict, Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def load_json_safe(p):
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding='utf-8'))
    except Exception:
        return None


def top_clips_from_segments(segments_data, top_n=20):
    """Agrega segmentos por clip (sum top-3 scores por clip), devuelve [(clip, agg_score)]."""
    if not segments_data:
        return []
    segs = segments_data.get("top_segments", [])
    by_clip = defaultdict(list)
    for s in segs:
        by_clip[s["clip"]].append(s["score"])
    # Score por clip = suma de top-3 momentos (premia clips con varios picos)
    agg = []
    for clip, scores in by_clip.items():
        top3 = sorted(scores, reverse=True)[:3]
        agg.append((clip, sum(top3), len(scores), max(scores)))
    agg.sort(key=lambda x: -x[1])
    return agg[:top_n]


def top_clips_from_story(story_data, top_n=20):
    """Story score es por clip directamente."""
    if not story_data:
        return []
    tops = story_data.get("top_clips", [])
    return [(c["clip"], c["score"], 1, c["score"]) for c in tops[:top_n]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    args = ap.parse_args()

    pd = Path(args.project_dir).resolve()
    work = pd / "work"

    adr = load_json_safe(work / "adrenaline.json")
    cin = load_json_safe(work / "cinematic.json")
    sto = load_json_safe(work / "story.json")
    # Auto-detect timeline_v3*.json (puede ser timeline_v3.json o timeline_v3_<viaje>.json)
    tl = None
    tl_candidates = sorted(work.glob("timeline_v3*.json"))
    # Excluir snapped y shorts
    tl_candidates = [p for p in tl_candidates
                     if "_snapped" not in p.name and "_shorts" not in p.name
                     and "_BACKUP" not in p.name]
    if tl_candidates:
        tl = load_json_safe(tl_candidates[0])
        print(f"Timeline detectado: {tl_candidates[0].name}")

    if not (adr and cin and sto and tl):
        print(f"[ERR] Falta algún input. adr={bool(adr)} cin={bool(cin)} sto={bool(sto)} tl={bool(tl)}")
        print(f"  Corre antes: analyze_intensity, score_adrenaline, score_cinematic, score_story")
        sys.exit(1)

    # Top por dimensión
    top_adr = top_clips_from_segments(adr, 30)
    top_cin = top_clips_from_segments(cin, 30)
    top_sto = top_clips_from_story(sto, 30)

    # Set top-10 por dimensión
    set_adr = {c[0] for c in top_adr[:10]}
    set_cin = {c[0] for c in top_cin[:10]}
    set_sto = {c[0] for c in top_sto[:10]}

    # Multi-dimensional gems: aparecen en >=2 top-10
    gems = []
    all_top = set_adr | set_cin | set_sto
    for clip in all_top:
        dims = []
        if clip in set_adr: dims.append("ADR")
        if clip in set_cin: dims.append("CIN")
        if clip in set_sto: dims.append("STO")
        if len(dims) >= 2:
            gems.append((clip, dims))
    gems.sort(key=lambda x: -len(x[1]))

    # Clips en timeline
    tl_clips = {c["src"] for c in tl["clips"]}
    tl_acts = Counter(c.get("act", "none") for c in tl["clips"])

    # Top scores que NO están en timeline (gaps potenciales)
    top_all_set = {c[0] for c in top_adr[:15]} | {c[0] for c in top_cin[:15]} | {c[0] for c in top_sto[:15]}
    not_in_timeline = sorted(top_all_set - tl_clips)

    # Clips en timeline pero NO en top-30 de ninguno (candidatos a revisión)
    top_30_set = {c[0] for c in top_adr[:30]} | {c[0] for c in top_cin[:30]} | {c[0] for c in top_sto[:30]}
    weak_in_timeline = sorted(tl_clips - top_30_set)

    # Build report
    lines = [
        f"# Editorial review — {pd.name}",
        f"",
        f"_Generado por `build_creative_summary.py` cruzando 3 dimensiones de scoring + timeline actual._",
        f"",
        f"## Resumen del timeline actual",
        f"",
        f"- **Clips**: {len(tl['clips'])}",
        f"- **Duración**: {sum((c['out']-c['in'])/c.get('speed',1) for c in tl['clips']):.0f}s",
        f"- **Distribución de acts**: " + ", ".join(f"{a}={n}" for a, n in tl_acts.most_common()),
        f"- **Music tracks**: {len(tl.get('music_tracks', []))}",
        f"- **Chapters**: {len(tl.get('chapters', []))}",
        f"",
        f"## Top 10 por dimensión",
        f"",
        f"### 🏎️ Adrenaline (movimiento + voz excl + audio loud + GPS speed)",
        f"",
        f"| # | Clip | Agg score (top-3 picos) | N momentos | Max | En TL |",
        f"|---|---|---|---|---|---|",
    ]
    for i, (clip, agg, n, mx) in enumerate(top_adr[:10], 1):
        in_tl = "✅" if clip in tl_clips else "❌"
        lines.append(f"| {i} | `{clip}` | {agg:.1f} | {n} | {mx:.1f} | {in_tl} |")

    lines += [
        f"",
        f"### 🎬 Cinematic (contraste + sky_ratio + altitud + saturation + composición)",
        f"",
        f"| # | Clip | Agg score | N momentos | Max | En TL |",
        f"|---|---|---|---|---|---|",
    ]
    for i, (clip, agg, n, mx) in enumerate(top_cin[:10], 1):
        in_tl = "✅" if clip in tl_clips else "❌"
        lines.append(f"| {i} | `{clip}` | {agg:.1f} | {n} | {mx:.1f} | {in_tl} |")

    lines += [
        f"",
        f"### 📖 Story (speech sweet spot + vocab + dramatic markers + place transitions)",
        f"",
        f"| # | Clip | Score | En TL |",
        f"|---|---|---|---|",
    ]
    for i, (clip, agg, n, mx) in enumerate(top_sto[:10], 1):
        in_tl = "✅" if clip in tl_clips else "❌"
        lines.append(f"| {i} | `{clip}` | {agg:.1f} | {in_tl} |")

    lines += [
        f"",
        f"## 💎 Multi-dimensional gems (clips fuertes en >=2 dimensiones)",
        f"",
        f"Estos son los clips más versátiles — sirven para múltiples propósitos editoriales.",
        f"",
        f"| Clip | Dimensiones | En TL |",
        f"|---|---|---|",
    ]
    for clip, dims in gems[:15]:
        in_tl = "✅" if clip in tl_clips else "❌"
        lines.append(f"| `{clip}` | {' + '.join(dims)} | {in_tl} |")
    if not gems:
        lines.append("| (ninguno) | - | - |")

    lines += [
        f"",
        f"## 🔍 Hallazgos vs timeline actual",
        f"",
        f"### Clips en top-15 (de cualquier dimensión) que NO están en el timeline",
        f"",
        f"_Candidatos a evaluar para agregar / reemplazar clips débiles._",
        f"",
    ]
    if not_in_timeline:
        for clip in not_in_timeline[:15]:
            reasons = []
            if clip in {c[0] for c in top_adr[:15]}:
                reasons.append("adrenaline")
            if clip in {c[0] for c in top_cin[:15]}:
                reasons.append("cinematic")
            if clip in {c[0] for c in top_sto[:15]}:
                reasons.append("story")
            lines.append(f"- `{clip}` — fuerte en: {', '.join(reasons)}")
    else:
        lines.append("_(Todos los top-15 ya están en el timeline)_")

    lines += [
        f"",
        f"### Clips EN timeline que NO aparecen en top-30 de ninguna dimensión",
        f"",
        f"_Posibles \"relleno\" — revisar si están aportando algo (B-roll, transición) o son candidatos a recortar._",
        f"",
    ]
    if weak_in_timeline:
        for clip in weak_in_timeline:
            tl_entry = next((c for c in tl["clips"] if c["src"] == clip), {})
            act = tl_entry.get("act", "?")
            note = tl_entry.get("note", tl_entry.get("title", ""))[:60]
            lines.append(f"- `{clip}` ({act}): {note}")
    else:
        lines.append("_(Todo el timeline está en al menos un top-30 — buen filtro editorial.)_")

    lines += [
        f"",
        f"## 🎯 Recomendaciones",
        f"",
    ]

    # Recommendation 1: si hay multi-dim gems no en timeline, agregar
    gems_not_tl = [g for g in gems if g[0] not in tl_clips]
    if gems_not_tl:
        lines.append(f"1. **Agregar multi-dimensional gems al timeline**: hay {len(gems_not_tl)} clip(s) que son fuertes en 2+ dimensiones pero no están en el cut actual:")
        for clip, dims in gems_not_tl[:5]:
            lines.append(f"   - `{clip}` (fuerte en {' + '.join(dims)})")
    else:
        lines.append("1. **Multi-dimensional gems**: todos ya están en el timeline ✓")

    # Recommendation 2: revisar weak clips
    if weak_in_timeline:
        lines.append(f"")
        lines.append(f"2. **Revisar {len(weak_in_timeline)} clip(s) débil(es) en el timeline**: no aparecen en ningún top-30. Si son B-roll/transición/intro/outro están OK; si son material principal, considerar reemplazarlos por clips de top-15.")
    else:
        lines.append("")
        lines.append("2. **Calidad del timeline**: todo el timeline está en algún top-30 ✓ — buen filtro editorial humano.")

    # Recommendation 3: payoff position
    climax_clips = [c for c in tl["clips"] if c.get("act") == "climax" or c.get("is_payoff")]
    lines.append(f"")
    if climax_clips:
        lines.append(f"3. **Climax marcado**: {len(climax_clips)} clip(s) ya con `act:climax`/`is_payoff`. validate_pacing.py los valida en posición.")
    else:
        # Sugerir el clip más adrenalínico como climax (si está en timeline)
        candidates = [c for c in top_adr[:5] if c[0] in tl_clips]
        if candidates:
            lines.append(f"3. **Marcar climax explícito** — no hay clip con `act:climax` ni `is_payoff:true`. Sugerencia: marcar `{candidates[0][0]}` (top adrenaline) o el clip de mayor intensidad emocional.")
        else:
            lines.append(f"3. **Climax no marcado** y los top adrenaline no están en el timeline. Considerar agregar el top adrenaline (`{top_adr[0][0]}` si existe) y marcarlo como climax.")

    out_path = work / "EDITORIAL_REVIEW.md"
    out_path.write_text("\n".join(lines), encoding='utf-8')
    print(f"Guardado: {out_path}")
    print(f"\nPreview top de cada dimensión:")
    print(f"  ADR top 3: {[c[0] for c in top_adr[:3]]}")
    print(f"  CIN top 3: {[c[0] for c in top_cin[:3]]}")
    print(f"  STO top 3: {[c[0] for c in top_sto[:3]]}")
    print(f"  Gems multi-dim: {len(gems)}")
    print(f"  Not in timeline (top-15): {len(not_in_timeline)}")
    print(f"  Weak in timeline: {len(weak_in_timeline)}")


if __name__ == "__main__":
    main()
