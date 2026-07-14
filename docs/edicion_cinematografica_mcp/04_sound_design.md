# 04 · Sound Design (música + ducking + ambientes + silencios)

> En videos de **0 música**, el SONIDO es la banda sonora. Es lo más cinematográfico que se puede sumar.

## A. Música suave + DUCKING (que no compita con la voz)

### Colocación
- Música en una **pista de audio dedicada** (debajo del diálogo). Solo en **paisajes / clímax**,
  no en diálogo denso ni en silencios protegidos.
- Niveles base bajos: **−15 a −18 dB** (con `adjust_audio_levels`, en dB).
- Tracks de la biblioteca: `C:\Users\Usuario\Videos\video\music\` (acoustic/, cinematic/, raíz).
  Nada de épica orquestal grande para este canal.

### Ducking (la clave) — `setup_ducking`
La música **baja sola cuando hay voz** y **sube en paisaje**. Cómo armar las ventanas SIN escuchar:
**por la estructura de la timeline** — los clips `[momento_humano]`, `declara la misión`, etc. = VOZ;
los `[paisaje]`/`[offroad]` = sin voz.

- `setup_ducking` usa **tiempos relativos al clip** (0 = inicio del clip de música). Convertir:
  `tiempo_relativo = tiempo_timeline − inicio_del_clip_de_música`.
- Params: `baseDb` (nivel sostenido sin voz), `duckingWindows:[{startTime,endTime,duckedDb}]`,
  `clipStartTime:0`, `clipEndTime:<duración>`, `fadeSeconds:0.5`.
- Receta de niveles: base **−15/−16**, ducked **−22 a −27** durante la voz. En el clímax, duck más
  suave (−22) para que el swell se sienta.

```
setup_ducking {clipId, baseDb:-16, clipStartTime:0, clipEndTime:154, fadeSeconds:0.5,
  duckingWindows:[{startTime:0, endTime:70.5, duckedDb:-26}]}
```

## B. Ambientes en capas (lo que da inmersión)

El sonido crudo de GoPro no alcanza. Sumar 4 camas (en una **pista de ambiente** aparte, muy baja):

| Capa | Dónde | Fuente usada |
|---|---|---|
| 🌊 **Río / quebrada** | cruces de agua | Freesound #469009 (CC0) |
| 🌬️ **Viento de altura / páramo** | tramos fríos, neblina | Freesound #266635 (CC0) |
| 🐦 **Pájaros de bosque nuboso** | paisaje selva | Pixabay #108380 |
| 🏍️ **Motor de moto lejano** | cama sutil bajo rodando | Freesound #83155 (CC0) |

Guardadas en `C:\Users\Usuario\Videos\video\sfx\ambient\`. Para conseguir más: **agente
`music-downloader`** (Pixabay/Freesound CC0, monetization-safe).

### Cómo colocarlas (porque `trim_clip` falla en audio)
**Hornear con ffmpeg** cada clip a la duración exacta del tramo, con fades y volumen bajo, ANTES de
importar. Luego `import_media` + `add_to_timeline` en la pista de ambiente.

```bash
# cortar ambiente: -ss <offset_fuente> -t <duración> + fade in/out + volumen bajo
ffmpeg -ss 8 -i ambient_river.mp3 -t 94 \
  -af "afade=t=in:d=3,afade=t=out:st=91:d=3,volume=0.12" -ar 48000 amb_river_94.mp3
```
- `volume` lineal: 0.06 (motor, casi imperceptible) … 0.13 (río). `bc` NO está → calcular el `st`
  (= duración − fade_out) a mano.
- Niveles sugeridos: río 0.11–0.12, viento 0.10–0.12, pájaros 0.09, motor 0.06.

## C. Silencios diseñados (breathing room) — el corazón del concepto

- Antes de los **beats grandes**, el ambiente se **desvanece a casi-cero** para que respiren.
- El beat de **"Silencio"** y **huellas de anta** (clímax) van en **silencio puro** (sin música ni
  ambiente añadido — solo el nat sound django). El contraste silencio→sonido carga el payoff.
- Implementación: que el clip de ambiente/viento **termine con fade-out largo unos segundos ANTES** del
  beat, y NO poner nada en el beat. (En "Silencio y División": viento termina ~19:15, huellas 21:58 y
  beat de Silencio 23:19 quedan limpios.)

## Silencios protegidos (NUNCA música/ambiente encima)
El beat de "Silencio" · el diálogo crítico (siembra/pago de loops, ej. gasolina) · los waypoints meta
del título · los respiros deliberados. **Master final: −16 LUFS, True Peak ≤ −1 dBTP.**
