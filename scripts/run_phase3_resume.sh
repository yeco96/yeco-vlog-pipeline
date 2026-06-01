#!/usr/bin/env bash
# Fase 3 — resume desde un step específico (skip los previos).
#
# Genérico para cualquier viaje. Sirve cuando run_phase3.sh murió a mitad y
# no querés re-correr inventory/rotation/etc.
#
# Uso:
#   bash scripts/run_phase3_resume.sh <project_slug> <from_step>
#
# Steps válidos (orden canonical):
#   inventory, detect_rotation, detect_orientation_cv, orientation_combine,
#   extract_gps_batch, geocode_route, build_route_map,
#   whisper_batch, analyze_intensity, score_adrenaline, score_cinematic,
#   score_story, mark_vertical_candidates, detect_human_moments,
#   detect_risky_audio
#
# Ejemplos:
#   bash scripts/run_phase3_resume.sh poas_v3 whisper_batch     # arranca desde whisper
#   bash scripts/run_phase3_resume.sh poas_v3 score_cinematic   # arranca desde score_cinematic
#
# Robusto: si un step no-crítico falla (extract_gps_batch, geocode, build_route_map)
# loggea WARN y sigue. Si un step crítico falla, loggea FAIL con exit code real.

set -e

if [ -z "$1" ] || [ -z "$2" ]; then
  echo "Uso: bash scripts/run_phase3_resume.sh <project_slug> <from_step>"
  echo "Ej:  bash scripts/run_phase3_resume.sh poas_v3 whisper_batch"
  exit 1
fi

SLUG="$1"
FROM="$2"
ROOT="C:/Users/Usuario/Videos/video"
PROJ="$ROOT/projects/$SLUG"
LOG="$PROJ/work/_tmp/phase3.log"
VENV="$ROOT/.venv/Scripts/python.exe"

if [ ! -d "$PROJ" ]; then
  echo "[ERR] Proyecto no existe: $PROJ"; exit 1
fi

mkdir -p "$PROJ/work/_tmp"
exec > >(tee -a "$LOG") 2>&1

ts() { date +"%H:%M:%S"; }

echo "=========================================="
echo "FASE 3 $SLUG (resume desde $FROM) — start $(date)"
echo "=========================================="

# Define el orden canonical, cada step con flag de criticidad y tipo de arg
declare -a STEPS=(
  "inventory:critical:path"
  "detect_rotation:critical:path"
  "detect_orientation_cv:critical:path"
  "orientation_combine:critical:path"
  "extract_gps_batch:warn:path"
  "geocode_route:warn:path"
  "build_route_map:warn:path"
  "whisper_batch:critical:path"
  "analyze_intensity:critical:path"
  "score_adrenaline:critical:path"
  "score_cinematic:critical:path"
  "score_story:critical:path"
  "mark_vertical_candidates:critical:slug"
  "detect_human_moments:critical:slug"
  "detect_risky_audio:critical:slug"
)

found=0
for entry in "${STEPS[@]}"; do
  IFS=':' read -r name level argtype <<< "$entry"
  if [ "$name" = "$FROM" ]; then found=1; fi
  if [ "$found" -eq 0 ]; then continue; fi

  if [ "$argtype" = "slug" ]; then arg="$SLUG"; else arg="$PROJ"; fi

  echo ""
  echo "[$(ts)] >>> $name  ($level)"

  set +e
  "$VENV" "$ROOT/scripts/$name.py" "$arg"
  rc=$?
  set -e

  if [ $rc -eq 0 ]; then
    echo "[$(ts)] OK $name"
  elif [ "$level" = "warn" ]; then
    echo "[$(ts)] WARN $name failed (exit $rc) — continuing"
  else
    echo "[$(ts)] FAIL $name (exit $rc) — aborting pipeline"
    exit $rc
  fi
done

if [ "$found" -eq 0 ]; then
  echo "[ERR] Step '$FROM' no existe en el orden canonical"
  exit 1
fi

echo ""
echo "=========================================="
echo "FASE 3 $SLUG (resume desde $FROM) — DONE $(date)"
echo "=========================================="
ls -la "$PROJ/work/" | head -40
