# 03 · Inputs requeridos del usuario

Lo que necesito de ti POR PROYECTO + ONE-TIME.

## 🚀 ONE-TIME (ya respondidos, no preguntar más)

Estos están en `02_PREFERENCES.md`. Sólo actualizar si cambian:

- [x] Canal YouTube URL
- [x] Logo del canal
- [x] LUT preferido
- [x] Tipografías
- [x] Tier improvements seleccionados
- [x] Guion preferido (C+ Documental)
- [x] Estilo musical
- [x] Voiceover habilitado o no
- [x] Format / duración target
- [x] Hashtags estándar
- [x] Personas recurrentes (Yeco, Deiby)
- [x] Equipo (motos, cámara)
- [x] Convenciones de naming

## 📦 POR VIDEO (cada viaje)

### 🟢 Inputs MÍNIMOS (sin esto no arranco)

1. **Carpeta con clips raw GoPro**
   - Ruta absoluta o copiar a `projects/<viaje>/raw/`
   - Cualquier número de clips (típico 30-70)

2. **Nombre del viaje**
   - Para el output filename y title
   - Ejemplo: `"Los Santos a Quepos"`, `"Nicoya Loop 2026"`

3. **¿Es UN solo viaje o son múltiples mezclados?**
   - Si es múltiple, escoger cuál es el principal

### 🟡 Inputs ÓPTIMOS (mejoran calidad 10x — invertí 15-30 min)

4. **Anotación clip-por-clip** (usar `templates/clip_annotation.yaml`)

   Por cada clip importante anotá:
   - Qué hay (1 línea)
   - Timestamps específicos de momentos memorables (in/out)
   - Exclusiones explícitas
   - Personas visibles

5. **Momento de CLÍMAX del viaje** (la cosa más memorable)
   - Caída? Vista? Encuentro? Llegada?
   - Clip exacto + timestamp si lo sabes

6. **URLs de videos del canal "los mejores"** (para análisis de estilo si no usás defaults)
   - 2-3 URLs es suficiente

7. **Restricciones de privacidad**
   - ¿Algún local que aparece no quiere salir?
   - ¿Otro YouTuber/persona que cruzaste no quiere aparecer?
   - ¿Algún clip que prefieras NO mostrar?

8. **Datos del viaje** (para overlays + description)
   - Kilometraje real reportado por odómetro
   - Días totales
   - Eventos notables (caídas, cambios climaticos, encuentros)
   - Costo aprox (opcional)

### 🔵 Inputs OPCIONALES (nice to have)

9. **Música propia** si tenés (override de bajada Pixabay)
10. **Foto tuya + compañero** (uso en intro/outro)
11. **Voiceover grabado** (cambiaría el cold open)
12. **Texto custom del question hook** (default es `DE LA MONTAÑA AL PACÍFICO` o similar)
13. **Texto custom del thumbnail** (default es `<KM> KM EN MOTO`)
14. **Cambios al default**: ¿querés algún tier improvement distinto este video?

## ❌ Inputs que NO necesito (ya están en preferencias)

- Tier improvements selection
- Estilo musical
- LUT
- Formato/duración
- Hashtags estándar
- Logo
- Tipografías
- Capítulos sí/no
- Audio standard
- Etc.

## 📅 Timing recomendado de inputs

```
Día 1 (antes del viaje):  →  Decidir nombre del viaje, planificar ruta
Día 1-N (durante viaje):  →  Grabar con GoPro normalmente
Día N+1:                  →  Bajar todo a la PC
Día N+2:                  →  Hacer anotación clip-por-clip (30 min)
Día N+3:                  →  Pasarme todo y delegar
Día N+3 (3-5 hrs después): →  Tener el .mp4 listo para subir
```

## 🤖 Cómo pasarme los inputs

### Opción A — Conversación natural
> "Tengo nuevo viaje a Nicoya, los clips están en `D:/gopro/nicoya/`. Ruta fue Tarrazú → Nicoya → playa Negra → Tamarindo, 4 días, 580km. La caída no hubo pero sí nos perdimos 2 horas. Aquí va la anotación clip-por-clip [...]"

### Opción B — Estructurada
1. Llenar `templates/clip_annotation.yaml`
2. Guardar como `projects/<viaje>/clip_annotation.yaml`
3. Decirme: "Aplica el pipeline del seed sobre `projects/<viaje>`"

## ⏱️ ROI de los inputs

| Input | Tiempo tuyo | Mejora calidad |
|---|---|---|
| Clips + nombre | 5 min | Base — sin esto no hay video |
| Anotación clip-por-clip | 20-30 min | ⭐⭐⭐⭐⭐ (10x más narrativa) |
| Momento climax señalado | 1 min | ⭐⭐⭐⭐ (cold open perfecto) |
| Restricciones privacidad | 1 min | ⭐⭐⭐ (evita legal trouble) |
| Datos del viaje (km, días) | 2 min | ⭐⭐⭐ (stats reales en overlay) |
| Foto tuya + compañero | 5 min | ⭐⭐ (intro más humano) |
| Voiceover | 5 min | ⭐⭐⭐⭐⭐ (game changer) |
| Música propia | depende | ⭐⭐ (override de defaults) |

**Sweet spot recomendado**: invertir 30-40 min en (Clips + nombre + anotación + clímax + datos del viaje) = 90% del beneficio.
