r"""Muestra el efective `style_profile` (global + override por viaje).

Por qué importa: `config/style_profile.yaml` es SSOT de defaults
editoriales (gap thresholds, hook score min, music volumes, etc.).
Cada viaje puede crear `projects/<viaje>/style_override.yaml` para
sobrescribir keys puntuales. Este script muestra qué efective config
aplica.

Uso:
  python scripts/show_style.py                       # global solo
  python scripts/show_style.py <viaje>               # merged con override
  python scripts/show_style.py <viaje> --section music
  python scripts/show_style.py --json
"""
import sys, io, json, argparse
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    print("[ERR] requiere PyYAML")
    sys.exit(1)

PROJ = Path(__file__).resolve().parent.parent
GLOBAL_PATH = PROJ / "config" / "style_profile.yaml"


def deep_merge(base: dict, override: dict) -> dict:
    """Merge profundo. override gana en keys conflictivas."""
    out = dict(base)
    for k, v in (override or {}).items():
        if k in out and isinstance(out[k], dict) and isinstance(v, dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def load_yaml(p: Path):
    if not p.exists():
        return None
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje", nargs="?", default=None)
    ap.add_argument("--section", default=None,
                    help="Solo mostrar una sección (ej: music, hook, pacing)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if not GLOBAL_PATH.exists():
        print(f"[ERR] no existe {GLOBAL_PATH.relative_to(PROJ)}")
        sys.exit(1)

    profile = load_yaml(GLOBAL_PATH) or {}
    override_path = None
    if args.viaje:
        override_path = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje)) / "style_override.yaml"
        if override_path.exists():
            override = load_yaml(override_path) or {}
            profile = deep_merge(profile, override)

    if args.section:
        profile = {args.section: profile.get(args.section)}

    if args.json:
        print(json.dumps(profile, indent=2, ensure_ascii=False, default=str))
        return

    src_label = f"global"
    if args.viaje:
        if override_path and override_path.exists():
            src_label = f"global + projects/{args.viaje}/style_override.yaml"
        else:
            src_label = f"global (no override for {args.viaje})"

    print(f"=== Style profile efective ({src_label}) ===\n")
    print(yaml.safe_dump(profile, allow_unicode=True, sort_keys=False, width=100))

    if not args.viaje:
        print(f"💡 Override por viaje: crear projects/<viaje>/style_override.yaml")
        print(f"   con las keys a cambiar (merge profundo).")


if __name__ == "__main__":
    main()
