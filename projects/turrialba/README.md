# Turrialba — Proyecto pendiente

Material crudo recibido. Vlog **no producido aún**.

## Detalles del material

- **Clips**: 55 archivos (.GPR + .JPG de GoPro Pro format)
- **Tamaño**: 47 GB
- **Formato**: `GOPR1957.GPR` + `GOPR1957.JPG` (GoPro Pro RAW + thumbnail JPG)
- **Origen**: GoPro modo Pro/RAW (más calidad pero más procesamiento)
- **Ubicación**: `projects/turrialba/raw/`

## ⚠️ Particularidad: formato GPR

GoPro Pro `.GPR` no es leído nativamente por ffmpeg. Necesita:
- Convertir a DNG/CinemaDNG con la GoPro Player o `gpr_tools` open-source
- O usar la cámara para exportar como MP4 H.264 antes de procesar
- Alternativa: skip GPR y trabajar con el JPG companion (1 frame por clip, no útil para vlog largo)

## Próximos pasos

1. **Decidir formato**: convertir GPR → MP4/DNG, o usar otros clips
2. Estructura estándar de proyecto (inventory, rotation, whisper, anotación, timeline, render)

## Pendiente

- Confirmar fecha/contexto del viaje a Turrialba con usuario
- Resolver formato GPR (no soportado por pipeline actual)
- Llenar clip_annotation.yaml
