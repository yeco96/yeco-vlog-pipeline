"""Selecciona 16 candidatos top de la galeria + arma contact sheet legible para inspeccion rapida."""
import os, sys, io, json, subprocess
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import cv2, numpy as np

PROJ = Path(r"C:\Users\Usuario\Videos\video")

# Manual picks de momentos epicos potenciales (basados en el script analysis y geocoding)
BEST_OF = [
    # PAISAJES / VISTAS
    ("GX012994.MP4",  10),  # vista mar/montaña - frase "todo se ve montaña"
    ("GX012987.MP4",  30),  # pueblos puriscal scenic
    ("GX012988.MP4",  90),  # offroad denso
    # ACCION OFFROAD
    ("GX012988.MP4", 200),
    ("GX012988.MP4", 350),
    ("GX012996.MP4", 200),  # candelarita
    ("GX012996.MP4", 450),
    ("GX012997.MP4", 300),
    # CAIDA / DRAMA
    ("GX022997.MP4",  75),  # momento caida
    ("GX022997.MP4", 100),
    # DESCENSO / PACIFICO
    ("GX013009.MP4", 300),
    ("GX013009.MP4", 600),
    ("GX013012.MP4", 250),
    # QUEPOS / PLAYA
    ("GX013014.MP4",  60),
    ("GX013014.MP4", 200),
    ("GX013014.MP4", 350),
]

orient = json.loads((PROJ/"work"/"orientation_final.json").read_text(encoding='utf-8'))
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"

work = PROJ / "work" / "thumb_bestof"
work.mkdir(exist_ok=True)

def extract(src, t, out_path):
    rot180 = orient.get(src, {}).get("final_flip", False)
    vf = "scale=640:360"
    if rot180:
        vf = "transpose=2,transpose=2," + vf
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-noautorotate", "-ss", str(t),
                    "-i", str(PROJ/"raw"/src),
                    "-vframes", "1", "-vf", vf, str(out_path)], capture_output=True)

# Extract
samples = []
for src, t in BEST_OF:
    base = src.replace(".MP4","")
    m, s = divmod(int(t), 60)
    p = work / f"{base}_{m:02d}m{s:02d}s.jpg"
    extract(src, t, p)
    samples.append((src, t, p))

# Contact sheet 4 cols x 4 rows
COLS = 4
ROWS = 4
TW, TH = 640, 360
PAD = 12
LABEL_H = 48
CELL_W = TW + PAD*2
CELL_H = TH + LABEL_H + PAD*2
sheet = np.full((ROWS*CELL_H, COLS*CELL_W, 3), 20, dtype=np.uint8)

for idx, (src, t, p) in enumerate(samples):
    r, c = divmod(idx, COLS)
    x = c*CELL_W; y = r*CELL_H
    img = cv2.imread(str(p))
    if img is None: img = np.zeros((TH, TW, 3), dtype=np.uint8)
    cv2.rectangle(sheet, (x+2, y+2), (x+CELL_W-3, y+CELL_H-3), (80,80,80), 2)
    sheet[y+PAD:y+PAD+TH, x+PAD:x+PAD+TW] = img
    # Label clip + tiempo
    base = src.replace(".MP4","")
    m, s = divmod(int(t), 60)
    cv2.putText(sheet, f"{base}  @  {m:02d}:{s:02d}",
                (x+PAD+10, y+TH+PAD+32),
                cv2.FONT_HERSHEY_SIMPLEX, 0.85, (255,255,255), 2, cv2.LINE_AA)
    # Numero arriba izq
    cv2.putText(sheet, f"#{idx+1}",
                (x+PAD+10, y+PAD+35),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0,213,255), 2, cv2.LINE_AA)

out = PROJ / "work" / "contact_sheet_bestof.jpg"
cv2.imwrite(str(out), sheet, [int(cv2.IMWRITE_JPEG_QUALITY), 90])
print(f"Best-of contact sheet: {out}")
print(f"  16 candidatos, {sheet.shape[1]}x{sheet.shape[0]}")
