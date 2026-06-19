# Decision Packet — plantilla

> Lo genera un agente (vía el Showrunner) cuando un gate REVIEW/APPROVE necesita
> decisión humana, o cuando un loop de revisión se agotó (2 iteraciones). Se copia a
> `status.yaml > decision_packets[]` y se notifica al humano.

```yaml
- gate_id: <G0_FIRST_90S | VISION_LOCK | QC_APPROVE | ...>
  phase: <int>
  decision: "<qué hay que decidir, en una frase>"
  recommended_option: "A"
  alternatives: ["B", "C"]
  evidence:
    - "<clip/timecode/score que sustenta — ej. GL014296 00:11:13 adrenaline=47 'venga, yo le ayudo'>"
  impact:
    retention_0_30s: "<estimado>"
    narrative_clarity: "<alta|media|baja>"
    duration_delta_min: "<+/- min>"
  risk: "<qué se arriesga si se elige mal>"
  human_action_required: "approve|change|defer"
  created_by: <agente>
  created_at: <ISO datetime>
```
