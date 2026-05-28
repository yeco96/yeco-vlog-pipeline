"""Quema subtítulos (SRT) directamente en el video.
Para Shorts/Reels/TikTok donde 80% de la audiencia ve SIN sonido.

Uso:
    python burn_subtitles_shorts.py <video.mp4> <subs.srt> [output.mp4]
"""
import sys, os, subprocess, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"

def main():
    if len(sys.argv) < 3:
        print("Uso: python burn_subtitles_shorts.py <video.mp4> <subs.srt> [output.mp4]")
        sys.exit(1)
    video = sys.argv[1]
    srt = sys.argv[2]
    if len(sys.argv) >= 4:
        out = sys.argv[3]
    else:
        base = os.path.splitext(video)[0]
        out = f"{base}_subs.mp4"

    # Subtitle style optimizado para Shorts/Reels
    # FontSize big, BackColour semi-transparente, BorderStyle outline
    style = (
        "FontName=Anton,"
        "FontSize=20,"
        "PrimaryColour=&H00FFFFFF,"     # blanco
        "OutlineColour=&H00000000,"     # borde negro
        "BackColour=&H99000000,"        # caja negra semi-trans
        "BorderStyle=3,"
        "Outline=2,"
        "Shadow=0,"
        "Alignment=2,"                  # bottom-center
        "MarginV=80"                    # margen abajo
    )

    srt_escaped = srt.replace('\\', '/').replace(':', '\\:')

    cmd = [FFMPEG, "-y", "-hide_banner", "-stats", "-i", video,
           "-vf", f"subtitles='{srt_escaped}':force_style='{style}'",
           "-c:v", "libx264", "-preset", "medium", "-crf", "26",
           "-c:a", "copy",
           "-movflags", "+faststart",
           out]
    print(f"Burning subtitles: {srt} -> {out}")
    r = subprocess.run(cmd)
    if r.returncode == 0 and os.path.exists(out):
        size_mb = os.path.getsize(out) / 1024 / 1024
        print(f"\n✓ DONE: {out} ({size_mb:.1f} MB)")
    else:
        print(f"\n❌ Falló (exit {r.returncode})")

if __name__ == "__main__":
    main()
