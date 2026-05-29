r"""Checklist pre-upload YouTube. Ultima linea de defensa antes de subir.

Por que importa:
- `validate_render.py` chequea lo tecnico (orientacion, audio, duracion).
- Este script chequea **publishability**:
  aspect ratio, loudness, SRT, description, thumbnail, hook, chapters,
  y ahora tambien gates de aprobacion humana + politica de Shorts.

Lectura:
  PASS  = cumple
  WARN  = no bloquea, pero conviene revisar
  FAIL  = no subir

Uso:
  python scripts/validate_upload_readiness.py <viaje>
  python scripts/validate_upload_readiness.py <viaje> --video <path>
"""

import argparse
import io
import json
import re
import subprocess
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

try:
    import yaml
except ImportError:
    yaml = None

PROJ = Path(__file__).resolve().parent.parent
FFPROBE = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0-full_build\bin\ffprobe.exe"

if not Path(FFPROBE).exists():
    FFPROBE = "ffprobe"

REQUIRED_GATES = (
    "G1_CLIMAX_COLD_OPEN",
    "G2_EPISODE_STRUCTURE",
    "G3_TITLE_THUMBNAIL",
    "G4_PUBLISH_DECISION",
)

STYLE_PROFILE_PATH = PROJ / "config" / "style_profile.yaml"


def load_style_profile():
    """Lee config/style_profile.yaml. Devuelve dict (vacío si no se puede)."""
    if yaml is None or not STYLE_PROFILE_PATH.exists():
        return {}
    try:
        return yaml.safe_load(STYLE_PROFILE_PATH.read_text(encoding="utf-8")) or {}
    except Exception:
        return {}


def ffprobe_video(path: Path):
    """Devuelve dict con width, height, fps, duration_s, codec, audio_codec."""
    cmd = [FFPROBE, "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        d = json.loads(r.stdout)
    except Exception:
        return None
    info = {}
    for s in d.get("streams", []):
        if s.get("codec_type") == "video":
            info["width"] = s.get("width", 0)
            info["height"] = s.get("height", 0)
            info["vcodec"] = s.get("codec_name", "?")
            fr = s.get("avg_frame_rate", "0/1").split("/")
            info["fps"] = round(int(fr[0]) / max(int(fr[1]), 1), 2) if len(fr) == 2 and fr[1] else 0
        elif s.get("codec_type") == "audio":
            info["acodec"] = s.get("codec_name", "?")
            info["achannels"] = s.get("channels", 0)
    info["duration_s"] = float(d.get("format", {}).get("duration", 0))
    return info


def find_output_video(pdir: Path, override: Path | None = None):
    if override:
        return override
    out_dir = pdir / "output"
    # Excluye Shorts/Reels/TikTok del candidato principal (chequeo 16:9 falla con verticales).
    SHORT_KW = ("short", "reel", "tiktok")
    candidates = [p for p in (out_dir.glob("vlog_v3_*.mp4") if out_dir.exists() else [])
                  if not any(k in p.name.lower() for k in SHORT_KW)]
    candidates.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return candidates[0] if candidates else None


def find_short_videos(pdir: Path):
    """Retorna lista de videos que parecen Shorts/Reels/TikTok."""
    out_dir = pdir / "output"
    if not out_dir.exists():
        return []
    shorts = []
    for p in out_dir.glob("*.mp4"):
        n = p.name.lower()
        if any(k in n for k in ("short", "reel", "tiktok")):
            shorts.append(p)
    # Deduplicar conservando orden
    seen = set()
    dedup = []
    for p in shorts:
        rp = str(p.resolve())
        if rp in seen:
            continue
        seen.add(rp)
        dedup.append(p)
    return dedup


def check(name: str, ok: bool | str, details: str = ""):
    """Devuelve tupla (status, name, details). ok puede ser True/False/'warn'."""
    if ok is True:
        marker = "PASS"
    elif ok == "warn":
        marker = "WARN"
    else:
        marker = "FAIL"
    return (marker, name, details)


def load_status(status_path: Path):
    if yaml is None:
        return None, "PyYAML no instalado"
    if not status_path.exists():
        return None, f"no existe: {status_path.name}"
    try:
        data = yaml.safe_load(status_path.read_text(encoding="utf-8")) or {}
    except Exception as exc:
        return None, f"YAML invalido: {exc}"
    return data, ""


def map_gates(status: dict):
    gates = status.get("approval_gates") or []
    out = {}
    for g in gates:
        if isinstance(g, dict) and g.get("id"):
            out[g["id"]] = g
    return out


def print_results(results):
    for marker, name, details in results:
        line = f"  [{marker}] {name}"
        if details:
            line += f" - {details}"
        print(line)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("viaje")
    ap.add_argument("--video", default=None, help="Path al MP4 (override)")
    args = ap.parse_args()

    pdir = (Path(args.viaje).resolve() if Path(args.viaje).is_dir() else (PROJ / "projects" / args.viaje))
    if not pdir.exists():
        print(f"[ERR] {pdir} no existe")
        sys.exit(1)

    video = find_output_video(pdir, Path(args.video) if args.video else None)
    results = []

    # --- STATUS / GATES ------------------------------------------------------
    status_path = pdir / "status.yaml"
    status, status_err = load_status(status_path)
    if status is None:
        results.append(check("status.yaml accesible", False, status_err))
    else:
        schema_version = status.get("schema_version")
        results.append(check("status.yaml accesible", True, f"schema_version={schema_version}"))
        results.append(check("schema_version >= 3", isinstance(schema_version, int) and schema_version >= 3, f"schema_version={schema_version}"))

        stage = status.get("stage", "?")
        # Si sigue en pending_approval, significa que aun no hay luz verde humana.
        results.append(
            check(
                "Stage no bloqueado por aprobacion",
                stage != "pending_approval",
                "stage=pending_approval (falta aprobacion humana)" if stage == "pending_approval" else f"stage={stage}",
            )
        )

        gates_by_id = map_gates(status)
        missing = [gid for gid in REQUIRED_GATES if gid not in gates_by_id]
        if missing:
            results.append(check("Gates requeridos G1-G4 existen", False, ", ".join(missing)))
        else:
            results.append(check("Gates requeridos G1-G4 existen", True, "ok"))
            unresolved = []
            for gid in REQUIRED_GATES:
                g_status = str(gates_by_id[gid].get("status", "")).strip().lower()
                if g_status != "approved":
                    unresolved.append(f"{gid}={g_status or 'missing'}")
            results.append(
                check(
                    "Gates editoriales aprobados (G1-G4)",
                    len(unresolved) == 0,
                    " ; ".join(unresolved) if unresolved else "ok",
                )
            )

    # --- VIDEO TECNICO -------------------------------------------------------
    if not video or not video.exists():
        results.append(check("Video MP4 existe", False, "no se encontro vlog_v3_*.mp4 en output/"))
        print_results(results)
        sys.exit(3)

    results.append(check("Video MP4 existe", True, video.name))
    info = ffprobe_video(video)
    if not info:
        results.append(check("ffprobe del video", False, "no se pudo leer metadata"))
    else:
        if info.get("width") and info.get("height"):
            ratio = info["width"] / info["height"]
            ok_ratio = abs(ratio - 16 / 9) < 0.02
            results.append(check("Aspect ratio 16:9", ok_ratio, f"{info['width']}x{info['height']} ({ratio:.2f})"))
        results.append(check("Resolucion >= 1080p", info.get("height", 0) >= 1080, f"{info.get('width')}x{info.get('height')}"))
        results.append(check("Codec h264/hevc", info.get("vcodec") in ("h264", "hevc"), info.get("vcodec", "?")))
        results.append(check("Audio AAC", info.get("acodec") == "aac", info.get("acodec", "?")))
        dur = info.get("duration_s", 0)
        results.append(check("Duracion >= 8s (monetizacion)", dur >= 8, f"{dur:.1f}s"))
        results.append(check("Duracion razonable (8-50 min)", True if 480 <= dur <= 3000 else "warn", f"{dur/60:.1f} min"))

    # --- TIMELINE / HOOK -----------------------------------------------------
    tl_path = None
    for name in [f"timeline_v3_{args.viaje}.json", "timeline_v3.json"]:
        p = pdir / "work" / name
        if p.exists():
            tl_path = p
            break

    if tl_path:
        tl = json.loads(tl_path.read_text(encoding="utf-8"))
        clips = tl.get("clips", [])
        has_intro = any(c.get("act") == "highlight_intro" for c in clips[:10])
        results.append(
            check(
                "Highlight intro presente",
                has_intro,
                "primeros clips con act=highlight_intro" if has_intro else "correr build_highlight_intro.py",
            )
        )

        chapters = tl.get("chapters", [])
        results.append(check("Chapters >= 5", len(chapters) >= 5, f"{len(chapters)} chapters"))
        normal_chapters = [c for c in chapters if c.get("title") != "Cold Open"]
        if normal_chapters:
            lens = [c["end"] - c["start"] for c in normal_chapters if "end" in c and "start" in c]
            if lens:
                avg_len = sum(lens) / len(lens)
                in_range = 45 <= avg_len <= 300
                results.append(check("Chapter length avg 45-300s", True if in_range else "warn", f"avg {avg_len:.0f}s"))

        # --- COLD OPEN / INTRO CAPS (2026-05-28) ----------------------
        # Auditoria visual del canal mostro que videos 2025+ tenian
        # cold opens de ~50s ("trailer Netflix"), versus 2-7s en los
        # videos 2021 (mejor retencion). Cap absoluto evita repetir el
        # patron. Defaults en config/style_profile.yaml § intro.
        sp = load_style_profile()
        intro_cfg = sp.get("intro") or {}
        max_total_intro_s = intro_cfg.get("max_total_intro_s", 15)
        title_must_appear_by_s = intro_cfg.get("title_must_appear_by_s", 10)

        # Duracion total del cold open
        intro_total = 0.0
        if chapters:
            first_chap = chapters[0] or {}
            first_title = (first_chap.get("title") or "").strip().lower()
            if first_title in ("cold open", "intro", "cold_open"):
                intro_total = float(first_chap.get("end", 0)) - float(first_chap.get("start", 0))
        if intro_total <= 0:
            intro_clips_fallback = [c for c in clips if c.get("act") in ("highlight_intro", "cold_open", "intro")]
            intro_total = sum(max(float(c.get("out", 0)) - float(c.get("in", 0)), 0.0) for c in intro_clips_fallback)

        if intro_total > 0:
            ok_intro_dur = intro_total <= max_total_intro_s
            results.append(
                check(
                    f"Cold open <= {max_total_intro_s}s",
                    True if ok_intro_dur else False,
                    f"{intro_total:.1f}s (cap {max_total_intro_s}s)",
                )
            )
        else:
            results.append(check(f"Cold open <= {max_total_intro_s}s", "warn", "no se detecto cold open (sin chapter 'Cold Open' ni clips con act intro)"))

        # Cuando aparece el titulo del video por primera vez
        title_time = None
        acc_t = 0.0
        for c in clips:
            in_s = float(c.get("in", 0))
            out_s = float(c.get("out", 0))
            clip_dur = max(out_s - in_s, 0.0)
            speed = c.get("speed")
            if speed and speed > 0:
                clip_dur = clip_dur / float(speed)
            t = c.get("title") or ""
            if isinstance(t, str) and t.strip():
                title_time = acc_t
                break
            acc_t += clip_dur

        if title_time is None:
            results.append(
                check(
                    f"Titulo aparece <= {title_must_appear_by_s}s",
                    "warn",
                    "ningun clip tiene field 'title' (revisar timeline)",
                )
            )
        else:
            ok_title_time = title_time <= title_must_appear_by_s
            results.append(
                check(
                    f"Titulo aparece <= {title_must_appear_by_s}s",
                    True if ok_title_time else False,
                    f"aparece a {title_time:.1f}s (cap {title_must_appear_by_s}s)",
                )
            )
    else:
        results.append(check("Timeline existe", False, "no encontrado"))

    # --- OPENING_90S_PRO checks ----------------------------------------------
    # Estándar editorial completo en docs/OBJETIVO.md § 6.
    # Defaults en config/style_profile.yaml § opening_90s.
    opening_cfg = sp.get("opening_90s") if 'sp' in dir() else load_style_profile().get("opening_90s") or {}
    if opening_cfg:
        gate_cfg = opening_cfg.get("gate") or {}
        rules = opening_cfg.get("hard_rules") or {}
        gate_blocks = gate_cfg.get("blocks_publish", False)

        # 1) CTA prohibido antes de N segundos (parse SRT)
        no_cta_before_s = rules.get("no_cta_before_s", 60)
        srt_files_check = list((pdir / "output").glob("*.srt")) if (pdir / "output").exists() else []
        if srt_files_check:
            srt_text = srt_files_check[0].read_text(encoding="utf-8", errors="ignore")
            cta_violation = None
            # Parse bloques: "HH:MM:SS,mmm --> HH:MM:SS,mmm\ntext"
            blocks = re.split(r"\n\s*\n", srt_text.strip())
            for blk in blocks:
                m = re.search(r"(\d{2}):(\d{2}):(\d{2}),", blk)
                if not m:
                    continue
                t_start = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
                if t_start >= no_cta_before_s:
                    break
                # Buscar CTA en el texto del bloque
                if re.search(r"suscr[íi]b|d[aá]le like|comenta(?:r|los)|sub[ei]rse al canal", blk, re.I):
                    cta_violation = t_start
                    break
            if cta_violation is not None:
                results.append(check(
                    f"Sin CTA en primeros {no_cta_before_s}s",
                    False if gate_blocks else "warn",
                    f"CTA detectado a {cta_violation}s en SRT"
                ))
            else:
                results.append(check(f"Sin CTA en primeros {no_cta_before_s}s", True, ""))

        # 2) Hook strength gate (corre score_hook_strength como subprocess)
        min_hook = gate_cfg.get("min_hook_score", 70)
        try:
            r = subprocess.run(
                [sys.executable, str(PROJ / "scripts" / "score_hook_strength.py"), args.viaje],
                capture_output=True, text=True, timeout=30, encoding="utf-8"
            )
            m = re.search(r"Hook strength:\s+(\d+)/100", r.stdout)
            if m:
                hook_score = int(m.group(1))
                ok_hook = hook_score >= min_hook
                results.append(check(
                    f"Hook strength >= {min_hook}",
                    True if ok_hook else ("warn" if not gate_blocks else False),
                    f"score {hook_score}/100"
                ))
            else:
                results.append(check(f"Hook strength >= {min_hook}", "warn", "no se pudo medir"))
        except Exception as e:
            results.append(check(f"Hook strength >= {min_hook}", "warn", f"error: {e}"))

        # 3) Brand intro respeta max_duration_s (si activado)
        brand_cfg = (opening_cfg.get("segments") or {}).get("brand_intro") or {}
        if brand_cfg.get("required") and tl_path:
            max_brand_s = brand_cfg.get("max_duration_s", 3)
            brand_clips = [c for c in tl.get("clips", []) if c.get("act") == "brand_intro"]
            if brand_clips:
                brand_dur = sum(
                    max(float(c.get("out", 0)) - float(c.get("in", 0)), 0.0) / float(c.get("speed", 1) or 1)
                    for c in brand_clips
                )
                ok_brand = brand_dur <= max_brand_s
                results.append(check(
                    f"Brand intro <= {max_brand_s}s",
                    True if ok_brand else False,
                    f"{brand_dur:.1f}s (cap {max_brand_s}s)"
                ))
            else:
                results.append(check(
                    f"Brand intro requerido", "warn",
                    "ningun clip con act=brand_intro (override pide required=true)"
                ))

    # --- SRT ------------------------------------------------------------------
    srt_files = list((pdir / "output").glob("*.srt")) if (pdir / "output").exists() else []
    if srt_files:
        srt = srt_files[0]
        content = srt.read_text(encoding="utf-8", errors="ignore")
        n_subs = content.count("-->")
        results.append(check("SRT existe", True, f"{srt.name} ({n_subs} subtitulos)"))
        results.append(check("SRT tiene >= 20 subtitulos", n_subs >= 20, f"{n_subs}"))
    else:
        results.append(check("SRT existe", False, "correr generate_srt.py"))

    # --- DESCRIPTION ----------------------------------------------------------
    desc_file = pdir / "output" / "youtube_description.txt"
    if desc_file.exists():
        desc = desc_file.read_text(encoding="utf-8")
        results.append(check("Description existe", True, f"{len(desc)} chars"))
        has_chapters_in_desc = "CAPITULOS" in desc.upper() or re.search(r"\b\d{1,2}:\d{2}\b", desc)
        results.append(check("Chapters en description", bool(has_chapters_in_desc), "encontrados mm:ss" if has_chapters_in_desc else "agregar"))
        cta = re.search(r"suscrib|comenta|coment", desc, re.I)
        results.append(check("CTA presente (suscribite/comenta)", bool(cta), ""))
        tags = re.findall(r"#\w+", desc)
        n_tags = len(tags)
        ok_tags = 4 <= n_tags <= 15
        results.append(check("Hashtags 4-15 (no spam)", True if ok_tags else "warn", f"{n_tags} hashtags"))
    else:
        results.append(check("Description existe", False, "correr generate_youtube_description.py"))

    # --- THUMBNAIL ------------------------------------------------------------
    thumb_candidates = [pdir / "output" / "thumbnail.jpg", pdir / "output" / "thumbnail_final.jpg"]
    thumb = next((t for t in thumb_candidates if t.exists()), None)
    if not thumb:
        thumbs = list((pdir / "output").glob("thumb*.jpg")) if (pdir / "output").exists() else []
        thumb = thumbs[0] if thumbs else None
    if thumb:
        size_kb = thumb.stat().st_size / 1024
        results.append(check("Thumbnail existe", True, f"{thumb.name} ({size_kb:.0f}KB)"))
        results.append(check("Thumbnail <2MB (YouTube limit)", size_kb < 2048, f"{size_kb:.0f}KB"))
    else:
        results.append(check("Thumbnail existe", False, "correr generate_final_thumbnail.py"))

    # --- SHORTS POLICY --------------------------------------------------------
    short_videos = find_short_videos(pdir)
    short_names = ", ".join(p.name for p in short_videos[:3])
    if len(short_videos) > 3:
        short_names += f", ... (+{len(short_videos) - 3})"
    results.append(
        check(
            "Minimo 2 Shorts por vlog",
            len(short_videos) >= 2,
            short_names if short_videos else "no se detectaron outputs tipo short/reel/tiktok",
        )
    )

    # --- TITULO ---------------------------------------------------------------
    ann_path = pdir / "clip_annotation.yaml"
    if yaml and ann_path.exists():
        ann = yaml.safe_load(ann_path.read_text(encoding="utf-8")) or {}
        title = (ann.get("meta") or {}).get("viaje", "")
        if title:
            results.append(check("Titulo definido", True, repr(title)))
            results.append(check("Titulo <70 chars (no truncado)", True if len(title) <= 70 else "warn", f"{len(title)} chars"))

    print_results(results)
    n_fail = sum(1 for r in results if r[0] == "FAIL")
    n_warn = sum(1 for r in results if r[0] == "WARN")
    n_pass = sum(1 for r in results if r[0] == "PASS")
    print(f"\nResumen: PASS={n_pass}  WARN={n_warn}  FAIL={n_fail}")

    if n_fail:
        print("\nNO SUBIR - corregi los FAIL primero.")
        sys.exit(4)
    if n_warn:
        print("\nSubir es posible, pero revisa los WARN.")
    else:
        print("\nLISTO PARA SUBIR.")


if __name__ == "__main__":
    main()
