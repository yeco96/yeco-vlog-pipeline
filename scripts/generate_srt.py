"""Genera un archivo .srt para el vlog final.
Toma el timeline_v3.json + transcripciones por clip, y reconstruye los tiempos
en el video FINAL (no en los videos originales).

Uso:
  python scripts/generate_srt.py projects/<viaje>/work/timeline_v3.json
  python scripts/generate_srt.py projects/<viaje>           # auto-detecta timeline
  python scripts/generate_srt.py <viaje>                    # slug
"""
import os, sys, json, io, argparse
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ_ROOT = Path(r"C:\Users\Usuario\Videos\video")

def secs_to_srt(t):
    h = int(t//3600); m = int((t%3600)//60); s = t%60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int((s%1)*1000):03d}"

def resolve_project(arg: str) -> tuple[Path, Path]:
    """Devuelve (timeline_path, project_dir) desde slug, path al proyecto, o path al timeline."""
    p = Path(arg)
    if p.is_file() and p.suffix == '.json':
        return p.resolve(), p.resolve().parent.parent
    if p.is_dir():
        pdir = p.resolve()
    else:
        pdir = PROJ_ROOT / "projects" / arg
    if not pdir.exists():
        sys.exit(f"[ERR] No existe: {pdir}")
    for name in [f"timeline_v3_{pdir.name}.json", "timeline_v3.json"]:
        tl = pdir / "work" / name
        if tl.exists():
            return tl, pdir
    sys.exit(f"[ERR] No encontre timeline_v3 en {pdir / 'work'}")

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("project_or_timeline")
    args = ap.parse_args()
    timeline_path, PROJECT_DIR = resolve_project(args.project_or_timeline)
    WORK = PROJECT_DIR / "work"
    TR = WORK / "transcripts"
    timeline = json.loads(timeline_path.read_text(encoding='utf-8'))
    out_srt = PROJECT_DIR / "output" / (timeline.get("output", "vlog_v3.mp4").replace(".mp4", ".srt"))
    out_srt.parent.mkdir(parents=True, exist_ok=True)

    entries = []
    timeline_cursor = 0.0  # tiempo en el video final
    for clip in timeline["clips"]:
        src = clip["src"]
        in_s, out_s = clip["in"], clip["out"]
        clip_dur = out_s - in_s
        # Cargar transcript
        tr_path = TR / src.replace(".MP4",".json").replace(".mp4",".json")
        if not tr_path.exists():
            timeline_cursor += clip_dur
            continue
        tr = json.loads(tr_path.read_text(encoding='utf-8'))
        for seg in tr.get("segments", []):
            # ¿el segmento cae dentro del rango cortado del clip?
            seg_start = seg["start"]; seg_end = seg["end"]
            if seg_end <= in_s or seg_start >= out_s:
                continue
            # Recortar el segmento al rango usado
            s_in_clip = max(seg_start, in_s)
            s_end_in_clip = min(seg_end, out_s)
            # Mapear a tiempo en video final
            t_start = timeline_cursor + (s_in_clip - in_s)
            t_end   = timeline_cursor + (s_end_in_clip - in_s)
            text = seg["text"].strip()
            if text:
                entries.append((t_start, t_end, text))
        timeline_cursor += clip_dur

    with open(out_srt, 'w', encoding='utf-8') as f:
        for i, (s, e, t) in enumerate(entries, 1):
            f.write(f"{i}\n{secs_to_srt(s)} --> {secs_to_srt(e)}\n{t}\n\n")

    print(f"SRT: {out_srt}  ({len(entries)} entradas, hasta {timeline_cursor/60:.1f} min)")

if __name__ == "__main__":
    main()
