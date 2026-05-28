"""Análisis de audio por clip:
  - Waveform PNG (visualización de amplitud)
  - LUFS / loudness measurement
  - Energy peaks
  - BPM detection (si hay música)
  - Detección de problemas (clipping, audio muy bajo, dominio de viento)

Output:
  work/audio_analysis/<clip>.json     ← métricas
  work/audio_analysis/<clip>_wave.png ← waveform visual

Requiere: pip install librosa matplotlib
"""
import os, sys, json, subprocess, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import numpy as np

try:
    import librosa
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
except ImportError:
    print("[ERR] Faltan dependencias. Instalar: pip install librosa matplotlib")
    sys.exit(1)

import argparse
from pathlib import Path
_ap = argparse.ArgumentParser()
_ap.add_argument("project_dir", help="Path al proyecto (projects/<viaje>)")
_args = _ap.parse_args()
PROJECT_DIR = Path(_args.project_dir).resolve()
RAW_DIR = str(PROJECT_DIR / "raw")
WORK_DIR = str(PROJECT_DIR / "work")
OUT_DIR = os.path.join(WORK_DIR, "audio_analysis")
os.makedirs(OUT_DIR, exist_ok=True)

FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"

def extract_audio(video_path, tmp_wav):
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", video_path, "-ac", "1", "-ar", "22050", tmp_wav],
                   capture_output=True)

def measure_loudness(video_path):
    """Mide LUFS integrated usando ffmpeg loudnorm."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", video_path,
                        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"],
                       capture_output=True, text=True)
    # ffmpeg imprime JSON en stderr
    import re
    m = re.search(r'\{[^{}]+"input_i"[^{}]+\}', r.stderr)
    if m:
        try: return json.loads(m.group(0))
        except: return None
    return None

def analyze(video_path):
    tmp_wav = os.path.join(WORK_DIR, "_tmp_audio_anlz.wav")
    extract_audio(video_path, tmp_wav)
    if not os.path.exists(tmp_wav): return None

    y, sr = librosa.load(tmp_wav, sr=22050)
    duration = len(y) / sr

    # RMS energy
    rms = librosa.feature.rms(y=y, frame_length=4096, hop_length=2048)[0]
    rms_avg = float(rms.mean())
    rms_peak = float(rms.max())

    # Spectral centroid (brightness)
    centroid = librosa.feature.spectral_centroid(y=y, sr=sr).mean()

    # Onset detection
    onsets = librosa.onset.onset_detect(y=y, sr=sr, units='time')

    # BPM
    try:
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        bpm = float(tempo)
    except: bpm = None

    # Loudness LUFS
    loudness = measure_loudness(video_path)
    lufs = float(loudness.get("input_i", 0)) if loudness else None

    # Flags
    flags = []
    if rms_peak >= 0.95: flags.append("CLIPPING_RISK")
    if rms_avg < 0.01: flags.append("VERY_QUIET")
    if rms_avg > 0.3: flags.append("LOUD")
    if lufs is not None:
        if lufs < -30: flags.append("VERY_QUIET_LUFS")
        if lufs > -10: flags.append("TOO_LOUD_LUFS")
    # Wind detection: high low-freq energy + low onset activity
    spec = np.abs(librosa.stft(y))
    low_freq = spec[:int(len(spec)*0.1)].mean()
    high_freq = spec[int(len(spec)*0.3):].mean()
    if low_freq > high_freq * 2 and len(onsets) < duration*0.1:
        flags.append("WIND_DOMINANT")

    metrics = {
        "duration_s": round(duration, 1),
        "rms_avg": round(rms_avg, 4),
        "rms_peak": round(rms_peak, 4),
        "lufs_integrated": round(lufs, 1) if lufs is not None else None,
        "spectral_centroid_hz": round(float(centroid), 1),
        "onset_count": len(onsets),
        "onsets_per_sec": round(len(onsets)/duration, 2),
        "bpm_detected": round(bpm, 1) if bpm else None,
        "flags": flags,
    }

    # Waveform PNG
    base = os.path.basename(video_path).replace('.MP4','').replace('.mp4','')
    png_path = os.path.join(OUT_DIR, f"{base}_wave.png")
    fig, ax = plt.subplots(figsize=(12, 2.5), dpi=80)
    times = np.arange(len(y)) / sr
    ax.plot(times, y, linewidth=0.4, color='#1a4d5c')
    ax.fill_between(times, y, color='#d97706', alpha=0.3)
    ax.set_xlim(0, duration)
    ax.set_ylim(-1, 1)
    ax.set_title(f"{base}  ·  RMS={rms_avg:.3f}  LUFS={lufs:.1f}  {'  '.join(flags)}",
                 fontsize=9, color='white')
    ax.set_facecolor('#1a1a1a')
    fig.patch.set_facecolor('#1a1a1a')
    ax.tick_params(colors='#888')
    plt.tight_layout()
    plt.savefig(png_path, facecolor='#1a1a1a')
    plt.close()

    if os.path.exists(tmp_wav): os.remove(tmp_wav)
    return metrics

def main():
    videos = sorted(f for f in os.listdir(RAW_DIR) if f.lower().endswith('.mp4'))
    print(f"Analizando audio de {len(videos)} clips...")
    results = {}
    for i, name in enumerate(videos, 1):
        path = os.path.join(RAW_DIR, name)
        print(f"[{i}/{len(videos)}] {name}", end="  ")
        try:
            m = analyze(path)
            results[name] = m
            flags = ",".join(m["flags"]) if m["flags"] else "OK"
            print(f"lufs={m['lufs_integrated']} rms={m['rms_avg']:.3f}  [{flags}]")
        except Exception as e:
            print(f"ERROR: {e}")
            results[name] = {"error": str(e)}

    out_json = os.path.join(OUT_DIR, "_summary.json")
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n✓ Análisis en: {OUT_DIR}")
    flagged = [n for n,m in results.items() if isinstance(m, dict) and m.get("flags")]
    print(f"  Clips con flags: {len(flagged)}")
    for n in flagged:
        print(f"    {n}: {results[n]['flags']}")

if __name__ == "__main__":
    main()
