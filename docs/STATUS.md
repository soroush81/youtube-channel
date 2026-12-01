# Channel status (updated 2026-12-01)

## Videos
| # | Project | Title | State |
|---|---|---|---|
| 1 | people-who-never-ask-for-help | The Psychology of People Who Never Ask for Help | Published 2026-11-28 (thumbnail changed to "JUST ASK.") |
| S0 | test-alone-at-a-full-table | Alone at a Full Table (Short) | Published 2026-11-28 |
| S1 | short-never-ask-for-help | The Message She Kept Typing and Deleting (Short) | Scheduled 2026-11-29 19:30 NL |
| 2 | the-liking-gap | They Probably Liked You More Than You Think | Approved; planned Tue 2026-12-01 19:00 NL |
| S2 | short-liking-gap | He Was Sure She Didn't Like Him (Short) | Approved 2026-11-30; upload package ready; proposed Thu 2026-12-03 19:30 NL (after video 2) |
| 3 | why-we-say-im-fine | Why We Say "I'm Fine" When We're Not | Approved; planned Sat 2026-12-05 19:00 NL; thumbnail B (warm) recommended, A/B test optional |
| S3 | short-im-fine | She Said "I'm Fine" Three Times (Short) | Approved; planned Mon 2026-12-07 19:30 NL (after video 3) |
| 5 | why-we-stay-up-late | Revenge Bedtime Procrastination: Why We Stay Up Late | Approved 2026-11-30 ("Perfect"); upload package ready; proposed Sat 2026-12-12 19:00 NL (to confirm); thumbnail A (JUST ONE MORE.) |
| S5 | short-stay-up-late | Why She's Still Awake at 1:14 A.M. (Short) | Approved 2026-11-30; upload package ready; proposed Mon 2026-12-14 19:30 NL (after video 5) |
| 4 | why-we-dont-reach-out | Why We Don't Reach Out to Old Friends | Approved 2026-11-29; proposed Tue 2026-12-08 19:00 NL (to confirm); thumbnail A (before/after, THEY'D LOVE IT.) main, B (SEND IT.) for A/B test |

## Next
- **Strategy v1 (2026-12-01):** `docs/strategy/GROWTH_PLAN.md`. Path to YPP = long-form watch hours + subs;
  lever = packaging + retention, not volume. New `pipeline retention <id>` check; long-form template v2
  (question by 0:40, story/science sandwich). Approved queue (videos 2–5) stays as is; framework applies from
  video 6. Ideas now carry a `pillar`; 6 new pillar ideas added (research still to verify).
- Owner to confirm: Saturday 19:00 NL flagship slot from 19 Dec; Shorts Mon/Wed/Fri 19:30; YPP thresholds for
  their country (Studio → Earn); optional vidIQ competitor pass (ask before spending credits).
- **ADHD idea (`adhd-just-focus`, status "later")**: owner wants it simple and non-clinical. Do NOT start it now; suggest it proactively when choosing video 6 or later (see notes in ideas.json).
- vidIQ connected (read-only use; 150 credits/month, resets 2026-12-31; ask before spending). First analysis: `docs/analytics/2026-11-30_vidiq.md` (video 1 retention: big drop in first 15 s and at the second research block).
- Video 6: Spotlight effect (Gilovich, Medvec & Savitsky 2000, JPSP 78(2), 211-222): owner agreed in principle; verify the full text before writing. (Owner chose the trendier bedtime-procrastination topic for video 5.)
- Video 5 source note: Nauts et al. 2019 full text was pasted by the owner (T&F not reachable).
- Short from video 4 (e.g. the unsent message / reply scene), zero TTS cost.
- Video 4 source note: the APA site blocks automated access; the owner supplied the PDF.
- Optional later: Persian sister channel (reuse research/illustrations; test ElevenLabs Persian first);
  dashboard (Phase 5).
- Owner is measuring Claude Code usage per video: start a fresh session per video and keep it focused.

## Credits
- ElevenLabs: ~22k of ~127k monthly credits used (resets 2026-12-27; overage disabled).

## Environment
- Cloud environment "youtube-channel" (ElevenLabs key as a network secret; research hosts allowed).
- Working branch: `claude/human-side-youtube-system-amul11`. Media files are git-ignored (not in the repo);
  only text records are committed. A new container won't have old renders/audio.

## Backups in git
- The paid narrations (`audio/narration.mp3` of the three long videos) are committed as a backup, so a new
  session can rebuild audio/video without paying again (convert mp3 → wav, re-render). Illustrations are free
  to re-render from `stories/*.py`. Final MP4s are NOT in git (too big): the owner keeps the upload packages.
