"""Validador de pacing sobre un timeline_v3.json.

Chequeo BASE: gaps sin pattern interrupt visual o sonoro >12s (valle aburrimiento).

Chequeos CREATIVOS adicionales (auto, sin flag):
  - Dialogue density: % timeline con voz. Warn si <20% (mudo) o >85% (saturado)
  - Road repetition: clips consecutivos con GPS speed similar + sin overlays
  - Overlay overload: >5 overlays en cualquier ventana de 30s = visual chaos
  - Payoff position: clips marcados climax/pull_quote dramático deben caer
    entre 55-80% del video (no muy temprano, no muy tarde)

Eventos que cuentan como pattern interrupt:
  cut, title/timestamp/stats/pull_quote overlay, chapter, music change,
  SFX, speed ramp != 1.0, breathing_room marker, ambient on/off.

Uso:
  python scripts/validate_pacing.py <timeline.json>
  python scripts/validate_pacing.py <timeline.json> --threshold=10
  python scripts/validate_pacing.py <timeline.json> --no-creative   # solo gaps
  python scripts/validate_pacing.py <timeline.json> --quiet
"""
import json, sys, io, argparse, re
from pathlib import Path
from collections import defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    import yaml
except ImportError:
    yaml = None


def derive_project_dir(timeline_path):
    """Si el timeline vive en projects/<viaje>/work/, devolver projects/<viaje>/."""
    parts = Path(timeline_path).resolve().parts
    if "projects" in parts:
        idx = parts.index("projects")
        if idx + 1 < len(parts):
            return Path(*parts[:idx + 2])
    return None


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


def check_dialogue_density(timeline, project_dir, total_dur):
    """Lee transcripts del proyecto, suma speech_seconds en ranges visibles.
    Warn si density <20% (mudo) o >85% (saturado)."""
    if not project_dir:
        return None
    work = project_dir / "work"
    speech_visible = 0.0
    for clip in timeline["clips"]:
        if clip.get("mute_audio"):
            continue
        base = clip["src"].replace(".MP4", "").replace(".mp4", "")
        tr = None
        for sub in ("transcripts_v3", "transcripts"):
            p = work / sub / f"{base}.json"
            if p.exists():
                tr = json.loads(p.read_text(encoding='utf-8'))
                break
        if not tr:
            continue
        # Solo segmentos dentro del range clip.in..clip.out
        for seg in tr.get("segments", []):
            s_start = max(seg.get("start", 0), clip["in"])
            s_end = min(seg.get("end", 0), clip["out"])
            if s_end > s_start:
                speech_visible += (s_end - s_start) / clip.get("speed", 1.0)
    density = speech_visible / total_dur if total_dur else 0
    warnings = []
    if density < 0.20:
        warnings.append(("low", density, "Video casi mudo — falta voz/narrativa"))
    elif density > 0.85:
        warnings.append(("high", density, "Voz saturada — agregar respiros instrumentales"))
    return {"density": density, "speech_seconds": speech_visible, "warnings": warnings}


def check_road_repetition(timeline, project_dir, events_by_clip):
    """Detecta runs de clips consecutivos con GPS speed similar + sin overlays.
    Necesita gps_track.json. Flag clips repetitivos = sospecha de monotonía."""
    if not project_dir:
        return None
    gps_path = project_dir / "work" / "gps_track.json"
    if not gps_path.exists():
        return None
    try:
        gps = json.loads(gps_path.read_text(encoding='utf-8'))
    except Exception:
        return None
    # Para cada clip del timeline, mean speed via primer y último punto GPS
    speeds = []
    for clip in timeline["clips"]:
        clip_gps = gps.get("clips", {}).get(clip["src"], {})
        first = clip_gps.get("first")
        last = clip_gps.get("last")
        if not first or not last or "time" not in (first or {}) or "time" not in (last or {}):
            speeds.append(None)
            continue
        # Aproximación: usar distancia entre primer y último punto. No exacto pero OK.
        from datetime import datetime
        from math import radians, sin, cos, sqrt, atan2
        try:
            t1 = datetime.fromisoformat(first["time"].replace("Z", "+00:00"))
            t2 = datetime.fromisoformat(last["time"].replace("Z", "+00:00"))
            dt = (t2 - t1).total_seconds()
            # Requiere al menos 5s entre primer y último punto para speed razonable
            if dt < 5:
                speeds.append(None)
                continue
            R = 6371
            lat1, lon1 = map(radians, [first["lat"], first["lon"]])
            lat2, lon2 = map(radians, [last["lat"], last["lon"]])
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
            d_km = 2 * R * atan2(sqrt(a), sqrt(1 - a))
            kmh = d_km / dt * 3600
            # Cap razonable: moto no >180 km/h, valores absurdos = GPS glitch
            if kmh > 180:
                speeds.append(None)
                continue
            speeds.append(kmh)
        except Exception:
            speeds.append(None)
    # Detectar runs: 3+ clips consecutivos con speed similar (±15%) + sin overlay/chapter
    runs = []
    current_run = []
    for i, clip in enumerate(timeline["clips"]):
        spd = speeds[i]
        has_overlay = any(clip.get(k, "").strip() for k in ("title", "timestamp", "stats", "pull_quote"))
        if spd is None or has_overlay:
            if len(current_run) >= 3:
                runs.append(list(current_run))
            current_run = []
            continue
        if not current_run:
            current_run = [(i, clip["src"], spd)]
        else:
            prev_spd = current_run[-1][2]
            if abs(spd - prev_spd) / max(prev_spd, 1) < 0.15:
                current_run.append((i, clip["src"], spd))
            else:
                if len(current_run) >= 3:
                    runs.append(list(current_run))
                current_run = [(i, clip["src"], spd)]
    if len(current_run) >= 3:
        runs.append(list(current_run))
    return {"repetitive_runs": runs}


def check_overlay_overload(events, total_dur, window_s=30, max_per_window=5):
    """Sliding window de N segundos, count overlays. Warn si exceden."""
    overlay_types = {"title", "timestamp", "stats", "quote"}
    overlay_events = [(t, label) for t, typ, label in events if typ in overlay_types]
    if not overlay_events:
        return {"overloaded_windows": []}
    overloaded = []
    for start in range(0, int(total_dur) - window_s, 5):
        end = start + window_s
        n = sum(1 for t, _ in overlay_events if start <= t < end)
        if n > max_per_window:
            overloaded.append({"start_s": start, "end_s": end, "count": n})
    # Dedup overlapping windows: keep peak
    deduped = []
    for w in overloaded:
        if deduped and w["start_s"] < deduped[-1]["end_s"]:
            if w["count"] > deduped[-1]["count"]:
                deduped[-1] = w
        else:
            deduped.append(w)
    return {"overloaded_windows": deduped}


def check_retention_gates(timeline, events, total_dur, project_dir):
    """Gates de retención YouTube (factor #1 de visibility). Cada gate retorna
    {pass: bool, detail: str}. No son chequeos opcionales — el video falla
    al algoritmo de YouTube si no los pasa.

    Gates:
      G1  Hook visual/emocional antes de 0:05
          (≥2 cuts antes de 5s, o pull_quote/title antes de 5s, o speed-ramp <3s)
      G2  Promesa clara antes de 0:20
          (title overlay o pull_quote en los primeros 20s)
      G3  Contexto antes de 1:00
          (timestamp, stats o referencia a place en primer minuto)
      G4  No >30s de carretera seguida sin variación
          (run de clips sin overlay/chapter/sfx)
      G5  Payoff (climax o is_payoff) entre 55-80% del video
      G6  Cierre breve (último beat <60s desde el fin)
    """
    gates = {}

    # G1 — Hook 0-5s
    events_5s = [e for e in events if e[0] <= 5.0]
    cuts_5s = sum(1 for e in events_5s if e[1] == "cut")
    overlay_5s = any(e[1] in ("title", "quote", "stats") for e in events_5s)
    ramp_3s = any(e[1] == "speed" and e[0] <= 3.0 for e in events)
    g1_pass = cuts_5s >= 2 or overlay_5s or ramp_3s
    g1_detail = f"{cuts_5s} cuts en 5s · overlay={overlay_5s} · speed-ramp<3s={ramp_3s}"
    gates["G1_hook_5s"] = {"pass": g1_pass, "detail": g1_detail,
                           "fix": "agregar más cortes / pull_quote / speed-ramp en primer clip"}

    # G2 — Promesa 0-20s
    overlay_20s = any(e[1] in ("title", "quote") for e in events if e[0] <= 20.0)
    gates["G2_promesa_20s"] = {
        "pass": overlay_20s,
        "detail": f"title/pull_quote en primeros 20s: {overlay_20s}",
        "fix": "inyectar un title overlay corto o pull_quote en primer/segundo clip"
    }

    # G3 — Contexto 0-60s
    has_context = False
    for e in events:
        if e[0] > 60.0:
            break
        if e[1] in ("timestamp", "stats", "chapter"):
            has_context = True
            break
    # También cuenta si hay overlay con texto de lugar en primer clip (no podemos
    # detectar place sin geocode — proxy: timestamp/stats/chapter)
    gates["G3_contexto_60s"] = {
        "pass": has_context,
        "detail": f"timestamp/stats/chapter en primer minuto: {has_context}",
        "fix": "agregar lower-third con lugar/fecha o chapter marker en primer min"
    }

    # G4 — No >30s carretera seguida (run sin variación)
    # Considera como variación: title/timestamp/stats/pull_quote/speed_change EN el clip,
    # o cualquier SFX/chapter/music_chg event GLOBAL que caiga en el rango temporal del clip.
    # (eventos non-clip: el script collect_events los conoce; antes G4 los ignoraba.)
    variation_event_types = {"sfx", "chapter", "music_chg", "title", "quote", "stats", "timestamp"}
    var_events_sorted = sorted([(t, typ) for (t, typ, _) in events if typ in variation_event_types])
    t_abs = 0.0
    run_start = 0.0
    run_dur = 0.0
    longest_road_run = 0.0
    longest_at = 0.0
    for clip in timeline["clips"]:
        clip_dur = (clip["out"] - clip["in"]) / clip.get("speed", 1.0)
        has_var = any(clip.get(k, "").strip() for k in ("title", "timestamp", "stats", "pull_quote"))
        has_ken_burns = bool(clip.get("ken_burns"))   # zoom lento mantiene la atención
        # Check global events landing inside this clip's time window
        has_global_event = any(
            t_abs <= t < t_abs + clip_dur
            for (t, _) in var_events_sorted
        )
        if has_var or has_global_event or has_ken_burns or clip.get("speed", 1.0) != 1.0:
            if run_dur > longest_road_run:
                longest_road_run = run_dur
                longest_at = run_start
            run_start = t_abs + clip_dur
            run_dur = 0.0
        else:
            run_dur += clip_dur
        t_abs += clip_dur
    if run_dur > longest_road_run:
        longest_road_run = run_dur
        longest_at = run_start
    g4_pass = longest_road_run <= 30.0
    gates["G4_carretera_30s"] = {
        "pass": g4_pass,
        "detail": f"run más largo sin variación: {longest_road_run:.1f}s en {fmt_ts(longest_at)}",
        "fix": "agregar pull_quote / SFX / chapter / overlay en medio de ese run"
    }

    # G5 — Payoff 55-80%
    payoffs_pct = []
    t_abs = 0.0
    for clip in timeline["clips"]:
        dur = (clip["out"] - clip["in"]) / clip.get("speed", 1.0)
        if clip.get("act") == "climax" or clip.get("is_payoff"):
            pct = (t_abs + dur / 2) / total_dur if total_dur else 0
            payoffs_pct.append(pct)
        t_abs += dur
    in_range = any(0.55 <= p <= 0.80 for p in payoffs_pct)
    gates["G5_payoff_pos"] = {
        "pass": in_range,
        "detail": (f"payoffs en {[f'{p:.0%}' for p in payoffs_pct]}" if payoffs_pct
                   else "ningún clip marcado climax/is_payoff"),
        "fix": "mover climax a 60-75% del video; marcar act:climax o is_payoff:true"
    }

    # G7 — Audio safety (copyright / música nativa)
    risky_user = set()         # clips el usuario marcó (mute_audio o audio_nota)
    risky_auto = set()         # clips que detect_risky_audio.py flaggeó
    risky_reasons = {}         # {clip: reason_str}
    if project_dir and yaml is not None:
        ann_path = project_dir / "clip_annotation.yaml"
        if ann_path.exists():
            try:
                ann = yaml.safe_load(ann_path.read_text(encoding="utf-8")) or {}
                for k, v in (ann.get("clips") or {}).items():
                    if not isinstance(v, dict):
                        continue
                    reasons = []
                    if v.get("mute_audio"):
                        reasons.append("mute_audio: true")
                    an = (v.get("audio_nota") or "").strip()
                    if an:
                        reasons.append(an)
                    if reasons:
                        for key in (k, k + ".MP4"):
                            risky_user.add(key)
                            risky_reasons[key] = "; ".join(reasons)
            except Exception:
                pass
    if project_dir:
        ra_path = project_dir / "work" / "risky_audio.json"
        if ra_path.exists():
            try:
                ra = json.loads(ra_path.read_text(encoding="utf-8"))
                for c in ra.get("clips", []):
                    name = c.get("clip", "")
                    if c.get("source") == "auto":
                        risky_auto.add(name)
                        risky_reasons.setdefault(name, c.get("reason", ""))
            except Exception:
                pass

    g7_failures = []   # (clip, reason) — riesgo del usuario sin mutear
    g7_warnings = []   # (clip, reason) — sugerencia AI no confirmada
    seen_clip_src = set()
    for clip in timeline["clips"]:
        src = clip.get("src", "")
        if src in seen_clip_src:
            continue
        seen_clip_src.add(src)
        is_muted = bool(clip.get("mute_audio"))
        if src in risky_user and not is_muted:
            g7_failures.append((src, risky_reasons.get(src, "riesgo audio")))
        elif src in risky_auto and not is_muted:
            g7_warnings.append((src, risky_reasons.get(src, "candidato AI")))
    g7_pass = not g7_failures
    if g7_failures:
        g7_detail = (f"{len(g7_failures)} clip(s) marcados riesgosos en timeline "
                     f"sin mute_audio: {[c for c, _ in g7_failures[:3]]}")
    elif g7_warnings:
        g7_detail = f"{len(g7_warnings)} clip(s) sospechosos por AI (revisar a oído)"
    else:
        g7_detail = "sin clips riesgosos sin mutear"
    gates["G7_audio_safety"] = {
        "pass": g7_pass,
        "detail": g7_detail,
        "fix": "marcar mute_audio: true en timeline (o en clip_annotation y "
               "regenerar) — o sacar el clip del timeline",
        "_warnings": g7_warnings,
    }

    # G6 — Cierre breve (último anchor <60s antes del fin)
    # Anchors: chapter start, pull_quote, title, SFX significativo (impact, no chapter_end whoosh).
    # Antes solo miraba chapter starts; ahora considera todos los eventos que
    # "anclan" la atención del espectador hacia el final.
    chapter_starts = [ch["start"] for ch in timeline.get("chapters", [])
                      if ch.get("start", 0) > 0]
    anchor_events_t = [e[0] for e in events
                       if e[1] in ("title", "quote", "stats", "chapter")]
    # SFX impacts cuentan; whoosh de chapter_end no (suele estar al inicio del cierre).
    sfx_impact_t = [e[0] for e in events
                    if e[1] == "sfx" and "impact" in (e[2] or "").lower()]
    last_anchor = max(chapter_starts + anchor_events_t + sfx_impact_t + [0])
    closing_len = total_dur - last_anchor if last_anchor > 0 else total_dur
    g6_pass = closing_len <= 60.0
    gates["G6_cierre_60s"] = {
        "pass": g6_pass,
        "detail": f"cierre desde último chapter/overlay: {closing_len:.1f}s",
        "fix": "recortar outro / acelerar últimos clips; cierre ideal <30s"
    }

    return gates


def print_retention_report(gates):
    print()
    print("=" * 70)
    print("RETENTION GATES (factor #1 YouTube) + AUDIO SAFETY")
    print("=" * 70)
    print()
    failed = []
    for gate_id, g in gates.items():
        mark = "✓ PASS" if g["pass"] else "✗ FAIL"
        print(f"  {mark}  {gate_id:<22}  {g['detail']}")
        if not g["pass"]:
            failed.append((gate_id, g))
        # Warnings AI-detectados (G7) — info, no bloquea
        warns = g.get("_warnings") or []
        for clip, reason in warns[:5]:
            print(f"         ⚠️  AI candidato: {clip} — {reason[:55]}")
    if failed:
        print()
        print("  Cómo arreglar:")
        for gate_id, g in failed:
            print(f"    {gate_id}: {g['fix']}")
    return bool(failed)


def check_paper_edit_approved(project_dir):
    """Pre-flight: verifica que paper_edit.md exista y esté approved=true.
    No bloquea (warn) — el usuario puede saltarse por --skip-paper-edit."""
    if not project_dir:
        return None
    pe = project_dir / "work" / "paper_edit.md"
    if not pe.exists():
        return {"present": False, "approved": False,
                "msg": "no existe — correr build_paper_edit.py primero"}
    text = pe.read_text(encoding="utf-8")
    m = re.search(r"```yaml\s*\n(.*?)\n```", text, re.S)
    approved = False
    if m and yaml is not None:
        try:
            data = yaml.safe_load(m.group(1)) or {}
            approved = bool(data.get("approved") or data.get("aprobado"))
        except Exception:
            pass
    return {"present": True, "approved": approved,
            "msg": "✓ aprobado" if approved else "presente pero aprobado:false"}


def check_payoff_position(timeline, total_dur):
    """Climax debe caer en 55-80% del video.
    Solo cuenta como payoff:
      - clip.act == "climax"
      - clip.is_payoff == true (flag explícito)
    NO se incluyen pull_quotes generales (falsos positivos: branding/localización)."""
    t_abs = 0.0
    payoffs = []
    for clip in timeline["clips"]:
        dur = (clip["out"] - clip["in"]) / clip.get("speed", 1.0)
        is_climax = clip.get("act") == "climax"
        is_payoff = clip.get("is_payoff", False)
        if is_climax or is_payoff:
            pct = (t_abs + dur / 2) / total_dur if total_dur else 0
            payoffs.append({
                "t_abs": t_abs,
                "pct": pct,
                "clip": clip.get("src"),
                "quote": clip.get("pull_quote", "")[:40],
                "kind": "climax" if is_climax else "payoff",
            })
        t_abs += dur
    warnings = []
    for p in payoffs:
        if p["pct"] < 0.55:
            warnings.append(("too_early", p))
        elif p["pct"] > 0.85:
            warnings.append(("too_late", p))
    return {"payoffs": payoffs, "warnings": warnings}


def print_creative_report(checks):
    """Imprime warnings creativos legibles."""
    any_warning = False
    print()
    print("=" * 70)
    print("CHEQUEOS CREATIVOS")
    print("=" * 70)

    dd = checks.get("dialogue_density")
    if dd:
        d = dd["density"]
        bar_width = 30
        bar = int(d * bar_width)
        print(f"\nDialogue density: {d:.0%} ({dd['speech_seconds']:.0f}s)  "
              f"[{'#'*bar}{'.'*(bar_width-bar)}]  target: 20-85%")
        for level, val, msg in dd["warnings"]:
            print(f"  ⚠️  {level}: {msg} ({val:.0%})")
            any_warning = True
    else:
        print("\nDialogue density: SKIP (no project transcripts)")

    rr = checks.get("road_repetition")
    if rr is not None:
        runs = rr["repetitive_runs"]
        if runs:
            print(f"\nRoad repetition: {len(runs)} runs detectados (3+ clips speed similar sin overlay):")
            for run in runs:
                clips_str = ", ".join(f"{c[1]}({c[2]:.0f}kmh)" for c in run[:5])
                print(f"  ⚠️  run de {len(run)} clips: {clips_str}{'...' if len(run)>5 else ''}")
                any_warning = True
        else:
            print("\nRoad repetition: ✓ sin runs problemáticos")
    else:
        print("\nRoad repetition: SKIP (sin gps_track.json)")

    oo = checks.get("overlay_overload")
    if oo:
        windows = oo["overloaded_windows"]
        if windows:
            print(f"\nOverlay overload: {len(windows)} ventanas >5 overlays/30s:")
            for w in windows:
                print(f"  ⚠️  {fmt_ts(w['start_s'])}-{fmt_ts(w['end_s'])}: {w['count']} overlays")
                any_warning = True
        else:
            print("\nOverlay overload: ✓ sin saturación")

    pp = checks.get("payoff_position")
    if pp:
        if pp["payoffs"]:
            print(f"\nPayoff position: {len(pp['payoffs'])} momentos (act=climax o is_payoff=true)")
            for p in pp["payoffs"]:
                marker = "✓" if 0.55 <= p["pct"] <= 0.85 else "⚠️"
                print(f"  {marker} {p['pct']:.0%}  {p['clip']}  ({p['kind']})  \"{p['quote']}\"")
            for level, p in pp["warnings"]:
                msg = "muy TEMPRANO (antes del 55%)" if level == "too_early" else "muy TARDE (después del 85%)"
                print(f"  ⚠️  {p['clip']} en {p['pct']:.0%} — {msg}")
                any_warning = True
        else:
            print("\nPayoff position: no se marcaron clips como climax / payoff (campo act:climax o is_payoff:true)")

    return any_warning


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline", help="Path al timeline.json")
    ap.add_argument("--threshold", type=float, default=12.0, help="Gap máximo aceptable en segundos (default 12)")
    ap.add_argument("--quiet", action="store_true", help="Solo imprime warnings, no stats globales")
    ap.add_argument("--no-creative", action="store_true", help="Skip chequeos creativos (solo gaps)")
    ap.add_argument("--no-retention", action="store_true",
                    help="Skip retention gates (no recomendado para videos pre-upload)")
    ap.add_argument("--skip-paper-edit", action="store_true",
                    help="No verificar que paper_edit.md esté aprobado")
    args = ap.parse_args()

    tl_path = Path(args.timeline)
    timeline = json.loads(tl_path.read_text(encoding='utf-8'))
    events, total_dur = collect_events(timeline)
    chapters = timeline.get("chapters", [])
    project_dir = derive_project_dir(tl_path)

    # Pre-flight: paper_edit aprobado
    if not args.skip_paper_edit:
        pe = check_paper_edit_approved(project_dir)
        if pe and not pe["approved"]:
            print(f"[WARN] paper_edit.md: {pe['msg']}")
            print(f"       (pasá --skip-paper-edit para silenciar)")
            print()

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
    if gaps:
        print(f"⚠️  {len(gaps)} gaps > {args.threshold}s detectados:")
        print()
        print(f"  {'GAP':<8}  {'EN':<10}  {'DESDE':<35}  {'HASTA':<35}  CHAPTER")
        print(f"  {'-'*8}  {'-'*10}  {'-'*35}  {'-'*35}  {'-'*20}")
        for prev, nxt, delta in sorted(gaps, key=lambda g: -g[2])[:20]:
            ch = chapter_for_time(prev[0], chapters)
            prev_desc = f"{prev[1]}:{prev[2]}"[:35]
            nxt_desc = f"{nxt[1]}:{nxt[2]}"[:35]
            print(f"  {delta:>5.1f}s   {fmt_ts(prev[0]):<10}  {prev_desc:<35}  {nxt_desc:<35}  {ch}")
        if len(gaps) > 20:
            print(f"  ... ({len(gaps)-20} gaps más)")
    else:
        print(f"✓ Sin gaps > {args.threshold}s — pacing aceptable")

    # Chequeos creativos
    creative_warning = False
    if not args.no_creative:
        checks = {
            "dialogue_density": check_dialogue_density(timeline, project_dir, total_dur),
            "road_repetition": check_road_repetition(timeline, project_dir, None),
            "overlay_overload": check_overlay_overload(events, total_dur),
            "payoff_position": check_payoff_position(timeline, total_dur),
        }
        creative_warning = print_creative_report(checks)

    # Retention gates (YouTube)
    retention_failed = False
    if not args.no_retention:
        gates = check_retention_gates(timeline, events, total_dur, project_dir)
        retention_failed = print_retention_report(gates)

    print()
    if gaps or creative_warning or retention_failed:
        print("Sugerencias generales:")
        print("  - Gaps: pull_quote / SFX / stats / sub-cuts en el rango problemático")
        print("  - Dialogue saturado: music_schedule con drops, agregar paisaje sin voz")
        print("  - Road repetition: alternar con cultural moment / overlay / cambio music")
        print("  - Overlay overload: distribuir más, no acumular en 30s")
        print("  - Payoff fuera de rango: re-ordenar clips climax al 60-75% del video")

    return 1 if (gaps or creative_warning or retention_failed) else 0


if __name__ == "__main__":
    sys.exit(main())
