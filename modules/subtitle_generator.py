"""Subtitles timed from the final narration.

Timing source (best first):
1. ElevenLabs character alignment (``/with-timestamps``), scaled for post-processing tempo.
2. Proportional fallback: words spread across each segment's measured duration.

The TTS text may differ from the display text (pronunciation aliases, v3 delivery cues),
so TTS word timings are mapped onto the *script's* words with a sequence alignment.
Subtitles therefore always show the correct spelling.

Readability rules (configurable): ≤ 42 characters per line, ≤ 2 lines, 1.0–6.0 s per cue,
≤ 20 characters per second, breaks preferred at sentence ends, commas and pauses.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from pathlib import Path

from modules.common import atomic_write_text

CUE_TAG_RE = re.compile(r"^\[[^\]]*\]$")


@dataclass
class Word:
    text: str          # display text, with punctuation
    start: float
    end: float
    paragraph: int | None = None


@dataclass
class Cue:
    start: float
    end: float
    text: str          # may contain one "\n"


def _norm(w: str) -> str:
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def words_from_alignment(alignment: dict, time_scale: float = 1.0, offset: float = 0.0) -> list[Word]:
    """Character alignment -> words with times. Bracketed delivery cues are dropped.

    ``time_scale`` = 1/tempo when audio was time-stretched after generation.
    """
    chars = alignment["characters"]
    starts = alignment["character_start_times_seconds"]
    ends = alignment["character_end_times_seconds"]
    words: list[Word] = []
    buf, w_start, w_end, depth = "", None, None, 0
    for ch, s, e in zip(chars, starts, ends):
        if ch == "[":
            depth += 1
        if depth == 0 and not ch.isspace():
            if not buf:
                w_start = s
            buf += ch
            w_end = e
        elif buf and (ch.isspace() or ch == "["):
            words.append(Word(buf, w_start * time_scale + offset, w_end * time_scale + offset))
            buf = ""
        if ch == "]":
            depth = max(0, depth - 1)
    if buf:
        words.append(Word(buf, w_start * time_scale + offset, w_end * time_scale + offset))
    return words


def map_to_display(tts_words: list[Word], display: list[tuple[str, int | None]]) -> list[Word]:
    """Give each display word (text, paragraph) a time from the aligned TTS words."""
    a = [_norm(w.text) for w in tts_words]
    b = [_norm(t) for t, _ in display]
    out: list[Word | None] = [None] * len(display)
    for op, i1, i2, j1, j2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                tw = tts_words[i1 + k]
                out[j1 + k] = Word(display[j1 + k][0], tw.start, tw.end, display[j1 + k][1])
        elif op == "replace":  # e.g. alias "Keer-kuh-gard" -> "Kierkegaard": spread the block's time
            t0, t1 = tts_words[i1].start, tts_words[i2 - 1].end
            n = j2 - j1
            for k in range(n):
                out[j1 + k] = Word(display[j1 + k][0], t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n,
                                   display[j1 + k][1])
        # "delete": TTS-only tokens -> ignored; "insert": filled below
    for idx, w in enumerate(out):  # display-only words: borrow the neighbor's time
        if w is None:
            prev = next((out[k] for k in range(idx - 1, -1, -1) if out[k]), None)
            t = prev.end if prev else (tts_words[0].start if tts_words else 0.0)
            out[idx] = Word(display[idx][0], t, t, display[idx][1])
    return out  # type: ignore[return-value]


def proportional_words(display: list[tuple[str, int | None]], start: float, end: float) -> list[Word]:
    """Fallback timing: spread words across [start, end] weighted by length."""
    weights = [max(1, len(t)) for t, _ in display]
    total = sum(weights) or 1
    out, t = [], start
    for (txt, para), w in zip(display, weights):
        d = (end - start) * w / total
        out.append(Word(txt, t, t + d, para))
        t += d
    return out


def _balance(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    words = text.split()
    best, best_score = text, 10**9
    for i in range(1, len(words)):
        l1, l2 = " ".join(words[:i]), " ".join(words[i:])
        if len(l1) > max_chars or len(l2) > max_chars:
            continue
        score = abs(len(l1) - len(l2)) - (8 if l1.endswith((",", ".", "?", "!", "—")) else 0)
        if score < best_score:
            best, best_score = f"{l1}\n{l2}", score
    return best


def build_cues(words: list[Word], max_chars: int = 42, max_lines: int = 2, max_dur: float = 6.0,
               min_dur: float = 1.0, gap_break: float = 0.6, hold: float = 0.25) -> list[Cue]:
    limit = max_chars * max_lines
    groups: list[list[Word]] = []
    cur: list[Word] = []
    for i, w in enumerate(words):
        if cur:
            text_len = len(" ".join(x.text for x in cur + [w]))
            dur = w.end - cur[0].start
            prev = cur[-1]
            sentence_end = prev.text.endswith((".", "?", "!", '."', '?"', '!"', ".”", "?”"))
            clause_end = prev.text.endswith((",", "—", ";", ":"))
            pause = w.start - prev.end
            cur_len = len(" ".join(x.text for x in cur))
            candidate = " ".join(x.text for x in cur + [w])
            unsplittable = text_len > max_chars and any(len(l) > max_chars for l in _balance(candidate, max_chars).split("\n"))
            if (text_len > limit or unsplittable or dur > max_dur or pause > gap_break
                    or (sentence_end and cur_len >= 12)
                    or (clause_end and cur_len >= max_chars)
                    or (w.paragraph != prev.paragraph and w.paragraph is not None)):
                groups.append(cur)
                cur = []
        cur.append(w)
    if cur:
        groups.append(cur)
    cues: list[Cue] = []
    for g in groups:
        cues.append(Cue(g[0].start, g[-1].end + hold, _balance(" ".join(x.text for x in g), max_chars)))
    for i, c in enumerate(cues):  # enforce min duration and no overlap
        nxt = cues[i + 1].start if i + 1 < len(cues) else None
        if c.end - c.start < min_dur:
            c.end = c.start + min_dur
        if nxt is not None and c.end > nxt - 0.04:
            c.end = max(c.start + 0.3, nxt - 0.04)
    return cues


def _ts(t: float, sep: str) -> str:
    t = max(0.0, t)
    h, rem = divmod(int(round(t * 1000)), 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def to_srt(cues: list[Cue]) -> str:
    return "\n".join(f"{i}\n{_ts(c.start, ',')} --> {_ts(c.end, ',')}\n{c.text}\n" for i, c in enumerate(cues, 1))


def to_vtt(cues: list[Cue]) -> str:
    return "WEBVTT\n\n" + "\n".join(f"{_ts(c.start, '.')} --> {_ts(c.end, '.')}\n{c.text}\n" for c in cues)


def parse_srt(text: str) -> list[Cue]:
    cues = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.strip().splitlines()
        if len(lines) < 3:
            continue
        m = re.match(r"(\d+):(\d+):(\d+),(\d+)\s*-->\s*(\d+):(\d+):(\d+),(\d+)", lines[1])
        if not m:
            continue
        g = list(map(int, m.groups()))
        cues.append(Cue(g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000,
                        "\n".join(lines[2:])))
    return cues


def validate_cues(cues: list[Cue], audio_duration: float | None = None, max_chars: int = 42,
                  max_cps: float = 20.0) -> list[dict]:
    issues = []
    for i, c in enumerate(cues, 1):
        lines = c.text.split("\n")
        if len(lines) > 2:
            issues.append({"severity": "major", "cue": i, "message": f"{len(lines)} lines (max 2)"})
        long = [l for l in lines if len(l) > max_chars]
        if long:
            issues.append({"severity": "minor", "cue": i, "message": f"line over {max_chars} chars: {long[0]!r}"})
        dur = c.end - c.start
        if dur <= 0:
            issues.append({"severity": "critical", "cue": i, "message": "non-positive duration"})
            continue
        cps = len(c.text.replace("\n", " ")) / dur
        if cps > max_cps:
            issues.append({"severity": "minor", "cue": i, "message": f"reading speed {cps:.1f} chars/s"})
        if i > 1 and c.start < cues[i - 2].end - 1e-3:
            issues.append({"severity": "major", "cue": i, "message": "overlaps previous cue"})
        if CUE_TAG_RE.search(c.text) or re.search(r"\[[a-zS]", c.text):
            issues.append({"severity": "critical", "cue": i, "message": "tag leaked into subtitles"})
    if audio_duration and cues and cues[-1].end > audio_duration + 0.5:
        issues.append({"severity": "major", "cue": len(cues), "message": "subtitle ends after the audio"})
    return issues


def write_subtitles(cues: list[Cue], out_dir: Path, stem: str = "subtitles") -> tuple[Path, Path]:
    srt = atomic_write_text(Path(out_dir) / f"{stem}.en.srt", to_srt(cues))
    vtt = atomic_write_text(Path(out_dir) / f"{stem}.en.vtt", to_vtt(cues))
    return srt, vtt
