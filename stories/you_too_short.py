"""Short 'Why You Replay Awkward Moments All Night' (owner, 2026-12-16: a Short with a different storyline for the
spotlight effect). Original story: Noah says "You too" to the waiter; the waiter replays his own slip that night.
Vertical 1080x1920 scenes in the channel's flat style; the original full-screen look (no frame), FOLLOW card at the end.

Run:  python stories/you_too_short.py      -> data/projects/short-you-too/visuals/illustrations/*.png
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import EMBER, render_svg, svg_doc, thought_bubble  # noqa: E402
from stories.spotlight_effect import beam  # noqa: E402
from stories.spotlight_short import BG, CREAM, bubble, result_vertical, tshirt_vertical  # noqa: E402
from stories.why_we_stay_up_late import INK, LIGHT, clip_below, clock, text, up  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DST = ROOT / "data" / "projects" / "short-you-too" / "visuals" / "illustrations"
W, H = 1080, 1920

NOAH = dict(shirt="#3f7cac", skin="#e0ac84", hair="#5a3a22", hair_style="short")
WAITER = dict(shirt="#f4f1ea", skin="#8d5a3b", hair="#1c1410", hair_style="short")
SISTER = dict(shirt="#c9736b", skin="#e0ac84", hair="#5a3a22", hair_style="long")
GUEST = dict(shirt="#6b5b4a", skin="#c68a5e", hair="#3a3a3a", hair_style="short")
NIGHT = "#161a22"


def doc(*parts: str) -> str:
    return svg_doc("".join(parts), W, H)


def big_thought(x, y, t, k=1.7, w=420, tail=None) -> str:
    tail = tail or (x, y + 140)
    return (f'<g transform="translate({x},{y}) scale({k}) translate({-x},{-y})">'
            + thought_bubble(x, y, t, w=w, tail_to=tail) + '</g>')


def waiter(x, y, s, face="smile", plate=True) -> str:
    vest = (f'<path d="M{x - 90 * s},{y + 20 * s} L{x - 30 * s},{y + 20 * s} L{x},{y + 120 * s} L{x + 30 * s},{y + 20 * s} '
            f'L{x + 90 * s},{y + 20 * s} L{x + 112 * s},{y + 330 * s} L{x - 112 * s},{y + 330 * s} Z" fill="#2a2a33"/>'
            f'<path d="M{x - 14 * s},{y} L{x},{y + 14 * s} L{x + 14 * s},{y} L{x},{y + 26 * s} Z" fill="#2a2a33"/>')
    out = [up(WAITER, x, y, s, face), vest]
    if plate:
        out.append(f'<ellipse cx="{x - 190 * s}" cy="{y + 150 * s}" rx="{120 * s}" ry="{30 * s}" fill="#fbfaf7" stroke="#cfc6b8" stroke-width="{4 * s}"/>'
                   f'<ellipse cx="{x - 190 * s}" cy="{y + 130 * s}" rx="{70 * s}" ry="{26 * s}" fill="#d98e5f"/>'
                   f'<ellipse cx="{x - 210 * s}" cy="{y + 120 * s}" rx="{26 * s}" ry="{12 * s}" fill="#8aa37b"/>'
                   f'<circle cx="{x - 110 * s}" cy="{y + 165 * s}" r="{24 * s}" fill="{WAITER["skin"]}"/>')
    return "".join(out)


def restaurant() -> str:
    lamps = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="200" stroke="#5a4636" stroke-width="5"/>'
                    f'<path d="M{x - 70},260 Q{x},170 {x + 70},260 Z" fill="#d9a441"/>'
                    f'<circle cx="{x}" cy="300" r="120" fill="url(#glow)" opacity="0.5"/>' for x in (260, 820))
    return ('<rect width="1080" height="1920" fill="#e9d6bd"/><rect y="1000" width="1080" height="920" fill="#b98f6a"/>'
            '<rect y="990" width="1080" height="20" fill="#8a6d58"/>'
            '<rect x="400" y="430" width="280" height="200" rx="8" fill="#a9c3d6" stroke="#8a6d58" stroke-width="12"/>'
            '<path d="M410,620 L500,520 L560,580 L610,540 L670,620 Z" fill="#8aa37b"/>' + lamps)


def table_front(y=1380) -> str:
    return (f'<rect x="-20" y="{y}" width="1120" height="44" rx="14" fill="#f6f1ea"/>'
            f'<rect x="0" y="{y + 44}" width="1080" height="{H - y}" fill="#efe6d8"/>'
            f'<path d="M0,{y + 44} L1080,{y + 44}" stroke="#d9cfc2" stroke-width="6"/>')


def noah_at_table(face="smile", x=330, s=1.45, y=1060) -> str:
    return clip_below(up(NOAH, x, y, s, face), 1390, f"nt{x}{face}")


# ----------------------------------------------------------------------------------- scenes
def meal() -> str:
    return doc(restaurant(), waiter(780, 820, 1.5), noah_at_table("smile"), table_front(),
               bubble(640, 330, ["Enjoy your meal."], size=58, tail_x=760))


def you_too() -> str:
    return doc(restaurant(), waiter(780, 820, 1.5, "look_left"), noah_at_table("laugh"), table_front(),
               bubble(330, 560, ["You too!"], size=80, tail_x=330))


def face_hot() -> str:
    x, y, s = 540, 1180, 2.7
    hx, hy = x, y - 92 * s
    heat = "".join(f'<path d="M{hx + dx},{hy - 250} q 18,-30 0,-60 q -18,-30 0,-60" stroke="#e0552b" stroke-width="12" '
                   f'fill="none" stroke-linecap="round" opacity="0.8"/>' for dx in (-120, 0, 120))
    return doc(restaurant(), f'<g opacity="0.5">{waiter(930, 820, 0.8, "calm", plate=False)}</g>',
               clip_below(up(NOAH, x, y, s, "strain"), 1920, "fh"),
               f'<ellipse cx="{hx - 92}" cy="{hy + 50}" rx="58" ry="34" fill="#e0552b" opacity="0.55"/>'
               f'<ellipse cx="{hx + 92}" cy="{hy + 50}" rx="58" ry="34" fill="#e0552b" opacity="0.55"/>', heat)


def car(person: dict, face: str, thought: str) -> str:
    road = ('<rect width="1080" height="1920" fill="#0f131b"/>'
            '<path d="M60,160 L1020,160 L1080,820 L0,820 Z" fill="#1b2638"/>'
            '<path d="M540,330 L360,820 L720,820 Z" fill="#2a2f3a"/>'
            + "".join(f'<rect x="{536 - k * 3}" y="{360 + k * 110}" width="{8 + k * 6}" height="{40 + k * 20}" fill="#d9a441" opacity="0.8"/>'
                      for k in range(4))
            + '<circle cx="860" cy="260" r="34" fill="#f4ead8" opacity="0.8"/>')
    wheel = ('<circle cx="540" cy="1640" r="300" fill="none" stroke="#2a2a33" stroke-width="56"/>'
             '<rect x="440" y="1600" width="200" height="90" rx="30" fill="#2a2a33"/>'
             '<rect y="1760" width="1080" height="160" fill="#20242e"/>')
    return doc(road, up(person, 540, 1180, 2.0, face), wheel, big_thought(540, 470, thought, k=1.6, w=380, tail=(560, 640)))


def replay_car() -> str:
    return car(NOAH, "sad", "You too?")


def replay_shower() -> str:
    tiles = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="1920" stroke="#b9cfd9" stroke-width="5"/>' for x in range(0, 1081, 135)) + \
            "".join(f'<line x1="0" y1="{y}" x2="1080" y2="{y}" stroke="#b9cfd9" stroke-width="5"/>' for y in range(0, 1921, 135))
    water = "".join(f'<line x1="{x}" y1="{260 + (x * 7) % 90}" x2="{x - 30}" y2="{560 + (x * 13) % 160}" stroke="#7fb3d5" '
                    f'stroke-width="7" stroke-linecap="round" opacity="0.7"/>' for x in range(330, 760, 48))
    return doc('<rect width="1080" height="1920" fill="#d7e6ee"/>', tiles,
               '<rect x="500" y="0" width="22" height="150" fill="#9aa3ad"/><path d="M420,150 L600,150 L560,210 L460,210 Z" fill="#9aa3ad"/>',
               water, clip_below(up(dict(NOAH, shirt=NOAH["skin"]), 540, 1350, 2.0, "sad"), 1920, "sh"),
               big_thought(540, 820, "Why did I say that?", k=1.4, w=460, tail=(560, 960)))


def replay_night() -> str:
    return doc(f'<rect width="1080" height="1920" fill="{NIGHT}"/>',
               '<rect x="640" y="220" width="320" height="380" rx="8" fill="#1b2638" stroke="#2c2a33" stroke-width="16"/>'
               '<circle cx="860" cy="320" r="30" fill="#f4ead8" opacity="0.8"/><circle cx="874" cy="310" r="27" fill="#1b2638"/>',
               '<rect x="160" y="900" width="760" height="320" rx="80" fill="#d9d3e6" opacity="0.3"/>',
               up(NOAH, 540, 1250, 1.9, "calm"),
               '<path d="M60,1380 Q540,1300 1020,1380 L1020,1920 L60,1920 Z" fill="#4b4f72"/>',
               clock(540, 1700, "1:00", 1.3), big_thought(330, 520, "They all heard it.", k=1.4, w=400, tail=(470, 760)))


def sister() -> str:
    return doc(f'<rect width="1080" height="1920" fill="{CREAM}"/>',
               clip_below(up(NOAH, 290, 1250, 1.6, "look_right") + up(SISTER, 790, 1250, 1.6, "look_left"), 1920, "ss"),
               bubble(720, 640, ["You said what?"], size=64, tail_x=790), text(950, 600, "?", 140, EMBER, weight=900))


def spotlight_title() -> str:
    return doc(f'<rect width="1080" height="1920" fill="{NIGHT}"/>', beam(540, 0, 1500, 160, 820, 0.4),
               clip_below(up(NOAH, 540, 1240, 1.6, "strain"), 1560, "st"),
               text(540, 1700, "The spotlight effect", 76, LIGHT, weight=900))


def own_spotlights() -> str:
    people = [(GUEST, 200, 0.95, "sad"), (SISTER, 880, 0.95, "calm"), (WAITER, 540, 1.25, "sad")]
    out = [f'<rect width="1080" height="1920" fill="{NIGHT}"/>']
    for k, (p, x, s, f) in enumerate(people):
        y = 820 if k < 2 else 1380
        out.append(beam(x, 0 if k < 2 else 560, y + 330 * s, 60, 300 * s, 0.32, gid=f"b{k}"))
        out.append(clip_below(up(p, x, y, s, f), y + 330 * s, f"o{k}"))
    return doc(*out)


def waiter_drive() -> str:
    return car(WAITER, "sad", "Enjoy your meal...?")


def waiter_slip() -> str:
    door = '<rect x="80" y="520" width="300" height="480" rx="6" fill="#6b5240"/><circle cx="350" cy="770" r="12" fill="#d9a441"/>'
    coat = dict(GUEST, shirt="#5b6b8c")
    return doc(restaurant(), door, up(coat, 240, 760, 1.15, "look_left"),
               f'<rect x="{240 - 132}" y="{760 + 330 * 1.15 - 10}" width="264" height="230" rx="40" fill="#3a3f4f"/>',
               waiter(760, 1050, 1.45, "strain", plate=False), bubble(620, 560, ["Enjoy your meal!"], size=56, tail_x=700))


def nobody() -> str:
    return doc(restaurant(), f'<g opacity="0.55">{waiter(900, 760, 0.8, "calm", plate=False)}</g>',
               clip_below(up(NOAH, 300, 1060, 1.4, "laugh") + up(SISTER, 760, 1060, 1.4, "laugh"), 1390, "nb"),
               table_front(),
               '<ellipse cx="300" cy="1440" rx="140" ry="34" fill="#fbfaf7" stroke="#cfc6b8" stroke-width="5"/>'
               '<ellipse cx="300" cy="1428" rx="80" ry="24" fill="#d98e5f"/>'
               '<ellipse cx="760" cy="1440" rx="140" ry="34" fill="#fbfaf7" stroke="#cfc6b8" stroke-width="5"/>'
               '<ellipse cx="760" cy="1428" rx="80" ry="24" fill="#8aa37b"/>')


SCENES = {"meal": meal, "you_too": you_too, "face_hot": face_hot, "replay_car": replay_car, "replay_shower": replay_shower,
          "replay_night": replay_night, "sister": sister, "spotlight_title": spotlight_title, "tshirt": tshirt_vertical,
          "result": result_vertical, "own_spotlights": own_spotlights, "waiter_drive": waiter_drive,
          "waiter_slip": waiter_slip, "nobody": nobody}


def build(names=None) -> None:
    DST.mkdir(parents=True, exist_ok=True)
    for name, fn in SCENES.items():
        if names and name not in names:
            continue
        svg = fn()
        (DST / f"{name}.svg").write_text(svg, encoding="utf-8")
        render_svg(svg, DST / f"{name}.png", W, H)


if __name__ == "__main__":
    build(sys.argv[1:] or None)
    print("Built", DST)
