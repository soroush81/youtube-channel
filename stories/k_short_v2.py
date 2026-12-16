"""Short "k", v2 look (owner, 2026-12-16: "شخصیتا بیش از حد بزرگن ... محیطم نشون داده بشه ... چشما معمولی ... در حد
شورت ۶ و ۷" and "چشا بسته اس یه کم بازتر"): the S5/S6 illustration-kit characters at normal size inside full
environments, with small open eyes (white + pupil + highlight), brows, blinks and a talking mouth. Animated with
modules/svg_anim.py on the narration clock.

Run:  python stories/k_short_v2.py sample      -> 2-scene sample clip for the owner
      python stories/k_short_v2.py [scene ...]  -> animations next to illustrations/<scene>.png
"""
from __future__ import annotations

import math
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import figure  # noqa: E402
from modules.svg_anim import ease, pop, ramp, render_animation, scaled  # noqa: E402
from stories.k_short import (DST, H, INK, MSG_BLUE, MSG_GREY, PRJ, W, T, at, bg, bubble, cam, cloud, doc,  # noqa: E402
                             long_message, radial, vignette, window_city)
from stories.why_we_stay_up_late import up  # noqa: E402

EMMA = dict(shirt="#e8637f", skin="#f3cba8", hair="#4a2c1d", hair_style="long", pants="#3a3f5c", shoes="#2a2420")
LEO = dict(shirt="#3f7cac", skin="#c68a5e", hair="#1f1611", hair_style="short", pants="#2f3444", shoes="#2a2420")
DARK = "#2a2420"


# ----------------------------------------------------------------------------------- open-eyed head
def head(x, y, s, p, expr="calm", t=0.0, *, talk=None, blink_phase=0.0, look=0.0, tears=0.0) -> str:
    """Redraws the head of an illustration_kit person (shoulder line y, scale s) with open eyes and brows."""
    hx, hy, r = x, y - 92 * s, 64 * s
    skin, hair = p["skin"], p["hair"]
    out = [f'<circle cx="{hx}" cy="{hy}" r="{r}" fill="{skin}"/>']
    st = p.get("hair_style", "short")
    if st in ("short", "long", "bun"):
        out.append(f'<path d="M{hx - r},{hy + 4 * s} Q{hx - r - 4 * s},{hy - r - 12 * s} {hx + 6 * s},{hy - r - 4 * s} '
                   f'Q{hx + r + 8 * s},{hy - r + 6 * s} {hx + r},{hy + 2 * s} Q{hx + r - 18 * s},{hy - 34 * s} {hx - 8 * s},{hy - 40 * s} '
                   f'Q{hx - r + 16 * s},{hy - 34 * s} {hx - r},{hy + 4 * s} Z" fill="{hair}"/>')
    out += [f'<circle cx="{hx + d * 36 * s}" cy="{hy + 22 * s}" r="{10 * s}" fill="#e8907e" opacity="0.35"/>' for d in (-1, 1)]
    ey = hy + 4 * s
    closed = (t + blink_phase) % 3.6 < 0.13
    happy = expr in ("happy", "laugh")
    for d in (-1, 1):
        ex = hx + d * 22 * s
        if closed or happy:
            out.append(f'<path d="M{ex - 9 * s},{ey + (2 if happy else 0) * s} Q{ex},{ey + (-8 if happy else 5) * s} {ex + 9 * s},{ey + (2 if happy else 0) * s}" '
                       f'stroke="{DARK}" stroke-width="{4 * s}" fill="none" stroke-linecap="round"/>')
        else:
            pr = 5.6 * s if expr != "shocked" else 3.6 * s
            out.append(f'<ellipse cx="{ex}" cy="{ey}" rx="{9.5 * s}" ry="{10.5 * s}" fill="#ffffff" stroke="{DARK}" stroke-width="{1.6 * s}"/>'
                       f'<circle cx="{ex + look * 3 * s}" cy="{ey + 1 * s}" r="{pr}" fill="{DARK}"/>'
                       f'<circle cx="{ex + look * 3 * s - 2 * s}" cy="{ey - 2 * s}" r="{1.8 * s}" fill="#ffffff"/>')
        # brows
        tilt = {"worried": -5, "sad": -4, "angry": 6, "shocked": -2}.get(expr, 0) * s
        by = hy - 13 * s - (4 * s if expr == "shocked" else 0)
        inner_y = by - (5 * s if expr in ("worried", "sad") else 0) + (6 * s if expr == "angry" else 0)
        outer_y = by
        ix, ox = ex - d * 9 * s, ex + d * 9 * s
        out.append(f'<path d="M{ix},{inner_y} L{ox},{outer_y}" stroke="{hair}" stroke-width="{4.2 * s}" stroke-linecap="round"/>')
    my = hy + 30 * s
    if talk and talk[0] <= t <= talk[1]:
        o = 0.3 + 0.7 * abs(math.sin(t * 14)) * (0.75 + 0.25 * math.sin(t * 5.1))
        out.append(f'<ellipse cx="{hx}" cy="{my}" rx="{10 * s}" ry="{(2.5 + 8 * o) * s}" fill="#5a2430"/>')
    elif expr in ("happy", "laugh"):
        out.append(f'<path d="M{hx - 17 * s},{my - 4 * s} Q{hx},{my + 18 * s} {hx + 17 * s},{my - 4 * s} Z" fill="#5a2430"/>'
                   f'<path d="M{hx - 12 * s},{my + 2 * s} Q{hx},{my + 11 * s} {hx + 12 * s},{my + 2 * s}" fill="#e0707a"/>')
    elif expr in ("sad", "worried"):
        out.append(f'<path d="M{hx - 12 * s},{my + 6 * s} Q{hx},{my - 4 * s} {hx + 12 * s},{my + 6 * s}" stroke="{DARK}" stroke-width="{4 * s}" fill="none" stroke-linecap="round"/>')
    elif expr == "angry":
        out.append(f'<path d="M{hx - 12 * s},{my + 2 * s} L{hx + 12 * s},{my + 2 * s}" stroke="{DARK}" stroke-width="{4.5 * s}" stroke-linecap="round"/>')
    elif expr == "shocked":
        out.append(f'<ellipse cx="{hx}" cy="{my + 2 * s}" rx="{7 * s}" ry="{9 * s}" fill="#5a2430"/>')
    else:
        out.append(f'<path d="M{hx - 13 * s},{my} Q{hx},{my + 10 * s} {hx + 13 * s},{my}" stroke="{DARK}" stroke-width="{4 * s}" fill="none" stroke-linecap="round"/>')
    if tears > 0:
        for d in (-1, 1):
            ex = hx + d * 24 * s
            out.append(f'<path d="M{ex},{ey + 10 * s} L{ex + d * 2 * s},{ey + (10 + 26 * tears) * s}" stroke="#8fd3ff" stroke-width="{4 * s}" stroke-linecap="round"/>')
    return "".join(out)


def char_up(x, y, s, p, expr, t, bob=4.0, phase=0.0, **kw) -> str:
    """Upper body (illustration_kit.up geometry) with the open-eyed head, gentle breathing."""
    dy = bob * math.sin(t * 2.1 + phase)
    return f'<g transform="translate(0,{dy:.2f})">' + up(p, x, y, s, "calm") + head(x, y, s, p, expr, t, blink_phase=phase, **kw) + '</g>'


def char_full(x, ground, s, p, expr, t, arms="down", bob=3.0, phase=0.0, **kw) -> str:
    dy = bob * math.sin(t * 2.1 + phase)
    y = ground - 760 * s
    return (f'<g transform="translate(0,{dy:.2f})">' + figure(x, ground, s, p, "calm", arms=arms)
            + head(x, y, s, p, expr, t, blink_phase=phase, **kw) + '</g>')


def phone_in_hands(x, y, s, p, glow=True) -> str:
    g = f'<circle cx="{x}" cy="{y - 40 * s}" r="{170 * s}" fill="url(#pglow)" opacity="0.7"/>' + radial("pglow", "#bfe3ff", 0.7) if glow else ""
    return (g + f'<rect x="{x - 34 * s}" y="{y - 60 * s}" width="{68 * s}" height="{118 * s}" rx="{11 * s}" fill="#14161a"/>'
            f'<rect x="{x - 27 * s}" y="{y - 52 * s}" width="{54 * s}" height="{100 * s}" rx="{7 * s}" fill="#dfe9f2"/>'
            f'<circle cx="{x - 44 * s}" cy="{y + 20 * s}" r="{22 * s}" fill="{p["skin"]}"/><circle cx="{x + 44 * s}" cy="{y + 20 * s}" r="{22 * s}" fill="{p["skin"]}"/>')


# ----------------------------------------------------------------------------------- environments
def bedroom_night(t) -> str:
    return (bg("bn", "#1b1d33", "#2a2540")
            + '<rect x="620" y="250" width="330" height="400" rx="10" fill="#22304f" stroke="#3a3550" stroke-width="16"/>'
            + '<line x1="785" y1="250" x2="785" y2="650" stroke="#3a3550" stroke-width="10"/>'
            + f'<circle cx="880" cy="340" r="34" fill="#f4ead8" opacity="{0.8 + 0.05 * math.sin(t * 2)}"/><circle cx="895" cy="328" r="30" fill="#22304f"/>'
            + "".join(f'<circle cx="{660 + (i * 53) % 260}" cy="{290 + (i * 97) % 320}" r="3" fill="#fff" opacity="{0.4 + 0.4 * math.sin(t * 3 + i)}"/>' for i in range(9))
            + '<rect x="70" y="330" width="220" height="300" rx="10" fill="#3a3550"/><rect x="95" y="360" width="170" height="110" fill="#5b4f7a"/>'
            + '<rect x="40" y="1060" width="1000" height="300" rx="40" fill="#3d3a63"/>'
            + '<rect x="60" y="900" width="420" height="200" rx="60" fill="#d9d3e6" opacity="0.35"/>'
            + '<rect x="0" y="1360" width="1080" height="560" fill="#241f33"/>'
            + '<rect x="820" y="1000" width="200" height="300" rx="12" fill="#3a2f28"/><rect x="870" y="940" width="18" height="70" fill="#5a4a3a"/>'
            + '<path d="M830,940 L930,940 L905,880 L855,880 Z" fill="#ffd98a" opacity="0.9"/><circle cx="880" cy="930" r="120" fill="url(#lampg)" opacity="0.5"/>'
            + radial("lampg", "#ffd98a", 0.6))


def bus_interior(t) -> str:
    out = [bg("bi", "#3a3f5c", "#262a3e"), window_city(t, 300, 520),
           '<rect x="0" y="280" width="1080" height="30" fill="#c9ccd8"/><rect x="0" y="810" width="1080" height="30" fill="#c9ccd8"/>',
           '<rect x="355" y="280" width="24" height="560" fill="#c9ccd8"/><rect x="715" y="280" width="24" height="560" fill="#c9ccd8"/>',
           '<rect x="0" y="840" width="1080" height="1080" fill="#4a4f6c"/>',
           '<rect x="950" y="0" width="22" height="1400" fill="#d8b04a"/>',
           '<rect x="0" y="1330" width="1080" height="590" fill="#2f3248"/>']
    for x in (120, 520):   # seats
        out.append(f'<rect x="{x}" y="960" width="330" height="380" rx="40" fill="#b8455a"/><rect x="{x + 20}" y="990" width="290" height="330" rx="30" fill="#d0566c"/>')
    return "".join(out)


# ----------------------------------------------------------------------------------- scenes
def s_chat2(t):
    tk = at("k.", 3.5)
    body = [bedroom_night(t)]
    body.append(char_up(540, 1060, 1.25, EMMA, "calm" if t < tk else "shocked", t, phase=0.3, look=0.0))
    body.append(phone_in_hands(540, 1230, 1.2, EMMA))
    body.append('<path d="M0,1330 Q540,1260 1080,1330 L1080,1920 L0,1920 Z" fill="#4b4f7a"/>'
                '<path d="M0,1330 Q540,1260 1080,1330" stroke="#5d6190" stroke-width="16" fill="none"/>')
    # floating chat card
    card_k = ramp(t, 0.0, 0.4)
    msg, mh = long_message(170, 330, 520, ramp(t, 0.1, 0.6)) if t > 0.1 else ("", 560)
    card = [f'<rect x="120" y="230" width="820" height="{mh + 330}" rx="40" fill="#ffffff" opacity="0.96" filter="url(#soft)"/>',
            T(530, 300, "Leo", 40, "#555", weight=900), '<line x1="160" y1="320" x2="900" y2="320" stroke="#e5e5ee" stroke-width="3"/>',
            f'<g transform="translate(220,0)">{msg}</g>']
    if t > 1.0:
        card.append(T(900, 330 + mh + 40, "Delivered", 26, "#9a9aa8", anchor="end", weight=800))
    if 1.6 < t < tk:
        card.append(bubble(170, 330 + mh + 70, 150, 76, MSG_GREY, right=False))
        card += [f'<circle cx="{208 + i * 36}" cy="{330 + mh + 108 - 9 * abs(math.sin(t * 6 + i * 0.8))}" r="10" fill="#9a9aa8"/>' for i in range(3)]
    if t >= tk:
        card.append(scaled(bubble(170, 330 + mh + 70, 120, 92, MSG_GREY, right=False) + T(230, 330 + mh + 135, "k", 58, INK),
                           230, 330 + mh + 116, pop(t, tk, 0.3)))
    body.append(f'<g opacity="{card_k}" transform="translate(540,120) scale(0.72) translate(-530,{-200 + (1 - ease(card_k)) * 40})">' + "".join(card) + '</g>')
    shake = 6 * math.sin(t * 60) * max(0, 1 - (t - tk) / 0.35) if t >= tk else 0
    return doc(cam("".join(body), 1.0 + 0.04 * ramp(t, 0, 4.7), dx=shake), vignette())


def s_bus2(t):
    a = at("On the bus")
    body = [bus_interior(t)]
    vib = 2.5 * math.sin(t * 31) + 1.5 * math.sin(t * 17)
    body.append(f'<g transform="translate(0,{vib:.1f})">')
    body.append(char_up(270, 1050, 1.15, EMMA, "worried", t, phase=0.5, look=-0.6))
    body.append(char_up(770, 1080, 1.0, dict(shirt="#6b8f71", skin="#d9a77e", hair="#2a2420", hair_style="short"), "calm", t, phase=2.0, look=0.4))
    body.append(phone_in_hands(270, 1280, 1.05, EMMA, glow=True))
    body.append('</g>')
    body.append('<rect x="60" y="1360" width="420" height="560" rx="50" fill="#b8455a"/><rect x="560" y="1360" width="420" height="560" rx="50" fill="#b8455a"/>'
                '<rect x="60" y="1360" width="420" height="40" rx="20" fill="#d0566c"/><rect x="560" y="1360" width="420" height="40" rx="20" fill="#d0566c"/>')
    body.append(cloud(470, 560, "He's annoyed.", pop(t, at("annoyed."), 0.35), 72))
    return doc(cam("".join(body), 1.0 + 0.03 * ramp(t, a, a + 2)), vignette())


SCENES = {"chat2": (s_chat2, 0.0, 4.7 + 0.0), "bus2": (s_bus2, None, None)}


def _window(name):
    if name == "chat2":
        return 0.0, at("No period.") + 1.0
    if name == "bus2":
        return at("On the bus") - 0.7, at("At work") + 1.0
    raise KeyError(name)


def _render(name):
    a, b = _window(name)
    render_animation(SCENES[name][0], a, b, DST / f"{name}.png")
    return name


def sample(out: Path) -> Path:
    """chat2 (0 – 'No period.') + bus2 ('On the bus' – 'At work') with their narration, for the owner to judge the look."""
    with ProcessPoolExecutor(2) as ex:
        list(ex.map(_render, ["chat2", "bus2"]))
    wav = PRJ / "audio" / "narration.wav"
    parts = []
    for name, a, b in [("chat2", 0.0, at("No period.")), ("bus2", at("On the bus"), at("At work"))]:
        a0 = _window(name)[0]
        part = out.with_name(f"_{name}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a - a0:.3f}", "-t", f"{b - a:.3f}", "-i", str(DST / f"{name}.anim.mp4"),
                        "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(wav), "-map", "0:v", "-map", "1:a",
                        "-vf", "scale=720:1280", "-c:v", "libx264", "-crf", "20", "-c:a", "aac", "-b:a", "128k", str(part)], check=True)
        parts.append(part)
    lst = out.with_name("_list.txt")
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
    for p in parts + [lst]:
        p.unlink()
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["sample"]:
        print(sample(Path(sys.argv[2]) if len(sys.argv) > 2 else PRJ.parent.parent.parent / "exports" / "previews" / "short-k_sample_v2style.mp4"))
    else:
        with ProcessPoolExecutor(3) as ex:
            for n in ex.map(_render, sys.argv[1:] or list(SCENES)):
                print("rendered", n)
