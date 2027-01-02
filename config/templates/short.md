# Shorts script template — The Human Side (45–60 seconds, ~120–170 words, 9:16)

**Read `config/templates/writing_standard.md` first (owner, 2026-12-19). Shorts are pure story (owner, 2026-12-16): no studies, numbers, researchers or charts; the insight is said inside the story, ideally by a character, and a twist proves it. Fully animated (`modules/svg_anim.py`). Model: `data/projects/short-k` (67% stayed, first Short with subscribers).**

A Short must be a complete experience: hook, one insight, one landing line. It is not a clip.

## Required sections
| Section | Purpose | Length |
|---|---|---|
| `## HOOK` | First 2 seconds must create curiosity through a specific moment or a surprising truth. | 1–2 sentences |
| `## STORY` | One everyday moment, escalating; the twist reframes everything. No research block. | 6–10 short paragraphs |
| `## CONCLUSION` | A line that reframes the hook, then ONE story-tied follow line (fresh wording from this story; NOT the stock "If you've ever..., this channel is for you"), agreed with the owner before recording. | 2–3 sentences |

## Rules
- Front matter: `title`, `format: short`, `video_id`, `idea_id`, optional `parent_video_id`.
- Sentences ≤ 16 words. No `[PAUSE]` longer than 0.8 s.
- No generic "Follow for more", no "Part 2", no clickbait. No visual follow card.

## Click and retention (Shorts)
- The first frame IS the thumbnail: a face mid-emotion + 1–4 words on screen. No logo, no intro.
- Something in the first picture is off (owner, 2027-01-02): real but unusual, clear without sound or text, and explained in the story.
  Draw 3 options, the owner picks one; save them in `responses/first_frames.json` (`options`: `picture`, `question`, `why_curious`, `answered_by`; `chosen`).
- One question from the first picture, answered only at the end. Something new every 3-5 s; cut every slow beat (owner, 2027-01-02).
- A topic everybody knows (not a small group's problem), with something strange about it (owner, 2027-01-02).
- First line in ≤ 1.5 s, written as a story line, not a lesson ("He was sure she hated him." not "Psychology
  fact:"). vidIQ 2026-12-01: two-person micro-stories ("2 years of 'Hey.' Then we both had the same idea.") win.
- Title = the story line (≤ 50 characters), no hashtag lists; at most #shorts + one topic tag.
- Loop: the last line should lead naturally back into the first, so a replay feels seamless.
- Set the parent long video as "Related video" in Studio.
