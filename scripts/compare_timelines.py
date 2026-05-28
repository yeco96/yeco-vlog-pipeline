r"""Compara 2+ timelines de un mismo proyecto side-by-side.

Muestra:
  - Stats por timeline (duración, clips únicos, entries, acts, overlays, climax)
  - Set difference: clips compartidos, solo en A, solo en B, etc.
  - Para clips compartidos, diff de in/out
  - Resumen markdown

Uso:
  python scripts/compare_timelines.py projects/providencia_v3 timeline_v3.json timeline_v3_auto.json
  python scripts/compare_timelines.py projects/providencia_v3 timeline_v3.json timeline_v3_auto.json timeline_v3_proposed_25min.json
  python scripts/compare_timelines.py projects/providencia_v3 --auto   # detecta todos los timeline_v3*.json
"""
import json, sys, io, argparse
from pathlib import Path
from collections import Counter, defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def load_timeline(path):
    return json.loads(path.read_text(encoding='utf-8'))


def stats_for_timeline(tl, label):
    clips = tl.get("clips", [])
    total_dur = sum((c["out"] - c["in"]) / c.get("speed", 1.0) for c in clips)
    unique_clips = {c["src"] for c in clips}
    acts = Counter(c.get("act", "none") for c in clips)
    overlay_count = sum(
        1 for c in clips
        if any(c.get(k, "").strip() for k in ("title", "timestamp", "stats", "pull_quote"))
    )
    pull_quotes = [c.get("pull_quote", "") for c in clips if c.get("pull_quote", "").strip()]
    return {
        "label": label,
        "n_entries": len(clips),
        "n_unique": len(unique_clips),
        "duration_s": round(total_dur, 1),
        "duration_min": round(total_dur / 60, 1),
        "acts": dict(acts),
        "overlay_count": overlay_count,
        "pull_quotes_count": len(pull_quotes),
        "climax_clips": [c["src"] for c in clips if c.get("act") == "climax"],
        "music_tracks": len(tl.get("music_tracks", [])),
        "chapters": len(tl.get("chapters", [])),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("timelines", nargs="*", help="Nombres de timeline.json (relativos a work/)")
    ap.add_argument("--auto", action="store_true", help="Auto-detecta todos los timeline_v3*.json")
    args = ap.parse_args()

    pd = Path(args.project_dir).resolve()
    work = pd / "work"

    if args.auto or not args.timelines:
        paths = sorted(work.glob("timeline_v3*.json"))
    else:
        paths = [work / name for name in args.timelines]
        for p in paths:
            if not p.exists():
                print(f"[ERR] No existe {p}")
                sys.exit(1)

    if len(paths) < 2:
        print("[ERR] Necesito al menos 2 timelines para comparar")
        sys.exit(1)

    print(f"Comparando {len(paths)} timelines en {pd.name}:")
    timelines = []
    for p in paths:
        tl = load_timeline(p)
        s = stats_for_timeline(tl, p.name)
        s["clips_data"] = tl["clips"]
        s["unique_set"] = {c["src"] for c in tl["clips"]}
        timelines.append(s)
        print(f"  - {p.name}: {s['n_entries']} entries, {s['duration_min']:.1f} min")
    print()

    # === REPORTE MARKDOWN ===
    md_lines = [
        f"# Comparación de timelines — {pd.name}",
        f"",
        f"_Generado por `compare_timelines.py`. {len(paths)} timelines comparados._",
        f"",
        f"## Stats side-by-side",
        f"",
        f"| Métrica | " + " | ".join(t["label"] for t in timelines) + " |",
        f"|---|" + "---|" * len(timelines),
        f"| Duración (min) | " + " | ".join(f"{t['duration_min']:.1f}" for t in timelines) + " |",
        f"| Entries | " + " | ".join(str(t["n_entries"]) for t in timelines) + " |",
        f"| Clips únicos | " + " | ".join(str(t["n_unique"]) for t in timelines) + " |",
        f"| Overlays (entries con title/ts/stats/quote) | " + " | ".join(str(t["overlay_count"]) for t in timelines) + " |",
        f"| Pull quotes | " + " | ".join(str(t["pull_quotes_count"]) for t in timelines) + " |",
        f"| Music tracks | " + " | ".join(str(t["music_tracks"]) for t in timelines) + " |",
        f"| Chapters | " + " | ".join(str(t["chapters"]) for t in timelines) + " |",
        f"| Climax marcado | " + " | ".join(
            ("✓ " + ", ".join(t["climax_clips"]) if t["climax_clips"] else "✗") for t in timelines
        ) + " |",
        f"",
        f"## Distribución de acts",
        f"",
    ]
    all_acts = set()
    for t in timelines:
        all_acts.update(t["acts"].keys())
    md_lines.append(f"| Act | " + " | ".join(t["label"] for t in timelines) + " |")
    md_lines.append(f"|---|" + "---|" * len(timelines))
    for act in sorted(all_acts):
        row = f"| {act} | " + " | ".join(str(t["acts"].get(act, 0)) for t in timelines) + " |"
        md_lines.append(row)

    # === SET COMPARISON ===
    md_lines += [
        f"",
        f"## Set comparison de clips únicos",
        f"",
    ]
    # Pairwise: timeline 0 vs each other
    base = timelines[0]
    for other in timelines[1:]:
        common = base["unique_set"] & other["unique_set"]
        only_base = base["unique_set"] - other["unique_set"]
        only_other = other["unique_set"] - base["unique_set"]
        md_lines += [
            f"### `{base['label']}` vs `{other['label']}`",
            f"",
            f"- En **ambos**: {len(common)}",
            f"- Solo en `{base['label']}`: {len(only_base)} {sorted(only_base)[:8] if only_base else ''}",
            f"- Solo en `{other['label']}`: {len(only_other)} {sorted(only_other)[:8] if only_other else ''}",
            f"",
        ]

    # === IN/OUT DIFF PARA CLIPS COMPARTIDOS (sample) ===
    md_lines += [
        f"## Diff de in/out para clips compartidos (primeros 10)",
        f"",
        f"_Útil para ver qué tan distinta es la selección de cada timeline sobre el mismo clip._",
        f"",
    ]
    if len(timelines) >= 2:
        # Tomar clips en intersección de TODOS
        common_all = set.intersection(*[t["unique_set"] for t in timelines])
        if common_all:
            md_lines.append("| Clip | " + " | ".join(f"{t['label']} (in–out)" for t in timelines) + " |")
            md_lines.append("|---|" + "---|" * len(timelines))
            for clip in sorted(common_all)[:10]:
                cells = [f"`{clip}`"]
                for t in timelines:
                    segs = [(c["in"], c["out"]) for c in t["clips_data"] if c["src"] == clip]
                    cell = ", ".join(f"({s[0]}–{s[1]})" for s in segs)
                    cells.append(cell)
                md_lines.append("| " + " | ".join(cells) + " |")
        else:
            md_lines.append("_(No hay clips compartidos entre TODOS los timelines)_")

    # === RECOMENDACIÓN ===
    md_lines += [
        f"",
        f"## Lectura editorial",
        f"",
    ]
    # Identificar diferencias clave
    if len(timelines) >= 2:
        max_dur = max(t["duration_min"] for t in timelines)
        min_dur = min(t["duration_min"] for t in timelines)
        spread = max_dur - min_dur
        md_lines.append(f"- **Spread de duración**: {min_dur:.1f} → {max_dur:.1f} min ({spread:.1f} min de diferencia)")

        overlay_counts = [t["overlay_count"] for t in timelines]
        if max(overlay_counts) > min(overlay_counts) * 2:
            md_lines.append(f"- **Overlays muy desbalanceados**: rango {min(overlay_counts)}–{max(overlay_counts)}. Algunos timelines tienen mucha más curaduría visual.")

        with_climax = [t for t in timelines if t["climax_clips"]]
        without = [t for t in timelines if not t["climax_clips"]]
        if without:
            md_lines.append(f"- **{len(without)} timeline(s) sin climax marcado**: {[t['label'] for t in without]}. validate_pacing los señalará.")

        # Si hay clips solo en uno y no otros — interesante
        only_one = {c for c in base["unique_set"] if all(c not in t["unique_set"] for t in timelines[1:])}
        if only_one:
            md_lines.append(f"- **Clips solo en `{base['label']}`** (no en ningún otro): {len(only_one)}. Si los otros son extensiones/refinamientos, considerá por qué `{base['label']}` los incluye pero el resto no.")

    md_lines += [
        f"",
        f"## Stats raw JSON",
        f"",
        f"```json",
        json.dumps([{k: v for k, v in t.items() if k not in ("clips_data", "unique_set")} for t in timelines], indent=2, ensure_ascii=False),
        f"```",
    ]

    out_path = work / "TIMELINES_COMPARISON.md"
    out_path.write_text("\n".join(md_lines), encoding='utf-8')
    print(f"Guardado: {out_path}")


if __name__ == "__main__":
    main()
