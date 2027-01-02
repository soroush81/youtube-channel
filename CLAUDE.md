# CLAUDE.md: The Human Side (YouTube channel production system)

Read this first in every session, then `docs/AGREEMENTS.md`. The owner writes in Persian (sometimes English); answer in the
language they use. Keep replies short and practical; the owner reads on a phone.

## Channel
- **The Human Side · Psychology Stories** (@TheHumanSidePsych). Psychology + emotional storytelling,
  American English narration, global audience (US-first). Name was checked for trademark risk (Nov 2026): keep it.
- **What the channel is** (owner, 2026-12-30): a psychology channel about people, their feelings and behaviour; it helps viewers know
  themselves better and understand the reasons behind their own and other people's behaviour. Any topic that does this fits; no quotas
  between pillars. Never present Claude's own proposals as something "we agreed": check `docs/AGREEMENTS.md` first.
- Each long video: one everyday story with recurring illustrated characters, real peer-reviewed research
  (verified by reading the source), honest limits, 3 small takeaways, warm ending. ~6 min from video 9 (5.5–6.8; was 8–9).
- **Channel model from 2026-12-16** (owner: "آره قبوله"; details in `docs/AGREEMENTS.md`): Shorts are standalone
  animated story moments with a twist (~5–7/week, any everyday-psychology topic, no research block); the best Short of
  the week becomes the next long video, which opens on that moment and goes deeper (research inside the story + tips).
  Excerpt Shorts from long videos (`modules/short_excerpt.py`) are still possible, without research paragraphs.
- Playlist: "The Stories We Tell Ourselves" (long videos only).
- **Strategy:** `docs/strategy/GROWTH_PLAN.md` (positioning, 4 content pillars, formats, retention framework,
  monetization path, weekly schedule). Weekly numbers go in `docs/strategy/KPI_TRACKER.md`. Every idea has a
  `pillar`; alternate pillars. Flagship Saturday 19:00 NL, Shorts Mon/Wed/Fri 19:30 NL.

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

## Owner's story rules (every video)
- Never boring: the story keeps moving; research blocks short and straight back to the story; a mid-video twist.
- **Plant and pay off** (owner, 2026-12-05): in the first ~30 s, promise something specific the viewer wants to see
  later (a moment, a word, a line, a reveal), and pay it off clearly later in the video (name it again when it lands).
  Ideally one early loop that pays off mid-video and one that pays off near the end.
  `pipeline retention` checks this (rules `plant` / `payoff` in `modules/retention_check.py`).
- **Soft loops, never obvious** (owner, 2026-12-11, video 5: two explicit promises felt "تابلو"): ONE quiet loop in
  the hook, written as part of the story ("She's waiting for something. She just doesn't know what."), not a promise to
  the viewer. Answer it naturally ~1:30 by echoing the hook's words ("That's what she was waiting for..."), and let the
  answer open the next soft loop that pays off at the end. Don't give the answer away in the hook. Never "we promised",
  "as promised", "remember ... from the beginning". `pipeline retention` accepts soft loops and flags `obvious_loop`.
- **Viewer hold line after the hook** (owner, 2026-12-19, video 9: "جای یه جمله خالیه که بیننده رو تا اخر ویدیو نگه داره ... طبیعیترینش"):
  right after the hook's soft loop, one natural line saying what the viewer gets by staying, tied to the story's payoff
  and true to the tips ("And by the time Nora writes hers, you can write yours too."). Never "stay till the end".
- **Research is never a lecture** (owner, 2026-12-11, "قسمت تحقیق ... بورینگ نشده باشه"): keep blocks short and put a
  one-line character beat every ~15–20 s inside them (what Lena does or feels right then). The `research_run` check
  resets when a cited paragraph mentions a story character (names are detected automatically).

## Rules learned from the owner (keep adding)
**Meta-rule (owner, 2026-12-05):** every improvement we agree on becomes a rule here for all future videos, the same
day, plus an automatic check in the pipeline when it can be checked. Tell the owner what was added.
- **Writing standard for every script** (owner, 2026-12-19, pasted master prompt: "From now on, every script must meet
  this standard"; after "اسکریپت نویسیت ... خیلی بورینگه"): `config/templates/writing_standard.md` (loaded by
  `modules/script_writer.py`, referenced by `long_form.md` / `short.md`). Short punchy story lines, a pattern
  interrupt every 20–40 s, research as one-line surprises inside the story with NO researcher names, a
  `<!-- visual: -->` per paragraph (animation-first), self-critique before sending, and a `responses/script_brief.md`
  (3 hooks + pick, visuals, transitions, sound mood, duration, retention analysis, 3 titles). Long videos ~4.5–6 min
  (owner 2026-12-17: shorter). `pipeline retention` warns: `researcher_named`, `flat_run`, `script_brief`.
  Example: video 9 v006 (`data/projects/positive-thinking`).
- **Idea standard** (owner, 2026-12-19, pasted master prompt "ELITE YOUTUBE CONTENT STRATEGIST & VIRAL PSYCHOLOGY IDEA
  RESEARCHER"): `config/templates/idea_standard.md`. Audit covered topics and real numbers first, research (web + vidIQ),
  label verified vs hypothesis, honest 100-point scores, animation-first, named paper per idea; Shorts stay story moments.
  Output A–E saved as `docs/strategy/IDEA_BANK_<date>.md` (first: 2026-12-19) plus a short chat summary.
- **Pitch before work:** before research or scripting, send the owner the angle in a few lines (story, main beats,
  which studies, title idea) and wait for OK. (Video 8: started without pitching; owner objected.)
- **Search check before pitching** (owner, 2026-12-08; vidIQ bottleneck test: our first bottleneck is low
  impressions = idea/words): run vidIQ keyword research (5 credits per call) on the topic, put the result in
  `packaging.json` as `search_check` {keyword, monthly_searches, competition, source}, show it in the pitch, and
  write the title in the viewer's search words. `pipeline packaging` warns if it is missing or unused.
- **Titles name the viewer** (owner, 2026-12-08, "اره هر دو رو انجام بده", after comparing PsychToons, whose hits
  are "Psychology of People Who Go Quiet When They're Hurt", "Why Some People Are Meant to Walk Alone"): shapes
  "Why Some People...", "Psychology of People Who...", "Why You/We...", still in the viewer's search words and honest
  (never "feels illegal", "smarter than 99%", profanity, "dark psychology"). The story stays inside the video.
  `pipeline packaging` warns (`title_viewer`, shapes in `config/packaging_rules.yaml`).
- **Broad tags** (owner, 2026-12-09: "تگایی که پیشنهاد میدی خیلی محدوده"): 15–25 tags, ~350–480 of the 500 chars:
  main keyword + search variants, the method/research terms (and the cited researcher), the viewer's problem words,
  broad topic (self improvement, psychology), channel. Still only relevant terms; no other creators, no spam.
  Metadata validation flags fewer (`modules/youtube_metadata.py`, `TAGS_MIN`).
- **Description format** (owner, 2026-12-20, after comparing a PsychToons description: "ارجاع doi ... محقق و ایده"):
  1) the first sentence names the topic in the viewer's search words (it shows in search and under the video), then the
  story; 2) one specific question for the comments; 3) "Research behind this video": one line per paper, researchers'
  names + the idea in plain words (only verified claims); 4) the full Sources with DOI stay below; 5) 3–5 hashtags.
  Disclaimer + AI disclosure as before. Researcher names are fine in the description (not in the narration).
  Checked by `youtube_metadata.description_format_issues` (part of metadata validation). Competitor notes:
  `docs/strategy/COMPETITOR_PSYCHTOONS_2026-12-20.md`.
- **Believable story details:** the problem in the story must feel real, not silly (a "two-line email" sounded absurd;
  a "five-minute email" works). Avoid confusing number pairs; one clear number beats two.
- **Plain story English:** natural spoken American English, short sentences; casual forms are fine in dialogue.
- **Ask for PDFs:** if a source site blocks downloads, give the owner exact citations + DOI and ask for the PDFs;
  use only what was actually read.
- **Sensitive health topics** (ADHD etc.): the character has the condition; never diagnose viewers ("that isn't a
  diagnosis"); no symptom lists, treatment or medication talk; no mocking; professional-help line at the end.
- **Thumbnails: bright style + creative-director process** (owner, 2026-12-13/15: old warm/grey thumbnails got CTR 3.2%
  on video 4; "میخوام فرمت تامبنیل رو کامل عوض کنم ... رنگای هیجان انگیز"; brief in `docs/strategy/THUMBNAIL_BRIEF.md`).
  This REPLACES the warm-only palette, "no neon" and the grey/warm before/after default below. For every video, without
  being asked: insight → 3 concepts → draw the best (main) + runner-up (test) → QC at phone-feed size → send both.
  Saturated background (a different colour per video), white-outlined sticker character with a clear emotion, ONE
  metaphor/key detail with a red ring + arrow, 2–4 Anton words (white + yellow). Honest wording (a "?" keeps it true).
  Examples: `stories/why_we_stay_up_late_thumbnail_v3.py` (E), `stories/spotlight_effect_thumbnail_v2.py` (J/L).
  Draw faces with `thumb_kit.big_head2` (owner, 2026-12-15, "ابزارو ارتقا بده": brows, big eyes with highlights,
  shading, hair highlight, rim light, sweat drop; faces worried/sad/happy/shocked/tired/calm/angry/hopeful); example
  `stories/spotlight_effect_thumbnail_v3.py` (M). The old `big_head` stays for re-rendering older thumbnails.
- **AI thumbnails with free Cloudflare FLUX** (owner, 2026-12-19: sample `docs/strategy/thumbnail_reference_overthink.png`,
  "این یه سمپل خوب از تامبنیله"; the code-drawn try was "نه این خوب نیست"). For every video, without being asked: write 3
  concepts (character-driven, symbolic metaphor, emotion-driven) in `responses/thumbnail_concepts.json`, then
  `CLOUDFLARE_API_TOKEN=proxy-injected python -m modules.ai_thumbnail <id>`: FLUX draws the picture with NO text (dark
  navy night room, soft flat-vector character, ONE metaphor, warm lamp, right 45% empty), our code adds white Baloo +
  black Anton on a yellow brush, runs checks and makes a compare sheet with a phone-size row. Free models only
  (`modules/cf_image.py`: flux-2-klein-4b, flux-1-schnell; ~156 Neurons per image of 10,000 free a day; local cap 8,000;
  stops on quota/auth errors, never switches model or provider, never makes a placeholder). Keep the Cloudflare account
  on Workers Free (no charges possible). Don't pass third-party images as references (the owner's sample was copied
  almost exactly); describe the style in words. Recurring characters keep their look (Lena: messy bun, lavender sweater).
- **Thumbnails (old, superseded 2026-12-13; kept for history):** warm channel theme only (no off-brand palettes); make sure the character doesn't blend into the
  orange background (e.g. orange shirt on orange). Always A ("safe") + B ("bold but true"); owner picks main + test.
  Build them with the HTML/CSS template `modules/thumbnail_html.py` (same brand style + soft text shadow, glow behind
  the character, subtle grain; example `stories/adhd_just_focus_thumbnail.py`). No neon or glass effects (off-brand).
  If the owner leaves the choice to Claude, recommend one main + one test and record that in metadata.
  **Default = the channel's before/after split** (owner, 2026-12-07, video 9, after rejecting a bare "2 YEARS." and a
  cluttered two-panel design: "مگه ما از این فرمت بیفور افتر نداشتیم"): left grey/desaturated "before", right warm
  "after", the same character big on both sides, max ~3 words of Anton across the top with one accent word
  (template: `stories/positive_thinking_thumbnail_v3.py`, like videos 2–4). The image alone tells the story; text is
  short, never a bare number or phrase that needs context, never long. Try another format only if the owner asks.
  **From video 10: always one "metaphor" + one "before_after" thumbnail** (owner, 2026-12-08, "تامبنیلم اوکیم", after
  comparing PsychToons, whose hits use this): metaphor = one simple character + ONE big symbolic object (e.g. a heavy
  backpack, a locked door, a glowing brain), lots of empty space, 2–3 Anton words naming the viewer or the promise,
  one accent word; warm channel colours, not their black/white. Set `"format"` on each thumbnail in packaging.json
  (`pipeline packaging` warns if one is missing). A/B test them and record which wins.
  Draw thumbnail characters with `modules/thumb_kit.py` (owner, 2026-12-07, after a ChatGPT reference looked better):
  big heads that fill the frame, hair with a centre parting, clear expressions (`bored`, `happy`, `worried`...), simple
  poses (`chin_hand`, `raised_hand`), props with detail (`bread`, `shop`, `market_table`, striped awnings, sparkles).
  Example `stories/positive_thinking_thumbnail_v4.py`. The props must match the story (no shop if she ends at a market).
  The owner may also generate a thumbnail elsewhere from a prompt in this style: fine (non-realistic), note it in metadata.
- **Cheap script fixes after narration:** narration segments are cached by position: never insert or delete a
  paragraph; change or extend existing paragraphs, so only those are re-recorded. Quote cost from
  `modules/narration.estimate()` before asking, not a guess. Re-check ElevenLabs usage a few minutes later (the
  counter lags) and correct the owner if the real cost differed.
- **Video library:** every finished long video also goes to `exports/library/NN_<id>/` (`video_1080p.mp4` < 100 MB,
  two-pass ~1.1 Mbps, committed; `thumbnail_MAIN_*`, `thumbnail_TEST_*`, srt, metadata, UPLOAD_GUIDE) and a row in
  `exports/library/README.md`. Earlier videos (1–6) are already uploaded by the owner.
- **Re-sent files get a new name** (e.g. `exports/previews/<id>_narration_v3.mp3`): the phone app can show the old
  copy of a file with the same name. For changed lines, also send short clips of just those moments.
- **Shorts captions** (owner, 2026-12-06, after checking on the phone): burned-in captions sit lower (bottom margin
  440 px of 1920, set in `modules/video_editor.py`), still clear of the Shorts title and buttons.
- **Word captions** (owner, 2026-12-19, reference screenshots: "۱ تا سه هر چی میگه اون لحظه با همین فرمت"): burned-in
  captions show only what is said at that moment, 1–3 words (never across a sentence end), bold rounded Nunito, white
  with a dark outline, the word being spoken in yellow, a tiny pop on each new group (`video_editor.word_caption_events`;
  `produce(burn_captions=...)` passes the narration word timings). Shorts: lower third (margin 440); long videos:
  bottom centre, burned in by default on both (owner approved test v4: "خوبه"). The SRT stays as well.
  No overlap (owner, 2026-12-19: "زیرنویس ها با نوشته های قبلی رو هم بیفتن بد نیست؟"): a caption group whose words are
  already on screen as a key line is skipped; key lines move away from the bottom when captions are burned
  (`avoid_bottom`); when the rendered scene shows its own writing in the caption band at that moment (sampled from
  the clip, `text_lift`), that caption group is skipped; new scenes keep the bottom ~15% free of drawn text (caption band).
- **Shorts keep the original full-screen look** (owner, 2026-12-16, after the bright "framed card" test,
  `modules/short_style_v2.py`: "این قاب داره رو خوشم نمیاد ... همین فرمت ویدیوی متحرک ... S5 و S6 که خوب ویو خورد"):
  full-screen moving illustrations as in S5/S6 (normal `produce(aspect="9:16")`). Don't use the framed style.
- **Shorts end on ONE spoken line tied to the story, no follow card** (owner, 2026-12-16, Short k: "اون فالو رو اخرش بردار
  یه جمله بگو اگه فلان کانال دنبال کن"; chose "If you've ever read a whole story into one text, this channel is for you.
  Follow."). The line names the viewer's own experience from the story ("If you've ever..."), never a generic
  "Follow for more stories" (that was "خیلی تابلو و بد"). Agree the wording with the owner before recording. The visual
  card (`modules/short_endcard.py`) is no longer added by default.
  **Shorts cut from a long video point to it** (owner, 2026-12-19, ADHD Short: "برای اینکه بیننده رو تشویق کنیم ویدیوی
  بلندو باز کنه ..."; chose "What actually helped her? It's in the full story, linked below. If this felt familiar, follow."):
  when the Short leaves the "how" for the long video, the closing line asks that question, says it's in the full story
  linked below (set the long video as Related video), then a short story-tied follow. Only claim what the long video shows.
  **Long videos too** (owner, 2026-12-19, video 9: "اخرش فالو نداره"): the last paragraph has one story-tied follow
  line ("If you've ever..., this channel is for you. Follow.") before the end-screen hand-off.
  **No stock follow line** (owner, 2026-12-26: "جمله فالوه اخر خیلی فرمتش چرت تو اکراریه"): don't reuse the "If you've
  ever..., this channel is for you" format in new videos or Shorts; long videos end like this instead (owner, 2026-12-26,
  "آره این خوبه"): one specific comment question, "send this to someone who..." echoing the story, then a plain "Subscribe,
  and I'll see you in the next one." Don't disguise the follow as story. `pipeline retention` warns (`stock_cta`).
- **Every Short ends with a spoken subscribe line** (owner, 2026-12-28: "باز دوباره شورتای اخیر هیچ فالو یا سابسکرایبی اخرش
  نذاشتی"): banning the stock wording never meant no ask. ONE short line written from this story, shown to the owner in the script
  before recording; if a draft has none, it isn't ready. `pipeline retention` warns (`missing_cta`).
- **One thread per story** (owner, 2026-12-26: "قاطی کردم موضوع گیتار بود یا نقاشی"): one main character and one object from
  hook to ending; the viewer's own version gets one line, not a parallel story. A callback must make sense on its own:
  don't refer mid-video to a detail (the rusty knife) the viewer may have forgotten.
- **One question, one meaning per script** (owner, 2027-01-01, after seeing the animated single-life video: "انگار دو تا روایت ... قاطی شده"):
  before sending a script, write its message in one sentence and check every scene against it. A scene with a different message
  (there: avoiding a friend, in a video about liking single life) goes into another video, even if it is a good scene.
- **The feeling is the subject, not a funny prop** (owner, 2026-12-26, dog Short: "به جای با مزه بودن ... موضوعو از سگ برداری
  بذاری رو اینکه اون برای دل خودش میکشید"): before writing, name the emotional core in one sentence (he painted for himself,
  praise made him serious, perfectionism took the joy). If a cute detail gets more attention than that core, cut the detail.
- **Real-life angles first, companion Short with every long video** (owner, 2026-12-27: "کپی نکن از کارای قبلیت", "خیلی دری وریه",
  "ما چرا برای این زمان میگذره شورت نساختیم"): pitch 2–3 plain everyday stories in a few Persian lines, let the owner pick, then write.
  Never a rehash of a long video, never a surreal concept. When a long video is finished, propose its companion Short the same day.
- **Shorts start on the full picture** (2026-12-26, found while checking short-owen-dogs): no fade from black and no
  fade-out in 9:16 (`video_editor._final_pass`); the first frame is already the hook picture. Scenes that keep the caption
  band free of drawn writing render with `clear_band=True`, so captions are never skipped; check the frames for captions
  before sending a preview (test: `tests/test_shorts_captions.py`).
- **Shorts are animated, not still pictures** (owner, 2026-12-16, "مگه قرار نشد انیمیشن بشه"): characters blink, talk
  when they speak, move; objects move (water, road, bars grow). Engine `modules/svg_anim.py` (frame(t) -> SVG, piped to
  ffmpeg; `video_editor` uses `<scene>.anim.mp4` instead of a camera move). Characters stay normal size in a full
  environment, S5/S6 illustration-kit look with dot eyes (owner, 2026-12-16: big `big_head2` busts were "بیش از حد بزرگ").
- **Art direction: WARM CINEMATIC MODERN + rig v3/v4** (owner, 2026-12-19: "The new visual direction is approved ... Do not
  redesign the scene or change the approved colors."): every animated scene uses `modules/character.py` characters
  (full bodies when the floor is in frame, fixed proportions) in `modules/style.py` environments, and every frame goes
  through `modules/style.brand(svg, mood)` with the official palette in `config/palette.yaml` (Lena lavender, Jess coral,
  stranger sage, Nora soft blue; never soft blue/sage flat against sky/grass). Guide: `docs/style/VISUAL_STYLE_GUIDE.md`.
  Animation renders at 2x supersampling to native 1920x1080 30 fps (`svg_anim.render_animation`, `ANIM_SS`).
- **Animation master prompt from the next animation** (owner, 2026-12-19: "از انیمیشن بعدی میخوام اینا رو رعایت کنی"):
  `docs/style/ANIMATION_MASTER_PROMPT.md`: premium minimal 2D (not primitive shapes), a main-character reference sheet
  (front / side / 3/4, expressions, gestures) that never changes randomly, free AI visual development (Cloudflare FLUX,
  never paid without approval, never shown as if it were the animation), reconstruction into animatable SVG parts,
  layered environments, art-directed infographics, colours only from `modules/color_palette.py` / `config/palette.yaml`,
  native 1080p 30 fps H.264 yuv420p. Prototype first; global changes only after the owner approves it.
- **Cohesion over detail** (owner, 2026-12-19, after the rig v5 prototype: "rig v4 currently looks more visually
  cohesive, balanced, and polished ... I do NOT want more detail at the expense of overall visual quality"): rig v4 +
  the current environments stay the standard; rig v5 (`modules/rig5.py`) is NOT approved. Any upgrade must keep one
  level of detail across characters and environments, the same outline weight and shape language, and calm
  backgrounds that support the characters; judge every change in a side-by-side with v4 at full size and phone size,
  and only keep it if the whole frame looks better, not just the part that changed.
  The big-head "chibi" look (dark vignette, huge heads) was tested and rejected (owner, 2026-12-19: "خیلی بد شد").
- **Keep agreements** (owner, 2026-12-16: "بعضی چیزا رو فراموش میکنی"): every agreement goes into
  `docs/AGREEMENTS.md` the same day; read it at the start of every session and before building anything.
- **LIFTED 2026-12-20** (owner: "اون قانون خودم که تحقیق بورینگش میکنه رو فراموش کن ... مطمین شو تحقیقش بورینگ نکنتش"): Shorts MAY
  include research again, as long as it never makes them boring (one or two surprising lines, a character beat inside,
  no researcher names, claims only from sources read in full). Old rule kept below for history.
  **Shorts are pure story, no research block** (owner, 2026-12-16: "قرار دادن تحقیق تو شورت خیلی بورینگش میکنه ...
  کلا داستانی و نکته تو داستان گفته بشه"): no studies, numbers, researchers or charts in a Short. The insight is said
  inside the story, ideally by a character ("Everyone's too busy replaying their own."), and a twist proves it. The
  source can stay in the description. Shorts may be new standalone stories (~45–60 s, new narration, cost approved
  first), e.g. `stories/you_too_short.py`. Excerpts from long videos skip their research paragraphs.
- **Shorts open on the strongest line** (owner, 2026-12-07; S3 opened on calm small talk and only 45% stayed):
  the first 1–3 s are a confession, a conflict line or a surprising moment, never scene-setting. Target "stayed to
  watch" ≥ 60%; keep Shorts ≤ ~70 s. `pipeline retention` runs Shorts-specific checks (`check_short`); judge the
  first line yourself too. Owner preferred the original calm openings of S5/S6 over new cold opens
  (2026-12-07): compare 'stayed to watch' of S3b (strong open) vs S5/S6 (calm open) before pushing this further.
- **Shorts open on a picture where something is off** (owner, 2027-01-02, after a video about Shorts: "اولین تصویر باید استرنج‌و‌ خیلی
  جذاب باشه"; agreed "اره"): before building a Short, draw 3 opening pictures and let the owner pick one. The picture must make people
  curious without sound or text, show a real but unusual moment (never surreal), belong to the story, and be explained in the Short.
  Save them in `responses/first_frames.json` (`options`: 3 items with `picture`, `question`, `why_curious`, `answered_by`; `chosen`).
  `pipeline retention` warns (`first_frame`). After 3 Shorts, compare "stayed to watch" with the earlier ones (Sk 67%, S6 61%, S3 45%).
- **Three more rules for Shorts** (owner, 2027-01-02, from the same video about Shorts): (1) the first picture makes the viewer ask ONE
  question, and the answer comes only at the end; (2) new things keep happening: every beat shows something new, slow parts are cut
  (Claude's working number: something new every 3-5 s); (3) the topic is one that everybody knows, not the problem of a small group,
  and the Short shows something strange about it.
- **~6-minute videos that open on the conflict line** (owner, 2026-12-08, from video 9; first Level 1 change of
  `docs/strategy/FORMAT_PLAN.md`): video 2's retention lost ~40% in the first 30 s on a scene-setting opening, and
  viewers watch ~2:10 whatever the length (6:39 → 33%, 8:00 → 25%). Long videos are 5.5–6.8 min (~1,000–1,200 words at ~176 wpm with tempo 1.2, about
  video 9's credits; owner found video 9's 6:50 a bit long) and the first sentence is the conflict/tension line; the scene is set after. `pipeline retention` checks
  length and `open_scene`. Evaluate on 2027-02-08 (scheduled check-in).
- **Explain the method, don't just name it** (owner, 2026-12-07, video 9: the if-then part felt rushed): the practical
  tool of a video gets its own beat: each step one by one, why it works (from the source), and a story scene where the
  character uses it and it works. Judge this in the editor review; at least ~45 s of airtime for the method.
- **Related findings, briefly and carefully** (owner, 2026-12-11, phones in video 5: "یه جوری اضافه کن که بگه اینم هست
  ولی موضوع اصلی ویدیو رو خراب نکنه"): when the viewer will expect a related factor (e.g. phones), add 1–2 sentences
  from sources read in full, in careful words ("seem to play a part", "in several studies"), never "addiction" unless the
  source says so, and go straight back to the main angle.
- **Speed check before recording** (owner, 2026-12-11, video 5 at 1.2 sounded fast; "۱.۱۵ خوب بود"): the target is
  ~175–178 words per minute *measured*, not a fixed tempo; the same tempo gives different speeds per script and take.
  Before a full recording, send short clips at 2–3 tempos with their wpm; set `narration_tempo` per video.
- **Show the full script before recording**, with changed lines marked ★ NEW, so the owner reads it in context.
- **Refresh before release** (owner, 2026-12-11, video 5, after videos 3–4 got few views): an approved video that isn't
  public yet can be improved: search check, viewer title, metaphor + before/after thumbnails, broad tags, hook and
  research review. Keep the old approved version in `approved_v1_*/`, re-approve, and tell the owner to replace the
  scheduled upload (YouTube can't swap the file).
- **Missing cached segments** (container replaced): rebuild the unchanged raw segments from the approved audio (cut per
  segment, undo the tempo with `atempo`, write the alignment from the word timings) so only changed paragraphs cost credits.
- **Release spacing:** one long video a week (Saturday); the owner may upload early and schedule; that's fine.
  **At most one long video a week, and only from a winning Short** (owner, 2026-12-19: "الان که فقط شورتا دیده میشه ... ویدیوی لانگو هفته ای یه بار بیشتر نذاریم" → "آره ثبتش کن"; Shorts ~1,100 views and the only subs, long videos 30–300 impressions):
  a long video is made only from a Short that proved itself (stayed to watch ≥ 60% or brought subscribers); a week with no
  winning Short has no new long video, and the effort goes to Shorts. Long videos are kept (watch hours for monetization).

- **Rules from the animated-refresh branch (2026-12-13/14, merged 2026-12-19):**
  - **Research credits go in the description, not the narration** (owner, 2026-12-13: "اسم محققا و دانشگاه و تایتلو نگیم
    فقط بذاریمشون تو دیسکریپشن و تو ویدیو فقط بگیم ریسرچر"): narration says "researchers" / "a 2022 study of 162 adults",
    never names, universities, journals or paper titles; full citations + DOI in the description's Sources.
  - **Re-recorded lines too** (owner, 2026-12-13, video 8: a new line came out at 224 wpm vs ~180, "یه کم زیاد تند نیست؟"):
    after any partial re-record, measure the wpm of each new sentence against its neighbours; if > ~10% faster, slow just
    that part (atempo on the cut + scale its alignment), free, before sending the clip.
  - **Every UPLOAD_GUIDE says Age restriction: No** (owner had "Yes, restrict to over 18" selected, 2026-12-13; 18+ hides
    the video from recommendations and ads; our content never needs it).
  - Videos 6–9 and Shorts S4/S6/S7 were re-made as animations with `modules/motion_short.py` (per-scene cache,
    `render_scenes`); re-render those with their `stories/*_animated.py`. New work uses the engine and art direction above.

- **No uploads in the night** (owner, 2026-12-31: "انتشار ساعت دو شب اصلا ایده خوبی نبود"; 2027-01-02: "ساعت نصف شب دیگه اپلود نمیخوایم"):
  never propose a release between 23:00 and 10:00 NL time, whatever vidIQ's benchmark says. Long videos Saturday 19:00 NL, Shorts 19:30 NL,
  never both on the same day. Test: `tests/test_upload_guides.py`.

## Approved production choices
- Narrator: Annie K (`XW70ikSsadUbinwLMZ5w`), eleven_v3, emotion cues, tempo 1.2 from video 10 (owner, 2026-12-09: "از دفه دیگه ۱.۲۰ کافیه"). History: video 9
  at 1.15 (5:59), video 8 re-tempoed to 1.25 (6:16, approved "خوبه"); 0.95 earlier. Set `narration_tempo` in project.json; changing tempo later is free. Mastered −16 LUFS. ~3,000 credits per 8-min video.
- Character voices for dialogue (owner, 2026-12-19, video 9 test): Nora = Arabella (2 dB quieter: "یه کم بلند"),
  Jess = Jessica ("شاید همون a"), stranger = Chris; `config/characters.yaml`. In a script: `{jess}"Line."`
  (`modules/narration.py` speaks it in that voice; braces never show in subtitles). Narrator stays Annie K.
  **Every character has their own voice, without being asked** (owner, 2026-12-19: "آدمای مختلفو با صدای مختلف ضبط
  میکنی دیگه. دیگه لازم نیست بگم که؟"): all dialogue in a character voice; never one voice for two characters, also
  across videos (recurring characters keep theirs); a new character gets a new voice from short samples first.
- Visuals: original flat illustrations drawn with `modules/illustration_kit.py` (one `stories/<video>.py` per
  video, rendered with headless Chromium). In-video text: Nunito. Thumbnails: Anton, warm orange background,
  heavy dark outline, accent word in #E0552B (see `stories/why_we_say_im_fine_thumbnail.py`). Keep this style
  consistent across videos.
- To save usage: review illustrations as ONE contact sheet, not image by image.

## Workflow (per video)
1. Idea → `data/ideas/ideas.json`; `python main.py project new <id>`. **Packaging first:** write
   `responses/packaging.json` (3 titles, thumbnails A "safe" + B "bold but true", 3 hooks, opening scene,
   CTAs, why it works; template `config/templates/packaging.md`) and run `pipeline packaging <id>`.
2. Research: read sources, write `data/projects/<id>/research/research_report.json` (verified claims only);
   `python main.py pipeline research <id>`.
3. Script `scripts/script_v001.md` (format: see an existing project), `python main.py pipeline qc <id>`, then
   editor review JSON in `responses/editor_review.json` and `pipeline qc <id> --editor-review ...`.
   Run `pipeline compliance <id>` and fix issues. Run `pipeline retention <id>` (hook ≤ 45 words, question by
   0:40, research chunks ≤ 60 s, re-hook every ~90 s, no CTA before 1:00, no ending signals, a new image every
   ≤ 12 s) and `pipeline packaging <id>` again (title promise echoed in the first 45 s); fix or explain warnings. Send the script to the
   owner; wait for approval.
4. `pipeline approve-script <id> --by "Channel owner (approved in chat)"`; narrate with
   `ELEVENLABS_API_KEY=proxy-injected python main.py pipeline narrate <id> --approve-cost` (only after the owner
   approved the cost). Send `audio/narration.mp3`; flag names/heteronyms with timestamps.
5. Illustrations `stories/<id>.py`, add `<!-- image: illustrations/x.png -->` directives as a new script
   version (text unchanged), re-QC, re-approve with a note.
6. `responses/metadata.json`, then render: `Project(<id>).produce(aspect="16:9", final=True, thumbnail_image=..., thumbnail_subject=...)`
   in the background (20–40 min). Send a 720p preview (big files don't download on the iPhone app).
7. Before sending the preview: final QC must PASS (it includes the compliance check); mention any reviewed
   "major" compliance items to the owner. After owner approval: `pipeline approve-final`, `pipeline package`, write `UPLOAD_GUIDE.md`
   (include: end screen → a video that is **already public** by this video's release date, same pillar if one is,
   else the closest public one, plus a note to switch it later (owner, 2026-12-11: video 5 pointed to the unpublished ADHD video), pinned comment with one specific question, playlist;
   for Shorts: set the parent long video as "Related video").
8. Commit and push to the working branch after each step.

## Status
See `docs/STATUS.md` for what's published, scheduled and next.
