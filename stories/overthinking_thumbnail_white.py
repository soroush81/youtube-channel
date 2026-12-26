"""Test thumbnail B for psychology-of-overthinking: plain-white minimal (PsychToons lesson, AGREEMENTS 2026-12-20).
FLUX (free, Cloudflare) draws one simple figure on white with no text; our code adds black Anton words.
Run: CLOUDFLARE_API_TOKEN=proxy-injected python stories/overthinking_thumbnail_white.py
"""
from pathlib import Path
from modules import cf_image
from modules.thumbnail_html import FONTS, render

P = Path("data/projects/psychology-of-overthinking/thumbnails/ai")
P.mkdir(parents=True, exist_ok=True)
PROMPT = ("Minimalist flat 2D vector illustration on a pure plain white background, lots of empty white space. "
          "On the LEFT side only: a simple small cartoon young woman with dark brown hair in a messy bun and a soft "
          "lavender sweater, sitting and hugging her knees, worried face, simple dot eyes; above her head one big messy "
          "tangled black scribble line like a knot of thread. The RIGHT 55% of the image is completely empty white. "
          "Clean, simple, few colours: black, white, lavender. Absolutely no text, letters, numbers or logos.")


def main():
    art = P / "white_art_v1.png"
    if not art.exists():
        cf_image.generate(PROMPT, art)
    fonts = f"@font-face{{font-family:'Anton';src:url('{(FONTS / 'Anton-400.ttf').as_uri()}')}}"
    html = f"""<html><head><style>{fonts}
html,body{{margin:0;width:1280px;height:720px;overflow:hidden;background:#fff}}
.bg{{position:absolute;inset:0;width:1280px;height:720px;object-fit:cover}}
.t{{position:absolute;right:70px;font-family:'Anton';color:#111;line-height:1.02;text-align:right}}
</style></head><body><img class="bg" src="{art.resolve().as_uri()}">
<div class="t" style="top:200px;font-size:150px">WHY? WHY?</div>
<div class="t" style="top:370px;font-size:150px;color:#7a5cc4">WHY?</div></body></html>"""
    out = P / "white_thumb_v1.png"
    render(html, out)
    print(out)


if __name__ == "__main__":
    main()
