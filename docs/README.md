# docs/ — índice de documentación del pipeline @yecoCR

Documentación del pipeline de producción de vlogs para
[@yecoCR](https://www.youtube.com/@yecoCR).

**Reglas operativas para cualquier agente AI**: `../AGENTS.md` (canonical portable — Cursor, Aider, Codex CLI, Cline, etc. lo cargan automático).
**Reglas Claude Code-específicas**: `../CLAUDE.md` (delega a `AGENTS.md`).
**Overview público del repo**: `../README.md`.

## 🎯 Empezá ACÁ

Por orden de prioridad para una AI o humano nuevo:

1. 🔴 **`COMO_HACER_UN_VIDEO.md`** — master playbook (entry point obligatorio)
2. 🔴 **`OBJETIVO.md`** — norte editorial del canal (manda sobre todo)
3. 🔴 **`projects/<viaje>/status.yaml`** — estado del viaje activo

---

## 📚 Índice categorizado

### Operativos del pipeline (consultar cuando se trabaja con video)

| Doc | Cuándo leer |
|---|---|
| `COMO_HACER_UN_VIDEO.md` | SIEMPRE — playbook 10 fases + índice scripts |
| `OBJETIVO.md` | Antes de cualquier decisión editorial |
| `PREFERENCES.md` | Defaults editoriales del canal (narrativo; números en `config/style_profile.yaml`) |
| `editorial/TIER_SYSTEM.md` | Al diseñar timeline — catálogo 18 mejoras |
| `reference/MULTI_PROJECT.md` | Al crear viaje nuevo / tocar `raw/` |
| `reference/ADRENALINE_SCORING.md` | Al interpretar `score_adrenaline.py` |
| `TROUBLESHOOTING.md` | Cuando algo falla |
| `MUSIC_CATALOG.md` | Al elegir música — tracks disponibles + mood |
| `PULL_QUOTES_GUIDE.md` | Al validar pull-quotes auto-generados |

### Setup / onboarding

| Doc | Cuándo leer |
|---|---|
| `setup/SETUP.md` | Primera instalación: Python, ffmpeg, venv, fonts |
| `setup/QUICKSTART_TUTORIAL.md` | Walkthrough end-to-end del primer video |

### Editorial / branding (narrativos, no operativos por script)

| Doc | Cuándo leer |
|---|---|
| `editorial/FILMING_PLAYBOOK.md` | Pre-viaje — qué filmar, shot list |
| `editorial/BRAND_IDENTITY.md` | Diseño thumbnails / overlays — voz, tono, paleta |
| `editorial/PUBLISHING_PLAYBOOK.md` | Antes de subir — títulos, cross-platform, analytics |
| `editorial/REFERENCE_CREATORS.md` | Cuando inspirarse — Sinewan, Itchy Boots, FortNine |
| `editorial/VIRAL_MOMENTS_CATALOG.md` | Análisis qué viraliza en moto-vlogs |

### Meta / contexto (no consultar para tareas operativas)

| Doc | Cuándo leer |
|---|---|
| `meta/FUTURE_IMPROVEMENTS.md` | Cuando hay tiempo libre — roadmap + research |
| `meta/BACKUP_STRATEGY.md` | Pre/post viaje grande — regla 3-2-1 |
| `meta/AI_CAPABILITIES_GAPS.md` | Honest assessment qué hace AI vs humano |

---

## 🔧 Configuración técnica

Los **valores numéricos** (loudness, sidechain, gap thresholds, hook score, fonts, etc.) viven en `../config/style_profile.yaml` (SSOT). Ver con:

```bash
python ../scripts/show_style.py                    # todo
python ../scripts/show_style.py --section audio    # una sección
python ../scripts/show_style.py <viaje>            # con override per-viaje
```

Los docs explican el **por qué editorial**. Si algún número aparece en un doc y también en `style_profile.yaml`, el .yaml manda.

---

## 🔄 Workflow para un viaje nuevo

Ver `COMO_HACER_UN_VIDEO.md` § "Pipeline detallado — 10 fases".

Resumen:
1. `python scripts/new_project.py <viaje>` + hardlink clips a `projects/<viaje>/raw/`
2. `python scripts/pretrip_brief.py <viaje>` (Fase 0)
3. Pipeline análisis (~60-90 min CPU sin atención)
4. Anotación humana vía `clip_summary.py` (~15-30 min)
5. Timeline + highlight reel + música + SFX (auto)
6. Render full
7. Post-render (SRT, thumbnail, description, Shorts)
8. `validate_upload_readiness.py` + validación humana

**Tiempo total**: ~3-5 hrs wall-clock · ~1.5-2 hrs atención humana.

---

## 📊 Dashboard de viajes

```bash
python scripts/pipeline_dashboard.py              # todos los viajes
python scripts/pipeline_dashboard.py --verbose
python scripts/query_decisions.py --viaje <X>     # audit decisiones
```
