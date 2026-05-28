"""Validador de pacing sobre un timeline_v3.json.

Detecta el "valle de aburrimiento" — tramos largos sin pattern interrupt visual
o sonoro. La regla del nicho adventure/travel YouTube 2026 dice que cada 8-12s
debe haber UN evento perceptible: cut, overlay aparición, music change, speed
ramp, SFX. Si no, el espectador percibe estancamiento y abandona.

Eventos que cuenta como pattern interrupt:
  - Cut entre clips (boundary)
  - Aparición de title overlay (~0.4s después del cut)
  - Aparición de timestamp overlay
  - Aparición de pull_quote (quote_start)
  - Aparición de stats overlay
  - Chapter boundary
  - Music schedule change (volume jump)
  - SFX event
  - Speed ramp != 1.0 (la primera frame del clip donde aplica)
  - Ambient track on/off (timeline-level)

Reporta:
  - Stats globales: total eventos, gap promedio, gap máximo
  - Lista de gaps que exceden el umbral (default 12s)
  - Gaps por capítulo (para focalizar dónde mejorar)
  - Densidad de eventos por minuto (recomendado: 5-7/min para adventure)

Uso:
  python validate_pacing.py <timeline.json>
  python validate_pacing.py <timeline.json> --threshold=10   # más estricto (10s)
  python validate_pacing.py <timeline.json> --quiet          # solo warnings
"""
import json, sys, io, argparse
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def collect_events(timeline):
    """Devuelve lista ordenada [(t_abs, tipo, descripcion), ...] de todos los
    pattern interrupts detectables en el timeline."""
    events = []
    t_abs = 0.0

    for i, clip in enumerate(timeline["clips"]):
        clip_dur = (clip["out"] - clip["in"]) / clip.get("speed", 1.0)

        # CUT entre clips (el clip empieza)
        label = f"cut→{clip.get('src','?')[:18]}"
        if i == 0:
            label = f"start  {clip.get('src','?')[:18]}"
        events.append((t_abs, "cut", label))

        # Breathing room: clip marcado como "silencio intencional" — agrega evento
        # sintético al medio para que el validator no warning sobre el gap interno.
        if clip.get("breathing_room"):
            events.append((t_abs + clip_dur / 2, "breathing_room",
                           f"intentional · {clip.get('src','?')[:18]}"))

        # Speed ramp es un evento perceptual en si mismo
        if clip.get("speed", 1.0) != 1.0:
            events.append((t_abs + 0.01, "speed", f"speed={clip['speed']}"))

        # Title overlay aparece a 0.4-0.9s (fade in)
        if clip.get("title", "").strip():
            events.append((t_abs + 0.7, "title", f"\"{clip['title'][:30]}\""))

        # Timestamp aparece 0.3-0.8s
        if clip.get("timestamp", "").strip():
            events.append((t_abs + 0.55, "timestamp", clip["timestamp"][:20]))

        # Stats aparece 0.4-0.9s
        if clip.get("stats", "").strip():
            events.append((t_abs + 0.65, "stats", clip["stats"][:25]))

        # Pull-quote (puede ser a mitad del clip)
        if clip.get("pull_quote", "").strip():
            q_start = clip.get("quote_start", 1.0)
            events.append((t_abs + q_start, "quote", f"\"{clip['pull_quote'][:30]}\""))

        t_abs += clip_dur

    total_dur = t_abs

    # Chapters timeline-level
    for ch in timeline.get("chapters", []):
        events.append((ch["start"], "chapter", f"CH: {ch['title']}"))

    # Music schedule changes
    for seg in timeline.get("music_schedule", []):
        events.append((seg["end"], "music_chg", f"music vol→{seg['volume']}"))

    # SFX events (timing exacto)
    for sfx in timeline.get("sfx", []):
        events.append((sfx.get("at", 0), "sfx", sfx.get("src", "")[:25]))

    events.sort(key=lambda e: e[0])
    return events, total_dur


def find_gaps(events, threshold):
    """Encuentra todos los gaps consecutivos > threshold (segundos)."""
    gaps = []
    for i in range(1, len(events)):
        delta = events[i][0] - events[i-1][0]
        if delta > threshold:
            gaps.append((events[i-1], events[i], delta))
    return gaps


def chapter_for_time(t, chapters):
    for ch in chapters:
        if ch["start"] <= t < ch["end"]:
            return ch["title"]
    return "?"


def fmt_ts(s):
    m, sec = divmod(s, 60)
    return f"{int(m):d}:{sec:05.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline", help="Path al timeline.json")
    ap.add_argument("--threshold", type=float, default=12.0, help="Gap máximo aceptable en segundos (default 12)")
    ap.add_argument("--quiet", action="store_true", help="Solo imprime warnings, no stats globales")
    args = ap.parse_args()

    tl_path = Path(args.timeline)
    timeline = json.loads(tl_path.read_text(encoding='utf-8'))
    events, total_dur = collect_events(timeline)
    chapters = timeline.get("chapters", [])

    if not args.quiet:
        print(f"Timeline: {tl_path.name}")
        print(f"Duración total: {fmt_ts(total_dur)}  ({total_dur:.1f}s)")
        print(f"Clips: {len(timeline['clips'])}")
        print(f"Eventos totales: {len(events)}")
        print(f"Densidad: {len(events)/(total_dur/60):.1f} eventos/min  (target adventure: 5-7/min)")
        print(f"Threshold: gaps > {args.threshold}s se consideran problema")
        print()

        # Breakdown por tipo
        type_counts = {}
        for _, t, _ in events:
            type_counts[t] = type_counts.get(t, 0) + 1
        print("Eventos por tipo:")
        for t, c in sorted(type_counts.items(), key=lambda x: -x[1]):
            print(f"  {t:<12} {c:>4}")
        print()

    gaps = find_gaps(events, args.threshold)
    if not gaps:
        print(f"✓ Sin gaps > {args.threshold}s — pacing aceptable")
        return 0

    print(f"⚠️  {len(gaps)} gaps > {args.threshold}s detectados:")
    print()
    print(f"  {'GAP':<8}  {'EN':<10}  {'DESDE':<35}  {'HASTA':<35}  CHAPTER")
    print(f"  {'-'*8}  {'-'*10}  {'-'*35}  {'-'*35}  {'-'*20}")
    for prev, nxt, delta in sorted(gaps, key=lambda g: -g[2]):
        ch = chapter_for_time(prev[0], chapters)
        prev_desc = f"{prev[1]}:{prev[2]}"[:35]
        nxt_desc = f"{nxt[1]}:{nxt[2]}"[:35]
        print(f"  {delta:>5.1f}s   {fmt_ts(prev[0]):<10}  {prev_desc:<35}  {nxt_desc:<35}  {ch}")
    print()

    # Sugerencias
    print("Sugerencias para cerrar gaps grandes:")
    print("  - Agregar pull_quote a mitad del clip (frase memorable del transcript)")
    print("  - Agregar SFX (whoosh, motor rev) en el punto medio del gap")
    print("  - Insertar stats overlay temporal (123 KM, 1840 MSNM)")
    print("  - Cortar el clip en 2 sub-clips (forzar un cut)")
    print("  - Speed ramp 0.85x → 1.0x para crear un punto perceptual")
    print("  - Cambiar music_schedule en ese rango (volumen up/down)")

    return 1 if len(gaps) > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
