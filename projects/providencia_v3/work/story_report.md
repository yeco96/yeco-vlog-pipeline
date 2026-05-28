# Story report — providencia_v3

> Resumen editorial para decidir QUÉ video se va a contar **antes** de tocar el timeline.
> Leer en 2-3 min. Después elegí historia + hook + climax abajo y corré `build_paper_edit.py`.

**Material**: 54 clips · 1h 24min raw
**Lugares detectados**: Copey, Santa María
**Brief editorial**: ver `pretrip_brief.md` (existe)

---

## Top 10 momentos candidatos

Picos detectados automáticamente (movimiento + audio + voz). El humano confirma.

1. **GX013962.MP4 @ 9:29**  score 54 — "cuidado choca"
2. **GX013962.MP4 @ 9:43**  score 52 — "cuidado choca"
3. **GX013962.MP4 @ 9:34**  score 50 — "cuidado choca"
4. **GX013962.MP4 @ 3:56**  score 48 — "si son chiquiticas se batalla en puta por lo que se hace"
5. **GX013950.MP4 @ 0:23**  score 39 — "La Jeep está mau. Uy! Uy!"
6. **GX013969.MP4 @ 1:02**  score 39 — "Sí, sí, pero voy a ver"
7. **GX013961.MP4 @ 1:03**  score 38
8. **GX013962.MP4 @ 4:25**  score 38 — "y si se descarga la batería, yo ando uno de bici"
9. **GX013969.MP4 @ 1:35**  score 38 — "Sí, sí, pero voy a ver"
10. **GX013969.MP4 @ 8:06**  score 37 — "Muy bien, muy bien"

## Top 5 frases (literales del transcript)

Para pull-quotes en pantalla. Minúsculas, puntuación viva, máx 1 cada ~90s.

1. _"lleno siempre de piedras, demasiadas piedras, no se que lo harán pero"_  (GX013949 @ 5:00)
2. _"para allá vamos, vamos varias motos y si no se que mas contarles"_  (GX013941 @ 0:16)
3. _"Bueno gente, no se que contarles la verdad, hace mucho no grabo videos"_  (GX013947 @ 0:15)
4. _"que si no se pone el cinturón no lo deja pasar de 20."_  (GX013950 @ 0:35)
5. _"No sé qué le está pasando a la cámara, se me está quedando pegada"_  (GX013956 @ 0:01)

## Top 5 paisajes

Wide premium para respiración visual / cierre / cold open contemplativo.

1. **GX013962.MP4**  (Copey)  · 709s
2. **GX013970.MP4**  (Santa María)  · 629s
3. **GX013969.MP4**  (Copey)  · 569s
4. **GX013949.MP4**  (?)  · 528s
5. **GX013971.MP4**  (?)  · 495s

## Posibles climax

2-3 candidatos a momento más fuerte del video. Elegí UNO en la decisión editorial abajo.

1. **GX013962.MP4 @ 9:29**  score 54 — "cuidado choca"
2. **GX013950.MP4 @ 0:23**  score 39 — "La Jeep está mau. Uy! Uy!"
3. **GX013969.MP4 @ 1:02**  score 39 — "Sí, sí, pero voy a ver"

## Descartes recomendados

Sugerencia AI — confirmá. Bajan duración total sin perder historia.

- GX013942.MP4 (24s) — medio sin contenido detectado
- GX013943.MP4 (10s) — corto, sin pico, sin voz
- GX013948.MP4 (37s) — medio sin contenido detectado
- GX013952.MP4 (37s) — medio sin contenido detectado
- GX013959.MP4 (6s) — corto, sin pico, sin voz
- GX013972.MP4 (25s) — medio sin contenido detectado
- GX013974.MP4 (6s) — corto, sin pico, sin voz
- GX013976.MP4 (6s) — corto, sin pico, sin voz

---

## Propuestas de historia (elegí UNA)

### A — Aventura con tensión  ⭐ encaja con el material

Hay un momento que estuvo a punto de salir mal. La historia se construye alrededor de esa tensión y la resolución.

**Hook tentativo**: "lleno siempre de piedras, demasiadas piedras, no se que lo harán pero"  (GX013949 @ 5:00)

### B — Ruta contemplativa

Paisaje y atmósfera son el protagonista. Pocos textos, música, silencios con vista. Tono Sinewan.

**Hook tentativo**: (usar plano wide del mejor paisaje sin frase)

### C — Itinerario por etapas

Cronológico estilo Itchy Boots: Copey → Santa María. Cada lugar es un capítulo. Mezcla micro-conflictos + encuentros + paisajes.

**Hook tentativo**: (abrir con vista del punto de salida + voz de Yeco diciendo destino)

## 3 títulos candidatos

(versión rápida — para más opciones: `python scripts/suggest_titles.py <viaje>`)

1. Santa María — En Moto Hasta el Final
2. De Copey a Santa María en Moto
3. Ruta Escondida a Santa María

**Thumbnail idea**: frame del mejor paisaje + texto corto (3-5 palabras) que prometa lo del título. Reusar `generate_thumbnail_variants.py`.

---

## Decisión editorial (llená esto y guardá el archivo)

```yaml
historia: A   # A | B | C
hook: "..."   # frase o descripción visual del primer corte
climax: GX0XXXXX   # nombre del clip elegido como climax
titulo_provisional: "..."
duracion_objetivo_min: 10   # 8-14 típico
descartes_confirmados: []   # lista de clips a excluir, copia de arriba
notas: |
  Cualquier ajuste / matiz que la AI no pudo detectar
```

Siguiente paso: `python scripts/build_paper_edit.py providencia_v3`
