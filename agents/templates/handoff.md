# Handoff — contrato de entrega entre agentes

> Cada salida de agente en `work/_agents/` arranca con este encabezado para que el
> siguiente agente sepa qué recibió, de quién, y si es confiable. Mantiene trazabilidad.

```markdown
---
from: <agente que produce>
to: <agente(s) que consume>
project: <viaje>
stage: <id de pipeline.yaml>
status: done | partial | needs_human
confidence: alta | media | baja
inputs_used: [lista de archivos leídos]
decisions_logged: [refs a status.yaml > decisions[]]
created_at: <ISO datetime>
---

## Resumen (3 líneas)
## Salida principal
## Supuestos tomados (cuando faltó info)
## Banderas para el siguiente agente
```
