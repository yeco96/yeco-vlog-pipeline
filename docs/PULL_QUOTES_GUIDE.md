# Pull-quotes — guía editorial (canal @yecoCR)

Los pull-quotes son frases del transcript que aparecen como texto grande en pantalla. **Deben sonar a Yeco hablando, no a banner de noticiero.**

Esta guía aplica a TODOS los proyectos del canal. Si el código auto-genera pull-quotes (ver `clip_annotation_to_timeline.py`), el humano valida contra estos criterios antes de renderizar.

> **Valores numéricos** (frecuencia máxima, cap de MAYÚSCULAS) viven en
> `config/style_profile.yaml` § `pull_quotes`. Ver con
> `python scripts/show_style.py --section pull_quotes`. Este doc explica
> el **por qué editorial**.

## Why — qué pasó en poas_v3

En el vlog Poás los pull-quotes salieron rechazados como "robóticos, no como yo los diría":
- En MAYÚSCULAS todo
- Recortados/parafraseados (no eran las palabras exactas)
- Demasiados (9 en 8 min)
- Algunos mal transcritos por Whisper ("qué chica" en lugar de "qué chiva")

Esta guía codifica las correcciones.

## Criterios de selección

### ✅ Sí — qué hace una pull-quote natural

1. **Literal del transcript**, palabra por palabra. Verificar contra `transcripts_v3/` (large-v3) — el medium a veces neutraliza slang tico.

2. **Sentence case con puntuación viva**: `¡!`, `…`, `,`. Refleja conversación real, no titular periodístico.

3. **MAYÚSCULAS limitadas** en todo el video (en el reveal/clímax visual fuerte). Cap exacto en `style_profile.yaml § pull_quotes.allow_caps_max`. Si todos están en mayúsculas, ninguno destaca.

4. **Acento tico preservado**: "qué chiva", "diay", "mae", "pura vida", "tuanis", "salado". Whisper tiende a "corregir" estos términos a español neutro — verificar de oído los clips clave.

5. **Cantidad limitada**: frecuencia máxima en `style_profile.yaml § pull_quotes.max_per_90s`. Si hay 4+ en menos de 4 min, eliminar los más débiles.

6. **Imagen primero**: si el clip ya es visualmente impactante (cráter al amanecer, reveal del mar, atardecer), **no metas texto encima**. La imagen habla sola. Pull-quote solo donde el visual es secundario.

### ❌ No — anti-patterns

- ❌ Parafraseo ("PROVIDENCIA, ALLÁ VAMOS" cuando dijo "vamos para Providencia de Dota").
- ❌ Banner-style ("¡EL VIAJE COMIENZA!" — eso no lo dice nadie hablando).
- ❌ Slang neutralizado por Whisper (verificar antes de aceptar el transcript).
- ❌ Texto sobre paisaje épico (compite con la imagen).
- ❌ Saturación (ver cap en `style_profile.yaml § pull_quotes.max_per_90s`).
- ❌ Todo en mayúsculas constantes (pierde énfasis).

## Workflow

### Si la pull-quote viene auto-generada (de `clip_annotation_to_timeline.py`)

El script extrae frases >20 chars del transcript de cada clip donde hay pico de score. Output va a `pull_quote` field del timeline.

**Validación humana obligatoria**:
1. ¿Es literal? (comparar con transcript)
2. ¿Tiene puntuación viva o es banner?
3. ¿Está saturado el video con pull-quotes (>1 cada 90s)?
4. ¿El clip ya es visualmente impactante? Si sí, eliminar pull-quote.

### Si la genera el humano

Mismo criterio. Buscar en `projects/<viaje>/work/transcripts_v3/<clip>.json` la frase exacta. Copiar literal. Aplicar las reglas.

## Ejemplos de pull-quotes ✅ buenas (del canal real)

- `"vamos al cielo"` — corta, literal, tica
- `"100 metros de barranco"` — visual + dato
- `"cuidado, ¡choca!"` — drama con puntuación viva
- `"ah, la llanta no se jode"` — alivio post-tensión, frase espontánea
- `"qué chiva esta vuelta"` — slang tico preservado
- `"no se ve nada adelante"` — micro-conflicto narrativo

## Ejemplos ❌ malas (rechazadas en poas_v3)

- `"AMANECER EN EL CRÁTER"` — banner, no es lo que dijo
- `"LA AVENTURA CONTINÚA"` — genérico, parafraseo
- `"INCREÍBLE PAISAJE"` — texto sobre paisaje épico (compite con imagen)
- `"QUÉ CHICA"` — Whisper mistranscription de "qué chiva" (slang tico perdido)

## Reglas para el código auto-generador

`clip_annotation_to_timeline.py` actualmente:
- Toma primera frase >20 chars y <80 chars del transcript ✓
- Aplica `.upper()` → **WRONG**, contraviene la regla #3. **TODO**: cambiar a sentence case (`.capitalize()` o preservar caso del transcript).
- No limita cantidad por video. **TODO**: cap a 1 cada 90s o N total = duración_min / 1.5.
- No verifica si el clip tiene visual impactante para skip. **TODO**: si el clip está en top cinematic, skip pull-quote (la imagen habla).

Estos TODOs están priorizados en `docs/audits/PLAN_MEJORAS_2026-05.md` (ver M5 / M6).

## Referencias

- Memoria original: `feedback_pull_quotes.md` (session d88611ff)
- Script auto-gen: `scripts/clip_annotation_to_timeline.py`
- Renders rechazados que motivaron la guía: poas_v3 (mayo 2026)
