"""Research and fact-checking.

* ``identify_claims`` finds sentences in a script (or an idea's research requirements)
  that need evidence: research-claim markers, numbers/percentages, named researchers,
  and anything carrying a [S#] tag.
* A research report (``research/research_report.json``) lists sources S1..Sn with the
  claim they support, URL, publisher, year, evidence level and verification status.
* ``validate_research`` blocks a script if a [S#] tag has no verified source, or if a
  claim-like sentence has no tag.

Sources must be real and verified by a person or a web-enabled Claude Code session.
This module never invents sources; it only checks consistency.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl

from modules.common import atomic_write_text, content_rules, get_logger, now_iso, read_json, write_json
from modules.english_quality_control import split_sentences
from modules.script_format import Script

log = get_logger("research")


class Source(BaseModel):
    id: str = Field(pattern=r"^S\d+$")
    claim: str
    source_title: str
    url: HttpUrl
    publisher: str = ""
    authors: str = ""
    year: int | None = None
    evidence_level: Literal["established", "emerging", "interpretation", "contested"] = "emerging"
    notes: str = ""
    verified: bool = False
    verified_by: str = ""


class ResearchReport(BaseModel):
    video_id: str
    updated_at: str = ""
    sources: list[Source] = Field(default_factory=list)
    removed_or_qualified: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)


def identify_claims(script: Script) -> list[dict]:
    markers = [m.lower() for m in content_rules().get("claim_markers", [])]
    out = []
    for p in script.paragraphs:
        for s in split_sentences(re.sub(r"\s+", " ", p.raw)):
            low = s.lower()
            reasons = []
            if any(m in low for m in markers):
                reasons.append("research marker")
            no_years = re.sub(r"\b(1[5-9]|20)\d\d\b", "", s)  # a year is a date, not a statistic
            no_years = re.sub(r"\b([01]?\d|2[0-3]):[0-5]\d\b", "", no_years)  # a clock time (9:04 p.m.) isn't one either
            if re.search(r"\d+\s*(%|percent)|\b\d{2,}\b(?!\s*(?:years? old|am|pm))", no_years) or \
                    re.search(r"\b(percent|out of (ten|four|five|three)|half of|majority of)\b", s, re.IGNORECASE):
                reasons.append("number/statistic")
            if re.search(r"\b(study|studies|experiment|researchers?|psychologists?|scientists?|survey|meta-analysis)\b", low):
                reasons.append("references research")
            tags = re.findall(r"S\d+", " ".join(re.findall(r"\[S\d+(?:\s*,\s*S\d+)*\]", s)))
            if reasons or tags:
                out.append({"paragraph": p.index + 1, "sentence": s, "reasons": reasons, "source_tags": tags})
    return out


def load_report(path: Path) -> ResearchReport | None:
    data = read_json(path)
    return ResearchReport(**data) if data else None


def validate_research(script: Script, report: ResearchReport | None) -> list[dict]:
    """Return problems: {severity, message}. Critical problems block script approval."""
    problems = []
    srcs = {s.id: s for s in (report.sources if report else [])}
    for c in identify_claims(script):
        if not c["source_tags"] and ("research marker" in c["reasons"] or "number/statistic" in c["reasons"]):
            problems.append({"severity": "critical", "message": f"¶{c['paragraph']}: claim without source tag — "
                                                                 f"“{c['sentence'][:90]}”"})
        elif not c["source_tags"] and c["reasons"]:
            problems.append({"severity": "minor", "message": f"¶{c['paragraph']}: mentions research; confirm it is "
                                                              f"framed as interpretation — “{c['sentence'][:90]}”"})
        for t in c["source_tags"]:
            if t not in srcs:
                problems.append({"severity": "critical", "message": f"¶{c['paragraph']}: tag [{t}] not in research report"})
            elif not srcs[t].verified:
                problems.append({"severity": "critical", "message": f"¶{c['paragraph']}: source {t} not yet verified"})
    return problems


def write_report_markdown(report: ResearchReport, path: Path, problems: list[dict] | None = None) -> None:
    lines = [f"# Research Report — {report.video_id}", "", f"Updated: {report.updated_at or now_iso()}", "",
             "| ID | Claim | Source | Evidence | Verified |", "|---|---|---|---|---|"]
    for s in report.sources:
        lines.append(f"| {s.id} | {s.claim} | [{s.source_title}]({s.url}) {s.publisher} {s.year or ''} | "
                     f"{s.evidence_level} | {'yes — ' + s.verified_by if s.verified else 'NO'} |")
    if report.removed_or_qualified:
        lines += ["", "## Removed or qualified claims", ""] + [f"- {x}" for x in report.removed_or_qualified]
    if report.open_questions:
        lines += ["", "## Open questions", ""] + [f"- {x}" for x in report.open_questions]
    if problems is not None:
        lines += ["", "## Validation", ""] + ([f"- **{p['severity']}** {p['message']}" for p in problems] or ["- OK"])
    atomic_write_text(path, "\n".join(lines) + "\n")


def new_report(video_id: str, path: Path) -> ResearchReport:
    r = ResearchReport(video_id=video_id, updated_at=now_iso())
    write_json(path, r.model_dump(mode="json"))
    return r
