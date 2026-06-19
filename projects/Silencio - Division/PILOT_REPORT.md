# 🧪 Prueba piloto — "Silencio - Division" v5 (sistema de agentes "Sala de Edición")

> Esta es la **primera corrida end-to-end** del sistema de agentes
> [`agents/`](../../agents/README.md) sobre un proyecto real. Demuestra el flujo completo
> (análisis → guion → retención → estructura → montaje → finishing → XML → QC → render) y produce
> entregables reales **sin tocar la versión legacy**.

---

## 0. Regla de oro cumplida: la versión legacy está intacta

| Versión | Vive en | Estado |
|---|---|---|
| **LEGACY (v4)** | `work/timeline_v4_prod.json`, `output/vlog_v4_silencio.mp4`, `output/Silencio - Division_premiere.xml`, sidecars `output/Silencio_-_Division_*` | **NO se tocó** |
| **PILOTO (v5)** | `work/timeline_v5_pilot.json`, `work/paper_edit_pilot.md`, `work/_agents/*`, **todo bajo `output/pilot_v2/`** | nuevo |

Nada del legacy se sobrescribió: el piloto usa nombres versionados (`v5`, `_pilot`) y una carpeta de
salida propia (`output/pilot_v2/`).

---

## 1. Qué mejoró el piloto vs el legacy (decisiones creativas)

Las mejoras salen del `status.yaml > pending` ("v2 Silencio: cierre emocional, de-wind dirigido,
sembrar loop de gasolina") + la [guía maestra](../../docs/GUIA_MAESTRA_CINE_YOUTUBE.md):

1. **Loop de gasolina sembrado temprano (mejora principal).** El legacy solo mencionaba la gasolina
   al final ("En reserva"). El piloto **planta el open loop a 4:52** con la línea literal del
   transcript *"a mí lo que me preocupa es que no tengo gasolina"* (clip GX014318) y un capítulo
   nuevo **"¿Y la gasolina?"** (3:42), y lo **paga al final** a 24:32 (*"yo llevo reservas ya"*) +
   cierre *"voy bajando"*. Esto convierte un dato suelto en una pregunta dramática que sostiene todo
   el video (técnica de open loops, guía §2/§7).
2. **Cierre emocional reforzado.** Se extiende el **silencio deliberado** (GX014310, ~14s de
   ambiente puro, 0 música) ANTES del payoff de gasolina, y se cierra con callback de bajada/regreso
   (Círculo de Harmon, beat "Cambio"). El gate G6_cierre pasó de 194s (FAIL) a 28s (PASS).
3. **Payoffs reposicionados** (31% / 62% / 89%) → G5_payoff pasó de FAIL a PASS.
4. **Pull-quotes redistribuidos** (17, a un promedio de ~90s, el cap del canal) para romper runs
   largos: el peor run bajó de 122s a 70s.

Resultado de pacing: **6/7 retention gates** (legacy 4/7). El único FAIL (G4, run de 70s @ 15:18)
es deuda heredada y atenuada; se cierra en Premiere con un overlay/SFX a mitad del run.

---

## 2. Cómo se usaron los agentes (flujo real de esta corrida)

| Agente | Produjo |
|---|---|
| 01 analista-narrativo | `work/_agents/01_story_brief.md` (logline, pregunta central, clímax validado) |
| 03 director-creativo | `work/_agents/03_vision.md` (tono, promesa, look intent) |
| 02 guionista | `work/paper_edit_pilot.md` + `work/_agents/02_pull_quotes.md` |
| 04 estratega-retención | `work/_agents/04_retention.md` (cold open, loop de gasolina, gate G0) |
| 05 arquitecto-escenas | `work/_agents/05_scene_map.yaml` |
| 06 editor | **`work/timeline_v5_pilot.json`** (4 pases, validate_pacing 6/7) |
| 07 continuidad | `work/_agents/07_continuity.md` (rotate180, gaps, chapters GX02/03/04) |
| 08 colorista | `work/_agents/08_color.md` (LUT 65%, look por capítulo) |
| 09 sonido | `work/_agents/09_sound.md` (silencios, de-wind de 5 clips, loudness) |
| 10 exportador-xml | `output/pilot_v2/Silencio - Division_pilot_premiere.xml` + sidecars |
| 11 control-calidad | `work/_agents/11_qc_report.md` (APROBADO con observaciones) |
| 12 productor-piloto | render + este `PILOT_REPORT.md` |

El flujo, los gates y los loops están definidos en [`agents/pipeline.yaml`](../../agents/pipeline.yaml).

---

## 3. Entregables del piloto (en `output/pilot_v2/`)

| Archivo | Qué es |
|---|---|
| `Silencio - Division_pilot_premiere.xml` | **XML FCP7 para Adobe Premiere** (corte v5, 52 clips, 9 caps). Incluye **markers semánticos** de la crew: `[AUDIO] de-wind`/`verificar de oído` (8), `[LOOP plant]`+`[LOOP payoff]` (gasolina), `[SILENCIO]`, `[THUMB]` — además de chapter/title/quote. Ver mejora del export abajo |
| `vlog_v5_silencio_pilot.mp4` | **Video terminado del corte v5 — FULL 1080p** — 25.58 min, 1920×1080 H.264, AAC, 3.7 GB. Con LUT 65%, rotate180, pull-quotes y loudnorm −14 LUFS horneados (render chunked 4×13 clips + concat) |
| `Silencio_-_Division_pilot_pull_quotes.csv` | 17 pull-quotes con timecode en la secuencia (para pegar en Premiere) |
| `Silencio_-_Division_pilot_chapters.txt` | 9 capítulos para la descripción de YouTube |
| `youtube_description_pilot.txt` | descripción YouTube lista |
| `yecoCR_Orange_and_teal_s065.cube` | el LUT del canal al 65% (importar en Lumetri) |

> El **video terminado** entregado es el **render full 1080p** (`vlog_v5_silencio_pilot.mp4`,
> 3.7 GB), generado con el método chunked (4 sub-timelines de ~13 clips renderizados full + concat
> stream-copy, ver §5) para evitar el OOM del one-pass. Se hizo liberando primero el render proxy
> previo; el disco quedó en ~6.8 GB. El proxy `_proxy.mp4` ya no está (regenerable con `--proxy`).

---

## 4. Cómo terminar este piloto a nivel profesional en Premiere

1. Importá `output/pilot_v2/Silencio - Division_pilot_premiere.xml`, relinkeá a `raw/` (full-res).
2. Aplicá color: Adjustment Layer sobre todo → Lumetri Look = `yecoCR_Orange_and_teal_s065.cube`
   (Intensity 65). Detalle por capítulo en `work/_agents/08_color.md`.
3. Audio (0 música): de-wind de los 5 clips de `work/_agents/09_sound.md`; respetá los silencios
   deliberados; master **−16 LUFS YouTube / −14 Shorts**, TP ≤ −1 dBTP.
4. Títulos: pegá los 17 pull-quotes del CSV (Bebas Neue, máx 1/90s). **Verificá de oído** los 5 ⚠️
   críticos (audio sin mic) antes de hornear — especialmente el de gasolina.
5. Ritmo: cerrá el run de 70s @ 15:18 con un overlay/SFX/sub-corte.
6. Export H.264 ~16 Mbps, AAC 320k, Max Render Quality.

Pasos detallados (genéricos del canal): `docs/premier/GUIA_EDICION_PREMIERE.md` y
`EDICION_MANUAL_PREMIERE.md`.

---

## 5. Cómo se hizo el render full-quality 1080p (✅ ya entregado)

Necesita **≥ 8-10 GB libres** (output ~3.7 GB + chunks temporales). El one-pass con 52 clips hace
OOM, así que se usa el método **chunked**:

```bash
# Preview rápido (proxy):
python scripts/render_v3.py "projects/Silencio - Division/work/timeline_v5_pilot.json" --proxy

# Full 1080p chunked (lo que se entregó): driver efímero que parte timeline_v5_pilot.json en
# 4 sub-timelines de ~13 clips, renderiza cada uno full (render_v3.py, target=youtube), concatena
# con ffmpeg -f concat -c copy y verifica. Con guardas de disco (aborta <4.5 GB):
python "projects/Silencio - Division/work/_tmp/render_pilot_full.py"
```

Resultado: `output/pilot_v2/vlog_v5_silencio_pilot.mp4` (25.58 min, 1080p, 3.7 GB). El campo
`output` del timeline ya apunta ahí, sin pisar el legacy.

El campo `output` del timeline ya apunta a `pilot_v2/vlog_v5_silencio_pilot.mp4`, así que el full no
pisa el proxy ni el legacy.

---

## 6. Cómo repetir el proceso en otro proyecto

```bash
python scripts/new_project.py "<viaje>"
# poblar raw/ + anotar clip_annotation.yaml
python scripts/orchestrator.py "<viaje>" --stage analysis     # Fase 3 (genera los JSON de la crew)
# Invocar la crew en el orden de agents/pipeline.yaml (o pedirle al agente `showrunner` que coordine):
#   01 analista → 03 director → 02 guion → 04 retención → 05 escenas → 06 editor
#   → [07 continuidad ∥ 08 color ∥ 09 sonido] → 10 export XML → 11 QC → 12 piloto (render)
```

El `style_override.yaml` y el `status.yaml` del proyecto modulan a los agentes (duración, hook
mínimo, 0 música, etc.) sin tocar las definiciones. Toda decisión queda en `status.yaml > decisions[]`.

---

**Corrida:** 2026-06-18 · **Sistema:** Sala de Edición v1.0 · **Resultado:** XML + corte v5 + reportes
de 11 agentes, legacy intacto, 6/7 retention gates.
