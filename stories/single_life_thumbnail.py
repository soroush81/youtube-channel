"""Main thumbnail "GLAD / IT'S OVER?": the AI art cleaned up, bigger text centred on a yellow brush.

Run: python3 -B stories/single_life_thumbnail.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PIL import Image, ImageFilter  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

from modules import ai_thumbnail as A  # noqa: E402

D = Path("data/projects/people-who-prefer-being-single/thumbnails/ai").resolve()


def patch(im, box, dy):
    """Cover a stray object with the same plain wall from dy px lower (soft edges)."""
    x0, y0, x1, y1 = box
    piece = im.crop((x0, y0 + dy, x1, y1 + dy))
    m = Image.new("L", piece.size, 0)
    m.paste(255, (8, 0 if y0 == 0 else 8, piece.width - (0 if x1 == 1280 else 8), piece.height - 8))
    im.paste(piece, (x0, y0), m.filter(ImageFilter.GaussianBlur(3)))


im = Image.open(D / "glad_street_art_v1.png").convert("RGB")
patch(im, (579, 236, 642, 298), -66)                                       # a puff of breath far from the mouth
patch(im, (1050, 30, 1280, 130), 130)                                      # half a shelf in the sky
art = D / "glad_street_art_v1_clean.png"
im.save(art)
html = A.overlay_html(art, "GLAD", "IT'S OVER?")
svg = (f'<svg style="position:absolute;inset:0" viewBox="0 0 1280 720" width="1280" height="720">{A._brush(640, 372, 596, 190)}'
       f'<g stroke="{A.YELLOW}" stroke-width="10" stroke-linecap="round"><path d="M1156,172 L1184,112"/><path d="M1182,206 L1236,172"/></g></svg>')
css = ".t{right:auto;left:640px;width:596px;text-align:center}.w{top:204px;font-size:190px}.k{top:398px;font-size:138px}"
html = html[:html.index("<svg")] + svg + html[html.index("</svg>") + 6:]
html = html.replace("</style>", css + "</style>")
out = D / "glad_street_thumb_v2.png"
page = D / "glad_street_v2.html"
page.write_text(html)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 720})
    pg.goto(page.as_uri())
    pg.evaluate("document.fonts.ready")
    pg.screenshot(path=str(out))
    b.close()
page.unlink()
print(A.checks(out, art))
A.sheet([("main", out), ("test", D / "metaphor_thumb_v2.png")], D / "compare_v4.png")
