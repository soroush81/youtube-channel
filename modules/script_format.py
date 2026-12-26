"""The Human Side script format.

A script is Markdown with YAML front matter::

    ---
    title: Why We Feel Lonely in a Crowded Room
    format: long          # long | short
    video_id: lonely-in-a-crowd
    ---
    ## HOOK
    Maya laughed at the right moments. [S1]

    [PAUSE 1.5]

    ## SITUATION
    <!-- visual: rain on a bus window, city lights -->
    Narration paragraph...

Rules:
* ``## NAME`` starts a section (names come from config/content_rules.yaml).
* Each blank-line-separated paragraph is one narration segment (regenerable on its own).
* ``[PAUSE 1.5]`` on its own line inserts that many seconds of silence.
* ``[S1]`` marks a claim backed by source S1 in the research report. Stripped from narration.
* ``<!-- visual: ... -->`` is a visual direction for that paragraph. Stripped from narration.
* ``<!-- image: file.png -->`` / ``<!-- image: file.png | from: phrase -->`` shows an illustration
  for the paragraph, optionally starting when ``phrase`` is spoken (several per paragraph allowed).
* ``<!-- text: ... -->`` is an on-screen key line for that paragraph (typography overlay).
* ``{jess}"Line."`` speaks that quoted line in the character's voice (config/characters.yaml).
* ``[softly]``-style lowercase tags are ElevenLabs v3 delivery cues: sent to the TTS engine,
  stripped from subtitles, on-screen text, and English QC.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

PAUSE_RE = re.compile(r"^\[PAUSE\s+(\d+(?:\.\d+)?)\]$", re.IGNORECASE)
SOURCE_TAG_RE = re.compile(r"\s*\[S\d+(?:\s*,\s*S\d+)*\]")
VISUAL_RE = re.compile(r"<!--\s*visual:\s*(.*?)\s*-->", re.IGNORECASE | re.DOTALL)
COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
SECTION_RE = re.compile(r"^##\s+(.+?)\s*$")
CUE_RE = re.compile(r"\s*\[(?!S\d)([a-z][a-z ,'-]{1,30})\]")
IMAGE_RE = re.compile(r"<!--\s*image:\s*(.*?)\s*-->", re.IGNORECASE | re.DOTALL)
KEYTEXT_RE = re.compile(r"<!--\s*text:\s*(.*?)\s*-->", re.IGNORECASE | re.DOTALL)
# {nora}"line" = a quoted line spoken in a character's voice (config/characters.yaml). Stripped from display text.
SPEAKER_RE = re.compile(r"\{([a-z]+)\}(?=\")")


@dataclass
class Paragraph:
    index: int                 # global, 0-based order in the script
    section: str
    raw: str                   # text as written (with source tags)
    pause_after: float = 0.0   # seconds of silence after this paragraph
    visual: str | None = None
    sources: list[str] = field(default_factory=list)
    key_text: str | None = None
    images: list[dict] = field(default_factory=list)   # [{"file": ..., "from": phrase|None}]

    @property
    def text(self) -> str:
        """Display/subtitle text: no source tags, no delivery cues, normalized whitespace."""
        t = CUE_RE.sub("", SOURCE_TAG_RE.sub("", SPEAKER_RE.sub("", self.raw)))
        t = re.sub(r'(^|\s)"\s+', r'\1"', t)  # a cue right after an opening quote: '"[tired] Not' -> '"Not'
        return re.sub(r"\s+", " ", t).strip()

    @property
    def tts_text(self) -> str:
        """Text for the TTS engine: keeps delivery cues, drops source tags."""
        t = SOURCE_TAG_RE.sub("", self.raw)
        return re.sub(r"\s+", " ", t).strip()

    @property
    def cues(self) -> list[str]:
        return CUE_RE.findall(self.raw)

    @property
    def word_count(self) -> int:
        return len(re.findall(r"[A-Za-z0-9']+", self.text))


@dataclass
class Script:
    meta: dict
    paragraphs: list[Paragraph]
    source_path: Path | None = None

    @property
    def title(self) -> str:
        return str(self.meta.get("title", "Untitled"))

    @property
    def format(self) -> str:
        return str(self.meta.get("format", "long")).lower()

    @property
    def sections(self) -> list[str]:
        seen: list[str] = []
        for p in self.paragraphs:
            if p.section not in seen:
                seen.append(p.section)
        return seen

    @property
    def narration_text(self) -> str:
        return "\n\n".join(p.text for p in self.paragraphs)

    @property
    def word_count(self) -> int:
        return sum(p.word_count for p in self.paragraphs)

    def estimated_seconds(self, wpm: float = 150.0) -> float:
        pauses = sum(p.pause_after for p in self.paragraphs)
        return self.word_count / wpm * 60.0 + pauses


def parse_script(text: str, source_path: Path | None = None) -> Script:
    meta: dict = {}
    body = text
    if text.lstrip().startswith("---"):
        parts = text.lstrip().split("---", 2)
        if len(parts) >= 3:
            meta = yaml.safe_load(parts[1]) or {}
            body = parts[2]

    paragraphs: list[Paragraph] = []
    section = "BODY"
    pending_visual: str | None = None
    pending_key: str | None = None
    pending_images: list[dict] = []
    for block in re.split(r"\n\s*\n", body):
        block = block.strip()
        if not block:
            continue
        lines = block.splitlines()
        # A block may start with a section header followed by text.
        while lines and SECTION_RE.match(lines[0].strip()):
            section = SECTION_RE.match(lines[0].strip()).group(1).strip().upper()
            lines = lines[1:]
        block = "\n".join(lines).strip()
        if not block:
            continue
        m = PAUSE_RE.match(block)
        if m:
            if paragraphs:
                paragraphs[-1].pause_after += float(m.group(1))
            continue
        visuals = VISUAL_RE.findall(block)
        keys = KEYTEXT_RE.findall(block)
        imgs = [_parse_image(v) for v in IMAGE_RE.findall(block)]
        cleaned = COMMENT_RE.sub("", block).strip()
        if not cleaned:  # comments on their own lines apply to the next paragraph
            pending_visual = visuals[-1] if visuals else pending_visual
            pending_key = keys[-1] if keys else pending_key
            pending_images += imgs
            continue
        sources = re.findall(r"S\d+", " ".join(re.findall(r"\[S\d+(?:\s*,\s*S\d+)*\]", cleaned)))
        paragraphs.append(Paragraph(
            index=len(paragraphs), section=section, raw=cleaned,
            visual=(visuals[-1] if visuals else pending_visual), sources=sources,
            key_text=(keys[-1] if keys else pending_key),
            images=pending_images + imgs,
        ))
        pending_visual = None
        pending_key = None
        pending_images = []
    return Script(meta=meta, paragraphs=paragraphs, source_path=source_path)


def _parse_image(v: str) -> dict:
    parts = [x.strip() for x in v.split("|")]
    out = {"file": parts[0], "from": None}
    for extra in parts[1:]:
        if extra.lower().startswith("from:"):
            out["from"] = extra[5:].strip().strip('"')
    return out


def load_script(path: Path | str) -> Script:
    path = Path(path)
    return parse_script(path.read_text(encoding="utf-8"), source_path=path)


def render_script(script: Script) -> str:
    """Serialize a Script back to the Markdown format (used after corrections)."""
    out = ["---", yaml.safe_dump(script.meta, sort_keys=False, allow_unicode=True).strip(), "---", ""]
    current = None
    for p in script.paragraphs:
        if p.section != current:
            out += [f"## {p.section}", ""]
            current = p.section
        if p.visual:
            out.append(f"<!-- visual: {p.visual} -->")
        if p.key_text:
            out.append(f"<!-- text: {p.key_text} -->")
        for im in p.images:
            out.append(f"<!-- image: {im['file']}" + (f" | from: {im['from']}" if im.get("from") else "") + " -->")
        out += [p.raw, ""]
        if p.pause_after:
            out += [f"[PAUSE {p.pause_after:g}]", ""]
    return "\n".join(out).rstrip() + "\n"
