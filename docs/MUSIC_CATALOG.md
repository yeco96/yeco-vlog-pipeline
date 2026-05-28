# 🎵 Music Catalog

Tracks descargados en `music/`. Por cada uno: mood, BPM aprox, uso recomendado.
Todos royalty-free de Pixabay Music (uso comercial OK).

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
