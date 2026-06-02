# Prompt inicial — arranque de sesión

Copiá/pegá uno de estos prompts al arrancar una nueva sesión de cualquier
agente AI (Claude Code, Cursor, Aider, Codex CLI, Cline, etc.) para producir
un vlog. La mayoría de harnesses cargan `AGENTS.md` automático (Claude Code
adicionalmente carga `CLAUDE.md` que delega a `AGENTS.md`), así que estos
prompts asumen que el contexto de reglas ya está disponible.

Si cambia el flujo, **actualizá `docs/FLUJO_COMPLETO.md` (SSOT)** —
estos prompts apuntan al doc, no duplican su contenido.

---

## Versión corta (recomendada para uso diario)

```
Quiero iniciar o continuar un proyecto de edición autónoma asistida
para un vlog del canal @yecoCR / Aventuremos.

Seguí el flujo v1 oficial documentado en docs/FLUJO_COMPLETO.md (12 fases
con hard-stops). Profundidad en docs/COMO_HACER_UN_VIDEO.md cuando lo necesités.

Objetivo: video con criterio editorial profesional (historia, hook,
climax, payoff, retención, audio seguro) y MÍNIMO trabajo manual mío.

Primero detectá si esto es:
  A) Proyecto nuevo  → pedime carpeta de crudos + slug del viaje,
                       creá projects/<viaje>/, arrancá por Fase 0.
  B) Proyecto existente → leé projects/<viaje>/status.yaml +
                       story_report.md + paper_edit.md.
                       Decime en qué fase estamos y cuál es el
                       siguiente paso seguro. No rehagás fases ya
                       aprobadas salvo que yo lo pida.

Reglas duras (sobre las del flujo):
- No crear timeline JSON antes de story_report.md y paper_edit.md aprobados.
- No render si fallan gates críticos (G1-G7).
- No clip-por-clip conmigo: presentame decisiones resumidas, yo apruebo
  excepciones.
- Pausas humanas ⏸️ del flujo: parate y esperá respuesta.

Empezá preguntándome solo:
1. ¿Nuevo o existente?
2. Si nuevo: carpeta de crudos + slug.
3. Si existente: slug del proyecto.
```

---

## Cuándo usar la versión larga

Solo si arrancás con un modelo / harness que NO carga `AGENTS.md` ni
`CLAUDE.md` automático, o que ignora la indirección a docs. En ese caso,
pegá la versión expandida con las 12 fases detalladas (que viven en
`docs/FLUJO_COMPLETO.md`).

La versión corta + `AGENTS.md` (o `CLAUDE.md` en Claude Code) auto-cargado +
`FLUJO_COMPLETO.md` linkeado cubren el 95% de los casos sin riesgo de drift.

---

## Cómo mantener este doc

- Cambia el SLUG de cómo arranca la sesión → actualizá la versión corta.
- Cambia el flujo (fases, gates, scripts) → actualizá **solo**
  `FLUJO_COMPLETO.md`. Este prompt no se toca porque no duplica
  contenido del flujo.
- Si tenés que pegar más reglas duras (ejemplo: nuevo gate G8) →
  agregalas al bloque "Reglas duras" de la versión corta.
