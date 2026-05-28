"""Color mood mosaic: 1 columna por clip (cronológico) mostrando 3 colores dominantes.
Sirve para visualizar a primer vistazo el arco visual del viaje (mañana/tarde/lluvioso/etc).
Uso: ejecutar después de build_per_clip_sheets.py — necesita clip_sheets/.
"""
import sys, json
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) < 2:
    print("Uso: color_mood_mosaic.py <project_folder>"); sys.exit(1)
proj = Path(sys.argv[1])
sheets = sorted((proj/'work/clip_sheets').glob('*.jpg'))
if not sheets: print("no hay clip_sheets/"); sys.exit(1)
FONT = str(Path(__file__).resolve().parents[2]/'reference/fonts/Anton-Regular.ttf')

def dominant_colors(img_path, k=3):
    img = cv2.imread(str(img_path))
    if img is None: return None
    img = cv2.cvtColor(cv2.resize(img,(80,45)), cv2.COLOR_BGR2RGB)
    px = img.reshape(-1, 3).astype(np.float32)
    _, lbl, ctr = cv2.kmeans(px, k, None,
        (cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0), 5, cv2.KMEANS_RANDOM_CENTERS)
    order = np.argsort(-np.bincount(lbl.flatten(), minlength=k))
    return [tuple(int(c) for c in ctr[i]) for i in order]

n = len(sheets); CW, CH, PAD = 20, 200, 1
W = n*(CW+PAD)+PAD; H = CH + 30
mosaic = Image.new('RGB', (W, H), 'black')
draw = ImageDraw.Draw(mosaic)
font = ImageFont.truetype(FONT, 12)
for i, sp in enumerate(sheets):
    cols = dominant_colors(sp, k=3)
    if not cols: continue
    x = PAD + i*(CW+PAD)
    bh = CH // 3
    for j, c in enumerate(cols):
        draw.rectangle([x, j*bh, x+CW, (j+1)*bh], fill=c)
    draw.text((x+2, CH+2), sp.stem[-4:], fill='white', font=font)
out = proj/'work/color_mood_mosaic.jpg'
mosaic.save(out, quality=88)
print(f'{proj.name}: {n} clips -> {out}')
