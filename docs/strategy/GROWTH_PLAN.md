# Growth and monetization plan: The Human Side · Psychology Stories

Version 1, 2026-12-01. Based on: 1 published long video, 2 Shorts, 4 approved long videos in the queue,
the first vidIQ read (`docs/analytics/2026-11-30_vidiq.md`) and our production costs. The channel is 4 days
old, so most of this is a plan to test, not proven fact. Review it monthly (see section 10).

---

## 1. Goal and the honest math

### YouTube Partner Program thresholds
(As of my latest information; YouTube changes these and they vary by country. Check **YouTube Studio → Earn**
for the exact numbers in your region before planning around them.)

| Tier | Requirements | What it unlocks |
|---|---|---|
| Fan-funding tier (where available) | 500 subscribers + 3 public uploads in 90 days + **3,000** public watch hours in 12 months **or** 3M Shorts views in 90 days | Memberships, Super Thanks/Chat, Shopping |
| Full YPP | 1,000 subscribers + **4,000** public watch hours in 12 months **or** 10M Shorts views in 90 days | Ad revenue (long + Shorts) |

Watch time from the **Shorts feed does not count** toward the 4,000 hours. 10M Shorts views in 90 days is not
realistic for a research-based story channel. **Our path is long-form watch hours + subscribers.** Shorts are
for discovery and subscribers, not for watch hours.

### What 4,000 hours means for us
4,000 hours = 240,000 minutes of long-form watching.

| Average view duration | Long-form views needed |
|---|---|
| 2:08 (video 1 today) | ~112,000 |
| 3:00 | ~80,000 |
| 3:30 (target: ~40% of an 8.5-min video) | ~69,000 |

| Scenario (avg views per long video in its first months) | Hours per video at 3:00 AVD | Videos to reach 4,000 h |
|---|---|---|
| Slow: 500 | 25 | 160 (not reachable this way: we'd need to change something) |
| Base: 2,000 | 100 | 40 (~9–10 months at 1/week) |
| Good: 8,000 | 400 | 10 |

**Conclusion:** upload count is not the lever. **Views per video (packaging: title + thumbnail) and minutes per
view (retention)** are. One better video beats three average ones. That's why this plan spends most of its
effort on hooks, retention and packaging, and keeps the schedule at one flagship per week.

### Milestones (no dates promised; most new channels take 6–18 months)
1. **First signal (0–100 subs):** find which pillar, title style and thumbnail style get clicked.
2. **Traction (100–500 subs):** one video gets picked up by Suggested; double down on that pattern.
3. **Fan-funding tier (500 subs + 3,000 h)**, if available in your country.
4. **Full YPP (1,000 subs + 4,000 h).**

---

## 2. Niche, audience and competitors

### Niche
Psychology of everyday emotional and social life, told as one illustrated story per video. Demand is large
and evergreen (overthinking, loneliness, people-pleasing, procrastination, friendships), and the audience is
mostly in the US, UK, Canada, Australia: higher ad rates than most niches. Competition is high, so we only win
with a clear difference.

### Who we make it for ("the quiet overthinker")
22–40, US-first. Replays conversations at night, says "I'm fine", is "the strong one", stays up too late,
lost touch with friends. Not looking for therapy or "5 hacks"; wants to feel understood and a little lighter.
Watches at night and on the phone (so: big readable thumbnails, calm narration, captions on).

### Competitor landscape (types, from general knowledge; a vidIQ competitor pass would add numbers)
| Type | Typical example | Their strength | Their weakness = our opening |
|---|---|---|---|
| Animated psychology listicles | "7 signs you…" channels such as Psych2Go | Huge search volume, simple titles | Pop psychology, rarely cite sources, can feel generic |
| Illustrated essay channels | The School of Life | Emotional depth, trusted brand | Abstract, little new research, no recurring characters |
| Animated explainers | Sprouts-style concept videos | Clear, fast, educational | Cold; concept-first, not people-first |
| Therapist talking heads | licensed clinicians on camera | Authority, personal | Needs a face and credentials; clinical framing |
| "Dark psychology"/manipulation | many small channels | Clickbait gets clicks | Low trust, advertiser risk; we never go there |

### vidIQ data (2026-12-01, `docs/analytics/2026-12-01_vidiq_competitors.md`)
- Dozens of new faceless psychology channels launched in 2026; at least 3 describe themselves almost exactly
  like us. **Our difference must be visible on screen and in packaging**, not just in the About text:
  named recurring characters, researchers + year on screen, our "you're probably wrong, in a good way" payoff.
- Volume channels (30–57 long videos) average under 100 views: volume doesn't win.
- Small channels (200–300 subs) broke out 48–49× with titles like "The Psychology Of Overthinking" and
  "Why You Can't Stop Imagining Fake Scenarios". Spotlight-effect demand confirmed.
- Shorts reach in this space comes from relatable micro-stories (two people, one twist), not "psychology facts".

### Our position (the one sentence)
> **Illustrated stories about the small moments everyone has and nobody talks about, and the real research
> showing our minds misjudge them, usually in our favor.**

Why it's hard to copy: (1) verified primary research with honest limits, (2) recurring illustrated characters,
(3) a consistent warm "you're probably wrong, in a good way" payoff. Four of our first five videos already share
that payoff (help, liking gap, I'm fine, reaching out). That's our brand; lean into it.

---

## 3. Content pillars

**2026-12-30, owner's definition of the channel (wins over this section):** a psychology channel about people, their feelings and
behaviour, that helps viewers know themselves better and understand why they, and others, act the way they do. The "Share"
percentages below were Claude's own proposal of 2026-12-01, never agreed with the owner: **they no longer apply.** Pillars are only
labels to keep topics varied.

Every idea in `data/ideas/ideas.json` now has a `pillar` field (definitions in `config/channel_profile.yaml`).

| Pillar | Share | Promise to the viewer | Done / queued | Next ideas (in ideas.json) |
|---|---|---|---|---|
| **Misjudging others** ("They don't think what you think") | 50% | You're judged more kindly than you fear | Help, liking gap, reaching out | Spotlight effect, compliments, when conversations end |
| **What we don't say** (hidden feelings) | 20% | Your hidden feelings make sense | I'm fine | Vulnerability (beautiful mess) |
| **Working against ourselves** | 20% | Why you do the thing you don't want to | Staying up late | Avoiding what we love (rising search), ADHD "just focus" (later) |
| **Connection and change** | 10% | Relationships over time | (reaching out) | Talking to strangers, starting over |

Rule: never two videos from the same pillar in a row unless the first one clearly outperformed.
Every research claim must still be verified in the source before scripting; the ideas list names candidate
papers only.

---

## 4. Video formats

| Code | Format | Length | Frequency | Cost | Purpose |
|---|---|---|---|---|---|
| **A** | Flagship story (current format) | 8–9 min | max 1/week, only from a winning Short (2026-12-19) | ~3,000 TTS credits | Watch hours, subscribers, brand |
| **B** | Short cut from the flagship (`modules/short_excerpt.py`) | 30–60 s | 3/week | 0 TTS | Discovery, link to A |
| **C** | Stand-alone Short on one study (new narration) | 30–45 s | optional, from month 2 | ~300–500 credits | Test topics cheaply before a flagship |
| **D** | Story collection ("The Stories We Tell Ourselves, Vol. 1": 4–5 past stories + new connecting narration) | 30–45 min | monthly, from ~video 8 | ~500 credits for the bridges | Watch-hour engine for night viewing |
| **E** | Community posts (polls, "which story next?") | – | 2/week once unlocked | 0 | Engagement between uploads |

Notes on D: it must add something new (new intro, bridges, updated takeaways) so it doesn't look like a
re-upload. YouTube's "inauthentic/repetitive content" rules matter for YPP review, so keep collections to about
one per month and never more than ~10% of uploads.

Format C is also our cheapest **topic test**: if a stand-alone Short on a study does well, make it a flagship.

---

## 5. Packaging (title + thumbnail): the biggest lever

- **Title = the viewer's experience in their own words + a curiosity gap.** Good: "They Probably Liked You More
  Than You Think". Weak: "The Liking Gap Explained". Use the research term only as a secondary search hook
  ("…(The Spotlight Effect)").
- **Proven title shapes (vidIQ 2026-12-01):** "The Psychology of People Who [specific behavior]",
  "Why You Can't Stop [X]", "Nobody [X] As Much As You Think". Use them honestly; never "dark psychology",
  "rare traits" or famous-name bait.
- **Shorts titles are a story line**, not a lesson: "2 years of 'Hey.' Then we both had the same idea." beats
  "Psychology fact about friendship".
- **Mix search and browse.** Roughly one in three flagships targets a phrase people already search
  (e.g. "revenge bedtime procrastination", "spotlight effect"); check with vidIQ before titling.
- **Thumbnail:** one character, one clear emotion, 1–3 words in Anton (accent word #E0552B), readable at phone
  size. The words should add to the title, not repeat it.
- **Always make two thumbnails** and use Test & Compare in Studio (we already do this for videos 3 and 4).
- **Honesty rule stays:** the video must deliver what the title promises in the first minute.
- **Don't change a title in the first 48 h**; after 7 days, if CTR is far below the channel average, try the
  B title/thumbnail once.

---

## 6. Retention framework (from our own data)

Video 1: a third of viewers left in the first 15 seconds; viewers who stayed past 2 minutes mostly stayed; a
second drop came in the second research block (~5:20). Our five approved scripts all show the same pattern
(`python main.py pipeline retention <id>`): long hooks (51–79 words), the question arriving at 0:54–1:31, and
research runs of 1.5–4 minutes without a character.

**The framework (now in `config/templates/long_form.md` and checked by `pipeline retention`):**

| Time | Beat | Rule |
|---|---|---|
| 0:00–0:15 | **Hook** | One specific moment + tension, ≤ 45 words. First frame already shows the character. |
| by 0:40 | **Promise** | Say the question in the viewer's words and hint the answer is surprising. |
| 0:40–2:00 | **Situation + story setup** | Stakes for the character. "Maybe you know this evening." |
| 2:00–6:00 | **Story / science sandwich** | Research in chunks of ≤ 60 s, each followed by a return to the character. |
| every ~90 s | **Re-hook** | A question, a turn, or an open loop ("we'll come back to that message"). |
| ~4:30 | **Midpoint twist** | "Here's the surprising part…" |
| last 2 min | **3 small takeaways + return to the opening scene** | Never announce the ending; last line points to the next story. |

Visual pacing: a new illustration every 6–10 s; key words on screen (Nunito) for the research numbers.

**What to do with the approved queue (videos 2–5):** they're narrated and approved; re-narrating costs credits
and approval rounds, so leave them as they are. Apply the framework from **video 6**. The queue then becomes
an A/B comparison: if retention of video 6+ beats 2–5, the framework works.

**Targets** (our own targets, to adjust after 5 videos): 30-s retention ≥ 70%, average % viewed ≥ 35%,
browse CTR ≥ 5%.

---

## 7. Growth systems

1. **Shorts → long funnel.** Every Short gets the parent video set as **Related video** in Studio, and the
   pinned comment links the full story. Shorts go out Mon/Wed/Fri after the Saturday flagship.
2. **Binge path.** End screen: "best for viewer" + the next video in the same pillar. Last narration line
   points to it. Pillar playlists once a pillar has 3 videos; keep "The Stories We Tell Ourselves" as the
   series playlist.
3. **Recurring characters** (Nora, Sam, Jess, Lena…): occasional cameos reward returning viewers.
4. **Comment system.** One specific question in the video and in the pinned comment ("What's the message
   you never sent?"). Reply to every comment in the first 48 h. Good comments become future ideas.
5. **Idea scoring.** Each idea: pillar fit, search/rising demand (vidIQ), research availability (can we read the
   full paper?), emotional hook strength, evergreen score. Pick the highest; alternate pillars.
6. **Weekly analytics loop** (section 9). vidIQ budget: 150 credits/month → about 25/week for reads,
   the rest for keyword checks on the next titles. Always ask before spending.
7. **Optional, later:** post the same Shorts to TikTok/Instagram Reels (owner uploads manually); Persian
   sister channel reusing research and illustrations.

---

## 8. Monetization plan

| Stage | When | Revenue | Actions |
|---|---|---|---|
| 0 | Now → 500 subs | None | Focus only on retention + packaging. Write an honest About page (who makes this, how research is verified, AI narration disclosed). |
| 1 | Fan-funding tier (if available) | Memberships, Super Thanks | Light membership: early access + the source list and a printable "3 takeaways" card per video. |
| 2 | Full YPP | Ads (long + Shorts) | Keep videos 8+ min (mid-roll eligible at 8:00; place 1 mid-roll at a natural story break, not inside research). Keep advertiser-friendly rules. |
| 3 | After YPP | Products, affiliates, sponsors | (a) Digital products: illustrated journal prompts or "conversation cards" from our videos; (b) affiliate links to the books our research comes from; (c) sponsors only if they fit the brand and pass compliance (no promises of cures; mental-health apps vetted carefully). |

**YPP review risk to manage now:** reviewers check for original, non-repetitive content. AI narration is
allowed, but mass-produced, templated videos are not. We're protected by: one unique story per video, original
illustrations, verified research, human review and approval at every step. Keep it that way: no faceless
"content farm" volume, no near-duplicate titles, collections limited (format D).

---

## 9. Weekly execution schedule

The production pipeline runs **one week ahead** (we currently have a 2-week buffer: keep at least one
approved video in reserve for sick weeks).

| Day | Publish (NL time) | Work (owner ≈ 30–60 min/day on phone + Claude sessions) |
|---|---|---|
| **Mon** | Short #1 from Saturday's flagship, 19:30 | **Analytics (20 min):** last flagship's 48-h and 7-day numbers into `docs/strategy/KPI_TRACKER.md`. Pick next idea (score, alternate pillar). |
| **Tue** | – | **Research session:** read the sources, write the research report, verify claims. |
| **Wed** | Short #2, 19:30 | **Script session:** script + QC + compliance + retention check → owner reads. |
| **Thu** | – | Owner approves script + narration cost → narration. Illustrations (one contact sheet). |
| **Fri** | Short #3, 19:30 | Render, final QC, metadata, 2 thumbnails, 720p preview → owner approval. Short cuts prepared. |
| **Sat** | **Flagship, 19:00** (13:00 ET) | First 2 h: reply to comments, pinned question. |
| **Sun** | – | Off. (Optional: community post / poll.) |

**December 2026 (queue already approved):** Tue 1 video 2 · Thu 3 S2 · Sat 5 video 3 · Mon 7 S3 · Tue 8 video 4 ·
Sat 12 video 5 · Mon 14 S5 · then one flagship per Saturday from 19 Dec (video 6 = first one with the new
retention framework). Two flagships per week in early December is fine as a launch burst; after that keep a
steady weekly rhythm.

---

## 10. Monthly review (first Monday of the month)

1. Which pillar, title style and thumbnail had the best CTR and retention? Do more of that.
2. Retention: did videos built with the framework (6+) beat the older ones?
3. Shorts: which ones brought subscribers (not just views)?
4. Progress toward 500 / 1,000 subs and 3,000 / 4,000 hours; update the scenario in section 1.
5. Update this plan (new version number) and `docs/STATUS.md`.

## Monetization bar change (checked 2026-12-07)
From 1 Feb 2027, new YPP applicants need 1,000 subscribers + 8,000 watch hours (12 months) or 20M Shorts views (90 days)
(was 4,000 h / 10M). **Confirmed 2026-12-30** on YouTube Help (answer/12843009).
Math at today's ~2:00 average view duration: 8,000 h ≈ 240,000 long-video views a year. Raising AVD is the biggest lever
(at 4:00 it halves to ~120,000). Shorts watch time does not count toward the hours.
Faceless channels that monetized in 6–12 months exist, but most public "case studies" are composites or marketing; no
verified psychology-storytelling example found.

## Monetization policy check (YouTube Help answer/1311392, read 2026-12-30)
- Allowed, in YouTube's words: "using AI to visualize a unique character and narrative you invented"; a series with the same characters if
  "each video has a distinct storyline, focus, or concept". The page doesn't list AI voice as a problem by itself.
- Not allowed: "Generic or Repetitive Content" (a template feel; "characters are put in the same situation over and over again with the same
  outcome"), reused content, and AI personas posing as human experts on health, legal, finance or politics. Judged on the whole channel.
- Our main risk: the repeated shape "character misreads something -> insight -> soft ending". Vary situation, structure and ending.
- Publish time "is not known to impact a video's long-term performance" (answer/141805).
