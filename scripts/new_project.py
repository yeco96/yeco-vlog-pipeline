r"""Bootstrap de un nuevo proyecto de vlog. Crea estructura, copia templates,
genera checklist con que inputs faltan.

Uso:
    python new_project.py "nombre_viaje"

Output:
    C:\Users\Usuario\Videos\video\projects\<nombre_viaje>\
        raw/                  -> copiar clips aqui
        work/                 -> se llena con intermedios
        output/               -> se llena con entregables
        clip_annotation.yaml  -> plantilla a llenar
        STATUS.md             -> checklist de progreso
"""
import sys, os, shutil, json, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from pathlib import Path
from datetime import datetime

if len(sys.argv) < 2:
    print("Uso: python new_project.py <nombre_viaje>")
    print("Ejemplo: python new_project.py 'nicoya_loop_2026'")
    sys.exit(1)

nombre = sys.argv[1].lower().replace(" ", "_")
ROOT = Path(r"C:\Users\Usuario\Videos\video")
SEED = ROOT / "seed"
PROJECTS = ROOT / "projects"
PROJ = PROJECTS / nombre

if PROJ.exists():
    print(f"[ERR] Ya existe: {PROJ}")
    print("Borralo manualmente o usa otro nombre.")
    sys.exit(1)

# Crear estructura
for sub in ["raw", "work", "output"]:
    (PROJ / sub).mkdir(parents=True)

# Copiar templates
shutil.copy(SEED / "templates" / "clip_annotation.yaml", PROJ / "clip_annotation.yaml")
shutil.copy(SEED / "templates" / "timeline_skeleton.json", PROJ / "work" / "timeline_v3.json")

# Generar STATUS.md
status_content = f"""# 📊 Status — {nombre}

Proyecto creado: {datetime.now().strftime("%Y-%m-%d %H:%M")}

## ✅ Checklist

### Fase 1 — Insumos
- [ ] Copiar clips GoPro raw a `raw/`
- [ ] Llenar `clip_annotation.yaml` con anotación clip-por-clip
- [ ] Confirmar uso de preferencias estándar (`../../seed/02_PREFERENCES.md`)

### Fase 2-4 — Análisis (automático)
- [ ] `inventory.py` → `work/inventory.json`
- [ ] `detect_rotation.py` + `detect_orientation_cv.py` → `work/orientation_final.json`
- [ ] `build_contact_sheet.py` → validar `work/contact_sheet_orientation.jpg`
- [ ] `whisper_batch.py` (modelo medium) → `work/transcripts/`
- [ ] `extract_gps_batch.py` → `work/gps_track.json`
- [ ] `geocode_route.py` → `work/geocode.json`
- [ ] `build_route_map.py` → `work/route_map.html`
- [ ] `build_script.py` → `work/script_analysis.json`

### Fase 4 — Re-transcripción selectiva
- [ ] Identificar clips críticos donde medium falló
- [ ] `whisper_retranscribe_largev3.py` sobre esos → `work/transcripts_v3/`

### Fase 5 — Diseño narrativo
- [ ] Cross-referenciar anotaciones con transcripts (`cross_reference_transcripts.py`)
- [ ] Proponer guion (default: C+ Documental)
- [ ] Definir Question Hook
- [ ] Validar capítulos + timestamps

### Fase 7 — Assets
- [ ] Verificar música en `../../music/` (reusable)
- [ ] Bajar tracks nuevos si hace falta (`download_music_v3.py`)
- [ ] SFX pack (whoosh, motor rev de tus clips, impact)
- [ ] Thumbnail variants (`generate_thumbnail_variants.py`)

### Fase 8 — Render
- [ ] Llenar `work/timeline_v3.json` (basado en skeleton)
- [ ] `render_v3.py work/timeline_v3.json` → `output/vlog_v3_<nombre>.mp4`
- [ ] `generate_srt.py` → `output/vlog_v3_<nombre>.srt`
- [ ] Render Shorts (timeline mini + conversión vertical)
- [ ] `generate_final_thumbnail.py` → `output/thumbnail.jpg`
- [ ] `generate_youtube_description.py` → `output/youtube_description.txt`

### Fase 9 — Validación
- [ ] Sample frames del .mp4 final
- [ ] Verificar orientación de todos los segmentos
- [ ] Escuchar audio sample
- [ ] Si OK → subir a YouTube
- [ ] Si feedback → iteración (editar timeline_v3.json + re-render)

## 📁 Estructura

```
{PROJ}/
├── raw/                        ← clips GoPro originales
├── work/                       ← intermedios (transcripts, gpx, contact sheets)
├── output/                     ← entregables finales
├── clip_annotation.yaml        ← anotaciones del usuario
└── STATUS.md                   ← (este archivo)
```

## 🎯 Para invocar a Claude

```
"Aplica el pipeline del seed sobre projects/{nombre}.
Las anotaciones están en clip_annotation.yaml.
Sigue las preferencias guardadas."
```
"""
(PROJ / "STATUS.md").write_text(status_content, encoding='utf-8')

# Resumen
print(f"✅ Proyecto creado: {PROJ}")
print()
print("Próximos pasos:")
print(f"  1. Copiá tus clips GoPro a: {PROJ}/raw/")
print(f"  2. Editá: {PROJ}/clip_annotation.yaml")
print(f"  3. Decime a Claude: 'Aplica el pipeline del seed sobre projects/{nombre}'")
print()
print(f"Status checklist: {PROJ}/STATUS.md")
