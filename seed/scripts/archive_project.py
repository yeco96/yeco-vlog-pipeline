"""Archiva un proyecto terminado para liberar espacio en el working dir.
Mueve raw/, work/, output/ del proyecto a projects/<nombre>/

Uso:
    python archive_project.py "nombre_viaje"
    python archive_project.py "nombre_viaje" --compress  # también zip de raw/
"""
import os, sys, shutil, zipfile, io
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

if len(sys.argv) < 2:
    print("Uso: python archive_project.py 'nombre_viaje' [--compress]")
    sys.exit(1)

nombre = sys.argv[1].lower().replace(" ", "_")
compress = "--compress" in sys.argv

ROOT = Path(r"C:\Users\Usuario\Videos\video")
DEST = ROOT / "projects" / nombre

if DEST.exists():
    print(f"[ERR] Ya existe: {DEST}")
    sys.exit(1)

DEST.mkdir(parents=True)

# Mover
moves = ["raw", "work", "output"]
total_size = 0
for sub in moves:
    src = ROOT / sub
    if src.exists():
        try:
            sz = sum(f.stat().st_size for f in src.rglob('*') if f.is_file())
            total_size += sz
            shutil.move(str(src), str(DEST / sub))
            print(f"  ✓ moved: {sub} ({sz/1024/1024:.1f} MB)")
        except Exception as e:
            print(f"  ❌ {sub}: {e}")

# Comprimir raw si --compress (raw es lo más pesado)
if compress and (DEST / "raw").exists():
    print(f"\nComprimiendo raw/ a zip...")
    zip_path = DEST / "raw.zip"
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_STORED) as zf:
        for f in (DEST / "raw").rglob("*"):
            if f.is_file():
                zf.write(f, f.relative_to(DEST / "raw"))
    raw_sz = zip_path.stat().st_size / 1024 / 1024
    print(f"  ✓ raw.zip: {raw_sz:.1f} MB")
    # Borrar raw original
    shutil.rmtree(DEST / "raw")
    print(f"  ✓ raw/ original borrado (datos están en zip)")

# Crear README del archivo
readme = f"""# Archive: {nombre}

Archivado el: {Path(__file__).stat().st_mtime}
Tamaño total: {total_size/1024/1024/1024:.2f} GB

## Contenido
- `raw/` o `raw.zip` — clips originales GoPro
- `work/` — intermedios (transcripts, gpx, contact sheets)
- `output/` — entregables finales (.mp4, .srt, .jpg)

## Cómo restaurar
```bash
# Mover de vuelta al working dir (sobrescribe lo actual!)
mv raw work output {ROOT}/
```

## Cómo re-editar
1. Restaurar a working dir (ver arriba)
2. Decir a Claude: "Re-edit del viaje {nombre}, hay un timeline_v3.json en work/"
"""
(DEST / "README.md").write_text(readme, encoding='utf-8')

# Recrear estructura limpia para próximo proyecto
for sub in moves:
    (ROOT / sub).mkdir(exist_ok=True)

print()
print(f"✅ Archivado en: {DEST}")
print(f"   Total: {total_size/1024/1024/1024:.2f} GB")
print()
print("Working dir limpio. Listo para próximo viaje.")
