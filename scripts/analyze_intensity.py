r"""Genérico: analiza intensidad por segundo de cada clip de un proyecto.

Reemplaza analyze_intensity_<viaje>.py per-project (eran 90% iguales).

Uso:
  python scripts/analyze_intensity.py projects/<viaje>
  python scripts/analyze_intensity.py projects/providencia_v3
  python scripts/analyze_intensity.py projects/quepos_2025-06-22

Para cada clip de <project>/raw/ (prefiere LRV 480p si existe, sino MP4):
  - Audio RMS short-term loudness (vía ffmpeg ebur128)
  - Frame difference por segundo (vía cv2 sobre 1 frame/seg, downsample 320x180)

Output:
  <project>/work/intensity/<clip>.json   (1 por clip, cacheado)
  <project>/work/intensity_master.json   (índice global)

Tiempo: ~30s por clip × 50 = ~25 min CPU para un proyecto típico.
"""
import os, sys, json, subprocess, io, time, argparse
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import cv2
import numpy as np

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
FFPROBE = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffprobe.exe"


def audio_rms_via_ebur128(media_path):
    """ebur128 short-term loudness, returns list of (t_s, loudness_lu)."""
    cmd = [
        FFMPEG, "-hide_banner", "-nostats", "-i", str(media_path),
        "-af", "ebur128=metadata=1:framelog=quiet,ametadata=print:key=lavfi.r128.S",
        "-f", "null", "-"
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
    out = []
    pts_t = None
    for line in r.stderr.splitlines() + r.stdout.splitlines():
        line = line.strip()
        if line.startswith("[") and "]" in line:
            line = line.split("]", 1)[1].strip()
        if line.startswith("frame:") and "pts_time:" in line:
            try:
                pts_t = float(line.split("pts_time:")[1].split()[0])
            except Exception:
                pass
        elif line.startswith("lavfi.r128.S=") and pts_t is not None:
            try:
                val = float(line.split("=")[1])
                out.append((pts_t, val))
            except Exception:
                pass
            pts_t = None
    return out


def frame_diff_per_second(video_path, sample_every_s=1.0):
    """Read 1 frame per N seconds, compute mean abs diff vs previous frame (320x180)."""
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
        if not ok:
            break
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
    r = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "a", "-show_entries",
                        "stream=codec_type", "-of", "csv=p=0", str(media_path)],
                       capture_output=True, text=True)
    has_audio = "audio" in r.stdout

    audio_data = []
    if has_audio:
        audio_data = audio_rms_via_ebur128(media_path)
    else:
        # LRV puede no tener audio — fallback al MP4 hermano (GL013962.LRV -> GX013962.MP4)
        if media_path.suffix == ".LRV":
            mp4_name = "GX" + media_path.stem[2:] + ".MP4"
            mp4 = media_path.parent / mp4_name
            if mp4.exists():
                audio_data = audio_rms_via_ebur128(mp4)

    visual_data = frame_diff_per_second(media_path, sample_every_s=1.0)

    result = {
        "media": media_path.name,
        "audio_loudness_short_term": audio_data,
        "frame_diff": visual_data,
        "elapsed_s": round(time.time() - t0, 1),
    }
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir", help="Path al directorio del proyecto (ej: projects/providencia_v3)")
    ap.add_argument("--force", action="store_true", help="Reprocesar aunque exista cache")
    args = ap.parse_args()

    project_dir = Path(args.project_dir).resolve()
    if not project_dir.exists():
        print(f"[ERR] No existe: {project_dir}")
        sys.exit(1)

    raw_dir = project_dir / "raw"
    work_dir = project_dir / "work"
    out_dir = work_dir / "intensity"
    master_path = work_dir / "intensity_master.json"
    out_dir.mkdir(parents=True, exist_ok=True)

    lrv_files = sorted(raw_dir.glob("GL*.LRV"))
    if lrv_files:
        media_files = lrv_files
        print(f"Procesando {len(lrv_files)} LRV (480p, rápido)")
    else:
        media_files = sorted(raw_dir.glob("GX*.MP4")) + sorted(raw_dir.glob("GH*.MP4"))
        print(f"No hay LRV — procesando {len(media_files)} MP4 (más lento)")

    if not media_files:
        print(f"[ERR] No hay clips en {raw_dir}")
        sys.exit(2)

    master = []
    for i, mp in enumerate(media_files, 1):
        out_path = out_dir / f"{mp.stem}.json"
        if out_path.exists() and not args.force:
            with open(out_path, encoding='utf-8') as f:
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

    master_path.write_text(json.dumps({"clips": master}, ensure_ascii=False, indent=2),
                          encoding='utf-8')
    print(f"\nMaster: {master_path}")


if __name__ == "__main__":
    main()
