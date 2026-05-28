r"""Plan de multi-LUT por chapter mood (graduación secundaria).

Por qué importa: un LUT único (Orange & Teal) para todo el video se
siente plano. Sinewan/Itchy Boots usan secondary grading distinto
según mood: cueva fría · atardecer cálido · drama desaturado.

ESTADO: render_v3 hoy NO soporta multi-LUT por chapter (1 LUT global).
Este script GENERA EL PLAN — asigna `chapter.lut` field — y reporta
las modificaciones necesarias para extender render_v3.

Mapping mood → LUT (asume archivos en reference/luts/):
  intro / camino / default     → yecoCR_Orange_and_teal.cube
  drama / caída / tensión      → desaturated_cool.cube       (TODO descargar)
  reveal / atardecer / mar     → warm_sunset_boost.cube      (TODO descargar)
  camping / noche              → muted_warm.cube             (TODO descargar)
  cueva / interior             → cool_teal.cube              (TODO descargar)

Uso:
  python scripts/multi_lut_per_chapter.py <viaje>             # preview
  python scripts/multi_lut_per_chapter.py <viaje> --write     # graba chapter.lut
  python scripts/multi_lut_per_chapter.py <viaje> --list-needed  # qué LUTs descargar
"""
import sys, io, json, argparse
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PROJ = Path(__file__).resolve().parent.parent
LUTS_DIR = PROJ / "reference" / "luts"
DEFAULT_LUT = "yecoCR_Orange_and_teal.cube"

MOOD_LUT_MAP = [
    (["drama", "caida", "caída", "cuidado", "tenso", "choca"],
     "desaturated_cool.cube",
     "Drama: desaturar y enfriar para incrementar tensión"),
    (["reveal", "atardecer", "mar", "playa", "cima", "destino", "vista"],
     "warm_sunset_boost.cube",
     "Reveal: warm tones + boost contrast para epic feel"),
    (["camping", "noche", "fogata", "dormir"],
     "muted_warm.cube",
     "Camping: mutear sat + warm tones para intimidad"),
    (["cueva", "interior", "tunel", "túnel"],
     "cool_teal.cube",
     "Interior: empujar cool teal para claustrofobia"),
]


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


def infer_lut(chapter_title: str) -> tuple:
    t = (chapter_title or "").lower()
    for keys, lut, reason in MOOD_LUT_MAP:
        if any(k in t for k in keys):
            return lut, reason
    return DEFAULT_LUT, "default Orange & Teal"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--list-needed", action="store_true",
                    help="Lista los LUTs sugeridos que no existen en reference/luts/")
    args = ap.parse_args()

    if args.list_needed:
        print(f"=== LUTs sugeridos en reference/luts/ ===\n")
        all_luts = set([DEFAULT_LUT] + [lut for _, lut, _ in MOOD_LUT_MAP])
        for lut in sorted(all_luts):
            exists = (LUTS_DIR / lut).exists()
            marker = "✅" if exists else "❌"
            print(f"  {marker}  {lut}")
        print(f"\nFaltantes: buscar en GitHub LUTs gratis (Lutify, FilmConvert) o crear con DaVinci.")
        return

    tl_path, tl = find_timeline(args.viaje)
    if not tl:
        print(f"[ERR] sin timeline para {args.viaje}")
        sys.exit(1)

    chapters = tl.get("chapters", [])
    if not chapters:
        print(f"[ERR] timeline sin chapters")
        sys.exit(2)

    print(f"=== Plan multi-LUT ({len(chapters)} chapters) ===\n")
    n_non_default = 0
    n_missing = 0
    for ch in chapters:
        lut, reason = infer_lut(ch.get("title", ""))
        exists = (LUTS_DIR / lut).exists()
        marker = "" if lut == DEFAULT_LUT else "🎨 "
        miss = " ❌FALTA" if not exists else ""
        print(f"  {marker}{ch.get('title','?'):<28}  → {lut}{miss}")
        print(f"      {reason}")
        if lut != DEFAULT_LUT:
            n_non_default += 1
        if not exists:
            n_missing += 1

    print(f"\nResumen: {n_non_default}/{len(chapters)} chapters con LUT custom · {n_missing} LUTs faltan en reference/luts/")

    if not args.write:
        print(f"\n(preview only — pasá --write para grabar `chapter.lut` en el timeline)")
        print(f"\n⚠️ render_v3 actual no soporta chapter.lut — usar como metadata por ahora")
        return

    for ch in chapters:
        lut, _ = infer_lut(ch.get("title", ""))
        if lut != DEFAULT_LUT:
            ch["lut"] = lut

    tl_path.write_text(json.dumps(tl, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[OK] grabado en {tl_path.relative_to(PROJ)} ({n_non_default} chapters con lut)")
    print(f"\n→ TODO: extender render_v3 para parsear chapter.lut y aplicar")
    print(f"    LUT por rango temporal de cada chapter (filter_complex con")
    print(f"    selectV expr + LUT3D condicional)")


if __name__ == "__main__":
    main()
