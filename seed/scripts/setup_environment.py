"""Setup automático del entorno completo.
Ejecuta todos los pasos de 00_SETUP.md.

Uso:
    python setup_environment.py [--skip-python-install] [--skip-music]

Asume que ya tienes Python instalado.
Para Python desde cero, instalar primero con: winget install Python.Python.3.12
"""
import os, sys, subprocess, shutil, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from pathlib import Path

ROOT = Path(r"C:\Users\Usuario\Videos\video")
SEED = Path(__file__).parent.parent

def run(cmd, check=True, capture=False, env=None):
    """Run shell command and stream output."""
    print(f"  $ {cmd if isinstance(cmd, str) else ' '.join(cmd)}")
    if capture:
        return subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, env=env)
    return subprocess.run(cmd, shell=isinstance(cmd, str), env=env)

def step(num, title):
    print(f"\n{'='*60}")
    print(f"[{num}] {title}")
    print('='*60)

def main():
    skip_music = "--skip-music" in sys.argv
    skip_install = "--skip-python-install" in sys.argv

    step(1, "Verificar Python")
    r = run([sys.executable, "--version"], capture=True)
    print(f"  Python: {r.stdout.strip()}")
    if not r.stdout.startswith("Python 3.1"):
        print("  ⚠️ Se recomienda Python 3.10+. Continuando igual.")

    step(2, "Verificar ffmpeg + yt-dlp")
    # Buscar ffmpeg
    for path in [
        r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages",
        r"C:\Program Files\ffmpeg",
    ]:
        if not os.path.exists(path): continue
        for root, dirs, files in os.walk(path):
            if "ffmpeg.exe" in files:
                ffmpeg_path = os.path.join(root, "ffmpeg.exe")
                print(f"  ✓ ffmpeg: {ffmpeg_path}")
                break
        else: continue
        break
    else:
        print("  ❌ ffmpeg NO encontrado. Instalar con:")
        print("     winget install --id=Gyan.FFmpeg")
        sys.exit(1)

    # Buscar yt-dlp
    ytdlp_path = None
    for path in [r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages"]:
        if not os.path.exists(path): continue
        for root, dirs, files in os.walk(path):
            if "yt-dlp.exe" in files:
                ytdlp_path = os.path.join(root, "yt-dlp.exe")
                print(f"  ✓ yt-dlp: {ytdlp_path}")
                break
        else: continue
        break
    if not ytdlp_path:
        print("  ⚠️ yt-dlp NO encontrado. Instalar con:")
        print("     winget install --id=yt-dlp.yt-dlp")

    step(3, "Crear estructura de carpetas")
    folders = ["raw", "work", "output", "music",
               "reference/fonts", "reference/luts", "reference/branding", "reference/videos",
               "scripts", "projects"]
    for f in folders:
        p = ROOT / f
        p.mkdir(parents=True, exist_ok=True)
        print(f"  ✓ {p}")

    step(4, "Crear Python venv")
    venv_path = ROOT / ".venv"
    if not venv_path.exists():
        run([sys.executable, "-m", "venv", str(venv_path)])
        print(f"  ✓ venv creado: {venv_path}")
    else:
        print(f"  ✓ venv ya existe: {venv_path}")

    step(5, "Instalar paquetes Python en venv")
    venv_python = str(venv_path / "Scripts" / "python.exe")
    pkgs = ["faster-whisper", "scenedetect", "opencv-python", "numpy",
            "Pillow", "folium", "gopro-overlay", "librosa", "matplotlib"]
    print(f"  Instalando: {' '.join(pkgs)}")
    print(f"  (puede tardar 10-15 min)")
    run([venv_python, "-m", "pip", "install", "--upgrade", "pip"])
    run([venv_python, "-m", "pip", "install"] + pkgs)
    print("  ✓ Paquetes instalados")

    step(6, "Descargar fonts (BebasNeue + Anton)")
    fonts_dir = ROOT / "reference" / "fonts"
    fonts = [
        ("BebasNeue-Regular.ttf", "https://github.com/google/fonts/raw/main/ofl/bebasneue/BebasNeue-Regular.ttf"),
        ("Anton-Regular.ttf",     "https://github.com/google/fonts/raw/main/ofl/anton/Anton-Regular.ttf"),
    ]
    for fname, url in fonts:
        out = fonts_dir / fname
        if out.exists():
            print(f"  ✓ ya existe: {fname}")
            continue
        run(["curl", "-sL", "-o", str(out), url])
        if out.exists() and out.stat().st_size > 1000:
            print(f"  ✓ descargado: {fname} ({out.stat().st_size//1024} KB)")
        else:
            print(f"  ❌ Falló: {fname}")

    step(7, "Descargar logo del canal yecoCR")
    if ytdlp_path:
        logo_dir = ROOT / "reference" / "branding"
        existing = list(logo_dir.glob("channel.*"))
        if existing:
            print(f"  ✓ ya existe: {existing[0].name}")
        else:
            run([ytdlp_path, "--write-thumbnail", "--skip-download",
                 "--playlist-items", "0",
                 "-o", str(logo_dir / "channel.%(ext)s"),
                 "https://www.youtube.com/@yecoCR"])

    step(8, "Copiar scripts del seed al working dir")
    scripts_src = SEED / "scripts"
    scripts_dst = ROOT / "scripts"
    copied = 0
    for f in scripts_src.iterdir():
        if f.is_file():
            dst = scripts_dst / f.name
            if not dst.exists() or f.stat().st_size != dst.stat().st_size:
                shutil.copy(f, dst)
                copied += 1
    print(f"  ✓ {copied} scripts copiados/actualizados")

    step(9, "Descargar música base")
    if skip_music:
        print("  Saltado (--skip-music)")
    else:
        music_dir = ROOT / "music"
        existing = list(music_dir.glob("*.mp3"))
        if len(existing) >= 8:
            print(f"  ✓ ya hay {len(existing)} tracks (no re-descargo)")
        else:
            print(f"  Solo hay {len(existing)} tracks, ejecutando download_music_v3.py...")
            run([venv_python, str(scripts_dst / "download_music_v3.py")])

    step(10, "VERIFICACIÓN FINAL")
    checks = []
    checks.append(("Python", venv_path.exists()))
    checks.append(("ffmpeg", os.path.exists(ffmpeg_path) if 'ffmpeg_path' in dir() else False))
    checks.append(("Carpetas", all((ROOT / f).exists() for f in ["raw","work","output","music","reference","scripts"])))
    checks.append(("Fonts", len(list((ROOT/"reference"/"fonts").glob("*.ttf"))) >= 2))
    checks.append(("LUT", len(list((ROOT/"reference"/"luts").glob("*.cube"))) >= 1))
    checks.append(("Logo", len(list((ROOT/"reference"/"branding").glob("channel.*"))) >= 1))
    checks.append(("Música", len(list((ROOT/"music").glob("*.mp3"))) >= 6))
    checks.append(("Scripts", len(list((ROOT/"scripts").glob("*.py"))) >= 20))

    print()
    all_ok = True
    for name, ok in checks:
        status = "✅" if ok else "❌"
        print(f"  {status} {name}")
        if not ok: all_ok = False

    print()
    if all_ok:
        print("✅ Setup completo. Todo listo para producir tu primer video.")
        print("   Siguiente paso: python seed/scripts/new_project.py 'mi_primer_viaje'")
    else:
        print("⚠️ Algunos checks fallaron. Revisar 00_SETUP.md.")

if __name__ == "__main__":
    main()
