"""Visual consistency test (owner, 2026-12-19): the three weakest scenes of 'time-speeds-up' rebuilt to the level of
the best scene, with the shared style (modules/style.py) and character rig (modules/character.py).

python stories/consistency_test.py   -> before/after stills + sheet in exports/previews/consistency_test/
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import stories.time_speeds_up_anim as T  # noqa: E402
from modules.character import bubble, character, ease, ease_io  # noqa: E402
from modules.style import CAST, P, defs, interior, label_pill, pendant, picture, plant, rug, shelf, window  # noqa: E402

OUT = ROOT / "exports" / "previews" / "consistency_test"


def fade(t, a, b=1e9, d_in=0.25, d_out=0.35):
    return ease((t - a) / d_in) * (1 - ease((t - b) / d_out))


def cam(body, t, a, dur, k1=1.035):
    k = 1 + (k1 - 1) * ease_io((t - a) / dur)
    return T.doc(f'<g transform="translate(960,540) scale({k:.4f}) translate(-960,-540)">{body}</g>')


# --------------------------------------------------------------------------------------------- 6 · viewers
def s_viewers2(t):
    a = T.at("Maybe you know this")
    q = T.at("Someone asks what you did")
    mouth = T.at("You open your mouth")
    blank = T.at("nothing comes out")
    body = [interior(), window(1330, 150, 440, 360, t), picture(160, 170, 300, 210, "#4f8a9a"), shelf(560, 300),
            rug(960, 960, 1300, 110), plant(130, 930, t), plant(1800, 930, t, 1.1)]
    who = [(CAST["extra_mustard"], 520, 0.8, "v1"), (CAST["lena"], 960, 0.0, "lena"), (CAST["extra_slate"], 1400, -0.8, "v2")]
    for k, (p, x, lk, seed) in enumerate(who):
        y = 975 - 760 * 0.74
        expr = [(0, "calm"), (q + 0.3, "hopeful"), (mouth + 0.2 + k * 0.2, "thinking"), (blank + 0.1 + k * 0.15, "worried")]
        open_ = [(0, 0.0), (mouth + 0.1 + k * 0.2, 1.0), (blank + 0.4, 0.0)]
        body.append(character(p, x, y, 0.74, t, full=True, expr=expr, look=[(0, lk), (blank, lk * 0.3)],
                              gaze_y=[(0, 0.0), (blank, 0.6)], tilt=[(0, 0.0), (blank + k * 0.1, (-3, 2, 4)[k])],
                              head_dy=[(0, 0.0), (blank, 4.0)], pose=[(0, "down"), (mouth + k * 0.2, "open"), (blank + 0.3, "down")],
                              rest="down", seed=seed, light=1))
        body.append(bubble(x + 120, 250, "...", fade(t, mouth + 0.2 + k * 0.25), tail_to=(x + 50, y - 120), size=48))
    body.append(label_pill(960, 110, "WHAT DID YOU DO THIS YEAR?", 42) if t > a + 0.4 else "")
    return cam("".join(body), t, a, 7)


# --------------------------------------------------------------------------------------------- 26 · tip2
def tree(x, y, k=1.0, t=0.0) -> str:
    sw = 3 * math.sin(t * 0.8 + x)
    return (f'<g transform="translate({x},{y}) scale({k})"><ellipse cx="0" cy="4" rx="120" ry="16" fill="{P["shadow"]}" opacity="0.14"/>'
            f'<path d="M-16,0 L-12,-200 L12,-200 L16,0 Z" fill="{P["wood_dark"]}"/>'
            f'<g transform="rotate({sw:.2f} 0 -200)"><circle cx="-60" cy="-250" r="80" fill="{P["leaf_dark"]}"/>'
            f'<circle cx="55" cy="-260" r="86" fill="{P["leaf_dark"]}"/><circle cx="0" cy="-320" r="96" fill="{P["leaf"]}"/>'
            f'<circle cx="-30" cy="-345" r="44" fill="{P["leaf_light"]}" opacity="0.8"/></g></g>')


def park2(t) -> str:
    return (defs() + '<rect width="1920" height="1080" fill="url(#st_sky)"/>'
            '<circle cx="1660" cy="170" r="64" fill="#f6d28b"/><circle cx="1660" cy="170" r="110" fill="#f6d28b" opacity="0.18"/>'
            + "".join(f'<ellipse cx="{(cx + t * sp) % 2200 - 140}" cy="{cy}" rx="{rx}" ry="{rx * 0.3}" fill="#ffffff" opacity="0.85"/>'
                      for cx, cy, rx, sp in ((300, 150, 90, 5), (980, 110, 70, 3), (1300, 220, 60, 4)))
            + '<path d="M0,620 Q300,540 640,600 T1300,580 T1920,600 L1920,1080 L0,1080 Z" fill="#a9c39a"/>'
            '<path d="M0,690 Q480,630 960,680 T1920,670 L1920,1080 L0,1080 Z" fill="#94b585"/>'
            '<path d="M760,1080 Q900,820 1100,700 L1180,700 Q1060,840 1020,1080 Z" fill="#e3d3b8"/>'
            + tree(220, 760, 1.1, t) + tree(1700, 740, 1.0, t) + tree(1440, 700, 0.6, t) + tree(520, 690, 0.55, t))


def bench2(x, seat_y, w=820) -> str:
    out = [f'<ellipse cx="{x}" cy="{seat_y + 220}" rx="{w * 0.55}" ry="22" fill="{P["shadow"]}" opacity="0.16"/>']
    for dx in (-w / 2 + 60, w / 2 - 80):
        out.append(f'<rect x="{x + dx}" y="{seat_y}" width="20" height="210" fill="{P["ink"]}" opacity="0.85"/>')
    for i in range(3):
        out.append(f'<rect x="{x - w / 2}" y="{seat_y - 150 + i * 42}" width="{w}" height="30" rx="8" fill="{P["wood"]}"/>')
    out.append(f'<rect x="{x - w / 2 - 10}" y="{seat_y - 8}" width="{w + 20}" height="34" rx="10" fill="{P["wood_top"]}"/>')
    return "".join(out)


def bench_front(x, seat_y, w=820) -> str:
    return (f'<rect x="{x - w / 2 - 10}" y="{seat_y - 8}" width="{w + 20}" height="34" rx="10" fill="{P["wood_top"]}"/>'
            f'<rect x="{x - w / 2 - 10}" y="{seat_y + 16}" width="{w + 20}" height="10" fill="{P["shadow"]}" opacity="0.15"/>')


def s_tip2_2(t):
    a = T.at("Second, she breaks one routine")
    j = T.talk("Since when do you eat outside", "Since when do you eat outside")
    ln = T.talk("Since Tuesday", "Since Tuesday")
    seat, s = 760, 0.85
    y = seat - 300 * s
    jin = ease_io((t - (T.at("And Jess starts showing up") - 0.2)) / 1.4)
    body = [park2(t), bench2(960, seat)]
    body.append(character(CAST["lena"], 820, y, s, t, sit=True, expr=[(0, "calm"), (ln[0], "happy")], talk=ln, words=T.WORDS,
                          look=[(0, 0.2), (j[0] - 0.3, 1.0)], tilt=[(0, 0.0), (ln[0], 3.0)], pose="down", rest="down",
                          seed="lena", gesture=0.6, light=1))
    jx = 1120 + 700 * (1 - jin)
    walking = jin < 0.98
    if walking:
        body.append(character(CAST["jess"], jx, seat + 210 - 760 * s, s, t, full=True, walk=True, look=-1.0, expr="happy", seed="jess"))
    else:
        body.append(character(CAST["jess"], 1120, y, s, t, sit=True, expr=[(0, "happy"), (j[0], "hopeful"), (ln[0] + 0.3, "laugh")],
                              talk=j, words=T.WORDS, look=-1.0, tilt=[(0, 0.0), (j[0], -3.0)], pose=[(0, "down"), (j[0], "explain_l"),
                              (j[1] + 0.2, "down")], rest="down", seed="jess", gesture=1.0, light=1))
    body.append(bench_front(960, seat))
    body.append(bubble(1330, 220, "Since when do you eat outside?", fade(t, j[0], ln[0] + 0.1), tail_to=(1120, y - 80 * s), size=40))
    body.append(bubble(640, 300, "Since Tuesday.", fade(t, ln[0]), tail_to=(820, y - 80 * s), size=48))
    body.append(T.scaled(T.sticky(80, 80, ["BREAK ONE", "ROUTINE"], rot=-4, w=240, h=220, size=34), 200, 190, T.pop(t, a, 0.3)))
    return cam("".join(body), t, a, 10, 1.03)


# --------------------------------------------------------------------------------------------- 30 · fuller
def building(x, w, h, col, base=860, t=0.0, k=0) -> str:
    y = base - h
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"/>',
           f'<rect x="{x}" y="{y}" width="{w}" height="14" fill="{P["shadow"]}" opacity="0.12"/>',
           f'<rect x="{x - 8}" y="{y - 10}" width="{w + 16}" height="16" rx="4" fill="{P["shadow"]}" opacity="0.18"/>']
    for r in range(max(1, int((h - 200) // 150))):
        for c in range(2):
            wx, wy = x + 34 + c * (w - 120) / 1 * 0.9 if False else x + 40 + c * (w - 140), y + 50 + r * 150
            lit = (k + r + c) % 3 == 0
            out.append(f'<rect x="{wx}" y="{wy}" width="60" height="78" rx="4" fill="{"#ffe3a6" if lit else "#e9eef2"}" opacity="0.92"/>'
                       f'<rect x="{wx - 6}" y="{wy + 76}" width="72" height="8" rx="3" fill="{P["shadow"]}" opacity="0.2"/>'
                       f'<line x1="{wx + 30}" y1="{wy}" x2="{wx + 30}" y2="{wy + 78}" stroke="{col}" stroke-width="4"/>')
    out.append(f'<rect x="{x + w / 2 - 34}" y="{base - 120}" width="68" height="120" rx="6" fill="{P["wood_dark"]}"/>'
               f'<path d="M{x + w / 2 - 70},{base - 150} L{x + w / 2 + 70},{base - 150} L{x + w / 2 + 56},{base - 120} L{x + w / 2 - 56},{base - 120} Z" '
               f'fill="{("#c9736b", "#4f8a9a", "#d9a441", "#6b8f71")[k % 4]}"/>')
    return "".join(out)


def street2(t, scroll=0.0) -> str:
    cols = ["#d8b4a0", "#b9c9a8", "#e3cf9e", "#c4b3cf", "#a9c3d6"]
    out = [defs(), '<rect width="1920" height="1080" fill="url(#st_sky)"/>']
    for k in range(12):                                   # far skyline (light, slower parallax)
        x = k * 220 - (scroll * 0.4) % 220 - 100
        out.append(f'<rect x="{x}" y="{330 + (k * 53) % 120}" width="200" height="600" fill="#c9d6de"/>')
    for k in range(9):
        x = k * 330 - scroll % 330 - 150
        out.append(building(x, 310, 560 - (k * 37 % 3) * 40 - (k * 53) % 70, cols[(k + int(scroll // 330)) % 5], t=t, k=k + int(scroll // 330)))
    out.append(f'<rect y="860" width="1920" height="70" fill="#cdbfb0"/><rect y="926" width="1920" height="14" fill="{P["curb"]}"/>'
               f'<rect y="940" width="1920" height="140" fill="{P["street"]}"/>')
    for k in range(4):                                    # lamp posts
        x = k * 640 - scroll % 640 + 200
        out.append(f'<rect x="{x}" y="560" width="12" height="300" fill="{P["ink"]}"/><circle cx="{x + 6}" cy="552" r="22" fill="#ffe3a6"/>'
                   f'<circle cx="{x + 6}" cy="552" r="60" fill="#ffe3a6" opacity="0.18"/>')
    return "".join(out)


def s_fuller2(t):
    a = T.at("Her year wasn't longer")
    s = 0.64
    body = [street2(t, (t - a) * 150), f'<rect width="1920" height="1080" fill="#ffffff" opacity="0.12"/>', T.snow(t, 40)]
    body.append(character(CAST["lena"], 900, 1000 - 760 * s, s, t, full=True, walk=True, expr="happy", look=0.8, seed="lena", light=1))
    body.append(f'<circle cx="985" cy="{1000 - 760 * s + 300 * s}" r="{34 + 5 * math.sin(t * 3)}" fill="{T.GLOW}" opacity="0.55"/>')
    body.append(T.scaled(T.anton(960, 150, "NOT LONGER.", 90, "#ffffff"), 960, 120, T.pop(t, a, 0.3)))
    body.append(T.scaled(T.anton(960, 270, "FULLER.", 120, P["yellow"]), 960, 230, T.pop(t, T.at("It was fuller"), 0.3)))
    return T.doc("".join(body))


PAIRS = [("viewers", T.s_viewers, s_viewers2, lambda: T.at("nothing comes out") + 0.8),
         ("tip2", T.s_tip2, s_tip2_2, lambda: T.at("Since Tuesday") + 0.3),
         ("fuller", T.s_fuller, s_fuller2, lambda: T.at("It was fuller") + 0.8)]

if __name__ == "__main__":
    from PIL import Image, ImageDraw, ImageFont

    from modules.illustration_kit import render_svg
    OUT.mkdir(parents=True, exist_ok=True)
    f = ImageFont.truetype(str(ROOT / "assets/fonts/Nunito-900.ttf"), 30)
    sheet = Image.new("RGB", (1920, len(PAIRS) * 590), "white")
    d = ImageDraw.Draw(sheet)
    for i, (name, before, after, tt) in enumerate(PAIRS):
        t = tt()
        b = render_svg(before(t), OUT / f"{name}_before.png", 1920, 1080)
        a = render_svg(after(t), OUT / f"{name}_after.png", 1920, 1080)
        sheet.paste(Image.open(b).resize((955, 537)), (0, i * 590 + 44))
        sheet.paste(Image.open(a).resize((955, 537)), (965, i * 590 + 44))
        d.text((10, i * 590 + 6), f"{name}: BEFORE", fill="#222", font=f)
        d.text((975, i * 590 + 6), f"{name}: AFTER", fill="#222", font=f)
    sheet.save(OUT / "consistency_before_after_v3.png")
    print(OUT / "consistency_before_after_v3.png")
