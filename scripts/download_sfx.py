r"""Descarga SFX (whoosh, impact, ding, motor_rev, ambient) desde URLs Pixabay
y los guarda en `sfx/` con nombres canónicos.

Por qué importa: `render_v3.py` soporta `timeline.sfx[]` con timing exacto
(adelay + amix), pero ninguno de los 4 viajes activos lo usa. Bajar un pack
base permite agregar SFX a los timelines = "amateur → polished" instant per
audit cinematográfico.

Uso recomendado: dejar URLs en `sfx/sfx_pack.urls.txt` (una por línea, formato
`<kind>=<url>`), luego correr este script.

  python scripts/download_sfx.py                          # lee sfx/sfx_pack.urls.txt
  python scripts/download_sfx.py whoosh=https://...
  python scripts/download_sfx.py --list                   # muestra qué hay en sfx/

Naming convention:
  whoosh_<n>.mp3          — transiciones rápidas entre clips
  impact_<n>.mp3          — golpe bajo en caídas/eventos
  ding_<n>.mp3            — arrivals / chapter starts
  motor_<n>.mp3           — rev de motor (puede extraerse de clips propios)
  ambient_<n>.mp3         — lluvia, río, viento (para timeline.ambient_track)
  swell_<n>.mp3           — crescendo build-up

Una vez descargados, agregar al timeline:
  "sfx": [
    {"src": "whoosh_1.mp3", "at": 12.5, "volume": 0.6},
    {"src": "impact_1.mp3", "at": 89.2, "volume": 0.8}
  ]
"""
import os, sys, io, subprocess, argparse, shutil
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PROJ = Path(r"C:\Users\Usuario\Videos\video")
SFX_DIR = PROJ / "sfx"
YTDLP = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.yt-dlp_Microsoft.Winget.Source_8wekyb3d8bbwe\yt-dlp.exe"

VALID_KINDS = {"whoosh", "impact", "ding", "motor", "ambient", "swell"}


def next_index(sfx_dir, kind):
    """Devuelve N+1 donde N es el max existing para <kind>_<N>.mp3."""
    existing = [p.stem for p in sfx_dir.glob(f"{kind}_*.mp3")]
    nums = []
    for s in existing:
        try:
            nums.append(int(s.split("_")[-1]))
        except ValueError:
            pass
    return (max(nums) + 1) if nums else 1


def download_one(url, kind):
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    idx = next_index(SFX_DIR, kind)
    out_pattern = SFX_DIR / f"{kind}_{idx}.%(ext)s"
    cmd = [
        YTDLP,
        "--extractor-args", "generic:impersonate",
        "-x", "--audio-format", "mp3",
        "-o", str(out_pattern),
        url,
    ]
    print(f"  → {kind}_{idx}.mp3 ← {url[:60]}...")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"    FAIL: {r.stderr.splitlines()[-1] if r.stderr else 'unknown'}")
        return False
    final = SFX_DIR / f"{kind}_{idx}.mp3"
    if not final.exists():
        # yt-dlp puede dejar otro extension — buscar
        candidates = list(SFX_DIR.glob(f"{kind}_{idx}.*"))
        if candidates:
            shutil.move(str(candidates[0]), str(final))
    return final.exists()


def list_current():
    if not SFX_DIR.exists():
        print(f"  {SFX_DIR}/ no existe aún")
        return
    print(f"=== SFX actuales en {SFX_DIR}/ ===")
    grouped = {}
    for p in sorted(SFX_DIR.iterdir()):
        if not p.is_file() or p.suffix != ".mp3":
            continue
        kind = p.stem.split("_")[0]
        grouped.setdefault(kind, []).append(p.name)
    for kind in sorted(grouped):
        print(f"  {kind:>10}: {len(grouped[kind])} archivos — {', '.join(grouped[kind][:3])}{'...' if len(grouped[kind])>3 else ''}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("entries", nargs="*",
                    help="<kind>=<url> pairs. Ej: whoosh=https://pixabay.com/sound/...")
    ap.add_argument("--list", action="store_true", help="Listar SFX existentes y exit")
    ap.add_argument("--urls-file", default=None,
                    help="Path a archivo con líneas <kind>=<url> (default sfx/sfx_pack.urls.txt)")
    args = ap.parse_args()

    if args.list:
        list_current()
        return

    pairs = []
    # Args CLI directos
    for arg in args.entries:
        if "=" not in arg:
            print(f"[WARN] arg sin '=': {arg}, skip")
            continue
        k, v = arg.split("=", 1)
        pairs.append((k.strip(), v.strip()))

    # Archivo de URLs
    urls_file = Path(args.urls_file) if args.urls_file else (SFX_DIR / "sfx_pack.urls.txt")
    if not pairs and urls_file.exists():
        for line in urls_file.read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            pairs.append((k.strip(), v.strip()))

    if not pairs:
        print("[ERR] No URLs provistas. Opciones:")
        print(f"  1. CLI: python {sys.argv[0]} whoosh=<url> impact=<url> ...")
        print(f"  2. Archivo: crear {urls_file} con líneas '<kind>=<url>'")
        print(f"  3. List: python {sys.argv[0]} --list")
        print()
        print(f"Kinds válidos: {sorted(VALID_KINDS)}")
        sys.exit(1)

    print(f"Descargando {len(pairs)} SFX a {SFX_DIR}/...")
    print()
    n_ok = 0
    for kind, url in pairs:
        if kind not in VALID_KINDS:
            print(f"  SKIP kind inválido '{kind}' (válidos: {sorted(VALID_KINDS)})")
            continue
        if download_one(url, kind):
            n_ok += 1

    print()
    print(f"=== {n_ok}/{len(pairs)} OK ===")
    print()
    list_current()


if __name__ == "__main__":
    main()
