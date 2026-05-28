r"""Detecta clips con audio sospechoso de música de fondo / copyright.

Por qué importa: el ejemplo clásico es la playa con música ambiente que
"suena bien" pero te da claim cuando subís a YouTube. El brief del viaje
pregunta por esto, pero después nadie revisa antes del render. Este script
es la red de seguridad: scanea los traces de loudness por clip y flaggea
los que LUCEN como música (sostenida, energía estable, sin huecos típicos
de voz).

Heurística (estricta para minimizar falsos positivos con viento/motor):
  - mean_lu > -18 LUFS (alto sostenido — no es ambient de moto, que típico -22 a -28)
  - sustained_high_ratio > 0.8 (>80% del clip arriba de -18)
  - std_dev de loudness < 2.5 dB (muy estable — música mantiene nivel)
  - dur >= 60s (clips largos)

Cuando se cumplen LOS 4: clip propuesto como CANDIDATO A REVISIÓN.

NO confundir con detector de música real (necesita análisis espectral).
Esto es una red de seguridad — el humano revisa los flaggeados y decide.
La autoridad final es lo que el usuario marque en clip_annotation
(`mute_audio: true` o `audio_nota:`).

Inputs:
  - work/intensity/<stem>.json  (audio_loudness_short_term [[t, lu], ...])
  - work/inventory.json         (duración)
  - clip_annotation.yaml        (mute_audio o audio_nota existentes — respetamos)

Output: work/risky_audio.json con clips flaggeados y razón.

Uso:
  python scripts/detect_risky_audio.py <viaje>
  python scripts/detect_risky_audio.py <viaje> --threshold-lu -25
"""
import sys, io, json, argparse, statistics
from pathlib import Path
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

try:
    import yaml
except ImportError:
    yaml = None

PROJ = Path(__file__).resolve().parent.parent


def load_json(p):
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def load_yaml(p):
    if yaml is None or not p.exists():
        return None
    try:
        return yaml.safe_load(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def analyze_loudness(trace, threshold_lu):
    """Devuelve dict de métricas. trace = [[t, lu], ...].

    Filtra silencio absoluto (lu < -70 = sin señal) para no sesgar."""
    if not trace:
        return None
    real = [lu for _, lu in trace if lu > -70]
    if len(real) < 10:
        return None
    mean_lu = statistics.fmean(real)
    std_lu = statistics.pstdev(real) if len(real) > 1 else 0
    high = sum(1 for lu in real if lu > threshold_lu)
    sustained_high_ratio = high / len(real)
    return {
        "mean_lu": round(mean_lu, 2),
        "std_lu": round(std_lu, 2),
        "sustained_high_ratio": round(sustained_high_ratio, 3),
        "samples": len(real),
    }


def classify(metrics, dur, threshold_lu):
    """Devuelve (es_riesgoso, razon, signals_count). Los 4 signals = riesgo.
    Umbrales estrictos para no flaggear viento/motor (ambient moto típico)."""
    if not metrics or dur < 60:
        return False, "dur < 60s", 0
    signals = []
    if metrics["mean_lu"] > threshold_lu:
        signals.append(f"mean_lu={metrics['mean_lu']:.1f} > {threshold_lu}")
    if metrics["sustained_high_ratio"] > 0.8:
        signals.append(f"{metrics['sustained_high_ratio']:.0%} sostenido alto")
    if metrics["std_lu"] < 2.5:
        signals.append(f"std_lu={metrics['std_lu']:.1f} (extremadamente estable)")
    # dur ya validado >=60
    signals.append(f"dur {dur:.0f}s")
    risky = len(signals) == 4
    return risky, " · ".join(signals), len(signals)


def collect_user_flags(ann):
    """Clips ya marcados por el usuario como riesgosos (mute_audio o audio_nota)."""
    flagged = {}
    if not ann:
        return flagged
    for k, v in (ann.get("clips") or {}).items():
        if not isinstance(v, dict):
            continue
        reasons = []
        if v.get("mute_audio"):
            reasons.append("mute_audio: true")
        an = (v.get("audio_nota") or "").strip()
        if an:
            reasons.append(f"audio_nota: {an}")
        if reasons:
            flagged[k] = "; ".join(reasons)
    return flagged


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--threshold-lu", type=float, default=-18.0,
                    help="LU sobre el cual considerar audio 'fuerte' (default -18 estricto)")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    if not pdir.exists():
        print(f"[ERR] {pdir} no existe")
        sys.exit(1)

    out_path = pdir / "work" / "risky_audio.json"
    if out_path.exists() and not args.force:
        print(f"[WARN] {out_path.relative_to(PROJ)} ya existe. --force.")
        sys.exit(0)

    inv = load_json(pdir / "work" / "inventory.json") or {"clips": []}
    ann = load_yaml(pdir / "clip_annotation.yaml") or {}
    user_flags = collect_user_flags(ann)

    intensity_dir = pdir / "work" / "intensity"
    risky = []
    user_flagged = []
    skipped = 0

    for c in inv.get("clips", []):
        name = c.get("name", "")
        stem = name.rsplit(".", 1)[0]
        dur = c.get("duration_s", 0)

        # Si el usuario ya lo flaggeó → incluir en output pero no re-analizar
        if stem in user_flags or name in user_flags:
            reason = user_flags.get(stem) or user_flags.get(name)
            user_flagged.append({
                "clip": name, "source": "user",
                "reason": reason, "dur_s": dur,
            })
            continue

        # Buscar el JSON de intensity. Puede ser .LRV (proxy) o .MP4
        candidates = [
            intensity_dir / f"{stem}.json",
            intensity_dir / f"{stem.replace('GX', 'GL')}.json",  # LRV vs MP4
        ]
        ip = next((p for p in candidates if p.exists()), None)
        if not ip:
            skipped += 1
            continue
        data = load_json(ip)
        trace = (data or {}).get("audio_loudness_short_term") or []
        metrics = analyze_loudness(trace, args.threshold_lu)
        is_risky, reason, n_signals = classify(metrics, dur, args.threshold_lu)
        if is_risky:
            risky.append({
                "clip": name, "source": "auto",
                "reason": reason, "n_signals": n_signals,
                "dur_s": dur, "metrics": metrics,
            })

    all_flagged = user_flagged + risky
    out = {
        "generated_at": datetime.now().isoformat(),
        "viaje": args.viaje,
        "threshold_lu": args.threshold_lu,
        "user_flagged": len(user_flagged),
        "auto_detected": len(risky),
        "skipped_no_data": skipped,
        "clips": all_flagged,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False),
                        encoding="utf-8")
    print(f"[OK] {out_path.relative_to(PROJ)}")
    print(f"     Usuario flaggeó : {len(user_flagged)}")
    print(f"     AI detectó      : {len(risky)}")
    if skipped:
        print(f"     Skip (sin data) : {skipped}")
    if all_flagged:
        print()
        for f in all_flagged[:10]:
            tag = "👤" if f["source"] == "user" else "🤖"
            print(f"  {tag}  {f['clip']:<18} ({f['dur_s']:.0f}s)  {f['reason'][:60]}")
        print()
        print("Acción recomendada: marcar `mute_audio: true` en clip_annotation.yaml")
        print("para esos clips, o usar `excluir` si no aportan al video.")
        print("validate_pacing.py G7 va a bloquear el render si están en timeline sin mutear.")


if __name__ == "__main__":
    main()
