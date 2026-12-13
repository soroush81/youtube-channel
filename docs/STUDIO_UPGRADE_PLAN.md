# Studio upgrade: audit and plan (2026-12-13)

Goal: premium, colorful, genuinely animated psychology documentaries and Shorts, with **zero new costs**.
Approach: improve the existing pipeline step by step, test each step, compare before and after, and break nothing.

## 1. Audit: what exists today

| Part | Today | Verdict |
|---|---|---|
| Language / deps | Python 3.13 (numpy, Pillow, PyYAML, pydantic), ffmpeg, pre-installed Chromium + Playwright (Node), pytest (9 test files) | Enough. Nothing to buy. |
| Script → research → QC → compliance → approvals | `workflow/production_pipeline.py`, `modules/*_qc.py`, `compliance_check.py`, `approval_manager.py` | Solid. Keep as is. |
| Narration | ElevenLabs (Annie K, eleven_v3, tempo 0.95), mastered −16 LUFS, word timings in `audio/manifest.json` | Keep. The word timings are the key asset for syncing animation. |
| Long-video visuals | `stories/<video>.py` draws **still** SVG illustrations (illustration kit), and `video_editor.py` moves each still with ffmpeg `zoompan` (push in/out, drift, 6–7 %), crossfades every cut | **Main weakness** (see below) |
| Shorts visuals | New `modules/motion_short.py`: every frame is drawn from time t (live faces, typing synced to words, camera, transitions, captions, generated music and sound effects). First result: S4 | Works. Becomes the base for everything. |
| Subtitles | SRT/VTT from word timings; burned-in ASS captions for the old Shorts; word-synced animated captions in `motion_short` | Good. Make captions measure their real size (see QC). |
| Music / SFX | Long videos: no music (the `video_editor` music slot needs a licensed file). S4: original generated piano/pad + synthesized SFX | Needs scene-aware music and ambience. |
| Final QC | Resolution, sync, black frames, audio, subtitles, rights, metadata, compliance | Good. Add visual checks (static, repetition, color, safe zone). |

### Why the long videos feel static (measured on the 5 published/approved videos)

| Video | Scenes | Avg time per still | Longest still | Camera moves |
|---|---|---|---|---|
| 1 Never ask for help | 33 | 16.0 s | 28.3 s | 4 types, rotated in order |
| 2 Liking gap | 26 | 15.3 s | 28.1 s | same |
| 3 I'm fine | 32 | 15.4 s | 33.4 s | same |
| 4 Reach out | 36 | 13.0 s | 34.6 s | same |
| 5 Stay up late | 43 | 11.3 s | 29.2 s | same |

- One still holds the screen for 11–16 s on average and up to 35 s. Nothing inside the image moves: no
  blinks, no gestures, no objects. The only motion is a 6–7 % zoom or pan.
- The camera move is chosen by rotation (`motions[i % 4]`), not by meaning. Every cut is the same 0.8 s crossfade.
- The opening is one still for about 14 s. vidIQ (video 1): **a third of viewers leave in the first 15 s**,
  and there is another drop at the second research block (a static "paper" image with a long explanation).
- Research and numbers are shown as static cards, not animated diagrams.
- No music and no ambience in the long videos. The silent gaps feel empty.

### Engine audit (`motion_short.py`, the S4 Short)
- Speed is fine. Python builds a frame in 0.5 ms; Chromium takes about 50 ms per screenshot. With 3 parallel
  workers, 77 s of video renders in about 2 minutes, so an 8-minute video takes about 15–20 minutes.
  Audio mix: 10 s.
- **Canvas is fixed at 1080×1920.** There is no 16:9 mode for long videos yet.
- **No caching.** Changing one scene re-renders the whole video.
- **Colors are too pale or too dark.** Frame sampling of S4: average saturation is often 0.07–0.19 (beige or
  cream screens), and some scenes are very dark (brightness 0.19). That is not the colorful look you want.
- Characters are upper-body only: no arms that gesture, no walking, no full-body poses.
- Each scene is hand-coded with no reusable library of environments, props or metaphors. Fine for one
  Short; too slow for 8-minute videos.
- Caption width is estimated, not measured, so long words could overflow. No automatic visual QC.

## 2. Zero-cost tool strategy

| Option | Decision | Why |
|---|---|---|
| SVG + JS in the pre-installed Chromium, ffmpeg, numpy | **Use (already installed, free)** | Already proven on S4; deterministic; vector-sharp; 2.5D depth with layers. |
| ffmpeg filters (`lut3d`, `colorbalance`, `eq`, `afftdn`, `deesser`, `loudnorm`, `sidechaincompress`) | **Use** | Free, already installed: grading, voice polish, loudness. |
| Three.js (MIT, free) | Later, only if a scene needs real 3D | Would run in the same Chromium. Not needed for the flat-illustration style. |
| Blender (GPL, free) | **No** | Big install. CPU-only rendering here is slow (minutes per frame for nice lighting). Wrong style for the channel. |
| Remotion | **No** | Free only for individuals and small teams (company license above that), and it duplicates what the SVG engine does. |
| Paid AI video/image services (incl. the vidIQ video generator) | **No** | Costs credits; output is not our consistent character style; rights less clear. |

No new dependency is needed for the plan below. If one ever is, I will name its license and cost and ask first.

## 3. Plan: incremental, each step tested with before/after

**Step 1: Engine foundation (no visual change).**
- Make the canvas switchable: 16:9 at 1920×1080 and 9:16.
- Split the engine into `modules/motion/` (core, characters, props, captions, audio), keeping
  `motion_short.py` working as a thin wrapper.
- Add per-scene render caching: re-render only the scenes that changed.
- Add tests for deterministic frames, timing and safe-zone captions.
- Proof: S4 re-renders pixel-identical.

**Step 2: Color system and grading.**
- Named palettes by emotion:
  - warm day, golden memory, tender dusk, teal tension (with a warm accent), revelation gold, hope sunrise.
- Every scene gets:
  - rich gradient skies and walls
  - rim light on characters
  - colored, not grey, shadows
  - a subtle light leak and grain
- One channel "look" applied as a final grade with free ffmpeg filters.
- Rule: no flat beige screens, and dark only for short emotional beats.
- Proof: S4 before/after contact sheet, plus saturation and brightness numbers.

**Step 3: Animation library (the biggest quality jump).**
- Characters:
  - full-body rig with arms and hands: wave, hug, hold a phone or mug, type, cover face, reach out
  - walk cycle, sit and stand
  - more expressions
  - lip-flap only for on-screen speech
- Environments with motion in them: home (lamp flicker, steam, curtains), office, café, street at night
  (cars, lights), park (leaves, wind), bedroom, weather (rain, snow, sunrise).
- Metaphor library (reusable, driven by time t):
  - thought swarm / overthinking
  - creeping shadows (anxiety)
  - distance and closeness (attachment)
  - isolated in a crowd (loneliness)
  - younger self
  - invisible strings
  - masks
  - battery / energy
  - scale and gauge
  - time-lapse
  - split screen
  - "expected vs real" comparison
- Animated diagrams for research: bars that grow, dots that become a sample, simple charts. Only numbers from the verified research.

**Step 4: Long-form directing pipeline.**
- For every new video, a `storyboard.yaml` with, per scene: narration segment, scene, visual concept,
  animation, camera, palette, sound, duration.
  - Generated from the approved script and the word timings, then refined.
  - Reviewed as ONE contact sheet before the full render.
- Editing rules, checked in code:
  - a new composition or new visual information at least every ~6–8 s, tied to narration beats
  - shot sizes vary (wide / medium / close)
  - each chapter gets its own visual rhythm
  - breathing room on emotional lines
- Retention rules:
  - hook in the first 1–2 s, using the strongest moment
  - no still-image openings
  - research blocks as animated explanations, never a static paper card for more than a few seconds

**Step 5: Sound design (ElevenLabs workflow unchanged).**
- Voice polish with free ffmpeg filters: gentle de-ess, EQ, light noise cleanup. Loudness stays −16 LUFS.
- Scene-aware original music: a key and instrument per chapter mood, transitions between chapters, ducked under the voice.
- Quiet ambience beds: room tone, city, rain, café.
- Fewer, story-driven sound effects from one curated generated library: no random whooshes.

**Step 6: Automated visual QC (added to final QC).**
- Auto contact sheet of the rendered video, not of the code.
- Flags:
  - **static** stretches (frame-difference too low for more than ~4 s)
  - **repeated compositions** (perceptual-hash similarity between scenes)
  - **color** outside the target range (too grey or too dark)
  - captions outside the safe zone or overflowing (measured in the browser)
  - black frames (already exists)
  - audio sync

**Step 7: Packaging.** The metadata response gains:
- 3 titles
- 3 thumbnail concepts and short thumbnail texts
- the opening hook line
- chapter titles, description and keywords

No clickbait (already enforced by compliance).

## 4. Pilot and order
1. Steps 1–2, proved on S4 (fast, cheap, shows the new color look).
2. Steps 3–4 on a pilot long video. Best pilot: **re-animate video 4** ("Why We Don't Reach Out"). Its
   narration is already paid for and committed, so it costs nothing, and we can compare old and new side by
   side. A re-upload or replacement decision stays with you.
3. Steps 5–6 alongside, then the next new video (Spotlight effect) is produced fully in the new studio.

Rough effort: Steps 1–2 one session; Steps 3–4 two to three sessions; render time about 15–20 min per long video.
