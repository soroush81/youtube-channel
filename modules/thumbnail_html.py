"""Thumbnail template in HTML/CSS, rendered with headless Chromium (1280x720 PNG).

Same channel style as before (warm orange background, Anton, heavy dark outline, accent #E0552B), with CSS for
cleaner text outlines, a soft drop shadow, a glow behind the character and a subtle paper grain.
The art is an SVG drawn with the illustration kit in a 1280x720 coordinate system.
"""
from __future__ import annotations

from pathlib import Path

from modules.illustration_kit import DEFS

FONTS = Path(__file__).resolve().parent.parent / "assets" / "fonts"
ACCENT = "#E0552B"

_GRAIN = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'>"
          "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' stitchTiles='stitch'/>"
          "<feColorMatrix values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.55 0'/></filter>"
          "<rect width='100%25' height='100%25' filter='url(%23n)'/></svg>")


def page(art_svg_body: str, lines: list[tuple[str, int, bool]], glow_at=(340, 420), text_right=60, text_top=110,
         line_gap=0.92) -> str:
    """lines: (text, font size px, accent?). art_svg_body: SVG elements in a 1280x720 viewBox."""
    fonts = f"@font-face{{font-family:'Anton';src:url('{(FONTS / 'Anton-400.ttf').as_uri()}')}}" + "".join(
        f"@font-face{{font-family:'Nunito';font-weight:{w};src:url('{(FONTS / f'Nunito-{w}.ttf').as_uri()}')}}" for w in (700, 800, 900))
    spans = "".join(
        f'<div class="t{" acc" if acc else ""}" style="font-size:{fs}px;line-height:{line_gap}">{t}</div>'
        for t, fs, acc in lines)
    gx, gy = glow_at
    return f"""<html><head><style>{fonts}
html,body{{margin:0;width:1280px;height:720px;overflow:hidden}}
.wrap{{position:relative;width:1280px;height:720px;overflow:hidden;
  background:radial-gradient(120% 90% at 70% 40%,#f3a35e 0%,#e9853f 45%,#c9632b 100%)}}
.grain{{position:absolute;inset:0;background-image:url("{_GRAIN}");opacity:.10;mix-blend-mode:multiply}}
.glow{{position:absolute;left:{gx - 330}px;top:{gy - 330}px;width:660px;height:660px;border-radius:50%;
  background:radial-gradient(circle,rgba(255,236,200,.75) 0%,rgba(255,236,200,0) 68%)}}
.art{{position:absolute;inset:0}}
.vig{{position:absolute;inset:0;box-shadow:inset 0 0 160px rgba(60,20,5,.45)}}
.text{{position:absolute;right:{text_right}px;top:{text_top}px;text-align:right}}
.t{{font-family:'Anton';color:#fff;letter-spacing:1px;-webkit-text-stroke:18px #14161a;paint-order:stroke fill;
  filter:drop-shadow(0 10px 0 rgba(20,22,26,.35))}}
.acc{{color:{ACCENT}}}
</style></head><body><div class="wrap"><div class="glow"></div>
<svg class="art" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720">{DEFS}{art_svg_body}</svg>
<div class="grain"></div><div class="vig"></div><div class="text">{spans}</div></div></body></html>"""


def render(html: str, out_png: Path) -> Path:
    """Screenshot the page with the pre-installed headless Chromium (the same browser Playwright drives)."""
    import subprocess
    import tempfile

    from modules.illustration_kit import _chrome

    out_png = Path(out_png).resolve()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        pg = Path(td) / "thumb.html"
        pg.write_text(html, encoding="utf-8")
        subprocess.run([_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        "--force-device-scale-factor=1", "--window-size=1280,720", "--virtual-time-budget=2000",
                        f"--screenshot={out_png}", pg.as_uri()], check=True, capture_output=True, timeout=120)
    return out_png
