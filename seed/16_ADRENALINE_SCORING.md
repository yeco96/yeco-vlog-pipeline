# 16 · Scoring de adrenalina (sin telemetría GoPro)

Pipeline para encontrar **el climax** del viaje cruzando 4 señales independientes — sin depender de accelerometro/gyro de GoPro (cuyas APIs en `gopro-overlay` son inestables y `gopro-contrib-data-extract.py` tiene bug serializando XYZ).

## Señales

| Señal | Peso | Cómo se extrae |
|---|---|---|
| **Frame diff** (cambio visual por segundo) | 30% | `cv2.VideoCapture` lee 1 frame/s del LRV (480p, 5x más rápido que MP4), computa `np.abs(curr - prev).mean()` |
| **Audio loudness short-term** (LU) | 25% | `ffmpeg -af ebur128=metadata=1,ametadata=print:key=lavfi.r128.S` (sobre MP4 porque LRV no tiene audio) |
| **Voz exclamación** (regex) | 25% | Whisper transcript + regex `\b(puta\|cuidado\|uy\|epa\|wow\|mierda\|jueputa\|brutal\|...)\b` |
| **Velocidad GPS** (km/h) | 20% | GPX por clip + Haversine + filter ≥0,1° lat (evita 0,0 fixes) |

Score por segundo = `30·z(fd) + 25·z(lu) + 25·excl_flag + 20·z(spd)`, donde `z()` cape a [0,3]/3.

## Outputs

- `work/intensity_<viaje>/<clip>.json` — series por segundo (audio + visual)
- `work/adrenaline_<viaje>.json` — top 100 segmentos ranked

## Ejemplo real Providencia

- TOP cluster: `GX013962 9:24-9:49` — 14 segundos seguidos con "cuidado choca" + frame diff alto + audio peak = **crash near-miss del grupo** (alguien bajaba sección difícil mientras los otros gritaban alerta).
- TOP 2: `GX013971 2:37` — "uy uy uy hay un padrón, un barranco feo feo" = **descubrimiento de terreno peligroso**.

Sin este scoring, el climax podría perderse porque la voz no es la mas alta y el motion no es el mayor.

## Filtros importantes

- **Speed GPS glitches**: GPS speed >200 km/h se descarta como outlier (a veces da 8M km/h).
- **0,0 fixes**: ignorar puntos con `abs(lat) < 0.1` (GPS sin lock).
- **frame_diff > 200**: usualmente indica flash sobreexposición o impacto extremo, NO movimiento normal de la moto. Investigar visualmente antes de asumir crash.
- **Audio LU > -10**: muy alto, usualmente música de fondo encendida o motor revolucionado. Cross-ref con voz.

## Scripts

- `seed/scripts/analyze_intensity.py` (template — adaptar paths por proyecto)
- `seed/scripts/score_adrenaline.py` (template — filter por fecha en `creation_time`)

Para nuevo proyecto: copiar y reemplazar `providencia_2025-07-03` por el nombre del nuevo viaje + ajustar regex de exclamaciones si dialect cambia.

## Validación visual (siempre)

Después de scoring, extraer **frame del peak top** con `ffmpeg -noautorotate -ss <t> -i <clip> -vf "transpose=2,transpose=2,scale=640:-1" -vframes 1`. Revisar visualmente que el algoritmo no se equivoque (flashes, hand cover, fall vs blur normal). Para 12 frames, armar contact sheet 4x3 con PIL.
