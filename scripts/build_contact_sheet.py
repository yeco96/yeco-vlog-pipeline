"""Genera contact sheet con todos los thumbnails para validar orientacion.
Cada thumb: si CV dice upside-down, ya se muestra rotado 180 (asi se ve como va a quedar).

Uso:
  python scripts/build_contact_sheet.py projects/<viaje>
"""
import os, sys, json, io, argparse
from pathlib import Path
import cv2, numpy as np
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", help="Path al proyecto (projects/<viaje>)")
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()
FRAMES_DIR = str(PROJECT_DIR / "work" / "orient_frames")
RAW_DIR    = str(PROJECT_DIR / "raw")

# Cargar resultados CV (recomputar votos a partir de los samples ya extraidos)
def detect_from_frame(img):
    h = img.shape[0]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    top = gray[:h//3,:].mean()
    bot = gray[2*h//3:,:].mean()
    return (bot - top) > 5

videos = sorted(f for f in os.listdir(RAW_DIR) if f.lower().endswith('.mp4'))
items = []
for name in videos:
    base = name.replace('.MP4','').replace('.mp4','')
    # usar el frame t1 (mitad de la duracion)
    paths = [os.path.join(FRAMES_DIR, f"{base}_t{i}.jpg") for i in (0,1,2)]
    votes = 0
    main = None
    for p in paths:
        if not os.path.exists(p): continue
        img = cv2.imread(p)
        if img is None: continue
        if main is None: main = img
        if detect_from_frame(img): votes += 1
    is_up = votes >= 2
    items.append((name, main, is_up, votes))

# Construir grilla 9 cols x 7 filas (=63 celdas)
COLS = 9
ROWS = (len(items) + COLS - 1) // COLS
TW, TH = 320, 180
PAD = 4
LABEL_H = 28
CELL_W = TW + PAD*2
CELL_H = TH + LABEL_H + PAD*2
sheet = np.full((ROWS*CELL_H, COLS*CELL_W, 3), 30, dtype=np.uint8)

for idx, (name, img, is_up, votes) in enumerate(items):
    r, c = divmod(idx, COLS)
    x = c*CELL_W; y = r*CELL_H
    if img is None:
        img = np.zeros((TH, TW, 3), dtype=np.uint8)
    else:
        # Mostrar como se VERIA tras corregir (si is_up, rotamos 180 para verlo "derecho")
        if is_up:
            img = cv2.rotate(img, cv2.ROTATE_180)
        img = cv2.resize(img, (TW, TH))
    # Marco coloreado segun prediccion
    color = (0,180,255) if is_up else (0,255,0)  # naranja/verde
    cv2.rectangle(sheet, (x, y), (x+CELL_W-1, y+CELL_H-1), color, 2)
    sheet[y+PAD:y+PAD+TH, x+PAD:x+PAD+TW] = img
    # Label
    label = f"{name.replace('.MP4','')}  {'FLIP' if is_up else 'OK'}  {votes}/3"
    cv2.putText(sheet, label, (x+PAD+4, y+TH+PAD+20), cv2.FONT_HERSHEY_SIMPLEX,
                0.5, color, 1, cv2.LINE_AA)

out = str(PROJECT_DIR / "work" / "contact_sheet_orientation.jpg")
cv2.imwrite(out, sheet, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
print(f"Contact sheet: {out}  ({sheet.shape[1]}x{sheet.shape[0]})")
print(f"{len(items)} clips | {sum(1 for _,_,u,_ in items if u)} predichos como FLIP, {sum(1 for _,_,u,_ in items if not u)} OK")
