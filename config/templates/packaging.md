# Packaging brief: decide the click BEFORE writing the script

Save as `data/projects/<id>/responses/packaging.json`, check with `python main.py pipeline packaging <id>`
(rules: `config/packaging_rules.yaml`). Packaging comes first because the script must deliver exactly what
the title and thumbnail promise, in the first 45 seconds.

## The two questions every package answers
1. **Click reason:** why would a tired person scrolling at 11 p.m. tap THIS? (a feeling they recognize + a gap
   they want closed)
2. **Watch reason:** why do they stay past 0:30? (the promise is confirmed fast, and a story starts that they
   need to see finish)

## Title (write ≥ 3, pick 1)
- The viewer's experience in their own words + a curiosity gap. ≤ 50 characters is best, 60 max.
- Proven shapes (vidIQ 2026-12-01): "Nobody [X] As Much As You Think", "Why You Can't Stop [X]",
  "The Psychology of People Who [X]", "[Feeling], and Why It's Wrong" / "...More Than You Think".
- One title for **browse** (emotion, curiosity); research term in brackets only if it has **search** demand.
- Never: "dark psychology", "rare traits", "shocking", famous-name bait, promises the video can't keep.

## Thumbnails (2 for Test & Compare)
- **A "safe":** the scene/concept, clear and warm.
- **B "bold but true":** ONE big face with ONE strong emotion, ≤ 4 words that ANSWER or SHARPEN the question
  (example video 2: "Was I weird?" → "YOU WEREN'T."). Must be true in the video.
- Text adds to the title, never repeats it. Readable at phone size (test at 320 px wide).
- Channel style: Anton, heavy dark outline, accent word #E0552B, warm background, our characters.

## Hooks (write 3, pick 1; ≤ 45 words, ≤ 15 s)
Hook types that fit our channel:
1. **The moment:** drop into a specific, slightly embarrassing moment ("Maya walks into the meeting and
   realizes there's coffee down her shirt.")
2. **The mirror:** say the viewer's private thought out loud ("You've replayed it all day. Everyone saw.")
3. **The contradiction:** the belief vs what really happened ("She was sure the whole room noticed. Later,
   when someone asked, almost nobody had.") Only with a verified finding behind it.
4. **The two heads:** the same moment from two people ("He was dying of embarrassment. She didn't notice.")

## Opening scene (first 30 s, shot by shot)
| Time | Visual (illustration) | Line | Job |
|---|---|---|---|
| 0:00–0:03 | Character mid-moment, face visible | first line of hook | stop the scroll |
| 0:03–0:12 | the detail that hurts (close-up) | tension | make it specific |
| 0:12–0:25 | the question on screen (Nunito key text) | the promise | say what they'll get |
| 0:25–0:30 | cut back to the character | "To understand why, let's go back to…" | start the story loop |

## CTAs
- No subscribe/like ask before 1:00. One soft ask right after the biggest insight lands ("If this changed how
  you see it, this channel is all stories like this one.").
- Pinned comment: ONE specific question ("When did you last feel everyone was looking?").
- Last line hands over to the end-screen video in the same pillar ("Maya's friend has the opposite problem.
  Her story is right here.").

## JSON format
```json
{
  "concept": "one sentence",
  "pillar": "misjudging-others",
  "viewer_promise": "what the viewer will understand by the end",
  "titles": [{"text": "...", "type": "browse"}, {"text": "...", "type": "search"}, {"text": "...", "type": "browse"}],
  "chosen_title": "...",
  "thumbnails": [{"id": "A", "variant": "safe", "text": "...", "concept": "..."},
                 {"id": "B", "variant": "bold", "text": "...", "concept": "..."}],
  "hooks": ["...", "...", "..."],
  "chosen_hook": 0,
  "opening_scene": [{"t": "0:00-0:03", "visual": "...", "line": "...", "job": "..."}],
  "ctas": {"soft_subscribe_at": "after the insight, ~5:00", "pinned_comment": "...", "end_screen": "..."},
  "why_it_works": {"click": "...", "watch": "...", "evidence": "vidIQ data or 'untested'"},
  "risks": ["..."]
}
```
