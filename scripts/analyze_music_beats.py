"""Analiza música de music/ con librosa, extrae tempo + beat times.

Cachea cada análisis en music/<track>.beats.json para que los timeline builders
puedan snappear cortes al beat más cercano.

Output JSON por track:
  {
    "filename": "01_intro_adventure.mp3",
    "duration_s": 152.3,
    "tempo_bpm": 124.5,
    "beats_s": [0.51, 0.99, 1.47, ...],     # beat times (start of each beat)
    "downbeats_s": [0.51, 2.43, 4.35, ...], # estimated downbeats (every 4th beat usually)
    "beat_interval_s": 0.48                 # average gap entre beats
  }

Uso:
  python analyze_music_beats.py                 # analizar todos los music/*.mp3
  python analyze_music_beats.py track.mp3       # uno solo
  python analyze_music_beats.py --force         # regenerar
  python analyze_music_beats.py --dir=<custom>
"""
import json, sys, io, argparse, time
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

import numpy as np
import librosa

PROJ = Path(r"C:\Users\Usuario\Videos\video")

AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg"}


def analyze_track(audio_path):
    """Devuelve dict con tempo, beats, downbeats. Carga en mono a 22050Hz (suficiente para beat tracking)."""
    t0 = time.time()
    y, sr = librosa.load(str(audio_path), sr=22050, mono=True)
    duration = librosa.get_duration(y=y, sr=sr)

    # Beat tracking — tempo + tiempos de beats
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr, units='frames')
    # librosa 0.11+ devuelve tempo como array (1,) — normalizar a scalar
    tempo_bpm = float(np.asarray(tempo).flatten()[0])
    beats_s = librosa.frames_to_time(beat_frames, sr=sr).tolist()

    # Downbeats heurístico: cada 4to beat (asume compás 4/4)
    # Librosa no tiene downbeat detection nativa sin madmom. Esta es aproximación
    # razonable para tracks royalty-free típicos (mayoría son 4/4).
    downbeats_s = beats_s[::4]

    beat_interval = float(np.diff(beats_s).mean()) if len(beats_s) > 1 else 0.0

    elapsed = time.time() - t0
    return {
        "filename": audio_path.name,
        "duration_s": round(duration, 2),
        "tempo_bpm": round(tempo_bpm, 2),
        "beat_count": len(beats_s),
        "beat_interval_s": round(beat_interval, 4),
        "beats_s": [round(b, 4) for b in beats_s],
        "downbeats_s": [round(b, 4) for b in downbeats_s],
        "_analyzed_in_s": round(elapsed, 2),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", default=None, help="Track específico (default: batch en music/)")
    ap.add_argument("--dir", default=str(PROJ / "music"), help="Dir música (default: music/)")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if args.path:
        tracks = [Path(args.path)]
    else:
        music_dir = Path(args.dir)
        tracks = sorted([p for p in music_dir.rglob("*")
                         if p.is_file() and p.suffix in AUDIO_EXTS])

    if not tracks:
        print(f"[WARN] No hay tracks en {args.dir}")
        return

    print(f"{len(tracks)} tracks a procesar")
    print()

    for i, t in enumerate(tracks):
        out_json = t.with_suffix(t.suffix + ".beats.json")
        if out_json.exists() and not args.force:
            if out_json.stat().st_mtime > t.stat().st_mtime:
                print(f"  [{i+1}/{len(tracks)}] SKIP {t.name}  (cached)")
                continue
        try:
            data = analyze_track(t)
            out_json.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
            print(f"  [{i+1}/{len(tracks)}] OK   {t.name:<35}  tempo={data['tempo_bpm']:6.1f}  beats={data['beat_count']:4d}  in {data['_analyzed_in_s']:.1f}s")
        except Exception as e:
            print(f"  [{i+1}/{len(tracks)}] FAIL {t.name}  {e}")


if __name__ == "__main__":
    main()
