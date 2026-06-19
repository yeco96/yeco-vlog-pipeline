# CLAUDE.md — Reglas del proyecto vlog moto @yecoCR (Claude Code)

> **Fuente canónica**: [`AGENTS.md`](AGENTS.md). Este archivo solo agrega
> capas específicas de **Claude Code** (subagentes, skills, memoria persistente).
> Si hay conflicto entre los dos archivos, **`AGENTS.md` manda**.

Este archivo se carga automático en cada sesión de Claude Code. Otros
harnesses (Cursor, Aider, Codex CLI, Cline, Copilot CLI) cargan `AGENTS.md`
y obtienen el mismo norte.

---

## 0. Antes de tocar nada

1. **Leé [`AGENTS.md`](AGENTS.md) completo** — restricciones globales del proyecto.
2. Si la tarea involucra video, seguí el orden de [`AGENTS.md` §1](AGENTS.md).
3. Las secciones de abajo son **add-ons Claude-Code-específicos**, no reemplazan
   `AGENTS.md`.

---

## 1. Subagentes disponibles (Claude Code)

Cuando la tarea matchee, usá `Agent` con el subagente apropiado en lugar de
escribir scripts paralelos o hacer el trabajo a mano en el thread principal:

| Subagente | Para qué |
|---|---|
| `music-downloader` | Descargar música royalty-free de Pixabay/yt-dlp a `music/<genre>/`, renombrar `NN_descripcion.mp3`, actualizar `docs/MUSIC_CATALOG.md` |
| `Explore` | Exploración amplia de codebase con varios queries de búsqueda |
| `Plan` | Diseñar plan de implementación antes de tocar código pesado |
| `commit-reviewer` | Antes de cualquier auto-commit (revisa staged + unstaged, secrets, hooks, mensaje) |

**Regla**: si existe un subagente para la tarea, NO escribas scripts paralelos
en `scripts/` o en `projects/<viaje>/scripts/` que dupliquen su función. Detalle
del agente de música en memoria `reference_music_downloader_agent.md`.

### Sala de Edición — crew de agentes editoriales (`.claude/agents/`)

13 agentes especializados que convierten metraje en vlog cinematográfico
(analista narrativo, guion, dirección, retención, escenas, edición, continuidad,
color, sonido, export XML Adobe, QC, productor piloto), orquestados por el agente
`showrunner`. **Orquestan los scripts del repo, no los reimplementan.** Doc, flujo
de colaboración, gates y cómo reusarlos en otros viajes: [`agents/README.md`](agents/README.md)
y [`agents/pipeline.yaml`](agents/pipeline.yaml). Punto de entrada: invocá
`subagent_type: showrunner` sobre un `projects/<viaje>` con la Fase 3 (análisis) ya
corrida. Prueba piloto de referencia: `projects/Silencio - Division/PILOT_REPORT.md`.

---

## 2. Skills disponibles (Claude Code)

Cuando el usuario tipea `/<skill-name>`, invocá el skill correspondiente con
la tool `Skill`. No los uses sin que el usuario los pida explícitamente.

Skills relevantes para este proyecto:
- `loop` — correr una tarea recurrente en intervalo (poll de estado, etc.)
- `schedule` — agendar agentes remotos en cron
- `update-config` — configurar hooks, permisos, settings.json

---

## 3. Memoria persistente (Claude Code)

Claude Code mantiene memoria en
`~/.claude/projects/C--Users-Usuario-Videos-video/memory/`. **El contenido
portable** (gotchas operativos, defaults del canal, feedback validado) ya
está consolidado en `docs/DECISIONES_CANAL.md` y `docs/PREFERENCES.md`, así
que otros agentes AI tienen acceso a lo mismo.

La memoria de Claude Code retiene además:
- Estado de viajes cerrados (`project_*.md`) — útil para Claude Code pero no
  esencial para producir un video nuevo (cada viaje tiene su `status.yaml`
  versionado).
- Perfil del usuario (rol, preferencias de tono).

Si actualizás una decisión que también vive en memoria, actualizá ambos lados
o eliminá la entrada de memoria para evitar drift.

---

## 4. Auto-commit con Claude Code

Aplica la regla de auto-commit por etapa de `AGENTS.md §8`. Trailer específico
de Claude Code:

```
Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
```

---

## 5. Notas operativas Claude-Code-only

- **Edit/Write rompen hardlinks**: las tools `Edit` y `Write` escriben a temp +
  rename, lo que genera nuevo inode. Para clips de video es irrelevante; para
  scripts hardlinkeados, re-linkear después del edit. Detalle en `AGENTS.md §4`.
- **Tool calls paralelos**: si tenés varios reads/greps independientes,
  invocalos en una sola respuesta para evitar round-trips.
- **TaskCreate**: usalo para trackear tareas multi-paso en la sesión (≥3 pasos).
  No reemplaza `status.yaml` del viaje — son cosas distintas (TaskCreate =
  efímero de sesión; status.yaml = persistente del proyecto).

---

**Última actualización**: 2026-06-02. Si cambia algo de Claude Code (nuevos
subagentes, skills, memoria), actualizar acá. Las reglas del proyecto van en
`AGENTS.md`.
