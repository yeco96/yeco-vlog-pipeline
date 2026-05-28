# 00 · Setup desde cero — instalación completa

Guía paso a paso para instalar TODO desde una Windows en blanco. Si ya tenés el entorno funcionando, podés saltar a `COMO_HACER_UN_VIDEO.md` (master playbook).

## 🎯 Resultado esperado al terminar este doc

Tener funcionando en `C:\Users\Usuario\Videos\video\`:
- ffmpeg + ffprobe
- yt-dlp
- Python 3.12 + venv
- 8 librerías Python (whisper, opencv, librosa, etc)
- Fonts (BebasNeue + Anton)
- LUT del canal (yecoCR_Orange_and_teal.cube)
- Música base (12 tracks Pixabay)
- Estructura de carpetas

## 📋 Prerequisitos

- Windows 10/11
- Cuenta admin (para instalar software)
- Conexión internet (~3 GB de descargas totales)
- Espacio en disco: mínimo 50 GB libre

## 1️⃣ Instalar Python 3.12

```powershell
# Descargar desde python.org o:
winget install Python.Python.3.12

# Verificar:
python --version
# Debe decir: Python 3.12.x
```

**Importante**: marcar "Add Python to PATH" durante instalación.

## 2️⃣ Instalar ffmpeg + yt-dlp

```bash
# ffmpeg (versión completa con codecs)
winget install --id=Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements

# yt-dlp (incluye su propio ffmpeg bundle como fallback)
winget install --id=yt-dlp.yt-dlp -e --accept-source-agreements --accept-package-agreements
```

**Path típico tras instalar**:
- ffmpeg: `C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-XXXXXX-win64-gpl\bin\ffmpeg.exe`
- yt-dlp: `C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.yt-dlp_Microsoft.Winget.Source_8wekyb3d8bbwe\yt-dlp.exe`

**Si los paths cambian**: actualizar `scripts/env.sh` con las rutas nuevas.

## 3️⃣ Crear estructura de carpetas

```bash
cd C:/Users/Usuario/Videos/video

mkdir -p raw work output music reference/fonts reference/luts reference/branding reference/videos scripts projects
```

Resultado:
```
C:/Users/Usuario/Videos/video/
├── raw/                ← input clips GoPro
├── work/               ← intermedios
├── output/             ← entregables
├── music/              ← tracks royalty-free
├── reference/
│   ├── fonts/          ← TTFs
│   ├── luts/           ← .cube color grade
│   ├── branding/       ← logo canal
│   └── videos/         ← samples del canal usuario
├── scripts/            ← scripts del seed (puede copiarse del seed)
└── projects/           ← backups de viajes pasados
```

## 4️⃣ Crear Python venv + instalar paquetes

```bash
cd C:/Users/Usuario/Videos/video

# Crear venv
python -m venv .venv

# Activar (bash/MSYS)
source .venv/Scripts/activate

# Verificar:
which python
# Debe decir: C:/Users/Usuario/Videos/video/.venv/Scripts/python.exe

# Upgrade pip
python -m pip install --upgrade pip

# Instalar paquetes (en orden recomendado)
pip install faster-whisper           # transcripción
pip install scenedetect              # scene detection
pip install opencv-python            # CV
pip install numpy                    # array math
pip install Pillow                   # thumbnails
pip install folium                   # mapas
pip install gopro-overlay            # GPS extraction
pip install librosa                  # audio analysis (para auto_detect_peaks)
pip install matplotlib               # waveform plots
```

O en una sola línea:
```bash
pip install faster-whisper scenedetect opencv-python numpy Pillow folium gopro-overlay librosa matplotlib
```

**Tiempo estimado**: ~10-15 min (descarga ~500 MB de wheels).

**Verificación**:
```bash
python -c "import faster_whisper, cv2, librosa, folium; print('OK')"
# Debe decir: OK
```

## 5️⃣ Descargar fonts

```bash
cd C:/Users/Usuario/Videos/video/reference/fonts

# Bebas Neue (títulos)
curl -sL -o BebasNeue-Regular.ttf "https://github.com/google/fonts/raw/main/ofl/bebasneue/BebasNeue-Regular.ttf"

# Anton (subtítulos)
curl -sL -o Anton-Regular.ttf "https://github.com/google/fonts/raw/main/ofl/anton/Anton-Regular.ttf"

# Verificar
ls -lh
# Debe haber 2 archivos .ttf
```

⚠️ **NO descargar Montserrat-Bold** — falla en algunas versiones de Pillow (variable font issue).

## 6️⃣ LUT del canal

El LUT `yecoCR_Orange_and_teal.cube` (5.7 MB) NO se puede recrear si se pierde. Si ya lo tenés:

```bash
# Verificar
ls -lh C:/Users/Usuario/Videos/video/reference/luts/yecoCR_Orange_and_teal.cube
```

Si no lo tenés:
- Buscar en backups antiguos
- Como fallback temporal, generar uno básico:
  ```bash
  # NO ideal pero funcional
  curl -sL -o reference/luts/cinematic_basic.cube "https://www.example.com/free-cinematic-lut.cube"
  ```
- Eventualmente conseguir uno cinematográfico real

## 7️⃣ Descargar logo del canal

```bash
cd C:/Users/Usuario/Videos/video/reference/branding

# Vía yt-dlp del canal
yt-dlp --write-thumbnail --skip-download --playlist-items 0 \
  -o "channel.%(ext)s" \
  "https://www.youtube.com/@yecoCR"

ls
# Debe aparecer: channel.jpg
```

## 8️⃣ Descargar música base (12 tracks Pixabay)

```bash
cd C:/Users/Usuario/Videos/video

# Activar venv si no está
source .venv/Scripts/activate

# Correr el descargador automático
python scripts/download_music_v3.py

# Verificar: deben aparecer ~12 .mp3 en music/
ls -lh music/
```

**Tracks que deberías tener** (~37 MB total):
- `01_intro_adventure.mp3`
- `02_epic_climax.mp3`
- `03_scenic_inspiration.mp3`
- `04_midtempo_background.mp3`
- `05_main_alive.mp3`
- `06_epic_adventure.mp3`
- `07_caida_dramatic.mp3`
- `09_reveal_mar.mp3`
- `11_camping_ambient.mp3`
- `12_regreso_reflective.mp3`

Si faltan, se pueden bajar después con yt-dlp + impersonate flag (ver `04_TROUBLESHOOTING.md`).

## 9️⃣ Copiar scripts del seed al working directory

```bash
cp -r C:/Users/Usuario/Videos/video/scripts/* C:/Users/Usuario/Videos/video/scripts/

# Verificar
ls C:/Users/Usuario/Videos/video/scripts/
# Deben aparecer 55+ archivos .py + env.sh (índice completo en COMO_HACER_UN_VIDEO.md)
```

## 🔟 Configurar env.sh (paths)

Editar `scripts/env.sh` y verificar que las rutas a ffmpeg, ffprobe, yt-dlp matcheen tu sistema:

```bash
#!/bin/bash
export PROJECT_ROOT="/c/Users/Usuario/Videos/video"
export RAW_DIR="$PROJECT_ROOT/raw"
export WORK_DIR="$PROJECT_ROOT/work"
export OUTPUT_DIR="$PROJECT_ROOT/output"
export MUSIC_DIR="$PROJECT_ROOT/music"
export REFERENCE_DIR="$PROJECT_ROOT/reference"

# Actualizar estos paths si la versión de ffmpeg cambia:
export FFMPEG="/c/Users/Usuario/AppData/Local/Microsoft/WinGet/Packages/yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-N-XXXXX/bin/ffmpeg.exe"
export FFPROBE="/c/Users/Usuario/AppData/Local/Microsoft/WinGet/Packages/yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-N-XXXXX/bin/ffprobe.exe"
export YTDLP="/c/Users/Usuario/AppData/Local/Microsoft/WinGet/Packages/yt-dlp.yt-dlp_Microsoft.Winget.Source_8wekyb3d8bbwe/yt-dlp.exe"

export PATH="$(dirname $FFMPEG):$(dirname $YTDLP):$PATH"
```

**Cómo encontrar el path real de ffmpeg tras winget install**:
```bash
find C:/Users/Usuario/AppData/Local/Microsoft/WinGet -name "ffmpeg.exe" 2>/dev/null
```

## ✅ Verificación final del setup

Correr este checklist:

```bash
cd C:/Users/Usuario/Videos/video
source .venv/Scripts/activate

# 1. Python OK
python --version
# Python 3.12.x

# 2. ffmpeg OK
source scripts/env.sh
"$FFMPEG" -version | head -1
# ffmpeg version N-XXXXX

# 3. yt-dlp OK
"$YTDLP" --version
# 2026.XX.XX o similar

# 4. Whisper OK
python -c "from faster_whisper import WhisperModel; print('whisper OK')"
# whisper OK

# 5. Estructura OK
ls -d raw work output music reference scripts projects
# debe listar las 7 carpetas sin errores

# 6. Fonts OK
ls reference/fonts/*.ttf
# debe listar BebasNeue-Regular.ttf + Anton-Regular.ttf

# 7. LUT OK
ls reference/luts/*.cube
# debe listar yecoCR_Orange_and_teal.cube

# 8. Logo OK
ls reference/branding/channel.*
# debe listar channel.jpg (o .png/.webp)

# 9. Música OK
ls music/*.mp3 | wc -l
# debe ser >= 8

# 10. Scripts OK
ls scripts/*.py | wc -l
# debe ser >= 22
```

Si los 10 checks pasan ✅ → estás listo para producir tu primer video.

## 🚀 Próximo paso

Ahora vas a `COMO_HACER_UN_VIDEO.md` (master playbook) para entender el workflow, o directamente:

```bash
# Crear primer proyecto
python scripts/new_project.py "mi_primer_viaje"
```

## 🆘 Si algo falla en setup

Ver `04_TROUBLESHOOTING.md` para errores conocidos. Top 3 más comunes:

1. **`pip install` falla con "file in use"** → Cerrar VSCode/IDE/cualquier app de Python, retry
2. **ffmpeg path no encontrado** → buscar con `find` (comando arriba) y actualizar `env.sh`
3. **`yt-dlp` no baja de Pixabay** → agregar `--extractor-args "generic:impersonate"`

## 📦 Setup desatendido (script automático)

Para automatizar todo lo de arriba en una sola pasada:

```bash
python scripts/setup_environment.py
```

(Ver siguiente archivo)
