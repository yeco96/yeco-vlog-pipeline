# OBJETIVO — Norte editorial del canal @yecoCR

Este doc captura **qué querés lograr con el canal, qué NO se toca, qué se
mejora y por qué**. Basado en análisis de los 47 videos publicados del canal
(2020-03 → 2026-05), no en suposiciones.

Si lo de acá entra en conflicto con otro doc, **este manda**. Para defaults
técnicos ver `PREFERENCES.md`; para referentes ver `editorial/REFERENCE_CREATORS.md`.

---

## 1. Norte editorial

> Vlogs de aventura Costa Rica en moto + exploración, **duración data-driven
> según contenido** (idealmente 15-30 min, ver más abajo), en formato
> *documental itinerario*, con micro-conflictos reales narrados en voz tica
> auténtica. Foco geográfico en **viajes que salen de Los Santos** (el techo
> de views está afuera de la zona de casa). Calidad sobre frecuencia: **1
> vlog largo cada 3-4 semanas** + 1-2 Shorts cortados del mismo viaje.
> Hiking / parapente / escalada / 4x4 quedan como **specials 1-2 veces al
> año**, no como contenido regular.

### Duración — guía data-driven (no regla rígida)

7 de los top-10 hits del canal son >25 min. Pero eso es **correlación, no causa**. La causa es: viajes con mucho contenido editorial = videos largos = más tiempo de visualización = más push del algoritmo.

**Regla actualizada**: la duración la decide el **contenido real del
material**, no un target arbitrario.

Correr antes de tomar la decisión editorial:

```bash
python scripts/recommend_duration.py projects/<viaje>
```

El script computa duración óptima basándose en:
- Picos adrenaline (cada uno = 18s de impacto)
- Clips cinematográficos top (paisajes wide, 30s c/u)
- Clips narrativos (story score ≥40, 45s c/u)
- Lugares únicos visitados (geocode, 90s c/u)
- Multi-dim gems (top en ≥2 dimensiones, bonus 30s)
- Climax presente (+90s)
- Cap min 8 min, max 40 min, nunca >50% del raw disponible

**Cómo interpretar**:
- **<12 min recomendado**: el viaje no da para vlog largo. Considerá Short, o
  combinar con otro viaje. NO forces 25 min con relleno.
- **12-18 min**: vlog corto-medio. OK para viajes específicos (puro hiking,
  jornada de un día sin drama).
- **18-25 min**: sweet spot del canal. La mayoría de los viajes con riqueza
  editorial normal caen acá.
- **25-30 min**: viaje rico (caída + cultural moments + paisajes + 3+ lugares).
- **>30 min**: viaje muy rico. **Considerá serie de 2 capítulos** en lugar de
  single largo (mantiene retention entre episodios, ver § 2.4).

**Anti-pattern**: NO forzar duración para alcanzar 22-30 si el contenido no
da. Mejor 15 min sólidos que 28 con relleno. Mejor 35 min ricos partidos en
serie de 2× que un solo episodio de 35 que cansa.

Métricas norte (objetivos a 12 meses):

| Métrica | Actual estimado | Norte |
|---|---|---|
| Retention a 15% del video | 41.7% promedio (9 videos) | meta 6m: ≥ 55% · stretch 12m: ≥ 65% |
| Retention a 50% del video | 24.8% - 37.7% (rango) | meta 6m: ≥ 35% · stretch 12m: ≥ 45% |
| CTR thumbnail | desconocido (no importado) | ≥ 6% |
| Avg view duration | desconocido (no importado) | ≥ 40% del largo total |
| Likes / views | 5-8% (alto) | mantener ≥ 5% |
| Frecuencia | dispersa (2-4 / año desde 2024) | 1 long + 2 Shorts / mes |

> **Norte revisado 2026-05-28** con métricas reales de YT Studio (9 videos
> importados). El target original "≥70% retention a 30s" era inalcanzable —
> el mejor video del canal está en 53% a los 15%. Las metas se ajustaron a
> realistas-progresivas: 6 meses + stretch a 12. Hallazgo crítico: **el hook
> empeoró 2021→2026** (53% → 33%). Revisar qué cambió en la edición.
>
> CTR y avg-duration siguen pendientes: requieren export adicional del
> "Overview" CSV por video desde YT Studio (no incluido en los retention zips).

---

## 2. La esencia — qué NO se toca

Estos rasgos vienen del análisis del catálogo. Son lo que **funciona ya** y
lo que tu audiencia fiel premia (engagement 5-8%, vs 1-3% promedio YouTube).

1. **Aventurero casual zona Los Santos.** Tarrazú / Dota / Pérez Zeledón
   es tu ventaja competitiva — terreno que nadie en YouTube cubre como vos.
   18+ videos con esa base.
2. **Voz tica auténtica, no influencer pulido.** Slang: *pura vida, mae,
   diay, qué chiva, tuanis*. Pull-quotes literales, sin parafrasear. Ver
   `feedback_pull_quotes.md`.
3. **Micro-conflictos reales como gancho narrativo.** Tu firma en títulos
   es *"me caí"*, *"no logramos terminar"*, *"me dio MIEDO continuar"*,
   *"un carro se salió del camino"*, *"me ofrecen un trago"*. No paisaje
   épico, no "ride to X" — siempre algo que pasó.
4. **Series numeradas cuando el viaje da.** 7zero1, Los Santos 1-3,
   Trocha 1-2 mantienen 60-80% de retention entre capítulos. Es tu
   formato más sólido **cuando aplica**.
5. **Mix moto + bajar de la moto.** Hiking en medio del viaje, charla con
   locales, comida típica. Te diferencia de los "puristas moto" — pero
   estos lateralidades quedan **dentro** del vlog principal, no como
   videos separados (para eso están los specials).
6. **Compañero recurrente Deiby aparece natural.** No se presenta
   explícito (ver `PREFERENCES.md` § Personas recurrentes).

---

## 3. Lo que la data muestra que falla

Identificado sobre los 47 videos publicados.

| Problema | Evidencia | Costo |
|---|---|---|
| **Frecuencia inconsistente** | 2021: 14 videos · 2022: 12 · 2023: 6 · 2024: 2 · 2025: 4 · 2026: 1. Sin ritmo el algoritmo te desfavorece. | Crecimiento estancado |
| **Dispersión de contenido** | Moto + hiking + parapente + escalada + vlogs cama + anuncios hardware en el mismo canal. YouTube no sabe a quién recomendarte. | CTR bajo en sugeridos |
| **Títulos estilo 2018** | Pipes excesivos `\| \| \|`, MAYÚSCULAS frecuentes, branding `yecoCR` al final. Hoy gana título limpio + curiosity gap corto. | Hits son outliers de SEO ("Licencia A1 A2 A3" con 21K), no fórmula replicable |
| **Series infraexplotadas** | Sólo 3 series en 47 videos. Las que tenés retienen muy bien. Deberían ser el formato default cuando hay material. | Cada video pelea solo en el algoritmo |
| **Salir de Los Santos vende más** | Top hits son Nicoya (17K), Hotel Río Negro (12K), Osa (6K), Chirripó (3.7K), Rincón Vieja (5K). El 60% del catálogo es Los Santos. | Tope de techo en views |
| **Sin Shorts modernos** | "AVANCES" de 40s pero no Shorts verticales como funnel. | Discovery cero por TikTok-style |
| **Variedad sin foco** | Hiking/parapente/escalada como videos sueltos diluye la promesa al algoritmo. | Audiencia incorrecta empuja CTR/retention abajo |
| **Cold open largo en videos nuevos** (2025+) | Auditoría visual 2026-05-28: Hotel Río Negro 2025 tarda 52s en mostrar el título oficial (trailer-style cinematic). Videos 2021 (mejor retención) mostraban título a los 2-7s. Caída entre 5s y 90s: 2021 = -27 pts, 2026 = -46 pts. | Pierde la audiencia que sí enganchó en el primer impacto. La estructura "trailer Netflix" funciona donde hay suscripción cautiva, en YouTube castiga |

---

## 4. Decisiones tomadas

| # | Decisión | Razón |
|---|---|---|
| 1 | **Hiking, parapente, escalada, 4x4 → specials 1-2 al año, NO regulares** | YouTube necesita foco para recomendar. Estos diluyen la promesa "motoaventura" |
| 2 | **Calidad sobre frecuencia: 1 vlog largo cada 3-4 semanas** | La audiencia tolera espera por calidad (engagement 5-8% lo prueba) |
| 3 | **Viaje activo Los Santos → Puriscal: single 25 min, NO serie** | La historia es continua, no hay 2 días claramente distintos. Serie sólo cuando el viaje da para 2+ capítulos genuinos |

Cuando se tomen nuevas decisiones que afecten el norte, anotarlas acá con
fecha y razón.

---

## 5. Referentes — qué tomar de cada uno

Inspiración, no clonación. Tu esencia tica + casual no se reemplaza.

| Referente | Qué imitar | Qué NO copiar |
|---|---|---|
| **Charly Sinewan** | Pacing lento intencional, cómo respira un plano largo, primera persona reflexiva | Voiceover grabado (vos no grabás VO) |
| **Itchy Boots (Noraly)** | Episodios numerados, autenticidad sin filtro, trial-and-error visible, cadencia semanal | Drone shots pulidos (no tenés dron) |
| **FortNine** | Hook duro primeros 15s, estructura argumentativa | Tono editorial / análisis técnico |
| **Lexie Limitless / MagaaaBassMan / Pows Around The World** | Thumbnails con cara + texto grande de 3 palabras, edición moderna | Producción cara |
| **Yes Theory** | Cold open con tensión, sin logo / sin intro pesada | Drama actuado |

Detalle por referente en `editorial/REFERENCE_CREATORS.md`.

---

## 6. Formato de apertura — OPENING_90S_PRO

Estándar editorial para los primeros 90 segundos de cada vlog. Surge de
auditar la caída de retención del § 3 (Cold open largo en videos nuevos:
"trailer Netflix" castigado) y combinar lo que funciona en Charly
(historia primero) + Itchy Boots (objetivo del episodio claro en 30s).

Los 5 segmentos son **rango**, no rígidos. Lo que no se puede mover son
las **reglas duras**.

### Estructura por segmento

| # | Tiempo | Segmento | Contenido | Required |
|---|---|---|---|---|
| 1 | 0–20s | Cold open | Micro-conflicto real del episodio (3-5 cortes top adrenaline). Sin contexto largo. Ya implementado por `build_highlight_intro.py` | ✅ |
| 2 | 20–30s | Promesa narrativa | Una frase clara: "qué pasó hoy y por qué importa". Overlay título o voz del rider | ✅ |
| 3 | 30–33s | Brand intro | Título grande emerge sobre plano en movimiento. **Máximo 3s.** Opt-in mientras no haya identidad de motion graphics establecida | ❌ opcional |
| 4 | 33–70s | Talking head | Yeco a cámara o voz crudo: ruta, compañeros, objetivo del día, riesgo real | ✅ |
| 5 | 70–90s | Cronología arranca | Primer evento real del viaje en orden estricto cronológico | ✅ |

### Reglas duras (NO negociables)

1. **Brand intro ≤4s.** Si tenés motion del logo, no más de 4s antes de devolver acción.
2. **CTA prohibido antes de 60s.** Nada de "suscribite", "dale like", "comentá" en el primer minuto. Te castiga retención.
3. **Recap ≤12s** si el video es capítulo 2+ de una serie. Más recap mata retención nueva.
4. **Cold open debe tener payoff** en el episodio. Si abrís con caída, esa caída se ve después en su contexto. Sino es trampa al espectador.
5. **Cronología estricta después de 90s.** El cold open es la única licencia de mostrar-fuera-de-orden. El resto va lineal.

### Por qué este formato y no "trailer Netflix"

El audit del canal (§ 3) mostró que los videos 2025+ que abren con
trailer cinematográfico de 50+s pierden -46 puntos de retención entre
5s y 90s. Los videos 2021 (mejor retención) mostraban título a los 2-7s.
En YouTube no hay suscripción cautiva — si no enganchás en los primeros
segundos, te van.

### Implementación

| Componente | Lugar |
|---|---|
| Defaults numéricos (timings, gates) | `config/style_profile.yaml § opening_90s` |
| Receta operativa paso a paso | `COMO_HACER_UN_VIDEO.md § Fase 5b` |
| Validación automática | `scripts/validate_upload_readiness.py` (warn fuerte si no pasa) |
| Override per-viaje | `templates/style_override.yaml` § "OPENING_90S overrides" |

### Excepciones legítimas

- **Viaje contemplativo sin picos** (estilo poas): `--cuts 3` en
  highlight_intro + `min_hook_score: 60` en override
- **Capítulo 2+ de serie**: permitir `no_recap_over_s: 15`
- **Viaje con sponsor real**: activar `brand_intro.required: true`

Cualquier excepción debe documentarse en `status.yaml.overrides` con razón.

---

## 7. Implicancias prácticas (qué cambiar en el pipeline)

Estas son las traducciones operativas del norte. Cada una toca un doc o
script concreto.

1. **Duración default 22-30 min** (era 12-16). Actualizar `PREFERENCES.md`
   § Format/Duración y § Estructura típica de timeline.
2. **Política de specials** — cuando un viaje no es moto-aventura (puro
   hiking, parapente, etc), publicarlo igual pero etiquetado como special.
   Máximo 1-2 al año. Anotarlos en `status.yaml` con `tipo: special`.
3. **Pipeline de Shorts del mismo viaje** — cada vlog largo debe rendir
   2 Shorts verticales (highlight + gancho). Hoy se hace uno; subir a dos.
4. **Auditar título antes de publicar**:
   - Sin pipes excesivos (máximo 1)
   - Sin MAYÚSCULAS más allá de 1-2 palabras pico
   - Sin tag `yecoCR` al final (el canal ya es el branding)
   - Con micro-conflicto o sorpresa, no descripción
5. **Thumbnail con cara + texto 3 palabras**. Reemplaza el default actual
   ("16 best-of, elegir #3").
6. **Series numeradas sólo cuando el viaje genuinamente da para 2+ caps**.
   No forzar.

---

## 8. Qué falta para cerrar el norte

- Conectar YouTube Studio para llenar las métricas "desconocido" en § 1.
- Auditar la edición real de 3 hits (Hotel Río Negro 2025, Nicoya 2024,
  7zero1 cap1 2021) para ver si pull-quotes, ritmo de corte, color y
  música ya están al nivel o hay brecha. Descarga en
  `reference/videos/yeco_ref/`.
- Definir subscriber count objetivo a 12 meses una vez se vea el actual.
