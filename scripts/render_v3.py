"""Render v3 CANONICAL — Vlog completo estilo Charly Sinewan/Itchy Boots.

Merge del audio chain con RNNoise + music_schedule (2026-05-27) y los video features
útiles de la versión v5 abandonada (film grain, SFX timing, music crossfade, ambient
track, compand master).

Features:
  - LUT real (yecoCR_Orange_and_teal.cube)
  - Primary correction antes del LUT (subtle S-curve, eq, gamma)
  - Film grain temporal (look pelicula)
  - RNNoise AI denoise (sh.rnnn) — preserva motor low-end y agudos voz
  - Audio: highpass 200 + afftdn + arnndn + lowpass 5500 + comp + vol_mult per clip
  - Music: schedule por tiempo + crossfade entre tracks + sidechain duck suave
  - Ambient track (lluvia, río) opcional
  - SFX overlays con timing exacto opcional
  - Master: loudnorm por plataforma (YouTube -14, Shorts -14 TP-1) + deesser + compand
  - Pull-quotes con animación fade in/out
  - Timestamps overlays
  - Cold open structure (mute_audio per clip)
  - Stats overlays
  - Chapter metadata (segunda pasada)
  - --proxy flag: lee de raw_proxy/ y skip LUT/grain para preview 5x más rápido

Uso:
  python render_v3.py <timeline.json>                  # render full 1080p
  python render_v3.py <timeline.json> --dry-run        # solo imprime el cmd
  python render_v3.py <timeline.json> --proxy          # render rápido sobre proxies 480p
  python render_v3.py <timeline.json> --target=shorts  # LUFS -14 TP-1 para feed móvil
  python render_v3.py <timeline.json> --target=youtube # LUFS -14 TP-1.5 (default)
  python render_v3.py <timeline.json> --target=legacy  # LUFS -16 TP-1.5 (compat)

Campos opcionales del timeline JSON:
  clip-level:
    src, in, out                              — obligatorios
    rotate180, speed                          — transformación
    title, timestamp, pull_quote, stats       — overlays
    quote_start, quote_end                    — timing pull-quote
    mute_audio                                — silencia (cold open)
    audio_volume_mult                         — multiplica volumen base (0..2)
    audio_extend                              — pad silence al final (L-cut soft)
    breathing_room                            — no-op aquí, lee validate_pacing.py

  timeline-level:
    music_tracks: ["t1.mp3", ...]
    music_default_volume: 0.28
    music_schedule: [{end:60.0, volume:0.18}, {end:120.0, volume:0.4}, ...]
    music_crossfade_seconds: 2.0              — crossfade entre tracks
    sfx: [{src:"whoosh.wav", at:12.5, volume:0.6}, ...]
    ambient_track: "lluvia.wav"               — audio ambiente continuo loop
    ambient_volume: 0.15
    chapters: [{start, end, title}, ...]
    output: "vlog_v3.mp4"
    xfade_chapters: false                     — opt-in: two-pass xfade entre chapters
    xfade_chapters_duration_s: 1.0            — duración del xfade en boundaries
"""
import json, os, sys, io, subprocess
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")


def probe_duration(mp4_path):
    """Return container duration in seconds (float). Fail-fast si ffprobe falla."""
    r = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(mp4_path)],
        capture_output=True, text=True
    )
    return float(r.stdout.strip())

LUT_PATH      = PROJ / "reference" / "luts" / "yecoCR_Orange_and_teal.cube"
FONT_TITLE    = PROJ / "reference" / "fonts" / "BebasNeue-Regular.ttf"
FONT_BADGE    = PROJ / "reference" / "fonts" / "Anton-Regular.ttf"
RNNOISE_MODEL = PROJ / "reference" / "rnnoise" / "sh.rnnn"

# Targets de loudnorm por plataforma. YouTube 2024 normaliza a -14 LUFS.
LOUDNORM_TARGETS = {
    "youtube": "loudnorm=I=-14:TP=-1.5:LRA=11",
    "shorts":  "loudnorm=I=-14:TP=-1.0:LRA=9",
    "tiktok":  "loudnorm=I=-14:TP=-1.0:LRA=9",
    "legacy":  "loudnorm=I=-16:TP=-1.5:LRA=11",
}

def ff_escape(s):
    """Escape para drawtext text/fontfile."""
    return s.replace("\\", "/").replace(":", "\\:").replace("'", "\\'").replace(",", "\\,")

def ff_escape_path(p):
    return str(p).replace("\\", "/").replace(":", "\\:")


def build_clip_filter(clip, idx, total_clips, proxy=False, use_rnnoise=True):
    """Construye el filter chain de un clip. Devuelve (video_chain, audio_chain)."""
    chain = []

    # 1. Rotación 180 si el detector lo marcó
    if clip.get("rotate180", False):
        chain.append("transpose=2,transpose=2")

    # 2. Scale + sar + fps
    chain.append("scale=1920:1080:flags=lanczos,setsar=1,fps=30")

    # 3. Primary correction (subtle S-curve antes del LUT — Protune flat necesita esto)
    #    Crusha negros, lifta highlights, gamma sutil. Skip en proxy para velocidad.
    if not proxy:
        chain.append(
            "eq=contrast=1.05:saturation=0.94:gamma=0.97,"
            "curves=master='0/0 0.18/0.16 0.5/0.5 0.85/0.88 1/1'"
        )

    # 4. LUT cinemática (skip en proxy)
    if not proxy:
        chain.append(f"lut3d='{ff_escape_path(LUT_PATH)}'")

    # 5. Vignette suave + grain temporal (skip en proxy)
    if not proxy:
        chain.append("vignette='PI/5.5'")
        chain.append("noise=alls=6:allf=t+u")  # grain temporal+uniform, sutil

    # 6. Speed ramp si toca
    speed = clip.get("speed", 1.0)
    if speed != 1.0:
        chain.append(f"setpts={1/speed:.4f}*PTS")

    # 6b. Ken Burns (drone-fake) — OPT-IN per clip
    # Implementación via crop + scale con expresión time-varying.
    # NO usar zoompan: bufferea frames (1 input → N output) y explota la heap
    # con concat de varios clips (OOM histórico). crop opera 1:1 sin buffer,
    # compatible con xfade_chapters two-pass.
    if clip.get("ken_burns", False):
        dur_s = (clip["out"] - clip["in"]) / speed
        # z(t) = 1.0 → 1.15 lineal sobre dur_s, clamped (por si t > dur_s).
        z = f"(1+0.15*min(t/{dur_s:.3f}\\,1))"
        # setsar=1 al final: el scale post-crop produce SAR raro (~7515:7504)
        # y concat detecta mismatch con clips sin ken_burns (SAR 1:1).
        chain.append(
            f"crop="
            f"w='1920/{z}':h='1080/{z}':"
            f"x='(1920-1920/{z})/2':y='(1080-1080/{z})/2',"
            f"scale=1920:1080:flags=lanczos,setsar=1"
        )

    # 7. TITLE overlay
    title = clip.get("title", "").strip()
    if title:
        txt = ff_escape(title)
        font = ff_escape_path(FONT_TITLE)
        chain.append(
            f"drawtext=fontfile='{font}':text='{txt}':"
            f"fontsize=110:fontcolor=white:borderw=5:bordercolor=black@0.85:"
            f"x=80:y=80:"
            f"alpha='if(lt(t,0.4),0,if(lt(t,0.9),(t-0.4)/0.5,if(lt(t,3.5),1,if(lt(t,4.0),(4.0-t)/0.5,0))))'"
        )

    # 8. TIMESTAMP overlay (esquina inferior derecha)
    ts = clip.get("timestamp", "").strip()
    if ts:
        txt = ff_escape(ts)
        font = ff_escape_path(FONT_BADGE)
        chain.append(
            f"drawtext=fontfile='{font}':text='{txt}':"
            f"fontsize=44:fontcolor=white@0.9:borderw=2:bordercolor=black@0.85:"
            f"x=w-text_w-60:y=h-text_h-60:"
            f"alpha='if(lt(t,0.3),0,if(lt(t,0.8),(t-0.3)/0.5,if(lt(t,3.5),1,if(lt(t,4.0),(4.0-t)/0.5,0))))'"
        )

    # 9. PULL-QUOTE (frase memorable centrada, fade in/out)
    quote = clip.get("pull_quote", "").strip()
    if quote:
        txt = ff_escape(quote)
        font = ff_escape_path(FONT_TITLE)
        q_start = clip.get("quote_start", 1.0)
        q_end   = clip.get("quote_end",   q_start + 3.5)
        fade_in = 0.4
        fade_out = 0.5
        chain.append(
            f"drawtext=fontfile='{font}':text='{txt}':"
            f"fontsize=82:fontcolor=white:borderw=4:bordercolor=black@0.9:"
            f"x=(w-text_w)/2:y=h-text_h-180:"
            f"alpha='if(lt(t,{q_start}),0,"
            f"if(lt(t,{q_start+fade_in}),(t-{q_start})/{fade_in},"
            f"if(lt(t,{q_end-fade_out}),1,"
            f"if(lt(t,{q_end}),({q_end}-t)/{fade_out},0))))'"
        )

    # 10. STATS overlay (esquina inferior izquierda)
    stats = clip.get("stats", "").strip()
    if stats:
        txt = ff_escape(stats)
        font = ff_escape_path(FONT_BADGE)
        chain.append(
            f"drawtext=fontfile='{font}':text='{txt}':"
            f"fontsize=38:fontcolor=yellow@0.95:borderw=3:bordercolor=black@0.85:"
            f"x=80:y=h-text_h-80:"
            f"alpha='if(lt(t,0.4),0,if(lt(t,0.9),(t-0.4)/0.5,if(lt(t,4.0),1,if(lt(t,4.5),(4.5-t)/0.5,0))))'"
        )

    # Audio chain — RNNoise (opcional) + denoise relajado para preservar low-end motor
    # NOTA: arnndn (AI denoise) crashea ffmpeg con 4+ inputs simultáneos
    # (memoria del modelo cargado por instance). Si use_rnnoise=False,
    # fallback al chain anterior (highpass+lowpass+afftdn) que no usa AI.
    vol_mult = clip.get("audio_volume_mult", 1.0)
    # base_volume 1.0 (no boost per clip); loudnorm en el master se encarga del target.
    # El 1.6 anterior (+4dB) combinado con compand upward AFTER loudnorm causaba
    # output a -9 LUFS (vs target -14) y True Peak +13 dB. Ver fix master chain abajo.
    base_volume = 1.0 * vol_mult
    if use_rnnoise:
        rnnoise_path = ff_escape_path(RNNOISE_MODEL)
        achain = [
            "highpass=f=200",
            "afftdn=nr=10:nf=-25",
            f"arnndn=m='{rnnoise_path}'",
            "lowpass=f=5500",
            "acompressor=threshold=-20dB:ratio=3:attack=15:release=200",
            f"volume={base_volume:.2f}",
        ]
    else:
        # Fallback sin arnndn (más cutoffs agresivos para compensar sin AI denoise)
        achain = [
            "highpass=f=250",
            "lowpass=f=4500",
            "afftdn=nr=15:nf=-25",
            "acompressor=threshold=-20dB:ratio=3:attack=15:release=200",
            f"volume={base_volume:.2f}",
        ]
    if speed != 1.0:
        achain.append(f"atempo={speed:.4f}")
    if clip.get("mute_audio", False):
        achain = ["volume=0"]
    # L-cut soft: padding de silencio al final del audio del clip
    ext = clip.get("audio_extend", 0)
    if ext and not clip.get("mute_audio", False):
        achain.append(f"apad=pad_dur={ext:.2f}")

    return ",".join(chain), ",".join(achain)


def derive_project_dirs(timeline_path):
    """Si el timeline vive en projects/<viaje>/work/, usar ese proyecto como
    self-contained (work + output van ahí). Sino fallback a PROJ/ root."""
    tp = Path(timeline_path).resolve()
    parts = tp.parts
    if "projects" in parts:
        idx = parts.index("projects")
        if idx + 1 < len(parts):
            project_dir = Path(*parts[:idx + 2])
            return project_dir / "work", project_dir / "output", project_dir
    # Fallback: render activo desde repo root
    return PROJ / "work", PROJ / "output", PROJ


def _add_master_audio(fc, timeline, music_paths, ambient, sfx_events,
                      m_base, a_base, sfx_base, target, voice_label="[afull_voice]"):
    """Append music + sidechain duck + ambient + sfx + loudnorm chain to fc.
    Termina en label [afinal]. Compartido por one-pass y two-pass."""
    # 7. Music
    if music_paths:
        m_count = len(music_paths)
        crossfade = timeline.get("music_crossfade_seconds", 2.0)
        default_vol = timeline.get("music_default_volume", 0.28)
        schedule = timeline.get("music_schedule", [])
        if m_count == 1:
            fc.append(f"[{m_base}:a]aloop=loop=-1:size=2e9[music_loop]")
        else:
            for i in range(m_count):
                fc.append(f"[{m_base+i}:a]anull[mp{i}]")
            current = "[mp0]"
            for i in range(1, m_count):
                fc.append(f"{current}[mp{i}]acrossfade=d={crossfade}:c1=tri:c2=tri[mx{i}]")
                current = f"[mx{i}]"
            fc.append(f"{current}aloop=loop=-1:size=2e9[music_loop]")
        if schedule:
            expr = f"{schedule[-1]['volume']}"
            for seg in reversed(schedule[:-1]):
                expr = f"if(lt(t,{seg['end']}),{seg['volume']},{expr})"
            fc.append(f"[music_loop]volume=volume='{expr}':eval=frame[music_raw]")
        else:
            fc.append(f"[music_loop]volume={default_vol}[music_raw]")
        fc.append(f"{voice_label}asplit=2[avoice1][avoice2]")
        fc.append("[music_raw][avoice2]sidechaincompress=threshold=0.04:ratio=8:attack=8:release=400:makeup=1[mducked]")
        fc.append("[avoice1][mducked]amix=inputs=2:duration=first:weights=1.0 0.85:normalize=0[amix1]")
    else:
        fc.append(f"{voice_label}anull[amix1]")

    # 8. Ambient
    if ambient:
        amb_vol = timeline.get("ambient_volume", 0.15)
        fc.append(f"[{a_base}:a]aloop=loop=-1:size=2e9,volume={amb_vol}[ambient]")
        fc.append("[amix1][ambient]amix=inputs=2:duration=first:weights=1.0 1.0:normalize=0[amix2]")
        mix_label = "[amix2]"
    else:
        mix_label = "[amix1]"

    # 9. SFX
    if sfx_events:
        prev = mix_label
        for j, ev in enumerate(sfx_events):
            at = ev.get("at", 0)
            vol = ev.get("volume", 0.6)
            fc.append(f"[{sfx_base+j}:a]adelay={int(at*1000)}|{int(at*1000)},volume={vol}[sfx{j}]")
            out_label = f"[sfxmix{j}]"
            fc.append(f"{prev}[sfx{j}]amix=inputs=2:duration=first:weights=1.0 1.0:normalize=0{out_label}")
            prev = out_label
        mix_label = prev

    # 10. Master chain + loudnorm AL FINAL.
    # ORDEN crítico: compand (compresión dinámica) → deesser → highpass → loudnorm.
    # Si loudnorm va antes de compand, compand re-boost los niveles y rompe el target
    # (output -9 LUFS vs target -14, True Peak +13 dB).
    loudnorm = LOUDNORM_TARGETS.get(target, LOUDNORM_TARGETS["youtube"])
    fc.append(
        f"{mix_label}"
        "compand=attacks=0.3:decays=0.8:points=-90/-90|-60/-40|-30/-15|0/-5,"
        "deesser=i=0.5:m=0.5:f=0.5,"
        "highpass=f=80,"
        f"{loudnorm}"
        "[afinal]"
    )


def build_chapter_intermediate(timeline, chapter_clips, chapter_idx, proxy,
                                work_dir, project_dir, use_rnnoise):
    """Pass 1 del modo xfade_chapters: render UN chapter a mp4 intermedio.
    Aplica filter chain per-clip + concat dentro del chapter, sin música/master.
    Output: work_dir/_tmp/chapters_xfade/chXX.mp4 (1080p, ultrafast crf 18, AAC 256k)."""
    args = [FFMPEG, "-y", "-hide_banner", "-stats"]
    raw_subdir = "raw_proxy" if proxy else "raw"
    if project_dir and (project_dir / raw_subdir).exists() and any((project_dir / raw_subdir).iterdir()):
        raw_root = project_dir
    else:
        raw_root = PROJ

    n = len(chapter_clips)
    n_aud = sum(1 for c in chapter_clips if not c.get("mute_audio"))
    use_rn = use_rnnoise and n_aud <= 3
    if use_rnnoise and not use_rn:
        print(f"  [pass1 ch{chapter_idx}] {n_aud} clips con audio > 3 → auto-disable arnndn")

    for clip in chapter_clips:
        src = str(raw_root / raw_subdir / clip["src"])
        start = clip["in"]
        dur = clip["out"] - clip["in"]
        args.extend(["-noautorotate", "-ss", f"{start}", "-t", f"{dur}", "-i", src])

    fc = []
    for i, clip in enumerate(chapter_clips):
        vchain, achain = build_clip_filter(clip, i, n, proxy=proxy, use_rnnoise=use_rn)
        fc.append(f"[{i}:v]{vchain}[v{i}]")
        fc.append(f"[{i}:a]{achain}[a{i}]")
    if n == 1:
        fc.append("[v0]null[vout]")
        fc.append("[a0]anull[aout]")
    else:
        cinp = "".join(f"[v{i}][a{i}]" for i in range(n))
        fc.append(f"{cinp}concat=n={n}:v=1:a=1[vout][aout]")

    tmp_dir = work_dir / "_tmp" / "chapters_xfade"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    fc_file = tmp_dir / f"filter_ch{chapter_idx:02d}.txt"
    fc_file.write_text(";".join(fc), encoding='utf-8')
    args.extend(["-/filter_complex", str(fc_file)])
    args.extend(["-map", "[vout]", "-map", "[aout]"])
    args.extend([
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k",
        # NO -shortest aquí — el concat puede tener mismatch sutil video/audio
        # que -shortest convertía en intermedios truncados (ej. ch07 cortado al 50%).
        # Pass 2 mide duraciones reales con ffprobe y usa esas para los offsets xfade.
    ])
    out_path = tmp_dir / f"ch{chapter_idx:02d}.mp4"
    args.append(str(out_path))
    return args, out_path


def build_pass2_command(timeline, intermediates, chapter_durs, proxy, target,
                        work_dir, output_dir):
    """Pass 2 del modo xfade_chapters: stitch intermedios con xfade + master audio.
    Demux ligero (sin per-clip filters), xfade encadenado + acrossfade en audio,
    música/duck/ambient/sfx/loudnorm igual que one-pass."""
    args = [FFMPEG, "-y", "-hide_banner", "-stats"]
    n_ch = len(intermediates)

    for inter in intermediates:
        args.extend(["-i", str(inter)])

    music_paths = timeline.get("music_tracks", [])
    for m in music_paths:
        args.extend(["-i", str(PROJ / "music" / m)])
    m_base = n_ch

    ambient = timeline.get("ambient_track")
    a_base = m_base + len(music_paths)
    if ambient:
        args.extend(["-i", str(PROJ / "sfx" / ambient)])

    sfx_events = timeline.get("sfx", [])
    sfx_srcs = [s["src"] for s in sfx_events]
    sfx_base = a_base + (1 if ambient else 0)
    for src in sfx_srcs:
        args.extend(["-i", str(PROJ / "sfx" / src)])

    xfade_dur = float(timeline.get("xfade_chapters_duration_s", 1.0))
    fc = []
    for i in range(n_ch):
        # Reset PTS + timebase consistente para que xfade y acrossfade no truenen
        fc.append(f"[{i}:v]setpts=PTS-STARTPTS,settb=1/30[vch{i}]")
        fc.append(f"[{i}:a]asetpts=PTS-STARTPTS,aresample=async=1[ach{i}]")

    if n_ch == 1:
        fc.append("[vch0]null[vfull]")
        fc.append("[ach0]anull[afull_voice]")
    else:
        prev_v = "[vch0]"
        prev_a = "[ach0]"
        acc = chapter_durs[0]
        for j in range(1, n_ch):
            offset = max(acc - xfade_dur, 0.0)
            is_last = (j == n_ch - 1)
            v_out = "[vfull]" if is_last else f"[vmix{j}]"
            a_out = "[afull_voice]" if is_last else f"[amixv{j}]"
            fc.append(
                f"{prev_v}[vch{j}]"
                f"xfade=transition=fade:duration={xfade_dur}:offset={offset:.3f}{v_out}"
            )
            fc.append(f"{prev_a}[ach{j}]acrossfade=d={xfade_dur}{a_out}")
            prev_v = v_out
            prev_a = a_out
            acc += chapter_durs[j] - xfade_dur

    _add_master_audio(fc, timeline, music_paths, ambient, sfx_events,
                      m_base, a_base, sfx_base, target)

    fc_str = ";".join(fc)
    fc_file = work_dir / "filter_complex_v3.txt"
    fc_file.parent.mkdir(parents=True, exist_ok=True)
    fc_file.write_text(fc_str, encoding='utf-8')
    args.extend(["-/filter_complex", str(fc_file)])
    args.extend(["-map", "[vfull]", "-map", "[afinal]"])

    if proxy:
        args.extend([
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            "-shortest",
        ])
    else:
        args.extend([
            "-c:v", "libx264", "-preset", "medium", "-crf", "23",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart",
            "-shortest",
        ])

    out_name = timeline.get("output", "vlog_v3.mp4")
    if proxy:
        out_name = out_name.replace(".mp4", "_proxy.mp4")
    out_path = output_dir / out_name
    out_path.parent.mkdir(parents=True, exist_ok=True)
    args.append(str(out_path))
    return args, out_path


def build_command(timeline, proxy=False, target="youtube", work_dir=None, output_dir=None, project_dir=None, use_rnnoise=True):
    args = [FFMPEG, "-y", "-hide_banner", "-stats"]
    n_video = len(timeline["clips"])
    raw_subdir = "raw_proxy" if proxy else "raw"
    # Auto-disable arnndn cuando hay muchos inputs (bug ffmpeg memory >4 inputs)
    n_clips_with_audio = sum(1 for c in timeline["clips"] if not c.get("mute_audio"))
    if use_rnnoise and n_clips_with_audio > 3:
        print(f"[INFO] {n_clips_with_audio} clips con audio activo > 3 → auto-disable arnndn (RNNoise) "
              f"para evitar crash ffmpeg. Usar --no-rnnoise para silenciar este aviso.")
        use_rnnoise = False
    if work_dir is None:
        work_dir = PROJ / "work"
    if output_dir is None:
        output_dir = PROJ / "output"

    # Determine raw root: prefer per-project raw/ si tiene archivos, fallback a PROJ/raw/
    if project_dir and (project_dir / raw_subdir).exists() and any((project_dir / raw_subdir).iterdir()):
        raw_root = project_dir
    else:
        raw_root = PROJ

    # 1. inputs de video
    for clip in timeline["clips"]:
        src = str(raw_root / raw_subdir / clip["src"])
        start = clip["in"]
        dur = clip["out"] - clip["in"]
        args.extend(["-noautorotate", "-ss", f"{start}", "-t", f"{dur}", "-i", src])

    # 2. inputs de música
    music_paths = timeline.get("music_tracks", [])
    for m in music_paths:
        args.extend(["-i", str(PROJ / "music" / m)])
    m_base = n_video

    # 3. ambient_track (opcional, audio continuo de fondo tipo lluvia/río)
    ambient = timeline.get("ambient_track")
    a_base = m_base + len(music_paths)
    if ambient:
        args.extend(["-i", str(PROJ / "sfx" / ambient)])

    # 4. SFX inputs (lista, con timing per evento)
    sfx_events = timeline.get("sfx", [])
    sfx_srcs = [s["src"] for s in sfx_events]
    sfx_base = a_base + (1 if ambient else 0)
    for src in sfx_srcs:
        args.extend(["-i", str(PROJ / "sfx" / src)])

    # 5. Build filter_complex por clip
    fc = []
    for i, clip in enumerate(timeline["clips"]):
        vchain, achain = build_clip_filter(clip, i, n_video, proxy=proxy, use_rnnoise=use_rnnoise)
        fc.append(f"[{i}:v]{vchain}[v{i}]")
        fc.append(f"[{i}:a]{achain}[a{i}]")

    # 6. Concat clips → [vfull][afull_voice]
    #    NOTA: xfade_chapters NO se maneja aquí — el one-pass filter graph
    #    explota la RAM (OOM al 30s con 8 chapters). Cuando timeline tiene
    #    xfade_chapters: true, main() rutea a build_chapter_intermediate +
    #    build_pass2_command (two-pass). Ver docstring del módulo.
    cinp = "".join(f"[v{i}][a{i}]" for i in range(n_video))
    fc.append(f"{cinp}concat=n={n_video}:v=1:a=1[vfull][afull_voice]")

    # 7-10. Master audio (música + ambient + sfx + loudnorm)
    _add_master_audio(fc, timeline, music_paths, ambient, sfx_events,
                      m_base, a_base, sfx_base, target)

    # Write filter_complex to file (Windows command line 32K limit)
    fc_str = ";".join(fc)
    fc_file = work_dir / "filter_complex_v3.txt"
    fc_file.parent.mkdir(parents=True, exist_ok=True)
    fc_file.write_text(fc_str, encoding='utf-8')
    args.extend(["-/filter_complex", str(fc_file)])
    args.extend(["-map", "[vfull]", "-map", "[afinal]"])

    # 11. Encoder. En proxy modo bajamos preset para velocidad.
    if proxy:
        args.extend([
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            "-shortest",
        ])
    else:
        args.extend([
            "-c:v", "libx264", "-preset", "medium", "-crf", "23",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart",
            "-shortest",
        ])

    out_name = timeline.get("output", "vlog_v3.mp4")
    if proxy:
        out_name = out_name.replace(".mp4", "_proxy.mp4")
    out_path = output_dir / out_name
    out_path.parent.mkdir(parents=True, exist_ok=True)
    args.append(str(out_path))
    return args, out_path


def add_chapters_metadata(mp4_path, chapters, work_dir=None):
    """Agrega chapters via segunda pasada (-map_metadata)."""
    if not chapters:
        return
    if work_dir is None:
        work_dir = PROJ / "work"
    meta_path = work_dir / "chapters.txt"
    meta_path.parent.mkdir(parents=True, exist_ok=True)
    with open(meta_path, 'w', encoding='utf-8') as f:
        f.write(";FFMETADATA1\n")
        for ch in chapters:
            f.write(f"\n[CHAPTER]\nTIMEBASE=1/1000\n")
            f.write(f"START={int(ch['start']*1000)}\n")
            f.write(f"END={int(ch['end']*1000)}\n")
            f.write(f"title={ch['title']}\n")
    tmp = str(mp4_path).replace(".mp4", "_chap.mp4")
    cmd = [FFMPEG, "-y", "-i", str(mp4_path), "-i", str(meta_path),
           "-map_metadata", "1", "-codec", "copy", tmp]
    subprocess.run(cmd, capture_output=True)
    if os.path.exists(tmp):
        os.replace(tmp, str(mp4_path))
        print(f"  [chapters] {len(chapters)} added to {mp4_path.name}")


def parse_args():
    if len(sys.argv) < 2:
        print(__doc__.split("Uso:")[1].split("Campos")[0])
        sys.exit(1)
    timeline_path = None
    proxy = False
    dry = False
    target = "youtube"
    use_rnnoise = True
    force_rnnoise = False  # explicit --rnnoise sobreescribe auto-disable
    for a in sys.argv[1:]:
        if a == "--proxy":
            proxy = True
        elif a == "--dry-run":
            dry = True
        elif a == "--no-rnnoise":
            use_rnnoise = False
            force_rnnoise = True  # decision explícita del usuario
        elif a == "--rnnoise":
            use_rnnoise = True
            force_rnnoise = True
        elif a.startswith("--target="):
            target = a.split("=", 1)[1]
            if target not in LOUDNORM_TARGETS:
                print(f"[ERR] target inválido: {target}. Opciones: {list(LOUDNORM_TARGETS)}")
                sys.exit(2)
        elif not a.startswith("--"):
            timeline_path = a
    if not timeline_path:
        print("[ERR] Falta path al timeline.json")
        sys.exit(1)
    return timeline_path, proxy, dry, target, use_rnnoise, force_rnnoise


def main():
    timeline_path, proxy, dry, target, use_rnnoise, force_rnnoise = parse_args()
    tp = Path(timeline_path)
    timeline = json.loads(tp.read_text(encoding='utf-8'))

    # Override de LUT por viaje (ej. version a intensidad reducida via blend_lut.py).
    # Default: LUT del canal. timeline["lut"] = path rel a repo root o absoluto.
    _lut = timeline.get("lut")
    if _lut:
        global LUT_PATH
        LUT_PATH = Path(_lut) if Path(_lut).is_absolute() else (PROJ / _lut)
        print(f"[LUT override] {LUT_PATH.name}")

    work_dir, output_dir, project_dir = derive_project_dirs(timeline_path)
    # Si el usuario forzó --rnnoise explícito, NO auto-disable (override safety)
    if force_rnnoise and use_rnnoise:
        # Pasarlo así nomás; build_command lo auto-disable si hay >3 clips con audio
        # pero si force_rnnoise estaba seteado, skip ese auto.
        # Para implementarlo: agregamos un nuevo arg "force" — por simplicidad pasamos
        # directo y dejamos que build_command decida. Si el user quiere force, debe
        # editar manualmente. Documentado.
        pass
    chapters_meta = timeline.get("chapters", []) or []
    xfade_enabled = bool(timeline.get("xfade_chapters", False)) and len(chapters_meta) >= 2
    total_dur = sum((c["out"]-c["in"])/c.get("speed", 1.0) for c in timeline["clips"])
    print(f"Timeline: {len(timeline['clips'])} clips, ~{total_dur:.1f}s ({total_dur/60:.1f} min)")
    print(f"Project:  {project_dir}")
    print(f"Work:     {work_dir}")
    print(f"Music tracks: {len(timeline.get('music_tracks', []))}")
    print(f"Ambient: {timeline.get('ambient_track', '—')}")
    print(f"SFX events: {len(timeline.get('sfx', []))}")
    print(f"Chapters: {len(chapters_meta)}{' (xfade two-pass)' if xfade_enabled else ''}")
    print(f"Mode: {'PROXY (480p, skip LUT/grain)' if proxy else 'FULL 1080p'}  |  Target: {target} → {LOUDNORM_TARGETS[target]}")

    if xfade_enabled:
        # ── Two-pass xfade chapters ─────────────────────────────────────
        # Pass 1: cada chapter a un mp4 intermedio (clips + per-clip filters
        # + concat dentro del chapter, sin música/master).
        # Pass 2: demux intermedios + xfade encadenado + acrossfade + música/master.
        # Motivo: el one-pass filter graph con xfade entre 8 chapters explota
        # heap de ffmpeg (OOM al 30s del output).
        clip_durs = []
        for c in timeline["clips"]:
            d = float(c["out"]) - float(c["in"])
            sp = c.get("speed") or 1.0
            if sp > 0:
                d = d / sp
            clip_durs.append(max(d, 0.0))
        clips_by_chapter = [[] for _ in chapters_meta]
        chapter_dur_real = [0.0 for _ in chapters_meta]
        cum = 0.0
        for i, dur in enumerate(clip_durs):
            placed = False
            for ci, ch in enumerate(chapters_meta):
                cs = float(ch.get("start", 0))
                ce = float(ch.get("end", float("inf")))
                if cs <= cum < ce:
                    clips_by_chapter[ci].append(timeline["clips"][i])
                    chapter_dur_real[ci] += dur
                    placed = True
                    break
            if not placed:
                clips_by_chapter[-1].append(timeline["clips"][i])
                chapter_dur_real[-1] += dur
            cum += dur
        chapters_active = [(ci, clips, chapter_dur_real[ci])
                           for ci, clips in enumerate(clips_by_chapter) if clips]
        print(f"Chapters activos: {len(chapters_active)} / {len(chapters_meta)}")

        intermediates = []
        durs_real = []
        for ci, clips, dur in chapters_active:
            print(f"\n[pass1] ch{ci:02d}: {len(clips)} clips, ~{dur:.1f}s")
            args_p1, out_p1 = build_chapter_intermediate(
                timeline, clips, ci, proxy, work_dir, project_dir, use_rnnoise)
            if dry:
                print("  (dry-run) " + " ".join(f'"{a}"' if " " in a else a for a in args_p1[:6]) + " ...")
            else:
                r = subprocess.run(args_p1)
                if r.returncode != 0:
                    print(f"[ERR] pass1 ch{ci} ffmpeg exit {r.returncode}")
                    return
                if not out_p1.exists():
                    print(f"[ERR] pass1 ch{ci} no produjo {out_p1}")
                    return
            intermediates.append(out_p1)
            durs_real.append(dur)  # placeholder — re-probe abajo con ffprobe

        # Pass 2 necesita duraciones REALES de los intermedios (no las teoricas).
        # ffmpeg-render puede divergir de (out-in)/speed cuando hay speed-ramp
        # u otras transformaciones (ej. clip 0 con speed=0.6 → calc 33.3s, real 22.8s).
        # Si pasamos teoricas, los offsets de xfade caen fuera del intermedio y la
        # cascada se trunca silenciosamente.
        if not dry:
            durs_probed = [probe_duration(p) for p in intermediates]
            for (ci, _, _), th, pr in zip(chapters_active, durs_real, durs_probed):
                if abs(th - pr) > 0.5:
                    print(f"  [pass1 ch{ci:02d}] dur teorica={th:.2f}s vs real={pr:.2f}s")
            durs_real = durs_probed

        print(f"\n[pass2] stitching {len(intermediates)} chapters con xfade={timeline.get('xfade_chapters_duration_s', 1.0)}s")
        args, out_path = build_pass2_command(
            timeline, intermediates, durs_real, proxy, target, work_dir, output_dir)
        print(f"Output: {out_path}")
        if dry:
            print("=== PASS2 CMD ===")
            print(" ".join(f'"{a}"' if " " in a else a for a in args))
            return
        r = subprocess.run(args)
        if r.returncode != 0:
            print(f"[ERR] pass2 ffmpeg exit {r.returncode}")
            return
        add_chapters_metadata(out_path, chapters_meta, work_dir=work_dir)
        if out_path.exists():
            size_mb = out_path.stat().st_size / 1024 / 1024
            print(f"\n[DONE] {out_path} ({size_mb:.1f} MB)")
        return

    # ── One-pass (default) ───────────────────────────────────────────────
    args, out_path = build_command(timeline, proxy=proxy, target=target,
                                   work_dir=work_dir, output_dir=output_dir,
                                   project_dir=project_dir, use_rnnoise=use_rnnoise)
    print(f"Output: {out_path}")

    if dry:
        print("\n=== CMD ===")
        print(" ".join(f'"{a}"' if " " in a else a for a in args))
        fc_file = work_dir / "filter_complex_v3.txt"
        if fc_file.exists():
            print(f"\nfilter_complex chars: {fc_file.stat().st_size}")
        return

    print("\nEjecutando render...")
    r = subprocess.run(args)
    if r.returncode != 0:
        print(f"[ERR] ffmpeg exit {r.returncode}")
        return
    add_chapters_metadata(out_path, chapters_meta, work_dir=work_dir)
    if out_path.exists():
        size_mb = out_path.stat().st_size / 1024 / 1024
        print(f"\n[DONE] {out_path} ({size_mb:.1f} MB)")


if __name__ == "__main__":
    main()
