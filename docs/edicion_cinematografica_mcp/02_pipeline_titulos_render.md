# 02 · Pipeline de títulos / SFX por código

> Los títulos cinematográficos NO se hacen en After Effects (no instalado, y no se puede operar GUI).
> Se generan **por código** y se importan a Premiere. Carpeta: `C:\Users\Usuario\Documents\silencio-titles\`

## Cómo funciona

`template.html` (diseño + animación por JS, determinista por frame) → **Chrome headless** (puppeteer-core)
screenshotea frame por frame a 30fps con fondo transparente → **ffmpeg** arma un `.mov` con **canal alfa**.

- `render.mjs` — args: `--type --duration --main --kicker --coords --quote --badge --accent --accent2 --ink --scale --routeW --out`
- Chrome: `C:/Program Files/Google/Chrome/Application/chrome.exe`
- Salidas en `out/*.mov`. Se importan con `import_media` y van en **Video 4** (pista de títulos),
  con `linkAudio:false`.

### ⚠️ GOTCHA ffmpeg (importante)
- `prores_ks` (ProRes 4444) tira `Failed to allocate packet of size...` en frames pesados (intro con
  barras + viñeta). → **Usar `-c:v qtrle -pix_fmt argb`** (QuickTime Animation, alfa, Premiere lo lee).
- **NO** usar grano SVG `feTurbulence` a pantalla completa → cuelga el render. Si querés grano: canvas
  de baja resolución o post-proceso ffmpeg.
- Render ~30–40s por clip.

## Los 3 tipos

- **`intro`** (cine): letterbox 2.4:1 + viñeta + revelado lento del título + push sutil (escala lenta).
  Deja FUERA el emblema/kicker (puro cine). Es el título de apertura.
- **`title`**: título sobre el clip (con emblema + kicker + ruta + datos).
- **`quote`**: pull-quote centrado-abajo con la línea de ruta + punto.

## Concepto visual "Bitácora de Ruta" (la firma)

- Una **línea de ruta punteada** por la que **viaja un punto** = el piloto avanzando (narra el viaje).
  Es el gesto de animación firma. En el intro/cierre el punto "llega" al destino.
- Un **emblema circular "CR"** (doble anillo) que hace eco al logo del canal.
- Fuente **Bahnschrift** (condensada) para títulos + **Consolas** mono para datos (tipo GPS/bitácora).
- Movimiento cinematográfico: fade + leve rise + easing (ease-out al entrar, ease-in al salir, NUNCA
  lineal). Stagger entre elementos. Hold largo.

## Recetas de render (ejemplos reales)

```bash
cd C:/Users/Usuario/Documents/silencio-titles

# Intro cine (título de apertura)
node render.mjs --type intro --duration 6500 --main "SILENCIO Y DIVISIÓN" \
  --coords "TARRAZÚ → DIVISIÓN" --accent "#D8B879" --accent2 "#3C8C46" --out cine_intro.mov

# Cierre (bookend)
node render.mjs --type intro --duration 6000 --main "DIVISIÓN" \
  --coords "FIN DE LA RUTA · PURA VIDA" --accent "#D8B879" --out cine_outro_division.mov

# Pull-quote
node render.mjs --type quote --duration 3800 --quote "no es un barro, es un mar de barro" \
  --accent "#D8B879" --out q_03.mov
```

### Batch de pull-quotes
Hay un `batch_quotes.mjs` que lee un CSV de pull-quotes (`tiempo,"texto",clip`) y renderiza todos.
**GOTCHA del parser CSV**: el texto va entre comillas y puede tener comas internas → usar
`/^([\d:]+),"(.*)",([^,]*)$/` (greedy entre comillas), NO un `.*?` no-greedy (corta en la 1ra coma).
Verificar SIEMPRE el manifest de textos antes de colocar.

## Preview sobre footage real (para juzgar antes de importar)
```bash
ffmpeg -ss 3 -i "<frame_del_video>.mp4" -ss 4.6 -i out/cine_intro.mov \
  -filter_complex "[0:v]scale=1920:1080,setsar=1[bg];[1:v]format=rgba[fg];[bg][fg]overlay=format=auto:shortest=1" \
  -frames:v 1 _prev.png
```
