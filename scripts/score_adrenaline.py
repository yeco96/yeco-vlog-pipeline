r"""Genérico: cruza señales (visual + audio + voz + GPS) para rankear momentos de adrenalina.

Reemplaza score_adrenaline_<viaje>.py per-project (eran 90% iguales).

Uso:
  python scripts/score_adrenaline.py projects/<viaje>
  python scripts/score_adrenaline.py projects/providencia_v3

Inputs (en <project>/work/):
  - intensity/<clip>.json      (de analyze_intensity)
  - transcripts/<clip>.json    (Whisper; prefer transcripts_v3/ si existe)
  - gpx/<clip>.gpx             (velocidad GPS)
  - inventory.json             (clips a procesar)

Output:
  <project>/work/adrenaline.json    (top 100 momentos)
  imprime reporte humano top 20

Score por segundo (0-100):
  score = 30 * z(frame_diff) + 25 * z(audio_loudness) + 25 * voice_excl_flag + 20 * z(gps_speed)
"""
import os, sys, json, io, re, argparse
from pathlib import Path
from collections import defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

EXCLAM_RE = re.compile(
    r"\b(puta|mierda|aaaa+|uy+|epa|wow|cuidado|mae|jueputa|carajo|hijueputa|"
    r"nooo+|sii+|yeee+|coño|vergaa+|brutal|verga|aaay|aay|aaaa|cuidad|hostia)\b",
    re.IGNORECASE
)


def load_intensity_clip(intensity_dir, clip_basename):
    """clip_basename = 'GX013962' o 'GL013962'."""
    for prefix in ("GL", "GX"):
        p = intensity_dir / f"{prefix}{clip_basename[2:]}.json"
        if p.exists():
            return json.loads(p.read_text(encoding='utf-8'))
    return None


def load_transcript_clip(work_dir, clip_basename):
    """Prefer transcripts_v3 (large-v3), fallback transcripts (medium)."""
    for sub in ("transcripts_v3", "transcripts"):
        p = work_dir / sub / f"{clip_basename}.json"
        if p.exists():
            return json.loads(p.read_text(encoding='utf-8'))
    return None


def load_gpx_speed_per_second(gpx_dir, clip_basename):
    """Returns {sec_int: speed_kmh}. Parse GPX trkpt times."""
    import xml.etree.ElementTree as ET
    p = gpx_dir / f"{clip_basename}.gpx"
    if not p.exists():
        return {}
    try:
        tree = ET.parse(p)
        ns = {'g': 'http://www.topografix.com/GPX/1/1'}
        trkpts = tree.findall('.//g:trkpt', ns)
        from datetime import datetime
        pts = []
        for tp in trkpts:
            lat = float(tp.get('lat'))
            lon = float(tp.get('lon'))
            t_el = tp.find('g:time', ns)
            if t_el is None:
                continue
            ts = datetime.fromisoformat(t_el.text.replace('Z', '+00:00'))
            pts.append((ts, lat, lon))
        if len(pts) < 2:
            return {}
        from math import radians, sin, cos, sqrt, atan2

        def hav(a, b):
            R = 6371.0
            lat1, lon1, lat2, lon2 = map(radians, [a[1], a[2], b[1], b[2]])
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            x = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
            return 2 * R * atan2(sqrt(x), sqrt(1 - x))

        t0 = pts[0][0]
        per_sec = defaultdict(list)
        for i in range(1, len(pts)):
            dt = (pts[i][0] - pts[i - 1][0]).total_seconds()
            if dt <= 0:
                continue
            d_km = hav(pts[i - 1], pts[i])
            kmh = d_km / dt * 3600
            if abs(float(pts[i][1])) < 0.1:
                continue
            sec = int((pts[i][0] - t0).total_seconds())
            per_sec[sec].append(kmh)
        return {s: sum(v) / len(v) for s, v in per_sec.items()}
    except Exception:
        return {}


def zscore_capped(values, cap=3.0):
    import statistics as st
    if len(values) < 2:
        return [0.0] * len(values)
    mean = st.mean(values)
    std = st.pstdev(values) or 1.0
    return [max(0, min(cap, (v - mean) / std)) / cap for v in values]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir", help="Path al proyecto (ej: projects/providencia_v3)")
    ap.add_argument("--score-min", type=float, default=25.0, help="Score mínimo")
    ap.add_argument("--top-n", type=int, default=100, help="Top N segmentos al output")
    args = ap.parse_args()

    project_dir = Path(args.project_dir).resolve()
    work_dir = project_dir / "work"
    intensity_dir = work_dir / "intensity"
    gpx_dir = work_dir / "gpx"
    inventory_path = work_dir / "inventory.json"
    out_path = work_dir / "adrenaline.json"

    if not inventory_path.exists():
        print(f"[ERR] No existe inventory: {inventory_path}")
        sys.exit(1)

    inv = json.loads(inventory_path.read_text(encoding='utf-8'))
    clips = inv['clips']
    print(f"Proyecto: {project_dir.name}")
    print(f"Clips:    {len(clips)}")

    all_segments = []
    missing = {"intensity": 0, "transcript": 0, "gpx": 0}

    for c in clips:
        clip_name = c['name']
        base = clip_name.replace('.MP4', '')

        intensity = load_intensity_clip(intensity_dir, base)
        transcript = load_transcript_clip(work_dir, base)
        gpx_speed = load_gpx_speed_per_second(gpx_dir, base)

        if not intensity:
            missing["intensity"] += 1
            continue
        if not transcript:
            missing["transcript"] += 1
        if not gpx_speed:
            missing["gpx"] += 1

        audio = dict((int(t), v) for t, v in intensity.get('audio_loudness_short_term', []))
        visual = dict((int(t), v) for t, v in intensity.get('frame_diff', []))

        excl_secs = set()
        text_by_sec = defaultdict(list)
        for seg in (transcript.get('segments', []) if transcript else []):
            s = int(seg.get('start', 0))
            e = int(seg.get('end', s + 1))
            txt = seg.get('text', '')
            for sec in range(s, e + 1):
                text_by_sec[sec].append(txt.strip())
            if EXCLAM_RE.search(txt):
                for sec in range(s, e + 1):
                    excl_secs.add(sec)

        secs = sorted(set(list(audio.keys()) + list(visual.keys()) + list(gpx_speed.keys())))
        if not secs:
            continue
        v_arr = [visual.get(s, 0) for s in secs]
        a_arr = [audio.get(s, -70) for s in secs]
        g_arr = [gpx_speed.get(s, 0) for s in secs]
        zv = zscore_capped(v_arr)
        za = zscore_capped(a_arr)
        zg = zscore_capped(g_arr)
        excl_arr = [1.0 if s in excl_secs else 0.0 for s in secs]

        for i, s in enumerate(secs):
            score = 30 * zv[i] + 25 * za[i] + 25 * excl_arr[i] + 20 * zg[i]
            if score < args.score_min:
                continue
            all_segments.append({
                "clip": clip_name,
                "start_s": s,
                "score": round(score, 1),
                "frame_diff": round(v_arr[i], 1),
                "audio_lu": round(a_arr[i], 1),
                "gps_speed_kmh": round(g_arr[i], 1),
                "voice_excl": bool(excl_arr[i]),
                "transcript_hint": " ".join(text_by_sec.get(s, []))[:120],
            })

    print(f"Faltantes: {missing}")
    all_segments.sort(key=lambda x: -x['score'])

    out = {"top_segments": all_segments[:args.top_n], "total_candidates": len(all_segments)}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"\nGuardado: {out_path}")

    print(f"\nTOP 20 momentos adrenalina:")
    print(f"{'#':<3}{'clip':<14}{'t':>5}  {'score':>6}  {'spd':>5}  {'lu':>6}  {'fd':>5}  excl  texto")
    print("-" * 120)
    for i, s in enumerate(all_segments[:20], 1):
        mmss = f"{s['start_s']//60}:{s['start_s']%60:02d}"
        excl = "*" if s['voice_excl'] else " "
        print(f"{i:<3}{s['clip']:<14}{mmss:>5}  {s['score']:>6.1f}  {s['gps_speed_kmh']:>5.0f}  "
              f"{s['audio_lu']:>6.1f}  {s['frame_diff']:>5.1f}  {excl:^4}  {s['transcript_hint']}")


if __name__ == "__main__":
    main()
