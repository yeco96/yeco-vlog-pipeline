"""Genera proxies 480p de los clips raw/ para preview rápido con render_v3.py --proxy.

Estrategia:
  1. PREFERIR LRV nativo de GoPro: para cada raw GX01XXXX.MP4 (o GH/GP/GA/GO)
     busca GL01XXXX.LRV hermano. Si existe → hardlink raw_proxy/GX01XXXX.MP4 →
     raw/GL01XXXX.LRV (cero encoding, instantáneo, mismo inode).
  2. FALLBACK encoding ffmpeg: si no hay LRV, scale=854:480 CRF 30 preset
     ultrafast + AAC 96k. ~10-20s por clip de 5min, ~25x compresión.
  3. Skip si proxy ya existe y es más reciente que el raw

Por qué LRV nativo:
  - GoPro Hero 7+ genera GL01XXXX.LRV junto al GX01XXXX.MP4 automáticamente
  - Es H.264 480p ~6-8 Mbps, perfecto como proxy
  - Hardlinkear ahorra ~30MB por clip + 15s de encoding
  - Si tu GoPro no los genera (Protune off, modelo viejo), el fallback ffmpeg
    cubre transparente

Uso:
  python build_proxies.py                    # raw/ → raw_proxy/ (auto LRV+fallback)
  python build_proxies.py --no-lrv           # siempre encode, ignora LRV
  python build_proxies.py --force            # regenerar todo
  python build_proxies.py --dir=projects/<viaje>/raw  # custom dir
  python build_proxies.py --concurrent=2     # paralelo encoding (default 1)
"""
import os, sys, io, subprocess, argparse, time, concurrent.futures
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"

VIDEO_EXTS = {".mp4", ".MP4", ".mov", ".MOV"}  # NO incluir .LRV — son proxies, no main


def find_lrv_sibling(mp4_path):
    """Busca el LRV hermano de GoPro: GX/GH/GP/GA/GO 01XXXX.MP4 → GL 01XXXX.LRV.
    Devuelve Path al LRV si existe, None si no."""
    name = mp4_path.stem  # GX012989
    if len(name) < 3 or not name[0].isalpha() or not name[1].isalpha():
        return None
    # GoPro patrón: primer letra G, segunda varía (X/H/P/A/O), resto = chapter+id
    if name[0].upper() != "G":
        return None
    lrv_stem = "GL" + name[2:]
    for ext in (".LRV", ".lrv"):
        candidate = mp4_path.parent / (lrv_stem + ext)
        if candidate.exists():
            return candidate
    return None


def needs_rebuild(raw, proxy, force):
    if force or not proxy.exists():
        return True
    return proxy.stat().st_mtime < raw.stat().st_mtime


def hardlink_lrv(lrv_path, proxy_path):
    """Hardlink LRV → proxy_path (cambia nombre+extensión a .MP4). Mismo inode.
    Si proxy_path existe, lo borra primero."""
    proxy_path.parent.mkdir(parents=True, exist_ok=True)
    if proxy_path.exists():
        proxy_path.unlink()
    os.link(str(lrv_path), str(proxy_path))
    size_mb = proxy_path.stat().st_size / 1024 / 1024
    return size_mb


def build_one(raw, proxy):
    """Render single proxy. Returns (raw, success, elapsed, size_mb)."""
    proxy.parent.mkdir(parents=True, exist_ok=True)
    tmp = proxy.with_suffix(proxy.suffix + ".tmp")
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-noautorotate", "-i", str(raw),
        "-vf", "scale=854:480:flags=fast_bilinear",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "30",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "96k",
        "-movflags", "+faststart",
        "-f", "mp4",
        str(tmp),
    ]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True)
    elapsed = time.time() - t0
    if r.returncode != 0:
        if tmp.exists():
            tmp.unlink()
        return (raw, False, elapsed, 0, r.stderr.decode("utf-8", errors="replace")[:300])
    os.replace(tmp, proxy)
    size_mb = proxy.stat().st_size / 1024 / 1024
    return (raw, True, elapsed, size_mb, "")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default=str(PROJ / "raw"), help="Directorio raw a procesar")
    parser.add_argument("--proxy-dir", default=None, help="Dir destino (default: <dir>_proxy)")
    parser.add_argument("--force", action="store_true", help="Regenerar todo aunque exista")
    parser.add_argument("--concurrent", type=int, default=1, help="Procesos paralelos (1=serial)")
    parser.add_argument("--no-lrv", action="store_true", help="Ignora .LRV nativos GoPro y siempre encode con ffmpeg")
    args = parser.parse_args()

    raw_dir = Path(args.dir)
    if not raw_dir.exists():
        print(f"[ERR] No existe: {raw_dir}")
        sys.exit(1)
    if args.proxy_dir:
        proxy_dir = Path(args.proxy_dir)
    else:
        # raw/ → raw_proxy/ (sibling), projects/<viaje>/raw/ → projects/<viaje>/raw_proxy/
        proxy_dir = raw_dir.parent / (raw_dir.name + "_proxy")

    print(f"Raw:    {raw_dir}")
    print(f"Proxy:  {proxy_dir}")
    print(f"Force:  {args.force}")
    print(f"Workers: {args.concurrent}")
    print()

    # Enumerar clips
    clips = sorted([p for p in raw_dir.iterdir() if p.is_file() and p.suffix in VIDEO_EXTS])
    if not clips:
        print(f"[WARN] No hay clips de video en {raw_dir}")
        return

    # Triage: para cada clip raw, decidir si usamos LRV nativo o encoding
    todo_encode = []
    todo_lrv = []
    skipped = 0
    for raw in clips:
        proxy = proxy_dir / raw.name
        if not needs_rebuild(raw, proxy, args.force):
            skipped += 1
            continue
        lrv = None if args.no_lrv else find_lrv_sibling(raw)
        if lrv:
            todo_lrv.append((raw, lrv, proxy))
        else:
            todo_encode.append((raw, proxy))

    print(f"{len(clips)} clips total")
    print(f"  Ya al día:        {skipped}")
    print(f"  LRV nativo:       {len(todo_lrv)}  (hardlink instantáneo)")
    print(f"  Encoding ffmpeg:  {len(todo_encode)}  (~10-20s/clip)")
    if not todo_lrv and not todo_encode:
        return
    print()

    # PASO 1: hardlink todos los LRV (rápido)
    lrv_total_mb = 0
    for raw, lrv, proxy in todo_lrv:
        try:
            size_mb = hardlink_lrv(lrv, proxy)
            lrv_total_mb += size_mb
            print(f"  [LRV ] {raw.name:<25} ← {lrv.name:<25}  {size_mb:6.1f}MB")
        except Exception as e:
            print(f"  [LRV ] FAIL {raw.name}  {e}")
            # Si fall hardlink, fallback a encoding
            todo_encode.append((raw, proxy))

    todo = todo_encode  # solo encoding queda

    t_start = time.time()
    ok = 0
    failed = []
    total_in_mb = sum(r.stat().st_size for r, _ in todo) / 1024 / 1024
    total_out_mb = 0

    def report(i, total, result):
        nonlocal ok, total_out_mb
        raw, success, elapsed, size_mb, err = result
        if success:
            ok += 1
            total_out_mb += size_mb
            print(f"  [{i+1:>3}/{total}] OK   {raw.name:<25} {elapsed:6.1f}s  →  {size_mb:6.1f}MB")
        else:
            failed.append((raw, err))
            print(f"  [{i+1:>3}/{total}] FAIL {raw.name:<25} {elapsed:6.1f}s  {err[:80]}")

    if args.concurrent == 1:
        for i, (raw, proxy) in enumerate(todo):
            report(i, len(todo), build_one(raw, proxy))
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrent) as ex:
            futs = {ex.submit(build_one, r, p): (i, r) for i, (r, p) in enumerate(todo)}
            done_n = 0
            for fut in concurrent.futures.as_completed(futs):
                report(done_n, len(todo), fut.result())
                done_n += 1

    elapsed_total = time.time() - t_start
    encode_compression = (total_in_mb / total_out_mb) if total_out_mb else 0
    grand_proxy_mb = lrv_total_mb + total_out_mb
    print()
    print(f"=== Resumen ===")
    print(f"  LRV hardlinked:   {len(todo_lrv)}  ({lrv_total_mb:.0f}MB, instantáneo)")
    print(f"  Encoded OK:       {ok}/{len(todo)}  ({total_out_mb:.0f}MB)")
    print(f"  Failed encoding:  {len(failed)}")
    print(f"  Tiempo total:     {elapsed_total:.1f}s ({elapsed_total/60:.1f} min)")
    print(f"  Tamaño proxy:     {grand_proxy_mb:.0f}MB total en raw_proxy/")
    if total_out_mb:
        print(f"  Compresión encode: {total_in_mb:.0f}MB raw → {total_out_mb:.0f}MB proxy ({encode_compression:.1f}x)")
    if failed:
        print(f"\n  Fallidos:")
        for raw, err in failed[:5]:
            print(f"    {raw.name}: {err[:120]}")


if __name__ == "__main__":
    main()
