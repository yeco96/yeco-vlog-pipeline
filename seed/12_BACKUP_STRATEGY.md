# 12 · Backup Strategy

**El peor escenario**: borrás 6 meses de raw footage por accidente. NO QUE TE PASE.

## 🎯 Regla 3-2-1 (estándar industria)

Para CADA viaje importante:
- **3 copias** de los datos
- **En 2 medios diferentes** (disco interno + disco externo / disco + cloud)
- **1 copia offsite** (otra ubicación física o cloud)

## 💾 Setup recomendado

### Tier 1: Working drive (rápido)
- **Disco**: SSD interno PC (donde trabajás día a día)
- **Contenido**: raw/, work/, output/ del proyecto activo
- **Riesgo**: si SSD muere, perdés todo el proyecto activo

### Tier 2: Local backup (medio)
- **Disco**: SSD externo USB-C 1-2TB
- **Contenido**: copia completa de raw/ y output/ DESPUÉS del viaje
- **Frecuencia**: hacer backup el mismo día que descargás de la GoPro
- **Riesgo**: ladrón se lleva tanto PC como SSD

### Tier 3: Offsite / Cloud (lento pero seguro)
- **Opción A**: Google Drive / OneDrive / Dropbox — solo output/ final (no raw, muy pesado)
- **Opción B**: Disco externo en casa de familia/amigo
- **Opción C**: Backblaze (mejor para video, $7/mes ilimitado)
- **Frecuencia**: subir output final + archivar raw cada mes

## 📋 Workflow concreto recomendado

### Día del viaje (al volver)
```bash
# 1. Descargar SD card a working drive
mkdir C:/Users/Usuario/Videos/video/raw_nuevo_viaje
# Copia con check de integridad
robocopy E:\DCIM\100GOPRO C:\Users\Usuario\Videos\video\raw_nuevo_viaje *.MP4 /MIR

# 2. Backup a SSD externo INMEDIATAMENTE
robocopy C:\Users\Usuario\Videos\video\raw_nuevo_viaje D:\backup_yecoCR\<nombre_viaje>\raw *.MP4 /MIR /XO

# 3. Verificar count + size match
echo "Source:"
ls C:\Users\Usuario\Videos\video\raw_nuevo_viaje | wc -l
echo "Backup:"
ls D:\backup_yecoCR\<nombre_viaje>\raw | wc -l

# 4. SOLO si match → formatear SD card para próximo viaje
# (NUNCA antes)
```

### Post-producción
```bash
# Cuando termines la edición y tengas v3 final:
robocopy C:\Users\Usuario\Videos\video\output D:\backup_yecoCR\<nombre_viaje>\output /MIR

# Subir output a cloud:
# - vlog final mp4
# - thumbnail
# - srt
# - description.txt
# (NO subir raw a cloud, muy pesado)
```

### Archivo mensual
```bash
# Una vez al mes, archivar viaje completo:
# 1. Comprimir raw + work como zip (opcional, ahorra espacio)
# 2. Mover a archivo cold storage (disco que NO uses día a día)
# 3. Liberar espacio en working drive
```

## 🚨 Recovery checklist (si pasa lo peor)

### Si SSD interno falla
1. Recuperar de SSD externo (Tier 2)
2. Si no, recuperar de cloud/offsite (Tier 3)
3. Si solo tenés output final → no podés re-editar pero al menos tenés el video

### Si SD card se corrompe (pasa)
1. NO formatear inmediatamente
2. Usar **PhotoRec** o **R-Studio** (gratis) para recovery
3. GoPro files tienen header reconocible, alta tasa de recovery
4. SÓLO formatear DESPUÉS de confirmar recovery completo

### Si GoPro graba mal (file corrupto)
1. Probar abrir con **VLC** (más permisivo que Quicktime)
2. Si reproduce: re-encode con ffmpeg:
```bash
ffmpeg -i broken.mp4 -c copy -map 0 -ignore_unknown fixed.mp4
```
3. Si no: usar **untrunc** (utility de github) para repair MP4 headers

## 📦 Qué backupear y qué NO

### SÍ backup (importante)
- ✅ **raw/** — todo el material original (sin esto no se puede re-editar)
- ✅ **output/** — todos los outputs finales
- ✅ **work/timeline_v3.json** — el guion editorial
- ✅ **clip_annotation.yaml** — tu anotación (irrecuperable si la pierdes)
- ✅ **work/transcripts_v3/** — re-transcribir es lento (~30 min)
- ✅ **work/gpx/** — opcional (re-extraer es rápido)

### NO backup (recuperable / pesado)
- ❌ **work/orient_frames/** — re-generable con extract_samples.py
- ❌ **work/samples_raw/** — re-generable
- ❌ **work/preview/** — re-generable
- ❌ **work/thumb_*/** — re-generable
- ❌ **work/filter_complex_v3.txt** — temporal del render

## 💰 Costos backup recomendados

| Solución | Costo | Capacidad | Notas |
|---|---|---|---|
| SSD externo Samsung T7 2TB | ~$130 | 2TB | One-time. Suficiente para 20+ viajes |
| Backblaze | $7/mes | Ilimitado | Solo cloud, lento subida primera vez |
| Google Drive 200GB | $30/año | 200GB | Solo outputs finales |
| Disco WD My Passport 5TB | $130 | 5TB | Para archivo cold storage |

**Recomendación práctica**:
- $130 SSD externo (uso diario)
- $130 disco grande (archivo en casa familia, offsite)
- Total ~$260 one-time → cubre años de viajes

## 🔄 Schedule recomendado

### Diariamente
- Descargar SD card a working drive
- Backup a SSD externo

### Semanalmente
- Verificar SSD externo está funcionando (mount + check files)

### Mensualmente
- Mover viajes terminados (>1 mes) a cold storage
- Liberar espacio en working drive
- Test recovery: abrir aleatoriamente 1 archivo de backup para confirmar integridad

### Anualmente
- Reemplazar SSD externo cada 5 años (deterioro)
- Reemplazar disco cold storage cada 5-10 años
- Test recovery completo: simular pérdida y recuperar

## 📝 Bonus: file naming convention

Para que años después puedas encontrar lo que necesitás:

```
D:\backup_yecoCR\
├── 2026-04_los_santos_quepos\
│   ├── raw\
│   │   └── (los .MP4 originales con nombre GoPro)
│   ├── output\
│   │   ├── vlog_v3_LosSantosQuepos_2026-04.mp4
│   │   ├── vlog_v3_LosSantosQuepos_2026-04.srt
│   │   ├── shorts_2026-04.mp4
│   │   ├── thumbnail_2026-04.jpg
│   │   └── description_2026-04.txt
│   ├── meta\
│   │   ├── timeline_v3.json
│   │   ├── clip_annotation.yaml
│   │   └── transcripts_v3.zip
│   └── README.md  ← qué viaje fue, notas, fecha
├── 2026-06_nicoya_loop\
│   └── ...
└── ARCHIVE_INDEX.md  ← lista de todos los viajes archivados
```

## 🎁 Bonus: ARCHIVE_INDEX.md template

```markdown
# Yeco CR — Archive Index

| Fecha | Viaje | Ruta | Carpeta | YouTube |
|---|---|---|---|---|
| 2026-04 | Los Santos → Quepos | Tarrazú-Puriscal-Quepos | 2026-04_los_santos_quepos/ | [link] |
| 2026-06 | Nicoya Loop | Tarrazú-Nicoya-Tamarindo-Tarrazú | 2026-06_nicoya_loop/ | [link] |
| ... | ... | ... | ... | ... |
```

Mantenelo actualizado. En 5 años vas a tener 50+ viajes y querer encontrar "ese de Cerro Chirripó del 2027".
