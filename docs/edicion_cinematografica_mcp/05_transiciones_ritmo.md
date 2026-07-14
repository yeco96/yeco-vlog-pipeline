# 05 · Transiciones y ritmo

> Referencias investigadas (cineastas + editores top de YouTube). El error común: disolvencias largas
> que se "comen" el plano y se sienten lentas/viejas.

## Lo que dicen las referencias

1. **El corte es el rey.** En cine/documental, **+90% son cortes secos**. Las disolvencias son **raras**
   y solo para saltos de tiempo / momentos reflexivos.
2. **El suavizado real lo hace el AUDIO, no un dissolve de video** → **J-cuts y L-cuts** (el audio del
   plano siguiente entra ANTES del corte, o el del anterior se prolonga DESPUÉS). Es el secreto.
3. **Duración**: disolvencia larga = "mucho tiempo" y se come el plano. **Cortas y sutiles** (~9–12
   frames = 0.3–0.4s). NUNCA largas en planos cortos.
4. **Restricción** (Sam Kolder / Matti Haapoja): *"haces demasiado si cada escena termina en dissolve
   o whip"*. El ritmo + sound design llevan el flujo.

Fuentes: StudioBinder, Backstage, Boris FX (J/L cuts), In Depth Cine, Musicbed (Kolder).

## La receta para este canal

- **Mayoría cortes secos.** La **música + los ambientes continuos** (que corren por encima del corte)
  hacen el suavizado — eso es el principio del J/L-cut aplicado con sonido.
- **Disolvencias cortas (0.3s)** SOLO en los **saltos de tiempo / cambio de capítulo** grandes.
- **Set-pieces de tensión** (cruzar el puente, barro, puente cerrado) → **corte seco a propósito**
  (no disolver) para máxima energía.
- **NUNCA**: swipe / spin / zoom 3D / whip cheesy (regla de marca = amateur).
- El **dip-to-black** se siente viejo → evitarlo; si se quiere marcar un acto, una disolvencia corta o
  un corte seco con el sonido cayendo.

## Cómo se hace con el MCP

- `add_transition_to_clip {clipId, transitionName:"Cross Dissolve", position:"end", duration:0.3}`.
  Re-aplicar en el mismo borde **REEMPLAZA** (sirve para acortar las que quedaron largas).
- **No hay tool para QUITAR** una transición. Para corte 100% seco → en Premiere: clic en el iconito de
  la transición en la timeline + **Delete** (2 seg c/u).
- Mapear a los **cortes exactos**: cada transición va en el `end` del clip cuyo final coincide con el
  punto de corte (sacar los bordes de `list_sequence_tracks`).

## J/L cuts (lo ideal, a futuro)
El MCP no hace J/L cuts de audio con precisión fácil. Por ahora los **ambientes/música continuos**
cumplen una función similar. Si se quieren J/L reales: desfasar el audio del clip ~6–12 frames a mano
en Premiere en las uniones A-roll↔B-roll de cambio de locación.
