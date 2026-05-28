#!/bin/bash
# Cadena overnight:
# 1. Esperar render Providencia v2
# 2. Post-render v2 (SRT, thumbnail, Shorts, description)
# 3. Esperar POAS light pipeline (GPS + geocode)
# 4. Run POAS Whisper
# 5. Generate POAS Remotion timeline (auto)
# 6. Render POAS
# 7. Post-render POAS
set -e
cd "C:/Users/Usuario/Videos/video"
PY="C:/Users/Usuario/Videos/video/.venv/Scripts/python.exe"
TS=$(date '+%H:%M:%S')
echo "[$TS] === OVERNIGHT CHAIN START ==="

V2_MP4="projects/providencia_v2_remotion/output/providencia_v2.mp4"
echo "[$(date '+%H:%M:%S')] Esperando render Providencia v2..."
while [ ! -f "$V2_MP4" ] || [ "$(stat -c%s "$V2_MP4" 2>/dev/null || echo 0)" -lt 100000000 ]; do
  sleep 120
done
echo "[$(date '+%H:%M:%S')] Render v2 listo: $(stat -c%s "$V2_MP4") bytes"

echo "[$(date '+%H:%M:%S')] Post-render v2..."
$PY scripts/post_render_providencia_v2.py 2>&1 | tail -15

echo "[$(date '+%H:%M:%S')] Esperando POAS light..."
while ! grep -q "POAS LIGHT DONE" work/poas_light.log 2>/dev/null && ! grep -q "geocode" work/poas_light.log 2>/dev/null; do
  sleep 30
done
# Even if "geocode" line shows up, give it 60 more seconds to finish
sleep 90

echo "[$(date '+%H:%M:%S')] Run POAS Whisper..."
$PY seed/scripts/whisper_batch.py 2>&1 | tail -15 > work/poas_whisper.log
cat work/poas_whisper.log

echo "[$(date '+%H:%M:%S')] Generate POAS timeline..."
$PY scripts/generate_poas_timeline.py 2>&1 | tail -10

echo "[$(date '+%H:%M:%S')] Render POAS..."
cd projects/poas_v2_remotion
npx remotion render PoasV2 output/poas_v2.mp4 --concurrency=4 2>&1 | tail -15 > out/render.log
cat out/render.log
cd ../..

echo "[$(date '+%H:%M:%S')] Post-render POAS..."
$PY scripts/post_render_poas.py 2>&1 | tail -15

# Snapshot Providencia v2 + POAS to project folders
echo "[$(date '+%H:%M:%S')] Snapshot Providencia v2 outputs..."
mkdir -p projects/providencia_v2_remotion/output_snapshot

echo "[$(date '+%H:%M:%S')] === OVERNIGHT CHAIN DONE ==="
