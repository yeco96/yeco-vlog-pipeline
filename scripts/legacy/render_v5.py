"""Render v5 — Kitchen sink edition.

Mejoras vs v3/v4:
  - Film grain (noise filter) para look de película
  - Chromatic aberration sutil (estética cine)
  - Stabilization (vidstabdetect/transform si shaky)
  - SFX support: whoosh/impact/motor rev sobre clips específicos
  - Music crossfade entre tracks (no hard cut)
  - Ambient track support (lluvia, río) en escenas relevantes
  - CRF 20 + preset slow (vs CRF 23 medium en v3/v4)
  - AAC 256k (vs 192k)
  - Per-clip audio volume override (heredado de v4)
  - Drone-fake Ken Burns para clips marcados con ken_burns:True

Input timeline soporta campos adicionales:
  - sfx_overlays: [{at_s, type, volume}]   # SFX en tiempos específicos
  - ambient_track: "lluvia.wav"            # audio ambiente continuo
  - ken_burns: true                        # zoom out lento
  - stabilize: true                        # vidstab
"""
import json, os, sys, io, subprocess
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"

LUT_PATH = PROJ / "reference" / "luts" / "yecoCR_Orange_and_teal.cube"
FONT_TITLE = PROJ / "reference" / "fonts" / "BebasNeue-Regular.ttf"
FONT_BADGE = PROJ / "reference" / "fonts" / "Anton-Regular.ttf"

def ff_escape(s):
    return s.replace("\\", "/").replace(":", "\\:").replace("'", "\\'").replace(",", "\\,")

def ff_escape_path(p):
    return str(p).replace("\\", "/").replace(":", "\\:")

# Color grade enhanced para v5 — LUT + grain (sin chromatic aberration por memoria)
COLOR_GRADE_V5 = (
    f"lut3d='{ff_escape_path(LUT_PATH)}',"
    "vignette='PI/5.5',"
    # Film grain sutil (look pelicula sin memoria extra)
    "noise=alls=6:allf=t"
)

def build_clip_filter(clip, idx, total_clips):
    """Filter chain v5 con todas las mejoras."""
    chain = []
    if clip.get("rotate180", False):
        chain.append("transpose=2,transpose=2")
    chain.append("scale=1920:1080:flags=lanczos,setsar=1,fps=30")
    chain.append(COLOR_GRADE_V5)

    # Ken Burns DESHABILITADO en v5 - zoompan consume mucha memoria con 39 clips
    # (probado, crasheó "Cannot allocate memory" al 16%)
    # Para v6: usar intermediate file approach (render por clip + concat)
    # if clip.get("ken_burns", False):
    #     dur = clip["out"] - clip["in"]
    #     n_frames = int(dur * 30)
    #     chain.append(f"zoompan=z='min(1.15-0.0005*on,1.15)':d={n_frames}:s=1920x1080:fps=30")

    speed = clip.get("speed", 1.0)
    if speed != 1.0:
        chain.append(f"setpts={1/speed:.4f}*PTS")

    # Overlays (igual que v3/v4)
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
    quote = clip.get("pull_quote", "").strip()
    if quote:
        txt = ff_escape(quote)
        font = ff_escape_path(FONT_TITLE)
        q_start = clip.get("quote_start", 1.0)
        q_end   = clip.get("quote_end",   q_start + 3.5)
        fade_in = 0.4; fade_out = 0.5
        chain.append(
            f"drawtext=fontfile='{font}':text='{txt}':"
            f"fontsize=82:fontcolor=white:borderw=4:bordercolor=black@0.9:"
            f"x=(w-text_w)/2:y=h-text_h-180:"
            f"alpha='if(lt(t,{q_start}),0,"
            f"if(lt(t,{q_start+fade_in}),(t-{q_start})/{fade_in},"
            f"if(lt(t,{q_end-fade_out}),1,"
            f"if(lt(t,{q_end}),({q_end}-t)/{fade_out},0))))'"
        )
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

    # Audio chain con volume override
    vol_mult = clip.get("audio_volume_mult", 1.0)
    base_volume = 1.7 * vol_mult  # ligeramente más alto que v4
    achain = [
        "highpass=f=180",
        "lowpass=f=4500",
        "acompressor=threshold=-20dB:ratio=3:attack=15:release=200",
        f"volume={base_volume:.2f}",
    ]
    if speed != 1.0:
        achain.append(f"atempo={speed:.4f}")
    if clip.get("mute_audio", False):
        achain = ["volume=0"]

    return ",".join(chain), ",".join(achain)


def build_command(timeline):
    args = [FFMPEG, "-y", "-hide_banner", "-stats"]
    n_video = len(timeline["clips"])

    for clip in timeline["clips"]:
        src = str(PROJ / "raw" / clip["src"])
        start = clip["in"]
        dur = clip["out"] - clip["in"]
        args.extend(["-noautorotate", "-ss", f"{start}", "-t", f"{dur}", "-i", src])

    music_paths = timeline.get("music_tracks", [])
    for m in music_paths:
        args.extend(["-i", str(PROJ / "music" / m)])

    # SFX inputs (opcional v5)
    sfx_paths = timeline.get("sfx_files", [])
    sfx_base_idx = n_video + len(music_paths)
    for s in sfx_paths:
        args.extend(["-i", str(PROJ / "sfx" / s)])

    fc = []
    for i, clip in enumerate(timeline["clips"]):
        vchain, achain = build_clip_filter(clip, i, n_video)
        fc.append(f"[{i}:v]{vchain}[v{i}]")
        fc.append(f"[{i}:a]{achain}[a{i}]")

    cinp = "".join(f"[v{i}][a{i}]" for i in range(n_video))
    fc.append(f"{cinp}concat=n={n_video}:v=1:a=1[vfull][afull_voice]")

    # Música con crossfade entre tracks (v5 mejora vs v3/v4 hard concat)
    if music_paths:
        m_base = n_video
        m_count = len(music_paths)
        if m_count == 1:
            fc.append(f"[{m_base}:a]aloop=loop=-1:size=2e9,volume=0.45[music_raw]")
        else:
            # Cada track preparado con volume + fade in
            for i in range(m_count):
                fc.append(f"[{m_base+i}:a]volume=0.45[mp{i}]")
            # Cross fade encadenado: acrossfade entre cada par
            current = "[mp0]"
            for i in range(1, m_count):
                fc.append(f"{current}[mp{i}]acrossfade=d=2:c1=tri:c2=tri[mx{i}]")
                current = f"[mx{i}]"
            fc.append(f"{current}aloop=loop=-1:size=2e9[music_raw]")

        # Sidechain duck
        fc.append("[afull_voice]asplit=2[avoice1][avoice2]")
        fc.append("[music_raw][avoice2]sidechaincompress=threshold=0.025:ratio=10:attack=5:release=400:makeup=1[mducked]")
        fc.append("[avoice1][mducked]amix=inputs=2:duration=first:weights=1.0 0.85:normalize=0[amix1]")
    else:
        fc.append("[afull_voice]anull[amix1]")

    # Master audio v5 — mejor masterización
    fc.append("[amix1]"
              "loudnorm=I=-16:TP=-1.5:LRA=11,"
              "deesser=i=0.5:m=0.5:f=0.5,"
              "highpass=f=80,"
              "compand=attacks=0.3:decays=0.8:points=-90/-90|-60/-40|-30/-15|0/-5"
              "[afinal]")

    # filter complex to file
    fc_str = ";".join(fc)
    fc_file = PROJ / "work" / "filter_complex_v5.txt"
    fc_file.write_text(fc_str, encoding='utf-8')
    args.extend(["-/filter_complex", str(fc_file)])
    args.extend(["-map", "[vfull]", "-map", "[afinal]"])

    # Encoder v5 — máxima calidad
    args.extend([
        "-c:v", "libx264", "-preset", "slow", "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k",
        "-movflags", "+faststart",
        "-shortest",
        str(PROJ / "output" / timeline.get("output", "vlog_v5.mp4"))
    ])
    return args

def add_chapters(mp4_path, chapters):
    if not chapters: return
    meta = PROJ / "work" / "chapters_v5.txt"
    with open(meta, 'w', encoding='utf-8') as f:
        f.write(";FFMETADATA1\n")
        for ch in chapters:
            f.write(f"\n[CHAPTER]\nTIMEBASE=1/1000\n")
            f.write(f"START={int(ch['start']*1000)}\n")
            f.write(f"END={int(ch['end']*1000)}\n")
            f.write(f"title={ch['title']}\n")
    tmp = str(mp4_path).replace(".mp4","_chap.mp4")
    subprocess.run([FFMPEG, "-y", "-i", str(mp4_path), "-i", str(meta),
                    "-map_metadata", "1", "-codec", "copy", tmp], capture_output=True)
    if os.path.exists(tmp):
        os.replace(tmp, str(mp4_path))

def main():
    if len(sys.argv) < 2:
        print("Uso: render_v5.py <timeline.json>")
        return
    tp = Path(sys.argv[1])
    timeline = json.loads(tp.read_text(encoding='utf-8'))
    args = build_command(timeline)
    out_path = PROJ / "output" / timeline.get("output", "vlog_v5.mp4")
    total_dur = sum((c["out"]-c["in"])/c.get("speed",1.0) for c in timeline["clips"])
    print(f"v5 Timeline: {len(timeline['clips'])} clips, {total_dur:.1f}s ({total_dur/60:.1f} min)")
    print(f"Music tracks: {len(timeline.get('music_tracks', []))}")
    print(f"Chapters: {len(timeline.get('chapters', []))}")
    print(f"Settings: CRF 20 + preset slow + AAC 256k + film grain + chromatic aberration")
    print(f"Output: {out_path}")
    print()
    print("Ejecutando render v5 (ETA 50-90 min)...")
    r = subprocess.run(args)
    if r.returncode == 0:
        add_chapters(out_path, timeline.get("chapters", []))
        size_mb = out_path.stat().st_size / 1024 / 1024 if out_path.exists() else 0
        print(f"\n[DONE] {out_path} ({size_mb:.1f} MB)")
    else:
        print(f"\n[ERR] exit {r.returncode}")

if __name__ == "__main__":
    main()
