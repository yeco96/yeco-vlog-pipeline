r"""Ajusta clip.out al downbeat más cercano de la música activa en ese momento.

Lee `timeline.json` y las caches `music/<track>.beats.json` (de analyze_music_beats.py).
Calcula tiempo absoluto de cada clip en el video final, encuentra el downbeat
musical más cercano dentro de la tolerancia, y ajusta clip.out a ese tiempo.

NO sobrescribe el timeline original. Escribe `timeline_snapped.json` al lado.

Reglas:
  - Solo afecta clips marcados con "snap_to_beat": true (default false)
  - Tolerancia ±0.25s por default (--tolerance)
  - El primer track de music_tracks se asume arranca en t=0 del video final
  - Si music_schedule existe, considera el cambio de track en cada segment
  - Snap reduce o extiende duración (in/out diff cambia)
  - Por cascada: si clip N se acorta, clip N+1 arranca antes en t_abs

Uso:
  python scripts/snap_timeline_to_beats.py projects/<viaje>/work/timeline_v3.json
  python scripts/snap_timeline_to_beats.py <timeline> --tolerance=0.4
  python scripts/snap_timeline_to_beats.py <timeline> --all  # ignora flag y snappea TODOS
"""
import os, sys, json, io, argparse
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
MUSIC_DIR = PROJ / "music"


def load_beats(music_track_name):
    """Lee music/<track>.beats.json. Devuelve dict o None."""
    p = MUSIC_DIR / (music_track_name + ".beats.json")
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding='utf-8'))


def find_nearest_beat(t_target, downbeats_s, tolerance):
    """Busca el downbeat más cercano a t_target dentro de tolerance.
    Devuelve t_snapped o None si nada dentro de tolerancia."""
    if not downbeats_s:
        return None
    best = min(downbeats_s, key=lambda b: abs(b - t_target))
    if abs(best - t_target) <= tolerance:
        return best
    return None


def music_track_at_time(t_abs, music_tracks, schedule, beats_cache):
    """Devuelve (track_name, t_within_track) en t_abs del video final.

    Mapping:
      - Si music_schedule existe: índice del segmento = índice de track. t_within = t_abs - cumulative_before_segment.
      - Si no: concat secuencial de tracks. Usa beats_cache[track]['duration_s'] para cumular.
        Cuando t_abs supera la suma total, hace loop (módulo).
    """
    if not music_tracks:
        return None, None
    if schedule:
        cur_offset = 0
        for i, seg in enumerate(schedule):
            if t_abs < seg["end"]:
                track_idx = min(i, len(music_tracks) - 1)
                return music_tracks[track_idx], t_abs - cur_offset
            cur_offset = seg["end"]
        track_idx = min(len(schedule), len(music_tracks) - 1)
        return music_tracks[track_idx], t_abs - cur_offset
    # Concat secuencial: necesita duraciones de cada track (del beats cache)
    track_durs = []
    for t in music_tracks:
        if t in beats_cache:
            track_durs.append(beats_cache[t].get("duration_s", 60.0))
        else:
            track_durs.append(60.0)  # fallback estimación
    total = sum(track_durs)
    if total <= 0:
        return music_tracks[0], t_abs
    # Loop si excede
    t_mod = t_abs % total
    cum = 0
    for i, dur in enumerate(track_durs):
        if t_mod < cum + dur:
            return music_tracks[i], t_mod - cum
        cum += dur
    return music_tracks[-1], t_mod - cum


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline_path", help="Path al timeline.json")
    ap.add_argument("--tolerance", type=float, default=0.25,
                    help="Tolerancia de snap en segundos (default 0.25)")
    ap.add_argument("--all", action="store_true",
                    help="Snap TODOS los clips, ignora flag snap_to_beat")
    args = ap.parse_args()

    tl_path = Path(args.timeline_path).resolve()
    timeline = json.loads(tl_path.read_text(encoding='utf-8'))
    music_tracks = timeline.get("music_tracks", [])
    schedule = timeline.get("music_schedule", [])

    if not music_tracks:
        print("[WARN] timeline sin music_tracks — nada que snappear")
        sys.exit(0)

    # Pre-cargar todos los beats
    beats_cache = {}
    for t in music_tracks:
        b = load_beats(t)
        if b:
            beats_cache[t] = b
            print(f"  beats cache OK  {t}  tempo={b['tempo_bpm']} downbeats={len(b['downbeats_s'])}")
        else:
            print(f"  beats cache MISS  {t}  (correr analyze_music_beats.py primero)")

    if not beats_cache:
        print("[ERR] Ningún beats cache encontrado. Correr scripts/analyze_music_beats.py")
        sys.exit(1)

    clips = timeline["clips"]
    print(f"\nTimeline: {len(clips)} clips, music_tracks={len(music_tracks)}")
    print(f"Modo: {'TODOS los clips' if args.all else 'solo clips con snap_to_beat=true'}")
    print(f"Tolerancia: ±{args.tolerance}s")
    print()

    # Calcular t_abs acumulado y aplicar snap
    t_abs = 0.0
    n_snapped = 0
    n_skipped = 0
    n_no_beat = 0

    for i, clip in enumerate(clips):
        if clip.get("mute_audio") or clip.get("act") == "cold_open":
            # No snap a clips con cold open / muted (música no relevante)
            dur = (clip["out"] - clip["in"]) / clip.get("speed", 1.0)
            t_abs += dur
            continue

        should_snap = args.all or clip.get("snap_to_beat", False)
        if not should_snap:
            dur = (clip["out"] - clip["in"]) / clip.get("speed", 1.0)
            t_abs += dur
            n_skipped += 1
            continue

        speed = clip.get("speed", 1.0)
        dur_orig = (clip["out"] - clip["in"]) / speed
        t_out_abs = t_abs + dur_orig

        # Música activa en t_out_abs
        track, t_within = music_track_at_time(t_out_abs, music_tracks, schedule, beats_cache)
        if track not in beats_cache:
            n_no_beat += 1
            t_abs += dur_orig
            continue

        downbeats = beats_cache[track]["downbeats_s"]
        # t_within es donde dentro del track musical. Buscar downbeat cercano.
        snapped_t_within = find_nearest_beat(t_within, downbeats, args.tolerance)
        if snapped_t_within is None:
            n_no_beat += 1
            t_abs += dur_orig
            continue

        # Calcular nuevo t_out_abs
        delta = snapped_t_within - t_within
        new_out = clip["out"] + delta * speed
        # Validar que clip no sea negativo
        if new_out - clip["in"] <= 0.5:
            n_no_beat += 1
            t_abs += dur_orig
            continue
        clip["out_orig_before_snap"] = clip["out"]
        clip["out"] = round(new_out, 3)
        clip["snap_delta_s"] = round(delta, 3)
        n_snapped += 1
        t_abs += (clip["out"] - clip["in"]) / speed

    out_path = tl_path.with_name(tl_path.stem + "_snapped.json")
    out_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"=== Resumen ===")
    print(f"  Snapped:        {n_snapped}")
    print(f"  Skipped (sin flag): {n_skipped}")
    print(f"  Sin beat cercano:   {n_no_beat}")
    print(f"  Duración final:     {t_abs:.1f}s ({t_abs/60:.1f} min)")
    print(f"\nGuardado: {out_path}")
    print(f"Para renderizar: python scripts/render_v3.py {out_path}")


if __name__ == "__main__":
    main()
