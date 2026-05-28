r"""Detecta jumps de white balance / color entre clips consecutivos del timeline.

Por qué importa: clip 12 = cueva azul fría · clip 13 = sol naranja cálido →
el corte se siente sucio. Un editor profesional agrega 0.3s fade o
graduación secundaria. Este script alerta esos jumps.

Lógica:
  1. Por cada clip del timeline, extrae 1 frame al medio del rango usado
     (clip.in + (clip.out - clip.in) / 2)
  2. Calcula mean HSV + mean LAB del frame
  3. Detecta jump entre clip[i] y clip[i+1] si:
     - delta_H > 30° (hue jump grande), OR
     - delta_L > 25 (luminancia jump grande), OR
     - delta_S > 0.25 (saturación jump grande)
  4. Reporta + sugiere `add_fade: 0.3` entre clips conflictivos
  5. Cache opcional para no re-extraer si ya se hizo

NO modifica timeline. Solo reporta. Aplicar fades es decisión humana
(o pasar `--inject-fade` que agrega `fade_in: 0.3` al clip siguiente).

Uso:
  python scripts/detect_color_jumps.py <viaje>
  python scripts/detect_color_jumps.py <viaje> --use-proxies   # más rápido
  python scripts/detect_color_jumps.py <viaje> --inject-fade
"""
import sys, io, json, argparse, subprocess
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import numpy as np
    import cv2
except ImportError:
    print("[ERR] requiere opencv-python + numpy")
    sys.exit(1)

PROJ = Path(__file__).resolve().parent.parent
FFMPEG = "ffmpeg"

# Thresholds
DELTA_H_THR = 30.0   # degrees (hue)
DELTA_L_THR = 25.0   # 0-100 LAB L
DELTA_S_THR = 0.25   # 0-1 saturation


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def find_timeline(viaje: str):
    arg_path = Path(viaje)
    pdir = arg_path.resolve() if arg_path.is_dir() else (PROJ / "projects" / viaje)
    slug = pdir.name
    for name in [f"timeline_v3_{slug}.json", "timeline_v3.json"]:
        p = pdir / "work" / name
        if p.exists():
            return p, load_json(p)
    return None, None


def extract_frame(video_path: Path, t: float, out_path: Path) -> bool:
    cmd = [FFMPEG, "-y", "-ss", str(t), "-i", str(video_path),
           "-frames:v", "1", "-vf", "scale=480:-1", str(out_path),
           "-loglevel", "error"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        return out_path.exists() and out_path.stat().st_size > 0
    except Exception:
        return False


def analyze_frame(jpg_path: Path) -> dict:
    img = cv2.imread(str(jpg_path))
    if img is None:
        return None
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    h, s, v = cv2.split(hsv)
    L, a, bch = cv2.split(lab)
    return {
        "H": float(h.mean()) * 2.0,        # OpenCV H 0-180 → 0-360°
        "S": float(s.mean()) / 255.0,
        "V": float(v.mean()) / 255.0,
        "L": float(L.mean()) / 255.0 * 100,
        "a": float(a.mean()) - 128,
        "b": float(bch.mean()) - 128,
    }


def hue_delta(h1: float, h2: float) -> float:
    """Hue circular delta en grados."""
    d = abs(h1 - h2)
    return min(d, 360 - d)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--use-proxies", action="store_true",
                    help="Usar raw_proxy/ en vez de raw/ (mucho más rápido)")
    ap.add_argument("--inject-fade", action="store_true",
                    help="Inyectar fade_in: 0.3 en clips con jump previo")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    tl_path, tl = find_timeline(args.viaje)
    if not tl:
        print(f"[ERR] sin timeline para {args.viaje}")
        sys.exit(1)

    raw_dir = pdir / ("raw_proxy" if args.use_proxies else "raw")
    if not raw_dir.exists():
        print(f"[ERR] {raw_dir} no existe")
        sys.exit(2)

    cache_dir = pdir / "work" / "color_jump_frames"
    cache_dir.mkdir(exist_ok=True)
    cache_data_path = pdir / "work" / "color_signatures.json"
    cache = load_json(cache_data_path) or {}

    clips = tl.get("clips", [])
    if len(clips) < 2:
        print(f"[INFO] menos de 2 clips, nada que comparar")
        return

    print(f"=== Analizando {len(clips)} clips ({raw_dir.name}/) ===\n")
    sigs = []
    for i, clip in enumerate(clips):
        src = clip.get("src", "")
        t_in = clip.get("in", 0)
        t_out = clip.get("out", t_in + 1)
        t_mid = (t_in + t_out) / 2
        cache_key = f"{src}@{t_mid:.1f}"
        if cache_key in cache:
            sigs.append((i, src, cache[cache_key]))
            continue

        vpath = raw_dir / src
        if not vpath.exists():
            print(f"  [SKIP] {src} no existe en {raw_dir.name}/")
            sigs.append((i, src, None))
            continue
        out_jpg = cache_dir / f"{src}_{t_mid:.0f}.jpg"
        if not out_jpg.exists():
            if not extract_frame(vpath, t_mid, out_jpg):
                sigs.append((i, src, None))
                continue
        sig = analyze_frame(out_jpg)
        if sig:
            cache[cache_key] = sig
            sigs.append((i, src, sig))
        else:
            sigs.append((i, src, None))

    cache_data_path.write_text(json.dumps(cache, indent=2), encoding="utf-8")

    # Detectar jumps
    jumps = []
    for i in range(len(sigs) - 1):
        ia, src_a, sig_a = sigs[i]
        ib, src_b, sig_b = sigs[i + 1]
        if not sig_a or not sig_b:
            continue
        dH = hue_delta(sig_a["H"], sig_b["H"])
        dL = abs(sig_a["L"] - sig_b["L"])
        dS = abs(sig_a["S"] - sig_b["S"])
        reasons = []
        if dH > DELTA_H_THR:
            reasons.append(f"hue Δ{dH:.0f}°")
        if dL > DELTA_L_THR:
            reasons.append(f"lum Δ{dL:.0f}")
        if dS > DELTA_S_THR:
            reasons.append(f"sat Δ{dS:.2f}")
        if reasons:
            jumps.append((ia, ib, src_a, src_b, reasons))

    if not jumps:
        print(f"✅ Sin jumps de color detectados")
        return

    print(f"⚠️ {len(jumps)} jumps detectados:\n")
    for ia, ib, src_a, src_b, reasons in jumps:
        print(f"  clip {ia:>2}→{ib:<2}  {src_a:<16} → {src_b:<16}  {' · '.join(reasons)}")

    if args.inject_fade:
        n_injected = 0
        for _, ib, _, _, _ in jumps:
            clip = clips[ib]
            if not clip.get("fade_in"):
                clip["fade_in"] = 0.3
                n_injected += 1
        if n_injected:
            tl_path.write_text(json.dumps(tl, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"\n[OK] inyectados {n_injected} fade_in=0.3 a clips con jump previo")
            print(f"     ⚠️ render_v3 debe soportar clip.fade_in (verificar antes de render)")
    else:
        print(f"\n→ Para inyectar fades: --inject-fade  (riesgo medio, verificar render_v3 support)")


if __name__ == "__main__":
    main()
