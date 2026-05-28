# Paper edit — providencia_v3

> Estructura textual del video. Aprobar este doc ANTES de generar el timeline JSON.
> Editar libremente: mover beats, cambiar clips, agregar notas. Después marcar `approved: true` abajo.

**Historia elegida**: A 
**Título provisional**: Cuidado choca — Providencia en Moto  
**Duración objetivo**: 11 min (660s)  
**Climax**: GX013962.MP4  
**Hook**: 1  

---

## Beats

| Tiempo | Beat | Clip | Descripción |
|---:|---|---|---|
| **00:00** | Cold open | `GX013962.MP4` | 1-3s del momento más tenso, SIN contexto. Sólo el sonido + reacción. |
| **00:05** | Title card | `—` | Frase corta (sentence case) que prometa el video. |
| **00:12** | Contexto / salida | `GX013941.MP4` | Punto de salida + voz de Yeco diciendo destino. Sin overlays pesados. |
| **01:39** | Primer paisaje | `GX013950.MP4` | Wide premium de Copey para respiración antes del conflicto. |
| **03:18** | Build-up | `GX013947.MP4` | Algo empieza a salir distinto. Primer aviso pequeño. |
| **04:57** | Subida de tensión | `GX013950.MP4` | Sube. Audio del momento + corte rápido. |
| **06:36** | CLIMAX | `GX013962.MP4` | Versión completa del cold open. Acá se entiende qué pasó. |
| **07:55** | Alivio / reacción | `—` | Voz post-evento: cansancio, risa nerviosa, comentario corto. No forzar. |
| **09:21** | Payoff visual | `GX013989.MP4` | Llegada / vista que cierra emocional. Copey. |
| **10:27** | Cierre | `—` | 5-10s. Reflexión breve o teaser próximo video. NO logo largo. |

> Ediciones manuales acá son normales. La AI sólo proponer estructura inicial — vos decidís el orden.

## Checklist retención YouTube

Revisar manualmente — `validate_pacing.py` lo va a chequear automático después.

- [ ] Hook visual/emocional **antes de 0:05**
- [ ] Promesa clara del video **antes de 0:20**
- [ ] Contexto (de dónde / a dónde) **antes de 1:00**
- [ ] No hay más de **30s de carretera seguida** sin variación
- [ ] Payoff (climax o llegada) **entre 55-80%** del video
- [ ] Cierre **< 1:00** (no logo largo, no intro lenta al final)

---

## Aprobación

```yaml
approved: false   # cambiar a true cuando estés conforme con los beats
aprobado_por: ""
fecha: ""
```

Cuando esté `approved: true`, podés correr `clip_annotation_to_timeline.py` (o el script de timeline custom del viaje).
