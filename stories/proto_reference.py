"""Prototype 1: Lena reference sheet (rig v5): turnaround, expressions, hands. -> exports/previews/prototype/"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from modules import rig5 as R  # noqa: E402
from modules.character import _params  # noqa: E402
from modules.color_palette import C  # noqa: E402

OUT = ROOT / "exports" / "previews" / "prototype"


def label(x, y, s, size=26, col=None):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Nunito" font-weight="800" font-size="{size}" '
            f'fill="{col or C.dark_outline}">{s}</text>')


def sheet(D=R.LENA, title="LENA · CHARACTER REFERENCE (rig v5)") -> str:
    o = [f'<rect width="1920" height="1080" fill="{C.soft_cream}"/>',
         f'<rect x="0" y="0" width="1920" height="70" fill="{C.warm_beige}"/>', label(960, 46, title, 30),
         f'<line x1="760" y1="100" x2="760" y2="1050" stroke="{C.warm_beige}" stroke-width="3"/>']
    for i, (tn, nm) in enumerate(((0.0, "FRONT"), (0.5, "THREE-QUARTER"), (1.0, "SIDE"))):
        x = 150 + i * 235
        o.append(R.figure(D, x, 1000, 0.92, 1.0, turn=tn, expr="calm", seed="ref", shadow=True))
        o.append(label(x, 1050, nm, 20))
    exprs = [("NEUTRAL", "calm", 0), ("HAPPY", "happy", 0), ("SAD", "sad", 0), ("SURPRISED", "shocked", 0),
             ("THINKING", "thinking", 0), ("TALKING", "calm", 0.55)]
    for i, (nm, e, mo) in enumerate(exprs):
        cx, cy = 920 + (i % 3) * 300, 215 + (i // 3) * 285
        prm = _params(e)
        look = -0.6 if e == "thinking" else 0.0
        gy = -0.8 if e == "thinking" else 0.0
        o.append(f'<g transform="translate({cx},{cy}) scale(1.05)">'
                 + R.head(D, 0.15 if i % 2 else -0.1, prm, look=look, gaze_y=gy, mouth_o=mo,
                          tilt=(-5 if e == "sad" else 4 if e == "thinking" else 0), neck=False) + '</g>')
        o.append(label(cx, cy + 112, nm, 20))
    hands = [("relaxed", "RELAXED"), ("open", "OPEN PALM"), ("point", "POINT"), ("fist", "HOLD"), ("chin", "THINK")]
    for i, (shp, nm) in enumerate(hands):
        hx = 880 + i * 180
        o.append(f'<g transform="translate({hx},800) scale(2.1)">' + R.hand(0, 0, 180 if shp in ("open", "point") else 0, shp, 1, D) + '</g>')
        o.append(label(hx, 1010, nm, 18))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">{"".join(o)}</svg>'


if __name__ == "__main__":
    from modules.illustration_kit import render_svg
    OUT.mkdir(parents=True, exist_ok=True)
    n = sys.argv[1] if len(sys.argv) > 1 else "v1"
    print(render_svg(sheet(), OUT / f"lena_reference_sheet_{n}.png", 1920, 1080))
    print(render_svg(sheet(R.JESS, "JESS · CHARACTER REFERENCE (rig v5)"), OUT / f"jess_reference_sheet_{n}.png", 1920, 1080))
