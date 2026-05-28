r"""Compila best-of cross-viaje: top adrenaline de TODOS los proyectos.

Por qué importa: tenés ~50 horas raw distribuidas en N viajes. Cada uno
con su climax. Un "anual reel" o "best moments compilation" agarra los
top picos de TODO y arma un único video showcase. Útil para:
  - Resumen anual del canal
  - Showreel para sponsors
  - Pinned video en YouTube
  - Reel cross-promotional para Instagram

Lógica:
  1. Itera por `projects/*/work/adrenaline.json`
  2. Agrega top_segments con metadata del viaje
  3. Filtra por score >= threshold (default 35)
  4. Diversidad: max N por viaje (default 4), gap 5s mismo clip
  5. Selecciona top global (default 30 cortes)
  6. Construye timeline tipo highlight_intro pero más largo (40-90s)
  7. Output: `projects/_bestof_<fecha>/work/timeline.json`

Nota: el render necesita acceso a los raw/ de cada viaje original.
El script crea hardlinks en `projects/_bestof_<fecha>/raw/` para que
render_v3 los pueda leer.

Uso:
  python scripts/compile_bestof_cross_viaje.py
  python scripts/compile_bestof_cross_viaje.py --cuts 40 --threshold 40
  python scripts/compile_bestof_cross_viaje.py --name annual_2026
"""
import sys, io, json, argparse, os
from pathlib import Path
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    yaml = None

PROJ = Path(__file__).resolve().parent.parent

DEFAULT_CUTS = 30
DEFAULT_THRESHOLD = 35
DEFAULT_MAX_PER_VIAJE = 4
MIN_GAP_SAME_CLIP_S = 5.0
CUT_DURATION = 1.6


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def collect_all_adrenaline():
    """Devuelve [{viaje, clip, start_s, score, hint, raw_path}]."""
    pdir = PROJ / "projects"
    out = []
    for d in sorted(pdir.iterdir()):
        if not d.is_dir() or d.name.startswith(("_", "archive")):
            continue
        adr_path = d / "work" / "adrenaline.json"
        raw_dir = d / "raw"
        if not adr_path.exists():
            continue
        adr = load_json(adr_path)
        for seg in (adr or {}).get("top_segments", []):
            clip = seg.get("clip", "")
            out.append({
                "viaje": d.name,
                "clip": clip,
                "start_s": seg.get("start_s", 0),
                "score": seg.get("score", 0),
                "hint": seg.get("transcript_hint", ""),
                "raw_path": raw_dir / clip if raw_dir.exists() else None,
            })
    return out


def get_blacklist_for_viaje(viaje: str) -> set:
    if not yaml:
        return set()
    p = PROJ / "projects" / viaje / "clip_annotation.yaml"
    if not p.exists():
        return set()
    try:
        ann = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    except Exception:
        return set()
    return set(((ann.get("privacidad") or {}).get("no_mostrar_clips") or []))


def diversify(all_segments, n, threshold, max_per_viaje):
    """Selecciona n segments con diversidad por viaje y por clip."""
    selected = []
    per_viaje_count = {}
    per_clip_count = {}
    per_clip_times = {}
    blacklists = {}

    for seg in sorted(all_segments, key=lambda s: -s["score"]):
        if seg["score"] < threshold:
            break
        viaje = seg["viaje"]
        clip = seg["clip"]
        if viaje not in blacklists:
            blacklists[viaje] = get_blacklist_for_viaje(viaje)
        if clip in blacklists[viaje]:
            continue
        if per_viaje_count.get(viaje, 0) >= max_per_viaje:
            continue
        if per_clip_count.get((viaje, clip), 0) >= 2:
            continue
        if any(abs(seg["start_s"] - t) < MIN_GAP_SAME_CLIP_S
               for t in per_clip_times.get((viaje, clip), [])):
            continue
        # Verificar que el raw existe
        if not seg["raw_path"] or not seg["raw_path"].exists():
            continue
        selected.append(seg)
        per_viaje_count[viaje] = per_viaje_count.get(viaje, 0) + 1
        per_clip_count[(viaje, clip)] = per_clip_count.get((viaje, clip), 0) + 1
        per_clip_times.setdefault((viaje, clip), []).append(seg["start_s"])
        if len(selected) >= n:
            break
    return selected


def hardlink_raws(selected, bestof_dir: Path):
    """Hardlinks de raws originales al bestof_dir/raw/. Devuelve mapping {viaje__clip → new_filename}."""
    raw_dir = bestof_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    rename_map = {}
    for seg in selected:
        # Renombrar para evitar colisiones: viaje__clip
        new_name = f"{seg['viaje']}__{seg['clip']}"
        dest = raw_dir / new_name
        if not dest.exists():
            try:
                os.link(seg["raw_path"], dest)
            except FileExistsError:
                pass
            except OSError as e:
                print(f"  [WARN] no se pudo hardlink {seg['raw_path']}: {e}")
                continue
        rename_map[(seg["viaje"], seg["clip"])] = new_name
    return rename_map


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--cuts", type=int, default=DEFAULT_CUTS)
    ap.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
    ap.add_argument("--max-per-viaje", type=int, default=DEFAULT_MAX_PER_VIAJE)
    ap.add_argument("--name", default=None,
                    help="Nombre del proyecto bestof (default _bestof_YYYY-MM-DD)")
    ap.add_argument("--no-hardlink", action="store_true",
                    help="No crea hardlinks, solo el timeline (renames serían inválidos)")
    args = ap.parse_args()

    print("[INFO] colectando adrenaline.json de todos los proyectos...")
    all_segs = collect_all_adrenaline()
    if not all_segs:
        print(f"[ERR] sin adrenaline.json en ningún proyecto")
        sys.exit(1)

    per_viaje = {}
    for s in all_segs:
        per_viaje[s["viaje"]] = per_viaje.get(s["viaje"], 0) + 1
    print(f"  Viajes con adrenaline: {len(per_viaje)} ({sum(per_viaje.values())} segments)")
    for v, n in sorted(per_viaje.items(), key=lambda x: -x[1]):
        print(f"    {v:<32} {n} segments")

    print(f"\n[INFO] diversificando — top {args.cuts}, threshold ≥{args.threshold}, max {args.max_per_viaje}/viaje")
    picked = diversify(all_segs, args.cuts, args.threshold, args.max_per_viaje)
    if not picked:
        print(f"[ERR] sin candidatos después de filtros")
        sys.exit(2)

    name = args.name or f"_bestof_{datetime.now().strftime('%Y-%m-%d')}"
    bestof_dir = PROJ / "projects" / name
    bestof_dir.mkdir(parents=True, exist_ok=True)
    (bestof_dir / "work").mkdir(exist_ok=True)
    (bestof_dir / "output").mkdir(exist_ok=True)

    if args.no_hardlink:
        rename_map = {(s["viaje"], s["clip"]): s["clip"] for s in picked}
        print(f"[WARN] --no-hardlink: timeline.clips[].src tendrá nombres originales (pueden colisionar)")
    else:
        rename_map = hardlink_raws(picked, bestof_dir)
        print(f"  Hardlinks: {len(rename_map)} archivos en {bestof_dir / 'raw'}")

    # Build timeline
    clips = []
    for i, seg in enumerate(picked):
        new_name = rename_map.get((seg["viaje"], seg["clip"]), seg["clip"])
        is_first = (i == 0)
        clip = {
            "src": new_name,
            "in": float(seg["start_s"]),
            "out": float(seg["start_s"] + (2.2 if is_first else CUT_DURATION)),
            "speed": 0.85 if is_first else 1.0,
            "act": "bestof_cut",
            "_viaje_source": seg["viaje"],
            "_score": round(seg["score"], 1),
            "note": f"From {seg['viaje']} · adr {seg['score']:.0f} · {seg['hint']!r}"[:120],
        }
        if is_first:
            clip["pull_quote"] = "BEST OF · @YECOCR"
            clip["quote_start"] = 0.3
            clip["quote_end"] = 2.0
            clip["mute_audio"] = True
        clips.append(clip)

    total_dur = sum((c["out"] - c["in"]) / c.get("speed", 1.0) for c in clips)

    tl = {
        "version": 3,
        "title": f"Best of @yecoCR · {name}",
        "duration_target_s": int(total_dur),
        "music_tracks": ["02_epic_climax.mp3", "06_epic_adventure.mp3"],
        "music_default_volume": 0.35,
        "music_crossfade_seconds": 2.0,
        "clips": clips,
        "chapters": [{"start": 0, "end": round(total_dur, 2), "title": "Best of"}],
        "output": f"vlog_bestof_{name}.mp4",
    }

    out_path = bestof_dir / "work" / "timeline.json"
    out_path.write_text(json.dumps(tl, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"\n=== {len(clips)} cuts seleccionados ({total_dur:.1f}s) ===\n")
    for i, c in enumerate(clips[:10]):
        print(f"  #{i+1:>2}  {c['src']:<45}  score={c.get('_score'):>5}  ({c['_viaje_source']})")
    if len(clips) > 10:
        print(f"  ... +{len(clips)-10} más")
    print(f"\n[OK] timeline: {out_path.relative_to(PROJ)}")
    print(f"     raw: {bestof_dir / 'raw'}/")
    print(f"\n→ Render: python scripts/render_v3.py {out_path}")


if __name__ == "__main__":
    main()
