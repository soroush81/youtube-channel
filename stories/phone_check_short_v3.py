"""Short "Why You Keep Checking Your Phone for No Reason", script v003 (owner's ChatGPT draft adapted; owner approved
the narration 2026-12-20: "اوکیه"). Alex (new character, narrator only) on his couch in every story scene, always drawn
full body seated (sit=True) so his legs never appear or vanish between scenes (owner on v1: "پا نداره بهو پا در میاره").

Look: WARM CINEMATIC MODERN + rig v4 (same helpers as stories/phone_check_short.py / stories/adhd_short.py).
Drawn text stays above the caption band; word captions are burned in by produce().

Run:  python stories/phone_check_short_v3.py stills [scene ...]   -> contact sheet
      python stories/phone_check_short_v3.py [scene ...]          -> <scene>.anim.mp4 in visuals/illustrations_v3/
      python stories/phone_check_short_v3.py directives           -> script_v004 = script_v003 text + image directives
"""
from __future__ import annotations

import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.character import character as rig, pose_points  # noqa: E402
from modules.style import P  # noqa: E402
from modules.svg_anim import ease, pop, ramp, render_animation, scaled, words_between  # noqa: E402
from stories.adhd_short import anton, cam, doc, floor_lamp, pill, room, txt  # noqa: E402
from stories.phone_check_short import phone, phone_card  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PRJ = ROOT / "data" / "projects" / "short-phone-check"
DST = PRJ / "visuals" / "illustrations_v3"
W, H = 1080, 1920
INK = P["ink"]
ALEX = dict(shirt="#d9a441", skin="#c68a5e", hair="#2b1d16", hair_style="short", pants="#3b4a63", shoes="#2a2420")
AX, AY, AS = 640, 860, 1.0          # Alex on the couch: always here, always seated, always full body

_M = json.loads((PRJ / "audio" / "manifest.json").read_text())
WORDS, SEGS, END = _M["words"], _M["segments"], _M["duration"]


def seg(i: int) -> tuple[float, float]:
    return SEGS[i]["start"], SEGS[i]["end"]


def at(phrase: str, after: float = 0.0) -> float:
    """Start time of the first word of `phrase` at or after `after`."""
    first = phrase.lower().split()[0].strip(".,?!")
    for w in WORDS:
        if w["start"] >= after - 0.05 and w["text"].lower().strip(".,?!\"") == first:
            sp = words_between([x for x in WORDS if x["start"] >= w["start"] - 0.01], phrase)
            if sp:
                return sp[0]
    return after


def alex(t, expr="calm", pose="down", look=-0.6, gaze_y=0.0, **kw) -> str:
    return rig(ALEX, AX, AY, AS, t, expr=expr, words=WORDS, seed="alex", light=1, sit=True, pose=pose, look=look,
               gaze_y=gaze_y, **kw)


def sofa() -> str:
    """Smaller couch on the right (Alex sits at x=640), TV on a low stand on the left, facing him."""
    y = 1250
    return (f'<rect x="330" y="{y - 260}" width="720" height="230" rx="60" fill="#8271b5"/>'
            f'<rect x="330" y="{y - 60}" width="720" height="200" rx="40" fill="#6f5fa3"/>'
            f'<rect x="300" y="{y - 140}" width="110" height="280" rx="50" fill="#7466ab"/>'
            f'<rect x="980" y="{y - 140}" width="110" height="280" rx="50" fill="#7466ab"/>')


def tv(t, mode="show") -> str:
    """TV on a stand at the left, screen angled toward Alex. mode: show | ad."""
    x, y = 150, 900
    out = [f'<rect x="{x - 110}" y="{y + 150}" width="220" height="{FLOOR_Y - y - 150}" rx="10" fill="{P["wood_dark"]}"/>',
           f'<path d="M{x - 130},{y - 150} L{x + 140},{y - 120} L{x + 140},{y + 130} L{x - 130},{y + 150} Z" fill="#1d2027"/>']
    if mode == "show":
        sun = 40 * math.sin(t * 0.8)
        out.append(f'<path d="M{x - 115},{y - 132} L{x + 126},{y - 105} L{x + 126},{y + 116} L{x - 115},{y + 134} Z" fill="#3c5566"/>'
                   f'<circle cx="{x + 30 + sun}" cy="{y - 40}" r="34" fill="#e6b75a" opacity="0.85"/>')
    else:
        out.append(f'<path d="M{x - 115},{y - 132} L{x + 126},{y - 105} L{x + 126},{y + 116} L{x - 115},{y + 134} Z" fill="#e6b75a"/>'
                   + txt(x + 6, y + 24, "AD", 76, INK, 900))
    out.append(f'<ellipse cx="{x + 260}" cy="{y}" rx="300" ry="240" fill="url(#lamp)" opacity="0.25"/>')
    return "".join(out)


FLOOR_Y = 1340


def living(t, tv_mode="show", night=0.7) -> str:
    return room(night=night, warm=0.3) + floor_lamp(1010, 0.9) + tv(t, tv_mode) + sofa()


ZOOM = 1.3


def acam(body: str, k: float = 1.0, cx: float = 560, cy: float = 1000) -> str:
    """Room camera: 1.3x closer than the full room, so Alex and the couch fill the frame (the floor below stays calm
    for the captions)."""
    return cam(body, k * ZOOM, cx=min(max(cx, 500), 640), cy=cy)


def cushion_phone(k_visible: float) -> str:
    """Phone lying on the couch cushion next to Alex (face down = dark)."""
    if k_visible <= 0.01:
        return ""
    return (f'<g opacity="{k_visible:.2f}"><rect x="820" y="1176" width="120" height="28" rx="8" fill="#22262e" '
            f'transform="rotate(-6 880 1190)"/></g>')


def phone_follow(t, pose, glow=1.0) -> str:
    """Phone drawn in Alex's right hand wherever the (keyframed) pose puts it, so it travels with the hand."""
    hx, hy = pose_points(t, pose, AX, AY, AS)[1][2]
    k = min(1.0, max(0.0, (hy - (AY + 126 * AS)) / (170 * AS)))      # 0 at the chest -> 1 when the hand is down
    if k >= 0.99:
        return ""
    return f'<g opacity="{1 - k:.2f}">' + phone(hx - 30 * AS, hy - 126 * AS, AS, glow=glow * (1 - k)) + "</g>"


def phone_down_k(t, pose) -> float:
    hy = pose_points(t, pose, AX, AY, AS)[1][2][1]
    return min(1.0, max(0.0, (hy - (AY + 126 * AS)) / (170 * AS)))


def held(t, a, b) -> float:
    """1 while the phone is in his hands (between a and b)."""
    return 1.0 if a <= t < b else 0.0


def scene_alex(t, holding: bool, expr, pose, glow=1.0, gaze=0.8, look=-0.2, tv_mode="show", extra="", mood=None, k=1.0):
    body = [living(t, tv_mode), alex(t, expr, pose, look=look, gaze_y=gaze)]
    if holding:
        body.append(phone(AX, AY, AS, glow=glow))
    return doc(acam("".join(body), k, cx=600, cy=1000) + extra, mood)


# ------------------------------------------------------------------------------------------------ scenes
def s_hook(t):
    """You just checked your phone. Nothing new. / So why are you reaching for it again, thirty seconds later?"""
    a = seg(0)[0]
    t_new, t_why, t_again, t_30 = at("Nothing new."), seg(1)[0], at("again,"), at("thirty seconds later?")
    pose = [(0, "phone"), (t_new + 0.6, "down"), (t_again - 0.3, "phone")]
    holding = t < t_new + 1.05 or t > t_again + 0.15
    gaze = [(0, 0.8), (t_new + 0.6, 0.0), (t_again - 0.2, 0.8)]
    over = [phone_card(250, 430, t, pop(t, a + 0.1, 0.3) * (1 - ramp(t, t_new + 0.6, t_new + 0.9)), "empty", clock="9:12"),
            scaled(pill(540, 300, "30 SECONDS LATER", 52, P["accent"]), 540, 270, pop(t, t_30, 0.3))]
    body = [living(t), alex(t, [(0, "calm"), (t_new, "tired"), (t_why, "calm")], pose, look=-0.1, gaze_y=gaze),
            cushion_phone(phone_down_k(t, pose)), phone_follow(t, pose, 1.0)]
    return doc(acam("".join(body), 1.04 + 0.04 * ramp(t, a, seg(1)[1]), cx=640, cy=1000) + "".join(over))


def s_meet(t):
    """Meet Alex. He's watching TV when his hand reaches for his phone."""
    a, b = seg(2)
    t_hand = at("his hand")
    holding = t > t_hand + 0.5
    body = [living(t), alex(t, "calm", [(a, "down"), (t_hand, "phone")], look=[(a, -0.8), (t_hand + 0.6, -0.1)],
                            gaze_y=[(a, 0.0), (t_hand + 0.5, 0.8)]), cushion_phone(0.0 if holding else 1.0)]
    if holding:
        body.append(phone(AX, AY, AS, glow=ramp(t, t_hand + 0.5, t_hand + 0.9)))
    over = [scaled(pill(AX, 520, "ALEX", 60, INK), AX, 490, pop(t, a + 0.1, 0.3) * (1 - ramp(t, t_hand, t_hand + 0.3)))]
    return doc(acam("".join(body), 1.0 + 0.04 * ramp(t, a, b), cx=600, cy=1000) + "".join(over))


def s_feed(t):
    """He unlocks it. Checks his messages. Opens Instagram. Nothing interesting."""
    a, b = seg(3)
    t_msg, t_app, t_nothing = at("Checks his messages."), at("Opens"), at("Nothing interesting.")
    kind = "empty" if t < t_app else "feed"
    scroll = 260 * ramp(t, t_app, b + 0.4)
    card = phone_card(250, 450, t, pop(t, a, 0.3), kind, scroll=scroll, clock="9:13")
    dim = ramp(t, t_nothing, t_nothing + 0.4)
    over = [card, f'<rect x="50" y="190" width="400" height="520" rx="40" fill="#1d2027" opacity="{0.45 * dim:.2f}"/>',
            scaled(pill(250, 270, "MESSAGES", 40, "#4f86a8"), 250, 250, pop(t, t_msg, 0.25) * (1 - ramp(t, t_app - 0.2, t_app)))]
    return scene_alex(t, True, [(a, "calm"), (t_nothing, "tired")], "phone", look=-0.1, extra="".join(over))


def s_again(t):
    """He puts it down. A few seconds later, he does it again. And he doesn't even notice."""
    a, b = seg(4)
    t_down, t_later, t_notice = a + 0.3, at("A few seconds later,"), at("And he doesn't")
    t_reach = at("he does it again.")
    holding = t < t_down + 0.5 or t > t_reach - 0.1
    pose = [(a, "phone"), (t_down, "down"), (t_reach - 0.4, "phone")]
    body = [living(t), alex(t, [(a, "tired"), (t_notice, "calm")], pose, look=[(a, -0.2), (t_down + 0.4, -0.8), (t_notice, -0.8)],
                            gaze_y=[(a, 0.8), (t_down + 0.4, 0.0), (t_reach, 0.8), (t_notice, 0.0)]),
            cushion_phone(phone_down_k(t, pose)), phone_follow(t, pose, 0.8)]
    # his hand moves "on its own": a small dotted arc from the cushion to his hands
    k = ramp(t, t_reach - 0.6, t_reach + 0.2) * (1 - ramp(t, t_notice + 0.6, t_notice + 1.0))
    over = []
    if k > 0:
        over.append(f'<path d="M880,1180 Q900,1040 {AX + 30},{AY + 140}" stroke="#ffffff" stroke-width="8" fill="none" '
                    f'stroke-dasharray="4 18" stroke-linecap="round" opacity="{0.9 * k:.2f}"/>')
    over.append(scaled(pill(540, 300, "A FEW SECONDS LATER", 48), 540, 270, pop(t, t_later, 0.3) * (1 - ramp(t, t_notice, t_notice + 0.3))))
    return doc(acam("".join(body), 1.0 + 0.05 * ramp(t, a, b), cx=640, cy=1000) + "".join(over))


def cue_icon(kind: str, x, y, k) -> str:
    if k <= 0.01:
        return ""
    if kind == "bored":        # a slow clock
        g = (f'<circle cx="{x}" cy="{y}" r="70" fill="#f5ebdd" stroke="{INK}" stroke-width="6"/>'
             f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y - 46}" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'
             f'<line x1="{x}" y1="{y}" x2="{x + 34}" y2="{y + 10}" stroke="{P["accent"]}" stroke-width="6" stroke-linecap="round"/>')
        label = "BOREDOM"
    elif kind == "quiet":      # an empty speech bubble
        g = (f'<rect x="{x - 80}" y="{y - 56}" width="160" height="104" rx="34" fill="#f5ebdd" stroke="{INK}" stroke-width="6"/>'
             f'<path d="M{x - 30},{y + 46} L{x - 46},{y + 80} L{x},{y + 46} Z" fill="#f5ebdd" stroke="{INK}" stroke-width="6"/>'
             + "".join(f'<circle cx="{x + d * 34}" cy="{y - 4}" r="9" fill="#b7a999"/>' for d in (-1, 0, 1)))
        label = "A QUIET|SECOND"
    else:                      # the phone itself
        g = (f'<rect x="{x - 44}" y="{y - 76}" width="88" height="152" rx="16" fill="#22262e"/>'
             f'<rect x="{x - 34}" y="{y - 64}" width="68" height="124" rx="10" fill="#2f4a5a"/>')
        label = "SEEING|YOUR PHONE"
    l1, _, l2 = label.partition("|")
    lab = txt(x, y + 140, l1, 36, "#f5ebdd", 900) + (txt(x, y + 182, l2, 36, "#f5ebdd", 900) if l2 else "")
    return scaled(f'<g transform="translate({x},{y}) scale(1.35) translate({-x},{-y})">{g}</g>' + lab, x, y, k)


def s_brain(t):
    """Here's what's happening. Your brain links certain moments, like boredom, a quiet second, or just seeing your
    phone, with a quick little reward."""
    a, b = seg(5)
    t_b, t_q, t_s, t_r = at("boredom,"), at("a quiet second,"), at("just seeing"), at("a quick little reward.")
    bg = f'<rect width="{W}" height="{H}" fill="#2f3b4a"/><circle cx="540" cy="760" r="620" fill="url(#lamp)" opacity="0.18"/>'
    icons = [cue_icon("bored", 200, 520, pop(t, t_b, 0.3)), cue_icon("quiet", 540, 520, pop(t, t_q, 0.3)),
             cue_icon("phone", 880, 520, pop(t, t_s, 0.3))]
    arrows = []
    k = ramp(t, t_r - 0.3, t_r + 0.4)
    if k > 0:
        for x in (200, 540, 880):
            arrows.append(f'<path d="M{x},{730} Q{(x + 540) / 2},{820} 540,{880}" stroke="#e6b75a" stroke-width="8" '
                          f'fill="none" stroke-dasharray="{600 * k} 600" stroke-linecap="round"/>')
    rew = pop(t, t_r + 0.2, 0.35)
    spark = "".join(f'<path d="M{540 + 150 * math.cos(q)},{1040 + 150 * math.sin(q)} l0,-26 m-13,13 l26,0" stroke="#e6b75a" '
                    f'stroke-width="6" stroke-linecap="round" opacity="{0.5 + 0.5 * math.sin(t * 6 + q * 3):.2f}"/>'
                    for q in (0.3, 1.5, 2.7, 3.9, 5.1))
    reward = scaled(f'<rect x="460" y="900" width="160" height="270" rx="26" fill="#22262e"/>'
                    f'<rect x="474" y="914" width="132" height="242" rx="18" fill="#e6b75a"/>'
                    f'<circle cx="540" cy="1000" r="34" fill="#ffffff"/><rect x="500" y="1060" width="80" height="14" rx="7" fill="#ffffff"/>'
                    + spark + txt(540, 1290, "QUICK REWARD", 44, "#e6b75a", 900), 540, 1040, rew)
    head = scaled(pill(540, 300, "YOUR BRAIN", 56, "#f5ebdd", INK), 540, 270, pop(t, a + 0.2, 0.3))
    return doc(bg + head + "".join(icons) + "".join(arrows) + reward, "reflection")


def s_ad(t):
    """Alex's show goes to an ad. His hand is already moving."""
    a, b = seg(6)
    t_ad, t_hand = at("goes to an ad."), at("His hand")
    mode = "ad" if t >= t_ad + 0.3 else "show"
    holding = t > t_hand + 0.5
    body = [living(t, mode), alex(t, [(a, "calm"), (t_hand + 0.6, "tired")], [(a, "down"), (t_ad + 0.5, "phone")],
                                  look=[(a, -0.8), (t_hand + 0.6, -0.1)], gaze_y=[(a, 0.0), (t_hand + 0.6, 0.8)]),
            cushion_phone(0.0 if holding else 1.0)]
    if holding:
        body.append(phone(AX, AY, AS, glow=1.0))
    return doc(acam("".join(body), 1.08 - 0.04 * ramp(t, a, b), cx=420, cy=1000))


def s_study(t):
    """Researchers have seen how strong that pull is. In one small study, they added live updates about friends to
    people's phones. Those people started checking more than twice as often."""
    a, b = seg(7)
    t_add, t_check = at("they added live updates"), at("Those people started")
    bg = f'<rect width="{W}" height="{H}" fill="#f5ebdd"/>'
    out = [bg, scaled(pill(540, 230, "ONE SMALL STUDY", 50, INK), 540, 200, pop(t, a + 0.2, 0.3))]
    # a phone with little friend bubbles (live updates)
    k = pop(t, t_add, 0.35)
    friends = "".join(f'<circle cx="{540 + dx}" cy="{560 + dy}" r="34" fill="{c}" stroke="#ffffff" stroke-width="6"/>'
                      for dx, dy, c in ((-150, -60, "#c96f65"), (150, -30, "#8ba987"), (-120, 120, "#83b5d2"), (140, 140, "#8271b5")))
    out.append(scaled(f'<rect x="460" y="420" width="160" height="290" rx="26" fill="#22262e"/>'
                      f'<rect x="474" y="434" width="132" height="262" rx="18" fill="#2f4a5a"/>' + friends
                      + txt(540, 790, "LIVE UPDATES ABOUT FRIENDS", 36, INK, 900), 540, 560, k))
    # bars: checks per day, before vs with updates (5.4 -> 12.1)
    g = ramp(t, t_check, t_check + 1.4)
    base = 1260
    h1, h2 = 5.4 * 28, 5.4 * 28 + (12.1 - 5.4) * 28 * ease(g)
    bars = (f'<rect x="250" y="{base - h1}" width="200" height="{h1}" rx="14" fill="#b7a999"/>'
            f'<rect x="630" y="{base - h2}" width="200" height="{h2}" rx="14" fill="{P["accent"]}"/>'
            f'<rect x="200" y="{base}" width="680" height="8" rx="4" fill="{INK}"/>'
            + txt(350, base + 64, "BEFORE", 38, INK, 900) + txt(730, base + 64, "WITH UPDATES", 38, INK, 900)
            + txt(540, 860, "phone checks per day", 38, "#8a7f76", 800))
    out.append(scaled(bars, 540, 1050, pop(t, t_check - 0.4, 0.35)))
    out.append(scaled(anton(950, 1020, "2X+", 110, P["accent"], "#ffffff", 12), 950, 980, pop(t, t_check + 1.4, 0.3)))
    return doc("".join(out))


def s_habit(t):
    """Over time, reaching for your phone stops being a decision. It becomes a habit."""
    a, b = seg(8)
    t_habit = at("It becomes a habit.")
    # Alex reaches, puts down, reaches: on a loop, faster and faster
    cyc = 1.6 - 0.6 * ramp(t, a, b)
    ph = ((t - a) / cyc) % 1.0
    pose = "phone" if ph < 0.55 else "down"
    body = [living(t), alex(t, [(a, "calm"), (t_habit, "tired")], pose, look=-0.2, gaze_y=0.8 if ph < 0.55 else 0.0),
            cushion_phone(0.0 if ph < 0.55 else 1.0)]
    if ph < 0.55:
        body.append(phone(AX, AY, AS, glow=0.9))
    k = pop(t, a + 0.3, 0.4)
    rot = (t - a) * 140
    loop = scaled(f'<g transform="rotate({rot:.1f} {AX} 820)"><circle cx="{AX}" cy="820" r="300" fill="none" stroke="#e6b75a" '
                  f'stroke-width="10" stroke-dasharray="380 90" stroke-linecap="round" opacity="0.9"/>'
                  f'<path d="M{AX + 300},790 l-26,44 l52,0 Z" fill="#e6b75a"/></g>', AX, 820, k)
    over = [loop, scaled(anton(540, 330, "HABIT.", 140, "#ffffff"), 540, 290, pop(t, t_habit + 0.2, 0.3))]
    return doc(acam("".join(body), 1.02, cx=640, cy=1000) + "".join(over), "reflection")


def s_pause(t):
    """So next time you unlock your phone without thinking, pause for a second."""
    a, b = seg(9)
    t_pause = at("pause for a second.")
    frozen = t >= t_pause
    # his hand reaches for the phone on the cushion and stops in mid-air at "pause"
    body = [living(t), alex(t, [(a, "calm"), (t_pause + 0.3, "thinking")], [(a, "down"), (t_pause - 0.7, "reach_r")],
                            look=0.3, gaze_y=0.5, rest="down"), cushion_phone(1.0)]
    over = [scaled(pill(540, 330, "PAUSE.", 64, P["accent"]), 540, 300, pop(t, t_pause, 0.3))]
    if frozen:
        over.append(f'<rect width="{W}" height="{H}" fill="#ffffff" opacity="{0.12 * (1 - ramp(t, t_pause, t_pause + 0.4)):.2f}"/>')
    return doc(acam("".join(body), 1.0 + 0.06 * ramp(t, a, b), cx=700, cy=1000) + "".join(over))


def s_quiet(t):
    """You might not be looking for anything. You might just be running from a quiet moment."""
    a, b = seg(10)
    t_run = at("You might just be running")
    k = ramp(t, a, b)
    body = [living(t, night=0.7), alex(t, [(a, "thinking"), (t_run + 0.6, "calm"), (b - 0.4, "happy")], "down",
                                     look=[(a, -0.2), (t_run, 0.4), (b - 0.6, -0.1)], gaze_y=[(a, 0.0), (t_run, -0.3), (b - 0.4, 0.0)]),
            cushion_phone(1.0)]
    over = [f'<rect width="{W}" height="{H}" fill="#ffc27a" opacity="{0.10 * k:.2f}"/>']
    return doc(acam("".join(body), 1.06 - 0.05 * k, cx=640, cy=1000) + "".join(over), "happiness")


def s_end(t):
    """If you reached for your phone even once during this video, this channel is for you. Follow."""
    a = seg(11)[0]
    t_follow = at("Follow.")
    body = [living(t, night=0.7), rig(ALEX, AX, AY, AS, t, expr=[(a, "calm"), (a + 0.8, "happy")], words=WORDS, seed="alex", light=1,
                                      sit=True, pose=[(a, "down"), (t_follow - 0.6, "wave")], look=[(a, -0.2), (a + 0.5, 0.0)],
                                      gaze_y=0.0), cushion_phone(1.0)]
    over = [scaled(pill(540, 330, "EVEN ONCE?", 60, P["accent"]), 540, 300, pop(t, a + 0.6, 0.3))]
    return doc(acam("".join(body), 1.0 + 0.08 * ramp(t, a, END), cx=640, cy=1000) + "".join(over), "happiness")


# name -> (frame fn, first segment)
SCENES = {"hook": (s_hook, 0), "meet": (s_meet, 2), "feed": (s_feed, 3), "again": (s_again, 4), "brain": (s_brain, 5),
          "ad": (s_ad, 6), "study": (s_study, 7), "habit": (s_habit, 8), "pause": (s_pause, 9), "quiet": (s_quiet, 10),
          "end": (s_end, 11)}
ORDER = list(SCENES)


def window_of(name: str) -> tuple[float, float]:
    i = ORDER.index(name)
    a = 0.0 if i == 0 else SEGS[SCENES[name][1]]["start"] - 0.3
    b = END if i == len(ORDER) - 1 else SEGS[SCENES[ORDER[i + 1]][1]]["start"] - 0.3
    return max(0.0, a - 0.5), b + 0.8


def _render(name: str) -> str:
    a, b = window_of(name)
    render_animation(SCENES[name][0], a, b, DST / f"{name}.png")
    return name


def build(names=None, workers=3) -> None:
    DST.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(workers) as ex:
        for n in ex.map(_render, names or ORDER):
            print("rendered", n, flush=True)


def stills(names=None) -> Path:
    from PIL import Image

    from modules.illustration_kit import render_svg
    names = names or ORDER
    tmp = PRJ / "visuals" / "_stills_v3"
    tmp.mkdir(parents=True, exist_ok=True)
    ims = []
    for n in names:
        a, b = window_of(n)
        for f in (0.3, 0.8):
            tt = a + 0.5 + (b - a - 1.3) * f
            render_svg(SCENES[n][0](tt), tmp / f"{n}_{f}.png", W, H)
            ims.append(Image.open(tmp / f"{n}_{f}.png").convert("RGB").resize((216, 384)))
    cols = 11
    sheet = Image.new("RGB", (cols * 222, ((len(ims) + cols - 1) // cols) * 392), "white")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * 222, (i // cols) * 392))
    out = tmp / "sheet.png"
    sheet.save(out)
    return out


def directives() -> Path:
    """script_v004 = script_v003 text unchanged + one image directive per scene (at its first paragraph)."""
    from modules.common import atomic_write_text
    src = (PRJ / "scripts" / "script_v003.md").read_text()
    _, head, body = src.split("---\n", 2)
    paras = body.split("\n\n")
    first = {SCENES[n][1]: n for n in ORDER}
    out, idx = [], 0
    for p in paras:
        lines = p.split("\n")
        textual = [l for l in lines if l.strip() and not l.startswith(("## ", "<!--"))]
        if textual and idx in first:
            k = next(i for i, l in enumerate(lines) if l.strip() and not l.startswith("## "))
            lines.insert(k, f"<!-- image: illustrations_v3/{first[idx]}.png -->")
        if textual:
            idx += 1
        out.append("\n".join(lines))
    dst = PRJ / "scripts" / "script_v004.md"
    atomic_write_text(dst, "---\n" + head + "---\n" + "\n\n".join(out))
    return dst


if __name__ == "__main__":
    cmd = sys.argv[1:2]
    if cmd == ["stills"]:
        print(stills(sys.argv[2:] or None))
    elif cmd == ["directives"]:
        print(directives())
    else:
        build(sys.argv[1:] or None)
