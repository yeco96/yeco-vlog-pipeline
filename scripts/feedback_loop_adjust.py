r"""Cierra el feedback loop: analiza métricas YouTube importadas y sugiere
ajustes al `config/style_profile.yaml` para el próximo video.

Por qué importa: hasta ahora el pipeline produce a ciegas. Con métricas
del último N videos (vía `youtube_metrics_import.py`), podemos:
  - Detectar patrones de drop-off (ej. siempre cae a los 1:30 → carretera plana)
  - Identificar qué hook funcionó mejor
  - Ajustar `pacing.gap_threshold_s` si la métrica dice que toleramos más/menos
  - Ajustar `intro.reel_cuts` si videos con más cortes retuvieron mejor

NO auto-aplica cambios al style_profile — sugiere y pide confirmación
humana. Editorial es decisión, métricas son insumo.

Output: reporte texto + opcional `data/yt_metrics/recommendations_<fecha>.md`

Uso:
  python scripts/feedback_loop_adjust.py                       # analiza todo
  python scripts/feedback_loop_adjust.py --last 5              # últimos 5 videos
  python scripts/feedback_loop_adjust.py --write-report        # guarda .md
"""
import sys, io, json, argparse
from pathlib import Path
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PROJ = Path(__file__).resolve().parent.parent
DATA_DIR = PROJ / "data" / "yt_metrics"

# Thresholds para análisis
RETENTION_15S_GOOD = 70   # ≥70% retención a los 15s = hook funcionó
RETENTION_15S_BAD = 50    # <50% = hook flojo
CLIFF_THRESHOLD = 5       # drop >5% en 5% progress = cliff a investigar


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def collect_metrics(last_n: int = None):
    if not DATA_DIR.exists():
        return []
    files = sorted(DATA_DIR.glob("*.json"),
                   key=lambda p: p.stat().st_mtime, reverse=True)
    if last_n:
        files = files[:last_n]
    out = []
    for p in files:
        d = load_json(p)
        if d and isinstance(d, dict):
            d["_file"] = p.name
            out.append(d)
    return out


def retention_at(curve: list, position_pct: float) -> float:
    """Retención (%) en posición X del video (interpolación lineal)."""
    if not curve:
        return None
    # Sort para asegurar
    sc = sorted(curve, key=lambda p: p["position_pct"])
    if position_pct <= sc[0]["position_pct"]:
        return sc[0]["retention_pct"]
    if position_pct >= sc[-1]["position_pct"]:
        return sc[-1]["retention_pct"]
    for i in range(1, len(sc)):
        if sc[i]["position_pct"] >= position_pct:
            a, b = sc[i-1], sc[i]
            frac = (position_pct - a["position_pct"]) / (b["position_pct"] - a["position_pct"])
            return a["retention_pct"] + frac * (b["retention_pct"] - a["retention_pct"])
    return None


def analyze(metrics: list) -> dict:
    """Devuelve dict con findings y recomendaciones."""
    findings = {
        "n_videos": len(metrics),
        "hook_15s_avg": None,
        "hook_15s_distribution": {"strong": 0, "ok": 0, "weak": 0},
        "common_cliffs": [],
        "recommendations": [],
    }

    if not metrics:
        return findings

    # 1. Hook strength promedio (retention a 15% del video, proxy de 0-15s en vlogs de ~15min)
    hook_scores = []
    for m in metrics:
        curve = m.get("retention_curve") or []
        r15 = retention_at(curve, 15)
        if r15 is not None:
            hook_scores.append(r15)
            if r15 >= RETENTION_15S_GOOD:
                findings["hook_15s_distribution"]["strong"] += 1
            elif r15 >= RETENTION_15S_BAD:
                findings["hook_15s_distribution"]["ok"] += 1
            else:
                findings["hook_15s_distribution"]["weak"] += 1
    if hook_scores:
        findings["hook_15s_avg"] = round(sum(hook_scores) / len(hook_scores), 1)

    # 2. Cliffs comunes (positiones donde >50% videos tienen drop)
    cliff_positions = {}
    for m in metrics:
        for c in (m.get("drop_off_cliffs") or []):
            pos_bucket = round(c["position_pct"] / 5) * 5   # bucket 5%
            cliff_positions[pos_bucket] = cliff_positions.get(pos_bucket, 0) + 1
    threshold = max(1, len(metrics) // 2)
    findings["common_cliffs"] = [
        {"position_bucket_pct": pos, "videos_affected": n}
        for pos, n in sorted(cliff_positions.items(), key=lambda x: -x[1])
        if n >= threshold
    ][:5]

    # 3. Recomendaciones
    recs = []
    if findings["hook_15s_avg"] is not None and findings["hook_15s_avg"] < RETENTION_15S_GOOD:
        recs.append({
            "key": "hook.min_score",
            "current": 70,
            "suggested": 80,
            "reason": f"Hook avg {findings['hook_15s_avg']}% < target 70%. Subir bar.",
        })
        recs.append({
            "key": "intro.reel_cuts",
            "current": 6,
            "suggested": 8,
            "reason": "Más cortes en reel intro → mayor retention 0-15s",
        })
    if findings["common_cliffs"]:
        first_cliff = findings["common_cliffs"][0]
        recs.append({
            "key": "pacing.gap_threshold_s",
            "current": 12.0,
            "suggested": 9.0,
            "reason": f"Cliff común a {first_cliff['position_bucket_pct']}% en "
                      f"{first_cliff['videos_affected']}/{len(metrics)} videos. "
                      f"Baja threshold para detectar más valles.",
        })
    if not recs:
        recs.append({
            "key": "(ninguno)",
            "current": "-",
            "suggested": "-",
            "reason": "Métricas dentro de lo esperado. Mantener defaults.",
        })

    findings["recommendations"] = recs
    return findings


def render_report(findings: dict) -> str:
    lines = []
    lines.append(f"# Feedback loop · análisis de {findings['n_videos']} videos\n")
    lines.append(f"_Generado {datetime.now().isoformat(timespec='seconds')}_\n")
    lines.append(f"\n## Hook strength (retención a 15% del video)\n")
    if findings["hook_15s_avg"] is not None:
        lines.append(f"- **Promedio**: {findings['hook_15s_avg']}%")
        dist = findings["hook_15s_distribution"]
        lines.append(f"- **Distribución**: 🟢 {dist['strong']} strong · 🟡 {dist['ok']} ok · 🔴 {dist['weak']} weak")
    else:
        lines.append("- _(sin data de retention curve)_")

    lines.append(f"\n## Drop-off cliffs comunes\n")
    if findings["common_cliffs"]:
        for c in findings["common_cliffs"]:
            lines.append(f"- {c['position_bucket_pct']}% del video — afecta {c['videos_affected']} videos")
    else:
        lines.append("- _(ningún cliff aparece en >50% de los videos)_")

    lines.append(f"\n## Recomendaciones para style_profile.yaml\n")
    lines.append("| Key | Actual | Sugerido | Razón |")
    lines.append("|---|---|---|---|")
    for r in findings["recommendations"]:
        lines.append(f"| `{r['key']}` | {r['current']} | {r['suggested']} | {r['reason']} |")

    lines.append(f"\n---\n")
    lines.append(f"_Auto-NO-aplicado. Revisar y editar `config/style_profile.yaml` manualmente._")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--last", type=int, default=None,
                    help="Solo últimos N videos (default todos)")
    ap.add_argument("--write-report", action="store_true",
                    help="Guarda reporte en data/yt_metrics/recommendations_<fecha>.md")
    args = ap.parse_args()

    metrics = collect_metrics(args.last)
    if not metrics:
        print(f"[INFO] sin métricas en {DATA_DIR.relative_to(PROJ)}/")
        print(f"       Importar primero con: youtube_metrics_import.py <video_id>")
        sys.exit(1)

    findings = analyze(metrics)
    report = render_report(findings)
    print(report)

    if args.write_report:
        out = DATA_DIR / f"recommendations_{datetime.now().strftime('%Y-%m-%d')}.md"
        out.write_text(report, encoding="utf-8")
        print(f"\n[OK] {out.relative_to(PROJ)}")


if __name__ == "__main__":
    main()
