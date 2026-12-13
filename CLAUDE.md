# CLAUDE.md: The Human Side (YouTube channel production system)

Read this first in every session. The owner writes in Persian (sometimes English); answer in the
language they use. Keep replies short and practical; the owner reads on a phone.

## Channel
- **The Human Side · Psychology Stories** (@TheHumanSidePsych). Psychology + emotional storytelling,
  American English narration, global audience (US-first). Name was checked for trademark risk (Nov 2026): keep it.
- Each long video: one everyday story with recurring illustrated characters, real peer-reviewed research
  (verified by reading the source), honest limits, 3 small takeaways, warm ending. 8–9 min.
- Shorts: cut from the approved long video (reuse its narration, zero TTS cost): `modules/short_excerpt.py`
  for the audio, then ANIMATED with `modules/motion_short.py` (reference: `stories/reach_out_short_animated.py`,
  structure HOOK → CURIOSITY → REVELATION → PAYOFF, hook visual in the first second).
- Playlist: "The Stories We Tell Ourselves" (long videos only).

## Non-negotiable rules
- Never publish or upload anything. The owner uploads manually from `exports/upload_package/`.
- Credentials only from env/proxy. ElevenLabs key is injected by the cloud proxy: run TTS commands with
  `ELEVENLABS_API_KEY=proxy-injected`. Never print or commit keys.
- Show the estimated cost and get explicit approval before any paid call (narration). No silent spending.
- Never invent studies, numbers, quotes or researchers. Only claims read in a primary source; no
  bypassing bot protection (no fake User-Agent). If a source can't be read, leave the claim out and say so.
- Never overwrite approved assets; new versions get new files (`script_v00N.md`).
- Record approvals honestly (who approved, quoting the owner's words).

## Legal and platform safety (every video and Short)
Write it safe from the start, then check it. Nothing goes to the owner for approval with an open problem.
- **Copyright:** only original art (illustration kit), OFL fonts in `assets/fonts`, no third-party images,
  footage, music, lyrics or brand characters. Quotes from papers: short (≤ 25 words), attributed; otherwise paraphrase.
- **Community Guidelines:** no graphic violence, no self-harm/suicide methods or detail, no sexual content,
  no hate or harassment, no dangerous acts. Sensitive topics get the care line (automatic via `care_topics`).
- **Advertiser-friendly:** no profanity; violence, drugs or abuse only mentioned briefly and without detail.
- **Medical/mental health:** we explain research, we never diagnose viewers, promise cures, or advise
  against therapy/medication. Suggest professional help where relevant.
- **People:** characters are fictional; real people named are only the cited researchers, described accurately.
  No real private person, no defamation.
- **Trademarks:** no brand/franchise names in titles, thumbnails, tags or artwork.
- **Metadata:** honest titles (no clickbait), no spam tags or other creators' names, AI-voice disclosure in
  every description, "AI use" = No only because visuals are clearly non-realistic illustrations.
- **Check:** `python main.py pipeline compliance <id>` after the script and again after metadata/thumbnail
  (rules: `config/compliance_rules.yaml`, report: `reports/compliance.md`). Final QC runs it too and FAILS on
  any critical item. Review every "major" item yourself, fix or explain it to the owner. It's a safety net,
  not legal advice: when in doubt, leave it out and tell the owner.

## Approved production choices
- Narrator: Annie K (`XW70ikSsadUbinwLMZ5w`), eleven_v3, emotion cues, tempo 0.95 (set `narration_tempo` in
  project.json). Mastered −16 LUFS. ~3,000 credits per 8-min video.
- **Visuals = animation, never a slideshow (owner, Dec 13 2026: "از این به بعد میخوام ویدیو هامم همینجوری
  انیمیشن باشه هر چقد رنگ و لعابش خوش رنگ تر بهتر").** Applies to Shorts AND long videos. Every frame is drawn
  from time t with `modules/motion_short.py` (SVG → headless Chromium → ffmpeg): characters from the
  illustration kit with live faces (blinks, gaze, expressions, breathing), actions synced to word timings
  (typing, sending, buzzing), camera moves, motion transitions, visual metaphors for each idea, kinetic
  typography, word-synced burned-in captions (keywords orange) inside the safe zone, original generated music
  bed + sound effects. Colors: every scene uses a named mood from `MOODS` in `motion_short.py`
  (`backdrop`, `backlight`, `mood_overlay`; channel grade `CHANNEL_LOOK` applied at encode) — bright, saturated and warm (rich gradients, glows, light leaks); avoid
  grey/muddy scenes; dark scenes only for brief emotional beats, with a vivid accent. Long videos: `set_canvas("16:9")`.
  Render with `render_scenes` (per-scene cache: only changed scenes re-render). Plan: `docs/STUDIO_UPGRADE_PLAN.md`. In-video text: Nunito. Thumbnails: Anton, warm orange background,
  heavy dark outline, accent word in #E0552B (see `stories/why_we_say_im_fine_thumbnail.py`). Keep this style
  consistent across videos.
- To save usage: review frames as ONE contact sheet (`python stories/<video>.py sheet`), not image by image.

## Workflow (per video)
1. Idea → `data/ideas/ideas.json`; `python main.py project new <id>`.
2. Research: read sources, write `data/projects/<id>/research/research_report.json` (verified claims only);
   `python main.py pipeline research <id>`.
3. Script `scripts/script_v001.md` (format: see an existing project), `python main.py pipeline qc <id>`, then
   editor review JSON in `responses/editor_review.json` and `pipeline qc <id> --editor-review ...`.
   Run `pipeline compliance <id>` and fix issues. Send the script to the owner; wait for approval.
4. `pipeline approve-script <id> --by "Channel owner (approved in chat)"`; narrate with
   `ELEVENLABS_API_KEY=proxy-injected python main.py pipeline narrate <id> --approve-cost` (only after the owner
   approved the cost). Send `audio/narration.mp3`; flag names/heteronyms with timestamps.
5. Illustrations `stories/<id>.py`, add `<!-- image: illustrations/x.png -->` directives as a new script
   version (text unchanged), re-QC, re-approve with a note.
6. `responses/metadata.json`, then render: `Project(<id>).produce(aspect="16:9", final=True, thumbnail_image=..., thumbnail_subject=...)`
   in the background (20–40 min). Send a 720p preview (big files don't download on the iPhone app).
7. Before sending the preview: final QC must PASS (it includes the compliance check); mention any reviewed
   "major" compliance items to the owner. After owner approval: `pipeline approve-final`, `pipeline package`, write `UPLOAD_GUIDE.md`.
8. Commit and push to the working branch after each step.

## Status
See `docs/STATUS.md` for what's published, scheduled and next.
