#!/usr/bin/env python3
"""
Export a project timeline_v3 JSON to Final Cut Pro 7 XML (xmeml v5)
for Adobe Premiere Pro import (tested target: Premiere Pro 2021).

Usage:
    python scripts/export_premiere_xml.py projects/<viaje>
    python scripts/export_premiere_xml.py projects/<viaje> --proxy
    python scripts/export_premiere_xml.py projects/<viaje> --fps 30 --timeline work/timeline_v3.json

Output:
    projects/<viaje>/output/<viaje>_premiere.xml
    projects/<viaje>/output/<viaje>_premiere_proxy.xml   (--proxy)

What IS exported (video pipeline -> Premiere):
    - V1+A1 cuts in sequence order, linked, native audio (mute_audio disables A1)
    - A2 music track from timeline.music_schedule[] with per-clip linear
      volume baked as Audio Levels filter, plus Cross Fade transitions
      between adjacent music clips
    - Per-clip markers (chapter, title, timestamp, stats, pull_quote, TODOs)
      with <comment> context and color hints
    - Semantic crew markers per clip (optional fields, absent = none):
      dewind / verify_audio (red), open_loop plant|payoff (purple),
      silence (gray), thumb_frame (orange)
    - Narrative-spine sequence markers on the ruler: [FIN COLD OPEN], [CLIMAX],
      [LOOP ...], [SILENCIO] (derived from clip act/rol_editorial + crew fields)
    - Finale dip-to-black transition on the tail of the last clip
    - Sequence-level chapter markers visible on the timeline ruler
    - Constant speed via <timeremap> when clip.speed != 1.0
    - Cross-dissolve transitions on V1 at chapter boundaries (30 frames)
    - Project bins per chapter ("00 Intro", "01 I. Caminata Nocturna", ...)
      with master clips, plus "Music", optional "Candidates" and "Shorts"
    - Clip names prefixed with editorial act tag ([intro], [ch3], [outro]...)
    - Optional second sequence at 1080x1920 for Shorts from
      work/vertical_candidates.json (skipped if not present)
    - Optional beat markers at sequence level from work/beats.json or
      work/snap_beats.json (skipped if not present)
    - Optional Candidates bin with unused high-score b-roll from
      work/cinematic.json + work/story.json + work/adrenaline.json
      (skipped if not present)
    - --proxy mode emits raw_proxy/GL*.MP4 paths (480p LRV-based proxies)

What is NOT exported (re-apply in Premiere):
    - LUT yecoCR_Orange_and_teal (use Lumetri Color preset)
    - SFX track (sfx_mapper output not modeled here)
    - Ambient track (assign_ambient_track output)
    - Title clips for pull-quotes (recreate with a saved MOGRT preset)
    - Ken Burns crops, grain, loudness normalization

Future enhancements (documented so they're not lost):
    - A-roll on V1 / B-roll on V2 auto-split by rol_editorial (enables the
      J/L-cut workflow). Not done yet: it changes the cut model (b-roll covers
      a-roll instead of adding time) and is editorial, not mechanical — would
      need to be opt-in (flag) to preserve the proven flat V1+A1 behavior.
    - Native-audio volume keyframes by rol_editorial (ambience up on landscape,
      down under dialogue). The machinery exists (audio_level_filter, used for
      A2 music) and could be reused for A1.
    - GFX bin with title placeholders; Lumetri .prfpset and export .epr presets
      (currently delivered as sidecars by premiere_sidecars.py).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

REPO_ROOT = Path(__file__).resolve().parent.parent
CHAPTER_TRANSITION_FRAMES = 30
MUSIC_CROSSFADE_FRAMES = 30
SHORTS_WIDTH = 1080
SHORTS_HEIGHT = 1920
MAX_CANDIDATES = 12

# Marker colors (RGB). Premiere may or may not honor <color> in FCP7 XML;
# the [TAG] prefix in the marker name is the reliable visual cue.
MARKER_COLORS = {
    "CHAPTER":   (0,   180, 255),  # cyan
    "TITLE":     (255, 215, 0),    # amber
    "TIMESTAMP": (255, 215, 0),
    "STATS":     (255, 215, 0),
    "QUOTE":     (50,  200, 80),   # green
    "TODO":      (230, 60,  50),   # red
    "BEAT":      (255, 120, 0),    # orange
    "AUDIO":     (230, 60,  50),   # red    — de-wind / verificar audio (sin mic)
    "LOOP":      (160, 80,  255),  # purple — open loop (plant/payoff)
    "SILENCE":   (120, 120, 120),  # gray   — silencio deliberado
    "THUMB":     (255, 120, 0),    # orange — frame candidato a miniatura
}


# ---------- ffprobe ----------

def ffprobe_video(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,r_frame_rate",
         "-show_entries", "format=duration", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    )
    data = json.loads(out.stdout)
    s = data["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return {
        "width": int(s["width"]), "height": int(s["height"]),
        "rate": Fraction(int(num), int(den)),
        "duration_s": float(data["format"]["duration"]),
    }


def ffprobe_audio_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


# ---------- helpers ----------

def rate_xml(rate: Fraction) -> tuple[int, str]:
    if rate.denominator == 1001:
        return (rate.numerator // 1000, "TRUE")
    if rate.denominator == 1:
        return (rate.numerator, "FALSE")
    return (round(float(rate)), "FALSE")


def pathurl_for(path: Path) -> str:
    s = str(path.resolve()).replace("\\", "/")
    encoded = quote(s, safe="/:")
    if not encoded.startswith("/"):
        encoded = "/" + encoded
    return "file://localhost" + encoded


def secs_to_frames(seconds: float, rate: Fraction) -> int:
    return round(seconds * float(rate))


def find_default_timeline(project_dir: Path) -> Path:
    work = project_dir / "work"
    skip = ("shorts", "short", "auto", "proposed", "draft")
    cs = [p for p in sorted(work.glob("timeline_v3*.json"))
          if not any(t in p.stem.lower() for t in skip)]
    if not cs:
        cs = sorted(work.glob("timeline_v3*.json"))
    if not cs:
        raise SystemExit(f"No timeline_v3*.json found in {work}")
    return cs[0]


def proxy_name(src_name: str) -> str:
    """GoPro raw GX*.MP4 -> proxy GL*.MP4 convention."""
    return src_name.replace("GX", "GL", 1) if src_name.startswith("GX") else src_name


def color_block(kind: str, indent: str) -> str:
    rgb = MARKER_COLORS.get(kind)
    if not rgb:
        return ""
    r, g, b = rgb
    return (
        f"\n{indent}<color>\n"
        f"{indent}  <alpha>0</alpha>\n"
        f"{indent}  <red>{r}</red>\n"
        f"{indent}  <green>{g}</green>\n"
        f"{indent}  <blue>{b}</blue>\n"
        f"{indent}</color>"
    )


def rate_inline(tb: int, ntsc: str, indent: str) -> str:
    return (
        f"<rate>\n"
        f"{indent}  <timebase>{tb}</timebase>\n"
        f"{indent}  <ntsc>{ntsc}</ntsc>\n"
        f"{indent}</rate>"
    )


# ---------- XML element builders ----------

def build_marker(kind: str, name: str, comment: str | None, in_frame: int) -> str:
    extra_c = f"\n              <comment>{escape(comment)}</comment>" if comment else ""
    extra_color = color_block(kind, "              ")
    return (
        "<marker>\n"
        f"              <name>{escape(name)}</name>{extra_c}\n"
        f"              <in>{in_frame}</in>\n"
        "              <out>-1</out>"
        f"{extra_color}\n"
        "            </marker>"
    )


def build_sequence_marker(kind: str, name: str, comment: str | None, in_frame: int) -> str:
    extra_c = f"\n      <comment>{escape(comment)}</comment>" if comment else ""
    extra_color = color_block(kind, "      ")
    return (
        "<marker>\n"
        f"      <name>{escape(name)}</name>{extra_c}\n"
        f"      <in>{in_frame}</in>\n"
        "      <out>-1</out>"
        f"{extra_color}\n"
        "    </marker>"
    )


def build_timeremap(speed: float) -> str:
    pct = round(speed * 100)
    return (
        "<timeremap>\n"
        "            <enabled>TRUE</enabled>\n"
        "            <sourcetrack></sourcetrack>\n"
        "            <variablespeed>0</variablespeed>\n"
        f"            <speed>{pct}</speed>\n"
        "            <reverse>FALSE</reverse>\n"
        "            <frameblending>TRUE</frameblending>\n"
        "          </timeremap>"
    )


def build_transition(start_f: int, end_f: int, seq_tb: int, seq_ntsc: str,
                     mediatype: str, name: str, effectid: str, category: str) -> str:
    return (
        "<transitionitem>\n"
        f"          {rate_inline(seq_tb, seq_ntsc, '          ')}\n"
        f"          <start>{start_f}</start>\n"
        f"          <end>{end_f}</end>\n"
        "          <alignment>center</alignment>\n"
        "          <effect>\n"
        f"            <name>{name}</name>\n"
        f"            <effectid>{effectid}</effectid>\n"
        f"            <effectcategory>{category}</effectcategory>\n"
        "            <effecttype>transition</effecttype>\n"
        f"            <mediatype>{mediatype}</mediatype>\n"
        "            <wipecode>0</wipecode>\n"
        "            <wipeaccuracy>100</wipeaccuracy>\n"
        "            <startratio>0</startratio>\n"
        "            <endratio>1</endratio>\n"
        "            <reverse>FALSE</reverse>\n"
        "          </effect>\n"
        "        </transitionitem>"
    )


def build_chapter_transition(start_f: int, end_f: int, seq_tb: int, seq_ntsc: str) -> str:
    return build_transition(start_f, end_f, seq_tb, seq_ntsc,
                            "video", "Cross Dissolve", "Cross Dissolve", "Dissolve")


def build_dip_to_black(start_f: int, end_f: int, seq_tb: int, seq_ntsc: str) -> str:
    """Cierre cinematográfico: fundido a negro en la cola del último clip."""
    return build_transition(start_f, end_f, seq_tb, seq_ntsc,
                            "video", "Dip to Black", "Dip to Black", "Dissolve")


def build_music_crossfade(start_f: int, end_f: int, seq_tb: int, seq_ntsc: str) -> str:
    return build_transition(start_f, end_f, seq_tb, seq_ntsc,
                            "audio", "Cross Fade", "Cross Fade", "Cross Fade")


def audio_level_filter(linear_value: float) -> str:
    return (
        "<filter>\n"
        "              <effect>\n"
        "                <name>Audio Levels</name>\n"
        "                <effectid>audiolevels</effectid>\n"
        "                <effectcategory>audiolevels</effectcategory>\n"
        "                <effecttype>audiolevels</effecttype>\n"
        "                <mediatype>audio</mediatype>\n"
        "                <pproBypass>false</pproBypass>\n"
        "                <parameter authoringApp=\"PremierePro\">\n"
        "                  <parameterid>level</parameterid>\n"
        "                  <name>Level</name>\n"
        "                  <valuemin>0</valuemin>\n"
        "                  <valuemax>3.98109</valuemax>\n"
        f"                  <value>{linear_value:.4f}</value>\n"
        "                </parameter>\n"
        "              </effect>\n"
        "            </filter>"
    )


# ---------- file / master clip blocks ----------

def build_file_block(file_id: str, name: str, pathurl: str, tb: int, ntsc: str,
                     total_frames: int, width: int | None, height: int | None,
                     has_video: bool, has_audio: bool) -> str:
    media = []
    if has_video and width and height:
        media.append(
            "<video>\n"
            "    <samplecharacteristics>\n"
            f"      <width>{width}</width>\n"
            f"      <height>{height}</height>\n"
            "    </samplecharacteristics>\n"
            "  </video>"
        )
    if has_audio:
        media.append(
            "<audio>\n"
            "    <samplecharacteristics>\n"
            "      <depth>16</depth>\n"
            "      <samplerate>48000</samplerate>\n"
            "    </samplecharacteristics>\n"
            "    <channelcount>2</channelcount>\n"
            "  </audio>"
        )
    return (
        f'<file id="{file_id}">\n'
        f"  <name>{escape(name)}</name>\n"
        f"  <pathurl>{pathurl}</pathurl>\n"
        f"  <rate>\n"
        f"    <timebase>{tb}</timebase>\n"
        f"    <ntsc>{ntsc}</ntsc>\n"
        f"  </rate>\n"
        f"  <duration>{total_frames}</duration>\n"
        f"  <media>\n  "
        + "\n  ".join(media)
        + "\n  </media>\n</file>"
    )


def indent_block(block: str, indent: str) -> str:
    return "\n".join(indent + line if line else line for line in block.split("\n"))


def build_master_clip_video(mid: str, src_name: str, file_block: str,
                            tb: int, ntsc: str, total_frames: int) -> str:
    fid = file_block.split('id="')[1].split('"', 1)[0]
    return (
        f'<clip id="{mid}" explodedTracks="true">\n'
        f"          <name>{escape(src_name)}</name>\n"
        f"          <duration>{total_frames}</duration>\n"
        f"          {rate_inline(tb, ntsc, '          ')}\n"
        f"          <in>-1</in>\n"
        f"          <out>-1</out>\n"
        f"          <masterclipid>{mid}</masterclipid>\n"
        f"          <ismasterclip>TRUE</ismasterclip>\n"
        f"          <media>\n"
        f"            <video>\n"
        f"              <track>\n"
        f'                <clipitem id="{mid}-v">\n'
        f"                  <masterclipid>{mid}</masterclipid>\n"
        f"                  <name>{escape(src_name)}</name>\n"
        f"                  <duration>{total_frames}</duration>\n"
        f"                  {rate_inline(tb, ntsc, '                  ')}\n"
        f"                  <in>0</in>\n"
        f"                  <out>{total_frames}</out>\n"
        f"                  {indent_block(file_block, '                  ').strip()}\n"
        f"                </clipitem>\n"
        f"              </track>\n"
        f"            </video>\n"
        f"            <audio>\n"
        f"              <track>\n"
        f'                <clipitem id="{mid}-a">\n'
        f"                  <masterclipid>{mid}</masterclipid>\n"
        f"                  <name>{escape(src_name)}</name>\n"
        f"                  <duration>{total_frames}</duration>\n"
        f"                  {rate_inline(tb, ntsc, '                  ')}\n"
        f"                  <in>0</in>\n"
        f"                  <out>{total_frames}</out>\n"
        f'                  <file id="{fid}"/>\n'
        f"                  <sourcetrack>\n"
        f"                    <mediatype>audio</mediatype>\n"
        f"                    <trackindex>1</trackindex>\n"
        f"                  </sourcetrack>\n"
        f"                </clipitem>\n"
        f"              </track>\n"
        f"            </audio>\n"
        f"          </media>\n"
        f"        </clip>"
    )


def build_master_clip_music(mid: str, src_name: str, file_block: str,
                            tb: int, ntsc: str, total_frames: int) -> str:
    return (
        f'<clip id="{mid}" explodedTracks="true">\n'
        f"          <name>{escape(src_name)}</name>\n"
        f"          <duration>{total_frames}</duration>\n"
        f"          {rate_inline(tb, ntsc, '          ')}\n"
        f"          <in>-1</in>\n"
        f"          <out>-1</out>\n"
        f"          <masterclipid>{mid}</masterclipid>\n"
        f"          <ismasterclip>TRUE</ismasterclip>\n"
        f"          <media>\n"
        f"            <audio>\n"
        f"              <track>\n"
        f'                <clipitem id="{mid}-a">\n'
        f"                  <masterclipid>{mid}</masterclipid>\n"
        f"                  <name>{escape(src_name)}</name>\n"
        f"                  <duration>{total_frames}</duration>\n"
        f"                  {rate_inline(tb, ntsc, '                  ')}\n"
        f"                  <in>0</in>\n"
        f"                  <out>{total_frames}</out>\n"
        f"                  {indent_block(file_block, '                  ').strip()}\n"
        f"                  <sourcetrack>\n"
        f"                    <mediatype>audio</mediatype>\n"
        f"                    <trackindex>1</trackindex>\n"
        f"                  </sourcetrack>\n"
        f"                </clipitem>\n"
        f"              </track>\n"
        f"            </audio>\n"
        f"          </media>\n"
        f"        </clip>"
    )


# ---------- markers per clip ----------

def make_markers_for_clip(clip: dict, in_src_frame: int, out_src_frame: int,
                          src_rate: Fraction) -> list[str]:
    items: list[str] = []
    note = (clip.get("note") or "").strip()
    src = clip.get("src", "")

    def add(kind: str, name: str, comment: str | None, at: int | None = None) -> None:
        f = in_src_frame if at is None else at
        f = max(in_src_frame, min(f, max(in_src_frame, out_src_frame - 1)))
        items.append(build_marker(kind, name, comment, f))

    if clip.get("chapter"):
        add("CHAPTER", f"[CHAPTER] {clip['chapter']}", f"Comienza nuevo acto · {src} · {note}".strip(" ·"))
    if clip.get("title"):
        add("TITLE", f"[TITLE] {clip['title']}", f"Overlay título · Bebas Neue · {src}")
    if clip.get("timestamp"):
        add("TIMESTAMP", f"[TIMESTAMP] {clip['timestamp']}", f"Overlay timestamp · {src}")
    if clip.get("stats"):
        add("STATS", f"[STATS] {clip['stats']}", f"Overlay stats · {src}")
    if clip.get("pull_quote"):
        qs_s = float(clip.get("quote_start", clip["in"]))
        qe_s = float(clip.get("quote_end", qs_s + 2))
        add("QUOTE", f"[QUOTE] {clip['pull_quote']}",
            f"Pull-quote {qe_s - qs_s:.1f}s · {src} · {note}".strip(" ·"),
            at=secs_to_frames(qs_s, src_rate))
    if clip.get("speed", 1.0) != 1.0:
        add("TODO", f"[TODO SPEED {clip['speed']}x]",
            f"Premiere aplicó timeremap {clip['speed']*100:.0f}%. Verificar curva · {src}")
    if clip.get("rotate180"):
        add("TODO", "[TODO ROTATE 180]", f"Rotación 180° vía Transform · {src}")
    if clip.get("mute_audio"):
        add("TODO", "[TODO MUTE AUDIO]", f"Audio nativo deshabilitado (enabled=FALSE) · {src}")
    # --- Markers semánticos de la crew de agentes (campos opcionales; ausentes = sin marker) ---
    if clip.get("dewind"):
        add("AUDIO", "[AUDIO] de-wind",
            f"Viento: Highpass 80-150Hz + Reduce Noise 3-5 + Reduce Rumble · {src}")
    if clip.get("verify_audio"):
        add("AUDIO", "[AUDIO] verificar de oído",
            f"Audio sin mic: confirmar la frase antes de hornear el título · {src}")
    if clip.get("open_loop"):
        ol = str(clip["open_loop"])
        add("LOOP", f"[LOOP {ol}]",
            f"Open loop ({ol}) · proteger este beat en el corte · {src} · {note}".strip(" ·"))
    if clip.get("silence"):
        add("SILENCE", "[SILENCIO]",
            f"Silencio deliberado 3-5s · ambiente puro, sin texto · {src}")
    if clip.get("thumb_frame"):
        add("THUMB", "[THUMB] frame miniatura",
            f"Candidato a frame de miniatura · {src}")
    return items


# ---------- optional inputs (candidates / shorts / beats) ----------

def load_candidates(project_dir: Path, used_srcs: set[str]) -> list[dict]:
    """Top unused b-roll clips by combined cinematic+story+adrenaline score."""
    work = project_dir / "work"
    raw_dir = project_dir / "raw"
    score_files = {
        "cinematic": work / "cinematic.json",
        "story": work / "story.json",
        "adrenaline": work / "adrenaline.json",
    }
    found = {k: v for k, v in score_files.items() if v.exists()}
    if not found:
        return []

    scores: dict[str, float] = {}
    for kind, p in found.items():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        rows = data if isinstance(data, list) else data.get("clips", [])
        for row in rows:
            src = row.get("src") or row.get("file") or row.get("name")
            sc = row.get("score") or row.get("value")
            if not src or sc is None:
                continue
            scores[src] = scores.get(src, 0.0) + float(sc)

    candidates = []
    for src, sc in sorted(scores.items(), key=lambda x: -x[1]):
        if src in used_srcs:
            continue
        if not (raw_dir / src).exists():
            continue
        candidates.append({"src": src, "score": sc})
        if len(candidates) >= MAX_CANDIDATES:
            break
    return candidates


def load_vertical_candidates(project_dir: Path) -> list[dict]:
    p = project_dir / "work" / "vertical_candidates.json"
    if not p.exists():
        return []
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
    rows = data if isinstance(data, list) else data.get("candidates", [])
    out = []
    for r in rows:
        src = r.get("src") or r.get("file")
        if not src:
            continue
        out.append({
            "src": src,
            "in": float(r.get("in", 0.0)),
            "out": float(r.get("out", r.get("duration_s", 0.0))),
            "note": r.get("note", ""),
        })
    return out


def load_beats(project_dir: Path) -> list[float]:
    work = project_dir / "work"
    for name in ("beats.json", "snap_beats.json", "music_beats.json"):
        p = work / name
        if not p.exists():
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if isinstance(data, list):
            return [float(x) for x in data if isinstance(x, (int, float))]
        if isinstance(data, dict):
            beats = data.get("beats") or data.get("times") or []
            return [float(b["time"]) if isinstance(b, dict) else float(b) for b in beats]
    return []


# ---------- main build ----------

def build_xml(project_dir: Path, timeline: dict, seq_fps: int,
              seq_width: int, seq_height: int, use_proxy: bool) -> str:
    raw_dir = project_dir / ("raw_proxy" if use_proxy else "raw")
    music_dir = REPO_ROOT / "music"

    # 1. probe video sources (with proxy filename mapping)
    unique_srcs: list[str] = []
    seen: set[str] = set()
    for clip in timeline["clips"]:
        s = clip["src"]
        if s not in seen:
            seen.add(s)
            unique_srcs.append(s)

    video_info: dict[str, dict] = {}
    for i, src in enumerate(unique_srcs, start=1):
        on_disk = proxy_name(src) if use_proxy else src
        path = raw_dir / on_disk
        if not path.exists():
            raise SystemExit(f"Missing source: {path}")
        info = ffprobe_video(path)
        info["file_id"] = f"file-{i}"
        info["masterclip_id"] = f"masterclip-{i}"
        info["path"] = path
        info["on_disk_name"] = on_disk
        video_info[src] = info

    # 2. probe music
    music_schedule = timeline.get("music_schedule", []) or []
    unique_music: list[str] = []
    sm: set[str] = set()
    for m in music_schedule:
        if m["track"] not in sm:
            sm.add(m["track"]); unique_music.append(m["track"])
    music_info: dict[str, dict] = {}
    for i, tn in enumerate(unique_music, start=1):
        p = music_dir / tn
        if not p.exists():
            print(f"[xml] WARN music missing: {p}", file=sys.stderr); continue
        music_info[tn] = {
            "file_id": f"music-file-{i}",
            "masterclip_id": f"masterclip-music-{i}",
            "path": p,
            "duration_s": ffprobe_audio_duration(p),
        }

    # 3. chapter assignment via `act`
    chapter_titles = [c["title"] for c in timeline.get("chapters", [])]
    last_idx = max(0, len(chapter_titles) - 1)

    def act_to_idx(act: str) -> int:
        if act == "intro": return 0
        if act in ("outro", "cierre"): return last_idx
        if act.startswith("ch") and act[2:].isdigit():
            return min(int(act[2:]), last_idx)
        return 0

    src_to_chapter_idx: dict[str, int] = {}
    src_to_act: dict[str, str] = {}
    for clip in timeline["clips"]:
        if clip["src"] in src_to_chapter_idx: continue
        act = clip.get("act", "intro")
        src_to_chapter_idx[clip["src"]] = act_to_idx(act)
        src_to_act[clip["src"]] = act

    chapter_to_srcs: dict[int, list[str]] = {}
    for s in unique_srcs:
        chapter_to_srcs.setdefault(src_to_chapter_idx[s], []).append(s)

    seq_rate = Fraction(seq_fps, 1)
    seq_tb, seq_ntsc = rate_xml(seq_rate)

    # 4. chapter + Music bins
    bins_xml: list[str] = []
    def bin_label(idx: int) -> str:
        t = chapter_titles[idx] if idx < len(chapter_titles) else f"chapter{idx}"
        return f"{idx:02d} {t}"

    for ch_idx in sorted(chapter_to_srcs):
        clips_xml = []
        for src in chapter_to_srcs[ch_idx]:
            info = video_info[src]
            tb, ntsc = rate_xml(info["rate"])
            total = secs_to_frames(info["duration_s"], info["rate"])
            fb = build_file_block(info["file_id"], info["on_disk_name"],
                                   pathurl_for(info["path"]),
                                   tb, ntsc, total, info["width"], info["height"],
                                   has_video=True, has_audio=True)
            clips_xml.append(build_master_clip_video(
                info["masterclip_id"], Path(info["on_disk_name"]).stem, fb, tb, ntsc, total))
        body = "\n          ".join(clips_xml)
        bins_xml.append(
            f"<bin>\n        <name>{escape(bin_label(ch_idx))}</name>\n"
            f"        <children>\n          {body}\n        </children>\n      </bin>"
        )

    if music_info:
        mclips = []
        for tn, info in music_info.items():
            total = secs_to_frames(info["duration_s"], seq_rate)
            fb = build_file_block(info["file_id"], tn, pathurl_for(info["path"]),
                                   seq_tb, seq_ntsc, total, None, None,
                                   has_video=False, has_audio=True)
            mclips.append(build_master_clip_music(
                info["masterclip_id"], Path(tn).stem, fb, seq_tb, seq_ntsc, total))
        body = "\n          ".join(mclips)
        bins_xml.append(
            "<bin>\n        <name>Music</name>\n        <children>\n          "
            + body + "\n        </children>\n      </bin>"
        )

    # 4b. Candidates bin (skipped if no score files)
    used_srcs = set(unique_srcs)
    candidates = load_candidates(project_dir, used_srcs)
    next_master_idx = len(video_info) + 1
    cand_info: dict[str, dict] = {}
    if candidates:
        cclips = []
        for cand in candidates:
            src = cand["src"]
            on_disk = proxy_name(src) if use_proxy else src
            path = (project_dir / ("raw_proxy" if use_proxy else "raw")) / on_disk
            if not path.exists():
                continue
            info = ffprobe_video(path)
            info["file_id"] = f"file-cand-{next_master_idx}"
            info["masterclip_id"] = f"masterclip-cand-{next_master_idx}"
            info["path"] = path
            info["on_disk_name"] = on_disk
            info["score"] = cand["score"]
            cand_info[src] = info
            next_master_idx += 1
            tb, ntsc = rate_xml(info["rate"])
            total = secs_to_frames(info["duration_s"], info["rate"])
            fb = build_file_block(info["file_id"], on_disk, pathurl_for(path),
                                   tb, ntsc, total, info["width"], info["height"],
                                   has_video=True, has_audio=True)
            cclips.append(build_master_clip_video(
                info["masterclip_id"], f"{Path(on_disk).stem} (score {cand['score']:.1f})",
                fb, tb, ntsc, total))
        if cclips:
            body = "\n          ".join(cclips)
            bins_xml.append(
                "<bin>\n        <name>Candidates (unused b-roll)</name>\n"
                f"        <children>\n          {body}\n        </children>\n      </bin>"
            )
        print(f"[xml] candidates: {len(cand_info)} unused high-score clips")
    else:
        print("[xml] candidates: no score files (cinematic/story/adrenaline) — skipped")

    # 5. main V1 + A1 spine
    video_clipitems: list[str] = []
    audio_clipitems: list[str] = []
    cumulative_s = 0.0
    chapter_boundary_seq_frames: list[int] = []

    for idx, clip in enumerate(timeline["clips"], start=1):
        src = clip["src"]
        info = video_info[src]
        src_rate: Fraction = info["rate"]
        tb, ntsc = rate_xml(src_rate)
        src_total = secs_to_frames(info["duration_s"], src_rate)

        in_s = float(clip["in"]); out_s = float(clip["out"])
        seg_s = max(1 / seq_fps, out_s - in_s)
        speed = float(clip.get("speed", 1.0))
        tl_dur_s = seg_s / speed

        in_f = secs_to_frames(in_s, src_rate)
        out_f = secs_to_frames(in_s + seg_s, src_rate)
        sst = secs_to_frames(cumulative_s, seq_rate)
        sen = secs_to_frames(cumulative_s + tl_dur_s, seq_rate)

        if clip.get("chapter") and idx > 1:
            chapter_boundary_seq_frames.append(sst)

        v_id, a_id = f"clipitem-v-{idx}", f"clipitem-a-{idx}"
        act = src_to_act.get(src, clip.get("act", ""))
        name_raw = clip.get("note") or Path(info["on_disk_name"]).stem
        name = f"[{act}] {name_raw}" if act else name_raw
        name_esc = escape(name)

        file_ref = f'<file id="{info["file_id"]}"/>'
        link = (
            "<link>\n"
            f"              <linkclipref>{v_id}</linkclipref>\n"
            "              <mediatype>video</mediatype>\n"
            "              <trackindex>1</trackindex>\n"
            f"              <clipindex>{idx}</clipindex>\n"
            "            </link>\n"
            "            <link>\n"
            f"              <linkclipref>{a_id}</linkclipref>\n"
            "              <mediatype>audio</mediatype>\n"
            "              <trackindex>1</trackindex>\n"
            f"              <clipindex>{idx}</clipindex>\n"
            "              <groupindex>1</groupindex>\n"
            "            </link>"
        )

        markers = make_markers_for_clip(clip, in_f, out_f, src_rate)
        markers_block = ("\n            " + "\n            ".join(markers)) if markers else ""
        timeremap_block = ("\n            " + build_timeremap(speed)) if speed != 1.0 else ""

        video_clipitems.append(
            f'<clipitem id="{v_id}">\n'
            f"            <masterclipid>{info['masterclip_id']}</masterclipid>\n"
            f"            <name>{name_esc}</name>\n"
            "            <enabled>TRUE</enabled>\n"
            f"            <duration>{src_total}</duration>\n"
            f"            <rate>\n              <timebase>{tb}</timebase>\n              <ntsc>{ntsc}</ntsc>\n            </rate>\n"
            f"            <start>{sst}</start>\n            <end>{sen}</end>\n"
            f"            <in>{in_f}</in>\n            <out>{out_f}</out>\n"
            f"            {file_ref}\n            {link}"
            f"{timeremap_block}{markers_block}\n"
            "          </clipitem>"
        )

        audio_enabled = "FALSE" if clip.get("mute_audio") else "TRUE"
        audio_clipitems.append(
            f'<clipitem id="{a_id}">\n'
            f"            <masterclipid>{info['masterclip_id']}</masterclipid>\n"
            f"            <name>{name_esc}</name>\n"
            f"            <enabled>{audio_enabled}</enabled>\n"
            f"            <duration>{src_total}</duration>\n"
            f"            <rate>\n              <timebase>{tb}</timebase>\n              <ntsc>{ntsc}</ntsc>\n            </rate>\n"
            f"            <start>{sst}</start>\n            <end>{sen}</end>\n"
            f"            <in>{in_f}</in>\n            <out>{out_f}</out>\n"
            f"            {file_ref}\n"
            "            <sourcetrack>\n              <mediatype>audio</mediatype>\n              <trackindex>1</trackindex>\n            </sourcetrack>\n"
            f"            {link}\n          </clipitem>"
        )

        cumulative_s += tl_dur_s

    seq_total_frames = secs_to_frames(cumulative_s, seq_rate)

    # 6. chapter dissolves on V1
    half = CHAPTER_TRANSITION_FRAMES // 2
    transitions_xml = []
    for b in chapter_boundary_seq_frames:
        ts, te = max(0, b - half), min(seq_total_frames, b + half)
        if te - ts >= 2:
            transitions_xml.append(build_chapter_transition(ts, te, seq_tb, seq_ntsc))
    # finale: dip-to-black en la cola del último clip (cierre cinematográfico)
    if seq_total_frames > CHAPTER_TRANSITION_FRAMES + 2:
        transitions_xml.append(build_dip_to_black(
            seq_total_frames - CHAPTER_TRANSITION_FRAMES, seq_total_frames, seq_tb, seq_ntsc))

    # 7. A2 music + audio crossfades
    music_clipitems: list[str] = []
    music_boundaries: list[int] = []  # for crossfades
    last_end_f = None
    for m_idx, e in enumerate(music_schedule, start=1):
        info = music_info.get(e["track"])
        if not info: continue
        start_s, end_s = float(e["start"]), float(e["end"])
        slice_s = max(1 / seq_fps, end_s - start_s)
        use_s = min(slice_s, info["duration_s"])
        total = secs_to_frames(info["duration_s"], seq_rate)
        in_f, out_f = 0, secs_to_frames(use_s, seq_rate)
        start_f = secs_to_frames(start_s, seq_rate)
        end_f = start_f + (out_f - in_f)

        if last_end_f is not None and abs(start_f - last_end_f) <= 2:
            music_boundaries.append(start_f)
        last_end_f = end_f

        m_id = f"clipitem-music-{m_idx}"
        vol = float(e.get("volume", 1.0))
        filter_block = "\n            " + audio_level_filter(vol)

        music_clipitems.append(
            f'<clipitem id="{m_id}">\n'
            f"            <masterclipid>{info['masterclip_id']}</masterclipid>\n"
            f"            <name>{escape(Path(e['track']).stem)}</name>\n"
            "            <enabled>TRUE</enabled>\n"
            f"            <duration>{total}</duration>\n"
            f"            <rate>\n              <timebase>{seq_tb}</timebase>\n              <ntsc>{seq_ntsc}</ntsc>\n            </rate>\n"
            f"            <start>{start_f}</start>\n            <end>{end_f}</end>\n"
            f"            <in>{in_f}</in>\n            <out>{out_f}</out>\n"
            f'            <file id="{info["file_id"]}"/>\n'
            "            <sourcetrack>\n              <mediatype>audio</mediatype>\n              <trackindex>1</trackindex>\n            </sourcetrack>"
            f"{filter_block}\n          </clipitem>"
        )

    music_xfades = []
    mhalf = MUSIC_CROSSFADE_FRAMES // 2
    for b in music_boundaries:
        ts, te = max(0, b - mhalf), b + mhalf
        music_xfades.append(build_music_crossfade(ts, te, seq_tb, seq_ntsc))

    # 8. sequence-level chapter markers + beat markers
    seq_markers: list[str] = []
    for ci, ch in enumerate(timeline.get("chapters", [])):
        seq_markers.append(build_sequence_marker(
            "CHAPTER", f"[CH{ci:02d}] {ch['title']}",
            f"Acto {ci+1} · {ch['end']-ch['start']:.0f}s · {ch['start']:.0f}s → {ch['end']:.0f}s",
            secs_to_frames(float(ch["start"]), seq_rate),
        ))

    beats = load_beats(project_dir)
    if beats:
        print(f"[xml] beats: {len(beats)} markers")
        for bi, t_s in enumerate(beats):
            if t_s > cumulative_s: break
            seq_markers.append(build_sequence_marker(
                "BEAT", f"[BEAT {bi+1}]", None, secs_to_frames(float(t_s), seq_rate)))
    else:
        print("[xml] beats: no beats file (beats.json/snap_beats.json) — skipped")

    # 8b. columna vertebral narrativa a nivel secuencia (markers de guía en la regla)
    cum_s = 0.0
    last_hook_end = None
    for clip in timeline["clips"]:
        seg = max(1 / seq_fps, float(clip["out"]) - float(clip["in"]))
        dur = seg / float(clip.get("speed", 1.0))
        start_f = secs_to_frames(cum_s, seq_rate)
        role = clip.get("act") or clip.get("rol_editorial") or ""
        if role == "hook":
            last_hook_end = cum_s + dur
        if clip.get("open_loop"):
            seq_markers.append(build_sequence_marker(
                "LOOP", f"[LOOP {clip['open_loop']}]",
                f"Open loop ({clip['open_loop']}) · proteger este beat · {clip.get('src','')}", start_f))
        if clip.get("silence"):
            seq_markers.append(build_sequence_marker(
                "SILENCE", "[SILENCIO]", f"Silencio deliberado 3-5s · {clip.get('src','')}", start_f))
        if role == "climax":
            seq_markers.append(build_sequence_marker(
                "TODO", "[CLIMAX]", f"Punto más alto del video · {clip.get('src','')}", start_f))
        cum_s += dur
    if last_hook_end is not None:
        seq_markers.append(build_sequence_marker(
            "TODO", "[FIN COLD OPEN]", "Acá termina el cold open / arranca el cuerpo",
            secs_to_frames(last_hook_end, seq_rate)))

    # 9. assemble main sequence
    video_items_full = list(video_clipitems) + transitions_xml
    video_block = "\n          ".join(video_items_full)
    audio_a1_block = "\n          ".join(audio_clipitems)
    audio_a2_items = list(music_clipitems) + music_xfades
    audio_a2_block = "\n          ".join(audio_a2_items)

    audio_a2_xml = (
        "        <track>\n          <enabled>TRUE</enabled>\n          <locked>FALSE</locked>\n"
        f"          {audio_a2_block}\n        </track>\n"
    ) if audio_a2_block else ""

    seq_markers_block = "\n    ".join(seq_markers)
    title = escape(timeline.get("title") or project_dir.name)

    main_sequence = (
        '<sequence id="sequence-1">\n'
        f"        <name>{title}</name>\n"
        f"        <duration>{seq_total_frames}</duration>\n"
        f"        <rate>\n          <timebase>{seq_tb}</timebase>\n          <ntsc>{seq_ntsc}</ntsc>\n        </rate>\n"
        "        <timecode>\n"
        f"          <rate>\n            <timebase>{seq_tb}</timebase>\n            <ntsc>{seq_ntsc}</ntsc>\n          </rate>\n"
        "          <string>00:00:00:00</string>\n          <frame>0</frame>\n          <displayformat>NDF</displayformat>\n"
        "        </timecode>\n"
        "        <media>\n          <video>\n            <format>\n              <samplecharacteristics>\n"
        f"                <rate>\n                  <timebase>{seq_tb}</timebase>\n                  <ntsc>{seq_ntsc}</ntsc>\n                </rate>\n"
        f"                <width>{seq_width}</width>\n                <height>{seq_height}</height>\n"
        "                <pixelaspectratio>square</pixelaspectratio>\n                <fielddominance>none</fielddominance>\n"
        "              </samplecharacteristics>\n            </format>\n"
        "            <track>\n              <enabled>TRUE</enabled>\n              <locked>FALSE</locked>\n"
        f"              {video_block}\n            </track>\n          </video>\n"
        "          <audio>\n            <format>\n              <samplecharacteristics>\n"
        "                <depth>16</depth>\n                <samplerate>48000</samplerate>\n"
        "              </samplecharacteristics>\n            </format>\n"
        "            <track>\n              <enabled>TRUE</enabled>\n              <locked>FALSE</locked>\n"
        f"              {audio_a1_block}\n            </track>\n{audio_a2_xml}"
        "          </audio>\n        </media>\n"
        f"        {seq_markers_block}\n      </sequence>"
    )

    # 10. optional Shorts sequence
    shorts_sequence_xml = ""
    vcands = load_vertical_candidates(project_dir)
    if vcands:
        s_items_v: list[str] = []
        s_items_a: list[str] = []
        cum = 0.0
        for si, sc in enumerate(vcands, start=1):
            src = sc["src"]
            info = video_info.get(src) or cand_info.get(src)
            if not info:
                print(f"[xml] WARN shorts candidate not in main/candidates: {src}", file=sys.stderr)
                continue
            src_rate = info["rate"]
            tb, ntsc = rate_xml(src_rate)
            src_total = secs_to_frames(info["duration_s"], src_rate)
            in_f = secs_to_frames(sc["in"], src_rate)
            out_f = secs_to_frames(sc["out"], src_rate)
            dur_s = sc["out"] - sc["in"]
            sst = secs_to_frames(cum, seq_rate)
            sen = secs_to_frames(cum + dur_s, seq_rate)
            v_id, a_id = f"shorts-v-{si}", f"shorts-a-{si}"
            link = (
                "<link>\n"
                f"              <linkclipref>{v_id}</linkclipref>\n              <mediatype>video</mediatype>\n              <trackindex>1</trackindex>\n              <clipindex>{si}</clipindex>\n"
                "            </link>\n            <link>\n"
                f"              <linkclipref>{a_id}</linkclipref>\n              <mediatype>audio</mediatype>\n              <trackindex>1</trackindex>\n              <clipindex>{si}</clipindex>\n              <groupindex>1</groupindex>\n"
                "            </link>"
            )
            name = escape(f"[shorts] {sc.get('note') or Path(info['on_disk_name']).stem}")
            s_items_v.append(
                f'<clipitem id="{v_id}">\n'
                f"            <masterclipid>{info['masterclip_id']}</masterclipid>\n"
                f"            <name>{name}</name>\n            <enabled>TRUE</enabled>\n"
                f"            <duration>{src_total}</duration>\n"
                f"            <rate>\n              <timebase>{tb}</timebase>\n              <ntsc>{ntsc}</ntsc>\n            </rate>\n"
                f"            <start>{sst}</start>\n            <end>{sen}</end>\n"
                f"            <in>{in_f}</in>\n            <out>{out_f}</out>\n"
                f'            <file id="{info["file_id"]}"/>\n            {link}\n          </clipitem>'
            )
            s_items_a.append(
                f'<clipitem id="{a_id}">\n'
                f"            <masterclipid>{info['masterclip_id']}</masterclipid>\n"
                f"            <name>{name}</name>\n            <enabled>TRUE</enabled>\n"
                f"            <duration>{src_total}</duration>\n"
                f"            <rate>\n              <timebase>{tb}</timebase>\n              <ntsc>{ntsc}</ntsc>\n            </rate>\n"
                f"            <start>{sst}</start>\n            <end>{sen}</end>\n"
                f"            <in>{in_f}</in>\n            <out>{out_f}</out>\n"
                f'            <file id="{info["file_id"]}"/>\n'
                "            <sourcetrack>\n              <mediatype>audio</mediatype>\n              <trackindex>1</trackindex>\n            </sourcetrack>\n"
                f"            {link}\n          </clipitem>"
            )
            cum += dur_s

        if s_items_v:
            sv_block = "\n          ".join(s_items_v)
            sa_block = "\n          ".join(s_items_a)
            sh_total = secs_to_frames(cum, seq_rate)
            shorts_sequence_xml = (
                '\n      <sequence id="sequence-shorts">\n'
                f"        <name>{escape(project_dir.name)} — Shorts</name>\n"
                f"        <duration>{sh_total}</duration>\n"
                f"        <rate>\n          <timebase>{seq_tb}</timebase>\n          <ntsc>{seq_ntsc}</ntsc>\n        </rate>\n"
                "        <timecode>\n"
                f"          <rate>\n            <timebase>{seq_tb}</timebase>\n            <ntsc>{seq_ntsc}</ntsc>\n          </rate>\n"
                "          <string>00:00:00:00</string>\n          <frame>0</frame>\n          <displayformat>NDF</displayformat>\n"
                "        </timecode>\n"
                "        <media>\n          <video>\n            <format>\n              <samplecharacteristics>\n"
                f"                <rate>\n                  <timebase>{seq_tb}</timebase>\n                  <ntsc>{seq_ntsc}</ntsc>\n                </rate>\n"
                f"                <width>{SHORTS_WIDTH}</width>\n                <height>{SHORTS_HEIGHT}</height>\n"
                "                <pixelaspectratio>square</pixelaspectratio>\n                <fielddominance>none</fielddominance>\n"
                "              </samplecharacteristics>\n            </format>\n"
                "            <track>\n              <enabled>TRUE</enabled>\n              <locked>FALSE</locked>\n"
                f"              {sv_block}\n            </track>\n          </video>\n"
                "          <audio>\n            <format>\n              <samplecharacteristics>\n"
                "                <depth>16</depth>\n                <samplerate>48000</samplerate>\n"
                "              </samplecharacteristics>\n            </format>\n"
                "            <track>\n              <enabled>TRUE</enabled>\n              <locked>FALSE</locked>\n"
                f"              {sa_block}\n            </track>\n          </audio>\n        </media>\n      </sequence>"
            )
            print(f"[xml] shorts: sequence with {len(s_items_v)} candidates")
    else:
        print("[xml] shorts: no vertical_candidates.json — skipped")

    bins_block = "\n      ".join(bins_xml)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="5">\n'
        f"  <project>\n    <name>{escape(project_dir.name)}</name>\n    <children>\n      {bins_block}\n      {main_sequence}{shorts_sequence_xml}\n    </children>\n  </project>\n</xmeml>\n"
    )
    return xml


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project_dir", type=Path)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--proxy", action="store_true", help="Use raw_proxy/GL*.MP4 paths")
    ap.add_argument("--timeline", type=Path)
    ap.add_argument("-o", "--output", type=Path)
    args = ap.parse_args()

    project_dir = args.project_dir.resolve()
    if not project_dir.is_dir():
        print(f"Not a directory: {project_dir}", file=sys.stderr); return 2

    timeline_path = args.timeline if args.timeline else find_default_timeline(project_dir)
    if not timeline_path.is_absolute():
        timeline_path = (project_dir / timeline_path).resolve()
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))

    print(f"[xml] project : {project_dir.name}{' (PROXY)' if args.proxy else ''}")
    print(f"[xml] timeline: {timeline_path.relative_to(project_dir)}")
    print(f"[xml] clips   : {len(timeline['clips'])}, chapters: {len(timeline.get('chapters', []))}, music: {len(timeline.get('music_schedule', []))}")
    print(f"[xml] sequence: {args.width}x{args.height} @ {args.fps}p")

    xml = build_xml(project_dir, timeline, args.fps, args.width, args.height, args.proxy)

    out_dir = project_dir / "output"
    out_dir.mkdir(exist_ok=True)
    suffix = "_premiere_proxy.xml" if args.proxy else "_premiere.xml"
    out_path = args.output or (out_dir / f"{project_dir.name}{suffix}")
    out_path.write_text(xml, encoding="utf-8")
    print(f"[xml] wrote   : {out_path} ({len(xml)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
