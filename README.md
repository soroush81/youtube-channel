# The Human Side — AI-assisted YouTube production system

A modular, cost-conscious pipeline for producing original psychology and emotional-storytelling
videos for **The Human Side**, narrated in American English. A human approves every
important step. **Nothing is ever published automatically.**

```
IDEA → RESEARCH → SCRIPT → ENGLISH QC → [SCRIPT APPROVAL] → NARRATION → AUDIO QC → VISUALS
     → VIDEO ASSEMBLY → SUBTITLES + METADATA → FINAL QC → PREVIEW → [HUMAN APPROVAL] → PUBLISHING
```

## Current status (honest)

| Phase | Component | Status |
|---|---|---|
| 1 | Environment inspection | ✅ Done (Python 3.13, FFmpeg 6.1 with libx264/libmp3lame/libass/loudnorm) |
| 2 | Project structure, configuration, channel profile | ✅ Done |
| 2 | American English QC (`english_quality_control.py`) + editor review (`script_review.py`) | ✅ Implemented and tested |
| 2 | Style guide, pronunciation dictionary, lexicon | ✅ Done |
| 2 | Idea generator, script writer interface, research validator | ✅ Implemented (unit-tested; no real ideas/scripts generated yet) |
| 3 | ElevenLabs client, voice discovery/ranking, voice test workflow, audio QC, cost tracker | ✅ Implemented and tested against a mocked API · ⏳ **not yet run against the real API** (no credentials configured) |
| 3 | Voice samples + narrator approval | ⏳ Waiting for API access |
| 4 | Visual planning, subtitles, video assembly, metadata, thumbnails, final QC | ⬜ Not started |
| 5 | Dashboard, full production tracking, publishing preparation | ⬜ Not started (approval gates exist) |
| 6 | End-to-end test video | ⬜ Not started |

## Setup

```bash
pip install -r requirements.txt   # everything required is standard; most are pre-installed
cp .env.example .env              # then edit .env locally — never commit it
python main.py doctor             # checks tools and which credentials are set (never prints values)
python -m pytest -q               # 37 tests
```

FFmpeg must be on your PATH (`ffmpeg -version`).

### ElevenLabs setup

1. Sign in at elevenlabs.io → **Profile / Settings → API Keys** → create a key.
   If you can restrict permissions, allow: *Text to Speech*, *Voices (read)*, *Models (read)*,
   *User (read)* — nothing else is needed.
2. Put it in `.env` on your own machine (do **not** paste it into chat, issues, or code):
   ```
   ELEVENLABS_API_KEY=your-key-here
   ```
3. Leave `ELEVENLABS_VOICE_ID` empty until you approve a narrator. `ELEVENLABS_MODEL_ID`
   is optional (default `eleven_multilingual_v2`).
4. Run `python main.py doctor` — it reports your plan tier and character usage.

Check on your account page which output formats your plan allows. The client asks for
uncompressed PCM (best for editing) and automatically falls back to MP3 if your plan
doesn't include it.

### Claude: Pro subscription vs. API

Claude Pro covers **Claude Code**, not API credit. The pipeline therefore defaults to the
free `claude_code` provider: creative steps (ideas, scripts, editor review) write a prompt
file into the project, you ask Claude Code to complete it, and re-running the step picks up
the answer. If you later want unattended runs, set `llm.provider: anthropic` in
`config/settings.yaml` and add `ANTHROPIC_API_KEY` (billed separately, cost-gated).

## Usage

```bash
# English QC on any script (keeps the original, writes a corrected version + report)
python main.py qc path/to/script.md

# Editor review (LLM/human judgment layer). Writes prompts/editor_review.md;
# complete it in Claude Code, which saves responses/editor_review.json
python main.py review prompt path/to/script.md
python main.py review apply path/to/script.md path/to/responses/editor_review.json
python main.py qc path/to/qc/script.edited_v001.md --editor-review path/to/editor_review.json --editor-revisions-applied

# Narrator selection (Phase 3)
python main.py voice discover            # free: plan, models, voices ranked for the narrator profile
python main.py voice plan                # free: picks 2 candidates, shows the cost estimate
python main.py voice test --approve-cost # paid: generates both samples after you approve the estimate
python main.py voice approve --voice-id <ID>

# Ideas and projects
python main.py ideas generate --count 10
python main.py ideas import data/ideas/responses/ideas_YYYY-MM-DD.json
python main.py ideas list
python main.py project new <idea_id>
```

## How the English QC works

`modules/english_quality_control.py` runs six stages and scores each 0–100 (target ≥ 90):

| Stage | Checks |
|---|---|
| Grammar | repeated words, a/an by sound, capital "I", punctuation spacing, balanced quotes, ~60 patterns for common non-native errors (*discuss about, explain me, I am agree, could of, people is…*) |
| Naturalness | literal-translation patterns, duplicate sentences, repeated openers, word repetition |
| American English | 1,400+ British spelling forms (auto-fixed), British vocabulary, US preferences |
| Spoken fluency | sentence/paragraph length, unspeakable symbols (; ( ) / % &), e.g./i.e., numerals, formal words, passive voice, reading ease |
| Tone | banned clichés and empty motivation, generic openings, preachiness, exclamation density, unsourced research claims (**critical**), loose clinical terms |
| Pronunciation | dictionary terms (aliases applied to TTS text only), unknown acronyms, difficult names, heteronyms → risk score |

Status is one of `BLOCKED` (critical issue) → `NEEDS_REVISION` → `AWAITING_EDITOR_REVIEW` →
`READY_FOR_HUMAN_APPROVAL`. The rule engine can't judge meaning or subtle tone, so a script
never becomes ready without an editor review, and never becomes *approved* without a person
(`workflow/approval_manager.py`, which also detects files changed after approval).

Only meaning-preserving fixes are automatic (spelling, doubled words, capital I, spacing).
Everything else is a suggestion. Originals are always kept; versions are numbered and never overwritten.

Optional: `pip install language-tool-python` adds LanguageTool grammar checks (needs Java and a one-time download).

## Costs

All numbers are estimates from `config/settings.yaml` — set `elevenlabs.usd_per_1k_credits` to your plan.

| Item | Characters | Credits (multilingual v2) | ≈ USD at $0.22 / 1k credits |
|---|---|---|---|
| Voice test (2 voices × 580 chars) | 1,160 | 1,160 | $0.26 |
| One 8–12 min video narration | 6,800–10,000 | 6,800–10,000 | $1.50–$2.20 (+~20% for regenerations) |
| One Short | 450–900 | 450–900 | $0.10–$0.20 |

Weekly plan (1 long + 3 Shorts) ≈ 10,000–14,000 credits ≈ 40,000–56,000/month.
Flash/Turbo models cost half the credits but may sound less expressive — compare in the voice test.

Every paid call goes through `modules/cost_tracker.py`: estimate → budget check (hard stop,
default $5/video, `THS_MAX_BUDGET_USD`) → explicit approval (`--approve-cost` or interactive yes) → ledger.

## Project layout

```
config/            settings, channel profile, content rules, style guide, lexicon, pronunciation, templates
modules/           independent pipeline modules (QC, ElevenLabs, audio QC, costs, ideas, research, scripts)
workflow/          voice selection, approval gates (production/publishing workflow: Phase 5)
data/ideas/        idea bank (ideas.json)
data/projects/     one folder per video: project.json, research/, scripts/, audio/, visuals/, subtitles/, …
data/voice_tests/  narrator audition script, samples, comparison report
tests/             pytest suite
logs/              pipeline.log (secrets redacted)
```

Deviation from the suggested structure: instead of global `data/scripts/`, `data/audio/`, …
each video gets its own folder under `data/projects/<video_id>/` so that checkpoints,
versions, and recovery work per video and a finished video can be archived as one unit.

## Safety rules built in

- No credentials in code, logs, or reports (`RedactingFilter`, header-only key use). `.env` is git-ignored.
- No paid call without an estimate and explicit approval; per-video budget is a hard stop.
- No publishing: `publishing.enabled: false`, and the FINAL gate requires a recorded human approval.
- No fabricated research: claims need `[S#]` tags that resolve to verified sources in the research report.
- Approved files are fingerprinted; changing them invalidates the approval.
