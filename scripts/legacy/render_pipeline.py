"""Constructor del filter_complex de ffmpeg para el render final.

Entrada: timeline.json (ver timeline_builder.py)
Salida: comando ffmpeg ejecutado -> output/<nombre>.mp4
"""
import json, os, sys, io, subprocess
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJ = Path(r"C:\Users\Usuario\Videos\video")
FFMPEG = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-124279-g0f6ba39122-win64-gpl\bin\ffmpeg.exe"

# Fuente para drawtext (ffmpeg necesita ruta con / o doble \)
FONT_TITLE = str(PROJ / "reference" / "fonts" / "BebasNeue-Regular.ttf").replace("\\","/").replace(":","\\:")
FONT_SUB   = str(PROJ / "reference" / "fonts" / "Montserrat-Bold.ttf").replace("\\","/").replace(":","\\:")

# Color grade teal-orange suave (cinematico, no agresivo)
COLOR_GRADE = (
    "eq=contrast=1.08:brightness=0.01:saturation=1.12,"
    "colorbalance=rs=-0.03:gs=-0.02:bs=0.07:rh=0.06:gh=0.02:bh=-0.05,"
    "curves=preset=increase_contrast"
)

def escape_drawtext(s):
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace(",", "\\,")

def build_command(timeline):
    args = [FFMPEG, "-y", "-hide_banner", "-stats"]
    fc = []
    n_video = len(timeline["clips"])

    # 1. inputs de video (con -ss/-t para no decodificar todo)
    for clip in timeline["clips"]:
        src = str(PROJ / "raw" / clip["src"])
        start = clip["in"]
        dur = clip["out"] - clip["in"]
        args.extend(["-noautorotate", "-ss", f"{start}", "-t", f"{dur}", "-i", src])

    # 2. inputs de musica
    for m in timeline.get("music_tracks", []):
        args.extend(["-i", str(PROJ / "music" / m)])

    # 3. filter_complex
    for i, clip in enumerate(timeline["clips"]):
        chain = []
        if clip.get("rotate180", False):
            chain.append("transpose=2,transpose=2")
        chain.append("scale=1920:1080:flags=lanczos,setsar=1,fps=30")
        chain.append(COLOR_GRADE)
        # Vignette suave para look cinematico
        chain.append("vignette='PI/5'")
        # Speed change
        if clip.get("speed", 1.0) != 1.0:
            spd = clip["speed"]
            chain.append(f"setpts={1/spd:.4f}*PTS")
        # Title overlay (drawtext) si hay
        title = clip.get("title", "").strip()
        if title:
            txt = escape_drawtext(title)
            # Aparece a t=0.5s, sale a t=4.0s del clip
            chain.append(
                f"drawtext=fontfile='{FONT_TITLE}':text='{txt}':"
                f"fontsize=90:fontcolor=white:borderw=4:bordercolor=black@0.85:"
                f"x=80:y=80:"
                f"alpha='if(lt(t,0.5),0,if(lt(t,1.0),(t-0.5)/0.5,if(lt(t,3.5),1,if(lt(t,4.0),(4.0-t)/0.5,0))))'"
            )
        # Note pequeno tipo "Day 1 - Los Santos" en esquina inferior (deshabilitado por default; usar campo subtitle)
        sub = clip.get("subtitle", "").strip()
        if sub:
            txt = escape_drawtext(sub)
            chain.append(
                f"drawtext=fontfile='{FONT_SUB}':text='{txt}':"
                f"fontsize=36:fontcolor=white:borderw=2:bordercolor=black@0.85:"
                f"x=(w-text_w)/2:y=h-120:"
                f"alpha='if(lt(t,0.3),0,if(lt(t,0.8),(t-0.3)/0.5,if(lt(t,3.0),1,if(lt(t,3.5),(3.5-t)/0.5,0))))'"
            )
        fc.append(f"[{i}:v]" + ",".join(chain) + f"[v{i}]")

        # Audio chain por clip: highpass para cortar viento, lowpass para cortar agudo, comp suave, volumen
        achain = ["highpass=f=200", "lowpass=f=4000", "acompressor=threshold=-20dB:ratio=3:attack=10:release=200", "volume=1.5"]
        if clip.get("speed", 1.0) != 1.0:
            achain.append(f"atempo={clip['speed']:.4f}")
        fc.append(f"[{i}:a]" + ",".join(achain) + f"[a{i}]")

    # 4. Concat de video+audio de todos los clips
    cinp = "".join(f"[v{i}][a{i}]" for i in range(n_video))
    fc.append(f"{cinp}concat=n={n_video}:v=1:a=1[vout][aout_voice]")

    # 5. Musica: si hay varias, concatenar; sino loop
    music_paths = timeline.get("music_tracks", [])
    if music_paths:
        m_count = len(music_paths)
        if m_count == 1:
            fc.append(f"[{n_video}:a]aloop=loop=-1:size=2e9,volume=0.45[music_raw]")
        else:
            # Concat de varias pistas y luego loop
            minp = "".join(f"[{n_video+i}:a]" for i in range(m_count))
            fc.append(f"{minp}concat=n={m_count}:v=0:a=1[music_concat]")
            fc.append("[music_concat]aloop=loop=-1:size=2e9,volume=0.45[music_raw]")

        # Sidechain duck musica con voz
        fc.append("[aout_voice]asplit=2[avoice1][avoice2]")
        fc.append("[music_raw][avoice2]sidechaincompress=threshold=0.03:ratio=8:attack=5:release=400:makeup=1[mducked]")
        fc.append("[avoice1][mducked]amix=inputs=2:duration=first:weights=1.0 0.85:normalize=0[afinal]")
        audio_out = "[afinal]"
    else:
        audio_out = "[aout_voice]"

    args.extend(["-filter_complex", ";".join(fc)])
    args.extend(["-map", "[vout]", "-map", audio_out])

    # 6. Encoder: H264 software, CRF 24 (calidad alta YouTube-friendly, archivo ~1GB para 12min)
    args.extend([
        "-c:v", "libx264", "-preset", "medium", "-crf", "24",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        "-shortest",
        str(PROJ / "output" / timeline.get("output", "vlog_final.mp4"))
    ])
    return args

def main():
    if len(sys.argv) < 2:
        print("Uso: render_pipeline.py <timeline.json> [--dry-run]")
        return
    timeline = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    dry = "--dry-run" in sys.argv
    args = build_command(timeline)
    out = str(PROJ / "output" / timeline.get("output", "vlog_final.mp4"))
    total_dur = sum(c["out"]-c["in"] for c in timeline["clips"])
    print(f"Timeline: {len(timeline['clips'])} clips, {total_dur:.1f}s ({total_dur/60:.1f} min)")
    print(f"Music tracks: {len(timeline.get('music_tracks', []))}")
    print(f"Output: {out}")
    if dry:
        print("\nCMD:")
        print(" ".join(args))
        return
    print("\nEjecutando render...")
    r = subprocess.run(args)
    if r.returncode == 0:
        size = os.path.getsize(out)/1024/1024 if os.path.exists(out) else 0
        print(f"\n[DONE] {out}  ({size:.1f} MB)")
    else:
        print(f"\n[ERR] ffmpeg exit {r.returncode}")

if __name__ == "__main__":
    main()
