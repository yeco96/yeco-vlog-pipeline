# Postmortem — turrialba (Primer Viaje con mi CRF250L)

**Fecha de cierre**: 2026-05-29
**Tipo**: vlog 8:43, documental nostálgico ("primera vez con la moto")
**Material**: 43 clips GoPro, 37 GB, 1h 57min raw
**Sesión**: AI-asistida (Claude), pipeline v1 oficial del repo
**Commit final**: `af51530`

---

## 1. Bugs descubiertos en scripts

### 1.1 `build_proxies.py` falla con paths `.tmp` en Windows

**Síntoma**: 43/43 clips fallan con
```
[AVFormatContext @ ...] Unable to choose an output format for 'projects\turrialba\raw_proxy\GX011927.MP4.tm'
```

El script genera un archivo temp `<name>.MP4.tm` y luego rename, pero
ffmpeg no infiere el formato del `.tm` (Windows path con backslash).

**Workaround usado**: hardlinkear los LRV nativos de GoPro directamente como
`.MP4` en `raw_proxy/`:

```python
import os
for f in os.listdir('raw_proxy'):
    if f.endswith('.LRV'):
        num = f.replace('GL','').replace('.LRV','')
        os.link(f, f'GX{num}.MP4')
```

`render_v3.py --proxy` los lee transparentemente. El hardlink cuesta 0 GB.

**Fix sugerido** (`docs/meta/FUTURE_IMPROVEMENTS.md` candidate): cambiar
`build_proxies.py` para forzar `-f mp4` cuando el temp termine en `.tm`, o
usar extensión `.mp4.tmp` (con punto antes), o renombrar atomic via tempfile.

### 1.2 `auto_reframe_shorts.py` crashea con error -22 (ffmpeg)

**Síntoma**:
```
[vost#0:0/libx264 @ ...] Could not open encoder before EOF
Task finished with error code: -22 (Invalid argument)
```

El filter_complex generado con el if-chain dinámico de crop centroid es
demasiado largo o tiene problema de syntax. ffmpeg lo rechaza antes de
arrancar el encoder.

**Workaround usado**: shorts a mano con ffmpeg directo, blur background
estilo TikTok estándar:

```bash
FILTER='[0:v]vflip,hflip,split=2[v1][v2];
[v1]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2[bg];
[v2]scale=1080:608[fg];
[bg][fg]overlay=0:(H-h)/2,format=yuv420p[v]'
ffmpeg -ss 32 -t 30 -i raw/GX011950.MP4 \
  -filter_complex "$FILTER" -map '[v]' -map '0:a?' \
  -c:v libx264 -crf 23 -c:a aac ...
```

Sale parecido en calidad, mucho más estable, y permite escoger el segmento
a mano desde `vertical_candidates.json`.

**Fix sugerido**: en `auto_reframe_shorts.py` agregar fallback a "crop
estático + blur" si el filter_complex con tracking falla. Y limitar el
length del if-chain (probable que pase un cap de ffmpeg).

### 1.3 `extract_gps_batch.py` muy lento bajo contención CPU

`gopro-to-gpx.py` invoca a ffmpeg como subprocess por clip. Cada clip
toma:
- **Sin contención CPU**: ~1 min/clip ⇒ 43 min total.
- **Con Whisper + Intensity corriendo en paralelo**: 5-15 min/clip
  ⇒ proyección **5-12 horas** total.

Hubo 1+ hora de stall total (0 progreso) cuando los 3 análisis corrían a
la vez. Tras matar GPS y dejarlo solo, arrancó pero los 5 primeros clips
tomaron 23 min.

**Workaround usado**: diferir GPS al final. No es bloqueante para el
timeline (solo lo necesitás para mapa overlay tipo Sinewan / coordenadas
en descripción).

**Fix sugerido**: que `extract_gps_batch.py` tenga un flag `--lazy` o
imprima un warning al inicio si detecta que Whisper/Intensity están
corriendo. Idealmente, batch con multiprocessing reduce 5-10x el tiempo
porque el bottleneck es subprocess startup, no CPU.

### 1.4 Whisper / Intensity / GPS sin `python -u` no escriben al log

Sin `-u` (unbuffered), `python script.py > log.txt` no flushea stdout
hasta que el buffer (8 KB) se llena o el proceso termina. Con scripts
que toman 30+ min, no hay visibilidad del progreso.

**Workaround usado**:
```bash
python -u scripts/whisper_batch.py projects/<viaje> > log.txt 2>&1
```

**Fix sugerido**: agregar `sys.stdout = io.TextIOWrapper(sys.stdout.buffer,
line_buffering=True)` al inicio de cada script de análisis. Algunos ya lo
tienen (Whisper sí, GPS no, Intensity no).

### 1.5 `orientation_combine` falsos positivos (GoPro al revés que NO está)

`orientation_final.json` marcó `GX011932.MP4` como `final_flip: True`
(meta + cv ambos vote True), pero al renderizar quedó **al revés** (visible
en preview a los 1:04).

Hipótesis: ffmpeg autorotate basado en metadata `rotation=-180°` aplica el
flip primero, y luego `render_v3` aplica `final_flip=True` encima → **doble
flip = upside-down**.

**Workaround usado**: override manual en el JSON:
```python
of['GX011932.MP4']['final_flip'] = False
of['GX011932.MP4']['override_reason'] = 'usuario reporto al reves en preview 1:04'
```

`validate_render` reportó 2/30 frames upside-down post-fix (uno más sin
identificar, asumido tolerable por no detectarlo el usuario en preview).

**Fix sugerido**: que `render_v3` o `orientation_combine` decidan UN
canal de truth (ya sea autorotate de ffmpeg, ya sea `final_flip` manual)
y desactiven el otro. La doble fuente es lo que rompe.

---

## 2. Comportamientos no documentados del pipeline

### 2.1 `build_paper_edit.py` produce solo un esqueleto de 4 beats

El playbook habla de `paper_edit.md` como la "fuente de verdad antes del
timeline". En realidad el script produce:

```
Hook destino     | clip cliché del climax
Title + ruta     | (placeholder)
Climax           | clip cliché del climax (mismo)
Cierre           | (placeholder)
```

Eso NO es un paper edit ejecutable. Hay que reescribirlo a mano agregando
los beats reales con `in/out` específicos del transcript. Se pueden
extender a 20-30 beats fácilmente.

**Implicación**: Fase 5 del flujo (pausa humana 5 min) es realmente
**15-30 min de trabajo editorial** la primera vez. El nombre "paper edit"
es engañoso si esperás que el script lo escupa completo.

### 2.2 `build_story_report.py` usa fallbacks genéricos cuando faltan inputs

Si `geocode.json` no existe (porque `extract_gps_batch` aún no corrió o
está parcial), el script propone títulos genéricos tipo:

```
1. Costa Rica — En Moto Hasta el Final
2. Camino a Costa Rica | Costa Rica Off-Road
3. Ruta Escondida a Costa Rica
```

— irrelevantes al viaje. Hay que editar el `story_report.md` a mano antes
de mostrarlo al usuario, o el "documento editorial principal" sale fuera
de contexto y el usuario lo va a rechazar.

**Implicación**: arrancar GPS antes que el story_report si querés que el
script salga con destino correcto. O, si vas a refinar a mano, escribir
el header + observaciones de Claude antes de la sección 12.

### 2.3 Whisper agrupa silencio en segmentos largos falsos

Si un clip tiene 200s con voz solo en los primeros 5s y silencio + ruido
ambiente después, Whisper a veces emite **un solo segment de 200s** con
solo la voz inicial como `text`. Eso confunde scripts que asumen
`start..end` = voz real.

Ejemplo del proyecto:
```
GX011947 [24.8-162.8] "¿Tiene plata?"   ← 138 segundos para "¿tiene plata?"
GX011952 [1.8-100.3] "voy a hacerle un invento..."  ← 99s para una frase
```

**Filtro recomendado** al leer transcripts:
- Ignorar segments con `dur > 50s`, o
- Tomar solo los primeros ~5-10s del segment como "voz real".

### 2.4 LUFS target -16 (doc) vs -14 (script) — usar el del script

`docs/PREFERENCES.md` dice "-16 LUFS YouTube". `render_v3 --target=youtube`
usa **-14 LUFS** (estándar actual de YouTube, 2024+). El script está bien;
el doc está desactualizado. `validate_render` warna por la diferencia pero
no bloquea.

**Acción pendiente**: actualizar `docs/PREFERENCES.md` a `-14 LUFS`.

---

## 3. Lecciones editoriales

### 3.1 Leer **todos** los transcripts antes del story_report — no solo `story_score_top`

El script `score_story.py` selecciona los top-N clips por relevancia
narrativa. Pero esos top-N no agotan la voz aprovechable. En este
proyecto, frases como:

- `GX011938`: "**la paz, estar en lugares que no conozco**" → hook nostálgico perfecto
- `GX011961`: "**perdón por no grabarles los trenes, había mucho ruido y me da vergüenza**" → confesión genuina
- `GX011962`: "**soy lejos, lejos, lejos de mi casa**" → reflexión central
- `GX011953`: "**¿dónde me estaré metiendo yo?**" → pre-climax emocional

— NO estaban en el top-10. Sin leer los 43 transcripts, el video sale
genérico ("documental con micro-conflictos") en lugar de personal
("primera vez aprendiendo, miedo, asombro, soledad").

**Regla nueva**: antes del paper_edit, leer 100% de los transcripts.
~30 min de trabajo, paga 10x en calidad del cierre.

### 3.2 Para vlogs nostálgicos, opción C (escénico) gana a opción B (problema)

El script recomendó "Opción B: problema/reto" basado en heurística de
mention-of-problem (estuche celular se zafó). Pero el brief decía "no
fue épico, no hubo drama, fue pacífico" — el "problema" no daba para
sostener 15 min.

**Lección**: cuando el brief contradice la heurística del story_report,
el brief manda. La Opción C ("documental con micro-tensiones") fue la
correcta: dejó la cadena y la lluvia como beats menores dentro de un arco
mayor de "primera vez aprendiendo".

### 3.3 El climax emocional ≠ el climax visual

El timeline puso primero el clip de lluvia como `climax` (porque era el
beat visualmente más impactante). Pero el climax emocional real era el
**invento** (problema sin resolver → resolución solo, sin ayuda). La lluvia
es **payoff**, no climax.

Cambio de roles en paper_edit:
```yaml
- climax: GX011950 (problema 64%) + GX011952 (invento 68%)
- payoff: GX011969 (lluvia b-roll 78%) + GX011970 (lluvia voz 88%)
```

Eso arregló G5 (`payoff_position` 55-85%) y sentó mejor narrativamente.

### 3.4 Música default 0.28 es DEMASIADO alta para vlog contemplativo

El user pidió bajar dos veces: primero a 0.112 (-60%), después a 0.035
(-87% del default). Final: vol = 0.035 = casi imperceptible bajo voz, leve
colchón en zonas sin voz.

**Default sugerido** por categoría de vlog:
- Aventura épica: `vol=0.28` (default actual está OK)
- Documental/nostálgico: `vol=0.10`
- Contemplativo puro: `vol=0.05`

Considerar agregar flag `--mood=contemplative` a `music_scheduler.py`
que ajuste vol global por categoría.

### 3.5 Pull-quotes desbloquean retention gates G2/G4 fácil

`validate_pacing` falla G2 (promesa <20s) si no hay `pull_quote` en el
primer beat con voz. Y falla G4 (carretera <30s sin variación) si hay un
run largo de cuts sin overlay. Agregar `pull_quote: "frase del transcript"`
al paper_edit en 2-3 beats clave fixea los dos.

Las frases NATURALES del propio Yeco son las mejores pull-quotes (no
banners robóticos). Ver `docs/PULL_QUOTES_GUIDE.md` + memoria
`feedback_pull_quotes.md`.

---

## 4. Lecciones de timing / workflow

### 4.1 Tiempos reales medidos

| Tarea | Tiempo doc | Tiempo real |
|---|---:|---:|
| `inventory` + `detect_rotation` | <5 min | 3 min ✅ |
| `whisper_batch` (43 clips, 1h57m audio) | ~25 min | 29 min ✅ |
| `analyze_intensity` (43 clips) | ~25 min | ~50 min (CPU contention) |
| `extract_gps_batch` (43 clips) | ~10 min | ~60-90 min (CPU contention) ⚠️ |
| `detect_orientation_cv` | ~10 min | ~7 min ✅ |
| Refinar `paper_edit` a mano | 5 min (doc) | ~30 min |
| `render_v3 --proxy` (8:43 video) | 5-15 min | 3 min ✅ |
| `render_v3 --target=youtube` full | 25-40 min | ~35 min ✅ |

**Total atención humana**: cercano al rango doc (50-75 min).
**Total CPU**: ~5h (1h más que doc por GPS lento).

### 4.2 NO correr los 3 análisis pesados en paralelo

`whisper_batch + analyze_intensity + extract_gps_batch` simultáneos =
contención brutal de CPU. GPS literalmente se detuvo (0 progreso en
60+ min).

**Orden recomendado**:
1. `inventory` + `detect_rotation` (rápidos, paralelos OK)
2. `extract_gps_batch` **solo** (~30-45 min sin contención)
3. `whisper_batch` **solo** (~25-30 min)
4. `analyze_intensity` **solo** (~25-30 min)
5. `detect_orientation_cv` + `orientation_combine` (rápidos, paralelos OK)
6. Resto de scores (segundos cada uno, paralelos OK)

Total secuencial: ~2h CPU. Vs paralelo: 1-3h dependiendo de contención.
La diferencia es que en secuencial **se ve el progreso real** y no hay
stalls inexplicables.

### 4.3 Iterar `validate_pacing` es barato — usalo agresivo

Cada ciclo `editar paper_edit → paper_edit_to_timeline → music + sfx +
ken_burns → validate_pacing` toma ~30s. Iterar 2-3 veces hasta que G1-G7
quedan verde es estándar. NO tratar de pasarlos todos en la primera
pasada.

---

## 5. Para el próximo viaje — checklist de "no olvidar"

- [ ] Antes de `build_proxies.py`: hardlinkear LRVs como `.MP4` manual si el script falla.
- [ ] Correr análisis **secuencial**, no paralelo (whisper, intensity, gps).
- [ ] Usar `python -u` para TODOS los scripts en background que escriben a log.
- [ ] Leer 100% de los transcripts antes del story_report (~30 min).
- [ ] Editar header de `story_report.md` con datos reales del brief antes de mostrarlo al usuario.
- [ ] Refinar `paper_edit.md` a mano con timecodes reales del transcript (NO usar el esqueleto del script tal cual).
- [ ] Si vlog contemplativo: bajar `music_schedule[].vol` post-music_scheduler a `~0.05-0.10` directo en el timeline JSON.
- [ ] Agregar `pull_quote` a 2-3 beats para pasar G2 y G4 de `validate_pacing`.
- [ ] Verificar `orientation_final.json` overrides si el preview muestra clips al revés.
- [ ] `auto_reframe_shorts` puede crashear → fallback ffmpeg manual con blur background ya documentado.
- [ ] GPS se puede diferir al final (no bloquea timeline). Mapa overlay es post-render.
- [ ] LUFS target real del script es `-14`, no `-16` como dice `PREFERENCES.md`.

---

## 6. Fixes candidatos para `docs/meta/FUTURE_IMPROVEMENTS.md`

(Resumido de las secciones 1 y 2 — los más impactantes.)

1. `build_proxies.py` — fix path `.tm` Windows ⇒ habilita Fase 2 sin manual hack.
2. `auto_reframe_shorts.py` — fallback a crop estático si filter_complex falla.
3. `extract_gps_batch.py` — multiprocessing o batch con N workers ⇒ 5-10x speedup.
4. Todos los scripts de análisis — `sys.stdout = TextIOWrapper(..., line_buffering=True)` al inicio.
5. `orientation_combine` + `render_v3` — decidir UN canal de truth, no doble flip.
6. `build_paper_edit.py` — generar 15-20 beats inferidos del transcript, no 4 placeholders.
7. `build_story_report.py` — si `geocode.json` no existe, dejar destino en `<TBD>` y NO inventar "Costa Rica" como fallback.
8. `music_scheduler.py` — flag `--mood=contemplative|adventure|epic` que ajuste vol default.
9. `docs/PREFERENCES.md` — actualizar LUFS target a `-14`.

---

**Fin**. Próxima sesión que cierre un viaje: agregar otro archivo acá con el
formato YYYY-MM-DD_<slug>.md, y actualizar el índice en `README.md` de
esta carpeta.
