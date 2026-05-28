"""Auto-genera segments.ts y segmentos pre-extraídos para Poás Remotion.

Sin anotación manual del usuario. Estrategia:
- Cronológico estricto (creation_time)
- Capítulos por bins de tiempo + cambios de geocode
- Pull-quotes auto-curados desde transcripts (longitud + palabras emocionales)
- Lower-thirds si hay nombres detectados
- Tomar TODOS los clips significativos (>3s), trim a 25-40s c/u si son largos
"""
import json, os, sys, io, subprocess, re
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
POAS_DIR = PROJ / "projects" / "poas_2022-02-20"
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
LUT_RAW = PROJ / "reference" / "luts" / "yecoCR_Orange_and_teal.cube"

# Copy LUT to POAS public/data
REMOTION_DIR = PROJ / "projects" / "poas_v2_remotion"
REMOTION_DIR.mkdir(exist_ok=True)
(REMOTION_DIR / "public" / "clips").mkdir(parents=True, exist_ok=True)
(REMOTION_DIR / "public" / "data").mkdir(parents=True, exist_ok=True)
(REMOTION_DIR / "src" / "components").mkdir(parents=True, exist_ok=True)

LUT_REL_DST = REMOTION_DIR / "public" / "data" / "lut.cube"
import shutil

# === PATH BOILERPLATE (self-contained project) ===
from pathlib import Path as _Path
HERE = _Path(__file__).resolve().parent          # projects/<viaje>/scripts/
PROJECT_DIR = HERE.parent                        # projects/<viaje>/
WORK = PROJECT_DIR / "work"
WORK.mkdir(parents=True, exist_ok=True)
# =================================================


if not LUT_REL_DST.exists():
    shutil.copy2(LUT_RAW, LUT_REL_DST)
LUT_FOR_FFMPEG = "projects/poas_v2_remotion/public/data/lut.cube"  # relative from cwd

# Load analysis outputs (must exist before running this script)
inv = json.loads((WORK / "inventory.json").read_text(encoding='utf-8'))
rot = json.loads((WORK / "rotation.json").read_text(encoding='utf-8'))

geocode = {}
geo_path = WORK / "geocode.json"
if geo_path.exists():
    geocode = json.loads(geo_path.read_text(encoding='utf-8'))

transcripts = {}
for tp in (WORK / "transcripts").glob("GX01*.json"):
    base = tp.stem  # GX011758
    # Only include POAS-relevant clip numbers (1758-1840 approx)
    try:
        num = int(base[2:])
        if 11700 < num < 11900:
            transcripts[base] = json.loads(tp.read_text(encoding='utf-8'))
    except: pass


# Filter POAS clips chronologically
poas_clips = sorted(
    [c for c in inv['clips'] if (c.get('creation_time') or '')[:10] in ('2022-02-19','2022-02-20')],
    key=lambda c: c.get('creation_time') or ''
)
print(f"POAS clips: {len(poas_clips)}")

# Compute target duration per clip
def target_dur(c):
    d = c['duration_s']
    if d < 4: return 0  # skip too short
    if d < 12: return d
    if d < 30: return d
    if d < 90: return min(d, 35)
    return 40  # cap longest clips

# Extract pull-quotes: take longest meaningful sentence from transcript
EMO_RE = re.compile(r'\b(wow|increib|mira|hermos|bonito|brutal|que loc|puta|mae|ya casi|llegamos|cuidad|carajo|verdad|por fin)\b', re.I)
def pick_pull_quote(clip_name):
    base = clip_name.replace('.MP4','')
    tr = transcripts.get(base)
    if not tr: return None
    candidates = []
    for seg in tr.get('segments', []):
        txt = seg.get('text','').strip()
        if 8 <= len(txt) <= 50 and EMO_RE.search(txt):
            candidates.append((seg.get('start',0), seg.get('end',0), txt))
    if not candidates: return None
    # pick first emotional moment
    s, e, t = candidates[0]
    # uppercase + clean
    quote = re.sub(r'[¿¡!?,.]','', t).upper().strip()
    if len(quote) > 35: quote = quote[:35]
    return {"text": quote, "start_s": s, "end_s": min(e, s+8)}

# Build segments
segments_out = []
sid = 1
total_dur = 0
for c in poas_clips:
    dur = target_dur(c)
    if dur == 0: continue
    src = c['name']
    base = src.replace('.MP4','')
    out_id = f"{sid:02d}_{base}"

    # Pre-extract with rotation + LUT (only first 40s from clip)
    in_s = 0
    out_file = REMOTION_DIR / "public" / "clips" / f"{out_id}.mp4"
    if not out_file.exists():
        src_path = POAS_DIR / "raw" / src
        if not src_path.exists():
            print(f"  [SKIP] {src} no existe"); continue
        rot_filter = "transpose=2,transpose=2," if rot.get(src, 0) == -180 else ""
        # Use relative paths
        src_rel = f"projects/poas_2022-02-20/raw/{src}"
        cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
               "-noautorotate", "-ss", str(in_s), "-t", str(dur), "-i", src_rel,
               "-vf", f"{rot_filter}scale=1920:1080,lut3d={LUT_FOR_FFMPEG}",
               "-c:v", "libx264", "-preset", "fast", "-crf", "20",
               "-c:a", "aac", "-b:a", "160k", str(out_file)]
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(PROJ))
        if not out_file.exists():
            print(f"  [FAIL] {src}: {r.stderr[-200:]}")
            continue
    pq = pick_pull_quote(src)
    seg = {"id": out_id, "duration_s": dur, "src_name": src}
    if pq: seg["pull_quote"] = pq
    segments_out.append(seg)
    total_dur += dur
    sid += 1
    if sid % 10 == 0: print(f"  ... {sid} segments, total dur {total_dur}s")

print(f"\nTotal: {len(segments_out)} segments, {total_dur}s ({total_dur/60:.1f} min)")

# Decide chapter boundaries: every ~5 min OR ~10 clips
chapters = []
cursor_s = 0
chap_titles = ["I. La Salida", "II. La Subida", "III. Hacia el Cráter", "IV. El Volcán", "V. La Cima", "VI. La Bajada", "VII. Regreso", "VIII. Pura Vida"]
chap_idx = 0
last_chap_time = 0
for seg in segments_out:
    if cursor_s - last_chap_time >= 280 and chap_idx < len(chap_titles):
        seg["chapter_title"] = chap_titles[chap_idx]
        chap_idx += 1
        last_chap_time = cursor_s
    cursor_s += seg['duration_s']
if segments_out and not segments_out[0].get("chapter_title"):
    segments_out[0]["chapter_title"] = chap_titles[0]


# Generate segments.ts content
print("\nGenerating segments.ts ...")
ts_lines = [
    "// AUTO-GENERATED por scripts/generate_poas_timeline.py",
    "// Lista cronológica de segmentos del vlog Poás",
    "",
    "export type Overlay =",
    "  | { type: 'title_card'; title: string; subtitle: string }",
    "  | { type: 'pull_quote'; text: string; start_s?: number; end_s?: number }",
    "  | { type: 'lower_third'; name: string; subtitle: string; start_s?: number; end_s?: number }",
    "  | { type: 'place_card'; name: string }",
    "  | { type: 'moment_badge'; label: string };",
    "",
    "export type Segment = {",
    "  id: string;",
    "  duration_s: number;",
    "  chapter_title?: string;",
    "  overlays?: Overlay[];",
    "};",
    "",
    "export const SEGMENTS: Segment[] = [",
]
# Inject title_card on first segment
if segments_out:
    segments_out[0].setdefault("_overlays", []).insert(0, {"type":"title_card","title":"VOLCÁN POÁS","subtitle":"ASCENSO EN MOTO"})

for s in segments_out:
    overlays = list(s.get("_overlays", []))
    if s.get("pull_quote"):
        overlays.append({"type":"pull_quote","text":s["pull_quote"]["text"],"start_s":s["pull_quote"]["start_s"],"end_s":s["pull_quote"]["end_s"]})
    parts = [f"id: '{s['id']}'", f"duration_s: {s['duration_s']}"]
    if s.get("chapter_title"): parts.append(f"chapter_title: '{s['chapter_title']}'")
    if overlays:
        ov_str = "[" + ", ".join(json.dumps(o) for o in overlays) + "]"
        parts.append(f"overlays: {ov_str}")
    ts_lines.append(f"  {{ {', '.join(parts)} }},")
ts_lines += [
    "];",
    "",
    "export const FPS = 30;",
    "export function buildTimeline() {",
    "  let cursor = 0;",
    "  return SEGMENTS.map((s) => {",
    "    const from = cursor;",
    "    const frames = Math.round(s.duration_s * FPS);",
    "    cursor += frames;",
    "    return { ...s, from, frames, durationInFrames: frames };",
    "  });",
    "}",
    "export const TIMELINE = buildTimeline();",
    "export const TOTAL_FRAMES = TIMELINE[TIMELINE.length - 1].from + TIMELINE[TIMELINE.length - 1].durationInFrames;",
    "export const TOTAL_SECONDS = TOTAL_FRAMES / FPS;",
]
(REMOTION_DIR / "src" / "segments.ts").write_text("\n".join(ts_lines), encoding='utf-8')
print(f"  segments.ts written ({len(segments_out)} segments)")
print(f"  Total video duration: {total_dur}s = {total_dur/60:.1f} min")