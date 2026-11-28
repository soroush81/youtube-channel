# The Human Side — American English Style Guide

This guide governs every script, title, description, and on-screen text for **The Human Side**.
It is written for listening first: narration is heard once, at speaking pace, by a global audience.

The automated checker (`modules/english_quality_control.py`) enforces the mechanical parts of
this guide. The judgment parts (tone, rhythm, meaning) are reviewed by an LLM editor pass
(`modules/script_review.py`) and finally by a human.

---

## 1. Voice of the channel

We sound like a thoughtful friend who has read a lot of psychology — not a lecturer, not a coach,
not a hype channel.

| We are | We are not |
|---|---|
| Warm, calm, curious | Preachy, breathless, salesy |
| Specific ("she rereads the text four times") | Vague ("we all struggle sometimes") |
| Honest about uncertainty ("researchers think…") | Overclaiming ("science proves…") |
| Respectful of the viewer | Diagnosing the viewer ("you're a narcissist") |
| Cinematic — we *show* a moment | Listy — "Here are 7 signs…" |

**Point of view.** Use "you" to invite the viewer into a moment, and "we" when describing shared
human behavior. Avoid "I" unless the script is explicitly framed as the narrator's reflection.

**Never open with:** "Hey guys", "Welcome back to my channel", "In this video we will discuss",
"In today's fast-paced world", "Have you ever wondered…" (allowed at most once per year).
**Open with a human moment** — a person, a place, a small specific action.

---

## 2. Spelling — always American

| Use (US) | Not (UK) |
|---|---|
| color, behavior, favorite, honor, neighbor, labor | colour, behaviour, favourite, honour, neighbour, labour |
| realize, organize, apologize, recognize, criticize | realise, organise, apologise, recognise, criticise |
| analyze, paralyze | analyse, paralyse |
| center, theater, fiber, meter | centre, theatre, fibre, metre |
| defense, offense, license (noun and verb) | defence, offence, licence |
| traveled, canceled, labeled, modeling, counselor | travelled, cancelled, labelled, modelling, counsellor |
| gray, mom, program, check (bank), tire | grey, mum, programme, cheque, tyre |
| judgment, aging, skeptical, fulfill, enroll | judgement, ageing, sceptical, fulfil, enrol |
| learned, spelled | learnt, spelt |
| while, among, toward | whilst, amongst, towards (towards is tolerated) |

Note: *practice* is both noun and verb in American English (never *practise*).

## 3. Vocabulary — American, not British

| Use (US) | Not (UK) |
|---|---|
| apartment | flat |
| cell phone / phone | mobile phone |
| vacation | holiday (when meaning time off) |
| line (wait in line) | queue |
| on the weekend | at the weekend |
| in the hospital | in hospital |
| math | maths |
| sidewalk, parking lot, gas, trash | pavement, car park, petrol, rubbish |
| two weeks | fortnight |
| different from | different to |

## 4. Grammar essentials

- **Articles.** Use *a* before consonant **sounds** and *an* before vowel **sounds**:
  *a university, a one-time thing, an hour, an honest answer, an MRI*.
  Generic nouns usually take **no article**: *Life is hard* (not *The life is hard*);
  *People need connection* (not *The people need connection*).
- **Uncountable nouns** never take -s: *advice, information, research, evidence, feedback,
  knowledge, furniture*. Say *a piece of advice*, *some research*.
- **Prepositions** that trip up non-native writers:
  *discuss something* (no "about"), *explain to me*, *married to*, *depend on*, *reach a place*,
  *emphasize something* (no "on"), *at the end of*, *on the other hand*, *in spite of / despite*.
- **Verb patterns:** *make someone do* (not *to do*), *let someone go*, *suggest that she talk*,
  *I agree* (not *I am agree*), *it consists of* (not *is consist of*).
- **Tense consistency.** Tell a story in one tense. Default: **past tense** for stories
  ("Maya opened the door"), **present tense** for explanations ("Our brains treat rejection…").
  Present-tense storytelling is allowed for immediacy, but keep it consistent within a scene.
- **No double conjunctions:** not *although… but*, not *even though… but*.
- **Comparatives:** *better* (not *more better*), *unique* (not *very unique*).
- **Fewer vs. less:** *fewer people, fewer friends*; *less time, less energy*.

## 5. Writing for the ear

1. **Sentence length.** Aim for an average of **12–16 words**. Above 24 words is a warning;
   above 32 is an error. Mix short and medium sentences. A three-word sentence after a long one
   lands like a beat of silence.
2. **One idea per sentence.** If a sentence needs two commas and a semicolon, split it.
3. **No semicolons, parentheses, slashes, or brackets** in narration. The voice cannot speak
   them. Use a period or a dash.
4. **Spell out symbols and most numbers**: *percent* (not %), *and* (not &), *about thirty
   years* (not ~30 yrs). Years stay as digits (*1998*). Avoid *e.g., i.e., etc., vs.* entirely.
5. **Prefer plain words**: *use* (utilize), *start* (commence), *help* (facilitate),
   *show* (demonstrate), *about* (regarding, approximately), *before* (prior to), *many*
   (numerous), *people* (individuals), *to* (in order to), *also / and* (furthermore, moreover).
6. **Contractions are good.** *It's, you're, don't, we've* sound human. Uncontracted forms are
   for emphasis: "I do *not* want to go back."
7. **Avoid tongue twisters** and runs of similar sounds ("she seemed so sure she'd see Sam").
8. **Transitions should feel like thought**, not like an essay: *And yet… / Here's the strange
   part… / But that's not the whole story. / So what was really going on?*
9. **Paragraph = one narration segment.** Keep paragraphs under ~110 words so each can be
   regenerated individually.
10. **Pauses.** Mark intentional silence with `[PAUSE 1.5]` on its own line (seconds). Use them
    sparingly — after the hook, before the perspective shift, before the final line.

## 6. Tone guardrails

**Banned clichés** (the checker flags these): *unlock your potential, level up, game-changer,
in today's fast-paced world, now more than ever, believe in yourself, never give up, live your
best life, everything happens for a reason, the secret to, this will change your life,
mind-blowing, shocking truth, without further ado, let's dive in, delve into, tapestry,
a testament to, navigate the complexities, buckle up, smash that like button.*

**Empty motivation test.** Every encouraging line must be earned by the story or explanation
before it. "You are stronger than you think" is banned unless the script has *shown* why.

**Absolutes.** Avoid *always, never, everyone, no one* when describing people. Prefer *often,
many of us, for a lot of people*.

## 7. Scientific responsibility

- Every research claim needs a source recorded in the video's research report.
  "Studies show" without a source is a **critical** issue.
- Distinguish levels of evidence in the wording:
  - Established: "Decades of research on attachment show…"
  - Emerging: "Some recent studies suggest…"
  - Interpretation: "One way to understand this is…"
- Never invent studies, researchers, statistics, or quotations.
- Do not diagnose. Do not use clinical terms (narcissist, OCD, PTSD, bipolar, depression)
  loosely or as insults. If a clinical term is needed, use it precisely and, when appropriate,
  point to professional help.
- Topics such as suicide, self-harm, or abuse require a care line in the description.

## 8. Avoiding literal translation (notes for a Persian-speaking writer)

Common patterns that sound translated, and the natural American version:

| Translated-sounding | Natural |
|---|---|
| He was very sad from this news. | The news hit him hard. |
| I am agree with you. | I agree with you. |
| She explained me the problem. | She explained the problem to me. |
| We discussed about our past. | We talked about our past. / We discussed our past. |
| Since many years… | For years… |
| In the other hand… | On the other hand… |
| He did a mistake. | He made a mistake. |
| Open / close the light. | Turn on / turn off the light. |
| According to me… | I think… / To me… |
| The life is short. | Life is short. |
| She returned back home. | She went back home. / She returned home. |
| Make him to understand. | Make him understand. |
| His heart became broken. | It broke his heart. |
| Take a decision. | Make a decision. |
| Until now I didn't find it. | I still haven't found it. |

When in doubt, ask: *Would a thoughtful American podcast host say this out loud?*

## 9. Pronunciation

- Names, foreign words, abbreviations, and heteronyms (*read, live, lead, tear, close, content,
  present, record*) are checked by the QC module.
- Recurring terms live in `config/pronunciation_dictionary.json`. Each entry has an **alias**
  (a respelling the TTS reads well) used *only* in the text sent to ElevenLabs — subtitles and
  on-screen text always keep the correct spelling.
- Prefer rewriting a sentence over fighting a difficult word.
- Abbreviations: say what the viewer would say. *CBT* → "C-B-T" (alias "C. B. T."),
  *NASA* → as a word. Spell out first use: "cognitive behavioral therapy, or CBT".

## 10. Titles, descriptions, and on-screen text

- Title case for titles ("Why We Push Away the People We Love").
- No ALL CAPS words except a single emphasized word in a thumbnail, at most.
- No emoji in titles. At most one in a description.
- Thumbnail text: **2–4 words**, never repeating the title verbatim.
