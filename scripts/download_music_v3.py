"""Descarga musica adicional para v3 segun escena/mood."""
import subprocess, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

MUSIC_DIR = r"C:\Users\Usuario\Videos\video\music"
YTDLP = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.yt-dlp_Microsoft.Winget.Source_8wekyb3d8bbwe\yt-dlp.exe"

# Tracks adicionales: mood -> Pixabay URL (curados via WebSearch en sesion anterior)
TRACKS = {
    # Para LA CAIDA: dark/tense/dramatic
    "07_caida_dramatic": "https://pixabay.com/music/main-title-cinematic-piano-tension-179032/",
    # Para SENORA / cataratas: warm folk
    "08_senora_folk":    "https://pixabay.com/music/acoustic-group-acoustic-guitars-ambient-acoustic-guitar-loop-2-30s-12348/",
    # Para reveal MAR: triumphant cinematic swell
    "09_reveal_mar":     "https://pixabay.com/music/cinematic-uplifting-cinematic-180520/",
    # Para TORMENTA: tense suspense
    "10_tormenta_tense": "https://pixabay.com/music/ambient-suspense-tense-cinematic-153815/",
    # Para CAMPING atardecer: ambient warm pads
    "11_camping_ambient": "https://pixabay.com/music/ambient-emotional-piano-violin-strings-179022/",
    # Para DIA 2 REGRESO: reflective acoustic
    "12_regreso_reflective": "https://pixabay.com/music/acoustic-group-acoustic-guitar-loop-1-30s-12347/",
}

for name, url in TRACKS.items():
    out_path = os.path.join(MUSIC_DIR, f"{name}.mp3")
    if os.path.exists(out_path):
        print(f"  {name}: ya existe")
        continue
    print(f"Bajando {name}...")
    r = subprocess.run([YTDLP, "--extractor-args", "generic:impersonate",
                        "-f", "bestaudio", "-o", out_path, url],
                       capture_output=True, text=True)
    if r.returncode == 0 and os.path.exists(out_path):
        size_mb = os.path.getsize(out_path)/1024/1024
        print(f"  -> OK ({size_mb:.1f}MB)")
    else:
        print(f"  -> FAIL: {r.stderr[:100]}")

print()
print("Tracks en music/:")
for f in sorted(os.listdir(MUSIC_DIR)):
    size = os.path.getsize(os.path.join(MUSIC_DIR, f))/1024/1024
    print(f"  {f}  {size:.1f}MB")
