"""AI thumbnails: 3 concepts per video -> free Cloudflare FLUX art (no text) -> our text overlay -> checks -> compare sheet.

Owner, 2026-12-19: thumbnails in the style of `docs/strategy/thumbnail_reference_overthink.png` (dark navy night room,
soft flat-vector character with a simple cute face, thought cloud holding ONE metaphor, warm lamp glow, white rounded
heavy words + black words on a yellow brush stroke). The AI draws only the picture; the words are added here so they are
always spelled right. Free models only (see modules/cf_image.py); stops when the daily cap is reached.

Concepts live in data/projects/<id>/responses/thumbnail_concepts.json:
  {"concepts": [{"key": "character", "type": "character-driven", "idea": "...", "scene": "...",
                 "line1": "WHY TIME", "line2": "SPEEDS UP", "references": []}, ...]}
Run: CLOUDFLARE_API_TOKEN=proxy-injected python -m modules.ai_thumbnail <id> [concept_key ...]
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from modules import cf_image
from modules.thumbnail_html import FONTS, render

ROOT = Path(__file__).resolve().parent.parent
YELLOW = "#f7b928"
INK = "#151833"

STYLE = ("Flat 2D vector cartoon illustration, modern minimalist YouTube thumbnail art, soft flat shapes with gentle "
         "shading, no outlines, simple cute character with dark oval eyes with a white highlight, small eyebrows and a "
         "tiny mouth, clear readable emotion, smooth clean edges, limited palette of deep navy blue with warm yellow "
         "lamp light and one soft accent colour. Not photorealistic, not 3D, not anime, not Pixar.")
LAYOUT = ("Composition: the character, the lamp and every object stay in the LEFT 55% of the frame; the RIGHT 45% is a calm, "
          "plain, dark navy wall with only a small shelf silhouette near the top right corner, left empty for a title. "
          "Absolutely no text, no letters, no words, no numbers, no logos anywhere in the image.")
LENA = ("a young woman with dark brown hair tied in a messy bun, a few loose strands, light skin, wearing a soft "
        "lavender sweater and dark navy pants")


def _next(path_stem: Path, suffix=".png") -> Path:
    n = 1
    while Path(f"{path_stem}_v{n}{suffix}").exists():
        n += 1
    return Path(f"{path_stem}_v{n}{suffix}")


def prompt_for(c: dict) -> str:
    return f"{STYLE} Scene: {c['scene']} {LAYOUT}"


def _brush(x, y, w, h, seed=3):
    rnd = random.Random(seed)
    n = 26
    pts = [(x + w * i / n, y + rnd.uniform(-6, 6)) for i in range(n + 1)]
    pts += [(x + w + rnd.uniform(-4, 18), y + h * (i + 1) / 11) for i in range(10)]
    pts += [(x + w * i / n, y + h + rnd.uniform(-6, 6)) for i in range(n, -1, -1)]
    pts += [(x + rnd.uniform(-18, 4), y + h * i / 11) for i in range(10, 0, -1)]
    return '<path d="M' + " L".join(f"{a:.0f},{b:.0f}" for a, b in pts) + f'Z" fill="{YELLOW}"/>'


def overlay_html(art: Path, line1: str, line2: str) -> str:
    fonts = "".join(f"@font-face{{font-family:'{n}';src:url('{(FONTS / f).as_uri()}')}}"
                    for n, f in [("Baloo", "Baloo2-800.ttf"), ("Anton", "Anton-400.ttf")])
    s1 = 122 if len(line1) <= 9 else max(84, int(122 * 9 / len(line1)))
    s2 = 132 if len(line2) <= 8 else max(90, int(132 * 8 / len(line2)))
    bw = min(660, int(len(line2) * s2 * 0.5) + 90)
    svg = (f'<svg style="position:absolute;inset:0" viewBox="0 0 1280 720" width="1280" height="720">'
           f'{_brush(1240 - bw, 398, bw, 160)}'
           f'<line x1="1180" y1="150" x2="1200" y2="105" stroke="{YELLOW}" stroke-width="9" stroke-linecap="round"/>'
           f'<line x1="1210" y1="185" x2="1250" y2="160" stroke="{YELLOW}" stroke-width="9" stroke-linecap="round"/></svg>')
    return f"""<html><head><style>{fonts}
html,body{{margin:0;width:1280px;height:720px;overflow:hidden}}
.bg{{position:absolute;inset:0;width:1280px;height:720px;object-fit:cover}}
.t{{position:absolute;right:52px;text-transform:uppercase;line-height:1;white-space:nowrap}}
.w{{top:236px;font-family:'Baloo';font-size:{s1}px;letter-spacing:1px;color:#fff;-webkit-text-stroke:14px {INK};
   paint-order:stroke fill;filter:drop-shadow(0 8px 0 rgba(0,0,0,.35))}}
.k{{top:404px;font-family:'Anton';font-size:{s2}px;letter-spacing:2px;color:#14120f}}
</style></head><body><img class="bg" src="{art.resolve().as_uri()}">{svg}
<div class="t w">{line1}</div><div class="t k">{line2}</div></body></html>"""


def checks(thumb: Path, art: Path) -> dict:
    """Automatic checks: title area of the ART is calm and dark (white text readable), size/format, phone preview."""
    a = np.asarray(Image.open(art).convert("RGB").resize((1280, 720))).astype(float) / 255
    region = a[200:560, 700:1240]
    lum = (0.2126 * region[..., 0] + 0.7152 * region[..., 1] + 0.0722 * region[..., 2])
    busy = float(np.abs(np.diff(lum, axis=1)).mean())
    im = Image.open(thumb)
    return {"size_ok": im.size == (1280, 720) and thumb.stat().st_size < 2_000_000,
            "title_area_luminance": round(float(lum.mean()), 3), "title_area_dark": float(lum.mean()) < 0.35,
            "title_area_busyness": round(busy, 4), "title_area_calm": busy < 0.03}


def sheet(items: list[tuple[str, Path]], out: Path) -> Path:
    """Big row (640x360) + phone-feed row (246x138, about a phone's feed size) with labels."""
    from PIL import ImageDraw, ImageFont
    n = len(items)
    W = 640 * n + 20 * (n + 1)
    canvas = Image.new("RGB", (W, 360 + 138 + 120), "#f2f2f2")
    d = ImageDraw.Draw(canvas)
    f = ImageFont.truetype(str(FONTS / "Nunito-800.ttf"), 26)
    for i, (label, p) in enumerate(items):
        x = 20 + i * 660
        im = Image.open(p).convert("RGB")
        canvas.paste(im.resize((640, 360)), (x, 20))
        canvas.paste(im.resize((246, 138)), (x, 410))
        d.text((x + 262, 450), label, fill="#222", font=f)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    return out


def run(project: str, keys: list[str] | None = None) -> list[dict]:
    pdir = ROOT / "data" / "projects" / project
    concepts = json.loads((pdir / "responses" / "thumbnail_concepts.json").read_text())["concepts"]
    if keys:
        concepts = [c for c in concepts if c["key"] in keys]
    outdir = pdir / "thumbnails" / "ai"
    results = []
    for c in concepts:
        art = _next(outdir / f"{c['key']}_art")
        try:
            usage = cf_image.generate(prompt_for(c), art, references=[ROOT / r for r in c.get("references", [])])
        except cf_image.QuotaExhausted as e:
            print(f"STOPPED (quota): {e}")
            break
        except cf_image.CloudflareImageError as e:
            print(f"STOPPED (error) at {c['key']}: {e}")
            break
        thumb = Path(str(art).replace("_art_", "_thumb_"))
        render(overlay_html(art, c["line1"], c["line2"]), thumb)
        r = {"key": c["key"], "type": c["type"], "art": str(art.relative_to(ROOT)), "thumb": str(thumb.relative_to(ROOT)),
             "neurons_estimated": usage["neurons_estimated"], "checks": checks(thumb, art), "prompt": prompt_for(c)}
        results.append(r)
        print(json.dumps({k: r[k] for k in ("key", "thumb", "neurons_estimated", "checks")}))
    if results:
        log = pdir / "responses" / "thumbnail_runs.json"
        hist = json.loads(log.read_text()) if log.exists() else []
        log.write_text(json.dumps(hist + results, indent=1))
        out = _next(pdir / "thumbnails" / "ai" / "compare")
        sheet([(f"{r['key']}", ROOT / r["thumb"]) for r in results], out)
        print("sheet:", out)
    print("today:", round(cf_image.usage_today()["neurons_estimated"]), "of cap", cf_image.cap())
    return results


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2:] or None)
