#!/bin/bash
# Entorno comun para todos los scripts del proyecto vlog-moto
export PROJECT_ROOT="/c/Users/Usuario/Videos/video"
export MUSIC_DIR="$PROJECT_ROOT/music"
export SFX_DIR="$PROJECT_ROOT/sfx"
export REFERENCE_DIR="$PROJECT_ROOT/reference"
# Per-proyecto: RAW_DIR/WORK_DIR/OUTPUT_DIR los exporta cada script desde
# projects/<viaje>/ — no hay más "scratch raíz" compartido.
# Helper si querés trabajar contra un viaje específico desde la shell:
#   export ACTIVE_PROJECT="$PROJECT_ROOT/projects/DeLaMontana_alPacifico"
#   export RAW_DIR="$ACTIVE_PROJECT/raw"
#   export WORK_DIR="$ACTIVE_PROJECT/work"
#   export OUTPUT_DIR="$ACTIVE_PROJECT/output"

export FFMPEG="/c/Users/Usuario/AppData/Local/Microsoft/WinGet/Packages/yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-N-124279-g0f6ba39122-win64-gpl/bin/ffmpeg.exe"
export FFPROBE="/c/Users/Usuario/AppData/Local/Microsoft/WinGet/Packages/yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-N-124279-g0f6ba39122-win64-gpl/bin/ffprobe.exe"
export YTDLP="/c/Users/Usuario/AppData/Local/Microsoft/WinGet/Packages/yt-dlp.yt-dlp_Microsoft.Winget.Source_8wekyb3d8bbwe/yt-dlp.exe"

export PATH="$(dirname $FFMPEG):$(dirname $YTDLP):$PATH"
