# Channel status (updated 2026-11-29)

## Videos
| # | Project | Title | State |
|---|---|---|---|
| 1 | people-who-never-ask-for-help | The Psychology of People Who Never Ask for Help | Published 2026-11-28 (thumbnail changed to "JUST ASK.") |
| S0 | test-alone-at-a-full-table | Alone at a Full Table (Short) | Published 2026-11-28 |
| S1 | short-never-ask-for-help | The Message She Kept Typing and Deleting (Short) | Scheduled 2026-11-29 19:30 NL |
| 2 | the-liking-gap | They Probably Liked You More Than You Think | Approved; planned Tue 2026-12-01 19:00 NL |
| 3 | why-we-say-im-fine | Why We Say "I'm Fine" When We're Not | Approved; planned Sat 2026-12-05 19:00 NL; thumbnail B (warm) recommended, A/B test optional |
| S3 | short-im-fine | She Said "I'm Fine" Three Times (Short) | Approved; planned Mon 2026-12-07 19:30 NL (after video 3) |

## Next
- Analyze video 1's Audience retention graph when the owner sends it (was still processing on 2026-11-28).
- Video 4: pick an idea. Candidates already proposed: "Why We Don't Reach Out to Old Friends" (Liu et al. 2023,
  JPSP) and "Why We Hold Back Compliments" (Kumar & Epley 2018; Zhao & Epley 2021). Backlog: "Why Starting Over
  Feels So Hard". Verify every source before writing.
- Optional later: Persian sister channel (reuse research/illustrations; test ElevenLabs Persian first);
  dashboard (Phase 5).
- Owner is measuring Claude Code usage per video: start a fresh session per video and keep it focused.

## Credits
- ElevenLabs: ~16k of ~127k monthly credits used (resets 2026-12-27; overage disabled).

## Environment
- Cloud environment "youtube-channel" (ElevenLabs key as a network secret; research hosts allowed).
- Working branch: `claude/human-side-youtube-system-amul11`. Media files are git-ignored (not in the repo);
  only text records are committed. A new container won't have old renders/audio.

## Backups in git
- The paid narrations (`audio/narration.mp3` of the three long videos) are committed as a backup, so a new
  session can rebuild audio/video without paying again (convert mp3 → wav, re-render). Illustrations are free
  to re-render from `stories/*.py`. Final MP4s are NOT in git (too big): the owner keeps the upload packages.
