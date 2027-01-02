"""Retention check for long-form scripts (warnings only, never blocks production).

Built from our own retention data (docs/analytics/2026-11-30_vidiq.md, video 1):
- a third of viewers left in the first 15 seconds, before the video said what it would answer;
- a second drop came during a long research block with no return to the story.

The checks estimate timing from word count, so they are approximate. See docs/strategy/GROWTH_PLAN.md
(retention framework) for the reasoning behind each rule.
"""
from __future__ import annotations

import re
from pathlib import Path

from modules.script_format import Script, load_script

WPM = 176.0  # Annie K at tempo 1.2 (owner, 2026-12-09), from 169 wpm at 1.15 (video 9) and 176 at 1.25 (video 8)

RULES = {
    "hook_max_words": 45,          # HOOK ends by ~18 s
    "promise_by_seconds": 40,      # the viewer knows the question the video answers by ~0:40
    "research_run_max_words": 150, # ~60 s of research at most before we return to a character
    "rehook_every_seconds": 100,   # an open question or turn at least every ~100 s
    "min_minutes": 4.5,            # owner, 2026-12-17 (video 9 refresh): shorter; was 5.5 from 2026-12-08
    "max_minutes": 6.8,
    "no_cta_before_seconds": 60,   # no "subscribe/like" before the viewer got value
    "max_seconds_per_image": 12,   # a new illustration at least every ~12 s (when images are placed)
    "plant_by_seconds": 40,        # owner rule (2026-12-05): promise something specific early...
    "late_payoff_fraction": 0.5,   # ...and pay at least one promise off in the second half
    "flat_max_seconds": 40,        # writing standard (owner, 2026-12-19): a pattern interrupt every 20–40 s
}

# A pattern interrupt: dialogue, a question, a pause, a turn ("then", "but"), a twist line (writing standard).
INTERRUPT_RE = re.compile(r"[\"“?]|\[PAUSE|\bbut\b|\bthen\b|\bhere'?s the\b|\btwist\b|\bsuddenly\b|\buntil\b", re.IGNORECASE)

EARLY_CTA_RE = re.compile(r"\b(subscribe|hit the bell|like this video|smash (?:that|the) like|notification)\b", re.IGNORECASE)
ENDING_SIGNAL_RE = re.compile(r"\b(in conclusion|to wrap (?:this )?up|to sum (?:it )?up|that'?s (?:all|it) for today|"
                              r"before (?:you|we) go|thanks for watching)\b", re.IGNORECASE)
# owner, 2026-12-13: one soft, story-linked channel CTA mid-video (after a payoff), never a generic "like and subscribe"
MID_CTA_RE = re.compile(r"\b(this channel|subscribe|stories like this)\b", re.IGNORECASE)
GENERIC_CTA_RE = re.compile(r"\b(smash (?:that|the) like|don'?t forget to (?:like|subscribe)|like and subscribe|hit (?:that|the) bell)\b", re.IGNORECASE)
NEXT_VIDEO_RE = re.compile(r"\b(next (?:story|video)|another story|in the next|this story|the story on your screen|(?:story|video) is (?:right )?(?:here|on your screen))\b", re.IGNORECASE)

# Phrases that open a loop (tell the viewer something is still coming).
OPEN_LOOP_RE = re.compile(
    r"\?|\bbut here'?s\b|\bhere'?s the (?:strange|surprising|interesting|hard) part\b|\bin a minute\b|"
    r"\bwe'?ll come back\b|\blater\b|\bthat'?s not the whole story\b|\bwhat happened next\b|\bthe twist\b|"
    r"\bwhat (?:she|he|they) didn'?t know\b|\bremember\b",
    re.IGNORECASE,
)


# Owner rule "plant and pay off": an early, specific promise the viewer wants to see, paid off clearly later.
PLANT_RE = re.compile(
    r"\bby the end\b|\bwe'?ll (?:get to|come back to) (?:it|that|this|her|him|them)\b|\bremember (?:that|this)\b|"
    r"\byou'?ll (?:hear|see|find out|learn)\b|\bkeep (?:that|this) in mind\b|\bhold (?:that|onto that) thought\b|"
    r"\bone (?:word|sentence|line|question|thing) kept\b|\blater (?:in this|tonight|today)\b|"
    # soft open loops (owner, 2026-12-11: explicit promises felt too obvious)
    r"\bwaiting for something\b|\bjust (?:doesn'?t|don'?t) know (?:what|why|it)\b|\bnot yet\b|\bfor now\b|"
    r"\b(?:isn'?t|aren'?t|hasn'?t|haven'?t|won'?t)\b[^.]{0,40}\byet\b",
    re.IGNORECASE,
)
PAYOFF_RE = re.compile(
    r"\bhere'?s that\b|\bthat'?s the (?:sentence|word|line|moment|question|thing|one)\b|\bremember (?:the|that|when|how)\b|"
    r"\bback to\b|\bhere it is\b|\bthis is the (?:sentence|word|line|moment)\b|\bthat word\b|\bthe word was\b|"
    r"\bthat'?s what (?:she|he|they|we|you) (?:was|were|had been|'?d been) (?:waiting|looking|missing|after)\b",
    re.IGNORECASE,
)


# Signposting the owner found too obvious (2026-12-11): "the backwards part we promised", "remember ... from the beginning".
OBVIOUS_RE = re.compile(r"\bwe promised\b|\bas promised\b|\bfrom the beginning\?|\bremember (?:the|that) \w+ from the (?:start|beginning)\b",
                        re.IGNORECASE)


CREDITS_RE = re.compile(
    r"\b(?:University of [A-Z]\w+|[A-Z]\w+ University|et al\b|published in|the journal|journal of|"
    r"Dr\. [A-Z]\w+|Professor [A-Z]\w+|(?:researchers?|psychologists?|scientists?) (?:named |called )?[A-Z]\w+(?: and [A-Z]\w+)?(?= (?:at|from|found|asked|wanted|ran|studied|looked)\b)|"
    r"a (?:study|paper) (?:called|titled)|"
    r"(?:psychologists?|researchers?|scientists?|by) [A-Z][a-z]+ [A-Z][a-z]+)")


def _characters(script: Script) -> set[str]:
    """Names of story characters: capitalised words used mid-sentence in paragraphs without sources."""
    counts: dict[str, int] = {}
    for p in script.paragraphs:
        if p.sources:
            continue
        for m in re.finditer(r"(?<![.!?\"]\s)(?<!^)\b([A-Z][a-z]{2,})\b", p.text):
            counts[m.group(1)] = counts.get(m.group(1), 0) + 1
    common = {"The", "And", "But", "She", "Her", "His", "They", "Then", "That", "This", "When", "Maybe", "Monday",
              "Saturday", "Sunday", "Friday", "Tuesday", "Wednesday", "Thursday", "American", "English"}
    return {w for w, c in counts.items() if c >= 2 and w not in common}


def _secs(words: int) -> float:
    return words / WPM * 60.0


def _fmt(s: float) -> str:
    return f"{int(s // 60)}:{int(s % 60):02d}"


SHORT_OPEN_MAX_WORDS = 15
SCENE_SETTING_RE = re.compile(r"^(?:a (?:week|day|month|year)s? later|later that|one day|last (?:week|night|year)|"
                              r"(?:at|by) (?:nine|ten|eleven|noon|one|two|three|four|five|six|seven|eight)|it'?s (?:a|an|now|\d|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|midnight|morning|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b|"
                              r"so\b|this is|meet\b|here'?s)", re.I)


def _stock_cta_issues(texts: list[str]) -> list[dict]:
    """The owner found the repeated 'If you've ever..., this channel is for you' follow line worn out (2026-12-26)."""
    if any(re.search(r"this channel(?:'s| is) for you", t, re.I) for t in texts):
        return [{"severity": "warning", "rule": "stock_cta",
                 "message": "Stock follow line ('...this channel is for you'). Write a fresh one from this story."}]
    return []


def _missing_cta_issues(texts: list[str]) -> list[dict]:
    """Every Short needs one spoken subscribe/follow line at the end (owner, 2026-12-28: two Shorts in a row had none)."""
    if any(re.search(r"\b(?:subscribe|follow)\b", t, re.I) for t in texts[-2:]):
        return []
    return [{"severity": "warning", "rule": "missing_cta",
             "message": "No subscribe/follow line at the end. Add ONE short spoken line written from this story."}]


def check_short(script: Script) -> dict:
    """Shorts (owner, 2026-12-07, after S3 kept only 45% of viewers): open on the most gripping line
    (a confession, a line of dialogue, a surprising moment), not on scene-setting. Target 'stayed to watch' >= 60%."""
    issues: list[dict] = []
    first = script.paragraphs[0].text.strip() if script.paragraphs else ""
    m = re.match(r'(.+?[.?!]["”]?)(?:\s|$)', first)
    sent = m.group(1) if m else first
    n = len(sent.split())
    if n > SHORT_OPEN_MAX_WORDS:
        issues.append({"severity": "warning", "rule": "short_open_length",
                       "message": f"First sentence is {n} words; the first ~3 s decide 'stayed vs swiped'. Keep it ≤ {SHORT_OPEN_MAX_WORDS}."})
    if SCENE_SETTING_RE.match(sent):
        issues.append({"severity": "warning", "rule": "short_open_scene",
                       "message": f"Opens with scene-setting ('{sent[:40]}'). Start on the confession/conflict line instead."})
    if not re.search(r'["“?]|\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fourteen|twenty|thirty|forty|fifty|hundred)\b', sent, re.I):
        issues.append({"severity": "warning", "rule": "short_open_tension",
                       "message": "First sentence has no dialogue, question or number: likely too calm for the Shorts feed."})
    issues.append({"severity": "info", "rule": "short_open_review",
                   "message": f"Human check: is '{sent[:60]}' the most gripping line of this Short? (S3 opened on calm "
                              f"small talk: 45% stayed.) Target 'stayed to watch' ≥ 60%."})
    secs = sum(_secs(p.word_count) + p.pause_after for p in script.paragraphs)
    if secs > 75:
        issues.append({"severity": "warning", "rule": "short_length", "message": f"~{secs:.0f} s; keep Shorts ≤ ~70 s."})
    issues += _stock_cta_issues([p.text for p in script.paragraphs])
    issues += _missing_cta_issues([p.text for p in script.paragraphs])
    warnings = sum(1 for i in issues if i["severity"] == "warning")
    return {"title": script.title, "estimated_minutes": round(secs / 60, 1), "hook_words": n, "question_at": None,
            "longest_research_run_words": 0, "issues": issues, "result": "OK" if warnings == 0 else f"{warnings} warning(s)"}


def check_script(script: Script, researchers: list[str] | None = None, has_brief: bool | None = None) -> dict:
    if script.format == "short":
        return check_short(script)
    issues: list[dict] = []
    # Writing standard (owner, 2026-12-19): no researcher names in the narration, a script brief per video.
    for name in researchers or []:
        for p in script.paragraphs:
            if re.search(rf"\b{re.escape(name)}\b", p.text):
                issues.append({"severity": "warning", "rule": "researcher_named",
                               "message": f"'{name}' named in the narration: say 'researchers...' instead (owner, 2026-12-17); "
                                          f"the source stays in the description."})
                break
    if has_brief is False:
        issues.append({"severity": "warning", "rule": "script_brief",
                       "message": "No responses/script_brief.md (3 hooks, visuals, sound mood, retention analysis, titles): "
                                  "see config/templates/writing_standard.md."})
    t = 0.0
    timeline = []  # (start_seconds, paragraph)
    for p in script.paragraphs:
        timeline.append((t, p))
        t += _secs(p.word_count) + p.pause_after
    total = t

    # 1. Hook length
    hook_words = sum(p.word_count for p in script.paragraphs if p.section.upper() == "HOOK")
    if hook_words > RULES["hook_max_words"]:
        issues.append({"severity": "warning", "rule": "hook_length",
                       "message": f"HOOK is {hook_words} words (~{_secs(hook_words):.0f} s). Keep it under "
                                  f"{RULES['hook_max_words']} words: one specific moment, one tension."})

    # 1b. Opening line (owner, 2026-12-08): start on the conflict line, not scene-setting (video 2 lost ~40% in 30 s)
    if script.paragraphs:
        first = script.paragraphs[0].text.strip()
        fm = re.match(r'(.+?[.?!]["”]?)(?:\s|$)', first)
        fs = fm.group(1) if fm else first
        if SCENE_SETTING_RE.match(fs):
            issues.append({"severity": "warning", "rule": "open_scene",
                           "message": f"Opens with scene-setting ('{fs[:50]}'). Start on the conflict line; set the scene after."})

    # 2. Promise: when does the viewer learn what question the video answers?
    q_start = next((s for s, p in timeline if p.section.upper() == "QUESTION"), None)
    if q_start is None:
        issues.append({"severity": "warning", "rule": "promise",
                       "message": "No QUESTION section: the viewer never hears what the video will answer."})
    elif q_start > RULES["promise_by_seconds"]:
        issues.append({"severity": "warning", "rule": "promise",
                       "message": f"The central question starts at ~{_fmt(q_start)}. Move it (or a one-line "
                                  f"promise of it) before ~{_fmt(RULES['promise_by_seconds'])}; on video 1 a third "
                                  f"of viewers left in the first 15 s."})

    # 3. Longest research run without returning to the story
    run_words, run_start, worst = 0, 0.0, (0, 0.0)
    names = _characters(script)
    for s, p in timeline:
        # a short character beat inside a cited paragraph counts as a return to the story (owner, 2026-12-11)
        if p.sources and not any(re.search(rf"\b{n}\b", p.text) for n in names):
            if run_words == 0:
                run_start = s
            run_words += p.word_count
            if run_words > worst[0]:
                worst = (run_words, run_start)
        else:
            run_words = 0
    if worst[0] > RULES["research_run_max_words"]:
        issues.append({"severity": "warning", "rule": "research_run",
                       "message": f"Research block of {worst[0]} words (~{_secs(worst[0]):.0f} s) from "
                                  f"~{_fmt(worst[1])} with no return to a character. Split it with a story beat "
                                  f"(on video 1 the drop came in the second research block)."})

    # 3b. Flat stretches: no pattern interrupt for more than ~40 s (writing standard)
    flat_words, flat_start = 0, 0.0
    for s_, p in timeline:
        if INTERRUPT_RE.search(p.text) or p.pause_after:
            flat_words = 0
            continue
        if flat_words == 0:
            flat_start = s_
        flat_words += p.word_count
        if _secs(flat_words) > RULES["flat_max_seconds"]:
            issues.append({"severity": "warning", "rule": "flat_run",
                           "message": f"~{_fmt(flat_start)}: {_secs(flat_words):.0f} s without a pattern interrupt (dialogue, a "
                                      f"question, a turn, a pause). Add one every 20–40 s."})
            flat_words = 0

    # 4. Re-hooks after the first two minutes
    last_loop, gaps = 120.0, []
    for s, p in timeline:
        if s < 120:
            continue
        if OPEN_LOOP_RE.search(p.text):
            if s - last_loop > RULES["rehook_every_seconds"]:
                gaps.append((last_loop, s))
            last_loop = s
    if total - last_loop > RULES["rehook_every_seconds"] + 60:  # final stretch may close loops
        gaps.append((last_loop, total))
    for a, b in gaps:
        issues.append({"severity": "info", "rule": "rehook",
                       "message": f"No question or open loop between ~{_fmt(a)} and ~{_fmt(b)}. Consider a "
                                  f"re-hook (a question, a turn in the story, 'here's the surprising part')."})

    # 4b. Plant and pay off (owner rule)
    plants = [st for st, p in timeline if st < RULES["plant_by_seconds"] and PLANT_RE.search(p.text)]
    payoffs = [st for st, p in timeline if st >= RULES["plant_by_seconds"] and PAYOFF_RE.search(p.text)]
    if not plants:
        issues.append({"severity": "warning", "rule": "plant",
                       "message": f"No specific promise in the first ~{_fmt(RULES['plant_by_seconds'])} (e.g. 'by the end, you'll "
                                  f"hear...', 'one word kept showing up. We'll get to it.'). Owner rule: plant something the "
                                  f"viewer wants to see, then pay it off."})
    elif not payoffs:
        issues.append({"severity": "warning", "rule": "payoff",
                       "message": "A promise is planted early but never clearly paid off. Name it when it lands "
                                  "('Here's that word.', 'That's the sentence.')."})
    elif max(payoffs) < total * RULES["late_payoff_fraction"]:
        issues.append({"severity": "info", "rule": "payoff",
                       "message": f"All payoffs land before ~{_fmt(total * RULES['late_payoff_fraction'])}. Keep one promise "
                                  f"open into the second half."})

    for st, p in timeline:
        if OBVIOUS_RE.search(p.text):
            issues.append({"severity": "info", "rule": "obvious_loop",
                           "message": f"~{_fmt(st)}: signposting like 'we promised' / 'remember ... from the beginning' felt "
                                      f"too obvious to the owner. Echo the hook's words instead (soft payoff)."})

    # 5. CTAs and ending signals
    issues += _stock_cta_issues([p.text for _, p in timeline])
    for st, p in timeline:
        if st < RULES["no_cta_before_seconds"] and EARLY_CTA_RE.search(p.text):
            issues.append({"severity": "warning", "rule": "early_cta",
                           "message": f"Subscribe/like ask at ~{_fmt(st)}: no CTA before 1:00. Earn it first; ask after a payoff."})
        if ENDING_SIGNAL_RE.search(p.text) and st < total - 15:
            issues.append({"severity": "warning", "rule": "ending_signal",
                           "message": f"Ending signal at ~{_fmt(st)} (\"{ENDING_SIGNAL_RE.search(p.text).group(0)}\"): viewers "
                                      f"leave when they hear the video is ending. Just end."})
    mids = [st for st, p in timeline if MID_CTA_RE.search(p.text) and p.section.upper() != "CONCLUSION"]
    if not mids:
        issues.append({"severity": "warning", "rule": "mid_cta",
                       "message": "No channel CTA mid-video. Add ONE soft line right after a payoff (~50-80% in), linked to the "
                                  "story: 'If this changes how you'll ..., this channel is full of stories like this one.'"})
    elif not any(total * 0.4 <= st <= total * 0.85 for st in mids):
        issues.append({"severity": "info", "rule": "mid_cta",
                       "message": f"Channel CTA at ~{_fmt(mids[0])}: best right after a payoff, ~50-80% into the video."})
    for st, p in timeline:
        if GENERIC_CTA_RE.search(p.text):
            issues.append({"severity": "warning", "rule": "generic_cta",
                           "message": f"~{_fmt(st)}: generic ask (\"{GENERIC_CTA_RE.search(p.text).group(0)}\"). Give a reason "
                                      f"linked to the story instead (owner, 2026-12-13)."})
    concl = " ".join(p.text for p in script.paragraphs if p.section.upper() == "CONCLUSION")
    if concl and not NEXT_VIDEO_RE.search(concl):
        issues.append({"severity": "info", "rule": "end_cta",
                       "message": "CONCLUSION doesn't point to the next story; end with one line that hands viewers to the end-screen video."})

    # 5b. Research credits stay in the description (owner, 2026-12-13): narration says "researchers", "a 2022 study of
    # 162 adults"; no researcher names, universities, journals or paper titles (they cost airtime and slow the story).
    for st, p in timeline:
        m = CREDITS_RE.search(p.text)
        if m:
            issues.append({"severity": "warning", "rule": "research_credits",
                           "message": f"~{_fmt(st)}: \"{m.group(0)}\" in the narration. Say \"researchers\" / \"a study of ...\" and "
                                      f"keep names, universities, journals and titles in the description (owner, 2026-12-13)."})

    # 6. Visual pacing (only when image directives exist)
    starts = [st for st, p in timeline if p.images for _ in p.images]
    if starts:
        n_images = len(starts)
        avg = total / n_images
        if avg > RULES["max_seconds_per_image"]:
            issues.append({"severity": "warning", "rule": "visual_pacing",
                           "message": f"{n_images} illustrations for {total / 60:.1f} min (~1 per {avg:.0f} s). Aim for a new "
                                      f"image every ≤ {RULES['max_seconds_per_image']} s."})

    # 7. Length
    minutes = total / 60
    if not RULES["min_minutes"] <= minutes <= RULES["max_minutes"]:
        issues.append({"severity": "warning", "rule": "length",
                       "message": f"Estimated length {minutes:.1f} min; target {RULES['min_minutes']}–"
                                  f"{RULES['max_minutes']} min."})

    warnings = sum(1 for i in issues if i["severity"] == "warning")
    return {"title": script.title, "estimated_minutes": round(minutes, 1), "hook_words": hook_words,
            "question_at": _fmt(q_start) if q_start is not None else None,
            "longest_research_run_words": worst[0], "issues": issues,
            "result": "OK" if warnings == 0 else f"{warnings} warning(s)"}


def report_markdown(r: dict) -> str:
    lines = [f"# Retention check: {r['title']}", "",
             f"Result: **{r['result']}** (warnings only; timings estimated at {WPM:.0f} wpm)", "",
             f"- Estimated length: {r['estimated_minutes']} min",
             f"- Hook: {r['hook_words']} words",
             f"- Central question starts at: {r['question_at']}",
             f"- Longest research run: {r['longest_research_run_words']} words", ""]
    if r["issues"]:
        lines.append("## Items")
        lines += [f"- {i['severity']} [{i['rule']}] {i['message']}" for i in r["issues"]]
    else:
        lines.append("No items.")
    return "\n".join(lines) + "\n"


def first_frame_issues(project_dir: Path) -> list[dict]:
    """Shorts (owner, 2027-01-02): 3 opening pictures where something is off, explained in the story; the owner picks one."""
    import json
    f = project_dir / "responses" / "first_frames.json"
    how = "see 'Shorts open on a picture where something is off' in CLAUDE.md."
    if not f.exists():
        return [{"severity": "warning", "rule": "first_frame", "message": f"No responses/first_frames.json (3 opening pictures, one chosen): {how}"}]
    d = json.loads(f.read_text(encoding="utf-8"))
    opts = d.get("options") or []
    bad = []
    if len(opts) < 3 or any(not o.get(k) for o in opts for k in ("picture", "question", "why_curious", "answered_by")):
        bad.append("needs 3 options, each with picture, question, why_curious and answered_by")
    if not d.get("chosen"):
        bad.append("the owner has not chosen one yet")
    return [{"severity": "warning", "rule": "first_frame", "message": f"first_frames.json: {b}; {how}"} for b in bad]


def check_project(project_dir: Path, script_path: Path | None = None) -> dict:
    if script_path is None:
        from workflow.production_pipeline import Project
        script_path = Project(project_dir.name).latest_script()
    researchers: list[str] = []
    rep = project_dir / "research" / "research_report.json"
    if rep.exists():
        import json
        data = json.loads(rep.read_text(encoding="utf-8"))
        items = data.get("claims") or data.get("sources") or []
        for it in items if isinstance(items, list) else []:
            for a in re.split(r",|&|\band\b", str(it.get("authors", ""))):
                last = a.strip().split(" ")[-1] if a.strip() else ""
                if len(last) > 2 and last[0].isupper() and last not in researchers:
                    researchers.append(last)
    sc = load_script(script_path)
    r = check_script(sc, researchers, (project_dir / "responses" / "script_brief.md").exists() if sc.format != "short" else None)
    if sc.format == "short":
        r["issues"] += first_frame_issues(project_dir)
        warnings = sum(1 for i in r["issues"] if i["severity"] == "warning")
        r["result"] = "OK" if warnings == 0 else f"{warnings} warning(s)"
    r["script"] = str(script_path)
    out = project_dir / "reports" / "retention.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report_markdown(r), encoding="utf-8")
    return r
