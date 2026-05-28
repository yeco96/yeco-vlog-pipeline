#!/bin/bash
# Entorno comun para todos los scripts del proyecto vlog-moto
export PROJECT_ROOT="/c/Users/Usuario/Videos/video"
export RAW_DIR="$PROJECT_ROOT/raw_videos"
export WORK_DIR="$PROJECT_ROOT/work"
export OUTPUT_DIR="$PROJECT_ROOT/output"
export MUSIC_DIR="$PROJECT_ROOT/music"
export REFERENCE_DIR="$PROJECT_ROOT/reference"

export FFMPEG="/c/Users/Usuario/AppData/Local/Microsoft/WinGet/Packages/yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-N-124279-g0f6ba39122-win64-gpl/bin/ffmpeg.exe"
export FFPROBE="/c/Users/Usuario/AppData/Local/Microsoft/WinGet/Packages/yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-N-124279-g0f6ba39122-win64-gpl/bin/ffprobe.exe"
export YTDLP="/c/Users/Usuario/AppData/Local/Microsoft/WinGet/Packages/yt-dlp.yt-dlp_Microsoft.Winget.Source_8wekyb3d8bbwe/yt-dlp.exe"

export PATH="$(dirname $FFMPEG):$(dirname $YTDLP):$PATH"
