# Próximos pasos

## ⏸️ Estado actual (2026-05-23)
Vlog renderizado y entregable. **NO subido a YouTube todavía.**

## 📝 Pendiente del usuario
- [ ] Reproducir mp4 + Shorts en VLC y validar (orientación, audio, pull-quotes legibles)
- [ ] Llenar `clip_annotation.yaml` con micro-resumen de cada clip (lo va a hacer mañana)

## 🤖 Próxima sesión Claude (con anotación llena)
1. Leer `clip_annotation.yaml` (la fuente de verdad humana)
2. Cross-referenciar con `work/transcripts/` + `work/adrenaline_*.json`
3. Si la anotación revela momentos no usados o clips a excluir → patch al timeline
4. Re-render solo si vale la pena (>2 cambios sustanciales)

## 🔧 Re-edición rápida (sin nueva anotación)
- Editar `work/timeline_v3_*.json` (campos `in`, `out`, `pull_quote`, etc.)
- `python ../../seed/scripts/render_v3.py work/timeline_v3_*.json`
- `python scripts/post_render_*.py`

## 📂 Quick reference
- **Master visual index**: `work/INDEX_all_clips.jpg` (6 frames/clip de los 39-54 clips)
- **Color mood**: `work/color_mood_mosaic.jpg` (arco de luz/día del viaje)
- **Audio check**: `work/spectrum.png` (verificar clipping/silencio)
- **Top adrenalina**: `work/adrenaline_*.json` (top 100 momentos)
- **Transcripts**: `work/transcripts/` (medium) + `work/transcripts_v3/` (large-v3 para clips clave)
