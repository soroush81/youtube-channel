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

WPM = 150.0  # narration speed estimate (Annie K at tempo 0.95 is close to this)

RULES = {
    "hook_max_words": 45,          # HOOK ends by ~18 s
    "promise_by_seconds": 40,      # the viewer knows the question the video answers by ~0:40
    "research_run_max_words": 150, # ~60 s of research at most before we return to a character
    "rehook_every_seconds": 100,   # an open question or turn at least every ~100 s
    "min_minutes": 7.5,
    "max_minutes": 9.5,
}

# Phrases that open a loop (tell the viewer something is still coming).
OPEN_LOOP_RE = re.compile(
    r"\?|\bbut here'?s\b|\bhere'?s the (?:strange|surprising|interesting|hard) part\b|\bin a minute\b|"
    r"\bwe'?ll come back\b|\blater\b|\bthat'?s not the whole story\b|\bwhat happened next\b|\bthe twist\b|"
    r"\bwhat (?:she|he|they) didn'?t know\b|\bremember\b",
    re.IGNORECASE,
)


def _secs(words: int) -> float:
    return words / WPM * 60.0


def _fmt(s: float) -> str:
    return f"{int(s // 60)}:{int(s % 60):02d}"


def check_script(script: Script) -> dict:
    issues: list[dict] = []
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
    for s, p in timeline:
        if p.sources:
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

    # 5. Length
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


def check_project(project_dir: Path, script_path: Path | None = None) -> dict:
    if script_path is None:
        from workflow.production_pipeline import Project
        script_path = Project(project_dir.name).latest_script()
    r = check_script(load_script(script_path))
    r["script"] = str(script_path)
    out = project_dir / "reports" / "retention.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report_markdown(r), encoding="utf-8")
    return r
