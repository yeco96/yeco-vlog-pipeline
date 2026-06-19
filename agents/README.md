# 🎬 La Sala de Edición — Sistema de agentes especializados

> **Qué es esto.** Una *crew* de agentes de IA especializados que convierten metraje crudo de
> moto-viaje en un **vlog cinematográfico con XML para Premiere y video final**, razonando como
> un equipo de cine real: cada agente es un departamento (analista, guionista, director, editor,
> continuidad, color, sonido, retención, QC…) con responsabilidades, entradas, salidas y límites
> claros.
>
> **Filosofía.** Los agentes son los **cerebros editoriales**. Las **manos** son los scripts que
> ya viven en [`scripts/`](../scripts/) (`orchestrator.py`, `score_*.py`, `validate_pacing.py`,
> `export_premiere_xml.py`, `premiere_sidecars.py`, `render_v3.py`, `blend_lut.py`…). Un agente
> nunca reimplementa lo que un script ya hace: lo **invoca, interpreta su salida y decide**.
>
> **Dónde viven.** Las definiciones invocables están en
> [`.claude/agents/`](../.claude/agents/) — son **subagentes nativos de Claude Code**
> (frontmatter `name`/`description`/`tools` + cuerpo = system prompt con la spec completa). El
> `.gitignore` del repo fue ajustado para **versionarlos y commitearlos** (`!.claude/agents/`).
> Esta carpeta `agents/` es la capa de **documentación y orquestación portable** (este README,
> [`pipeline.yaml`](pipeline.yaml), [`templates/`](templates/)). Para usarlos a mano en otro
> harness (Cursor, Codex), abrí el `.md` del agente y pegá su cuerpo como system prompt.

---

## 1. La crew (13 agentes)

| # | Agente | Departamento de cine | Responsable de | Lee | Escribe |
|---|---|---|---|---|---|
| 00 | **Showrunner** | Productor ejecutivo | Orquestar, trazabilidad, gates | `status.yaml`, todo | `status.yaml`, `work/_agents/run.log` |
| 01 | **Analista narrativo** | Story dept | Encontrar la historia | análisis (`story/adrenaline/cinematic.json`, transcripts) | `work/_agents/01_story_brief.md` |
| 02 | **Guionista** | Guion | Paper edit, hook, pull-quotes | `01_story_brief`, transcripts | `work/paper_edit.md`, `work/_agents/02_pull_quotes.md` |
| 03 | **Director creativo** | Dirección | Tono, promesa, visión, aprobación | `01`, `02`, `OBJETIVO`, `PREFERENCES` | `work/_agents/03_vision.md` |
| 04 | **Estratega de retención** | Showrunning/data | Cold open, open loops, gates G0/G1 | `02`, `03`, `adrenaline.json` | `work/_agents/04_retention.md` |
| 05 | **Arquitecto de escenas** | Estructura | Escenas + roles editoriales + orden | `02`, `04` | `work/_agents/05_scene_map.yaml` |
| 06 | **Editor** | Montaje | Timeline JSON (4 pases) | `05`, `inventory.json`, scores | `work/timeline_v*.json` |
| 07 | **Continuidad** | Script/continuity | Orientación, eje, gaps, chapters | `06`, `orientation_final.json` | `work/_agents/07_continuity.md` |
| 08 | **Colorista** | Color | LUT 65%, look por escena | `06`, `style` efectivo | `work/_agents/08_color.md`, `.cube` |
| 09 | **Diseño de sonido** | Sonido | Silencios, ducking, de-wind, loudness | `06`, `risky_audio.json` | `work/_agents/09_sound.md` |
| 10 | **Exportador XML Adobe** | Conform/finishing | XML FCP7 + sidecars | `timeline`, `06`–`09` | `output/*_premiere.xml` + sidecars |
| 11 | **Control de calidad** | QC | Gates técnicos+editoriales, checklist | todo | `work/_agents/11_qc_report.md` |
| 12 | **Productor de prueba piloto** | Line producer | Corrida end-to-end + entregables | todo | nueva versión + `PILOT_REPORT.md` |

Definición completa de cada uno en [`.claude/agents/`](../.claude/agents/) (un `.md` por
agente). Orden y dependencias en [`pipeline.yaml`](pipeline.yaml).

---

## 2. Flujo de colaboración

```
                       ┌─────────────────────────────────────────────┐
                       │  00 SHOWRUNNER  (orquesta todo, mantiene      │
                       │  status.yaml, abre/cierra gates, loops)       │
                       └───────────────┬─────────────────────────────┘
                                       │
   ANÁLISIS        01 Analista narrativo ──▶ 03 Director creativo (aprueba VISIÓN)
                                       │                 │
   GUION           02 Guionista ◀──────┘                 │ (visión guía todo)
                       │                                 ▼
   RETENCIÓN      04 Estratega de retención  (gate G0 cold open / hook)
                       │
   ESTRUCTURA     05 Arquitecto de escenas
                       │
   MONTAJE        06 Editor  ──▶ timeline_v*.json
                       │
   REVISIÓN       ┌────┴────┬──────────────┐   (en paralelo, revisan el timeline)
   PARALELA       07 Contin. 08 Colorista   09 Sonido
                       └────┬────┴──────────────┘
                            │  (loop: si hay hallazgos → vuelve a 06 Editor)
   FINISHING      10 Exportador XML Adobe  ──▶ XML + sidecars
                       │
   QC             11 Control de calidad  (gates G1–G7 + checklist; APRUEBA o devuelve)
                       │
   ENTREGA        12 Productor de prueba piloto  ──▶ entregables + render + reporte
```

**Quién trabaja primero:** `01 Analista`. **Quién revisa:** `04 Retención` (narrativa) +
`07/08/09` (técnico) + `11 QC` (todo). **Quién aprueba:** `03 Director` (visión) y `11 QC`
(calidad final, gate APPROVE). **Quién transforma en entregables:** `10 Exportador` (XML+sidecars)
y `12 Piloto` (render + paquete final).

**Loops de revisión:**
- `11 QC → 06 Editor` si falla un gate técnico (pacing, orientación, audio).
- `04 Retención → 02 Guionista` si el cold open/hook no alcanza `min_hook_score`.
- `07/08/09 → 06 Editor` si continuidad/color/sonido detectan algo que cambia el corte.
- Máximo **2 iteraciones por loop**; a la 3ª, el Showrunner escala al humano con un
  `decision_packet` (ver `templates/decision_packet.md`).

---

## 3. Cómo se ejecuta

### Opción A — Claude Code (nativo)
Los agentes ya están en `.claude/agents/` (versionados). Invocá cada uno con la tool `Agent`
(`subagent_type: analista-narrativo`, `editor`, etc.), o pedile al **Showrunner** que coordine la
corrida completa (`subagent_type: showrunner`).

### Opción B — Cualquier harness / a mano
Abrí el `.md` del agente en `.claude/agents/`, pegá su cuerpo como system prompt, dale las
**Entradas esperadas** que declara, y guardá su **Salida** en la ruta indicada. El `pipeline.yaml`
te dice el orden.

### Inputs mínimos para arrancar
- Un proyecto en `projects/<viaje>/` con `raw/` poblado y **Fase 3 (análisis) corrida**
  (`python scripts/orchestrator.py "<viaje>" --stage analysis`). Eso genera los JSON que la crew
  consume (`work/story.json`, `adrenaline.json`, `cinematic.json`, `inventory.json`,
  `transcripts_master.json`, `orientation_final.json`, …).
- `clip_annotation.yaml` (aunque sea esqueleto) y `status.yaml`.

### Outputs que genera la crew
- `work/_agents/*` — razonamiento y reportes de cada agente (trazabilidad).
- `work/paper_edit.md` — el guion/paper edit.
- `work/timeline_v*.json` — el corte (consumido por `render_v3.py` y `export_premiere_xml.py`).
- `output/<viaje>_premiere.xml` + sidecars (CSV pull-quotes, chapters, `.cube`, presets).
- `output/*.mp4` — el video final (vía `render_v3.py`).
- `status.yaml` actualizado con `decisions[]` y gates.

---

## 4. Reutilización en futuros proyectos

El sistema es **genérico por diseño**: ningún agente hardcodea "Silencio - Division". Todos toman
`projects/<viaje>` como contexto. Para un viaje nuevo:

1. `python scripts/new_project.py "<viaje>"` + poblar `raw/` + anotar.
2. `python scripts/orchestrator.py "<viaje>" --stage analysis`.
3. Corré la crew en el orden de `pipeline.yaml` (Showrunner) sobre `projects/<viaje>`.
4. Los `style_override.yaml` y `status.yaml` del proyecto **modulan** el comportamiento (duración
   objetivo, hook mínimo, 0 música, etc.) sin tocar los agentes.

Los agentes evolucionan en `agents/crew/`; los proyectos solo cambian sus inputs. Eso mantiene la
crew **DRY, versionada y mantenible**.

---

## 5. Trazabilidad y seguridad

- Cada decisión creativa/técnica relevante se anota en `status.yaml > decisions[]` (date, phase,
  decision, rationale, made_by) — el Showrunner lo exige.
- La **versión legacy nunca se sobrescribe**: el Productor piloto crea una línea nueva
  (`pilot_v2/` o timeline versionado) y deja `output/` legacy intacto.
- Defaults del canal (LUT 65%, 0 música, fonts, −14 LUFS) mandan; cualquier override se documenta
  en `status.yaml > overrides[]`.
- Reglas globales no negociables del repo siguen aplicando (ver [`AGENTS.md`](../AGENTS.md) §12):
  nunca `git push` sin permiso, nunca borrar `raw/output/work` sin confirmar, nunca inventar
  pull-quotes.

---

**Versión del sistema:** 1.0 · **Creado:** 2026-06-18 · **Fuente narrativa:**
[`docs/GUIA_MAESTRA_CINE_YOUTUBE.md`](../docs/GUIA_MAESTRA_CINE_YOUTUBE.md) +
[`docs/premier/`](../docs/premier/).
