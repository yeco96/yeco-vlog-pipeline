# Paper edit v2 — turrialba (Primer Viaje con mi CRF250L)

> v2: reescrito tras feedback usuario (música muy alta, falta narrativa).
> Inyecta TODA la voz aprovechable del transcript: Guayabo, Sikirris,
> Peralta iglesias + trenes + río Reventazón + invento celular + duda lluvia.

**Historia elegida**: C_MODIFICADA — documental + 1ra vez + lluvia inesperada
**Título**: Primer Viaje con mi CRF250L
**Duración objetivo**: ~9 min (550s)
**Climax emocional**: el invento + duda antes de la lluvia (60-70%)
**Payoff visual**: la lluvia + llegada (80-95%)
**Hook**: "la paz, estar en lugares que no conozco"

---

## Notas editoriales

- **Música**: vol bajada a **0.10** (50%+ del default ~0.28). Sidechain duck del render_v3 silencia bajo voz.
- **Audio safety**: clips `GX011938/36/37/45/50` con audio sostenido alto (motor + viento). Whisper rescata voz limpia → mantenemos audio nativo en esos clips, NO mute. Sólo `GX011950` partes con audio ambiente del local → ducking + subs en pantalla.
- **Orientation fix**: `GX011932.MP4` forzado `final_flip:False` (estaba al revés en preview anterior).

---

## Aprobación

```yaml
approved: true
aprobado_por: claude_v2_para_yeco
fecha: 2026-05-28
```

---

## Beats estructurados

```yaml beats
beats:
  - n: 1
    src: GX011970.MP4
    in: 4.5
    out: 8.5
    rol: hook
    note: "Cold open lluvia — 'después de toda la lluvia que me llevé' (teaser sin contexto)"
  - n: 2
    src: GX011938.MP4
    in: 7.5
    out: 22.0
    rol: hook
    pull_quote: "la paz, estar en lugares que no conozco"
    note: "Hook nostálgico. Reflexión 'primera vez'"
  - n: 3
    src: GX011927.MP4
    in: 0
    out: 7
    rol: contexto
    title: "Primer Viaje con mi CRF250L"
    subtitle: "Cartago → Turrialba · marzo 2022"
    note: "Title card"
  - n: 4
    src: GX011927.MP4
    in: 16.7
    out: 30.3
    rol: contexto
    note: "'al menos ya he descartado el primer viaje que hago con ella' — presenta la moto"
  - n: 5
    src: GX011933.MP4
    in: 0
    out: 40
    rol: salida
    pull_quote: "quiero ir a conocer el monumento de Guayabo"
    note: "MONÓLOGO setup completo: 'ya me encuentro en Cartago, creo que Guayabo, quiero conocer el monumento o al menos los alrededores'"
  - n: 6
    src: GX011934.MP4
    in: 0.6
    out: 1.8
    rol: ruta
    note: "'¡Siguiente parada!' — transición rápida"
  - n: 7
    src: GX011936.MP4
    in: 63.0
    out: 78.0
    rol: ruta
    note: "'voy probándole una estufa al tiempo, vamos a ver qué tal me va' — voz en moto"
  - n: 8
    src: GX011937.MP4
    in: 9.9
    out: 45.6
    rol: paisaje_premium
    pull_quote: "está demasiado verde, hay hortalizas"
    note: "Paisaje cartagués: 'demasiado verde, hortalizas, está el río Fátima'"
  - n: 9
    src: GX011943.MP4
    in: 0.1
    out: 13.3
    rol: paisaje_premium
    note: "'Y de Mercado de los Val, esto es lo bonito… ¿Y aquí por dónde? ¿Por el río? Cataratas trillizas'"
  - n: 10
    src: GX011945.MP4
    in: 0
    out: 13.2
    rol: ruta
    pull_quote: "el camino no está muy bueno, pero eso es lo bueno"
    note: "'ahí hay un cruce que no va a dar hasta Sikirris, qué bonito… el camino no está muy bueno, pero eso es lo bueno, lo ideal'"
  - n: 11
    src: GX011948.MP4
    in: 0
    out: 40
    rol: contexto
    pull_quote: "me recomendó que fuera Peralta"
    note: "MONÓLOGO MAESTRO: 'paseo a desayunar, estoy cerca de Guayabo… me recomendó que fuera Peralta, hay una estación de tren antigua… acaba de intentar llover, no es muy posible que me vaya a mojar' — establece destino, clima, motivación"
  - n: 12
    src: GX011950.MP4
    in: 42.1
    out: 95.0
    rol: momento_humano
    note: "Encuentro con local: 'consulta, si quisiera ir a Peralta por dónde es mejor'. Audio nativo MUTE + subs en pantalla"
    mute_audio: true
  - n: 13
    src: GX011955.MP4
    in: 3.9
    out: 55.0
    rol: momento_humano
    pull_quote: "el 6 de Peralta, qué bonito"
    note: "Llega a Peralta — saludo al señor: 'cómo se llama aquí, el 6 de Peralta, qué bonito, la iglesia católica, esta es evangélica'"
  - n: 14
    src: GX011956.MP4
    in: 1.0
    out: 4.5
    rol: momento_humano
    note: "'y ahí vemos los trenes' — momento visual de los trenes abandonados"
  - n: 15
    src: GX011961.MP4
    in: 0
    out: 17
    rol: momento_humano
    pull_quote: "me da vergüenza grabarles los trenes"
    note: "CONFESIÓN GENUINA: 'perdón por no grabarles los trenes, había mucho ruido y mucha gente, me da vergüenza. Ya vamos saliendo de Peralta, camino hacia no sé dónde'"
  - n: 16
    src: GX011962.MP4
    in: 0
    out: 30
    rol: paisaje_premium
    pull_quote: "creo que por aquí pasa el río Reventazón"
    note: "'creo que por aquí pasa el río Reventazón, creo que ahí lo logré ver, qué será, qué será'"
  - n: 17
    src: GX011962.MP4
    in: 165
    out: 172
    rol: paisaje_premium
    pull_quote: "soy lejos, lejos, lejos de mi casa"
    note: "Reflexión nostálgica CENTRAL: 'soy lejos, lejos, lejos, lejos de mi casa'"
  - n: 18
    src: GX011950.MP4
    in: 0.2
    out: 38
    rol: climax
    pull_quote: "ahora necesito ver si lo logro reparar"
    note: "Problema técnico: 'no se me fue quebrando el estuche del celular… duré como 10 minutos buscándolo… ahora necesito ver si lo logro reparar'. Audio nativo OK acá (voz limpia)"
  - n: 19
    src: GX011952.MP4
    in: 1.8
    out: 25
    rol: climax
    pull_quote: "voy a hacerle un invento"
    note: "RESOLUCIÓN: 'voy a hacerle un invento a esto, a ver si ya no se zafa'"
  - n: 20
    src: GX011951.MP4
    in: 0
    out: 22
    rol: humor_caida
    pull_quote: "yo soy medio pobre, voy a hacer algún brete"
    note: "Humor protagonista: 'después de haber preguntado por dónde irme, me dijeron que estaba más feo por aquí. Yo soy medio pobre, voy a hacer algún brete al celular'"
  - n: 21
    src: GX011953.MP4
    in: 4
    out: 36
    rol: climax
    pull_quote: "¿dónde me estaré metiendo yo?"
    note: "PRE-CLIMAX: 'creo que ya debería ponerme la capa, no quiero la verdad, pero creo que ya debería. Voy a seguir así un rato, pasé a recordar el pueblo de Santa Teresa. ¿Dónde me estaré metiendo yo? ¡Hueco de allá!' — la duda emocional antes de la lluvia"
  - n: 22
    src: GX011969.MP4
    in: 3
    out: 13
    rol: payoff
    note: "'cartaguito… está oscuro el clima… pero qué el cerro' — entrada a la lluvia"
  - n: 23
    src: GX011970.MP4
    in: 0
    out: 24
    rol: payoff
    pull_quote: "después de toda la lluvia que me llevé"
    note: "Payoff narrativo: 'después de toda la lluvia, lleve la capa puesta, qué presa quitarme'"
  - n: 24
    src: GX011947.MP4
    in: 17.3
    out: 25.0
    rol: payoff
    note: "'voy a parar para que la gente vea eso, voy a llegar a conocer ahí' — anuncio llegada"
  - n: 25
    src: GX011970.MP4
    in: 23.8
    out: 31.2
    rol: cierre
    pull_quote: "pura vida"
    note: "'Gente, espero que hayan disfrutado el video. Pura vida'"

chapters:
  - title: "Salida — Cartago a Guayabo"
    start: 0
    end: 100
  - title: "Subida y paisaje"
    start: 100
    end: 220
  - title: "Peralta — iglesias y trenes"
    start: 220
    end: 320
  - title: "Río Reventazón"
    start: 320
    end: 390
  - title: "El invento y la duda"
    start: 390
    end: 490
  - title: "Lluvia y llegada"
    start: 490
    end: 560
```
