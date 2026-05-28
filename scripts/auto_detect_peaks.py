"""Auto-detecta momentos PEAK en cada clip combinando:
  1. Motion: optical flow magnitude por segundo
  2. Audio: RMS energy + onset detection por segundo

Donde ambos coinciden en alto = momento interesante (acción, caída, exclamación).

Output: work/peak_moments.json
  {
    "<clip>.MP4": [
      {"t": 21.5, "motion_score": 9.2, "audio_score": 8.7, "combined": 8.9, "type": "action+voice"},
      ...
    ]
  }

Requiere: pip install opencv-python librosa numpy
"""
import os, sys, json, subprocess, io, tempfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import cv2
import numpy as np

try:
    import librosa
except ImportError:
    print("[ERR] Falta librosa. Instalar: pip install librosa")
    sys.exit(1)

import argparse
from pathlib import Path
_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", help="Path al proyecto (projects/<viaje>)")
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()
RAW_DIR = str(PROJECT_DIR / "raw")
WORK_DIR = str(PROJECT_DIR / "work")
OUT = os.path.join(WORK_DIR, "peak_moments.json")

FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")

orient_path = os.path.join(WORK_DIR, "orientation_final.json")
orient = {}
if os.path.exists(orient_path):
    with open(orient_path, encoding='utf-8') as f:
        orient = json.load(f)

def analyze_motion(video_path, rot180, sample_rate_s=1.0):
    """Devuelve lista de motion magnitudes por segundo."""
    # Usar ffmpeg para downscale + opencv para optical flow
    tmp = os.path.join(WORK_DIR, "_tmp_lowres.mp4")
    vf = "scale=320:180,fps=2"  # 2 fps para análisis rápido
    if rot180:
        vf = "transpose=2,transpose=2," + vf
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-noautorotate", "-i", video_path, "-vf", vf,
                    "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "30", tmp],
                   capture_output=True)

    cap = cv2.VideoCapture(tmp)
    fps = cap.get(cv2.CAP_PROP_FPS) or 2.0
    motion_per_second = {}
    prev = None
    frame_idx = 0
    while True:
        ret, frame = cap.read()
        if not ret: break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        if prev is not None:
            flow = cv2.calcOpticalFlowFarneback(prev, gray, None, 0.5, 2, 15, 2, 5, 1.2, 0)
            mag = np.sqrt(flow[...,0]**2 + flow[...,1]**2).mean()
        else:
            mag = 0
        t_sec = int(frame_idx / fps)
        motion_per_second.setdefault(t_sec, []).append(mag)
        prev = gray
        frame_idx += 1
    cap.release()
    if os.path.exists(tmp): os.remove(tmp)

    return {t: float(np.mean(vals)) for t, vals in motion_per_second.items()}

def analyze_audio(video_path):
    """Devuelve dict {sec: energy_rms} y dict {sec: onset_score}."""
    # Extraer audio mono 16k
    tmp_wav = os.path.join(WORK_DIR, "_tmp_audio.wav")
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", video_path, "-ac", "1", "-ar", "16000", tmp_wav],
                   capture_output=True)
    if not os.path.exists(tmp_wav): return {}, {}
    y, sr = librosa.load(tmp_wav, sr=16000)
    # RMS energy
    rms = librosa.feature.rms(y=y, frame_length=4096, hop_length=2048)[0]
    times_rms = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=2048)
    energy = {}
    for t, e in zip(times_rms, rms):
        sec = int(t)
        energy.setdefault(sec, []).append(float(e))
    energy = {k: float(np.mean(v)) for k,v in energy.items()}
    # Onset (transients)
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    times_on = librosa.frames_to_time(np.arange(len(onset_env)), sr=sr)
    onsets = {}
    for t, o in zip(times_on, onset_env):
        sec = int(t)
        onsets.setdefault(sec, []).append(float(o))
    onsets = {k: float(np.max(v)) for k,v in onsets.items()}
    if os.path.exists(tmp_wav): os.remove(tmp_wav)
    return energy, onsets

def normalize(d):
    """Normaliza valores a 0-10."""
    if not d: return d
    vals = np.array(list(d.values()))
    vmax = vals.max() if vals.max() > 0 else 1
    vmin = vals.min()
    return {k: float(10.0 * (v - vmin) / (vmax - vmin + 1e-9)) for k, v in d.items()}

def main():
    videos = sorted(f for f in os.listdir(RAW_DIR) if f.lower().endswith('.mp4'))
    result = {}
    for i, name in enumerate(videos, 1):
        path = os.path.join(RAW_DIR, name)
        rot180 = orient.get(name, {}).get("final_flip", False)
        print(f"[{i}/{len(videos)}] {name} ...")
        try:
            motion = analyze_motion(path, rot180)
            energy, onsets = analyze_audio(path)
            motion_n = normalize(motion)
            energy_n = normalize(energy)
            onsets_n = normalize(onsets)
            # Combinar por segundo
            all_secs = set(motion_n) | set(energy_n) | set(onsets_n)
            peaks = []
            for sec in sorted(all_secs):
                m = motion_n.get(sec, 0)
                e = energy_n.get(sec, 0)
                o = onsets_n.get(sec, 0)
                audio_score = max(e, o)
                combined = (m + audio_score) / 2
                if combined >= 6.5:  # threshold
                    type_tag = []
                    if m >= 6.5: type_tag.append("motion")
                    if e >= 6.5: type_tag.append("voice")
                    if o >= 7.5: type_tag.append("event")
                    peaks.append({"t": sec, "motion": round(m,1),
                                  "audio_energy": round(e,1), "audio_onset": round(o,1),
                                  "combined": round(combined,1),
                                  "type": "+".join(type_tag) or "other"})
            # Solo top 10 por clip (evita ruido)
            peaks = sorted(peaks, key=lambda x: -x["combined"])[:10]
            peaks = sorted(peaks, key=lambda x: x["t"])
            result[name] = peaks
            print(f"  -> {len(peaks)} peaks identificados")
        except Exception as e:
            print(f"  ERROR: {e}")
            result[name] = []

    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n✓ Peaks guardados en: {OUT}")
    total_peaks = sum(len(v) for v in result.values())
    print(f"  Total: {total_peaks} momentos identificados")

if __name__ == "__main__":
    main()
