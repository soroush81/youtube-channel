"""Thumbnail rendering and legibility checks (local, free).

Renders a 1280x720 JPEG from a background motif + 2–4 words of text in the channel style,
then checks: word count, text/background contrast (WCAG ratio), small-size legibility
(a 168x94 preview is saved for review), and YouTube's 2 MB limit.
Thumbnails are previews for human approval — never uploaded automatically.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from modules.common import get_logger
from modules.visual_asset_manager import render_background

log = get_logger("thumbnail")

SIZE = (1280, 720)
from modules.common import ROOT

FONTS_DIR = ROOT / "assets" / "fonts"
FONT = FONTS_DIR / "Anton-400.ttf"   # channel thumbnail font (Anton, OFL), chosen by the owner (Nov 2026)
WARM = (242, 230, 216)
EMBER = (217, 142, 95)


def _lum(rgb: np.ndarray) -> np.ndarray:
    c = rgb / 255.0
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def contrast_ratio(fg: tuple[int, int, int], bg_region: np.ndarray) -> float:
    lf = float(_lum(np.array(fg, np.float32)))
    lb = float(np.percentile(_lum(bg_region.astype(np.float32)), 90))  # judge against the brightest areas
    hi, lo = max(lf, lb), min(lf, lb)
    return round((hi + 0.05) / (lo + 0.05), 2)


def _subject_right(img: Image.Image, subject: tuple[float, float], zoom: float) -> Image.Image:
    """Zoom into ``img`` so the subject (relative x, y of its head) sits on the right third, near the top."""
    cw = img.width / zoom
    ch = cw * SIZE[1] / SIZE[0]
    sx, sy = subject[0] * img.width, subject[1] * img.height
    left = min(max(0, sx - 0.70 * cw), img.width - cw)
    top = min(max(0, sy - 0.22 * ch), img.height - ch)
    return img.crop((int(left), int(top), int(left + cw), int(top + ch))).resize(SIZE, Image.LANCZOS)


def render_thumbnail(text: str, motif: str, seed: int, out: Path, accent_word: str | None = None,
                     background: Path | None = None, font_path: str | Path | None = None,
                     subject: tuple[float, float] | None = None, zoom: float = 1.45) -> dict:
    """``background``: an image (e.g. the story's illustration) used instead of a generated motif.
    ``subject``: relative (x, y) of the main character's head in that image; it is framed on the right third."""
    if background and subject:
        bg = _subject_right(Image.open(background).convert("RGB"), subject, zoom)
    elif background:
        from modules.visual_asset_manager import fit_cover
        bg = fit_cover(Image.open(background).convert("RGB"), SIZE, focus_y=0.36)  # faces, not tablecloth
    else:
        bg = render_background(motif, seed, SIZE)
    bg = bg.crop(((bg.width - SIZE[0]) // 2, (bg.height - SIZE[1]) // 2,
                  (bg.width - SIZE[0]) // 2 + SIZE[0], (bg.height - SIZE[1]) // 2 + SIZE[1]))
    # darken the left side for text
    shade = np.linspace(0.45, 1.0, SIZE[0], dtype=np.float32)[None, :, None]
    arr = np.asarray(bg, np.float32) * shade
    img = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    background = np.asarray(img).copy()  # measured for contrast BEFORE any text is drawn
    words = text.split()
    lines = [" ".join(words[:2]), " ".join(words[2:])] if len(words) > 2 and len(text) > 14 else [text]
    size = 150 if max(len(l) for l in lines) <= 10 else (132 if max(len(l) for l in lines) <= 13 else 118)
    font = ImageFont.truetype(str(font_path or FONT), size)
    d = ImageDraw.Draw(img)
    # text sits in the upper part of the frame, leaving the lower half for faces and the subject
    x, y = 80, int(SIZE[1] * (0.12 if len(lines) > 1 else 0.36))
    shadow = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    boxes = []
    for i, line in enumerate(lines):
        ly = y + i * int(size * 1.08)
        sd.text((x + 4, ly + 6), line, font=font, fill=(0, 0, 0, 170))
        boxes.append(d.textbbox((x, ly), line, font=font))
    img = Image.alpha_composite(img.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(8))).convert("RGB")
    d = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        ly = y + i * int(size * 1.08)
        cx = x
        for w in line.split(" "):
            col = EMBER if accent_word and w.strip(".,!?").lower() == accent_word.lower() else WARM
            d.text((cx, ly), w, font=font, fill=col)
            cx += d.textlength(w + " ", font=font)
    d.rectangle([x, boxes[-1][3] + 28, x + 120, boxes[-1][3] + 36], fill=EMBER)  # brand accent bar
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "JPEG", quality=90, optimize=True)
    small = out.with_name(out.stem + "_small.png")
    img.resize((168, 94), Image.LANCZOS).save(small)
    x0, y0 = boxes[0][0], boxes[0][1]
    x1, y1 = max(b[2] for b in boxes), boxes[-1][3]
    region = background[max(0, y0 - 10):y1 + 10, max(0, x0 - 10):x1 + 10]
    report = {"file": str(out), "small_preview": str(small), "text": text, "words": len(words),
              "contrast_ratio": contrast_ratio(WARM, region), "bytes": out.stat().st_size,
              "text_height_px_at_168w": round((boxes[0][3] - boxes[0][1]) * 168 / SIZE[0], 1)}
    issues = []
    if not 2 <= len(words) <= 4:
        issues.append("Use 2–4 words.")
    if report["contrast_ratio"] < 4.5:
        issues.append(f"Low contrast ({report['contrast_ratio']}:1, want ≥ 4.5:1).")
    if report["bytes"] > 2_000_000:
        issues.append("Over YouTube's 2 MB limit.")
    if report["text_height_px_at_168w"] < 9:
        issues.append("Text too small at mobile thumbnail size.")
    report["issues"] = issues
    report["passed"] = not issues
    return report
