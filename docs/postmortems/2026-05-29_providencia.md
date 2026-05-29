# Postmortem — providencia (Rutas Abandonadas en Providencia de Dota)

**Fecha de cierre**: 2026-05-29
**Tipo**: vlog 12:31, historia B (problema/reto, 2 arcos: mecánico + trillo)
**Material**: 54 clips GoPro + 1 chapter 2 nativo (GX023962), ~29 GB, 1h 24min raw
**Sesión**: AI-asistida (Claude), pipeline v1 oficial del repo
**Commit final**: `65e8fb3` (17 commits totales en la sesión)

---

## 0. Resumen

Proyecto de **restart desde Fase 0**. El directorio `projects/providencia_v3/`
ya tenía un render viejo (no publicado) que el usuario decidió descartar.
Archivamos lo viejo a `_archive/2026-05-28_restart_v2/` y arrancamos limpio.

Tomó **~17 horas de wall time** distribuidas en 2 sesiones (28 y 29 de mayo),
con ~70 min de análisis + ~70 min de iteración editorial + ~80 min de renders
+ resto en debugging de scripts y descarga de música.

El pipeline encontró **~15 bugs durables** que se fueron arreglando en el
camino. Esto significa que el próximo proyecto debería ser ~3-4 horas más
rápido por todo lo que ya está fixado.

---

## 1. Bugs descubiertos en scripts

### 1.1 `validate_pacing.py` G4 ignora SFX/chapter/Ken Burns globales

**Síntoma**: G4 fallaba con runs >30s incluso cuando había SFX impacts,
chapter breaks o Ken Burns en el medio. La docstring del script decía
"considera variation: pull_quote / SFX / chapter / overlay", pero el código
solo chequeaba `title/timestamp/stats/pull_quote` **por clip**, sin mirar
los eventos globales del timeline ni el campo `ken_burns` del clip.

**Fix aplicado** (durable en `scripts/validate_pacing.py`):
```python
variation_event_types = {"sfx", "chapter", "music_chg", "title", "quote", "stats", "timestamp"}
var_events_sorted = sorted([(t, typ) for (t, typ, _) in events if typ in variation_event_types])
...
has_global_event = any(t_abs <= t < t_abs + clip_dur for (t, _) in var_events_sorted)
has_ken_burns = bool(clip.get("ken_burns"))
if has_var or has_global_event or has_ken_burns or clip.get("speed", 1.0) != 1.0:
    ...  # reset run
```

### 1.2 `validate_pacing.py` G6 solo miraba `chapter_start`

**Síntoma**: G6 (cierre <60s) marcaba como "cierre" desde el último
`chapter.start`. Si en los últimos 90s había pull_quotes o SFX impacts, NO
contaban como anchor del cierre.

**Fix aplicado**: G6 ahora considera title/quote/stats/chapter starts +
SFX impacts (no whoosh, son chapter ends).

### 1.3 `render_v3.py` orden del audio chain rompe LUFS target

**Síntoma**: Render 1 salía con **LUFS -9.4** (target -14) y True Peak **+13.7 dB**
(target -1.5). Audio gritado y clipping severo.

**Causa raíz**: Dos bugs combinados:
1. Cada clip tenía `volume=1.60` hardcoded (`base_volume = 1.6 * vol_mult`),
   un boost de +4dB por clip antes del mix.
2. La master chain era `loudnorm → deesser → highpass → compand`. El
   `compand` con curva upward `-60/-40|-30/-15|0/-5` boost sonidos quiet
   por +15-20 dB **después** de loudnorm, rompiendo el target.

**Fix aplicado** (durable):
```python
base_volume = 1.0 * vol_mult  # no boost; loudnorm se encarga

# Master chain — orden correcto: dinámica primero, normalización final
fc.append(f"{mix_label}compand=...,deesser=...,highpass=f=80,{loudnorm}[afinal]")
```

Resultado v3: LUFS -13.9 ✓, TP -1.1 dB ✓.

### 1.4 35 scripts asumían `args.viaje` como slug puro

**Síntoma**: orquestar Fase 3 con `python scripts/X.py projects/<viaje>`
producía paths como `projects/projects/<viaje>/work/timeline.json`. Algunos
scripts crasheaban en Fase 6, 7, 9, 11.

**Causa raíz**: Migración incompleta del repo a `projects/<viaje>/`. Muchos
scripts construían `pdir = PROJ / "projects" / args.viaje` asumiendo que
`args.viaje` era un slug, no un path.

**Fix aplicado** (durable, vía migrador automático en `_tmp/migrate_viaje_arg.py`):

```python
arg_path = Path(args.viaje)
pdir = arg_path.resolve() if arg_path.is_dir() else (PROJ / "projects" / args.viaje)
```

Aplicado a 35 scripts (4 con VLOG_PROJECT_ROOT env var legacy + 21 con `pdir =
PROJ/...` + 10 helpers `find_timeline`/`load_timeline`).

### 1.5 `clip_annotation_to_timeline.py` genera timeline cronológico (gap del flujo)

**Síntoma**: Después de aprobar Fase 5 (paper_edit), corrimos
`clip_annotation_to_timeline.py` y el timeline salió **ordenado por
nombre de archivo** (GX013941, 42, 43, ...). No respetaba el paper_edit:
saltaba clips críticos (catarata, almuerzo, cierre) y ponía el climax al
58% en vez del 80%.

**Workaround durable**: Creamos `scripts/paper_edit_to_timeline.py` nuevo
que parsea un bloque ` ```yaml beats ` embebido al final del paper_edit.md
y construye el timeline respetando el orden narrativo.

Modificamos `build_paper_edit.py` para que emita el bloque YAML stub por
default en futuros proyectos.

### 1.6 `render_v3.py` espera `timeline.output` como string

**Síntoma**:
```
AttributeError: 'dict' object has no attribute 'replace'
```

`paper_edit_to_timeline.py` emitía `output` como dict (`{filename, fps, ...}`)
pero `render_v3.py` línea 558 hacía `out_name.replace(".mp4", "_proxy.mp4")`.

**Fix aplicado**: `paper_edit_to_timeline.py` ahora emite solo el filename
como string.

### 1.7 `generate_srt.py` hardcoded a `work/timeline.json` raíz

**Síntoma**:
```
FileNotFoundError: 'C:\\Users\\Usuario\\Videos\\video\\work\\timeline.json'
```

El script buscaba `WORK = Path(r"C:\Users\Usuario\Videos\video\work")` y
`timeline.json` (sin `_v3`).

**Fix aplicado**: migrado al patrón `project_dir`. Output al
`projects/<viaje>/output/<vlog>.srt` correcto.

### 1.8 `generate_final_thumbnail.py` hardcoded para viaje **montana**

**Síntoma**: Thumbnail generaba "300 KM EN MOTO" con frame de
`GX012988.MP4 @ 90s`. Datos de otro vlog.

**Fix aplicado**: refactor completo con `argparse` + auto-pick desde
status.yaml o timeline. Funciona para cualquier proyecto.

### 1.9 `validate_upload_readiness.py` picks Short en vez de vlog principal

**Síntoma**: FAIL "Aspect ratio 16:9" con detalle "1080x1920". El script
elegía el `vlog_v3_*.mp4` más reciente que era un SHORT (vertical), no el
vlog principal.

**Fix aplicado**: excluye nombres con `short`/`reel`/`tiktok` del candidato
principal.

### 1.10 `auto_reframe_shorts.py` no genera salida válida con vlogs largos

**Síntoma**: Output `_smart_vertical.mp4` de **0 bytes**. El filter_complex
generado para reframear 12 min de video con tracking dinámico crasheaba
silenciosamente.

**Workaround usado**: NO usar `auto_reframe_shorts` para el vlog completo.
En su lugar, **extraer segmentos de 60-80s** del mp4 final y aplicar
`convert_to_shorts.py` (que es simple blur background + center fit, sin
tracking). Esto generó los 6 Shorts narrativos correctamente.

### 1.11 SFX `impact_1.mp3` default suena a "eructo"

**Síntoma**: El usuario reportó "sonidos de eructos desagradables" en cada
punto donde el script puso SFX impact. Era el archivo `sfx/impact_1.mp3`
por sí mismo, ruidoso.

**Fix aplicado**: sintetizamos un impact limpio con ffmpeg (65Hz kick drum
0.4s con envelope + compresor):

```bash
ffmpeg -f lavfi -i "sine=frequency=65:duration=0.4" \
  -af "afade=t=in:st=0:d=0.005,afade=t=out:st=0.05:d=0.35,volume=4.0,
       acompressor=threshold=-15dB:ratio=8:attack=0.5:release=20,
       highpass=f=30,lowpass=f=200" \
  -c:a libmp3lame -b:a 192k sfx/impact_clean.mp3
```

Resultado: thump limpio profesional, sin "eructo". Lo usé en las 3 caídas.

### 1.12 Clips raw mucho más cortos que pedido (drift 103s)

**Síntoma**: Render full salió a **11:34 vs 12:31** esperado (drift -103s).

**Causa raíz**: Algunos clips no tenían toda la duración pedida en el
timeline. Ejemplo: pedía `GX013985 out=55s` pero el clip dura solo **5.97s**.
GX013990 (almuerzo) duraba 7.94s, no los 45s pedidos.

ffmpeg recorta silenciosamente sin error.

**Fix aplicado**: ajustamos el paper_edit con duraciones reales + 6 fillers
broll cercanos (GX013981/84/87/88/89/91) para llenar el gap. Drift final:
+0.5s ✓.

**Para futuros proyectos**: agregar pre-check en el flujo (¿script nuevo
`validate_timeline_clip_durations.py`?) que falle ANTES del render si algún
clip raw < `out` requested.

---

## 2. Comportamientos no documentados del pipeline

### 2.1 `render_v3.py` concatena tracks música SECUENCIALMENTE con crossfade

No permite "track A en chapter X, track B en chapter Y" arbitrario. Los
tracks se concatenan con `acrossfade` y luego `aloop=loop=-1`. El timing
de qué track se oye en qué momento depende de las **duraciones acumuladas
de los tracks**, no de los chapters.

**Workaround durable**: cortar cada track al duración EXACTA de su sección
con ffmpeg, y bajar `music_crossfade_seconds: 0.5` (vs default 2.0):

```bash
ffmpeg -ss 0 -t 35 -i 14_funk.mp3 -af "afade=t=out:st=33:d=2" _14_funk_intro_35s.mp3
ffmpeg -ss 0 -t 37 -i 16_rock.mp3 -af "afade=t=in:st=0:d=1,afade=t=out:st=35:d=2" _16_rock_segment_37s.mp3
```

Ahora el switch entre tracks cae casi exactamente donde lo quería el
schedule.

**Fix candidato**: render_v3 soportar `music_schedule[].track_idx` para
switching arbitrario sin truco de pre-cut.

### 2.2 `mute_audio: true` preserva la duración del clip

El script setea `achain = ["volume=0"]` (no remueve el audio). El video
y audio mantienen aspect/duración. Útil cuando un clip tiene canción
copyright nativa pero NO queremos perder la imagen.

Usado en GX013952 que tenía música ajena de fondo del grupo.

### 2.3 GoPro chapter naming `GX02NNNN`

Cuando GoPro corta archivos por límite 4GB, crea un "chapter 2" con prefix
`GX02` en vez de `GX01`. Tratar como continuación natural del mismo evento.

Caso real: `GX023962.MP4` es chapter 2 de `GX013962.MP4` (estallido de
Tobías, evento largo). Documentar en `status.yaml.overrides`.

### 2.4 Geocode confunde Providencia con Santa María/Copey

El script `geocode_route.py` consulta Nominatim y para Providencia de Dota
(pueblo chico dentro de distrito Copey) devuelve "Santa María → Copey".
La `youtube_description.txt` heredó esto. **Editar a mano** post-generación.

### 2.5 Whisper detecta música pero retorna 0 segments

Cuando un clip tiene audio musical (sin voz humana), Whisper devuelve
`segments: []` y `text: ""`. Útil para detectar clips muteable sin perder
narrativa.

Caso real: GX013952 (el grupo) tenía 0 segments → mute_audio sin culpa.

### 2.6 `validate_render.py` heurística orientation = falso positivo común

Compara brightness top vs bottom del frame; clips con dirt brillante abajo
o sky oscuro arriba pueden disparar falso positivo. Verificar contra
`orientation_final.json` (si todos los clips tienen `final_flip:true` y
el timeline tiene `rotate180:true`, son falsos positivos).

### 2.7 LUFS target del script es `-14` para youtube, no `-16`

`LOUDNORM_TARGETS["youtube"] = "loudnorm=I=-14:..."`. El `docs/PREFERENCES.md`
dice "-16 LUFS YouTube". Pero `validate_render.py` también chequea contra
`-16` (`-17 <= lufs <= -15`). Mensaje confuso: video puede pasar con LUFS
-14 (= target del render) y aparecer "off-target" en validate.

---

## 3. Lecciones editoriales

### 3.1 `build_paper_edit.py` produce 8 beats placeholder genéricos

El script auto-generado no respeta `historia: B` (problema/reto). Saca
"Hook paisaje → Title susurrado → ..." que es plantilla del C
(documental escénico). Para historia B con arcos cerrados, **reescribir el
paper_edit a mano** con 25-30 beats narrativos específicos.

En este proyecto pasamos de 8 beats auto-generados a **28 beats manuales**
(luego 40 con fillers). El timeline narrativo resultante tuvo el climax
al 78% en vez del 58% del auto.

### 3.2 Usuario prefiere SIN música a música mala

Cuando le mostré el v1 con música genérica del catálogo viejo, el usuario
dijo literalmente: *"prefiero mejor sin musica antes que mostrar esas
pistan tan intrusivas en el clip y de tan mal sonido"*.

**Regla**: si no estás seguro de la música, deja silencio + audio nativo.
Es más profesional que un track wrong.

### 3.3 Música selectiva por sección > música continua

v3 final tiene música solo en 2 secciones (cold open 0-35s + zona muteada
35-72s). El resto es audio nativo. El usuario aprobó esto como "mejor que
v1". Demuestra que el approach "silence in paisaje + climax narrativos"
funciona.

### 3.4 Cold open con 2 teasers (frase + caída) supera 1 teaser

El primer cold open era `GX013971 @ 2:37` ("uy uy uy") 3s. Después el
usuario pidió agregar una mini-intro de caída → quedó 2s "uy uy uy" + 3s
caída 1 trillo + 8s title. Más visceral, más promesa.

### 3.5 Thumbnail letterbox > thumbnail crop centro

Probamos 5 variantes (crop centro, varios `zoom_x`, horizontal, letterbox).
El usuario eligió **letterbox** (cada clip 960x540 centrado con bandas
negras top/bottom). Razón: el subject completo se ve sin recortes, las
bandas negras dan espacio para texto.

Promovido a flag durable `--letterbox` en `generate_split_thumbnail.py`.

### 3.6 Pull-quotes signature del canal son ORO

- `ARMANDO CÉSPEDES · ZAPOTAL` (mayúscula reveal del local) → emocional
- `vamos al cielo` (frase recurrente del canal sobre la catarata)
- `pura vida` (cierre cálido)
- `cuidado choca` (climax de tensión)

Cada uno conecta con un beat narrativo. Sin ellos, la información se pierde.

### 3.7 Trade-off documental: paisaje sostenido viola G4 pero es intencional

Cuando exploramos v5 (19:42 documental largo), G4 fallaba con runs de 113s
sin variación. Pero ese era el punto editorial: 65s sostenidos de paisaje
1794m post-trillo = "el viaje vale la pena". El script no entiende
intencionalidad.

**Lección**: usar G4 como guía, no como ley. En vlogs documentales, aceptar
runs largos si son paisaje intencional.

---

## 4. Lecciones de timing / workflow

### 4.1 Tiempos reales medidos

| Fase | Tiempo |
|---|---|
| 0 brief | ~10 min (con notas del usuario) |
| 1-2 hardlinks + proxies | ya hecho (sesión anterior) |
| 3 análisis completo | ~70 min (whisper 30 + intensity 20 + scoring 20) |
| 4 story_report + decisión | ~20 min |
| 5 paper_edit MANUAL | ~30 min (auto genera 8 placeholder, escribimos 28) |
| 6 timeline + cadena (música+SFX+KB) | ~15 min |
| 7 validate_pacing + 7 fixes iterativos | ~30 min |
| 8 preview proxy (5 iteraciones) | ~25 min (5 × 5 min) |
| 9 render full + validate | ~30 min |
| 10 SRT + thumbnail + description + 6 Shorts | ~20 min |
| 11 validate_upload_readiness + ajustes | ~10 min |
| **Total wall time** | **~4-5 horas** (sin contar debugging) |

Con los bugs durables ya fixados, el próximo proyecto debería bajar a
**~3 horas** wall time.

### 4.2 Render proxy ~5 min, render full ~30 min, render documental largo ~50 min

Importante saberlo para batchear. Render `--proxy` para iteración rápida
(LUT/grain off, 480p). Solo `--target=youtube` cuando todo aprobado.

### 4.3 Iterar paper_edit es BARATO; iterar timeline JSON también

Cambiar pull_quotes o reordenar beats en el paper_edit.md + re-correr
`paper_edit_to_timeline.py` + `validate_pacing.py` toma <1 min. Iterar
agresivo hasta que TODOS los gates pasen.

### 4.4 Renders en serie en background son perfectos para overnight

Lanzar `(render v4 && render v5)` en background con `run_in_background:true`
y dormir. ~80 min total. Resultados listos por la mañana.

---

## 5. Para el próximo viaje — checklist de "no olvidar"

- [ ] **ANTES de timeline final**: verificar duración raw de cada clip vs `out`
      pedido (`ffprobe -show_entries format=duration`). Catarata-style drift
      arruina renders.
- [ ] **Paper_edit NUNCA usar el auto**: reescribir 25-30 beats narrativos
      específicos. El auto es solo skeleton.
- [ ] **SFX impact**: NO usar `impact_1.mp3` default (suena a eructo). Usar
      `impact_clean.mp3` sintetizado.
- [ ] **Música**: si no hay opción buena, dejar silencio. Selectiva por sección
      > continua de fondo.
- [ ] **Pre-cut tracks de música** al duración exacta de cada sección + crossfade 0.5s.
- [ ] **Cold open**: 2 teasers (acción + visceral) > 1 teaser largo.
- [ ] **Thumbnail**: probar `--letterbox` primero. Si subject está descentrado
      en el frame, ajustar `--zoom-x-left` o usar `--split horizontal`.
- [ ] **GX02NNNN** check: si hay clips con `GX02*`, son chapter 2 nativo —
      documentar en `status.yaml.overrides`.
- [ ] **Geocode bias**: editar `youtube_description.txt` la sección "RUTA" a
      mano. Nominatim confunde pueblos chicos con el distrito padre.
- [ ] **G4 documental**: si vlog es documental largo con paisaje sostenido,
      aceptar G4 borderline (es intencional).
- [ ] **Shorts**: NO usar `auto_reframe_shorts` para vlog completo. Extraer
      segmentos de 60-80s y aplicar `convert_to_shorts.py`.
- [ ] **validate_upload_readiness**: ya excluye Shorts del candidato 16:9. ✓
- [ ] **LUFS target**: el script aim a -14 LUFS youtube (no -16 como
      PREFERENCES.md dice). Render correctamente sale a -13.9 ± 0.5.

---

## 6. Fixes candidatos para `docs/meta/FUTURE_IMPROVEMENTS.md`

(Los más impactantes ya están aplicados durante este proyecto. Lista de los
restantes:)

1. **`build_proxies.py`** — pendiente fix del bug `.tmp` Windows (heredado
   de postmortem turrialba).
2. **`auto_reframe_shorts.py`** — fallback funcional para vlogs largos (el
   actual genera 0 bytes silenciosamente).
3. **`generate_thumbnail_variants.py`** — todavía hardcoded a paths raíz
   (no migrado este proyecto). Hacer mismo refactor que `generate_final_thumbnail.py`.
4. **NEW** `validate_timeline_clip_durations.py` — pre-check de Fase 6: si
   algún clip pide `out > raw_dur`, falla con instrucción de ajustar.
5. **NEW** flag `--mood` o `--target-track` en `render_v3.py` para
   per-chapter track switching (vs sequential crossfade hack).
6. **`docs/PREFERENCES.md`** — actualizar LUFS target a `-14` (validate
   también, para que no de WARN false positive).
7. **`clip_annotation_to_timeline.py`** — si existe `paper_edit.md` con
   bloque `yaml beats`, usar ese orden. Sino, cronológico simple.
   (Hoy paper_edit_to_timeline.py es script separado — consolidar.)
8. **`geocode_route.py`** — fallback si Nominatim devuelve "distrito padre"
   en vez de pueblo (Providencia de Dota caso).
9. **`build_paper_edit.py`** — generar 20-25 beats inferidos de los
   transcripts top story + adrenaline, no 8 placeholders.

---

**Fin**. Próxima sesión que cierre un viaje: agregar otro archivo acá con
`YYYY-MM-DD_<slug>.md` y actualizar el índice en `README.md` de esta carpeta.
