# Channel status (updated 2026-12-20; all branches merged into claude/magical-carson-scm4fh)

- **Short `short-doing-nothing` (2026-12-30, "Why You Feel Guilty Doing Nothing"):** script, recording (375 credits, 66.5 s) and storyboard v2 approved ("خوبه"); full animation in
  `stories/doing_nothing_short.py` (33 shots, one clip per paragraph, script v004 = image directives only); final QC PASS, approved (2026-12-30: asked for title, description and tags), upload package ready; proposed Tue 12 January 2027, 19:30 NL.
- **Short `short-nothing-important` (2026-12-30):** art direction and palette approved by the owner. Script v003, 17 animated scenes, original sound bed and a captioned
  preview without voices are done (`stories/nothing_important_short.py`; plan and QC in `responses/`). Script v004 (v003 words, longer pauses) and second visual polish done. Recorded (Annie, Danielle, Julie as Mom; 76 s, 431 credits). Audio approved ("خوبه"). Final video rendered with real timing, QC PASS (76 s). **Uploaded by the owner, scheduled for Thu 7 Jan 2027** (proposed hour 19:30 NL) ("اپلود کردمش برا هفت ژانویه"). Open: pin the comment on 7 Jan, numbers on 10 Jan, title search check. After the
  recording, re-render: scenes take their timing from `audio/manifest.json`.

## Videos
Owner (2026-12-05): all videos before video 7 are already uploaded/scheduled ("همه رو گذاشتم تا حالا"). Finished videos from now on: `exports/library/NN_<id>/` (small mp4 committed).

| # | Project | Title | State |
|---|---|---|---|
| 1 | people-who-never-ask-for-help | The Psychology of People Who Never Ask for Help | Published 2026-11-28 (thumbnail changed to "JUST ASK.") |
| S0 | test-alone-at-a-full-table | Alone at a Full Table (Short) | Published 2026-11-28 |
| S1 | short-never-ask-for-help | The Message She Kept Typing and Deleting (Short) | Scheduled 2026-11-29 19:30 NL |
| 2 | the-liking-gap | They Probably Liked You More Than You Think | Approved; planned Tue 2026-12-01 19:00 NL; A/B test: A (split, THEY LIKED YOU.) vs B (new 2026-12-01, Sam + "Was I weird?" → YOU WEREN'T., `render_b()` in stories/the_liking_gap_thumbnail.py) |
| S2 | short-liking-gap | He Was Sure She Didn't Like Him (Short) | Approved 2026-11-30; upload package ready; proposed Thu 2026-12-03 19:30 NL (after video 2) |
| 3 | why-we-say-im-fine | Why We Say "I'm Fine" When We're Not | Published 2026-12-05 19:00 NL (day 1: 61 impressions, CTR 6.6%, 8 views, AVD ~2:00); thumbnail B (warm) recommended, A/B test optional; new D ("I'm fine!" / SHE'S NOT., bold but true) made 2026-12-05 for Test & Compare (`thumbnail_d()`) |
| S3 | short-im-fine | She Said "I'm Fine" Three Times (Short) | Published by owner 2026-12-06 (earlier than planned Mon 12-07) |
| S3b | short-im-fine-2 | She Called Her Friend Brave. Then Judged Herself. (Short) | Approved 2026-12-06 ("اگه تو‌میگی خوبه اوکیه"); upload package ready; planned Mon 2026-12-07 19:30 NL; `stories/im_fine_short2.py` |
| S4 | short-reach-out | She Almost Texted Her. Her Friend Almost Did Too. (Short) | Approved 2026-12-09 ("برای ویدیوی ۴ شورت بذار"); 20 tags; upload package ready; proposed Fri 2026-12-11 19:30 NL (after video 4) |
| S4-anim | short-reach-out-animated | She Typed It, Then Deleted It (animated Short) | Approved 2026-12-13 ("عالی بود این بده"); first ANIMATED Short (made in a session that didn't see the S4 above); upload package ready; owner decides if/when to post |
| 5 | why-we-stay-up-late | Psychology of People Who Stay Up Late (Even When Tired) | Public 2026-12-12. 2026-12-13: new bright thumbnail style test E/F/G (Test & Compare); Refreshed before release and re-approved 2026-12-11 ("خیلی خوب شد"): v005 script (soft hook, Lena beats in research, careful phone line S5–S7), tempo 1.15, 6:38, 23 tags; library exports/library/05_why-we-stay-up-late; owner replaces the old scheduled upload; Sat 2026-12-12 19:00 NL; thumbnail D (before/after, STILL UP?) main, C (metaphor, JUST ONE MORE.) test; old v1 in approved_v1_tempo0.95/ |
| S5 | short-stay-up-late | Why She's Still Awake at 1:14 A.M. (Short) | Approved 2026-11-30; upload package ready; proposed Mon 2026-12-14 19:30 NL (after video 5)  (v2 with new cold open made 2026-12-07; owner preferred v1: "نه والا قبلیا بهترم بود") |
| 6 | spotlight-effect | Why You Think Everyone Saw Your Mistake (Spotlight Effect) (was: Nobody Noticed As Much As You Think) | **Re-made fully ANIMATED 2026-12-13** (`stories/spotlight_effect_animated.py`, 39 scenes, narration x1.2 = 6:25, animated Subscribe button) and re-approved ("خیلی خوب شده"); final QC PASS; 20 tags; library exports/library/06_spotlight-effect; owner replaces the old scheduled upload; Sat 2026-12-19 19:00 NL; bright thumbnails K (MOST DIDN'T NOTICE.) main, J (EVERYONE SAW?) test; old v1 (stills, 7:40) in approved_v1_stills/ Also (other branch) 2026-12-15: thumbnails O (ChatGPT, main) + N (kit, test), exports/thumbnails_bright. 2026-12-19: 3 AI thumbnails (FLUX) in thumbnails/ai, owner to pick. |
| S6 | short-spotlight | She Was Sure Everyone Saw the Stain (Short) | Approved 2026-12-05 ("خوبه"); upload package ready; planned Mon 2026-12-21 19:30 NL (after video 6); `stories/spotlight_short.py`  (v2 cold open not used; owner preferred v1) |
| S6-anim | short-spotlight-animated | She Was Sure Everyone Saw the Stain (Short, animated) | Approved 2026-12-13 ("عالیه، تأیید میکنم"); final QC PASS; 69 s; REPLACES the stills S6 on Mon 2026-12-21 19:30 NL; package `data/projects/short-spotlight-animated/exports/upload_package/`; `stories/spotlight_short_animated.py` |
| 7 | why-we-imagine-fake-scenarios | Why You Can't Stop Imagining Fake Scenarios (Psychology) | **Re-made fully ANIMATED 2026-12-13** (`stories/fake_scenarios_animated.py`, 37 scenes, narration x1.2 = 6:33, animated Subscribe button) and re-approved ("ویدیوی هفت اوکیه"); final QC PASS; 23 tags; library exports/library/07_why-we-imagine-fake-scenarios; owner replaces any old upload; proposed Sat 2026-12-26 19:00 NL; bright thumbnails L (I WON. (IN MY HEAD)) main, M (IT WENT FINE.) test; old v1 (stills) in approved_v1_stills/ 2026-12-19: 3 AI thumbnails (FLUX) in thumbnails/ai, owner to pick. |
| S7-anim | short-fake-scenarios-animated | He Won the Argument. It Never Happened. (Short, animated) | **v2 with spoken + on-screen follow line at the end approved 2026-12-19 ("اوکیه، پکیج آپلود رو آماده کن"): upload `short-fake-scenarios-animated_v2_9x16.mp4` (74.6 s, 28 credits); v1 kept in upload_package/approved_v1/.** v1: Approved 2026-12-14 ("اوکیه"); final QC PASS; 72 s; cut from video 7 (zero TTS); proposed Mon 2026-12-28 19:30 NL (after video 7); package `data/projects/short-fake-scenarios-animated/exports/upload_package/`; `stories/fake_scenarios_short_animated.py` |
| 8 | adhd-just-focus | Why Some People Can't "Just Focus" (Adult ADHD) (was: Why "Just Focus" Doesn't Work (ADHD)) | **Re-made fully ANIMATED 2026-12-13** (`stories/adhd_just_focus_animated.py`, 37 scenes, tempo 1.25, 6:28; script v005 with a soft CTA line + animated Subscribe button, p27 re-recorded 216 credits and slowed, option B) and re-approved ("عالیه، تأیید میکنم، N اصلی باشه"); final QC PASS; 25 tags; library exports/library/08_adhd-just-focus; owner replaces any old upload; proposed Sat 2027-01-02 19:00 NL; bright violet thumbnails N (NOT LAZY.) main, O (IT TOOK ONE LINE.) test; old v1 in approved_v1_stills/ |
| S8-anim | short-adhd-just-focus | It Was a Five-Minute Email. It Took All Day. (Short, animated) | Final approved 2026-12-19 ("آره ثبتش کن، پکیج شورت هم بساز"); v3, 70 s, new art direction (rig v4), Ellie = Sarah, Ben = Will, closing line points to video 8 (option C); final QC PASS; 496 credits total (voices 346 + closing line 150); package `data/projects/short-adhd-just-focus/exports/upload_package/`; proposed Mon 2027-01-04 19:30 NL; Related video = video 8; `stories/adhd_short.py` |
| 9 | positive-thinking | Why Positive Thinking Doesn't Work (And What Does) | Animated refresh approved 2026-12-19 (\"خوبه\"): 5:03, tempo 1.25, character voices; replaces the old upload (owner deletes old, uploads new); library exports/library/09_positive-thinking; proposed Sat 2027-01-02 19:00 NL; thumbnail G main, I test (The earlier animated version approved 2026-12-14, title 'Why You Keep Dreaming but Never Start', thumbnail P STUCK IN THE DREAM, is in git at commit d1871a3; 2026-12-19 AI thumbnails in thumbnails/ai were made for that title.) |
| Sk | short-k | When He Replies "k" (Short) | Final approved 2026-12-16 ("خوبه"); first animated story Short (new channel model); upload package ready; proposed Fri 2026-12-18 19:30 NL; Related video: video 2 now, video 7 once public |
| Sf | short-waiting-for-friday | Why Your Year Went By So Fast (Short) | Script v001 approved ("اره خوبه"), recorded 382 credits; audio v1 approved ("خوبه بساز"); final QC PASS (67 s, 1080x1920); **approved ("خوبه")**, upload package ready; **published by the owner Mon 28 Dec 2026** (no subscribe line), Related video: time-speeds-up |
| Sr | short-add-the-rain | Why Your New Year's Goal Never Gets Past Day One | Narration (290 credits, 46 s) approved 2026-12-29 ("اره"); animated, final QC PASS (1080x1920), final approved 2026-12-29 ("عالی"), upload package ready. Related video: positive-thinking (must be public first); proposed Tue 5 Jan 2027 19:30 NL |
| Sp | short-owen-paints | Why You Stopped Doing What You Loved (Short) | Script v001 approved ("آره عالی"), recorded 428 credits, 70.4 s; audio v1 approved ("عالی"); animated, final QC PASS (70 s, 1080x1920); **approved 2026-12-27 ("عالی این نسخه کاملشه؟")**, upload package ready; proposed Mon 28 Dec 19:30 NL (owner uploads); **v2 with a subscribe line (script v003, 17 credits, 73.6 s) approved 2026-12-28 ("آره"), upload package updated; goes out Thu 31 Dec 02:00 NL**; the version without it is in exports/approved_v1_no_subscribe |
| Sp | short-owen-dogs | Why One Compliment Can Ruin Your Hobby (Short) | **Dropped by the owner 2026-12-26, do not upload** (replaced by short-owen-paints); final render QC PASS (65 s, 0 new credits); old plan: then package + UPLOAD_GUIDE. Parent long video `why-we-avoid-what-we-love` recorded, paused until this Short's numbers |
| Sp | short-phone-check | Why You Keep Checking Your Phone for No Reason (Short) | **Final approved 2026-12-20 ("خوبه")**: v3 Alex animation (script v003/v004 from the owner's ChatGPT draft, follow line option A), 64 s, final QC PASS; 832 credits total (v1 382 + v3 450); package `data/projects/short-phone-check/exports/upload_package/` + UPLOAD_GUIDE; proposed Wed 2026-12-23 19:30 NL; standalone (no related video); `stories/phone_check_short_v3.py`; v1 (Nora) kept in approved_v1_nora_export/ |
| 10 | time-speeds-up | Why Time Speeds Up as You Get Older | Final approved 2026-12-19 ("برای این انیمیش تا همین حد کیفیت خوبه"): 4:49, first video in the new art direction (rig v4 + WARM CINEMATIC MODERN, 2x render); library exports/library/10_time-speeds-up; proposed Sat 2026-12-26 19:00 NL (video 7 would move a week, owner to confirm); thumbnail metaphor main, emotion test |
| 11 | psychology-of-overthinking | Psychology of People Who Overthink (TEST video, PsychToons lesson) | Final approved 2026-12-25 ("اوکیه، دو تا نکته رو درست کن و بسته رو آماده کن"): 8:33, 51 animated scenes (`stories/overthinking_anim.py`), narration 3,625 credits; library exports/library/11_psychology-of-overthinking; proposed Sat 2027-01-16 19:00 NL; thumbnail plain-white main (owner pick), AI navy test; compare results after 7 days |
| 12 | people-who-prefer-being-single | Why You Feel Relieved When a Good Date Ends | Final approved 2027-01-02 ("اره"): 6:14, 72 animated shots (`stories/single_life_v11_film.py`), no music, final QC PASS; library exports/library/12_people-who-prefer-being-single; proposed Sat 2027-01-09 19:00 NL (owner to confirm); companion Short still to pitch |
| 4 | why-we-dont-reach-out | Why We Don't Reach Out to Old Friends | Approved 2026-11-29; proposed Tue 2026-12-08 19:00 NL (to confirm); thumbnail A (before/after, THEY'D LOVE IT.) main, B (SEND IT.) for A/B test |

## Next
- **Video 7 = "Why You Can't Stop Imagining Fake Scenarios"** (idea `why-we-imagine-fake-scenarios`, concept 2 in
  `docs/strategy/CONCEPTS_2026-12.md`). Owner agreed 2026-12-05 ('خوبه'). DONE 2026-12-05: 3 sources read in full (Honeycutt 2015,
  Stawarczyk 2013, LaFreniere & Newman 2020); script + cost approved ('آره تأیید، بساز'); narrated 7:50; 55 illustrations;
  thumbnail B2 main / A test; final QC PASS; final approval ('خوبه، تأیید، پکیج آپلود رو آماده کن'); package + UPLOAD_GUIDE.md ready.
  **Owner's rule for this and every video: the script must never get boring; the story must not lose momentum.**
  Apply: story always moving; each research block ≤ ~30 s and straight back to the story; one open loop to the end
  (the real Friday conversation); 1–2 striking numbers max; a mid-video twist; no filler or repetition.
  Check with `pipeline retention` plus a separate "boring spots" read-through before sending to the owner.
- **Video 6 spotlight-effect (target Sat 19 Dec):** research verified 2026-12-01 from the owner's PDF (Gilovich,
  Medvec & Savitsky 2000). script_v002: QC READY_FOR_HUMAN_APPROVAL, compliance PASS, retention OK, packaging OK,
  ~7.6 min. Thumbnail B changed to "MOST DIDN'T NOTICE." (NOBODY SAW. was an overclaim). Owner approved script + cost 2026-12-01 ('Okay'). Narrated (7:40, audio QC PASS, mp3 committed as backup).
  Illustrations: 54 scenes in stories/spotlight_effect.py, script_v003 = v002 + 55 image directives (text identical,
  re-approved with note); QC/compliance/retention/packaging all pass. Owner: illustrations 'خوبه' (good). Final render done (7:40), final QC PASS (minor: auto thumbnail contrast, not
  used; we upload thumbnail_A/B.png). Owner final approval 2026-12-01 ('کوود', read as 'Good'); approve-final + package done; UPLOAD_GUIDE.md written.
  Planned Sat 19 Dec 19:00 NL. Short S6 done 2026-12-05 (Maya/Dev stain + Study 1); more Shorts from video 6 possible (zero TTS).
- **CTR/retention system (2026-12-01):** packaging-first step (`responses/packaging.json`, `pipeline packaging`),
  retention check now also flags early CTAs, ending signals, missing end hand-off and slow visual pacing.
  Six concepts in `docs/strategy/CONCEPTS_2026-12.md`.
- **Strategy v1 (2026-12-01):** `docs/strategy/GROWTH_PLAN.md`. Path to YPP = long-form watch hours + subs;
  lever = packaging + retention, not volume. New `pipeline retention <id>` check; long-form template v2
  (question by 0:40, story/science sandwich). Approved queue (videos 2–5) stays as is; framework applies from
  video 6. Ideas now carry a `pillar`; 6 new pillar ideas added (research still to verify).
- Owner confirmed (2026-12-01): "Saturday slot confirmed". Still to check: YPP thresholds for their country (Studio → Earn).
- **vidIQ competitor analysis done (2026-12-01):** `docs/analytics/2026-12-01_vidiq_competitors.md` (20 credits;
  110 left). Video 6 = spotlight effect (demand confirmed, title options in ideas.json). Short from video 4:
  two-perspective "both waiting to write" (a matching Short broke out). New idea: imagining fake scenarios.
- **ADHD idea (`adhd-just-focus`, status "later")**: owner wants it simple and non-clinical. Do NOT start it now; suggest it proactively when choosing video 6 or later (see notes in ideas.json).
- vidIQ connected (read-only use; 150 credits/month, 80 left, resets 2026-12-31; ask before spending). First analysis: `docs/analytics/2026-11-30_vidiq.md` (video 1 retention: big drop in first 15 s and at the second research block).
- Video 6: Spotlight effect (Gilovich, Medvec & Savitsky 2000, JPSP 78(2), 211-222): owner agreed in principle; verify the full text before writing. (Owner chose the trendier bedtime-procrastination topic for video 5.)
- Video 5 source note: Nauts et al. 2019 full text was pasted by the owner (T&F not reachable).
- Short from video 4: both friends waiting for the other to write (see competitor report), zero TTS cost.
- Video 4 source note: the APA site blocks automated access; the owner supplied the PDF.
- Persian sister channel: ON HOLD (owner, 2026-12-05: "فعلاً کانال فارسی رو بذاریم کنار").
  Reason: no ElevenLabs voice good enough. Tested on eleven_v3: Aylin, Hengameh, Meisam, Kasra ("خیلی بدن"),
  Annie K speaking Persian ("لهجه داره"). ~1,800 credits spent on tests (approved).
  Done so far: vidIQ check `docs/analytics/2026-12-05_persian_vidiq.md`; samples in `docs/persian/`.
  If revived: first video = bedtime procrastination (owner liked the modern style; topic choice was mine,
  owner preferred "I'm fine"), second = "خوبم". Options: a real human narrator, or retest when TTS improves.
- Optional later:
  dashboard (Phase 5).
- Owner is measuring Claude Code usage per video: start a fresh session per video and keep it focused.

## Credits
- ElevenLabs: ~25k of ~127k monthly credits used (incl. video 6, ~3,150) (resets 2026-12-27; overage disabled).

## Environment
- Cloud environment "youtube-channel" (ElevenLabs key as a network secret; research hosts allowed).
- Working branch: `claude/human-side-youtube-system-amul11`. Media files are git-ignored (not in the repo);
  only text records are committed. A new container won't have old renders/audio.

## Backups in git
- The paid narrations (`audio/narration.mp3` of the three long videos) are committed as a backup, so a new
  session can rebuild audio/video without paying again (convert mp3 → wav, re-render). Illustrations are free
  to re-render from `stories/*.py`. Final MP4s are NOT in git (too big): the owner keeps the upload packages.
