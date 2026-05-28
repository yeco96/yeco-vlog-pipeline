"""Genera un mini-contact-sheet por cada clip (6 frames sampleados del clip).
Usa cv2 sobre los LRV (480p, rápido). Aplica rotación según rotation.json.
Output: projects/<viaje>/work/clip_sheets/<clip>.jpg
"""
import json, sys, io
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = Path(r"C:\Users\Usuario\Videos\video")
with open(ROOT/"work"/"rotation.json", encoding='utf-8') as f:
    ROT = json.load(f)
with open(ROOT/"work"/"inventory.json", encoding='utf-8') as f:
    INV = json.load(f)

DURS = {c['name']: c['duration_s'] for c in INV['clips']}

FONT = str(ROOT/"reference"/"fonts"/"Anton-Regular.ttf")
TW, TH = 320, 180  # per-thumb
GW, GH = 6, 1      # 6 frames horizontal
PAD = 8
LH = 24


def make_sheet_for_clip(lrv_path: Path, mp4_name: str, out_path: Path):
    if out_path.exists():
        return False
    cap = cv2.VideoCapture(str(lrv_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = n_frames / fps if fps > 0 else DURS.get(mp4_name, 0)
    if duration < 1:
        cap.release(); return False
    # 6 timestamps: 5%, 20%, 40%, 60%, 80%, 95%
    fractions = [0.05, 0.20, 0.40, 0.60, 0.80, 0.95]
    frames = []
    for f in fractions:
        t = duration * f
        cap.set(cv2.CAP_PROP_POS_MSEC, t*1000)
        ok, fr = cap.read()
        if not ok: continue
        # Convert BGR→RGB and apply rotation
        if ROT.get(mp4_name, 0) == -180:
            fr = cv2.rotate(fr, cv2.ROTATE_180)
        fr = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
        pil = Image.fromarray(fr).resize((TW, TH), Image.LANCZOS)
        frames.append((round(t,1), pil))
    cap.release()
    if not frames: return False

    W = GW*TW + (GW+1)*PAD
    H = TH + 2*PAD + LH
    sheet = Image.new('RGB', (W, H), 'black')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(FONT, 14)
    title_font = ImageFont.truetype(FONT, 16)

    for i, (t, img) in enumerate(frames):
        x = PAD + i*(TW + PAD); y = PAD
        sheet.paste(img, (x, y))
        # tiny timestamp badge per frame
        ts = f"{int(t//60)}:{int(t%60):02d}"
        draw.rectangle([x, y+TH-22, x+58, y+TH], fill=(0,0,0,180))
        draw.text((x+5, y+TH-20), ts, fill='yellow', font=font)

    # bottom label
    draw.rectangle([0, H-LH, W, H], fill='#1a1a1a')
    draw.text((PAD, H-LH+4), f'{mp4_name}  dur={duration:.0f}s', fill='yellow', font=title_font)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=82)
    return True


def main():
    for proj_name in ['providencia_2025-07-03', 'quepos_2025-06-22']:
        proj = ROOT / "projects" / proj_name
        raw = proj / "raw"
        out_dir = proj / "work" / "clip_sheets"
        lrvs = sorted(raw.glob("GL*.LRV"))
        print(f"\n=== {proj_name}: {len(lrvs)} LRV clips ===")
        done = 0
        for lrv in lrvs:
            mp4_name = "GX" + lrv.stem[2:] + ".MP4"
            out = out_dir / f"{mp4_name.replace('.MP4','')}.jpg"
            if make_sheet_for_clip(lrv, mp4_name, out):
                done += 1
        print(f"  generated {done} sheets in {out_dir}")

        # Also build a MASTER index — all clip sheets stacked
        sheets = sorted(out_dir.glob("*.jpg"))
        if not sheets: continue
        first = Image.open(sheets[0])
        cw, ch = first.size
        H = ch * len(sheets)
        index = Image.new('RGB', (cw, H), 'black')
        for i, sp in enumerate(sheets):
            img = Image.open(sp).convert('RGB')
            index.paste(img, (0, i*ch))
        index_path = proj / "work" / "INDEX_all_clips.jpg"
        index.save(index_path, quality=70)
        print(f"  master index: {index_path}  ({len(sheets)} clips, {cw}x{H})")


if __name__ == "__main__":
    main()
