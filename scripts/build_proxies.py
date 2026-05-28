"""Genera proxies 480p de los clips raw/ para preview rápido con render_v3.py --proxy.

Estrategia:
  - Scan raw/ (default) o <dir> custom
  - Para cada *.MP4/MOV/LRV, generar raw_proxy/<name> con:
      scale=854:480, CRF 30, preset ultrafast, AAC 96k
  - Skip si el proxy ya existe y es más reciente que el raw
  - Tiempo típico: ~10-20s por clip de 5min en CPU x264 ultrafast
  - 1 clip raw 800MB → proxy ~25-40MB (~25x compression)

Uso:
  python build_proxies.py                    # raw/ → raw_proxy/
  python build_proxies.py --force            # regenerar todo
  python build_proxies.py --dir=projects/<viaje>/raw  # custom dir
  python build_proxies.py --concurrent=2     # paralelo (default 1)
"""
import os, sys, io, subprocess, argparse, time, concurrent.futures
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"

VIDEO_EXTS = {".mp4", ".MP4", ".mov", ".MOV", ".lrv", ".LRV"}


def needs_rebuild(raw, proxy, force):
    if force or not proxy.exists():
        return True
    return proxy.stat().st_mtime < raw.stat().st_mtime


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

    todo = []
    skipped = 0
    for raw in clips:
        proxy = proxy_dir / raw.name
        if needs_rebuild(raw, proxy, args.force):
            todo.append((raw, proxy))
        else:
            skipped += 1

    print(f"{len(clips)} clips total, {len(todo)} a procesar, {skipped} ya al día")
    if not todo:
        return
    print()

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
    compression = (total_in_mb / total_out_mb) if total_out_mb else 0
    print()
    print(f"=== Resumen ===")
    print(f"  OK:       {ok}/{len(todo)}")
    print(f"  Failed:   {len(failed)}")
    print(f"  Tiempo:   {elapsed_total:.1f}s ({elapsed_total/60:.1f} min)")
    print(f"  Tamaño:   {total_in_mb:.0f}MB raw → {total_out_mb:.0f}MB proxy  ({compression:.1f}x compression)")
    if failed:
        print(f"\n  Fallidos:")
        for raw, err in failed[:5]:
            print(f"    {raw.name}: {err[:120]}")


if __name__ == "__main__":
    main()
