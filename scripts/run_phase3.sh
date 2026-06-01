#!/usr/bin/env bash
# Fase 3 — análisis ampliado de un viaje.
#
# Corre los 14 scripts canonical de Fase 3 en orden sobre un proyecto.
# Genérico: cualquier viaje. CPU-pesado (~60-90 min, dominado por whisper).
#
# Uso:
#   bash scripts/run_phase3.sh <project_slug>
#
# Ejemplos:
#   bash scripts/run_phase3.sh poas_v3
#   bash scripts/run_phase3.sh providencia_v3
#
# Logs:
#   projects/<slug>/work/_tmp/phase3.log
#
# Outputs esperados (en projects/<slug>/work/):
#   inventory.json, rotation.json, orientation_*.json,
#   gps_track.json, geocode.json, route_map.html,
#   transcripts/, intensity_master.json, adrenaline.json,
#   cinematic.json, story.json,
#   vertical_candidates.json, human_moments.json, risky_audio.json

set -e

if [ -z "$1" ]; then
  echo "Uso: bash scripts/run_phase3.sh <project_slug>"
  echo "Ej:  bash scripts/run_phase3.sh poas_v3"
  exit 1
fi

SLUG="$1"
ROOT="C:/Users/Usuario/Videos/video"
PROJ="$ROOT/projects/$SLUG"
LOG="$PROJ/work/_tmp/phase3.log"
VENV="$ROOT/.venv/Scripts/python.exe"

if [ ! -d "$PROJ" ]; then
  echo "[ERR] Proyecto no existe: $PROJ"
  exit 1
fi

mkdir -p "$PROJ/work/_tmp"
exec > >(tee -a "$LOG") 2>&1

ts() { date +"%H:%M:%S"; }

echo "=========================================="
echo "FASE 3 $SLUG — start $(date)"
echo "=========================================="

step() {
  local name="$1"; shift
  echo ""
  echo "[$(ts)] >>> $name"
  "$VENV" "$ROOT/scripts/$name.py" "$@" || { echo "[$(ts)] FAIL $name (exit $?)"; exit 1; }
  echo "[$(ts)] OK $name"
}

step_warn() {
  local name="$1"; shift
  echo ""
  echo "[$(ts)] >>> $name"
  "$VENV" "$ROOT/scripts/$name.py" "$@" || echo "[$(ts)] WARN $name failed (continuing)"
}

# Fast metadata
step inventory "$PROJ"
step detect_rotation "$PROJ"
step detect_orientation_cv "$PROJ"
step orientation_combine "$PROJ"

# GPS + geocode (no falla pipeline si GoPro no grabó GPS)
step_warn extract_gps_batch "$PROJ"
step_warn geocode_route "$PROJ"
step_warn build_route_map "$PROJ"

# Heavy: whisper (~60 min)
step whisper_batch "$PROJ"

# Scoring & signals (toman project_dir)
step analyze_intensity "$PROJ"
step score_adrenaline "$PROJ"
step score_cinematic "$PROJ"
step score_story "$PROJ"

# Estos toman slug, no path
step mark_vertical_candidates "$SLUG"
step detect_human_moments "$SLUG"
step detect_risky_audio "$SLUG"

echo ""
echo "=========================================="
echo "FASE 3 $SLUG — DONE $(date)"
echo "=========================================="
ls -la "$PROJ/work/" | head -40
