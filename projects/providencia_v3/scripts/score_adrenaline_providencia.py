"""Cruza señales (visual + audio + voz + GPS speed) para rankear momentos de adrenalina.

Inputs:
- work/intensity_providencia/<clip>.json           (audio_loudness + frame_diff)
- work/transcripts/<clip>.json                     (Whisper segments)
- work/gps_track.json (o gpx/*.gpx)                (velocidad GPS por clip)
- work/inventory.json                              (clips a procesar, dates)

Output:
- work/adrenaline_providencia.json                 (top 50 momentos)
- imprime reporte humano

Estrategia score por segundo (0-100):
  score = 30 * z(frame_diff) + 25 * z(audio_loudness) + 25 * voice_excl_flag + 20 * z(gps_speed)

Donde z() es z-score capeado [0, 3].
voice_excl_flag = 1 si en ese segundo Whisper detectó palabra de exclamación.
"""
import os, sys, json, io, re
from pathlib import Path
from collections import defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# === PATH BOILERPLATE (self-contained project) ===
from pathlib import Path as _Path
HERE = _Path(__file__).resolve().parent          # projects/<viaje>/scripts/
PROJECT_DIR = HERE.parent                        # projects/<viaje>/
WORK = PROJECT_DIR / "work"
WORK.mkdir(parents=True, exist_ok=True)
# =================================================


ROOT = Path(r"C:\Users\Usuario\Videos\video")
INTENSITY_DIR = WORK / "intensity_providencia"
TRANSCRIPTS_DIR = WORK / "transcripts"
TRANSCRIPTS_V3 = WORK / "transcripts_v3"
GPX_DIR = WORK / "gpx"
INV = WORK / "inventory.json"
OUT = WORK / "adrenaline_providencia.json"

# Palabras de exclamación / adrenalina (ES informal CR)
EXCLAM_RE = re.compile(r"\b(puta|mierda|aaaa+|uy+|epa|wow|cuidado|mae|jueputa|carajo|hijueputa|nooo+|sii+|yeee+|coño|vergaa+|brutal|verga|aaay|aay|aaaa|cuidad|hostia)\b", re.IGNORECASE)


def load_intensity_clip(clip_basename):
    """clip_basename = 'GX013962' or 'GL013962'; returns dict or None."""
    for prefix in ("GL", "GX"):
        p = INTENSITY_DIR / f"{prefix}{clip_basename[2:]}.json"
        if p.exists():
            with open(p, encoding="utf-8") as f:
                return json.load(f)
    return None


def load_transcript_clip(clip_basename):
    """Prefer v3, fallback to medium."""
    for d in [TRANSCRIPTS_V3, TRANSCRIPTS_DIR]:
        p = d / f"{clip_basename}.json"
        if p.exists():
            with open(p, encoding="utf-8") as f:
                return json.load(f)
    return None


def load_gpx_speed_per_second(clip_basename):
    """Returns {sec_int: speed_kmh}. Parse GPX trkpt times if available."""
    import xml.etree.ElementTree as ET
    p = GPX_DIR / f"{clip_basename}.gpx"
    if not p.exists():
        return {}
    try:
        tree = ET.parse(p)
        ns = {'g': 'http://www.topografix.com/GPX/1/1'}
        trkpts = tree.findall('.//g:trkpt', ns)
        # gpx has timestamps; compute relative seconds from first point
        from datetime import datetime
        pts = []
        for tp in trkpts:
            lat = float(tp.get('lat')); lon = float(tp.get('lon'))
            t_el = tp.find('g:time', ns)
            if t_el is None: continue
            ts = datetime.fromisoformat(t_el.text.replace('Z', '+00:00'))
            pts.append((ts, lat, lon))
        if len(pts) < 2: return {}
        from math import radians, sin, cos, sqrt, atan2
        def hav(a, b):
            R = 6371.0
            lat1, lon1, lat2, lon2 = map(radians, [a[1], a[2], b[1], b[2]])
            dlat = lat2 - lat1; dlon = lon2 - lon1
            x = sin(dlat/2)**2 + cos(lat1)*cos(lat2)*sin(dlon/2)**2
            return 2 * R * atan2(sqrt(x), sqrt(1-x))  # km
        t0 = pts[0][0]
        per_sec = defaultdict(list)
        for i in range(1, len(pts)):
            dt = (pts[i][0] - pts[i-1][0]).total_seconds()
            if dt <= 0: continue
            d_km = hav(pts[i-1], pts[i])
            kmh = d_km / dt * 3600
            if abs(float(pts[i][1])) < 0.1: continue  # skip 0,0 fixes
            sec = int((pts[i][0] - t0).total_seconds())
            per_sec[sec].append(kmh)
        return {s: sum(v)/len(v) for s, v in per_sec.items()}
    except Exception:
        return {}


def zscore_capped(values, cap=3.0):
    import statistics as st

    if len(values) < 2: return [0.0]*len(values)
    mean = st.mean(values); std = st.pstdev(values) or 1.0
    return [max(0, min(cap, (v - mean)/std)) / cap for v in values]


def main():
    with open(INV, encoding='utf-8') as f:
        inv = json.load(f)
    providencia = [c for c in inv['clips'] if (c.get('creation_time') or '')[:10] in ('2025-07-03', '2025-07-04')]
    print(f"Clips Providencia: {len(providencia)}")

    all_segments = []  # list of dicts {clip, start_s, end_s, score, components, transcript}
    missing_intensity = 0
    missing_transcript = 0
    missing_gpx = 0

    for c in providencia:
        clip_name = c['name']
        base = clip_name.replace('.MP4', '')  # GX013962
        intensity = load_intensity_clip(base)
        transcript = load_transcript_clip(base)
        gpx_speed = load_gpx_speed_per_second(base)

        if not intensity:
            missing_intensity += 1; continue
        if not transcript: missing_transcript += 1
        if not gpx_speed: missing_gpx += 1

        # Series alineadas por segundo
        audio = dict((int(t), v) for t, v in intensity.get('audio_loudness_short_term', []))
        visual = dict((int(t), v) for t, v in intensity.get('frame_diff', []))
        # transcript segments → flag por segundo
        excl_secs = set()
        text_by_sec = defaultdict(list)
        for seg in transcript.get('segments', []) if transcript else []:
            s = int(seg.get('start', 0)); e = int(seg.get('end', s+1))
            txt = seg.get('text', '')
            for sec in range(s, e+1):
                text_by_sec[sec].append(txt.strip())
            if EXCLAM_RE.search(txt):
                for sec in range(s, e+1):
                    excl_secs.add(sec)

        # Series para normalizar
        secs = sorted(set(list(audio.keys()) + list(visual.keys()) + list(gpx_speed.keys())))
        if not secs: continue
        v_arr = [visual.get(s, 0) for s in secs]
        a_arr = [audio.get(s, -70) for s in secs]
        g_arr = [gpx_speed.get(s, 0) for s in secs]
        zv = zscore_capped(v_arr)
        za = zscore_capped(a_arr)
        zg = zscore_capped(g_arr)
        excl_arr = [1.0 if s in excl_secs else 0.0 for s in secs]

        for i, s in enumerate(secs):
            score = 30*zv[i] + 25*za[i] + 25*excl_arr[i] + 20*zg[i]
            if score < 25: continue  # filtro mínimo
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

    print(f"Faltantes: intensity={missing_intensity} transcript={missing_transcript} gpx={missing_gpx}")
    all_segments.sort(key=lambda x: -x['score'])

    out = {"top_segments": all_segments[:100], "total_candidates": len(all_segments)}
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"\nGuardado: {OUT}")
    print(f"\nTOP 20 momentos adrenalina:")
    print(f"{'#':<3}{'clip':<14}{'t':>5}  {'score':>6}  {'spd':>5}  {'lu':>6}  {'fd':>5}  excl  texto")
    print("-"*120)
    for i, s in enumerate(all_segments[:20], 1):
        mmss = f"{s['start_s']//60}:{s['start_s']%60:02d}"
        excl = "*" if s['voice_excl'] else " "
        print(f"{i:<3}{s['clip']:<14}{mmss:>5}  {s['score']:>6.1f}  {s['gps_speed_kmh']:>5.0f}  {s['audio_lu']:>6.1f}  {s['frame_diff']:>5.1f}  {excl:^4}  {s['transcript_hint']}")


if __name__ == "__main__":
    main()