"""Genera galeria de frames candidatos para que el usuario escoja imagen de thumbnail.
Sampleo de los clips mas visualmente potentes con rotacion correcta.
Output: contact_sheet_thumbs.jpg + carpeta thumb_candidates/ con archivos individuales."""
import os, sys, io, json, subprocess
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import cv2, numpy as np

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"

orient = json.loads((PROJ/"work"/"orientation_final.json").read_text(encoding='utf-8'))
inv    = json.loads((PROJ/"work"/"inventory.json").read_text(encoding='utf-8'))
dur_of = {c["name"]: c["duration_s"] for c in inv["clips"]}

# Clips top por potencial visual (scenic, action, accion, llegadas)
# Sampleo varios frames por clip espaciados uniformemente
CANDIDATES = [
    # vistas escenicas / paisajes
    ("GX012994.MP4", 8),   # vista mar/montana ⭐
    ("GX012987.MP4", 10),  # pueblitos puriscal ⭐
    ("GX012988.MP4", 12),  # offroad cordillera
    ("GX012996.MP4", 14),  # candelarita - largo
    # accion off-road
    ("GX012986.MP4", 8),   # san gabriel
    ("GX012997.MP4", 12),  # candelarita largo
    ("GX013016.MP4", 14),  # naranjito largo dia 1 atardecer
    # caida y drama
    ("GX022997.MP4", 6),   # caida
    # bajada y costa
    ("GX013009.MP4", 12),  # parrita largo
    ("GX013012.MP4", 10),  # parrita 2do pase
    ("GX013014.MP4", 10),  # quepos
    ("GX013019.MP4", 12),  # naranjito dia 2
    ("GX013020.MP4", 12),  # naranjito dia 2 largo
    ("GX033020.MP4", 8),   # san lorenzo (despues 4:20!)
]

# Workdir y output
work = PROJ / "work" / "thumb_gallery"
work.mkdir(exist_ok=True)
out_dir = PROJ / "output" / "thumb_candidates"
out_dir.mkdir(exist_ok=True)

def extract(src, t_sec, out_path, scale_w=480):
    rot180 = orient.get(src, {}).get("final_flip", False)
    vf = f"scale={scale_w}:-2"
    if rot180:
        vf = "transpose=2,transpose=2," + vf
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
           "-noautorotate", "-ss", str(t_sec),
           "-i", str(PROJ/"raw"/src),
           "-vframes", "1", "-vf", vf, str(out_path)]
    subprocess.run(cmd, capture_output=True)

# Sample frames
samples = []  # (src, t_sec, jpg_path)
for src, n_frames in CANDIDATES:
    dur = dur_of.get(src, 60)
    # GX033020: usuario excluyo 0-260s
    if src == "GX033020.MP4":
        ts_start, ts_end = 270, dur - 5
    else:
        ts_start, ts_end = 5, max(10, dur - 5)
    if ts_end <= ts_start: continue
    times = np.linspace(ts_start, ts_end, n_frames).tolist()
    for t in times:
        t = round(t, 1)
        base = src.replace(".MP4","")
        # Para nombre legible
        m, s = divmod(int(t), 60)
        out_path = out_dir / f"{base}_{m:02d}m{s:02d}s.jpg"
        if not out_path.exists():
            extract(src, t, out_path, scale_w=480)
        samples.append((src, t, out_path))

print(f"Frames extraidos: {len(samples)}")

# Build contact sheet
COLS = 8
ROWS = (len(samples) + COLS - 1) // COLS
TW, TH = 320, 180
PAD = 6
LABEL_H = 36
CELL_W = TW + PAD*2
CELL_H = TH + LABEL_H + PAD*2
sheet = np.full((ROWS*CELL_H, COLS*CELL_W, 3), 25, dtype=np.uint8)

for idx, (src, t, jpg_path) in enumerate(samples):
    r, c = divmod(idx, COLS)
    x = c*CELL_W; y = r*CELL_H
    img = cv2.imread(str(jpg_path))
    if img is None:
        img = np.zeros((TH, TW, 3), dtype=np.uint8)
    else:
        img = cv2.resize(img, (TW, TH))
    cv2.rectangle(sheet, (x, y), (x+CELL_W-1, y+CELL_H-1), (60,60,60), 1)
    sheet[y+PAD:y+PAD+TH, x+PAD:x+PAD+TW] = img
    # Label
    base = src.replace(".MP4","")
    m, s = divmod(int(t), 60)
    label = f"{base}  {m:02d}:{s:02d}"
    cv2.putText(sheet, label, (x+PAD+4, y+TH+PAD+22), cv2.FONT_HERSHEY_SIMPLEX,
                0.55, (255,255,255), 1, cv2.LINE_AA)

out_sheet = PROJ / "work" / "contact_sheet_thumbs.jpg"
cv2.imwrite(str(out_sheet), sheet, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
print(f"Contact sheet: {out_sheet}  ({sheet.shape[1]}x{sheet.shape[0]})")
print(f"Carpeta de candidatos individuales: {out_dir}")
