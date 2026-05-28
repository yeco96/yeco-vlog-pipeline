"""Genera spectrogram + medicion loudness para verificar calidad audio de un render.
Uso: python audio_diagnostics.py <ruta_mp4> [<out_dir>]
"""
import sys, subprocess, json, re
from pathlib import Path
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"

mp4 = Path(sys.argv[1])
out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else mp4.parent
out_dir.mkdir(exist_ok=True)

# 1. Spectrogram
spec = out_dir/f"{mp4.stem}_spectrum.png"
subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(mp4),
                "-lavfi", "showspectrumpic=s=1200x400:legend=1:mode=combined:color=intensity",
                str(spec)])
print(f"Spectrum: {spec}")

# 2. Loudnorm (just measure, no apply)
r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(mp4),
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
                    "-f", "null", "-"], capture_output=True, text=True)
m = re.search(r'\{[^}]*"input_i"[^}]*\}', r.stderr)
if m:
    data = json.loads(m.group(0))
    print(f"Loudness: I={data.get('input_i')} LUFS  TP={data.get('input_tp')} dB  LRA={data.get('input_lra')}")
    if float(data.get('input_tp', 0)) > -1.0:
        print("  WARN: True Peak alto, posible clipping")
    if abs(float(data.get('input_i', -16)) - (-16)) > 2:
        print(f"  WARN: integrated lejos de -16 LUFS (estandar YouTube)")
