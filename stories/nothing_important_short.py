"""Short "Why Your Mom Always Says 'It's Nothing Important'" (short-nothing-important): animated 9:16 scenes.

Owner's production brief 2026-12-30: muted short-film palette (config/palette.yaml: short_film), small gestures, stillness; the centre
is Mom staying on the line after "bye" (flat waveform, running timer, long hold). Rig v4 characters, existing engine.
Timing comes from audio/manifest.json; until the narration exists, from audio/draft_manifest.json (`draft`, estimated).

Run:  python stories/nothing_important_short.py draft | stills OUT.png [scene ...] | [scene ...] | directives | sound | preview OUT.mp4
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.character import _hand, _shade, _taper, character as rig, noise  # noqa: E402
from modules.color_palette import SHORT_FILM as C  # noqa: E402
from modules.illustration_kit import svg_doc  # noqa: E402
from modules.svg_anim import ease, pop, ramp, render_animation, scaled, words_between  # noqa: E402
from stories.adhd_short import cam, txt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PRJ = ROOT / "data" / "projects" / "short-nothing-important"
DST = PRJ / "visuals" / "illustrations" / "anim"
W, H = 1080, 1920
SKIN_L, SKIN_M = "#dfb491", "#dcae8c"
LENA = dict(grown=True, light=-1, shirt=C.lavender, skin=SKIN_L, hair=C.lena_hair, hair_style="long", pants="#857a70", shoes=C.brown)
MOM = dict(grown=True, light=1, shirt=C.sage, blouse=C.cream, skin=SKIN_M, hair="#7a6354", grey="#b5a99d", hair_style="bob", mature=True, pants="#857a70", shoes=C.brown)
ORDER = ["hook", "mom_hi", "texts", "mailbox", "dog", "rain", "soup", "delete", "bye", "there", "keyline", "call", "wrong", "because", "nothing", "both", "sub"]


def _manifest():
    for f in ("manifest.json", "draft_manifest.json"):
        if (PRJ / "audio" / f).exists():
            return json.loads((PRJ / "audio" / f).read_text())
    return draft()


def draft() -> dict:
    """Estimated word timings (no audio): ~174 wpm narrator, dialogue a little slower, the script's own pauses."""
    from modules.script_format import load_script
    script = load_script(sorted((PRJ / "scripts").glob("script_v*.md"))[-1])
    paras = [p for p in script.paragraphs]
    t, words, segs = 0.0, [], []
    for i, p in enumerate(paras):
        toks, a = p.text.split(), t
        slow = .92 * (1.12 if p.raw.startswith("{") else 1.16 if "[soft]" in p.raw else 1.0)
        for w in toks:
            d = (0.115 + 0.040 * len(re.sub(r"\W", "", w))) * slow
            words.append(dict(text=w, start=round(t, 3), end=round(t + d, 3), paragraph=i))
            t += d + (0.33 if re.search(r"[.?!]\W*$", w) else 0.2 if re.search(r"[,:]\W*$", w) else 0.012)
        end = words[-1]["end"]
        segs.append(dict(index=i, start=round(a, 3), end=end, display_text=p.text, pause_after=p.pause_after))
        t = end + 0.45 + p.pause_after
    m = dict(draft=True, duration=round(words[-1]["end"] + 1.0, 3), segments=segs, words=words)
    (PRJ / "audio").mkdir(exist_ok=True)
    (PRJ / "audio" / "draft_manifest.json").write_text(json.dumps(m, indent=1))
    return m


_M = _manifest()
WORDS, SEGS, END = _M["words"], _M["segments"], _M["duration"]


def seg(i):
    return SEGS[i]["start"], SEGS[i]["end"]


def at(phrase, i):
    """Start of a phrase inside paragraph i."""
    sp = words_between([w for w in WORDS if w["paragraph"] == i], phrase)
    if not sp:
        raise KeyError(phrase)
    return sp[0]


def doc(body, cool=0.0, warm=0.0, dim=0.0) -> str:
    """Finish a frame: the story palette stays as given (no brand()), one soft wash for the temperature, a light vignette."""
    d = ('<defs><radialGradient id="vg" cx=".5" cy=".42" r=".85"><stop offset=".6" stop-color="#34383d" stop-opacity="0"/><stop offset="1" stop-color="#34383d" stop-opacity=".34"/></radialGradient>'
         f'<radialGradient id="amb"><stop offset="0" stop-color="#34383d" stop-opacity=".42"/><stop offset=".55" stop-color="#34383d" stop-opacity=".2"/><stop offset="1" stop-color="#34383d" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="down" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a3d34" stop-opacity=".34"/><stop offset="1" stop-color="#4a3d34" stop-opacity="0"/></linearGradient>'
         '<linearGradient id="up" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#67564b" stop-opacity=".26"/><stop offset="1" stop-color="#67564b" stop-opacity="0"/></linearGradient><radialGradient id="lamp"><stop offset="0" stop-color="#ffe9c4" stop-opacity=".85"/><stop offset=".5" stop-color="#ffe0b0" stop-opacity=".28"/><stop offset="1" stop-color="#ffe0b0" stop-opacity="0"/></radialGradient>'
         '<filter id="soft" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="8" stdDeviation="12" flood-color="#34383d" flood-opacity=".25"/></filter></defs>')
    wash = ""
    for k, c in ((cool, C.dusty_blue), (warm, "#e8b98f")):
        if k > 0.01:
            wash += f'<rect width="{W}" height="{H}" fill="{c}" opacity="{k:.3f}" style="mix-blend-mode:multiply"/>'
    if dim > 0.01:
        wash += f'<rect width="{W}" height="{H}" fill="{C.charcoal}" opacity="{dim:.3f}"/>'
    wash += f'<rect width="{W}" height="{H}" fill="{C.charcoal}" opacity=".25" style="mix-blend-mode:soft-light"/>'
    return svg_doc(d + body + wash + f'<rect width="{W}" height="{H}" fill="url(#vg)"/>', W, H)


def talk(i):
    a, b = seg(i)
    return dict(talk=(a, b), words=WORDS)


# ------------------------------------------------------------------------------------------------ people
def ear_phone(side=1, glow=True):
    """Phone between hand and cheek; follows the hand."""
    def f(hands, s):
        x, y = hands[0 if side < 0 else 1]
        return (f'<g transform="translate({x - side * 6 * s:.1f},{y - 6 * s:.1f}) rotate({side * 9})"><rect x="{-13 * s:.1f}" y="{-60 * s:.1f}" width="{26 * s:.1f}" height="{120 * s:.1f}" rx="{9 * s:.1f}" fill="{C.charcoal}"/>'
                f'<rect x="{(-13 if side > 0 else 7) * s:.1f}" y="{-54 * s:.1f}" width="{6 * s:.1f}" height="{108 * s:.1f}" rx="{3 * s:.1f}" fill="{"#f6e6c8" if glow else "#555b62"}"/></g>')
    return f


def shade(x, y, w, h, k=1.0) -> str:
    """Soft shadow that starts at the top edge (under a shelf, a counter lip, a frame)."""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#down)" opacity="{k}"/>'


def behind(x, y, s, d=1, k=1.0) -> str:
    """Soft shade a person throws on what is behind them: lifts them off the background."""
    return f'<ellipse cx="{x - d * 26 * s:.0f}" cy="{y - 60 * s:.0f}" rx="{150 * s:.0f}" ry="{170 * s:.0f}" fill="url(#amb)" opacity="{.8 * k}"/><ellipse cx="{x - d * 30 * s:.0f}" cy="{y + 170 * s:.0f}" rx="{210 * s:.0f}" ry="{270 * s:.0f}" fill="url(#amb)" opacity="{k}"/>'


def mom(x, y, s, t, expr="calm", side=1, **kw):
    kw.setdefault("pose", "ear_r" if side > 0 else "ear_l")
    kw.setdefault("rest", "table")
    if "held" not in kw:
        kw["held"] = ear_phone(side)
    return behind(x, y, s, 1) + rig(MOM, x, y, s, t, expr=expr, seed="mom", light=1, **kw)


def lena(x, y, s, t, expr="calm", **kw):
    kw.setdefault("pose", "phone_r")
    kw.setdefault("rest", "table")
    return behind(x, y, s, -1) + rig(LENA, x, y, s, t, expr=expr, seed="lenaS", light=-1, **kw)


def hand_phone(x, y, s, glow=1.0, side=1) -> str:
    """Back of a phone held in front of the chest (rig pose phone_r / phone_l), light on the holder."""
    px, py = x + side * 24 * s, y + 92 * s
    return (f'<circle cx="{px}" cy="{py - 60 * s}" r="{190 * s}" fill="url(#lamp)" opacity="{.35 * glow:.2f}"/>'
            f'<g transform="translate({px},{py}) rotate({-4 * side})"><rect x="{-36 * s}" y="{-62 * s}" width="{72 * s}" height="{124 * s}" rx="{13 * s}" fill="{C.charcoal}"/>'
            f'<rect x="{-32 * s}" y="{-58 * s}" width="{64 * s}" height="{116 * s}" rx="{10 * s}" fill="#454b52"/><circle cx="{-18 * s}" cy="{-46 * s}" r="{7 * s}" fill="#2b2f33"/></g>'
            + "".join(f'<ellipse cx="{px + side * 33 * s}" cy="{py + (18 + k * 17) * s}" rx="{13 * s}" ry="{8 * s}" fill="{SKIN_L}"/>' for k in range(3)))


# ------------------------------------------------------------------------------------------------ places
def raindrops(t, x, y, w, h, n=40, k=1.0, col=None) -> str:
    """Soft rain on a window: thin falling lines plus a few drops sliding on the glass."""
    q, o = random.Random(4), ""
    for _ in range(int(n * k)):
        a, b, u = q.random() * w, q.random() * h, q.uniform(.8, 1.2)
        o += f"M{x + a:.0f},{y + (b + t * 520 * u) % (h + 50) - 50:.0f} l-5,40 "
    d = f'<path d="{o}" stroke="{col or "#c3ced6"}" stroke-width="3" stroke-linecap="round" opacity=".5" fill="none"/>'
    for i in range(int(9 * k)):
        a, v, ph = q.random() * w, q.uniform(16, 44), q.random() * h
        yy = y + (ph + v * t) % h
        d += f'<path d="M{x + a:.0f},{yy - 46:.0f} V{yy:.0f}" stroke="#dfe6ea" stroke-width="3" opacity=".25"/><ellipse cx="{x + a:.0f}" cy="{yy:.0f}" rx="5" ry="8" fill="#e6ecef" opacity=".7"/>'
    return d


def pane(x, y, w, h, inside, frame=None) -> str:
    fr = frame or C.brown
    cid = f"pn{int(x)}{int(y)}{int(w)}"
    return (f'<rect x="{x - 22}" y="{y - 22}" width="{w + 44}" height="{h + 44}" rx="10" fill="{fr}"/><clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{cid})">{inside}</g>'
            f'<rect x="{x + w / 2 - 7}" y="{y}" width="14" height="{h}" fill="{fr}"/><rect x="{x - 44}" y="{y + h + 16}" width="{w + 88}" height="26" rx="7" fill="{_shade(fr, -.14)}"/>')


def curtain(x, y, w, h, side, t, col=None) -> str:
    c = col or C.beige
    sw = 5 * math.sin(t * .7 + side)
    return (f'<path d="M{x},{y} H{x + w} Q{x + w * .8 + sw:.1f},{y + h * .5} {x + w * (.94 if side < 0 else 1.0) + sw:.1f},{y + h} H{x + sw * .5:.1f} Q{x + w * .15 + sw:.1f},{y + h * .5} {x},{y} Z" fill="{c}"/>'
            + "".join(f'<path d="M{x + w * k:.0f},{y} Q{x + w * k + sw:.1f},{y + h * .5} {x + w * k + sw:.1f},{y + h}" stroke="{_shade(c, -.1)}" stroke-width="7" fill="none" opacity=".7"/>' for k in (.3, .55, .8)))


def sky(x, y, w, h, kind) -> str:
    a, b = {"day": ("#c3ced6", "#e6e2d8"), "dusk": ("#8c9ead", "#e3c4ac"), "night": ("#434d59", "#5f6f7e")}[kind]
    gid = f"sk{kind}"
    return f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{gid})"/>'


def city(x, y, w, h, night=True) -> str:
    q, o, cx = random.Random(9), "", x
    base = "#3d4650" if night else "#9fabb4"
    while cx < x + w:
        bw, bh = q.randint(60, 110), q.randint(int(h * .22), int(h * .55))
        o += f'<rect x="{cx}" y="{y + h - bh}" width="{bw}" height="{bh}" fill="{_shade(base, q.uniform(-.1, .08))}"/>'
        if night:
            o += "".join(f'<rect x="{cx + 14 + 26 * i}" y="{y + h - bh + 18 + 34 * j}" width="12" height="16" rx="2" fill="#ecd3a8" opacity=".75"/>' for i in range((bw - 16) // 26) for j in range((bh - 20) // 34) if q.random() < .4)
        cx += bw + 4
    return o


def garden(x, y, w, h, kind="day") -> str:
    """Mom's view: a quiet street, one tree, the neighbours' fence."""
    g = {"day": C.sage, "dusk": "#7f8d78", "night": "#56625a"}[kind]
    f = {"day": "#e4d8c6", "dusk": "#c9b7a2", "night": "#8d8579"}[kind]
    o = f'<path d="M{x},{y + h * .62} Q{x + w * .4},{y + h * .5} {x + w},{y + h * .6} V{y + h} H{x} Z" fill="{g}"/>'
    o += f'<rect x="{x + w * .77}" y="{y + h * .3}" width="16" height="{h * .4}" fill="{C.brown}"/><ellipse cx="{x + w * .785}" cy="{y + h * .27}" rx="{w * .16}" ry="{h * .17}" fill="{_shade(g, -.12)}"/><ellipse cx="{x + w * .75}" cy="{y + h * .23}" rx="{w * .08}" ry="{h * .08}" fill="{_shade(g, .1)}"/>'
    return o + fence(x, y + h * .7, w, h * .3, f)


def fence(x, y, w, h, f) -> str:
    n = max(5, int(w / 58))
    q = w / n
    return "".join(f'<path d="M{x + i * q + 3:.1f},{y + 14} L{x + (i + .5) * q:.1f},{y - 6} L{x + (i + 1) * q - 3:.1f},{y + 14} V{y + h} H{x + i * q + 3:.1f} Z" fill="{f}"/>' for i in range(n)) + f'<rect x="{x}" y="{y + h * .34}" width="{w}" height="14" fill="{_shade(f, -.12)}"/>'


def clock(x, y, r, t) -> str:
    sec = math.floor(t) + ease(min(1, (t % 1) / .12))
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{C.terracotta}"/><circle cx="{x}" cy="{y}" r="{r - 11}" fill="#f8f2e7"/><path d="M{x},{y} L{x - r * .36:.1f},{y - r * .3:.1f} M{x},{y} L{x + r * .1:.1f},{y - r * .58:.1f}" stroke="{C.charcoal}" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M{x},{y} L{x + r * .62 * math.sin(sec * math.pi / 30):.1f},{y - r * .62 * math.cos(sec * math.pi / 30):.1f}" stroke="{C.terracotta}" stroke-width="3.5" stroke-linecap="round"/><circle cx="{x}" cy="{y}" r="6" fill="{C.charcoal}"/>')


def photo(x, y, w=150, h=180) -> str:
    """The one framed photo in Mom's kitchen: the two of them."""
    def p(cx, cy, k, shirt, hair):
        return f'<path d="M{cx - 34 * k},{cy + 74 * k} V{cy + 44 * k} Q{cx - 34 * k},{cy + 26 * k} {cx},{cy + 26 * k} Q{cx + 34 * k},{cy + 26 * k} {cx + 34 * k},{cy + 44 * k} V{cy + 74 * k} Z" fill="{shirt}"/><circle cx="{cx}" cy="{cy}" r="{29 * k}" fill="{hair}"/><circle cx="{cx}" cy="{cy + 5 * k}" r="{22 * k}" fill="{SKIN_L}"/><path d="M{cx - 21 * k},{cy} Q{cx},{cy - 28 * k} {cx + 21 * k},{cy} Q{cx},{cy - 12 * k} {cx - 21 * k},{cy} Z" fill="{hair}"/>'
    cid = f"ph{int(x)}"
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{C.brown}"/><clipPath id="{cid}"><rect x="{x + 13}" y="{y + 13}" width="{w - 26}" height="{h - 26}"/></clipPath><g clip-path="url(#{cid})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#dfe3dd"/>'
            + p(x + w * .37, y + h * .46, 1.05, C.sage, "#7a6354") + p(x + w * .68, y + h * .62, .8, C.lavender, C.lena_hair) + '</g>')


def pendant(x, y, on=1.0) -> str:
    return (f'<circle cx="{x}" cy="{y + 60}" r="430" fill="url(#lamp)" opacity="{.75 * on:.2f}"/><path d="M{x},-300 V{y}" stroke="{C.charcoal}" stroke-width="6"/><path d="M{x - 92},{y + 74} Q{x - 78},{y - 10} {x},{y - 14} Q{x + 78},{y - 10} {x + 92},{y + 74} Z" fill="{C.terracotta}"/>'
            f'<ellipse cx="{x}" cy="{y + 74}" rx="92" ry="11" fill="#fbeed3"/>')


def kitchen(t, kind="dusk", win=True, lampx=250, flip=False) -> str:
    """Mom's kitchen: cream wall, tiles, shelf with jars, window with beige curtains, clock, the photo. People stand behind island()."""
    o = f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 700}" fill="{C.cream}"/><rect x="-300" y="820" width="{W + 600}" height="420" fill="#e4d6c1"/><rect x="-300" y="330" width="{W + 600}" height="490" fill="url(#up)" opacity=".55"/>' + shade(-300, 820, W + 600, 90, .5) + f''
    o += "".join(f'<path d="M-300,{y} H{W + 300}" stroke="#d2c2aa" stroke-width="4"/>' for y in (820, 915, 1010, 1105)) + "".join(f'<path d="M{x + (48 if j % 2 else 0)},{820 + 95 * j} v95" stroke="#d2c2aa" stroke-width="4"/>' for j in range(4) for x in range(-300, W + 300, 96))
    if win:
        x, y, w, h = (90 if flip else 640), 250, 350, 470
        o += f'<rect x="{x - 50}" y="{y - 10}" width="{w + 130}" height="{h + 90}" rx="30" fill="{C.charcoal}" opacity=".10"/>' + pane(x, y, w, h, sky(x, y, w, h, kind) + garden(x, y, w, h, kind)) + f'<rect x="{x - 80}" y="212" width="510" height="13" rx="6" fill="{C.brown}"/>' + curtain(x - 74, 222, 96, 560, -1, t) + curtain(x + 328, 222, 96, 560, 1, t)
    o += f'<g transform="translate({690 if flip else 0},0)">' + shade(30, 656, 330, 70, .8) + f'<rect x="30" y="640" width="330" height="18" rx="5" fill="{C.brown}"/>'
    for jx, c, jh in ((52, C.terracotta, 88), (124, C.sage, 112), (196, "#e7d3a9", 96)):
        o += f'<rect x="{jx}" y="{640 - jh}" width="58" height="{jh}" rx="10" fill="{c}"/><rect x="{jx + 4}" y="{640 - jh - 12}" width="50" height="16" rx="5" fill="{C.brown}"/><rect x="{jx + 12}" y="{640 - jh * .62:.0f}" width="34" height="26" rx="4" fill="#f8f2e7" opacity=".85"/>'
    o += f'<g transform="translate(310,640)"><path d="M-24,0 L-18,-50 H18 L24,0 Z" fill="{C.dusty_blue}"/>' + "".join(f'<ellipse cx="{a * .5}" cy="-84" rx="11" ry="38" fill="{C.sage}" transform="rotate({a + 2 * math.sin(t + a):.1f} 0 -50)"/>' for a in (-38, -12, 14, 40)) + '</g>'
    o += f'<rect x="68" y="330" width="160" height="190" rx="8" fill="{C.charcoal}" opacity=".2"/>' + photo(60, 318, 160, 190) + '</g>'
    cx = 610 if flip else 440
    return o + f'<circle cx="{cx + 7}" cy="430" r="62" fill="{C.charcoal}" opacity=".18"/>' + clock(cx, 420, 62, t) + pendant(lampx, 70, 1 if kind != "day" else .55)


def island(y=1210, props="") -> str:
    return (f'<rect x="-300" y="{y}" width="{W + 600}" height="46" rx="8" fill="{_shade(C.beige, .25)}"/><rect x="-300" y="{y + 40}" width="{W + 600}" height="18" fill="{C.charcoal}" opacity=".12"/><rect x="-300" y="{y + 46}" width="{W + 600}" height="1000" fill="#94877a"/>'
            + "".join(f'<rect x="{x}" y="{y + 86}" width="310" height="900" rx="10" fill="#a4978a"/><rect x="{x + 125}" y="{y + 112}" width="60" height="12" rx="6" fill="{C.brown}"/>' for x in (-120, 220, 560, 900)) + shade(-300, y + 46, W + 600, 170, 1.0) + props)


def mug(x, y, c=None, t=None) -> str:
    c = c or C.terracotta
    st = "" if t is None else "".join(f'<path d="M{x - 12 + 22 * i},{y - 96} q{10 * math.sin(t * 1.6 + i):.1f},-24 0,-46 q{-10 * math.sin(t * 1.6 + i):.1f},-22 0,-40" stroke="#fffaf0" stroke-width="7" fill="none" stroke-linecap="round" opacity=".4"/>' for i in range(2))
    return st + f'<ellipse cx="{x + 6}" cy="{y + 2}" rx="52" ry="8" fill="{C.charcoal}" opacity=".22"/><path d="M{x + 34},{y - 66} q34,2 30,30 q-6,20 -34,16" stroke="{c}" stroke-width="12" fill="none"/><path d="M{x - 40},{y - 84} H{x + 40} L{x + 34},{y - 6} Q{x + 32},{y} {x + 24},{y} H{x - 24} Q{x - 32},{y} {x - 34},{y - 6} Z" fill="{c}"/><ellipse cx="{x}" cy="{y - 84}" rx="40" ry="8" fill="{_shade(c, -.25)}"/>'


def bowl(x, y, k=1.0, c=None) -> str:
    c = c or C.dusty_blue
    return f'<ellipse cx="{x}" cy="{y + 3}" rx="{74 * k}" ry="9" fill="{C.charcoal}" opacity=".18"/><path d="M{x - 86 * k},{y - 62 * k} H{x + 86 * k} Q{x + 78 * k},{y} {x + 26 * k},{y} H{x - 26 * k} Q{x - 78 * k},{y} {x - 86 * k},{y - 62 * k} Z" fill="{c}"/><ellipse cx="{x}" cy="{y - 62 * k}" rx="{86 * k}" ry="{15 * k}" fill="{_shade(c, .3)}"/>'


def living(t, night=0.0, rain=0.0) -> str:
    """Lena's apartment: quiet cream room gone cool, window over the city, a lamp, the jacket on its hook."""
    n = night
    wall = "#ddd5c9" if n < .5 else "#7f848e"
    o = f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 700}" fill="{wall}"/><rect x="-300" y="500" width="{W + 600}" height="1000" fill="url(#up)"/><ellipse cx="900" cy="560" rx="170" ry="210" fill="url(#amb)" opacity=".6"/>'
    x, y, w, h = 110, 210, 420, 560
    k = "night" if n > .5 else "day"
    o += pane(x, y, w, h, sky(x, y, w, h, k) + city(x, y, w, h, n > .5) + (raindrops(t, x, y, w, h, 44, rain) if rain > 0 else ""), _shade(C.brown, .12 if n < .5 else -.12))
    cc = C.beige if n < .5 else "#8d857f"
    o += f'<rect x="20" y="164" width="600" height="13" rx="6" fill="{C.brown}"/>' + curtain(24, 174, 90, 690, -1, t, cc) + curtain(524, 174, 90, 690, 1, t, cc)
    # jacket on a hook
    jc = C.terracotta if n < .5 else "#a4705d"
    o += (f'<rect x="812" y="330" width="150" height="20" rx="8" fill="{C.brown}"/><path d="M886,350 v22" stroke="{C.charcoal}" stroke-width="9" stroke-linecap="round"/><path d="M886,372 C850,380 824,392 814,424 L790,660 Q792,674 812,676 L830,676 L834,700 H940 L944,676 L962,674 Q982,672 980,656 L958,424 C948,392 922,380 886,372 Z" fill="{jc}"/>'
          f'<path d="M886,388 V698 M846,440 L834,676 M928,440 L940,676" stroke="{_shade(jc, -.18)}" stroke-width="6" fill="none"/><path d="M856,382 Q886,420 916,382 Q886,362 856,382 Z" fill="{_shade(jc, -.2)}"/>')
    if n > .5:
        o += f'<circle cx="985" cy="760" r="470" fill="url(#lamp)" opacity=".62"/>'
    lm = "#f4e2bf" if n > .5 else C.beige
    return o + f'<path d="M985,820 V1500" stroke="{C.brown}" stroke-width="13"/><path d="M910,840 L940,720 H1030 L1060,840 Z" fill="{lm}"/>'


def sofa(n=0.0) -> str:
    c = "#bcac97" if n < .5 else "#82776f"
    d = _shade(c, -.1)
    return (f'<rect x="-300" y="1440" width="{W + 600}" height="1100" fill="{"#a5907c" if n < .5 else "#6b615b"}"/><rect x="60" y="860" width="960" height="560" rx="90" fill="{c}"/>' + shade(84, 1130, 912, 110, .0) + f'<ellipse cx="540" cy="1590" rx="560" ry="40" fill="url(#amb)"/><path d="M540,880 V1260" stroke="{d}" stroke-width="7"/>'
            f'<rect x="84" y="1230" width="912" height="190" rx="50" fill="{_shade(c, .08)}"/><path d="M540,1240 V1410" stroke="{d}" stroke-width="7"/><rect x="60" y="1390" width="960" height="150" rx="34" fill="{d}"/><rect x="120" y="1530" width="40" height="70" fill="{C.brown}"/><rect x="920" y="1530" width="40" height="70" fill="{C.brown}"/>')


def sofa_front(n=0.0) -> str:
    """Arms and cushion, drawn over a seated person's sides."""
    c = "#bcac97" if n < .5 else "#82776f"
    return "".join(f'<rect x="{x}" y="1080" width="150" height="450" rx="66" fill="{_shade(c, -.05)}"/><rect x="{x + 20}" y="1096" width="110" height="60" rx="30" fill="{_shade(c, .1)}"/>' for x in (-10, 940)) + f'<g transform="rotate(-12 860 1180)"><rect x="780" y="1090" width="180" height="170" rx="36" fill="{C.sage if n < .5 else "#75826e"}"/></g>'


# ------------------------------------------------------------------------------------------------ phone screens
def wave(x, y, w, h, t, level=1.0, n=38, played=1.0, col=None, off="#cfc4b4") -> str:
    """Waveform bars; level 0 = the line is open but nobody speaks (flat, breathing a little)."""
    q, o, col = random.Random(12), "", col or C.terracotta
    for i in range(n):
        a = q.uniform(.25, 1) * (.55 + .45 * math.sin(i * .9 + t * 9))
        hh = max(7, h * a * level) + (2 * math.sin(t * 2 + i * .6) if level < .1 else 0)
        o += f'<rect x="{x + w * i / n:.1f}" y="{y - hh / 2:.1f}" width="{w / n * .55:.1f}" height="{hh:.1f}" rx="5" fill="{col if i / n <= played else off}"/>'
    return o


def screen(inner, t, y=110, bg="#f8f2e7", night=0.0, sleeve=True, thumb=None, press=0.0) -> str:
    """Big phone close-up over Lena's lap; thumb = (x, y) of the thumb tip on the glass (None = resting on the edge)."""
    b = "#b9b0a6" if night < .5 else "#6d6a6c"
    o = f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 700}" fill="{b}"/><path d="M-60,1330 Q540,1060 1140,1330 V2300 H-60 Z" fill="#857a70" opacity=".85"/><path d="M540,1200 V2300" stroke="#776c62" stroke-width="16"/><circle cx="540" cy="620" r="860" fill="url(#lamp)" opacity=".4"/>'
    o += f'<path d="M250,1900 C190,1600 250,1420 350,1290 H800 C880,1420 900,1640 850,1920 Z" fill="{SKIN_L}"/>'
    o += f'<g filter="url(#soft)"><rect x="170" y="{y}" width="740" height="1272" rx="78" fill="{C.charcoal}"/></g><clipPath id="scr"><rect x="192" y="{y + 22}" width="696" height="1228" rx="60"/></clipPath><g clip-path="url(#scr)"><rect x="192" y="{y + 22}" width="696" height="1228" fill="{bg}"/>{inner}</g><rect x="470" y="{y + 40}" width="140" height="30" rx="15" fill="{C.charcoal}"/>'
    o += "".join(f'<rect x="868" y="{y + 640 + 104 * i}" width="66" height="84" rx="33" fill="{_shade(SKIN_L, -.05)}"/>' for i in range(4))
    o += f'<path d="M330,1420 C200,1330 120,1180 134,{y + 700} C140,{y + 640} 214,{y + 640} 216,{y + 704} C218,1040 226,1190 330,1360 L380,1420 Z" fill="{SKIN_L}"/><path d="M146,{y + 716} C150,{y + 672} 202,{y + 672} 204,{y + 716} L203,{y + 742} Q176,{y + 756} 148,{y + 742} Z" fill="#f1d3bd"/>'
    if sleeve:
        o += f'<path d="M180,1960 C190,1790 250,1720 300,1690 H830 C880,1730 930,1800 940,1960 Z" fill="{C.lavender}"/><path d="M290,1716 Q560,1764 842,1716" stroke="{_shade(C.lavender, -.12)}" stroke-width="30" fill="none"/>'
    if thumb:                                                              # the other hand: a pointing finger, knuckles, wrist, sleeve
        tx, ty = thumb
        d = _shade(SKIN_L, -.1)
        o += (f'<g transform="translate({tx:.1f},{ty - 0:.1f}) rotate(-27) scale({1 - .03 * press:.3f})" filter="url(#soft)">' + _taper((40, 560), (90, 1500), 250, 330, C.lavender) + f'<path d="M-92,500 Q34,540 168,496" stroke="{_shade(C.lavender, -.12)}" stroke-width="34" fill="none" stroke-linecap="round"/>'
              + f'<path d="M-46,200 C-62,300 -70,380 -56,494 H136 C156,400 168,330 160,262 C154,206 110,186 60,190 Z" fill="{SKIN_L}"/>' + _taper((0, 34), (-4, 250), 66, 86, SKIN_L)
              + "".join(f'<rect x="{q}" y="{196 + z}" width="62" height="112" rx="31" fill="{_shade(SKIN_L, -.03)}"/><path d="M{q + 4},{226 + z} v52" stroke="{d}" stroke-width="5" stroke-linecap="round"/>' for q, z in ((36, 0), (76, 12), (112, 28)))
              + f'<path d="M-46,330 C-84,300 -78,236 -44,214 C-20,206 4,240 6,280 C6,330 -10,360 -46,330 Z" fill="{SKIN_L}"/><path d="M-22,4 Q0,-8 22,4 V26 Q0,40 -22,26 Z" fill="#f1d3bd"/></g>')
    return o


FULL = (.34, .21, .46, .28, .52, .18, .4, .3, .25)
SECS = ("0:31", "0:24", "0:42", "0:28", "0:19", "0:37", "0:26", "0:33", "0:22")


def vm_list(t, y=110, scroll=0.0, sel=None, done=0.0, count="9") -> str:
    """Nine rows, all Mom. The line under each row shows how far it was played: never to the end (done -> 1 fills and saves them)."""
    o = ""
    for i in range(9):
        yy = y + 226 + 110 * i - scroll
        k = ease(max(0, min(1, done * 5 - i * .4)))
        o += (f'<rect x="192" y="{yy - 62}" width="696" height="110" fill="{"#efe3d0" if sel == i else "#f8f2e7"}"/>' + (f'<circle cx="236" cy="{yy - 12}" r="11" fill="{C.terracotta}" opacity="{1 - k:.2f}"/>')
              + txt(270, yy + 4, "Mom", 50, C.charcoal, 800, "start") + txt(842, yy + 2, SECS[i], 42, "#786d62", 800, "end")
              + f'<rect x="270" y="{yy + 22}" width="572" height="8" rx="4" fill="#e2d7c6"/><rect x="270" y="{yy + 22}" width="{572 * (FULL[i] + (1 - FULL[i]) * k):.0f}" height="8" rx="4" fill="{C.terracotta}"/>')
        if k > 0:
            o += scaled(f'<path d="M424,{yy - 34} h30 v46 l-15,-12 l-15,12 Z" fill="{C.terracotta}"/>', 439, yy - 12, k)
    return o + f'<rect x="192" y="{y}" width="696" height="152" fill="#f8f2e7"/>' + txt(236, y + 124, "Voicemail", 60, C.charcoal, 900, "start") + (scaled(f'<circle cx="808" cy="{y + 104}" r="38" fill="{C.terracotta}"/>' + txt(808, y + 120, count, 46, "#fffaf0"), 808, y + 104, 1) if count else "")


def player(t, secs, level, y=110, played=.6, hot=None, call=0.0) -> str:
    """Playback screen: Mom, waveform, running timer, Delete and Call."""
    ini = f'<circle cx="540" cy="{y + 250}" r="104" fill="{C.sage}"/><circle cx="540" cy="{y + 226}" r="52" fill="#7a6354"/><circle cx="540" cy="{y + 236}" r="39" fill="{SKIN_M}"/><path d="M502,{y + 232} Q520,{y + 180} 578,{y + 230} Q540,{y + 206} 502,{y + 232} Z" fill="#7a6354"/><path d="M474,{y + 330} Q486,{y + 288} 540,{y + 286} Q594,{y + 288} 606,{y + 330} Q540,{y + 372} 474,{y + 330} Z" fill="{C.cream}"/>'
    o = ini + txt(540, y + 440, "Mom", 78, C.charcoal, 900) + txt(540, y + 494, "Voicemail", 46, "#786d62", 700)
    o += wave(252, y + 640, 576, 170, t, level, played=played) + txt(540, y + 830, f"0:{int(secs):02d}", 92, C.terracotta if level < .1 else C.charcoal, 900)
    for x, lab, c, h in ((410, "Delete", "#b9b0a6", hot == "delete"), (716, "Call", C.sage, hot == "call")):
        yy = y + 1010
        k = 1 + (.07 * math.sin(t * 6) if h else 0)
        ic = f'<path d="M{x - 24},{yy - 20} H{x + 24} M{x - 10},{yy - 20} v-10 h20 v10 M{x - 18},{yy - 12} L{x - 14},{yy + 28} H{x + 14} L{x + 18},{yy - 12}" stroke="#fffaf0" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' if lab == "Delete" else f'<path d="M{x - 26},{yy - 22} q10,-14 20,0 q4,12 -4,18 q8,18 24,24 q8,-8 18,-2 q12,12 -4,20 q-26,6 -46,-24 q-14,-22 -8,-36 Z" fill="#fffaf0"/>'
        o += scaled(f'<circle cx="{x}" cy="{yy}" r="{72 + 8 * call * (lab == "Call")}" fill="{c}"/>' + ic, x, yy, k) + txt(x, yy + 116, lab, 46, "#544c45", 800)
    return o


def pill(t, secs, level, k=1.0, x=540, y=150) -> str:
    """Small 'this is a voicemail' tag over Mom's scenes: waveform + running time."""
    return f'<g opacity="{k:.2f}" filter="url(#soft)"><rect x="{x - 205}" y="{y - 52}" width="410" height="104" rx="52" fill="#fbf6ec"/>' + wave(x - 168, y, 214, 56, t, level, 20) + txt(x + 128, y + 15, f"0:{int(secs):02d}", 52, C.terracotta if level < .1 else C.charcoal, 900) + "</g>"


def speak(t, i) -> float:
    a, b = seg(i)
    if a < t < b:
        return max(.3, _speak(t, i))
    return _speak(t, i)


def _speak(t, i) -> float:
    """1 while words of paragraph i are being said (drives the waveform)."""
    return max([0.0] + [min(1, (t - w["start"] + .12) / .1, (w["end"] + .14 - t) / .1) for w in WORDS if w["paragraph"] == i and w["start"] - .12 < t < w["end"] + .14])


# ------------------------------------------------------------------------------------------------ scenes
def s_hook(t):
    """Lena has nine voicemails from her mom. She's never finished one."""
    a, b = seg(0)
    t2 = at("She's never", 0)
    if t < t2 - .1:
        sc = 200 * (1 - ease(min(1, (t + .2) / 1.3)))
        return doc(cam(screen(vm_list(t, scroll=0), t, thumb=(640 + .3 * sc, 960 + sc)), 1.0 + .05 * ramp(t, 0, t2), 540, 700), cool=.16)
    x, y, s = 540, 830, 1.32
    t_f = at("finished", 0)
    body = living(t) + sofa() + lena(x, y, s, t, [(0, "calm"), (t2 + .2, "tired"), (t_f + .1, "calm")], sit=True, look=[(0, 0), (t_f + .1, -.85)], gaze_y=[(0, .85), (t_f + .1, -.1)], tilt=[(0, 3), (t_f + .1, -3)]) + hand_phone(x, y, s, 1 - .7 * ramp(t, t_f, t_f + .3)) + sofa_front()
    return doc(cam(body, 1.08 + .05 * ramp(t, t2, b), 540, 860), cool=.22)


def s_mom_hi(t):
    """Hi, honey, it's me. It's nothing important."""
    a, b = seg(1)
    x, y, s = 450, 860, 1.34
    body = kitchen(t, "day") + mom(x, y, s, t, [(0, "calm"), (a + .3, "hopeful"), (at("nothing", 1), "calm")], look=[(0, .1), (a + 1.0, .5)], tilt=[(0, 4), (at("nothing", 1), -3)], **talk(1)) + island(1210, mug(800, 1216, t=t) + bowl(170, 1218, .9, C.sage) + "".join(f'<circle cx="{c}" cy="{d}" r="27" fill="{C.terracotta}"/>' for c, d in ((140, 1146), (196, 1144), (168, 1128))))
    return doc(cam(body, 1.2 + .05 * ramp(t, a, b), 490, 760, dy=40) + pill(t, 1 + t - a, speak(t, 1), ramp(t, a - .3, a)))


def bub(x, y, s, right, k, name=None) -> str:
    if k <= 0:
        return ""
    lines = s.split("|")
    w = max(len(q) for q in lines) * 31 + 90
    h = 74 * len(lines) + 44
    x0 = x - w if right else x
    c, f = (C.lavender, "#fffaf5") if right else ("#fbf6ec", C.charcoal)
    return scaled(f'<g filter="url(#soft)"><rect x="{x0}" y="{y}" width="{w}" height="{h}" rx="44" fill="{c}"/></g>' + "".join(txt(x0 + 45, y + 76 + 74 * i, q, 58, f, 800, "start") for i, q in enumerate(lines)), x, y + h, min(1.02, k))


def s_texts(t):
    """She always texts back instead. "Busy. Everything okay?" And Mom always writes, "Yes! Nothing important." """
    a, b = seg(2)
    t_b, t_m, t_y = at("Busy.", 2), at("And Mom", 2), at("Yes!", 2)
    x, y, s = 470, 890, 1.2
    body = living(t) + f'<rect x="150" y="1000" width="640" height="340" rx="60" fill="#a79c90"/>'
    pose = [(0, "table"), (a + .1, "phone_r"), (t_y + .75, "table")]
    body += lena(x, y, s, t, [(0, "calm"), (a + .2, "thinking"), (t_y + .2, "calm")], pose=pose, look=[(0, -.5), (a + .1, .2), (t_y + .8, -.55)], gaze_y=[(0, .7), (a + .1, .9), (t_y + .8, .6)], tilt=[(0, 0), (t_y, 3), (t_y + .8, -2)])
    if a + .45 < t < t_y + .9:
        body += hand_phone(x, y, s, .8)
    body += f'<rect x="-300" y="1190" width="{W + 600}" height="40" rx="6" fill="{_shade(C.brown, .3)}"/><rect x="-300" y="1228" width="{W + 600}" height="1000" fill="{_shade(C.brown, .1)}"/>' + mug(900, 1194, C.dusty_blue)
    body += f'<path d="M120,1190 L148,1016 Q150,1002 166,1002 H446 Q462,1002 464,1016 L492,1190 Z" fill="#5a6067"/><circle cx="306" cy="1100" r="17" fill="#7b828a"/><rect x="96" y="1180" width="420" height="16" rx="8" fill="#474c52"/>'
    body = cam(body, 1.2 + .03 * ramp(t, a, b), 500, 900, dy=60)
    body += f'<g transform="translate(0,-10)">' + bub(1000, 130, "Busy.|Everything okay?", True, pop(t, t_b, .3)) + bub(80, 372, "Yes!|Nothing important.", False, pop(t, t_y, .3)) + "</g>"
    return doc(body, cool=.24)


def s_mailbox(t):
    """Then one night, her mailbox is full. So she plays them, one by one, before she deletes them."""
    a, b = seg(3)
    t_full, t_so, t_one, t_del = at("mailbox", 3), at("So she", 3), at("one by", 3), at("before she", 3)
    if t < t_so - .12:
        x, y, s = 540, 830, 1.32
        body = living(t, 1) + sofa(1) + lena(x, y, s, t, [(0, "tired"), (t_full + .3, "thinking")], sit=True, look=0, gaze_y=.85, tilt=[(0, -3), (t_full + .3, 5)]) + hand_phone(x, y, s, 1) + sofa_front(1)
        k = pop(t, t_full - .1, .35)
        ban = f'<g filter="url(#soft)"><rect x="180" y="96" width="720" height="150" rx="48" fill="#fbf6ec"/></g><circle cx="262" cy="171" r="42" fill="{C.terracotta}"/><g stroke="#fffaf0" stroke-width="6" fill="none"><circle cx="248" cy="169" r="11"/><circle cx="276" cy="169" r="11"/><path d="M248,180 H276"/></g>' + txt(330, 190, "Mailbox full", 60, C.charcoal, 900, "start")
        return doc(cam(body, 1.07 + .04 * ramp(t, a, t_so), 540, 860) + scaled(ban, 540, 171, k), cool=.2)
    if t < t_one - .1:
        k = ramp(t, t_so, t_so + .4)
        return doc(cam(screen(vm_list(t, sel=0 if t > t_one - .45 else None), t, night=1, thumb=(760, 900 - 560 * k), press=float(t > t_one - .45)), 1.0 + .03 * k, 540, 600), cool=.1)
    n = 1 + min(2, int((t - t_one) / .62))
    u = (t - t_one) % .62
    body = screen(player(t, 2 + n * 3 + t - t_one, .8, played=.2 + .2 * n, hot="delete" if t > t_del else None), t, night=1, thumb=(560 - 140 * ramp(t, t_del, b), 1330 - 60 * ramp(t, t_del, b)))
    return doc(cam(body, 1.03 + .03 * ramp(t, t_one, b), 540, 700), cool=.1)


def dog(x, y, k, t) -> str:
    """A big fluffy neighbour, paws on the fence."""
    c, d = "#b98f6f", "#92694f"
    e = 6 * math.sin(t * 5)
    return (f'<g transform="translate({x},{y}) scale({k})">' + "".join(f'<circle cx="{110 * math.cos(q):.0f}" cy="{104 * math.sin(q):.0f}" r="34" fill="{c}"/>' for q in [i * math.pi / 6 for i in range(12)])
            + f'<circle r="112" fill="{c}"/><path d="M-84,-84 q-64,10 -66,96 q24,40 54,8 Z M84,-84 q64,10 66,96 q-24,40 -54,8 Z" fill="{d}" transform="rotate({e * .4:.1f})"/><ellipse cy="36" rx="62" ry="50" fill="#ecdcc6"/><circle cx="-40" cy="-16" r="13" fill="{C.charcoal}"/><circle cx="40" cy="-16" r="13" fill="{C.charcoal}"/><circle cx="-44" cy="-20" r="4" fill="#fff"/><circle cx="36" cy="-20" r="4" fill="#fff"/>'
            f'<path d="M-20,14 Q0,4 20,14 Q14,36 0,36 Q-14,36 -20,14 Z" fill="{C.charcoal}"/><path d="M0,36 V48 M-26,48 Q0,70 26,48" stroke="{C.charcoal}" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M-13,58 Q0,{94 + e:.0f} 13,58 Z" fill="{C.terracotta}"/></g>')


def s_dog(t):
    """The neighbors got a dog."""
    a, b = seg(4)
    x, y, w, h = 330, 170, 620, 900
    up = ease(min(1, max(0, (t - a - .15) / .45)))
    hop = 14 * abs(math.sin(t * 5)) * up
    f = "#e4d8c6"
    view = sky(x, y, w, h, "day") + f'<path d="M{x},{y + 520} Q{x + 260},{y + 420} {x + w},{y + 500} V{y + h} H{x} Z" fill="{C.sage}"/><rect x="{x + 370}" y="{y + 210}" width="230" height="330" fill="#ddcfba"/><path d="M{x + 340},{y + 220} L{x + 485},{y + 110} L{x + 640},{y + 220} Z" fill="{C.terracotta}"/><rect x="{x + 430}" y="{y + 290}" width="70" height="80" fill="{C.dusty_blue}"/>'
    dy = y + 1010 - 440 * up - hop
    view += dog(x + 250, dy, 1.12, t) + fence(x, y + 640, w, 280, f) + "".join(f'<rect x="{x + 250 + q}" y="{y + 632 - hop * .3 + 90 * (1 - up):.0f}" width="62" height="54" rx="26" fill="#ecdcc6" opacity="{up:.2f}"/>' for q in (-130, 68))
    body = f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 700}" fill="{C.cream}"/>' + pane(x, y, w, h, view) + curtain(262, 130, 110, 1010, -1, t) + curtain(914, 130, 110, 1010, 1, t)
    body += mom(190, 960, 1.3, t, [(0, "calm"), (a + .5, "happy")], side=-1, look=.95, gaze_y=-.15, tilt=[(0, 0), (a + .6, 5)], **talk(4)) + island(1310, mug(600, 1316, t=t))
    return doc(cam(body, 1.0 + .04 * ramp(t, a, b), 600, 800) + pill(t, 7 + t - a, speak(t, 4)))


def s_rain(t):
    """Looks like it's going to rain there tomorrow. (her tablet, close) / Take a jacket. (her face)"""
    a, b = seg(5)
    t_r, t_j = at("rain", 5), at("Take a", 5)
    if t < t_j - .12:
        k = pop(t, t_r - .15, .35)
        tab = '<g transform="translate(560,730) scale(1.9)">' + f'<g filter="url(#soft)"><rect x="-190" y="-250" width="380" height="470" rx="34" fill="{C.charcoal}"/></g><rect x="-172" y="-232" width="344" height="434" rx="20" fill="#dbe1e2"/>' + txt(0, -160, "Tomorrow", 46, C.charcoal, 900) + txt(0, -112, "Lena's city", 36, "#4f5a64", 800)
        tab += f'<g transform="translate(0,{8 - 4 * math.sin(t * 2):.1f}) scale({.9 + .1 * k:.2f})"><circle cx="-54" cy="0" r="46" fill="{C.dusty_blue}"/><circle cx="14" cy="-26" r="62" fill="{C.dusty_blue}"/><circle cx="74" cy="4" r="42" fill="{C.dusty_blue}"/><rect x="-96" y="0" width="210" height="46" rx="23" fill="{C.dusty_blue}"/></g>'
        tab += "".join(f'<path d="M{q},{76 + (t * 90 + q * 3) % 60:.0f} l-7,24" stroke="#6f8494" stroke-width="9" stroke-linecap="round" opacity="{min(1, k):.2f}"/>' for q in (-70, -22, 26, 74)) + "</g>"
        body = cam(kitchen(t, "day"), 1.35, 760, 500) + f'<rect width="{W}" height="{H}" fill="{C.brown}" opacity=".22"/>' + island(1190) + tab
        return doc(cam(body, 1.0 + .06 * ramp(t, a, t_j), 560, 740) + pill(t, 9 + t - a, speak(t, 5)))
    body = cam(kitchen(t, "day"), 1.3, 300, 600) + mom(560, 1000, 2.0, t, [(0, "thinking"), (t_j, "hopeful")], side=-1, look=[(0, .4), (t_j + .1, 0)], gaze_y=[(0, .6), (t_j + .1, .05)], tilt=[(0, 2), (t_j + .1, -4)], **talk(5)) + island(1560)
    return doc(cam(body, 1.02 + .04 * ramp(t, t_j, b), 540, 820) + pill(t, 9 + t - a, speak(t, 5)))


def pot(x, y, t, k=1.0) -> str:
    c = C.terracotta
    st = "".join(f'<path d="M{x + q},{y - 290} q{26 * math.sin(t * 1.3 + q):.1f},-50 0,-96 q{-26 * math.sin(t * 1.3 + q):.1f},-44 0,-88" stroke="#fffaf0" stroke-width="17" fill="none" stroke-linecap="round" opacity=".42"/>' for q in (-70, 6, 78))
    return (st + f'<ellipse cx="{x}" cy="{y + 4}" rx="200" ry="16" fill="{C.charcoal}" opacity=".2"/><rect x="{x - 236}" y="{y - 214}" width="472" height="44" rx="20" fill="{_shade(c, -.25)}"/><path d="M{x - 190},{y - 260} H{x + 190} V{y - 40} Q{x + 188},{y} {x + 146},{y} H{x - 146} Q{x - 188},{y} {x - 190},{y - 40} Z" fill="{c}"/><ellipse cx="{x}" cy="{y - 260}" rx="190" ry="34" fill="{_shade(c, -.2)}"/><ellipse cx="{x}" cy="{y - 254}" rx="168" ry="25" fill="#e2b574"/>'
            + "".join(f'<ellipse cx="{x + q}" cy="{y - 254 + r + 2 * math.sin(t * 2 + q):.1f}" rx="{z}" ry="7" fill="{f}"/>' for q, r, z, f in ((-90, 2, 16, "#cf7f52"), (-30, -9, 13, C.sage), (30, 5, 17, "#cf7f52"), (96, -4, 13, C.sage), (-60, 11, 11, "#f3dfb8"))))


def tub(x, y, k) -> str:
    if k <= 0:
        return ""
    return f'<g opacity="{min(1, k * 2):.2f}" transform="translate(0,{-36 * (1 - min(1, k)):.1f})"><path d="M{x - 92},{y - 92} H{x + 92} L{x + 80},{y} H{x - 80} Z" fill="#e2b574"/><path d="M{x - 92},{y - 92} H{x + 92} L{x + 80},{y} H{x - 80} Z" fill="#fffaf0" opacity=".28"/><rect x="{x - 104}" y="{y - 116}" width="208" height="30" rx="11" fill="{C.dusty_blue}"/></g>'


def s_soup(t):
    """I made that soup you like. / Way too much. (the camera backs off and shows how much)"""
    a, b = seg(6)
    t_w = at("Way too", 6)
    n = [pop(t, t_w - .15 + i * .14, .3) for i in range(6)]
    tubs = "".join(tub(q, r, n[i]) for i, (q, r) in enumerate(((372, 1216), (156, 1216), (372, 1098), (156, 1098), (372, 980), (156, 980))))
    body = kitchen(t, "dusk", flip=True, lampx=900) + mom(760, 770, 1.28, t, [(0, "hopeful"), (t_w, "happy")], side=1, look=[(0, -.1), (t_w, -.8)], gaze_y=[(0, .9), (t_w, .3)], tilt=[(0, 2), (t_w, -5)], **talk(6)) + island(1210, tubs + pot(760, 1216, t) + bowl(530, 1240, .55, C.cream))
    k = ramp(t, t_w - .35, t_w + .5)
    return doc(cam(body, 1.42 - .38 * k, 740 - 200 * k, 830 + 60 * k, dy=20) + pill(t, 13 + t - a, speak(t, 6)))


def blanket(x, y, w, col=None) -> str:
    """A throw over her lap: closes the figure at the bottom of a close shot."""
    c = col or C.dusty_blue
    return (f'<path d="M{x - w},{y + 70} C{x - w * .7},{y - 40} {x - w * .3},{y - 26} {x},{y} C{x + w * .3},{y - 30} {x + w * .75},{y - 36} {x + w},{y + 80} V2400 H{x - w} Z" fill="{c}"/>'
            + "".join(f'<path d="M{x + w * k},{y + 60 + 50 * abs(k)} Q{x + w * k * 1.25},{y + 300} {x + w * k * 1.1},{y + 620}" stroke="{_shade(c, -.13)}" stroke-width="13" fill="none" stroke-linecap="round" opacity=".7"/>' for k in (-.62, -.2, .3, .7))
            + f'<path d="M{x - w * .92},{y + 84} C{x - w * .66},{y - 2} {x - w * .3},{y + 12} {x},{y + 38} C{x + w * .3},{y + 10} {x + w * .7},{y} {x + w * .94},{y + 94}" stroke="{C.cream}" stroke-width="9" fill="none" opacity=".55"/>')


def close_lena(t, expr, rain=0.0, s=1.9, x=560, y=1010, room=1, phone=True, **kw) -> str:
    body = cam(living(t, room, rain), 1.12, 540, 500) + f'<rect x="-60" y="1010" width="1200" height="900" rx="120" fill="#7d726a"/>'
    return body + lena(x, y, s, t, expr, **kw) + (hand_phone(x, y, s, 1) if phone else "") + blanket(x, y + 262 * s, 900)


def s_delete(t):
    """Mom was right. None of it is important. But then Lena hears the end."""
    a, b = seg(7)
    t_none, t_but, t_end = at("None of", 7), at("But then", 7), at("the end.", 7)
    if t < t_none - .1:
        return doc(cam(close_lena(t, [(0, "calm")], look=0, gaze_y=.8, tilt=[(0, 4)]), 1.0, 540, 900), cool=.12)
    if t < t_but - .1:
        k = ramp(t, t_none, t_but - .3)
        return doc(cam(screen(player(t, 17 + t - t_none, .75 * max(.35, abs(math.sin(t * 2.3))), hot="delete", played=.8), t, night=1, thumb=(560 - 140 * k, 1330 - 60 * k)), 1.02 + .06 * k, 440, 1000), cool=.08)
    body = close_lena(t, [(0, "calm"), (t_but + .3, "thinking"), (t_end, "hopeful")], look=[(0, 0), (t_end - .2, -.25)], gaze_y=[(0, .8), (t_end - .1, .25)], tilt=[(0, 4), (t_but + .4, -2)])
    return doc(cam(body, 1.0 + .1 * ramp(t, t_but, b + .4), 550, 860), cool=.1)


def s_bye(t):
    """Okay. Bye, honey.  ...  (the line stays open)"""
    a, b = seg(8)
    lv = speak(t, 8)
    q = ramp(t, b + .3, b + 1.0)
    body = screen(player(t, 19 + t - a, lv, hot="delete" if t < b + .3 else None, played=.86), t, night=1, thumb=(424 + 300 * q, 1270 + 420 * q))
    return doc(cam(body, 1.04 + .10 * ramp(t, a, b + 1.6), 540, 800), cool=.08 * (1 - q))


def lowering(y0):
    """Phone that turns from the ear (edge) to in front of her (its back), following the hand; y0 = the character's y."""
    def f(hands, s):
        x, y = hands[1]
        u = max(0, min(1, (y - (y0 - 62 * s)) / (188 * s)))
        w, cx, cy = 26 + 46 * u, x - (6 + 0 * u) * s, y - (6 + 28 * u) * s
        o = f'<circle cx="{cx:.1f}" cy="{cy - 70 * s:.1f}" r="{200 * s:.0f}" fill="url(#lamp)" opacity="{.42 * u:.2f}"/><g transform="translate({cx:.1f},{cy:.1f}) rotate({9 - 13 * u:.1f})"><rect x="{-w / 2 * s:.1f}" y="{-62 * s:.1f}" width="{w * s:.1f}" height="{124 * s:.1f}" rx="{(9 + 4 * u) * s:.1f}" fill="{C.charcoal}"/><rect x="{(-w / 2 + 4 * u) * s:.1f}" y="{-58 * s:.1f}" width="{(6 + 58 * u) * s:.1f}" height="{116 * s:.1f}" rx="{(3 + 7 * u) * s:.1f}" fill="{"#f6e6c8" if u < .25 else "#454b52"}"/></g>'
        if u > .6:
            o += "".join(f'<ellipse cx="{cx + 33 * s:.1f}" cy="{cy + (18 + k * 17) * s:.1f}" rx="{13 * s}" ry="{8 * s}" fill="{SKIN_M}" opacity="{(u - .6) / .4:.2f}"/>' for k in range(3))
        return o
    return f


def s_there(t):
    """After every "okay, bye," Mom doesn't hang up. For a few seconds, she's just... there.
    One shot, one lamp, the room soft and dark behind her: she takes the phone from her ear, looks at it, and does not end the call."""
    a, b = seg(9)
    t_mom, t_for, t_there = at("Mom doesn't", 9), at("For a", 9), at("there.", 9)
    x, y, s = 540, 930, 1.9
    hes = dict(brow_in=4.5, brow_out=1, eye=.84, smile=.26, open=0)          # hesitant: inner brows up a little, mouth almost level
    warm = dict(brow_in=3.5, brow_out=1, eye=.88, smile=.46, open=0)
    back = f'<g style="filter:blur(7px)">{cam(kitchen(t, "night", lampx=250), 1.3, 420, 560)}</g><rect width="{W}" height="{H}" fill="{C.charcoal}" opacity=".46"/><circle cx="330" cy="330" r="900" fill="url(#lamp)" opacity=".55"/>'
    who = mom(x, y + 10 * ramp(t, t_for, t_there + .5), s, t, [(0, "calm"), (t_mom + .4, hes), (t_there + .3, warm)], pose=[(0, "ear_r"), (a + .35, "phone_r")], held=lowering(y),
              look=[(0, 0), (a + .6, .15), (t_there + .3, -.35), (t_there + 1.3, .15)], gaze_y=[(0, .1), (a + .6, 1.7), (t_there + .3, .2), (t_there + 1.3, 1.7)], tilt=[(0, 3), (t_mom, 0), (t_for + .4, 4)])
    return doc(cam(back + who + island(1500), 1.0 + .10 * ramp(t, a, b + 1.2), 540, 800) + pill(t, 22 + (t - a) * .9, 0.0), warm=.05)


def outside(t) -> str:
    """Night, seen from the yard: the only lit window, Mom behind the glass."""
    x, y, w, h = 170, 260, 740, 900
    inner = cam(kitchen(t, "night", win=False, lampx=300), .98, 480, 600, dy=60) + mom(540, 800, 1.5, t, [(0, dict(brow_in=3.5, brow_out=.5, eye=.92, smile=.2, open=0))], pose="phone_r", held=lowering(800), look=[(0, .1), (at("say", 10), .55)], gaze_y=[(0, .5), (at("say", 10), -.05)], tilt=[(0, 3), (at("say", 10), -2)])
    wall = "#4d5863"
    o = f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 700}" fill="{wall}"/>' + "".join(f'<path d="M-300,{q} H{W + 300}" stroke="#444e58" stroke-width="7"/>' for q in range(-250, H + 300, 92))
    o += f'<ellipse cx="540" cy="710" rx="820" ry="900" fill="url(#lamp)" opacity=".5"/><rect x="{x - 34}" y="{y - 34}" width="{w + 68}" height="{h + 68}" rx="12" fill="{C.beige}"/><clipPath id="ow"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#ow)">{inner}'
    o += shade(x, y, w, 120, .7) + f'<path d="M{x + 40},{y + h} L{x + 360},{y} H{x + 470} L{x + 150},{y + h} Z M{x + 210},{y + h} L{x + 530},{y} H{x + 566} L{x + 246},{y + h} Z" fill="#e6ecef" opacity=".10"/></g>'
    o += f'<rect x="{x}" y="{y + 150}" width="{w}" height="16" fill="{C.beige}"/><rect x="{x - 60}" y="{y + h + 26}" width="{w + 120}" height="40" rx="8" fill="{_shade(C.beige, -.08)}"/>' + shade(x - 50, y + h + 66, w + 100, 90, 1)
    return o + "".join(f'<ellipse cx="{q}" cy="{r_}" rx="{m}" ry="{m * .7:.0f}" fill="#46544c"/>' for q, r_, m in ((40, 1830, 260), (420, 1900, 240), (760, 1850, 270), (1090, 1800, 250)))


def s_keyline(t):
    """Some people can't say "I miss you." (from outside, Mom at her lit window) So they tell you it's going to rain. (Lena, her rain, her jacket)"""
    a, b = seg(10)
    t_so = at("So they", 10)
    if t < t_so - .15:
        return doc(cam(outside(t), 1.0 + .09 * ramp(t, a - .5, t_so), 540, 640))
    t_r = at("rain.", 10)
    body = close_lena(t, [(0, "thinking"), (t_r - .1, "hopeful")], rain=1.2, x=720, look=[(0, 0), (t_so + .5, -.9)], gaze_y=[(0, .7), (t_so + .5, -.45)], tilt=[(0, 3), (t_so + .6, -4)])
    return doc(cam(body, 1.0 + .07 * ramp(t, t_so, b + .5), 480, 800), cool=.06, warm=.05)


def s_call(t):
    """So Lena calls. No reason. Mom picks up on the first ring."""
    a, b = seg(11)
    t_calls, t_no, t_m, t_first = at("calls.", 11), at("No reason.", 11), at("Mom picks", 11), at("on the", 11)
    if t < t_m - .15:
        k = ramp(t, a, t_calls)
        pr = ramp(t, t_calls, t_calls + .12) * (1 - ramp(t, t_calls + .25, t_calls + .4))
        inner = player(t, 26, 0, played=1, hot="call", call=pr)
        if t > t_calls + .3:
            u = t - t_calls
            inner = f'<rect x="192" y="110" width="696" height="1290" fill="{_shade(C.sage, -.12)}"/>' + "".join(f'<circle cx="540" cy="520" r="{130 + 190 * ((u * .9 + i / 3) % 1):.0f}" fill="none" stroke="#fffaf0" stroke-width="7" opacity="{.7 * (1 - (u * .9 + i / 3) % 1):.2f}"/>' for i in range(3)) + f'<circle cx="540" cy="520" r="112" fill="{C.cream}"/><circle cx="540" cy="494" r="58" fill="#7a6354"/><circle cx="540" cy="506" r="44" fill="{SKIN_M}"/><path d="M496,500 Q520,440 584,498 Q540,474 496,500 Z" fill="#7a6354"/><path d="M462,596 Q480,556 540,554 Q600,556 618,596 Q540,662 462,596 Z" fill="{C.sage}"/>' + txt(540, 780, "Mom", 92, "#fffaf0") + txt(540, 850, "Calling...", 54, "#eef0e8", 700)
        return doc(cam(screen(inner, t, night=1, thumb=(716 + 160 * ramp(t, t_calls + .4, t_calls + .9), 1420 - 270 * k + 500 * ramp(t, t_calls + .4, t_calls + .9)), press=pr), 1.04, 600, 900), warm=.03)
    g = ramp(t, t_m + .05, t_first - .05)                                   # the hand is there before the first ring ends
    lift = ramp(t, t_first + .12, b + .1)
    buzz = 5 * math.sin(t * 90) * (1 - g)
    px, py = 540 + buzz, 1090 - 640 * lift
    body = kitchen(t, "night") + island(1330) + f'<rect x="-300" y="860" width="{W + 600}" height="482" fill="{_shade(C.beige, .25)}"/><rect x="-300" y="860" width="{W + 600}" height="10" fill="{_shade(C.beige, -.08)}"/>' + f'<circle cx="{px}" cy="{py - 60}" r="430" fill="url(#lamp)" opacity=".8"/>' + mug(880, 1010, t=t)
    ph = f'<rect x="-118" y="-203" width="236" height="406" rx="38" fill="{C.charcoal}"/><rect x="-104" y="-189" width="208" height="378" rx="27" fill="{C.cream}"/><circle cy="-76" r="62" fill="{C.lavender}"/><circle cy="-88" r="34" fill="{C.lena_hair}"/><circle cy="-80" r="26" fill="{SKIN_L}"/><path d="M-26,-84 Q-8,-116 26,-86 Q0,-100 -26,-84 Z" fill="{C.lena_hair}"/>' + txt(0, 40, "Lena", 60, C.charcoal) + f'<circle cy="128" r="36" fill="{C.sage}"/>'
    body += f'<ellipse cx="540" cy="1318" rx="170" ry="16" fill="{C.charcoal}" opacity="{.25 * (1 - lift):.2f}"/><g transform="translate({px:.1f},{py:.1f}) rotate({-10 * lift:.1f}) scale(1.05)">{ph}</g>'
    hx, hy = 1360 - 700 * g, 1410 - 230 * g - 640 * lift
    body += _taper((hx + 560, hy + 330), (hx + 88, hy + 48), 250, 150, C.sage) + _hand(hx, hy, 5.2, SKIN_M, 116, 1)
    return doc(cam(body, 1.02 + .03 * ramp(t, t_m, b), 540, 960), warm=.06)


def s_wrong(t):
    """Lena? What's wrong?"""
    a, b = seg(12)
    body = cam(kitchen(t, "night"), 1.35, 480, 560) + mom(540, 1040, 2.35, t, [(0, dict(brow_in=5, brow_out=4, eye=1.1, smile=0, open=0)), (at("What's", 12), "worried")], look=[(0, .25), (a + .5, 0)], gaze_y=0, tilt=[(0, 0), (at("What's", 12), 4)], **talk(12)) + island(1700)
    return doc(cam(body, 1.02 + .06 * ramp(t, a, b), 500, 830), warm=.08)


def s_because(t):
    """Because Lena only ever calls when something is."""
    a, b = seg(13)
    t_w = at("when", 13)
    body = close_lena(t, [(0, "thinking"), (t_w, dict(brow_in=6, brow_out=-1, eye=.88, smile=-.05, open=0))], rain=1.0, x=740, s=1.75, phone=False, pose="ear_r", held=ear_phone(1), look=[(0, -.7), (t_w, -.2)], gaze_y=[(0, -.1), (t_w, .8)], tilt=[(0, 2), (t_w, 6)])
    return doc(cam(body, 1.0 + .08 * ramp(t, a, b + .5), 560, 850), cool=.06)


def s_nothing(t):
    """Nothing's wrong, Mom. It's nothing important."""
    a, b = seg(14)
    t_its = at("It's nothing", 14)
    t_cut = b - .1
    if t < t_cut:
        body = close_lena(t, [(0, "thinking"), (a + .3, "hopeful"), (t_its, "calm")], rain=1.0, x=540, y=1040, s=2.3, phone=False, pose="ear_r", held=ear_phone(1), look=[(0, -.2), (t_its, 0)], gaze_y=[(0, .5), (a + .4, .1), (t_its + .1, .3)], tilt=[(0, 5), (t_its, 2)], **talk(14))
        return doc(cam(body, 1.03 + .05 * ramp(t, a, t_cut), 560, 850), warm=.07)
    body = cam(kitchen(t, "night"), 1.35, 480, 560) + mom(540, 1040, 2.35, t, [(0, "worried"), (t_cut + .25, dict(brow_in=5, brow_out=1, eye=.95, smile=.42, open=0))], look=0, gaze_y=[(0, .1), (t_cut + .5, .4)], tilt=[(0, 4), (t_cut + .4, 1)]) + island(1700)
    return doc(cam(body, 1.02 + .04 * ramp(t, t_cut, t_cut + 1.4), 500, 830), warm=.12)


def s_both(t):
    """For a moment, nobody says a thing. And nobody hangs up."""
    a, b = seg(15)
    t_n = at("And nobody", 15)
    g = ramp(t, t_n, b + .6)
    soft = dict(brow_in=2.5, brow_out=.5, eye=.86, smile=.48, open=0)
    z = 1.0 + .05 * ramp(t, a, b + 1.2)
    L = cam(living(t, 1, 1.0), 1.0, 300, 600, dx=-60) + '<rect x="-160" y="1040" width="900" height="900" rx="110" fill="#7d726a"/>' + lena(285, 1010, 1.28, t, [(0, "hopeful"), (t_n, soft)], pose="ear_l", held=ear_phone(-1), look=[(0, .2), (a + 1.2, .5)], gaze_y=[(0, .3), (a + .8, .65), (t_n + .5, .2)], tilt=[(0, 2), (t_n, 5)]) + blanket(285, 1345, 620)
    R = f'<g transform="translate(-20,0)">{kitchen(t, "night", win=True, lampx=980)}</g>' + mom(800, 1010, 1.28, t, [(0, "hopeful"), (t_n, soft)], side=1, look=[(0, -.2), (a + 1.2, -.5)], gaze_y=[(0, .2), (a + 1.0, .6), (t_n + .7, .2)], tilt=[(0, -2), (t_n, -5)]) + island(1360)
    body = (f'<clipPath id="lh"><rect x="-10" y="-10" width="550" height="1940"/></clipPath><clipPath id="rh"><rect x="540" y="-10" width="560" height="1940"/></clipPath><g clip-path="url(#lh)">{cam(L, z, 285, 850)}<rect width="540" height="{H}" fill="{C.dusty_blue}" opacity="{.16 * (1 - g):.2f}" style="mix-blend-mode:multiply"/></g><g clip-path="url(#rh)">{cam(R, z, 800, 850)}</g>'
            f'<defs><linearGradient id="seam"><stop offset="0" stop-color="#ffe9c4" stop-opacity="0"/><stop offset=".5" stop-color="#ffe9c4" stop-opacity=".95"/><stop offset="1" stop-color="#ffe9c4" stop-opacity="0"/></linearGradient></defs><rect x="{540 - 5 - 95 * g:.0f}" width="{10 + 190 * g:.0f}" height="{H}" fill="url(#seam)" opacity="{.9 - .25 * g:.2f}"/><rect x="536" width="8" height="{H}" fill="{C.cream}" opacity="{1 - g:.2f}"/>')
    return doc(body, warm=.10)


def s_sub(t):
    """Subscribe. It's nothing important."""
    a, b = seg(16)
    body = screen(vm_list(t, done=ramp(t, a - .2, b), count="" if t > a + .5 else "9"), t, night=1, thumb=None)
    return doc(cam(body, 1.05 - .05 * ramp(t, a, END), 540, 700), warm=.05)


KEY = {0: "nine voicemails", 1: "nothing important.", 2: "Nothing important.", 9: "Mom doesn't hang up.", 10: "I miss you.", 15: "nobody hangs up.", 16: "nothing important."}


def tagged(words=WORDS):
    """Caption words with hl=True on the few phrases that matter (owner's brief: highlight only those)."""
    out = [dict(w, hl=False) for w in words]
    for i, ph in KEY.items():
        a, b = words_between([w for w in words if w["paragraph"] == i], ph)
        for w in out:
            if w["paragraph"] == i and a - .01 <= w["start"] and w["end"] <= b + .01:
                w["hl"] = True
    return out


# ------------------------------------------------------------------------------------------------ sound: all synthesized here, no samples
def sound() -> Path:
    """audio/soundtrack.wav: soft piano bed + room, clock, rain, phone. Near silence while Mom stays on the line."""
    import numpy as np

    from modules.motion_short import SR, _lp, _tone, music_bed, write_wav
    n = int(END * SR)
    tt = np.arange(n) / SR
    rng = np.random.default_rng(3)

    def gate(spans, f=.5):
        g = np.zeros(n)
        for a, b in spans:
            g = np.maximum(g, np.clip(np.minimum((tt - a) / f, (b - tt) / f), 0, 1))
        return g
    B = dict(zip(ORDER, bounds()))
    quiet0, quiet1 = seg(8)[1], seg(10)[0]                                # after "Bye, honey." until the key line
    m = music_bed(END, [(0, "quiet"), (seg(10)[0], "tense"), (seg(11)[0], "quiet"), (seg(14)[0], "end")], bpm=66, seed=7)[:n]
    m = m * (1 - .97 * gate([(quiet0 - .2, quiet1 + .6)], .9)) * np.clip((END - tt) / 1.2, 0, 1)
    noise_ = rng.normal(0, 1, n).astype(np.float32)
    room = _lp(noise_, .03) * .10 * gate([B["mom_hi"], (B["dog"][0], B["soup"][1]), (quiet0, B["keyline"][1]), (B["wrong"][0], B["wrong"][1])])
    rain = (_lp(noise_, .45) - _lp(noise_, .06)) * .016 * (1 + .25 * np.sin(tt * .7)) * gate([(at("So they", 10) - .4, seg(11)[0] + .4), (B["because"][0], B["both"][1])], .8)
    fx = np.zeros(n + 6 * SR, np.float32)

    def put(t, x, g=1.0):
        i = int(max(0, t) * SR)
        x = x[: len(fx) - i]
        fx[i:i + len(x)] += (x * g).astype(np.float32)

    def bell(f, d=.5):
        return _tone(f, d * 2, a=.004, d=d * .5, harm=(1, .22, .05)) * .12
    put(at("Yes!", 2) - .05, bell(988), .7); put(at("Yes!", 2) + .07, bell(1319), .7)                           # message
    put(at("Busy.", 2) - .02, bell(660, .25), .45)
    put(at("mailbox", 3) - .1, bell(740), .6); put(at("mailbox", 3) + .08, bell(587), .6)                        # mailbox full
    for i in (1, 4, 5, 6, 8):                                                                                   # voicemail tone
        put(seg(i)[0] - .22, _tone(880, .16, a=.01, d=.3, harm=(1,)) * .05)
    c0, c1 = quiet0 + .35, seg(10)[0] + .2                                                                      # the kitchen clock
    k = math.ceil(c0)
    while k < c1:
        x = rng.normal(0, 1, int(.05 * SR)) * np.exp(-np.arange(int(.05 * SR)) / SR / .005)
        put(k, _lp(x.astype(np.float32), .30 if k % 2 else .22), .17)
        k += 1
    tc = at("calls.", 11) + .35                                                                                  # ringback, then her phone
    for q in (0, 1.35):
        if tc + q < at("Mom picks", 11) - .1:
            d = np.arange(int(.9 * SR)) / SR
            put(tc + q, (np.sin(2 * np.pi * 440 * d) + np.sin(2 * np.pi * 480 * d)) * np.minimum(1, np.minimum(d, .9 - d) / .03) * .022)
    tr = at("Mom picks", 11) - .1
    for q, f in enumerate((659, 784, 988, 784)):
        put(tr + q * .13, bell(f), .8)
    put(at("on the", 11) + .1, _tone(196, .12, a=.002, d=.04) * .10)                                             # picked up
    mixd = m * .55 + room + rain + fx[:n]
    out = write_wav(PRJ / "audio" / "soundtrack.wav", mixd.astype(np.float32) * .9)
    (PRJ / "audio" / "soundtrack.json").write_text(json.dumps(dict(file="soundtrack.wav", gain=.55, source="Synthesized in stories/nothing_important_short.py (sound) with modules/motion_short.py",
                                                                    license="Original work of the channel; no samples, no third-party material"), indent=1))
    return out


def preview(out: Path) -> Path:
    """Timed silent preview (no narration yet): existing renderer, burned-in captions, original soundtrack."""
    import subprocess

    from modules.video_editor import render_video
    snd = sound()
    sc = [dict(asset=str(DST / f"{n}.png"), start=a, end=b, motion="push_in", key_text=None, key_start=None, key_end=None) for n, (a, b) in zip(ORDER, bounds())]
    tmp = PRJ / "exports" / "_silent_preview.mp4"
    render_video(sc, snd, tmp, "9:16", preview=False, captions=tagged(), work_dir=PRJ / "exports" / "_work_preview", workers=4)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-i", str(snd), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    return out


SCENES = {n: (globals()[f"s_{n}"], i) for i, n in enumerate(ORDER)}
HARD_CUTS = ("mom_hi", "dog", "rain", "soup", "wrong", "because", "nothing")     # voicemail and call cutting back and forth: plain cuts


def frame_of(name):
    """Around a hard cut both neighbours draw the same picture, so the editor's crossfade is invisible there."""
    i = ORDER.index(name)
    nxt = ORDER[i + 1] if i + 1 < len(ORDER) else None

    def f(t):
        if name in HARD_CUTS and t < SEGS[i]["start"] - .1:
            return SCENES[ORDER[i - 1]][0](t)
        if nxt in HARD_CUTS and t >= SEGS[i + 1]["start"] - .1:
            return SCENES[nxt][0](t)
        return SCENES[name][0](t)
    return f


def bounds():
    """Scene start/end on the narration clock (a scene keeps the silence after its line; the next one starts just before its words)."""
    st = [0.0] + [SEGS[i]["start"] - .3 for i in range(1, len(ORDER))] + [END]
    return list(zip(st, st[1:]))


def _render(name):
    a, b = bounds()[ORDER.index(name)]
    render_animation(frame_of(name), max(0.0, a - .5), b + .5, DST / f"{name}.png", clear_band=True)
    return name


def build(names=None, workers=4):
    DST.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(workers) as ex:
        for n in ex.map(_render, sorted(names or ORDER, key=lambda n: -(bounds()[ORDER.index(n)][1] - bounds()[ORDER.index(n)][0]))):
            print("rendered", n, flush=True)


def main():
    import stories.owen_dogs_short as base
    base.PRJ, base.SCENES, base.ORDER, base.SEGS = PRJ, SCENES, ORDER, SEGS
    cmd = sys.argv[1:2]
    if cmd == ["draft"]:
        m = draft()
        print(m["duration"], "s,", len(m["words"]), "words")
    elif cmd == ["stills"]:
        print(base.stills(sys.argv[3:] or None, per=5, cw=250, out=sys.argv[2]))
    elif cmd == ["sound"]:
        print(sound())
    elif cmd == ["preview"]:
        print(preview(Path(sys.argv[2])))
    elif cmd == ["directives"]:
        print("image directives are written into the approved script version after the narration is recorded")
    else:
        build(sys.argv[1:] or None)


if __name__ == "__main__":
    main()
