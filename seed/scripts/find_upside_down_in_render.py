"""Encuentra timestamps exactos en un .mp4 renderizado donde la imagen aparece upside-down.
Usa heurística CV de brillo top vs bottom (cielo arriba esperado).

Output: lista timestamps + bbox brightness diff.

Uso:
    python find_upside_down_in_render.py <video.mp4> [n_samples=60]
"""
import os, sys, subprocess, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import cv2
import numpy as np

FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")
WORK = r"C:\Users\Usuario\Videos\video\work"

def get_duration(path):
    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    try: return float(r.stdout.strip())
    except: return 0

def main():
    if len(sys.argv) < 2:
        print("Uso: python find_upside_down_in_render.py <video.mp4> [n_samples]")
        sys.exit(1)
    path = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) >= 3 else 60

    dur = get_duration(path)
    times = np.linspace(dur*0.01, dur*0.99, n)
    print(f"Sampling {n} frames de {dur:.1f}s...")

    upside_times = []
    for t in times:
        tmp = os.path.join(WORK, "_tmp_upside.jpg")
        subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                        "-ss", str(t), "-i", path, "-vframes", "1",
                        "-vf", "scale=320:180", tmp], capture_output=True)
        if not os.path.exists(tmp): continue
        img = cv2.imread(tmp)
        if img is None: continue
        h = img.shape[0]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        top = gray[:h//3,:].mean()
        bot = gray[2*h//3:,:].mean()
        diff = bot - top  # > 0 = abajo más brillante = upside down
        if diff > 8:
            mm = int(t//60); ss = int(t%60)
            upside_times.append((t, mm, ss, top, bot, diff))
            print(f"  ⚠️  t={t:.1f}s ({mm:02d}:{ss:02d})  top={top:.0f} bot={bot:.0f} diff={diff:.0f}")
        os.remove(tmp)

    print()
    print(f"Total upside-down: {len(upside_times)}/{n}")
    if upside_times:
        print()
        print("Timestamps con problema (mm:ss):")
        for t, mm, ss, top, bot, diff in upside_times:
            print(f"  {mm:02d}:{ss:02d}  diff={diff:.0f}")

if __name__ == "__main__":
    main()
