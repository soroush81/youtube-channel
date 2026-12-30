# Writing standard — The Human Side (owner, 2026-12-19: "From now on, every script must meet this standard.")

Adopted from the owner's master prompt (elite psychology scriptwriter + retention strategist), merged with the
channel's own rules (CLAUDE.md). Where they differ, the channel rule wins and is noted here.

## The goal
Viewers stop scrolling, recognise themselves ("wait... that's exactly what I do"), get emotionally invested, learn
something genuinely valuable, and stay to the last second. Never generic, never a lecture, never robotic.
No clickbait: every curiosity gap pays off with real value.

## Retention engineering
- **First 5 s:** an uncomfortable truth, a surprising statement or a deeply relatable moment. Never scene-setting,
  never a greeting, never "in this video".
- **First 30 s:** one irresistible curiosity gap: the viewer feels the video holds an answer they want.
  Channel rule: the loop is SOFT, part of the story ("She just doesn't know it yet."), never "we promised".
- **Pattern interrupt every 20–40 s:** a new perspective, a surprising insight, an emotional shift, an unexpected
  example, a line of dialogue, a question. Checked by `pipeline retention` (`flat_run`).
- **Progressive revelation:** never explain everything early; reveal one layer at a time.
- **Payoff:** the ending delivers a satisfying psychological insight and echoes the hook.

## Psychological storytelling
- Never explain a concept: turn it into a human experience (the phone you pick up again 30 seconds later).
- Use everyday situations, the thoughts people rarely admit, emotional contradictions, concrete sensory detail,
  realistic fictional characters, metaphors that can be drawn.
- **Research = one surprising line inside the story** (owner, 2026-12-17/19): "Researchers followed young graduates
  for two years..." No researcher names, years or journal titles in the narration (sources stay in the description).
  A character beat right before or after every finding. One striking number at most per finding.
  Checked by `pipeline retention` (`researcher_named`).

## Structure (our section names)
| Master prompt | Our section | Notes |
|---|---|---|
| A. Psychological hook | `## HOOK` | ≤ 45 words; conflict/truth first line |
| B. Relatable conflict | `## HOOK` / `## SITUATION` | the viewer's own version of it, 2–3 lines |
| C. Curiosity gap | `## QUESTION` | by ~0:40; soft loop |
| D. Deeper psychology | `## INSIGHT` | ≤ ~30 s per chunk, back to the character |
| E. Story development | `## STORY` | scenes, dialogue, stakes; STORY/INSIGHT alternate |
| F. Pattern interrupts | everywhere | every 20–40 s |
| G. Big revelation | `## SHIFT` | the twist, around the midpoint |
| H. Emotional conclusion | `## REFLECTION` + `## CONCLUSION` | 3 small takeaways, then the story lands |
| I. Natural CTA | last paragraph | ONE story-tied follow line (fresh wording from this story; NOT the stock "If you've ever..., this channel is for you"), then the end-screen hand-off. Never mid-emotion, never generic "follow for more". |

Shorts: pure story, no research block (`config/templates/short.md`).

## Style
Conversational, warm, emotionally intelligent, cinematic. Short and medium sentences, varied rhythm. Plain American
English, no jargon, no filler, no repeated explanations. Avoid AI tells: "In today's fast-paced world", "Let's dive
in", "But here's the thing" every minute, stacked rhetorical questions, "journey", "unlock", "delve".

## Animation-first
Every important insight must be a drawable scene: a symbolic metaphor (a dream bubble that pops), an expressive
character, an inner-thought sequence, a dreamlike image, a conscious/unconscious contrast, an environment change.
Write a `<!-- visual: ... -->` above each paragraph. Animation engine: `modules/svg_anim.py`.

## Accuracy (non-negotiable, unchanged)
Only claims read in a primary source, tagged [S#]. Evidence vs interpretation kept apart ("One way to see it...").
No diagnosing viewers, no oversimplified conditions, accuracy over sensation.

## Self-critique before sending (rewrite any weak section)
Would a stranger to the topic want to watch? Does the opening stop a scroll? Does every section give a reason to
continue? Any boring, repeated or unnecessary paragraph? Does the story keep moving? Are the insights genuinely
interesting? Does the ending deliver the opening's promise? Is it one journey, not a list of facts?

## Deliverable per video: `responses/script_brief.md` (with the script)
1. Three alternative hooks. 2. The recommended hook and why it works. 3. The full script (`scripts/script_v00N.md`).
4. Visual/animation idea per major scene. 5. Emotional and narrative transitions. 6. Sound design and music mood
(channel rule: original or licence-free only, no third-party music). 7. Estimated duration. 8. Retention analysis:
strongest hook, main curiosity gap, emotional turning points, most surprising revelation, likely drop-off moments
and how they were fixed, the strongest ending. 9. Three title options (viewer-naming, search words, honest).
`pipeline retention` warns if the brief is missing.
