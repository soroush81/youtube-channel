"""Illustrations for 'They Probably Liked You More Than You Think' (16:9). Original artwork for The Human Side."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import (EMBER, Person, _person, _esc, figure, hands, phone_closeup, render_svg, room,  # noqa: E402
                                      speech_bubble, svg_doc, thought_bubble)

SAM = dict(shirt="#4f6d8f", skin="#d9a07a", hair="#3a2a20", hair_style="short", pants="#2f3444", shoes="#2a2420")
JESS = dict(shirt="#c9736b", skin="#f1c9a5", hair="#6b4a2b", hair_style="long", pants="#3b4a63", shoes="#2a2420")
ROOMIE = dict(shirt="#d9a441", skin="#8d5a3b", hair="#1c1410", hair_style="curly", pants="#4a3f45", shoes="#2a2420")
GUEST1 = dict(shirt="#8aa37b", skin="#e0ac86", hair="#2b1d16", hair_style="bun")
GUEST2 = dict(shirt="#5f8f8b", skin="#c68a5e", hair="#1f1611", hair_style="short")


def up(p: dict, x: float, y: float, s: float, face: str) -> str:
    """Upper-body character (shoulder line at y)."""
    return _person(Person(x, y, s, p["shirt"], p["skin"], p["hair"], p["hair_style"], face))


def text(x, y, t, size=36, col="#2a2420", anchor="middle", weight=800) -> str:
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Nunito" font-weight="{weight}" '
            f'font-size="{size}" fill="{col}">{_esc(t)}</text>')


def lying(p: dict, hx: float, hy: float, s: float, face: str) -> str:
    """Character lying on their back in bed, head at (hx, hy), body to the right under a blanket."""
    body = _person(Person(0, 0, s, p["shirt"], p["skin"], p["hair"], p["hair_style"], face))
    # rotate so the head points left; the shoulder line (y=0) becomes vertical
    return f'<g transform="translate({hx + 92 * s} {hy}) rotate(-90)">{body}</g>'


def bed(x, y, w=1100, blanket="#5b6b8c") -> str:
    return (f'<rect x="{x}" y="{y}" width="{w}" height="150" rx="20" fill="#6b5240"/>'
            f'<rect x="{x - 20}" y="{y - 160}" width="40" height="310" rx="14" fill="#5a4537"/>'
            f'<ellipse cx="{x + 150}" cy="{y - 40}" rx="140" ry="60" fill="#e8e1d6"/>')


def blanket(x, y, w, color="#5b6b8c") -> str:
    return f'<path d="M{x},{y + 10} Q{x + w * 0.5},{y - 70} {x + w},{y - 10} L{x + w},{y + 90} L{x},{y + 90} Z" fill="{color}"/>'


def night_bed_scene(dx: float = 0, scale: float = 1.0) -> str:
    g = [bed(300, 760), lying(SAM, 480, 700, 0.85, "sad"), blanket(560, 720, 820)]
    return f'<g transform="translate({dx} 0) scale({scale})">{"".join(g)}</g>'


def sam_bed() -> str:
    b = [room(night=True, window_x=1480, lamp=False), '<rect width="1920" height="1080" fill="#0b0d12" opacity="0.25"/>',
         night_bed_scene(dx=-160, scale=1.3).replace('translate(-160 0)', 'translate(-160 -260)'),
         '<rect x="1650" y="620" width="150" height="110" rx="10" fill="#2a2f3a"/>',
         text(1725, 690, "1:07", 52, "#ff9a6a", weight=900)]
    b.append(thought_bubble(430, 190, "I talked too much.", w=460, tail_to=(470, 560)))
    b.append(thought_bubble(960, 140, "That joke was weird.", w=480, tail_to=(520, 590)))
    b.append(thought_bubble(1420, 270, "She was just being polite.", w=520, tail_to=(560, 610)))
    return svg_doc("".join(b))


def couch_pair(left: dict, right: dict, lf: str, rf: str, x0=560) -> str:
    s = 0.95
    return (f'<rect x="{x0 - 40}" y="600" width="880" height="190" rx="56" fill="#46546f"/>'
            + up(left, x0 + 240, 690, s, lf) + up(right, x0 + 560, 680, s, rf)
            + f'<rect x="{x0}" y="820" width="800" height="100" rx="30" fill="#5b6b8c"/>'
              f'<rect x="{x0 - 80}" y="760" width="110" height="200" rx="44" fill="#5b6b8c"/>'
              f'<rect x="{x0 + 770}" y="760" width="110" height="200" rx="44" fill="#5b6b8c"/>'
              f'<rect x="{x0 - 40}" y="900" width="880" height="140" rx="18" fill="#46546f"/>')


def jess_roommate() -> str:
    b = [room(night=True, window_x=140, lamp=True), couch_pair(JESS, ROOMIE, "laugh", "smile", x0=700)]
    b.append(speech_bubble(560, 230, "I met someone really nice tonight!"))
    return svg_doc("".join(b))


def bookshelf(x, y) -> str:
    out = [f'<rect x="{x}" y="{y}" width="260" height="560" fill="#5a4537"/>']
    cols = ["#c9736b", "#8aa37b", "#d9a441", "#5f8f8b", "#f2e6d8", "#4f6d8f", EMBER]
    for r in range(4):
        yy = y + 20 + r * 135
        out.append(f'<rect x="{x + 10}" y="{yy + 110}" width="240" height="12" fill="#3a2f28"/>')
        for k in range(8):
            out.append(f'<rect x="{x + 16 + k * 29}" y="{yy + 20 + (k % 3) * 6}" width="24" height="{90 - (k % 3) * 6}" fill="{cols[(k + r) % len(cols)]}"/>')
    return "".join(out)


def party() -> str:
    b = [room(night=True, window_x=1500, lamp=False)]
    for i in range(1, 16):  # string lights
        x = i * 120
        b.append(f'<circle cx="{x}" cy="{120 + (i % 2) * 24}" r="26" fill="url(#glow)" opacity="0.6"/><circle cx="{x}" cy="{120 + (i % 2) * 24}" r="7" fill="#ffd9a8"/>')
    b.append(bookshelf(200, 300))
    b.append('<rect x="1330" y="700" width="380" height="24" fill="#8a6d58"/><rect x="1350" y="724" width="20" height="140" fill="#5a4537"/><rect x="1670" y="724" width="20" height="140" fill="#5a4537"/>'
             '<ellipse cx="1430" cy="690" rx="60" ry="14" fill="#e8b85e"/><ellipse cx="1600" cy="690" rx="60" ry="14" fill="#c0503a"/>')
    b.append('<g opacity="0.35">' + up(GUEST1, 1500, 520, 0.6, "laugh") + up(GUEST2, 1700, 520, 0.6, "smile") + '</g>')
    b.append(figure(720, 960, 0.78, SAM, face="laugh", arms="down"))
    b.append(figure(1120, 960, 0.78, JESS, face="laugh", arms="down"))
    return svg_doc("".join(b))


def lab() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9e4dc"/><rect y="840" width="1920" height="240" fill="#cfc6b8"/>',
         '<circle cx="960" cy="200" r="70" fill="#ffffff" stroke="#5a4f55" stroke-width="10"/><line x1="960" y1="200" x2="960" y2="150" stroke="#2a2420" stroke-width="8"/><line x1="960" y1="200" x2="995" y2="210" stroke="#2a2420" stroke-width="6"/>',
         '<rect x="1560" y="420" width="90" height="60" rx="8" fill="#2a2420"/><circle cx="1605" cy="450" r="18" fill="#5b6b8c"/><line x1="1605" y1="480" x2="1605" y2="840" stroke="#2a2420" stroke-width="8"/>'
         '<line x1="1605" y1="840" x2="1560" y2="880" stroke="#2a2420" stroke-width="8"/><line x1="1605" y1="840" x2="1650" y2="880" stroke="#2a2420" stroke-width="8"/>']
    b.append(up(dict(shirt="#d9a441", skin="#f0c4a0", hair="#3b2418", hair_style="long"), 700, 620, 0.95, "look_right"))
    b.append(up(dict(shirt="#5f8f8b", skin="#c68a5e", hair="#2b1d16", hair_style="curly"), 1220, 620, 0.95, "look_left"))
    b.append('<rect x="560" y="820" width="800" height="30" rx="10" fill="#a8743f"/>')
    b.append(text(960, 1000, "5 minutes", 48, "#5a4f55", weight=900))
    return svg_doc("".join(b))


def phone_draft() -> str:
    return svg_doc(phone_closeup("Jess", [], typing="Hey, it was great meeting you", skin=SAM["skin"], sleeve=SAM["shirt"], night=False))


def jess_waiting() -> str:
    b = [room(night=False, window_x=1450, lamp=False)]
    b.append('<rect x="250" y="250" width="200" height="220" rx="10" fill="#f6f1ea"/><rect x="250" y="250" width="200" height="60" rx="10" fill="#c0503a"/>')
    b.append(text(350, 296, "TUE", 40, "#ffffff", weight=900) + text(350, 420, "14", 110, "#2a2420", weight=900))
    b.append(couch_pair(JESS, JESS, "calm", "calm", x0=640).split(up(JESS, 640 + 560, 680, 0.95, "calm"))[0])
    b.append('<rect x="640" y="820" width="800" height="100" rx="30" fill="#5b6b8c"/><rect x="560" y="760" width="110" height="200" rx="44" fill="#5b6b8c"/>'
             '<rect x="1410" y="760" width="110" height="200" rx="44" fill="#5b6b8c"/><rect x="600" y="900" width="880" height="60" rx="18" fill="#46546f"/>')
    b.append('<rect x="845" y="745" width="70" height="120" rx="12" fill="#14161a"/><rect x="852" y="755" width="56" height="96" rx="8" fill="#3b4a63"/>')
    b.append(hands(880, 800, 0.95, JESS["skin"], spread=48))
    b.append(speech_bubble(1050, 420, "No new messages", tail="down-left"))
    return svg_doc("".join(b))


def observers() -> str:
    b = [room(night=False, window_x=1500, lamp=False)]
    b.append('<rect x="560" y="180" width="800" height="470" rx="20" fill="#14161a"/><rect x="580" y="200" width="760" height="430" rx="10" fill="#e9e4dc"/>'
             '<rect x="900" y="650" width="120" height="80" fill="#2a2f3a"/><rect x="820" y="730" width="280" height="20" rx="8" fill="#2a2f3a"/>')
    b.append(f'<g transform="translate(580 200) scale(0.4)">{lab_people()}</g>')
    for hx in (850, 1080):  # little hearts the observers "see"
        b.append(f'<path d="M{hx},330 c-20,-30 -60,-10 -40,20 l40,40 l40,-40 c20,-30 -20,-50 -40,-20 z" fill="{EMBER}"/>')
    b.append(up(dict(shirt="#8aa37b", skin="#e0ac86", hair="#2b1d16", hair_style="bun"), 300, 900, 0.85, "smile"))
    b.append(up(dict(shirt="#d9a441", skin="#8d5a3b", hair="#1c1410", hair_style="curly"), 1620, 900, 0.85, "smile"))
    return svg_doc("".join(b))


def lab_people() -> str:
    return (up(dict(shirt="#d9a441", skin="#f0c4a0", hair="#3b2418", hair_style="long"), 700, 620, 0.95, "laugh")
            + up(dict(shirt="#5f8f8b", skin="#c68a5e", hair="#2b1d16", hair_style="curly"), 1220, 620, 0.95, "laugh"))


def replay() -> str:
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>']
    b.append(up(SAM, 360, 820, 1.05, "sad"))
    frames = [("Talked", "too much."), ("Weird", "joke."), ("Awkward", "pause."), ("Said", "'you too'.")]
    b.append('<rect x="700" y="260" width="1120" height="380" rx="16" fill="#14161a"/>')
    for k in range(12):
        b.append(f'<rect x="{720 + k * 92}" y="276" width="50" height="26" rx="5" fill="#3a3f4f"/><rect x="{720 + k * 92}" y="594" width="50" height="26" rx="5" fill="#3a3f4f"/>')
    for k, f in enumerate(frames):
        fx = 730 + k * 270
        b.append(f'<rect x="{fx}" y="320" width="250" height="250" rx="12" fill="#2f3444"/>')
        b.append(text(fx + 125, 430, f[0], 36, "#f2e6d8") + text(fx + 125, 476, f[1], 36, "#f2e6d8"))
        b.append(f'<path d="M{fx + 95},520 l60,40 M{fx + 155},520 l-60,40" stroke="#e0552b" stroke-width="10" stroke-linecap="round"/>')
    b.append(f'<path d="M1210,760 l-60,35 l60,35 z M1290,760 l-60,35 l60,35 z" fill="{EMBER}"/>')
    b.append(text(1260, 900, "Highlight reel of my mistakes", 46, "#f2e6d8", weight=900))
    return svg_doc("".join(b))


def workshop() -> str:
    b = [room(night=False, window_x=1520, lamp=False)]
    pairs = [(300, GUEST1, JESS), (1100, ROOMIE, SAM)]
    for x, a, c in pairs:
        b.append(up(a, x, 820, 0.85, "look_right") + up(c, x + 300, 820, 0.85, "look_left"))
    b.append('<rect x="560" y="120" width="800" height="120" rx="14" fill="#f6f1ea"/>' + text(960, 198, "Talking to Strangers · Workshop", 46, "#2a2420", weight=900))
    return svg_doc("".join(b))


def dorm() -> str:
    b = [room(night=False, window_x=820, lamp=False)]
    b.append('<rect x="120" y="560" width="520" height="80" rx="10" fill="#8a6d58"/><rect x="1280" y="560" width="520" height="80" rx="10" fill="#8a6d58"/>')
    b.append(up(dict(shirt="#5f8f8b", skin="#c68a5e", hair="#2b1d16", hair_style="curly"), 380, 560, 0.8, "smile"))
    b.append(up(dict(shirt="#d9a441", skin="#f0c4a0", hair="#3b2418", hair_style="short"), 1540, 560, 0.8, "look_left"))
    months = ["SEP", "OCT", "DEC", "FEB", "MAY"]
    b.append('<rect x="360" y="820" width="1200" height="8" rx="4" fill="#f2e6d8"/>')
    for k, m in enumerate(months):
        x = 360 + k * 300
        b.append(f'<circle cx="{x}" cy="824" r="26" fill="{EMBER if k < 4 else "#8aa37b"}"/>' + text(x, 905, m, 40, "#f2e6d8", weight=900))
    b.append(text(960, 1000, "The gap lasted for months", 44, "#f2e6d8", weight=900))
    return svg_doc("".join(b))


def split_night() -> str:
    left = ('<g clip-path="url(#L)"><rect width="960" height="1080" fill="#1c212b"/>'
            f'<g transform="translate(-140 60) scale(0.82)">{night_bed_scene()}</g>'
            + thought_bubble(470, 220, "She didn't like me.", w=480, tail_to=(380, 600)) + '</g>')
    right = ('<g clip-path="url(#R)"><rect x="960" width="960" height="1080" fill="#5a4f55"/>'
             '<circle cx="1440" cy="560" r="420" fill="url(#glow)" opacity="0.35"/>'
             f'<g transform="translate(760 180) scale(0.7)">{couch_pair(JESS, ROOMIE, "laugh", "smile", x0=700)}</g>'
             + speech_bubble(1100, 240, "He was so nice!") + '</g>')
    clips = '<defs><clipPath id="L"><rect width="960" height="1080"/></clipPath><clipPath id="R"><rect x="960" width="960" height="1080"/></clipPath></defs>'
    return svg_doc(clips + left + right + '<rect x="954" width="12" height="1080" fill="#f2e6d8"/>')


def flip() -> str:
    b = ['<rect width="1920" height="1080" fill="#2c3343"/>']
    b.append(up(SAM, 480, 800, 1.0, "sad") + speech_bubble(250, 330, "Sorry, I talk too much!"))
    b.append(up(JESS, 1440, 800, 1.0, "laugh") + speech_bubble(1200, 330, "Sorry, I talk too much!", tail="down-right"))
    b.append(f'<path d="M1600,560 c-20,-30 -60,-10 -40,20 l40,40 l40,-40 c20,-30 -20,-50 -40,-20 z" fill="{EMBER}"/>')
    b.append(f'<path d="M880,560 A120,120 0 1 1 1040,560" stroke="#f2e6d8" stroke-width="14" fill="none"/><path d="M1040,560 l-40,-10 l30,40 z" fill="#f2e6d8"/>')
    b.append(text(960, 130, "Would you judge them for it?", 58, "#f2e6d8", weight=900))
    return svg_doc("".join(b))


def reply() -> str:
    return svg_doc(phone_closeup("Jess", [("out", "Hey, it was really nice talking to you. Still up for that coffee?"),
                                          ("in", "I was hoping you'd text. Saturday?")], skin=SAM["skin"], sleeve=SAM["shirt"]))


def coffee() -> str:
    b = [room(night=False, window_x=780, lamp=False)]
    b.append(up(SAM, 700, 640, 0.95, "laugh") + up(JESS, 1220, 640, 0.95, "laugh"))
    b.append('<rect x="560" y="780" width="800" height="30" rx="10" fill="#8a6d58"/><rect x="940" y="810" width="40" height="240" fill="#5a4537"/>')
    for cx in (840, 1080):
        b.append(f'<rect x="{cx - 34}" y="700" width="68" height="80" rx="10" fill="#f2e6d8"/><path d="M{cx + 34},720 q30,10 0,40" stroke="#f2e6d8" stroke-width="10" fill="none"/>'
                 f'<path d="M{cx - 10},680 q10,-20 0,-40 M{cx + 10},680 q10,-20 0,-40" stroke="#d9cfc2" stroke-width="5" fill="none"/>')
    return svg_doc("".join(b))


SCENES = {"sam_bed": sam_bed, "jess_roommate": jess_roommate, "party": party, "lab": lab, "phone_draft": phone_draft,
          "jess_waiting": jess_waiting, "observers": observers, "replay": replay, "workshop": workshop, "dorm": dorm,
          "split_night": split_night, "flip": flip, "reply": reply, "coffee": coffee}


def render_all(out_dir: Path, only=None, size=(2208, 1242)):
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, fn in SCENES.items():
        if only and name not in only:
            continue
        svg = fn()
        (out_dir / f"{name}.svg").write_text(svg, encoding="utf-8")
        render_svg(svg, out_dir / f"{name}.png", *size)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    render_all(root / "data/projects/the-liking-gap/visuals/illustrations", sys.argv[1:] or None)
