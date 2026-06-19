"""Genera un .cube a intensidad reducida: new = (1-S)*identidad + S*lut.
Matematicamente identico a aplicar el LUT y hacer blend=all_opacity=S sobre el original.
Generico: cualquier .cube, cualquier strength.

Uso:
  python scripts/blend_lut.py <cube_in> <strength 0..1> [cube_out]
  ej: python scripts/blend_lut.py reference/luts/yecoCR_Orange_and_teal.cube 0.65
      -> reference/luts/yecoCR_Orange_and_teal_s065.cube
"""
import sys
from pathlib import Path

def main():
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    cube_in = Path(sys.argv[1]); S = float(sys.argv[2])
    out = Path(sys.argv[3]) if len(sys.argv) > 3 else cube_in.with_name(
        f"{cube_in.stem}_s{int(round(S*100)):03d}.cube")
    lines = cube_in.read_text(encoding="utf-8").splitlines()
    N = None; header = []; data = []
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith("#"):
            header.append(ln); continue
        up = s.upper()
        if up.startswith("LUT_3D_SIZE"):
            N = int(s.split()[-1]); header.append(ln); continue
        if up.startswith(("TITLE", "DOMAIN_MIN", "DOMAIN_MAX", "LUT_1D_SIZE")):
            header.append(ln); continue
        parts = s.split()
        if len(parts) == 3:
            try:
                data.append(tuple(float(x) for x in parts)); continue
            except ValueError:
                pass
        header.append(ln)
    if N is None:
        sys.exit("[ERR] no LUT_3D_SIZE en el cube")
    if len(data) != N**3:
        sys.exit(f"[ERR] esperaba {N**3} filas, encontre {len(data)}")
    den = N - 1
    blended = []
    for i, (R, G, B) in enumerate(data):
        # red varia mas rapido (orden estandar .cube)
        r = (i % N) / den
        g = ((i // N) % N) / den
        b = ((i // (N * N)) % N) / den
        blended.append((
            (1 - S) * r + S * R,
            (1 - S) * g + S * G,
            (1 - S) * b + S * B,
        ))
    with open(out, "w", encoding="utf-8") as f:
        for h in header:
            f.write(h + "\n")
        for (R, G, B) in blended:
            f.write(f"{R:.6f} {G:.6f} {B:.6f}\n")
    print(f"[OK] {out}  (strength={S}, size={N})")

if __name__ == "__main__":
    main()
