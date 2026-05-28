"""Analiza intensidad por segundo de cada clip de Providencia usando los LRV (480p) como proxy.

Para cada clip:
- Audio RMS por segundo (vía ffmpeg astats)
- Frame difference por segundo (vía cv2 sobre 1 frame por segundo)

Output:
- work/intensity_providencia/<clip>.json  (1 por clip)
- work/intensity_providencia_master.json  (índice global)

Tiempo esperado: ~3-5 min por clip x 54 = 3-4 hr CPU... mejor usar LRV (480p) y sample cada 2 sec frame_diff
"""
import os, sys, json, subprocess, io, time
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = Path(r"C:\Users\Usuario\Videos\video")
RAW = ROOT / "projects" / "providencia_2025-07-03" / "raw"
OUT_DIR = WORK / "intensity_providencia"
OUT_DIR.mkdir(parents=True, exist_ok=True)
MASTER = WORK / "intensity_providencia_master.json"

FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
FFPROBE = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffprobe.exe"

import cv2
import numpy as np

# === PATH BOILERPLATE (self-contained project) ===
from pathlib import Path as _Path
HERE = _Path(__file__).resolve().parent          # projects/<viaje>/scripts/
PROJECT_DIR = HERE.parent                        # projects/<viaje>/
WORK = PROJECT_DIR / "work"
WORK.mkdir(parents=True, exist_ok=True)
# =================================================




def audio_rms_per_second(media_path):
    """Use ffmpeg astats to get RMS per 1s window. Returns dict {sec: rms_db}."""
    cmd = [
        FFMPEG, "-hide_banner", "-nostats", "-i", str(media_path),
        "-af", "astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level",
        "-f", "null", "-"
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
    # astats con reset=1 produce stats por frame de audio (1024 samples a 48kHz = 21ms)
    # demasiado granular. Mejor usar volumedetect que da media global. Plan B: usar ebur128.
    return None  # not used; replaced below


def audio_rms_via_ebur128(media_path):
    """ebur128 con 1s short-term loudness. Returns list of (t_s, loudness_lu)."""
    cmd = [
        FFMPEG, "-hide_banner", "-nostats", "-i", str(media_path),
        "-af", "ebur128=metadata=1:framelog=quiet,ametadata=print:key=lavfi.r128.S",
        "-f", "null", "-"
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
    # parse: lines like "frame:N  pts:X  pts_time:T" then "lavfi.r128.S=-12.3"
    out = []
    pts_t = None
    for line in r.stderr.splitlines() + r.stdout.splitlines():
        line = line.strip()
        # strip "[Parsed_ametadata_1 @ ADDR] " prefix if present
        if line.startswith("[") and "]" in line:
            line = line.split("]", 1)[1].strip()
        if line.startswith("frame:") and "pts_time:" in line:
            try:
                pts_t = float(line.split("pts_time:")[1].split()[0])
            except: pass
        elif line.startswith("lavfi.r128.S=") and pts_t is not None:
            try:
                val = float(line.split("=")[1])
                out.append((pts_t, val))
            except: pass
            pts_t = None
    return out


def frame_diff_per_second(video_path, sample_every_s=1.0):
    """Open video with cv2, read 1 frame per N seconds, compute mean abs diff with previous."""
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = n_frames / fps if fps > 0 else 0
    out = []
    prev = None
    t = 0.0
    while t < duration:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, frame = cap.read()
        if not ok: break
        # downsample to 320x180 for speed
        small = cv2.resize(frame, (320, 180))
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        if prev is not None:
            diff = np.abs(gray.astype(np.int16) - prev.astype(np.int16)).mean()
            out.append((round(t, 2), float(diff)))
        prev = gray
        t += sample_every_s
    cap.release()
    return out


def process_clip(media_path, out_path):
    t0 = time.time()
    # LRV puede no tener audio; en ese caso usar MP4
    has_audio = False
    r = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type",
                        "-of", "csv=p=0", str(media_path)], capture_output=True, text=True)
    has_audio = "audio" in r.stdout

    audio_data = []
    if has_audio:
        audio_data = audio_rms_via_ebur128(media_path)
    else:
        # fallback: tomar audio del MP4 hermano
        mp4 = media_path.with_suffix(".MP4")
        if mp4.exists() and mp4 != media_path:
            audio_data = audio_rms_via_ebur128(mp4)
        # también probar si el archivo es .LRV y existe el .MP4 con mismo número
        if not audio_data and media_path.suffix == ".LRV":
            # GL013962.LRV -> GX013962.MP4
            mp4_name = "GX" + media_path.stem[2:] + ".MP4"
            mp4 = media_path.parent / mp4_name
            if mp4.exists():
                audio_data = audio_rms_via_ebur128(mp4)

    visual_data = frame_diff_per_second(media_path, sample_every_s=1.0)

    result = {
        "media": media_path.name,
        "audio_loudness_short_term": audio_data,  # [(t_s, LU)]
        "frame_diff": visual_data,                # [(t_s, mean_abs_diff)]
        "elapsed_s": round(time.time() - t0, 1),
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result


def main():
    # Preferimos LRV si existe (más rápido); audio lo sacamos del MP4 si LRV no lo tiene
    lrv_files = sorted(RAW.glob("GL*.LRV"))
    if not lrv_files:
        print("No LRV files found; usando MP4")
        media_files = sorted(RAW.glob("GX*.MP4"))
    else:
        media_files = lrv_files

    master = []
    for i, mp in enumerate(media_files, 1):
        out_path = OUT_DIR / f"{mp.stem}.json"
        if out_path.exists():
            with open(out_path, encoding="utf-8") as f:
                data = json.load(f)
            print(f"[{i:2}/{len(media_files)}] {mp.name} (cached)")
            master.append({"file": mp.name, "out": str(out_path), "elapsed_s": data.get("elapsed_s")})
            continue
        try:
            data = process_clip(mp, out_path)
            n_audio = len(data["audio_loudness_short_term"])
            n_vis = len(data["frame_diff"])
            print(f"[{i:2}/{len(media_files)}] {mp.name}  audio={n_audio}pts visual={n_vis}pts  {data['elapsed_s']}s")
            master.append({"file": mp.name, "out": str(out_path), "elapsed_s": data["elapsed_s"]})
        except Exception as e:
            print(f"[{i:2}/{len(media_files)}] {mp.name}  ERROR: {e}")

    with open(MASTER, "w", encoding="utf-8") as f:
        json.dump({"clips": master}, f, ensure_ascii=False, indent=2)
    print(f"\nMaster: {MASTER}")


if __name__ == "__main__":
    main()