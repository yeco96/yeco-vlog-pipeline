"""Limpia el workspace para arrancar un nuevo proyecto.
Mueve raw/, work/, output/ del viaje actual a projects/<nombre>/ como backup.
Crea estructura limpia para el nuevo proyecto.

Uso:
    python cleanup_workspace.py "nombre_viaje_anterior"
"""
import os, sys, shutil, io
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

if len(sys.argv) < 2:
    print("Uso: python cleanup_workspace.py 'nombre_viaje_anterior'")
    print("     Mueve raw/, work/, output/ actual a projects/<nombre>/")
    sys.exit(1)

nombre = sys.argv[1].lower().replace(" ", "_")
ROOT = Path(r"C:\Users\Usuario\Videos\video")
DEST = ROOT / "projects" / nombre

if DEST.exists():
    print(f"[ERR] Ya existe: {DEST}")
    print("Borralo manualmente o usa otro nombre")
    sys.exit(1)

# Crear destino
DEST.mkdir(parents=True)

# Mover carpetas
moves = ["raw", "work", "output"]
for sub in moves:
    src = ROOT / sub
    dst = DEST / sub
    if src.exists():
        try:
            shutil.move(str(src), str(dst))
            print(f"  ✓ moved: {src} -> {dst}")
        except Exception as e:
            print(f"  ❌ error moving {src}: {e}")

# Re-crear estructura limpia
for sub in moves:
    (ROOT / sub).mkdir(exist_ok=True)
    print(f"  ✓ recreated empty: {ROOT/sub}")

# Resumen
print()
print(f"✅ Backup completo en: {DEST}")
print()
print("Próximo paso:")
print(f"  1. Copiar clips nuevos a: {ROOT}/raw/")
print(f"  2. Copiar template anotación: cp seed/templates/clip_annotation.yaml clip_annotation.yaml")
print(f"  3. Decir a Claude: 'Aplica el pipeline para el nuevo viaje'")
