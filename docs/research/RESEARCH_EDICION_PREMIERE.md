# Investigación cruda — Edición de moto-vlog en Premiere Pro (destilación técnica)

> **Qué es esto.** La destilación **íntegra** de las dos guías de edición del repo
> (`docs/premier/GUIA_EDICION_PREMIERE.md` + `_ampliada.md`), extraída para construir los prompts
> de los agentes. Se preserva verbatim para no perder ningún número/setting. Marcas de confianza de
> la fuente: `✓` = verificado contra Adobe/frame.io/chequeo adversarial; `~` = best practice
> establecida. Contexto del canal: @yecoCR, GoPro, sin micrófono externo, narrador a cámara,
> moto-aventura/camping/hiking/mecánica.

---

## Storytelling / Narrative Structure

**Core mindset rules (decision priors):**
- Video is decided in the **paper edit**, not the timeline. Write the story in text first (`work/paper_edit.md`). If you can't summarize the video in one sentence, you don't have the story yet.
- **Less is more**: 1–2 h of raw → 10–25 min final. If a shot adds no new info or emotion, cut it.
- **Sound matters more than image** — bad audio loses viewers even with pretty footage.
- Edit **for one person**, not "the audience."
- Order by **story, not chronology**. Breaking chronology is allowed in the cold-open and the final callback.

**3-act structure (✓ applies to non-fiction/documentary):**
| Act | % | Function |
|---|---|---|
| I — Setup | 10–15% | Establish world, character, the **mission** |
| II — Confrontation | 70% | Escalating obstacles ("we didn't know what awaited") |
| III — Resolution | 15% | Payoff + **callback** to the setup |

**7-block master structure (the "ampliada" expansion — use for long-form):**
| Block | Duration | Function |
|---|---|---|
| Hook | 5–20 s | Promise conflict/reward |
| Setup | 20–60 s | Minimal context (route, weather, distance, objective) |
| First progress | 1–3 min | Show progress + credibility |
| Complication | 1–4 min | Raise tension |
| Resolution/turn | 1–3 min | Partial or full reward |
| Reflection | 20–60 s | Human meaning / lesson |
| Exit | 10–30 s | Close + seed next story ("tomorrow we…") |

**Frameworks & devices:** thesis/through-line (one idea spanning the whole video); **open loops** (plant a question early, pay it off late: "will the fuel last?", "will we cross the bridge?"); **promise–progression–payoff** beats "intro + content + outro"; **YouTube appeal → engagement → satisfaction funnel**; **micro-promises** every **15–40 s** (change of objective/environment/information/energy/visual reward/distinctive sound/reflection/mini-cliffhanger; if **45–60 s** pass with nothing new → condense — sustained *perceived* progress, not frantic cuts).

**4-pass edit workflow:** Assembly cut (story exists) → Story cut (grammar: reorder, advance the failure, swap long explanation for clean VO) → Retention cut (move top moments earlier, trim dips) → Polish cut (color/graphics/beauty). Don't beautify too early.

**Per-clip story-cut questions:** Does this clip *open* a question or *answer* one? Does it add info, emotion, or atmosphere? Better live, as VO, or as short text? Do I need the whole thing or just the start + consequence?

**Script/paper-edit templates (write to grab edit-ready A-roll):**
- Hook: "Today I tried [objective], but [risk/problem]. If it goes wrong, [consequence]. If it goes right, [payoff]."
- Setup: "I'm at [place], it's [time/condition], I have [distance/time/resources] left, the plan is [action]."
- Transition: "Up to here all was fine, but…"
- Coverage VO: "I didn't film all of it live, so let me quickly explain what happened here…"
- Close: "What mattered today wasn't [surface], but [lesson/criterion/error corrected]."

---

## Hook / Retention Tactics (numbers)

- Viewers decide in the **first seconds** ✓. Almost all weight is on the opening.
- **Target: 70%+ retention at 0:30** ✓ (check in YouTube Studio).
- Intro treated as a ~30 s segment; best intros keep **≥50% of audience** at that point.
- If you **lose >40% in the intro → the intro is broken**, restructure to deliver value/promise before backstory ✓.
- **Cold-open / highlight reel (8–15 s):** 4–7 fast cuts of the strongest moments (bridge, mud, river crossing, a fall) **before** the story starts. Start with **your face talking + the title on screen** (face in first 5 s helps). Hard cuts only (no transitions) for energy. After the reel: the **promise**.
- **% average viewed: 50%+ = strong** ✓ — the editing KPI.
- **⚠️ Debunked myths (do NOT follow):** "cut every 15–25 s / 20–30 s"; "pattern-interrupt at sec 25–35"; invented stats ("avg retention 23.7%", "45% at 30s"). **Edit by energy and information, not by the clock.**
- No long "welcome to my channel, subscribe" intros before content — kills retention.

---

## Shot / Camera / Coverage

- **A-roll** = your face/voice to camera (the skeleton; carries context, intent, emotion). **B-roll** = landscape, route, detail, mechanics, hands (the flesh). **B-roll is a dramatic/emotional resource** ✓, not filler — covers A-roll cuts (J/L), illustrates what you say, lets the video breathe.
- **Ratio for a trek: ~40% A-roll / 60% B-roll** (landscape is the protagonist).
- **Golden rule of filming**: for every moment shoot **A-roll (you tell it) + B-roll (you show it) + detail**.
- A-roll/B-roll/VO division: **A-roll for intention, B-roll for experience, VO for continuity**.
- "Show what you say": you say "the river was swollen" → cut to B-roll of the river.

**Shot lists by niche:**
- **Moto/route:** POV handlebar (continuous), group ahead/behind, departure/arrival, bike detail (instruments, wheel, chain, fuel), your face before/after a rough stretch, the path before/after an obstacle, problem shots (puncture, vibration, check-engine, fatigue), result shot (view, arrival, repair working).
- **Camping:** tent setup (time-lapse), campfire, food, sunrise/sunset (premium long landscape), detail (hands, coffee), wide environment. Useful sound: zippers, tarp, stove, steps, breathing, wind.
- **Hiking:** trail ahead, feet walking, the **reveal of the view (climax)**, fauna/flora, tired/happy face at the summit, breathing.
- **Mechanics:** the symptom (failed start, strange sound, leak, smoke), hands working/diagnosis (macro detail: screws, connectors, dirt, crack), tools, before/after, to-camera explanation of what/why, final test (key turn, idle, short run).

---

## Premiere Pro Workflow

**Project organization — bin structures (two variants in sources):**
```
# Guía base                          # Ampliada (numbered, reusable template)
00_RAW            04_AUDIO           00_ADMIN              07_MUSIC
01_SELECTS        05_GFX            01_FOOTAGE_A_ROLL     08_SFX
02_AROLL          06_SEQUENCES      02_FOOTAGE_B_ROLL_MOTO 09_GRAPHICS_LOGOS_MAPS
03_BROLL          07_EXPORTS        03_FOOTAGE_B_ROLL_CAMP_HIKE 10_SEQUENCES_SELECTS
                                     04_FOOTAGE_MECHANIC   11_SEQUENCES_MASTER
                                     05_AUDIO_VO           12_EXPORTS
                                     06_AUDIO_AMBIENCE     13_THUMBNAILS
```
- New Bin: right-click Project panel → New Bin, or **Ctrl+/** (Win) / **Cmd+/** (Mac).
- **Sequence settings (GoPro 1080p):** **1920×1080, 29.97 fps** (or 23.976 if shooting cine — respect the raw fps). Preset *Digital SLR > 1080p > DSLR 1080p30*, or custom (Editing Mode Custom, Frame Size 1920×1080, Pixel Aspect Square, No Fields, **Audio Sample Rate 48000 Hz**). Or **New Sequence From Clip**.
- **Naming:** `viaje_v01`, `viaje_v02`… Never overwrite an approved version — duplicate the sequence in the bin. Duplicate base into **SELECTS** and **MASTER**.
- Use **Icon View** in Project panel for hover-scrub previewing.

**Proxies:**
- Project panel → select clips → right-click → **Proxy > Create Proxies**. Format **H.264 Low / 540p** (or GoPro native **.LRV**).
- Resolution rule: 4K + laptop/many effects → **1080p proxy**; tight rig / huge trip → **720p proxy**.
- Toggle with **Toggle Proxies** button (monitor gear `+` → Button Editor). Edit with proxy, **disable before checking sharpness/fine color/export**; exports use full-res automatically.

**Timeline mechanics:** A-roll on **V1** (narration sets the rhythm); B-roll on **V2** above, covering cuts and "ums." Cut shots **when they stop contributing** info/energy — not at X seconds. Vary shot length by energy (action = short cuts; contemplation/landscape = long breathing shots). Build a **radio edit / assembly** of A-roll + voice first, then cover with B-roll.

**J-cuts & L-cuts (#1 fluidity trick):**
- **J-cut** = audio of the next clip enters *before* its video (hear the river before seeing it).
- **L-cut** = audio of current clip continues *after* its video cuts (your voice continues over B-roll).
- How: unlink audio/video (**Ctrl+L** toggle Link, or **Alt**+drag to move audio only); drag the audio edge to lead/lag.

**Markers:** **M** add; **Shift+M** next marker. Tag hook, scene start, obstacle, resolution, reaction, "b-roll here," "verify audio," VO pending, top moment.

**Multicam / color matching across cameras** (GoPro + phone + helmet + drone): **Comparison View** + **Color Match** (pick reference frame, select clip to match, Premiere applies editable match via Color Wheels; **Face Detection** prioritizes faces). Match consistency *before* chasing a look.

**Effects ordering (critical):** **Warp Stabilizer BEFORE Lumetri** ✓. **Lens Distortion (de-fisheye) BEFORE Warp Stabilizer.** Best: stabilize in-camera (GoPro HyperSmooth).
- **Warp Stabilizer** default = Smooth Motion + Subspace Warp. If edges warp/keystone/jello → switch method to *Position, Scale, Rotation* or *Position*, lower Smoothness. Moto/fast POV: very low smoothness or skip; hiking handheld: low–medium.

**Workspaces (shortcuts):** Audio **Alt+Shift+3**, Captions/Graphics **Alt+Shift+4**, Color **Alt+Shift+5**, Editing **Alt+Shift+6**, Effects **Alt+Shift+7**.

**Key shortcuts:** `Space` play/pause · `J/K/L` shuttle · `I`/`O` in/out · `,` insert · `.` overwrite · **Ctrl+K** razor at playhead · **Ctrl+Shift+K** cut all tracks · `Q`/`W` ripple trim to playhead · **Alt+Backspace** (Win)/**Opt+Delete** (Mac) ripple delete · **Ctrl+L** link/unlink · **Alt**+drag = move audio or video only · **Ctrl+D** default video transition · **Ctrl+Shift+D** default audio transition · `M` marker · **Ctrl+M** export · **Ctrl+S** save · `\` view full clip · `+`/`-` zoom timeline.

**Panels (what/when):** Lumetri Color (color, at the end) · Lumetri Scopes (measure while grading) · Essential Sound (clean voice, ducking, ambience, loudness) · Essential Graphics (titles, lower-thirds, pull-quotes) · Effect Controls (keyframes) · Effects Panel · Audio Track Mixer · Adjustment Layer · Markers · Proxies.

---

## Transitions

- **~90% of cuts = hard cuts** (professional default).
- **Cross Dissolve** (`Effects > Video Transitions > Dissolve`, **Ctrl+D**): only for **time passes / chapter changes**. Length **15–30 frames**.
- **Dip to Black**: chapter close or finale.
- **Audio crossfades**: Constant Gain, Constant Power, **Exponential Fade** (more gradual) — for smoothing ambience/music changes.
- **AVOID**: zooms/whip/glitch/spin pack transitions (scream amateur). Occasional whoosh in the cold-open is OK; not in the body.
- Hierarchy: Hard cut → J/L cuts → audio crossfade → dissolve (time/intimacy/relief only) → avoid flashy wipes.

---

## Color

**Lumetri Color = 6 sections** ✓, in order: **Basic Correction → Creative → Curves → Color Wheels (& Match) → HSL Secondary → Vignette**. Rule: **correct first, stylize after.**

**Step 0 — GoPro Protune "Flat" ✓:** footage is flat/desaturated (range for grading). **NOT true log**, so Premiere's **"Auto Detect Log" may NOT detect it** — handle manually.

**Step 1 — Primary (Basic Correction):**
- **Input LUT**: load a Flat→Rec709 conversion LUT via Browse (technical = Basic > Input LUT; aesthetic = Creative > Look).
- **White Balance**: Temperature + Tint; neutralize with WB eyedropper on something grey.
- **Tone**: Exposure, Contrast, Highlights/Shadows, Whites/Blacks. Push **whites to ~100 IRE without clip, blacks to ~0–5 without crushing** (watch Waveform).
- **Saturation**: base ~100–110.

**Step 2 — Creative (look):**
- **Look** = aesthetic LUT (channel's orange & teal).
- **⚠️ THE 65% LUT DECISION:** lower the LUT **Intensity** if too orange/teal. Channel default = **65%** (repo generates a reduced `.cube` via `blend_lut.py`; in Premiere set the Look **Intensity slider to 65**).
- Faded Film / Sharpen / Vibrance with a light hand.

**Step 3 — Curves / Color Wheels:** subtle S-curve for contrast; split shadows (cool) / highlights (warm) in Color Wheels for cinematic look **without exaggeration**.

**Step 4 — HSL Secondary:** isolate a color with eyedropper (e.g. pull down over-strong orange skin), refine, correct only that range.

**Lumetri Scopes (targets):**
- **Waveform (Luma)**: blacks near 0, whites near 100, **no touching the rails (clip)**.
- **Parade (RGB)**: 3 channels even in blacks/whites = neutral WB; big channel differences = color cast.
- **Vectorscope**: points toward center = low saturation; the **skin-tone line** (between red and yellow) tells if skin is natural.
- New **Video Scopes** panel (Color mode, since Apr 2026) → **Show Legacy Scopes** for the classic flow.

**Fisheye (GoPro):** `Effects > Video Effects > Distort > Lens Distortion` → **Curvature ~ -30 to -50**. ⚠️ **No reliable "auto GoPro preset"** — do it manually, **before** Warp Stabilizer.

**Consistency:** apply correction on an **Adjustment Layer** over the whole video, or copy clip Lumetri (**Ctrl+C**) → select others → **Ctrl+Alt+V** Paste Attributes.

**Per-scene color guidance:** cold mornings/rain → lift exposure, control highlights, only enough temp for "cold" feel (avoid app-blue); sunset camp → protect sky highlights, warm mids only via wheels; workshop → neutrality + tonal separation so parts/hands/grease read; forest/mountain → fix exaggerated greens before saturating.

**Vignette:** subtle, sparingly (obvious vignette on every shot = template filter look). For control, mask with Brightness & Contrast.

---

## Audio

**Essential Sound = 4 types** ✓ (Dialogue / Music / SFX / Ambience) — **classify first**, it determines available tools.

**Wind reduction (no mic) — chain order:**
1. **High-pass filter** (`Audio Effects > Highpass`): cutoff **~80–150 Hz**. Strong wind → push **150–200 Hz**.
2. **Essential Sound > Dialogue → Reduce Noise** (start **~3–5**, raise carefully; too much = robotic/"underwater") + **Reduce Rumble**.
3. **DeNoise** (`Noise Reduction/Restoration > DeNoise`) for constant noise.
4. **DeReverb** if reverb/echo.
- **Caveat ✓:** if wind fully buried the voice, no filter recovers it → use subtitle or VO.

**Repair controls (Essential Sound, range 0–10):** Reduce Noise, Reduce Rumble (GoPro/moto idle/tripod handling), **DeHum** (electrical buzz). Adjust by ear — stop before voice goes "watery."

**Voice clarity / dialogue (Essential Sound > Dialogue):**
- **Loudness > Auto Match** (brings dialogue to standard; shows value in **LUFS**).
- **Clarity / EQ** preset "Improve Clarity" or EQ boost **2–5 kHz** (voice presence).
- **Dynamics** compression to even loud/soft.
- **Enhance Speech** to clean background + boost intelligibility (runs in background).

**Loudness targets (~):**
- YouTube normalizes around **-14 LUFS integrated** → target **master at -14 LUFS**, **True Peak ≤ -1 dBTP**.
- Practical: dialogue peaks ~**-6 to -3 dBFS**; overall mix never clips (red).
- Tools: Auto-Match first, **Audio Meters** for range, **Loudness Meter** to verify whole-sequence consistency.
- *(Nota repo: PREFERENCES/AGENTS del canal fijan **-16 LUFS YouTube / -14 Shorts**; YouTube normaliza a -14. Seguir el `--target` de `render_v3` y `docs/PREFERENCES.md`.)*

**Music & ducking:**
- 0-music / natural audio is a **valid, powerful choice** for route documentary (engine, river, wind, your voice).
- If music: **instrumental, no sung vocals, royalty-free**.
- **Ducking**: Essential Sound → music clips → type **Music** → enable **Ducking** → "Duck against: Dialogue" → adjust **Sensitivity, Duck Amount, Fade Duration** → **Generate Keyframes**. Faster fades for fast music/speech; slower behind VO.
- **Remix**: rearranges a song to a target duration.
- **Rule**: music up in intro/action, down or OUT in dialogue and epic landscape.

**Ambience / sound design:**
- Natural ambience (engine, river, birds, soft wind) is the soundtrack if going 0-music. **Raise ambience** on landscape shots (no dialogue); **lower** under dialogue.
- Essential Sound → type **Ambience** → adjust level; add **Stereo Width**.
- **Deliberate silence**: at a climax leave **3–5 s** of pure ambience (engine off) — silence is an instrument in a no-music video.
- **Sensory anchor sounds** (brief solo moments, don't stack): cold start, engine idle, gravel under boots/tires, tool clicks, tent zipper, lighter/stove, mountain-pass wind, breathing on climb, rain on tarp.
- SFX (whoosh in reel, impact on a fall): separate audio track, moderate volume.

**Audio Track Mixer / submix architecture:** 5 automation modes (Off, Read, Latch, Touch, Write). Submixes act like an audio "adjustment layer." Suggested routing — **DIA** (A-roll+VO), **AMB**, **SFX**, **MUS**, **SUBMIX VOZ** (DIA grouped), **SUBMIX MÚSICA+AMB**. Use **Read** to play automation, **Touch/Latch** to write live.

**Record VO:** Audio Track Mixer → mic icon on a track (Voice-over record); or Essential Sound > Dialogue. *(Nota: el canal NO graba VO.)*

---

## Titles / Pull-quotes / Graphics

- `Window > Essential Graphics` → **Edit** tab → New Layer > Text (or **T** tool). Centralized editing via **Window > Text > Graphics tab**.
- **Fonts (channel default):** **Bebas Neue** (title) / **Anton** (badge). White + black outline, **yellow accent `#FFD500`**.
- **Title card:** trip name, keep **<4 s**, consistent branding.
- **Pull-quotes**: centered-bottom, fade in/out (keyframe Opacity, **~10–15 frame** fades). **Max ~1 per 90 s**; ALL-CAPS only 1–2 times per video.
- **Lower-thirds of location:** badge bottom-left with the place.
- **Responsive Design – Position** pins text to edge; **Responsive Design – Time** protects in/out keyframes when trimming.
- Save titles as **styles** (Track/Master Styles). One style for locations, one for technical data, one for short captions.
- **Per-niche overlays:** mechanics → part, symptom, tool, torque, hypothesis; moto → place, altitude, weather, distance; camping/hiking → gear, temperature, elevation, water left, time-to-goal.
- **Adjustment Layer** for global effects/color/vignette/LUT over all tracks below.
- **Captions:** Window > Text > **Speech to Text** → style → save style. Recommended for this channel (dirty audio); cover hook/closing/mechanics. SRT exportable/uploadable separately.
- **Rule of thumb:** if text competes with the image, cut it; if it clearly summarizes something the viewer would pause to understand, keep it. Mobile: bigger, black outline, high contrast, fewer words.

---

## Export Settings

`File > Export > Media` (**Ctrl+M**).
- **Format: H.264**, container **.mp4**, **VBR 2-pass**.
- **Preset base:** *Match Source – High bitrate*, or *YouTube 1080p Full HD*.
- **Bitrate (1080p):** Target **~16 Mbps**, Max **~24 Mbps**. 4K: target ~40, max ~50.
- **YouTube official bitrate targets:** 1080p SDR ~**8 Mbps** (24/25/30) / **12 Mbps** (50/60); 1440p **16** / **24**; 4K **35–45** / **53–68**.
- **Resolution/fps:** match the timeline (1920×1080, 29.97). **Never change fps on export.**
- **Audio:** AAC, **320 kbps, 48 kHz, Stereo**.
- **Render at Maximum Depth** + **Use Maximum Render Quality** (gradients/skies/upscaling/mixed footage).
- **Hardware Encoding** = default for H.264/HEVC if supported.
- YouTube upload spec: MP4, H.264, progressive, **High Profile, 4:2:0**, SDR in BT.709.
- Save **1080p / 1440p / 4K presets** as templates. Export frame for thumbnail via **Ctrl+Shift+E**.
- **Post-upload caveat:** YouTube processes low res first; 1080p/4K can take hours — don't diagnose "looks bad" immediately.

---

## FCP7 / Premiere XML — qué hornea y qué no (complemento del repo)

> Las dos guías de origen NO cubren el interchange FCP7/XML; esto lo aporta el repo
> (`scripts/export_premiere_xml.py`). Se documenta acá para no perderlo.

- **A — horneable en el XML:** cortes V1+A1 en orden (linked, audio nativo; `mute_audio` desactiva A1), pista A2 de música con volumen por clip (Audio Levels) + Cross Fades, markers por clip (chapter/title/timestamp/stats/pull_quote/TODO + markers semánticos de la crew: dewind/verify_audio/open_loop/silence/thumb_frame), markers de capítulo a nivel secuencia, `timeremap` para `speed`, cross-dissolves en boundaries de capítulo (30 frames), bins por capítulo, prefijo de act en el nombre del clip, secuencia opcional de Shorts 9:16, beat markers opcionales, bin de candidatos opcional.
- **B — sidecars/presets:** CSV de pull-quotes con timecode, preset Lumetri 65% (.prfpset), export preset YouTube (.epr), copia del `.cube`, `chapters.txt`.
- **C — markers de guía color-coded:** rojo=verificar-audio/de-wind, azul=título+texto, amarillo=b-roll, verde=color, violeta=open-loop, gris=silencio, naranja=frame-miniatura.
- **NO hornea (reaplicar en Premiere):** LUT (preset Lumetri), pista SFX, pista de ambiente, títulos de pull-quote (recrear con MOGRT), Ken Burns crops, grain, normalización de loudness.

---

## Unique / Repo-Specific (channel defaults & gotchas)

- **Channel: @yecoCR.** GoPro, **no external mic** (the central audio constraint). Narrator-to-camera, moto-adventure/camping/hiking/mechanics/life-on-the-road.
- **0-music is a deliberate, validated channel choice** — natural audio + silence as instrument.
- **LUT intensity = 65%** is the canonical channel decision (`blend_lut.py`).
- **Fonts:** Bebas Neue / Anton; palette white + black outline + yellow `#FFD500`.
- **Paper edit first** — `work/paper_edit.md`; story before timeline is enforced.
- **Sequence versioning:** `viaje_v01`, `viaje_v02`; never overwrite approved, duplicate in bin.
- **Thumbnails:** **1280×720** (16:9, min width 640). Face with emotion + key object/scene + **3–4 word text**, high contrast, mobile-legible, rule of thirds. 90% of top videos have custom thumbnails. **Thumbnail + title tell the SAME story.** A/B test up to **3 titles/thumbnails**.
- **CTR context:** half of channels/videos sit at **2–10%** impressions CTR; compare against your own, not absolute.
- **Feedback loop:** read retention curve ~48 h post-publish. Per video: **what it promised / where it lost people / what to repeat next**. One learning per video.

**Documented gotchas:**
- GoPro Protune Flat is **not log** → Auto Detect Log may fail; grade manually.
- **No reliable auto-fisheye/auto-GoPro preset** — Lens Distortion Curvature -30 to -50 manually.
- **Warp Stabilizer before Lumetri**; **Lens Distortion before Warp Stabilizer.**
- Over-reducing noise → "underwater"/robotic; if wind fully buries voice → subtitle/VO.
- Audio clipping (red) → lower gain, Auto Match, limit peaks to -1 dBTP.
- PC slow with GoPro → proxies (H.264 540p) or native `.LRV`.
- **Edit/Write tools break hardlinks** (repo note); re-link hardlinked scripts after editing.
