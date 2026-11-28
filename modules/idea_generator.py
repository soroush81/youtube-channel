"""Video idea generation, validation, and de-duplication.

Ideas are generated through the LLM provider (free claude_code mode by default), validated
against a schema, checked for near-duplicates against the idea bank, and stored in
data/ideas/ideas.json with a status (new | shortlisted | in_production | produced | rejected).
"""
from __future__ import annotations

import re
from difflib import SequenceMatcher
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, ValidationError, field_validator

from modules.common import CONFIG_DIR, channel_profile, get_logger, now_iso, path_for, read_json, slugify, write_json
from modules.llm import PendingResponse, extract_json, get_provider

log = get_logger("ideas")

STOP = set("the a an of to in on and or why do we you your our is are be people who what how that this feel "
           "feels feeling even when with never always".split())


class Idea(BaseModel):
    id: str = ""
    working_title: str = Field(min_length=8, max_length=100)
    topic: str
    target_audience: str
    viewer_problem: str
    emotional_hook: str
    main_takeaway: str
    storytelling_angle: str
    thumbnail_concept: str
    format: Literal["long", "short"] = "long"
    estimated_minutes: float = Field(gt=0, le=20)
    research_requirements: list[str] = Field(default_factory=list)
    originality_notes: str = ""
    evergreen_score: int = Field(default=5, ge=1, le=10)
    status: str = "new"
    created_at: str = ""
    similar_to: list[str] = Field(default_factory=list)

    @field_validator("working_title")
    @classmethod
    def no_clickbait(cls, v: str) -> str:
        if re.search(r"(you won't believe|shocking|!!|\bSECRET\b|\bEXPOSED\b)", v, re.IGNORECASE):
            raise ValueError("title reads as clickbait")
        return v.strip()


def _keywords(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z']+", text.lower()) if w not in STOP and len(w) > 3}


def similarity(a: Idea, b: Idea) -> float:
    """0..1 similarity from title wording and topic/takeaway keywords."""
    t = SequenceMatcher(None, a.working_title.lower(), b.working_title.lower()).ratio()
    ka = _keywords(f"{a.working_title} {a.topic} {a.main_takeaway}")
    kb = _keywords(f"{b.working_title} {b.topic} {b.main_takeaway}")
    j = len(ka & kb) / max(len(ka | kb), 1)
    return round(max(t, 0.5 * t + 0.5 * j * 1.6), 3)


class IdeaBank:
    def __init__(self, path: Path | None = None):
        self.path = path or path_for("ideas") / "ideas.json"
        self.ideas: list[Idea] = [Idea(**d) for d in (read_json(self.path, []) or [])]

    def save(self) -> None:
        write_json(self.path, [i.model_dump() for i in self.ideas])

    def get(self, idea_id: str) -> Idea:
        for i in self.ideas:
            if i.id == idea_id:
                return i
        raise KeyError(idea_id)

    def add(self, candidates: list[dict], duplicate_threshold: float = 0.62) -> tuple[list[Idea], list[dict]]:
        """Validate and add ideas. Returns (accepted, rejected_with_reasons)."""
        accepted, rejected = [], []
        for raw in candidates:
            try:
                idea = Idea(**raw)
            except ValidationError as exc:
                rejected.append({"idea": raw.get("working_title"), "reason": exc.errors()[0]["msg"]})
                continue
            pool = self.ideas + accepted
            sims = sorted(((similarity(idea, o), o) for o in pool), key=lambda x: -x[0])
            if sims and sims[0][0] >= duplicate_threshold:
                rejected.append({"idea": idea.working_title,
                                 "reason": f"near-duplicate of '{sims[0][1].working_title}' ({sims[0][0]})"})
                continue
            idea.similar_to = [o.id for s, o in sims[:3] if s >= 0.4]
            idea.id = idea.id or slugify(idea.working_title, 48)
            idea.created_at = idea.created_at or now_iso()
            accepted.append(idea)
        self.ideas += accepted
        self.save()
        return accepted, rejected

    def set_status(self, idea_id: str, status: str) -> None:
        self.get(idea_id).status = status
        self.save()


def generate_ideas(count: int = 10, provider_name: str | None = None, workdir: Path | None = None) -> list[Idea] | None:
    """Ask the LLM provider for ideas. Returns None when a prompt was written (claude_code mode)."""
    bank = IdeaBank()
    workdir = workdir or path_for("ideas")
    template = (CONFIG_DIR / "templates" / "idea_prompt.md").read_text(encoding="utf-8")
    existing = "\n".join(f"- {i.working_title}" for i in bank.ideas) or "- (none yet)"
    import yaml

    system = ("You are the content strategist for the YouTube channel described below. You generate original, "
              "emotionally meaningful, scientifically responsible ideas.\n\nCHANNEL PROFILE:\n"
              + yaml.safe_dump(channel_profile(), sort_keys=False))
    prompt = template.format(count=count, existing_titles=existing)
    task = f"ideas_{now_iso()[:10]}"
    try:
        res = get_provider(provider_name).complete(task, system, prompt, workdir, "json")
    except PendingResponse as p:
        print(f"Idea prompt written: {p.prompt_path}\nSave the JSON answer to: {p.response_path}\n"
              f"Then run: python main.py ideas import {p.response_path}")
        return None
    accepted, rejected = bank.add(extract_json(res.text))
    for r in rejected:
        log.info("Rejected idea: %s", r)
    return accepted


def import_ideas(path: Path) -> tuple[list[Idea], list[dict]]:
    return IdeaBank().add(extract_json(Path(path).read_text(encoding="utf-8")))
