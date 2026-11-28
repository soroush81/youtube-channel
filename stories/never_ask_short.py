"""Short (9:16) cut from 'The Psychology of People Who Never Ask for Help'.

No new narration is generated: the Short reuses the approved, mastered narration of the long video,
cut at word boundaries (free: no ElevenLabs credits). Illustrations are the long video's artwork,
re-rendered at high resolution and cropped to 9:16, plus a vertical version of the research chart.

Run:  python stories/never_ask_short.py   -> creates/updates data/projects/short-never-ask-for-help
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PIL import Image  # noqa: E402

from modules.common import atomic_write_text, now_iso, read_json, write_json  # noqa: E402
import re  # noqa: E402

from modules.illustration_kit import EMBER, phone_closeup, render_svg, svg_doc  # noqa: E402
from stories import people_who_never_ask_for_help as story  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "projects" / "people-who-never-ask-for-help"
VID = "short-never-ask-for-help"
DST = ROOT / "data" / "projects" / VID
GAP = 0.45     # same breath between paragraphs as the long video
LEAD = 0.12    # audio kept before the first word / after the last word of each excerpt
TAIL = 0.30

# (source paragraph index, first word index to keep, section in the Short)
CLIPS = [(9, 0, "HOOK"), (13, 0, "STORY"), (18, 15, "INSIGHT"), (32, 0, "CONCLUSION")]

SCRIPT = """---
title: The Message She Kept Deleting
format: short
video_id: short-never-ask-for-help
source: Excerpt of the approved script of 'The Psychology of People Who Never Ask for Help' (script_v005). Narration reused, no new audio.
---

## HOOK
<!-- image: illustrations/typing.png -->

{p0}

## STORY
<!-- image: illustrations/reply.png -->
<!-- image: illustrations/door.png | from: On my way -->

{p1}

## INSIGHT
<!-- image: illustrations/chart_vertical.png -->

{p2} [S1]

## CONCLUSION
<!-- image: illustrations/together.png -->
<!-- image: illustrations/typing.png | from: Maybe it's sending -->
<!-- text: Send the message. | at: sending the message -->

{p3}
"""


def chart_vertical() -> str:
    """Zhao & Epley (2022), botanical-garden experiment: expected inconvenience 3.21 vs reported 0.51 (0–10)."""
    def t(x, y, s, size=56, w=800, col="#f2e6d8"):
        return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Nunito" font-weight="{w}" '
                f'font-size="{size}" fill="{col}">{s}</text>')
    b = ['<rect width="1080" height="1920" fill="#1d222c"/>',
         t(540, 250, "How inconvenienced", 72, 900), t(540, 340, "will they feel?", 72, 900),
         t(540, 410, "(0–10 scale)", 40, 700, "#a39686")]
    base, scale = 1080, 520 / 4  # bars sit above the caption band
    for k, (label, v, txt) in enumerate([("What askers", 3.21, "about 3"), ("What helpers", 0.51, "less than 1")]):
        bx = 250 + k * 340
        h = v * scale
        b.append(f'<rect x="{bx}" y="{base - h}" width="240" height="{h}" rx="16" fill="{"#7d8799" if k == 0 else EMBER}"/>')
        b.append(t(bx + 120, base - h - 34, txt, 64, 900))
        b.append(t(bx + 120, base + 70, label, 42, 700, "#d9cfc2"))
        b.append(t(bx + 120, base + 122, "guessed" if k == 0 else "said", 42, 700, "#d9cfc2"))
    b.append(f'<rect x="200" y="{base}" width="680" height="5" fill="#5a4f55"/>')
    b.append(t(540, 1500, "Zhao &amp; Epley (2022)", 38, 700, "#a39686"))
    return svg_doc("".join(b), 1080, 1920)


def phone_vertical(*args, night: bool = False, **kw) -> str:
    """The phone close-up recomposed for 9:16: phone higher and larger, so burned-in captions sit
    below the messages and the input field instead of covering them."""
    body = phone_closeup(*args, night=night, **kw)
    body = re.sub(r'^<rect width="1920" height="1080"[^>]*/>', "", body)
    body = re.sub(r'<circle [^>]*fill="url\(#glow\)" opacity="0.35"/>', "", body)
    bg = (f'<rect width="1080" height="1920" fill="{"url(#wall_night)" if night else "url(#wall_day)"}"/>'
          + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#glow)" opacity="0.35"/>'
                    for x, y, r in [(120, 300, 200), (980, 200, 220), (900, 1500, 200), (160, 1700, 220)]))
    k = 1.2
    return svg_doc(bg + f'<g transform="translate({540 - 960 * k},{60}) scale({k})">{body}</g>', 1080, 1920)


def vertical_from(fn, out: Path, center_x: float = 0.5) -> None:
    """Render a 16:9 scene at 4K and crop a sharp 9:16 window around ``center_x`` (0–1)."""
    with tempfile.TemporaryDirectory() as tmp:
        big = render_svg(fn(), Path(tmp) / "big.png", 3840, 2160)
        im = Image.open(big).convert("RGB")
    cw = round(im.height * 9 / 16)
    left = int(min(max(0, im.width * center_x - cw / 2), im.width - cw))
    im.crop((left, 0, left + cw, im.height)).resize((1080, 1920), Image.LANCZOS).save(out)


def build_illustrations() -> None:
    d = DST / "visuals" / "illustrations"
    d.mkdir(parents=True, exist_ok=True)
    phones = {"typing": phone_vertical("Theo", [("in", "Let me know if you need anything!")], typing="Hey, could you",
                                       deleted="No worries if not, but", night=True),
              "reply": phone_vertical("Theo", [("in", "Let me know if you need anything!"),
                                               ("out", "Any chance you could help me move one couch? Totally fine if not."),
                                               ("in", "On my way. Bringing coffee.")])}
    for name, svg in phones.items():
        render_svg(svg, d / f"{name}.png", 1080, 1920)
    for name, cx in [("together", 0.5), ("door", 0.62)]:
        vertical_from(story.SCENES[name], d / f"{name}.png", cx)
    svg = chart_vertical()
    (d / "chart_vertical.svg").write_text(svg, encoding="utf-8")
    render_svg(svg, d / "chart_vertical.png", 1080, 1920)


def _ff(*a: str) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def build_audio_and_script() -> None:
    m = read_json(SRC / "audio" / "manifest.json")
    src_wav = SRC / "audio" / "narration.wav"
    audio = DST / "audio"
    (audio / "parts").mkdir(parents=True, exist_ok=True)
    parts, segs, words, texts, t = [], [], [], [], 0.0
    for new_i, (pi, first, section) in enumerate(CLIPS):
        pw = [w for w in m["words"] if w["paragraph"] == pi][first:]
        prev_end = max([w["end"] for w in m["words"] if w["end"] <= pw[0]["start"]] or [0.0])
        a = max(pw[0]["start"] - LEAD, (prev_end + pw[0]["start"]) / 2)
        b = pw[-1]["end"] + TAIL
        part = audio / "parts" / f"{new_i}.wav"
        _ff("-i", str(src_wav), "-af", f"atrim={a:.3f}:{b:.3f},asetpts=N/SR/TB,afade=t=in:d=0.02,"
                                         f"areverse,afade=t=in:d=0.08,areverse", str(part))
        parts.append(part)
        text = " ".join(w["text"] for w in pw)
        texts.append(text)
        words += [{"text": w["text"], "start": round(w["start"] - a + t, 3), "end": round(w["end"] - a + t, 3),
                   "paragraph": new_i} for w in pw]
        segs.append({"index": new_i, "section": section, "start": round(t + LEAD, 3), "end": round(t + pw[-1]["end"] - a, 3),
                     "pause_after": 0.0, "display_text": text, "tts_text": text, "key": f"excerpt:{pi}:{first}"})
        t += b - a
        if new_i < len(CLIPS) - 1:
            gap = audio / "parts" / "gap.wav"
            _ff("-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(GAP), str(gap))
            parts.append(gap)
            t += GAP
    lst = audio / "parts" / "concat.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts), encoding="utf-8")
    _ff("-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(audio / "narration.wav"))
    _ff("-i", str(audio / "narration.wav"), "-c:a", "libmp3lame", "-b:a", "192k", str(audio / "narration.mp3"))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(audio / "narration.wav")], capture_output=True, text=True).stdout)
    write_json(audio / "manifest.json", {
        "created_at": now_iso(), "script_title": "The Message She Kept Deleting", "format": "short",
        "narrator": {**m["narrator"], "source": f"excerpt of {SRC.name}/audio/narration.wav"},
        "duration": round(dur, 3), "audio": str(audio / "narration.wav"), "segments": segs, "words": words})
    # The script paragraphs are exactly the spoken words, so subtitles and timings line up.
    texts[2] = texts[2][0].upper() + texts[2][1:]
    atomic_write_text(DST / "scripts" / "script_v001.md",
                      SCRIPT.format(p0=texts[0], p1=texts[1], p2=texts[2], p3=texts[3]))


def build_project() -> None:
    DST.mkdir(parents=True, exist_ok=True)
    if not (DST / "project.json").exists():
        src = read_json(SRC / "project.json")
        idea = {**src["idea"], "id": VID, "working_title": "The Message She Kept Deleting (Short)", "format": "short",
                "estimated_minutes": 1.0, "originality_notes": "Cut-down of the long video; reuses its narration."}
        write_json(DST / "project.json", {"video_id": VID, "format": "short", "idea": idea, "stage": "SCRIPT",
                                          "created_at": now_iso(), "source_video": SRC.name, "history": []})
    (DST / "research").mkdir(exist_ok=True)
    for f in ("research_report.json", "research_report.md"):
        (DST / "research" / f).write_bytes((SRC / "research" / f).read_bytes())


if __name__ == "__main__":
    build_project()
    build_audio_and_script()
    build_illustrations()
    print("Built", DST)
