#!/bin/bash
# Pipeline POAS completo: análisis + intensity + scoring + extract + render + post
# Asume: root raw/ tiene los 71 hardlinks POAS ya
# Output: projects/poas_2022-02-20/output/*
set -e
PY="C:/Users/Usuario/Videos/video/.venv/Scripts/python.exe"
cd "C:/Users/Usuario/Videos/video"
mkdir -p projects/poas_2022-02-20/work projects/poas_2022-02-20/output

echo "=== [1/8] Inventory ==="
$PY seed/scripts/inventory.py 2>&1 | tail -3

echo "=== [2/8] Rotation detection ==="
$PY seed/scripts/detect_rotation.py 2>&1 | tail -3

echo "=== [3/8] Extract samples ==="
$PY seed/scripts/extract_samples.py 2>&1 | tail -3

echo "=== [4/8] CV orientation ==="
$PY seed/scripts/detect_orientation_cv.py 2>&1 | tail -3

echo "=== [5/8] Whisper (LARGEST step) ==="
$PY seed/scripts/whisper_batch.py 2>&1 | tail -5

echo "=== [6/8] GPS extraction ==="
$PY seed/scripts/extract_gps_batch.py 2>&1 | tail -3

echo "=== [7/8] Geocode ==="
$PY seed/scripts/geocode_route.py 2>&1 | tail -3

echo "=== [8/8] Snapshot to project ==="
$PY seed/scripts/self_contain_project.py poas_2022-02-20 2022-02-19 2022-02-20

echo "=== POAS ANALYSIS DONE ==="
