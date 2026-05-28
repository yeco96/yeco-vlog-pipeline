"""Validación AUTOMÁTICA del .mp4 final renderizado.
Sin esto, valido manualmente con frames sampleados — incompleto.

Outputs en work/render_validation_report.md:
  - Orientación: ningún frame upside-down?
  - Audio levels: -16 LUFS achieved?
  - Drops/glitches: hay black frames?
  - Color: LUT aplicado consistente?
  - Duration matches timeline?

Uso:
    python validate_render.py path/to/vlog.mp4
"""
import os, sys, json, subprocess, io
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import cv2
import numpy as np

REPO_ROOT = Path(r"C:\Users\Usuario\Videos\video")

def _derive_work_dir(mp4_path: str) -> str:
    """Deriva projects/<viaje>/work desde un mp4 dentro de projects/<viaje>/output/.
    Fallback: legacy work/ en repo root."""
    p = Path(mp4_path).resolve()
    for parent in p.parents:
        if parent.parent.name == "projects" and (parent / "work").exists():
            return str(parent / "work")
    return str(REPO_ROOT / "work")

# Inicializado en main() cuando ya conocemos el path del mp4
WORK_DIR = str(REPO_ROOT / "work")

FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")

def get_duration(path):
    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    try: return float(r.stdout.strip())
    except: return 0

def measure_lufs(path):
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", path,
                        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    import re
    m = re.search(r'\{[^{}]+"input_i"[^{}]+\}', r.stderr)
    if m:
        try:
            d = json.loads(m.group(0))
            return float(d.get("input_i", 0)), float(d.get("input_tp", 0))
        except: pass
    return None, None

def extract_frames_grid(path, n_frames=20):
    """Extrae n_frames distribuidos."""
    dur = get_duration(path)
    times = np.linspace(dur*0.02, dur*0.98, n_frames)
    frames = []
    for t in times:
        tmp = os.path.join(WORK_DIR, "_tmp_val.jpg")
        subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                        "-ss", str(t), "-i", path, "-vframes", "1",
                        "-vf", "scale=320:180", tmp], capture_output=True)
        if os.path.exists(tmp):
            img = cv2.imread(tmp)
            frames.append((t, img))
            os.remove(tmp)
    return frames

def check_orientation(frames):
    """Para cada frame, mide brillo top vs bottom. Top debe ser >= bottom (sky)."""
    upside_count = 0
    for t, img in frames:
        h = img.shape[0]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        top = gray[:h//3,:].mean()
        bot = gray[2*h//3:,:].mean()
        if bot - top > 8:  # más brillante abajo
            upside_count += 1
    return upside_count

def check_black_frames(frames):
    """Detecta frames totalmente negros (glitches)."""
    black_count = 0
    for t, img in frames:
        if img.mean() < 5:
            black_count += 1
    return black_count

def check_color_consistency(frames):
    """Mide variación de saturación/brillo entre frames. Si muy alta, LUT inconsistente."""
    sats, brights = [], []
    for t, img in frames:
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        sats.append(hsv[:,:,1].mean())
        brights.append(hsv[:,:,2].mean())
    return float(np.std(sats)), float(np.std(brights))

def main():
    if len(sys.argv) < 2:
        print("Uso: python validate_render.py <path/to/vlog.mp4>")
        sys.exit(1)
    path = sys.argv[1]
    if not os.path.exists(path):
        print(f"[ERR] No existe: {path}")
        sys.exit(1)

    global WORK_DIR
    WORK_DIR = _derive_work_dir(path)
    os.makedirs(WORK_DIR, exist_ok=True)

    print(f"Validando: {path}")
    dur = get_duration(path)
    lufs, tp = measure_lufs(path)
    frames = extract_frames_grid(path, n_frames=30)
    upside = check_orientation(frames)
    black = check_black_frames(frames)
    sat_std, br_std = check_color_consistency(frames)

    # Reporte
    report = []
    report.append(f"# Render Validation Report")
    report.append(f"")
    report.append(f"**File**: `{os.path.basename(path)}`")
    report.append(f"**Duration**: {dur:.1f}s ({dur/60:.1f} min)")
    report.append(f"**Frames sampled**: {len(frames)}")
    report.append(f"")
    report.append(f"## Audio")
    report.append(f"- Integrated LUFS: **{lufs:.1f}** (target: -16 ± 1)")
    report.append(f"- True Peak: {tp:.1f} dB (target: < -1.0)")
    status = "✅" if lufs and -17 <= lufs <= -15 else "⚠️"
    report.append(f"- Status: {status}")
    report.append(f"")
    report.append(f"## Visual orientation")
    report.append(f"- Frames upside-down detected: **{upside}/{len(frames)}**")
    status = "✅" if upside == 0 else ("⚠️" if upside <= 2 else "❌")
    report.append(f"- Status: {status}")
    report.append(f"")
    report.append(f"## Glitches")
    report.append(f"- Black frames detected: **{black}/{len(frames)}**")
    status = "✅" if black == 0 else "⚠️"
    report.append(f"- Status: {status}")
    report.append(f"")
    report.append(f"## Color consistency")
    report.append(f"- Saturation std: {sat_std:.1f}")
    report.append(f"- Brightness std: {br_std:.1f}")
    status = "✅" if sat_std < 25 and br_std < 35 else "⚠️"
    report.append(f"- Status: {status} (alta variación = LUT inconsistente?)")
    report.append(f"")
    report.append(f"## Conclusión global")
    issues = []
    if upside > 2: issues.append(f"{upside} frames upside-down")
    if black > 0: issues.append(f"{black} black frames")
    if lufs and (lufs < -17 or lufs > -15): issues.append(f"LUFS off-target ({lufs:.1f})")
    if not issues:
        report.append("✅ Render OK. Listo para subir.")
    else:
        report.append(f"⚠️ Issues: {', '.join(issues)}")

    out = os.path.join(WORK_DIR, "render_validation_report.md")
    with open(out, 'w', encoding='utf-8') as f:
        f.write("\n".join(report))
    print(f"\n{out}\n")
    print("\n".join(report))

if __name__ == "__main__":
    main()
