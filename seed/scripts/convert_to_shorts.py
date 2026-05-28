"""Convierte un video horizontal 1920x1080 a vertical 1080x1920 para YouTube Shorts/Reels/TikTok.

Técnica: blur background + center fit
  - Background: el mismo video escalado a 1080x1920 + blur fuerte + oscurecido
  - Foreground: el video 1920x1080 escalado a 1080x607 + centrado

Uso:
    python convert_to_shorts.py <input.mp4> [output.mp4]
"""
import sys, os, subprocess, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ_ROOT = os.environ.get("VLOG_PROJECT_ROOT", r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"

def main():
    if len(sys.argv) < 2:
        print("Uso: python convert_to_shorts.py <input.mp4> [output.mp4]")
        sys.exit(1)

    inp = sys.argv[1]
    if not os.path.exists(inp):
        print(f"[ERR] No existe: {inp}")
        sys.exit(1)

    if len(sys.argv) >= 3:
        out = sys.argv[2]
    else:
        base = os.path.splitext(inp)[0]
        out = f"{base}_vertical.mp4"

    print(f"Input:  {inp}")
    print(f"Output: {out}")
    print("Convirtiendo a 1080x1920 vertical con blur background...")

    cmd = [FFMPEG, "-y", "-hide_banner", "-stats", "-i", inp,
           "-filter_complex",
           "[0:v]split=2[bg][fg];"
           "[bg]scale=1080:1920:force_original_aspect_ratio=increase,"
              "crop=1080:1920,boxblur=20:1,eq=brightness=-0.15[bgblur];"
           "[fg]scale=1080:-2[fgcent];"
           "[bgblur][fgcent]overlay=(W-w)/2:(H-h)/2[vout]",
           "-map", "[vout]", "-map", "0:a",
           "-c:v", "libx264", "-preset", "medium", "-crf", "26",
           "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "128k",
           "-movflags", "+faststart",
           out]
    r = subprocess.run(cmd)
    if r.returncode == 0 and os.path.exists(out):
        size_mb = os.path.getsize(out) / 1024 / 1024
        print(f"\n✓ DONE: {out} ({size_mb:.1f} MB)")
    else:
        print(f"\n❌ Falló (exit {r.returncode})")

if __name__ == "__main__":
    main()
