r"""Score cinematográfico por clip-segundo: paisaje, luz, composición, profundidad.

Distinto a adrenaline (que prioriza acción/voz/movimiento), cinematic mide
calidad visual estática: dynamic range, color, complejidad de composición,
ratio cielo/suelo, altitud GPS (vistas de montaña).

Inputs (en <project>/work/):
  - intensity/<clip>.json     (visual_metrics: brightness, contrast, saturation,
                               edge_density, sky_ratio — de analyze_intensity.py)
  - gpx/<clip>.gpx            (elevación GPS para mountain views)
  - inventory.json            (clips a procesar)

Output:
  <project>/work/cinematic.json   (top N segmentos cinematográficos)

Score (0-100) por segundo:
  35 * contrast_z      (dynamic range visual)
  20 * sky_ratio_z     (paisaje wide)
  20 * elevation_z     (>1000m = altura, vistas)
  15 * saturation_z    (colores ricos sin clipping)
  10 * (1 - edge_density_norm)  (composiciones limpias > chaos)

Uso:
  python scripts/score_cinematic.py projects/<viaje>
"""
import os, sys, json, io, argparse
from pathlib import Path
from collections import defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def zscore_capped(values, cap=3.0):
    import statistics as st
    if len(values) < 2:
        return [0.0] * len(values)
    mean = st.mean(values)
    std = st.pstdev(values) or 1.0
    return [max(0, min(cap, (v - mean) / std)) / cap for v in values]


def load_intensity_clip(intensity_dir, clip_basename):
    for prefix in ("GL", "GX", "GH"):
        p = intensity_dir / f"{prefix}{clip_basename[2:]}.json"
        if p.exists():
            return json.loads(p.read_text(encoding='utf-8'))
    return None


def load_gpx_elevation_per_second(gpx_dir, clip_basename):
    """Returns {sec_int: elevation_m}."""
    import xml.etree.ElementTree as ET
    p = gpx_dir / f"{clip_basename}.gpx"
    if not p.exists():
        return {}
    try:
        tree = ET.parse(p)
        ns = {'g': 'http://www.topografix.com/GPX/1/1'}
        trkpts = tree.findall('.//g:trkpt', ns)
        from datetime import datetime
        out = defaultdict(list)
        t0 = None
        for tp in trkpts:
            t_el = tp.find('g:time', ns)
            e_el = tp.find('g:ele', ns)
            if t_el is None or e_el is None:
                continue
            ts = datetime.fromisoformat(t_el.text.replace('Z', '+00:00'))
            ele = float(e_el.text)
            if t0 is None:
                t0 = ts
            sec = int((ts - t0).total_seconds())
            out[sec].append(ele)
        return {s: sum(v) / len(v) for s, v in out.items()}
    except Exception:
        return {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir", help="Path al proyecto")
    ap.add_argument("--score-min", type=float, default=40.0)
    ap.add_argument("--top-n", type=int, default=100)
    args = ap.parse_args()

    project_dir = Path(args.project_dir).resolve()
    work_dir = project_dir / "work"
    intensity_dir = work_dir / "intensity"
    gpx_dir = work_dir / "gpx"
    inventory_path = work_dir / "inventory.json"
    out_path = work_dir / "cinematic.json"

    if not inventory_path.exists():
        print(f"[ERR] No existe inventory: {inventory_path}")
        sys.exit(1)

    inv = json.loads(inventory_path.read_text(encoding='utf-8'))
    print(f"Proyecto: {project_dir.name}  |  Clips: {len(inv['clips'])}")

    all_segments = []
    missing = {"intensity": 0, "visual_metrics": 0, "elevation": 0}

    for c in inv['clips']:
        clip_name = c['name']
        base = clip_name.replace('.MP4', '').replace('.mp4', '')
        intensity = load_intensity_clip(intensity_dir, base)
        if not intensity:
            missing["intensity"] += 1
            continue
        visuals = intensity.get("visual_metrics", [])
        if not visuals:
            missing["visual_metrics"] += 1
            continue
        elevation = load_gpx_elevation_per_second(gpx_dir, base)
        if not elevation:
            missing["elevation"] += 1

        # Extract per-second metrics
        secs = [int(v[0]) for v in visuals]
        brightness = [v[1] for v in visuals]
        contrast = [v[2] for v in visuals]
        saturation = [v[3] for v in visuals]
        edge_density = [v[4] for v in visuals]
        sky_ratio = [v[5] for v in visuals]
        elev = [elevation.get(s, 0) for s in secs]

        z_contrast = zscore_capped(contrast)
        z_sat = zscore_capped(saturation)
        z_sky = zscore_capped(sky_ratio)
        z_elev = zscore_capped(elev)
        # edge_density normalized 0-255 -> 0-1, queremos BAJO (composición limpia)
        edge_norm = [min(1.0, e / 80.0) for e in edge_density]

        for i, s in enumerate(secs):
            # Filtro: brightness razonable (no negro absoluto, no quemado)
            if brightness[i] < 30 or brightness[i] > 230:
                continue
            score = (35 * z_contrast[i]
                     + 20 * z_sky[i]
                     + 20 * z_elev[i]
                     + 15 * z_sat[i]
                     + 10 * (1 - edge_norm[i]))
            if score < args.score_min:
                continue
            all_segments.append({
                "clip": clip_name,
                "start_s": s,
                "score": round(score, 1),
                "brightness": brightness[i],
                "contrast": contrast[i],
                "saturation": saturation[i],
                "edge_density": edge_density[i],
                "sky_ratio": sky_ratio[i],
                "elevation_m": round(elev[i], 1) if elev[i] else None,
            })

    print(f"Faltantes: {missing}")
    all_segments.sort(key=lambda x: -x['score'])

    out = {"top_segments": all_segments[:args.top_n], "total_candidates": len(all_segments)}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"\nGuardado JSON: {out_path}")

    # Markdown report legible
    md_path = work_dir / "cinematic_score_top.md"
    lines = [
        f"# Top momentos cinematográficos — {project_dir.name}",
        f"",
        f"_Generado por `score_cinematic.py`. {len(all_segments)} candidatos detectados._",
        f"",
        f"**Métricas**: contrast (dynamic range), sky_ratio (paisaje wide), elevation (altitud GPS), saturation (color), edge_density (menor = composición limpia)",
        f"",
        f"## Top 30",
        f"",
        f"| # | Clip | t | Score | brightness | contrast | sat | sky_ratio | elev m | razón visible |",
        f"|---|---|---|---|---|---|---|---|---|---|",
    ]
    for i, s in enumerate(all_segments[:30], 1):
        mmss = f"{s['start_s']//60}:{s['start_s']%60:02d}"
        elev = f"{s['elevation_m']:.0f}" if s['elevation_m'] else "-"
        # razón legible: qué métrica destaca
        reasons = []
        if s['sky_ratio'] > 1.15:
            reasons.append("paisaje wide (cielo dominante)")
        if s['elevation_m'] and s['elevation_m'] > 1500:
            reasons.append(f"altura {s['elevation_m']:.0f}m")
        if s['contrast'] > 50:
            reasons.append("alto dynamic range")
        if s['saturation'] > 90:
            reasons.append("colores ricos")
        if s['edge_density'] < 15:
            reasons.append("composición limpia")
        reason = ", ".join(reasons) or "balance general"
        lines.append(f"| {i} | `{s['clip']}` | {mmss} | {s['score']} | {s['brightness']:.0f} | "
                     f"{s['contrast']:.0f} | {s['saturation']:.0f} | {s['sky_ratio']:.2f} | {elev} | {reason} |")
    md_path.write_text("\n".join(lines), encoding='utf-8')
    print(f"Guardado MD:   {md_path}")

    print(f"\nTOP 20 momentos cinematográficos:")
    print(f"{'#':<3}{'clip':<14}{'t':>5}  {'score':>6}  {'bri':>4} {'con':>4} {'sat':>4} {'sky':>5}  elev_m")
    print("-" * 80)
    for i, s in enumerate(all_segments[:20], 1):
        mmss = f"{s['start_s']//60}:{s['start_s']%60:02d}"
        elev = f"{s['elevation_m']:.0f}m" if s['elevation_m'] else "-"
        print(f"{i:<3}{s['clip']:<14}{mmss:>5}  {s['score']:>6.1f}  "
              f"{s['brightness']:>4.0f} {s['contrast']:>4.0f} {s['saturation']:>4.0f} {s['sky_ratio']:>5.2f}  {elev}")


if __name__ == "__main__":
    main()
