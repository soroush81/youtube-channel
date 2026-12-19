"""Bright Shorts style (owner, 2026-12-13: "شورت ها رو با فرمت گرافیکی جذاب تر بساز اینی که الانت هست خیلی بورینگه").

Same narration and illustrations as the approved Short (no new audio, no new art); only the look changes:
  - saturated colour background per Short (same colour family as its parent video's bright thumbnail)
  - a big headline at the top (Anton, white box), visible the whole time
  - the illustration as a framed card (white border, shadow), colour-boosted, with a zoom "punch" at every cut
  - big word-by-word captions (Anton, white with black outline, the spoken word in yellow, small pop)
  - a yellow progress bar at the very top
Captions sit above the Shorts UI (their centre at y ~1440 of 1920).

    from modules.short_style_v2 import render_bright_short
    render_bright_short("short-im-fine-2", headline=["WHY WE JUDGE", "OURSELVES HARDER"], colors=("#00c2a8", "#03384a"))
"""
from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from modules.common import read_json

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
W, H, FPS = 1080, 1920, 30
CARD = (150, 418, 780, 1022)          # x, y, w, h of the picture inside the frame (3:4)
BORDER = 14
CAP_Y = 1520                          # caption centre line
YELLOW = "&H000AD6FF&"                # ASS BGR for #FFD60A


def _hex(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _scenes(project: Path) -> list[tuple[Path, list[int]]]:
    """(image, paragraph indexes) in order, from the latest script's image directives."""
    script = sorted((project / "scripts").glob("script_v*.md"))[-1].read_text(encoding="utf-8")
    body = script.split("---", 2)[2]
    scenes, img, para = [], None, 0
    for block in re.split(r"\n\s*\n", body):
        block = block.strip()
        if not block or block.startswith("## ") and "\n" not in block:
            continue
        m = re.search(r"<!--\s*image:\s*(\S+)\s*-->", block)
        if m:
            img = project / "visuals" / m.group(1)
            scenes.append((img, []))
        text = "\n".join(l for l in block.splitlines() if not l.startswith("<!--") and not l.startswith("## ")).strip()
        if text:
            scenes[-1][1].append(para)
            para += 1
    return scenes


def _background(colors: tuple[str, str], headline: list[str], out: Path) -> None:
    top, bot = _hex(colors[0]), _hex(colors[1])
    im = Image.new("RGB", (W, H))
    px = im.load()
    for y in range(H):
        for x in range(0, W):
            t = min(1.0, max(0.0, (y / H) * 0.85 + (x / W) * 0.15))
            px[x, y] = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(14):                          # soft light rays behind the card
        import math
        a1, a2 = 2 * math.pi * i / 14, 2 * math.pi * i / 14 + math.pi / 28
        cx, cy = W / 2, CARD[1] + CARD[3] / 2
        d.polygon([(cx, cy), (cx + 2000 * math.cos(a1), cy + 2000 * math.sin(a1)),
                   (cx + 2000 * math.cos(a2), cy + 2000 * math.sin(a2))], fill=(255, 255, 255, 18))
    x, y, w, h = CARD
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x - BORDER + 16, y - BORDER + 22, x + w + BORDER + 16, y + h + BORDER + 22],
                                         radius=36, fill=(0, 0, 0, 110))
    im.paste(sh.filter(ImageFilter.GaussianBlur(14)), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x - BORDER, y - BORDER, x + w + BORDER, y + h + BORDER], radius=36, fill="#ffffff")
    # headline: white box, black Anton, one line per entry
    small = ImageFont.truetype(str(FONTS / "Anton-400.ttf"), 40)
    tag = "THE HUMAN SIDE  \u00b7  PSYCHOLOGY STORIES"
    tw = d.textlength(tag, font=small)
    d.rounded_rectangle([(W - tw) / 2 - 22, 34, (W + tw) / 2 + 22, 90], radius=28, fill="#111111")
    d.text((W / 2, 62), tag, font=small, fill="#FFD60A", anchor="mm")
    font = ImageFont.truetype(str(FONTS / "Anton-400.ttf"), 92)
    yy = 108
    for line in headline:
        tw = d.textlength(line, font=font)
        bx0, bx1 = (W - tw) / 2 - 28, (W + tw) / 2 + 28
        d.rounded_rectangle([bx0, yy, bx1, yy + 124], radius=18, fill="#ffffff")
        d.text((W / 2, yy + 62), line, font=font, fill="#111111", anchor="mm")
        yy += 138
    im.save(out)


END = 2.8   # seconds of end card after the narration (owner, 2026-12-16: S6 got 1,200 views and 0 subscribers)


def _end_card(out: Path) -> None:
    """Follow promise + pointer to the Related-video link (it sits under the captions, bottom left, in the Shorts player)."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(10, 10, 20, 150))
    big = ImageFont.truetype(str(FONTS / "Anton-400.ttf"), 150)
    mid = ImageFont.truetype(str(FONTS / "Anton-400.ttf"), 78)
    d.rounded_rectangle([90, 470, W - 90, 1130], radius=40, fill="#ffffff")
    d.text((W / 2, 610), "FOLLOW", font=big, fill="#111111", anchor="mm")
    for i, line in enumerate(["FOR A NEW PSYCHOLOGY", "STORY EVERY DAY"]):
        d.text((W / 2, 780 + i * 100), line, font=mid, fill="#111111", anchor="mm")
    d.rounded_rectangle([W / 2 - 240, 960, W / 2 + 240, 1080], radius=60, fill="#FF2E3F")
    d.text((W / 2, 1020), "SUBSCRIBE", font=mid, fill="#ffffff", anchor="mm")
    d.text((W / 2, 1300), "FULL STORY: TAP THE LINK", font=mid, fill="#FFD60A", anchor="mm",
           stroke_width=8, stroke_fill="#111111")
    ax, ay = 300, 1390                                    # arrow down-left, toward the Related-video link
    d.line([(ax + 120, ay), (ax, ay + 230)], fill="#FFD60A", width=26)
    d.polygon([(ax - 40, ay + 170), (ax - 10, ay + 270), (ax + 70, ay + 205)], fill="#FFD60A")
    im.save(out)


def _card(src: Path, out: Path) -> None:
    """3:4 window of the vertical illustration (top-biased: bubbles sit high, people low), colour-boosted."""
    im = Image.open(src).convert("RGB")
    cw, ch = im.width, round(im.width * 4 / 3)
    top = int(min(max(0, im.height * 0.42 - ch / 2), im.height - ch))
    im = im.crop((0, top, cw, top + ch)).resize((CARD[2] * 2, CARD[3] * 2), Image.LANCZOS)
    from PIL import ImageEnhance
    im = ImageEnhance.Color(im).enhance(1.45)
    im = ImageEnhance.Brightness(im).enhance(1.12)
    im = ImageEnhance.Contrast(im).enhance(1.08)
    im.save(out)


def _t(s: float) -> str:
    cs = int(round(s * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def _ass(words: list[dict], dur: float, out: Path) -> None:
    head = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
            "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
            "MarginR, MarginV, Encoding\n"
            "Style: Cap,Anton,112,&H00FFFFFF,&H00FFFFFF,&H00111111,&H96000000,0,0,0,0,100,100,1,0,1,9,4,5,60,60,0,1\n"
            "Style: Bar,Anton,10,&H000AD6FF,&H000AD6FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    ev = [f"Dialogue: 2,{_t(0)},{_t(dur)},Bar,,0,0,0,,{{\\pos(0,0)\\p1\\clip(0,0,0,18)"
          f"\\t(0,{int(dur * 1000)},\\clip(0,0,{W},18))}}m 0 0 l {W} 0 {W} 18 0 18"]
    # groups of up to 3 words / 16 chars, never across a paragraph or a sentence end
    groups, cur = [], []
    for w in words:
        clean = w["text"].strip()
        if cur and (len(cur) == 3 or len(" ".join(x["text"] for x in cur + [w])) > 16 or w["paragraph"] != cur[-1]["paragraph"]):
            groups.append(cur)
            cur = []
        cur.append(w)
        if re.search(r"[.?!:]\W*$", clean):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    for gi, g in enumerate(groups):
        g_end = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else dur
        g_end = min(g_end, g[-1]["end"] + 0.6)
        for wi, w in enumerate(g):
            s = w["start"]
            e = g[wi + 1]["start"] if wi + 1 < len(g) else g_end
            parts = []
            for wj, x in enumerate(g):
                txt = x["text"].upper().replace("{", "(").replace("}", ")")
                parts.append(f"{{\\c{YELLOW}}}{txt}{{\\c&H00FFFFFF&}}" if wj == wi else txt)
            pop = "{\\fscx112\\fscy112\\t(0,90,\\fscx100\\fscy100)}" if wi == 0 else ""
            ev.append(f"Dialogue: 1,{_t(s)},{_t(e)},Cap,,0,0,0,,{{\\pos({W // 2},{CAP_Y})}}{pop}{' '.join(parts)}")
    out.write_text(head + "\n".join(ev) + "\n", encoding="utf-8")


def render_bright_short(video_id: str, headline: list[str], colors: tuple[str, str], out: Path | None = None,
                        seconds: float | None = None) -> Path:
    project = ROOT / "data" / "projects" / video_id
    m = read_json(project / "audio" / "manifest.json")
    segs, dur = m["segments"], float(m["duration"])
    total = dur + END
    if seconds:
        dur = total = min(dur, seconds)
    scenes = _scenes(project)
    assert sum(len(p) for _, p in scenes) == len(segs), "paragraphs and narration segments don't line up"
    starts = [0.0] + [segs[p[0]]["start"] for _, p in scenes[1:]]
    out = out or project / "exports" / f"{video_id}_bright_9x16.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        _background(colors, headline, tmp / "bg.png")
        inputs, chains, labels = ["-loop", "1", "-i", str(tmp / "bg.png")], [], []
        n_used = 0
        for i, (img, _) in enumerate(scenes):
            s = starts[i]
            if s >= dur:
                break
            e = starts[i + 1] if i + 1 < len(scenes) else total
            e = min(e, total)
            _card(img, tmp / f"c{i}.png")
            frames = max(1, round((e - s) * FPS))
            inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{e - s:.3f}", "-i", str(tmp / f"c{i}.png")]
            z = "if(lt(on,9),1.06-0.0066*on,1.0+0.0004*(on-9))"   # a quick punch-in at the cut, then a slow push
            chains.append(f"[{i + 1}:v]zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:"
                          f"s={CARD[2]}x{CARD[3]}:fps={FPS},trim=end_frame={frames},setpts=PTS-STARTPTS[s{i}]")
            labels.append(f"[s{i}]")
            n_used += 1
        _ass([w for w in m["words"] if w["start"] < dur], total, tmp / "cap.ass")
        _end_card(tmp / "end.png")
        inputs += ["-loop", "1", "-i", str(tmp / "end.png")]
        fc = ";".join(chains) + f";{''.join(labels)}concat=n={n_used}:v=1:a=0[cards];" \
             f"[0:v][cards]overlay={CARD[0]}:{CARD[1]}:shortest=1,ass={tmp / 'cap.ass'}:fontsdir={FONTS}[base];" \
             f"[base][{n_used + 1}:v]overlay=0:0:enable='gte(t,{dur:.3f})',format=yuv420p[v];" \
             f"[{n_used + 2}:a]apad[a]"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-i", str(project / "audio" / "narration.wav"),
                        "-filter_complex", fc,
                        "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}", "-r", str(FPS),
                        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", str(out)], check=True)
    return out
