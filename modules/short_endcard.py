"""FOLLOW end card for Shorts in the original full-screen look (owner, 2026-12-16: "آره اون کارت فالو رو اضافه کن",
after a Short got 1,200 views, 61% stayed, 40 likes and 0 subscribers).

The last frame is held for END seconds with the card on top (follow + subscribe, and an arrow to the Related-video link
under the title in the Shorts player). The narration is untouched; silence is added under the card.

    python -m modules.short_endcard <video_id>     # -> exports/<id>_final_9x16_follow.mp4
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
W, H = 1080, 1920
END = 2.8


def end_card(out: Path) -> None:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(10, 10, 20, 150))
    big = ImageFont.truetype(str(FONTS / "Anton-400.ttf"), 150)
    mid = ImageFont.truetype(str(FONTS / "Anton-400.ttf"), 78)
    d.rounded_rectangle([90, 470, W - 90, 1130], radius=40, fill="#ffffff")
    d.text((W / 2, 610), "FOLLOW", font=big, fill="#111111", anchor="mm")
    for i, line in enumerate(["FOR MORE", "PSYCHOLOGY STORIES"]):     # honest: no "every day" promise
        d.text((W / 2, 780 + i * 100), line, font=mid, fill="#111111", anchor="mm")
    d.rounded_rectangle([W / 2 - 240, 960, W / 2 + 240, 1080], radius=60, fill="#FF2E3F")
    d.text((W / 2, 1020), "SUBSCRIBE", font=mid, fill="#ffffff", anchor="mm")
    d.rectangle([0, 1170, W, 1760], fill=(14, 14, 24, 255))   # hides the burned-in caption under the card text
    d.text((W / 2, 1300), "FULL STORY: TAP THE LINK", font=mid, fill="#FFD60A", anchor="mm",
           stroke_width=8, stroke_fill="#111111")
    ax, ay = 300, 1390                                    # arrow down-left, toward the Related-video link
    d.line([(ax + 120, ay), (ax, ay + 230)], fill="#FFD60A", width=26)
    d.polygon([(ax - 40, ay + 170), (ax - 10, ay + 270), (ax + 70, ay + 205)], fill="#FFD60A")
    im.save(out)


def _dur(p: Path) -> float:
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                          "default=nw=1:nk=1", str(p)], text=True))


def add_follow_card(src: Path, out: Path, start: float | None = None, hold: float = END) -> Path:
    """start = when the card appears (e.g. the spoken follow line); default: the end of the narration."""
    dur = _dur(src)
    start = dur if start is None else start
    with tempfile.TemporaryDirectory() as t:
        card = Path(t) / "card.png"
        end_card(card)
        fc = (f"[0:v]tpad=stop_mode=clone:stop_duration={hold}[b];"
              f"[b][1:v]overlay=0:0:enable='gte(t,{start:.3f})',format=yuv420p[v];[0:a]apad=pad_dur={hold}[a]")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-loop", "1", "-i", str(card), "-filter_complex", fc,
                        "-map", "[v]", "-map", "[a]", "-t", f"{dur + hold:.3f}", "-c:v", "libx264", "-crf", "18",
                        "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)
    return out


if __name__ == "__main__":
    import json
    vid = sys.argv[1]
    prj = ROOT / "data" / "projects" / vid
    segs = json.loads((prj / "audio" / "manifest.json").read_text())["segments"]
    last = segs[-1]                                       # a spoken "Follow for more..." line shows the card as it starts
    spoken = last["display_text"].lower().startswith("follow")
    exp = prj / "exports"
    print(add_follow_card(exp / f"{vid}_final_9x16.mp4", exp / f"{vid}_final_9x16_follow.mp4",
                          start=last["start"] if spoken else None, hold=1.5 if spoken else END))
