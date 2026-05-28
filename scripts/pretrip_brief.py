r"""Genera `projects/<viaje>/pretrip_brief.md` a partir del template.

Por qué: la Fase PRE del playbook (ver docs/COMO_HACER_UN_VIDEO.md) obliga
a definir ANTES de filmar la pregunta narrativa que se planta en el cold
open y se responde al final. Patrón Sinewan / Itchy Boots: hook + callback
= espina narrativa. Sin esto el vlog se queda en "qué bonito el camino".

Uso:
  python scripts/pretrip_brief.py <viaje>
  python scripts/pretrip_brief.py <viaje> --force         # overwrite
  python scripts/pretrip_brief.py <viaje> --ruta "Tarrazú → Quepos" \
      --km 234 --fecha 2026-06-15 --riders "Yeco,Deiby"

Si el proyecto no existe aún, se crea via `new_project.py` antes.
"""
import sys, io, argparse, shutil, subprocess
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PROJ = Path(__file__).resolve().parent.parent
TEMPLATE = PROJ / "templates" / "pretrip_brief.md"


def ensure_project(viaje: str) -> Path:
    pdir = PROJ / "projects" / viaje
    if pdir.exists():
        return pdir
    print(f"[INFO] Proyecto {viaje} no existe — corriendo new_project.py")
    r = subprocess.run([sys.executable, str(PROJ / "scripts" / "new_project.py"), viaje])
    if r.returncode != 0:
        print(f"[ERR] new_project.py falló (exit {r.returncode})")
        sys.exit(1)
    return pdir


def fill_template(text: str, ctx: dict) -> str:
    """Reemplazo seguro de placeholders <CLAVE> sin tocar texto humano."""
    out = text
    out = out.replace("<NOMBRE_VIAJE>", ctx.get("viaje", "TBD"))
    out = out.replace("<YYYY-MM-DD>", ctx.get("fecha", "TBD"))
    out = out.replace("<Origen → waypoints → destino>", ctx.get("ruta", "TBD"))
    out = out.replace("<N>", str(ctx.get("km", "TBD")))
    out = out.replace("<Yeco, ...>", ctx.get("riders", "Yeco"))
    out = out.replace("<CRF250L, ...>", ctx.get("motos", "CRF250L"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje", help="Nombre del directorio en projects/")
    ap.add_argument("--force", action="store_true", help="Overwrite si existe")
    ap.add_argument("--ruta", default=None, help="Ruta resumen: 'A → B → C'")
    ap.add_argument("--km", default=None, type=int, help="Km estimados")
    ap.add_argument("--fecha", default=None, help="YYYY-MM-DD")
    ap.add_argument("--riders", default=None, help="Lista coma-sep, ej 'Yeco,Deiby'")
    ap.add_argument("--motos", default=None, help="Lista coma-sep, ej 'CRF250L,CRF230'")
    args = ap.parse_args()

    if not TEMPLATE.exists():
        print(f"[ERR] Template no existe: {TEMPLATE}")
        sys.exit(1)

    pdir = ensure_project(args.viaje)
    target = pdir / "pretrip_brief.md"

    if target.exists() and not args.force:
        print(f"[SKIP] Ya existe {target}. Usa --force para overwrite.")
        sys.exit(0)

    ctx = {
        "viaje": args.viaje,
        "ruta": args.ruta,
        "km": args.km,
        "fecha": args.fecha,
        "riders": args.riders,
        "motos": args.motos,
    }
    ctx = {k: v for k, v in ctx.items() if v is not None}

    text = TEMPLATE.read_text(encoding="utf-8")
    text = fill_template(text, ctx)

    target.write_text(text, encoding="utf-8")
    print(f"[OK] {target.relative_to(PROJ)}")
    print()
    print("Siguiente paso: llenar las 7 secciones (especialmente §1 La pregunta).")
    print(f"Cuando vuelvas del viaje, esa pregunta entra como cold open en el timeline.")


if __name__ == "__main__":
    main()
