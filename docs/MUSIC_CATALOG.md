# 🎵 Music Catalog

Tracks descargados en `music/`. Por cada uno: mood, BPM aprox, uso recomendado.
Royalty-free de Pixabay Music + YouTube (No Copyright) — uso comercial OK.

## 📁 Organización por género

```
music/
├── 01_intro_adventure.mp3 .. 12_regreso_reflective.mp3   ← catálogo base (cinematic)
├── rock/
│   ├── 13_intro_cinematic_tension.mp3   (31s, build-up tenso para cold open)
│   ├── 14_funk_sport_motovlog.mp3       (186s, midtempo motovlog, vibe funk)
│   └── 16_rock_instrumental_outro.mp3   (110s, rock instrumental general-purpose)
└── cinematic/
    ├── 01_cinematic_postrock_drive.mp3  (154s, post-rock driving spine, offroad)
    ├── 02_tension_percussion_caida.mp3  (85s, percusión oscura tensa, caída)
    └── 03_piano_strings_reflective.mp3  (117s, piano+cuerdas reflexivo, outro)
```

> **NOTA**: el slot `15_*` está vacío — el track original ahí (`15_heavy_rock_offroad.mp3`)
> se eliminó el 2026-05-28 porque al usuario no le encajó el mood. Próximo
> track de rock va con `15_`.

> **Para descargar más música**: usar el agente `music-downloader` (global,
> `~/.claude/agents/music-downloader.md`). Maneja yt-dlp + verificación
> anti-cover + renombrado + update del catálogo. Solo decile el género y
> el mood (e.g. "bajame 3 latinos para video con tema costero").

**Géneros futuros** (mismo patrón `music/<genero>/<NN_descripcion>.mp3`):
- `rock/` — listo ✓
- `electro/` — pendiente
- `latino/` — pendiente
- `acoustic/` — listo ✓
- `country/` — pendiente
- `pop/` — pendiente
- `afro/` — pendiente

Para descargar a un nuevo género, usar yt-dlp directo:

```bash
YTDLP="C:/Users/Usuario/AppData/Local/.../yt-dlp.exe"
mkdir -p music/electro
cd music/electro
"$YTDLP" -x --audio-format mp3 --audio-quality 0 --max-downloads 1 \
  "ytsearch1:no copyright electro instrumental energetic" \
  -o "%(title).40s.%(ext)s"
```

⚠️ **Verificar siempre el título descargado**. Si suena a una canción conocida
(ej. "Chamber of Reflection" = Mac DeMarco), eliminar y re-descargar — el
search puede arrojar covers con copyright.

## 🎯 Cómo aplicar selectivamente

`render_v3.py` concatena los tracks de `timeline.music_tracks[]` con crossfade
y los loopea. El control fino se hace con `timeline.music_schedule[]` (piecewise
volume por tiempo). Para "silencio en sección X": `{end: T, volume: 0}`.

Ejemplo (providencia_v3): 1 track con 7 segmentos (música solo en cold open,
trillo, climax, regreso, outro — silencio en miradores, taller, paisaje):

```json
"music_tracks": ["rock/14_funk_sport_motovlog.mp3"],
"music_schedule": [
  {"end":  35, "volume": 0.22, "_chapter": "Cold open"},
  {"end": 401, "volume": 0.0,  "_chapter": "SILENCIO: salida + estallido + taller"},
  {"end": 515, "volume": 0.18, "_chapter": "Vuelta a ruta + barro"},
  {"end": 619, "volume": 0.22, "_chapter": "CLIMAX caídas"},
  {"end": 665, "volume": 0.16, "_chapter": "Regreso"},
  {"end": 722, "volume": 0.0,  "_chapter": "SILENCIO: catarata + almuerzo"},
  {"end": 784, "volume": 0.15, "_chapter": "Outro"}
]
```

⚠️ **Limitación del renderer actual**: si usás múltiples tracks, el playback
es SECUENCIAL con crossfade (no por chapter). Para 1 track por sección
específica, usar 1 track y modular con volume. Ver issue futuro:
"per-chapter track switching".

## 📜 Tracks disponibles

| # | Archivo | Mood | BPM aprox | Uso recomendado |
|---|---|---|---|---|
| 1 | `01_intro_adventure.mp3` | Cinematic build-up adventure | ~90 | INTRO montaje, cold open |
| 2 | `02_epic_climax.mp3` | Orchestral epic swell | ~120 | Climax del viaje, reveal destino |
| 3 | `03_scenic_inspiration.mp3` | Inspirational warm | ~100 | Paisaje, momentos contemplativos |
| 4 | `04_midtempo_background.mp3` | Calm midtempo cinematic | ~95 | B-roll, riding tranquilo |
| 5 | `05_main_alive.mp3` | Main title cinematic 4:43 (largo!) | ~110 | Track principal, viaje completo |
| 6 | `06_epic_adventure.mp3` | Epic adventure short | ~125 | Outro, intro corto |
| 7 | `07_caida_dramatic.mp3` | Dark dramatic minor | ~80 | CAÍDA, momentos tensos, drama |
| 8 | `09_reveal_mar.mp3` | Cinematic uplifting | ~115 | Reveal destino, primera vista mar |
| 9 | `11_camping_ambient.mp3` | Emotional piano violin ambient | ~70 | Camping, atardecer, intimidad |
| 10 | `12_regreso_reflective.mp3` | Reflective acoustic | ~85 | Día 2 regreso, contemplación |

## 🎵 acoustic — peaceful / contemplative / reflective

Curado para tono documental relajado: hiking, amanecer, naturaleza, paisaje
contemplativo. Sin épica forzada, sin percusión fuerte. Pads ambient + piano +
fingerpicking. **Royalty-free Pixabay Content License** (commercial OK, sin
attribution requerida).

| # | Archivo | Mood | Dur | Uso recomendado |
|---|---|---|---|---|
| 1 | `acoustic/01_dawn_sky_ambient.mp3` | Ambient pad pre-dawn | 177s | Cold open oscuro, subida nocturna, expectativa |
| 2 | `acoustic/02_sunrise_piano_emotional.mp3` | Cinematic piano sunrise | 114s | **Reveal amanecer**, payoff visual, momento cumbre |
| 3 | `acoustic/03_peaceful_guitar_travel.mp3` | Travel vlog suave acústico | 155s | Sendero, b-roll caminata, transiciones tranquilas |
| 4 | `acoustic/04_finger_picking.mp3` | Solo guitar fingerstyle | 33s | Detalles cortos, transición rápida, micro-momento |
| 5 | `acoustic/05_guitar_nature.mp3` | Acoustic group naturaleza | 132s | Regreso de día, paisajes con luz, conversación |
| 6 | `acoustic/06_peaceful_guitar.mp3` | Peaceful acoustic warm | 127s | Cierre cálido, outro, despedida |
| 7 | `acoustic/07_sunrise_grand_piano.mp3` | Solo piano + pad ambient | 40s | Introspección cráter, transición contemplativa |

**Cuando usarlos en lugar del catálogo base**: vlogs sin moto (hiking,
caminata, ciudad, café), o vlogs moto donde el tono es deliberadamente lento
(camping, atardecer largo, llegada tranquila). Evitar mezclar con `02_epic_climax`
ni `07_caida_dramatic` en el mismo timeline — chocan de tono.

## 🎯 Mapping mood → escenas típicas

### Cold open / momento dramático (#7, #1)
- Caídas, casi-caídas, tormentas
- Cuando algo "malo" o tenso pasa

### Intro/Salida del viaje (#1, #6)
- Setup, presentación, primeros minutos
- Building anticipation

### Riding largo / B-roll (#5, #4, #3)
- Carretera, off-road sin drama particular
- Cuando hay narración voz over

### Cultural moments (#3, #11)
- Encuentros con locales
- Comida típica
- Conversaciones tranquilas

### Climax / reveal (#2, #9)
- Llegada al destino épico
- Primera vista del mar/cima
- Momento de payoff narrativo

### Recovery / aftermath (#11, #12)
- Después de la caída
- Camping, descansos
- Reflexión

### Outro / cierre (#6, #1)
- Despedida, "300 km pura vida"
- Callback al intro

## 🎵 cinematic — hybrid post-rock / cinematic electro / tension

Curado para vlog moto offroad épico-documental estilo "punchy/estilizado". Percusión
que construye, post-rock instrumental con pulso, piano+cuerdas cinematico. Sin épica
orquestal tipo Inception, sin EDM pop, sin voz cantada. **Royalty-free Pixabay Content
License** (commercial OK, sin attribution requerida).

| # | Archivo | Mood | Dur | BPM aprox | Uso recomendado |
|---|---|---|---|---|---|
| 1 | `cinematic/01_cinematic_postrock_drive.mp3` | Post-rock driving cinematic | 154s | ~110 | Track "spine" offroad: subidas de barro, riding épico, b-roll adventure |
| 2 | `cinematic/02_tension_percussion_caida.mp3` | Dark percussive tension | 85s | ~120 | CLIMAX caída real, momento de impacto, suspenso pre-caida |
| 3 | `cinematic/03_piano_strings_reflective.mp3` | Cinematic piano strings warm | 117s | ~70 | Final reflexivo post-caída, outro documental, contemplación |

Fuentes Pixabay:
- `01_` → "Cinematic Post Rock" by SOULFULJAMTRACKS: https://pixabay.com/music/rock-cinematic-post-rock-255724/
- `02_` → "Cinematic Percussion Trailer (Beyond Horizons)" by Stockaudios: https://pixabay.com/music/suspense-cinematic-percussion-trailer-beyond-horizons-190750/
- `03_` → "Cinematic Inspirational Piano And Strings" by music_for_creator: https://pixabay.com/music/modern-classical-cinematic-inspirational-piano-and-strings-127170/

**Cuando usarlos**: vlogs offroad con drama real (caídas, barro, adrenalina) donde se
quiere vibe modern/cinematic diferente al catálogo base orquestal (01-12). El track `01_`
es loop-friendly a 154s; combinar `02_` solo en el segmento de climax (~30-85s); `03_`
para outro/reflexión sin que suene a fingerstyle folk.

## 🎵 Cómo agregar nuevas tracks

Editar `scripts/download_music_v3.py`:
```python
TRACKS = {
    "13_nueva_track_mood": "https://pixabay.com/music/<url>/",
    ...
}
```

Después: `python scripts/download_music_v3.py`

## 🔧 Cómo identificar el mood de una track desconocida

```bash
# Audio analysis automático
source .venv/Scripts/activate
python scripts/audio_analysis.py
# Revisar work/audio_analysis/*.json
# Buscar: BPM, spectral_centroid, energy
```

## 🚫 Géneros que NO bajar (no encajan con canal)

- ❌ EDM / Electrónica pop
- ❌ Reggaeton / Trap
- ❌ Música tropical/cumbia genérica
- ❌ Música épica gigante tipo Inception
- ❌ Música con voz cantada en cualquier idioma

(Ver `editorial/BRAND_IDENTITY.md` sección "Music Identity")

## 📝 Atribución

Pixabay Content License permite uso comercial sin atribución obligatoria.
Pero **buenas prácticas**: mencionar en YouTube description:

```
🎵 Música royalty-free de Pixabay Music:
• [Track 1 nombre]
• [Track 2 nombre]
Licencia: Pixabay Content License
```

`generate_youtube_description.py` lo agrega automáticamente.

## 💡 Sugerencias para futuras tracks

Si quieres ampliar la biblioteca, buscar en Pixabay con estos términos:
- `cinematic costa rica`
- `latin acoustic adventure`
- `tropical ambient cinematic`
- `motorcycle road trip music`
- `nature documentary uplifting`
- `epic uplifting orchestral`
- `dark cinematic suspense`

Y por cada uno verificar:
1. Duración (>1 min idealmente)
2. No tiene voz cantada
3. Loop-friendly (puede repetir sin notar)
4. BPM consistente
5. Licencia Pixabay Content License (uso comercial OK)
