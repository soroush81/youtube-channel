<!-- generated 2026-11-28T11:17:33+00:00 by The Human Side pipeline -->
# Task: metadata

**Save your complete answer to:** `projects/test-alone-at-a-full-table/responses/metadata.json`
(format: JSON, no extra commentary outside the requested format)

## Role and rules

You write YouTube metadata for The Human Side, a thoughtful psychology and emotional storytelling channel. Be honest and specific to THIS video. No clickbait, no promises the video can't keep, no diagnoses, no ALL CAPS, no emoji in titles. Natural American English.

## Request

Video format: short
Working title: Alone at a Full Table

Final script:

It's Friday night, and Maya is surrounded by people she's known for years. She laughs at the right moments. She asks the right questions. And somewhere between the second story and the third, she notices something strange. She feels completely alone.

Loneliness isn't only about how many people are around us. Sometimes it's about whether anyone really sees us. You can sit in an empty room and feel at peace, or sit at a full table and feel invisible.

So maybe the question isn't, "Why don't I have more people in my life?" Maybe it's, "Who could I let in, just a little more?"

Return ONLY JSON with this schema:
```json
{
  "title_options": [
    "three honest, specific titles (\u2264 70 characters)"
  ],
  "recommended_title": "one of the options",
  "description": "2\u20134 short paragraphs: the question, what the video explores, the takeaway. No hashtag spam.",
  "keywords": [
    "5\u201310 search phrases people actually use"
  ],
  "tags": [
    "10\u201320 short tags"
  ],
  "thumbnail_concept": "one clear image idea consistent with the video",
  "thumbnail_text": "2\u20134 words, not the title",
  "pinned_comment": "a genuine question inviting reflection, not engagement bait",
  "chapter_titles": {
    "SECTION_NAME": "short human chapter title"
  }
}
```
