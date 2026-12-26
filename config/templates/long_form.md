# Long-form script template — The Human Side (~4.5–6 minutes, ~800–1,050 words)

**Read `config/templates/writing_standard.md` first: it is the standard every script must meet (owner, 2026-12-19).**

Write an ORIGINAL narration script in the format below. Use the channel profile, the idea,
the research report, and the American English style guide that follow this template.

## Required sections (in this order; retention framework v2, Dec 2026)
Our own data (video 1): a third of viewers left in the first 15 s, and a second drop came in a long
research block. So the question comes earlier and research never runs more than ~60 s without the story.

| Section | Purpose | Length |
|---|---|---|
| `## HOOK` | Open inside a specific human moment with a tension. No greeting, no "in this video". | ≤ 15 s (≤ 45 words) |
| `## QUESTION` | The promise: name the question in the viewer's words AND hint that the answer is surprising ("...and the research says she's wrong, in a good way"). Must start by ~0:40. | 10–25 s |
| `## SITUATION` | Widen it to the viewer's life ("Maybe you know this evening"). Short. | 30–60 s |
| `## STORY` | Scenes, dialogue, stakes, a turning point; a pattern interrupt every 20–40 s. | ~2 min total |
| `## INSIGHT` | The research as surprising one-liners inside the story, chunks of ≤ ~30 s (≤ 90 words). No researcher names. Every claim gets [S#]. After each chunk, return to a character. | ~1.5 min total |
| `## SHIFT` | The perspective shift: what the viewer may see differently now. Place a twist or "here's the surprising part" around the midpoint. | 60–90 s |
| `## REFLECTION` | 3 small, gentle takeaways. Invite, don't instruct. Don't announce the ending ("so, to wrap up"). | 60–90 s |
| `## CONCLUSION` | Return to the opening moment; end on one memorable line. Then ONE story-tied follow line (fresh wording from this story; NOT the stock "If you've ever..., this channel is for you") and one sentence pointing to the next story (end screen). | 20–40 s |

**Before writing:** the packaging brief (`config/templates/packaging.md`) is done and the title/thumbnail
promise is fixed. The HOOK + QUESTION must confirm that promise within ~45 s (checked by `pipeline packaging`).

**Retention techniques we use (pick, don't stack all):**
- **Soft open loop:** plant something unresolved early, inside the story ("She just doesn't know it yet."), and pay
  it off by echoing the hook's words. Never "we'll come back to it", "as promised", "remember ... from the beginning".
- **Two heads:** show the same moment from the other person's side; the gap between them is the payoff.
- **Prediction prompt:** before a finding, ask the viewer to guess ("How many people do you think noticed?").
  Only with a verified number to reveal.
- **Story/science sandwich:** story beat → ≤ 30 s research → back to the character, changed by what we learned.
- **Midpoint turn (~2:30):** a fact or event that flips what the character believed.
- **Pattern breaks:** a new illustration every ≤ 12 s; key words on screen; a [PAUSE] before big lines.
- **No ending signals:** never "in conclusion", "to wrap up", "before you go". The last line hands over to the
  next story (end screen).
- **CTA:** no subscribe/like ask before 1:00 and never mid-emotion; the only ask is the story-tied follow line at the end.

Pattern interrupt every 20–40 s; re-hook at least every ~90 s after minute 2: a question, a turn in the story, or an open loop
("we'll come back to that message"). Check with `python main.py pipeline retention <id>` (warnings only).

## Format rules
- Front matter: `title`, `format: long`, `video_id`, `idea_id`.
- One blank line between paragraphs. Each paragraph ≤ 110 words (one narration segment).
- Optional visual direction above a paragraph: `<!-- visual: slow push-in on a kitchen table at dawn -->`
- Intentional silence on its own line: `[PAUSE 1.5]` — use 3–6 times in the whole script.
- Source tags right after the claim they support: `... feels like physical pain. [S2]`
- Never invent studies, numbers, names, or quotes. If the research report lacks support, write it as interpretation ("One way to understand this…") or leave it out.
- Characters are fictional composites unless the research report documents a real case. Do not imply a fictional story is real.

## Skeleton
```
---
title: <working title>
format: long
video_id: <slug>
idea_id: <idea id>
---

## HOOK
<!-- visual: ... -->
<15–40 words: a person, a place, a small action, a tension>

[PAUSE 1.2]

## QUESTION
<the question in the viewer's words + a hint that the answer is surprising>

## SITUATION
...
```
