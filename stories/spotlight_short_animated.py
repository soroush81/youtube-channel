"""Animated Short (9:16) cut from video 6 'Why You Think Everyone Saw Your Mistake (Spotlight Effect)'.
Reuses the approved narration at the video's approved tempo x1.2 (no new TTS, zero cost).

Not a slideshow: every frame is drawn from the time t (modules/motion_short.py), with the characters and helpers of the
animated long video (stories/spotlight_effect_animated.py) re-composed for the vertical frame.
Structure: HOOK (the stain, the spotlight switches on) -> CURIOSITY (did they notice? "What stain?", Dev's haircut)
-> REVELATION (Gilovich, Medvec & Savitsky 2000: guessed 46%, really 23%) -> PAYOFF (everyone carries their own spotlight).

Run:
  python stories/spotlight_short_animated.py audio      -> project + excerpt narration (data/projects/short-spotlight-animated)
  python stories/spotlight_short_animated.py sheet      -> contact sheet visuals/contact_sheet.png
  python stories/spotlight_short_animated.py render     -> exports/short-spotlight-animated_final_9x16.mp4 (+ 720p preview)
  python stories/spotlight_short_animated.py finalize   -> subtitles, metadata, assets, final QC
"""
from __future__ import annotations

import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules import motion_short as M  # noqa: E402
from stories import spotlight_effect_animated as SE  # noqa: E402  (sets 16:9 on import)

M.set_canvas("9:16")
SE.W, SE.H = M.W, M.H   # the long video's helpers (room, dim, table_front...) now draw for the vertical frame
W, H = M.W, M.H

from modules.common import atomic_write_text, read_json  # noqa: E402
from modules.motion_short import (ACCENT, GOLD, INK, Word, backdrop, backlight, blink, camera, caption_groups,  # noqa: E402
                                  captions, clamp, doc, e_back, e_in, e_io, e_out, g, grade, kinetic, lerp, master,
                                  mix, music_bed, particles, prog, pulse, read_wav, render_scenes, scene_key, still,
                                  txt, write_wav)
from modules.short_excerpt import build_excerpt_audio, new_short_project  # noqa: E402
from stories.spotlight_effect_animated import (BOSS, DEV, MAYA, OBS, PRIYA, STAIN, STUDENT, bars, eye, hand_pos,  # noqa: E402
                                               icon_scissors, laptop, mug, person, plant, say, scribble, shirt_print,
                                               spot, steam, talk, walk_bob, wall_clock, window)

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "projects" / "spotlight-effect"
VID = "short-spotlight-animated"
DST = ROOT / "data" / "projects" / VID
TITLE = "She Was Sure Everyone Saw the Stain"
SRC_NOTE = "Gilovich, Medvec & Savitsky (2000), Study 1"

# (source paragraph, first word, end word (exclusive) or None, section)
CLIPS = [(0, 0, None, "HOOK"), (1, 0, None, "HOOK"),
         (2, 0, 16, "CURIOSITY"), (16, 0, None, "CURIOSITY"), (17, 0, None, "CURIOSITY"), (18, 0, 29, "CURIOSITY"),
         (19, 0, None, "REVELATION"), (11, 0, 33, "REVELATION [S1]"), (14, 0, None, "REVELATION [S1]"),
         (25, 0, None, "PAYOFF")]
GAP, END_PAD = 0.28, 1.2

SCRIPT = """---
title: "{title}"
format: short
video_id: short-spotlight-animated
source: "Excerpt of the approved script of 'Why You Think Everyone Saw Your Mistake (Spotlight Effect)' (script_v003). Narration reused at the approved x1.2 tempo, no new audio. Animated motion-graphics Short (stories/spotlight_short_animated.py)."
---

## HOOK
{p0}

{p1}

## CURIOSITY
{p2}

{p3}

{p4}

{p5}

## REVELATION
{p6}

{p7} [S1]

{p8} [S1]

## PAYOFF
{p9}
"""

KEYWORDS = {"stain", "spotlight", "notice?", "notice", "noticed", "half", "quarter", "twice", "inside", "own",
            "haircut", "everyone", "mistake", "professional", "embarrassed", "stain?", "truth", "singer", "test"}


# ======================================================================== timeline from the excerpt narration
class TL:
    def __init__(self) -> None:
        m = read_json(DST / "audio" / "manifest.json")
        self.duration = m["duration"]
        self.segs = m["segments"]
        self.words = [Word(w["text"], w["start"], w["end"]) for w in m["words"]]
        self.by_seg = [[Word(w["text"], w["start"], w["end"]) for w in m["words"] if w["paragraph"] == i]
                       for i in range(len(self.segs))]
        self.groups = caption_groups(self.words)

    def w(self, seg: int, i: int) -> float:
        return self.by_seg[seg][min(i, len(self.by_seg[seg]) - 1)].start

    def we(self, seg: int, i: int) -> float:
        return self.by_seg[seg][min(i, len(self.by_seg[seg]) - 1)].end

    def s(self, seg: int) -> float:
        return self.segs[seg]["start"]

    def e(self, seg: int) -> float:
        return self.segs[seg]["end"]


_T: TL | None = None


def tl() -> TL:
    global _T
    if _T is None:
        _T = TL()
    return _T


HUD: list[str] = []


def hud(svg: str) -> str:
    """On-screen titles drawn outside the camera (zooms never crop them)."""
    HUD.append(svg)
    return ""


def two_lines(t: float, a: float, y: float, l1: str, l2: str, size: float, col: str = "#fff", col2: str | None = None,
              out_t: float | None = None) -> None:
    hud(kinetic(t, a, W / 2, y, l1, size, col, out_t=out_t))
    hud(kinetic(t, a + 0.12, W / 2, y + size * 1.05, l2, size, col2 or col, out_t=out_t))


# ======================================================================== vertical sets
def office(t: float, mood: str = "golden", clock: float | None = None) -> str:
    """Office wall for the vertical frame: window, frames, plant, a door with a sign, floor."""
    out = [backdrop(mood, t, w=W, h=H), f'<rect y="1180" width="{W}" height="{H - 1180}" fill="{M.MOODS[mood]["shadow"]}" opacity="0.25"/>',
           f'<rect y="1174" width="{W}" height="10" fill="#ffffff" opacity="0.35"/>', window(690, 300, 320, 300, t)]
    for k, (fx, fc) in enumerate(((80, "#ffb48a"), (250, "#9be3c8"))):
        out.append(f'<rect x="{fx}" y="330" width="130" height="100" rx="8" fill="#fff6ea"/><rect x="{fx + 13}" y="343" width="104" height="74" rx="4" fill="{fc}"/>')
    out.append(plant(940, 1120, 0.8, t))
    if clock is not None:
        out.append(wall_clock(500, 380, 58, clock))
    return "".join(out)


def coffee_wall(t: float, mood: str = "sunrise") -> str:
    """Coffee corner: window, machine with a steaming mug, counter at the bottom."""
    out = [backdrop(mood, t, w=W, h=H), f'<rect y="1180" width="{W}" height="{H - 1180}" fill="{M.MOODS[mood]["shadow"]}" opacity="0.25"/>',
           window(70, 280, 360, 300, t),
           '<rect x="760" y="560" width="230" height="340" rx="22" fill="#3b3f4c"/><rect x="786" y="586" width="178" height="80" rx="12" fill="#5d6272"/>'
           f'<circle cx="840" cy="626" r="16" fill="{ACCENT}"/><circle cx="900" cy="626" r="16" fill="#7fd1ae"/>'
           '<rect x="840" y="720" width="70" height="26" fill="#2a2d36"/>' + mug(875, 850, 0.8) + steam(t, 875, 806, 0.8)]
    return "".join(out)


def counter(y: float = 1240) -> str:
    return (f'<rect x="-40" y="{y}" width="{W + 80}" height="36" rx="12" fill="#d19a6c"/>'
            f'<rect x="-40" y="{y + 32}" width="{W + 80}" height="{H - y}" fill="#b77b52"/>'
            f'<rect x="-40" y="{y + 32}" width="{W + 80}" height="14" fill="#000" opacity="0.12"/>')


def dimv(k: float, col: str = "#0b0e1f") -> str:
    return f'<rect width="{W}" height="{H}" fill="{col}" opacity="{0.62 * k:.2f}"/>' if k > 0 else ""


# ======================================================================== scenes
def s0_spill(t: float) -> str:
    """HOOK: 30 seconds before the talk, the coffee goes down her shirt (visible from frame 1: mug, timer, tension)."""
    T = tl()
    ts = T.w(0, 8)  # "spills"
    k_sp = prog(t, ts, ts + 0.5)
    x, y, s = 540, 820, 1.6
    rot = -95 * e_out(k_sp) + 6 * math.sin(t * 2.4)
    ra1, ra2 = lerp(10, 40, e_out(k_sp)), lerp(-150, -60, e_out(k_sp))
    hx, hy = hand_pos(x + 90 * s, y + 52 * s, ra1, ra2, s)
    shock = e_out(prog(t, ts + 0.1, ts + 0.4))
    out = [office(t, "golden", clock=9.98), backlight(x, y, s, "golden"),
           person(MAYA, x, y, s, t, 1, arms=(10, 2, ra1, ra2), stain_k=prog(t, ts + 0.15, ts + 0.7),
                  smile=lerp(0.25, -0.5, shock), mouth_open=0.55 * shock, worry=0.3 + 0.7 * shock,
                  gaze=(0, lerp(0, 1, shock)), nod=6 * shock),
           mug(hx, hy - 20 * s, s * 0.9, rot)]
    if 0 < k_sp < 1.4:  # coffee arc
        for k in range(10):
            f = clamp((t - ts) * 2.2 - k * 0.06)
            if 0 < f < 1:
                px = lerp(hx - 10, x - 18 * s, f) + math.sin(k) * 10
                py = lerp(hy - 50, y + 150 * s, f) - math.sin(math.pi * f) * 40
                out.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{14 - k * 0.6:.1f}" fill="{STAIN}"/>')
    ring = pulse(t, T.w(0, 16), 0.9)
    if ring > 0:
        out.append(f'<circle cx="{x - 18 * s}" cy="{y + 150 * s + 20}" r="{100 + 40 * ring:.0f}" fill="none" stroke="{ACCENT}" stroke-width="12" opacity="{ring:.2f}"/>')
    body = camera("".join(out), t, zoom=1.0 + 0.1 * e_io(prog(t, 0, ts)) + 0.2 * e_out(k_sp), cx=x, cy=y + 120,
                  shake=8 * pulse(t, ts + 0.1, 0.5))
    sec = max(0, 30 - int(t * 1.6))   # 30-second countdown, from the first frame
    hud(g(f'<rect x="390" y="250" width="300" height="120" rx="30" fill="{INK}" opacity="0.88"/>'
          + txt(540, 338, f"0:{sec:02d}", 84, GOLD, font="Anton", weight=400), opacity=1 - prog(t, ts + 0.6, ts + 0.9)))
    two_lines(t, ts + 0.7, 250, "A BROWN STAIN.", "RIGHT IN THE MIDDLE.", 76, "#fff", GOLD)
    return body


def s1_spot(t: float) -> str:
    """HOOK: she walks in anyway; a spotlight snaps on and stays on her."""
    T = tl()
    a = T.s(1)
    x = lerp(-250, 540, e_io(prog(t, a - 0.1, T.we(1, 3) + 0.3)))
    walking = t < T.we(1, 3) + 0.3
    s = 1.45
    y = 760 + walk_bob(t, walking)
    k_on = e_out(prog(t, T.w(1, 11), T.w(1, 11) + 0.35))
    glow = pulse(t, T.w(1, 13), 0.9)
    out = [office(t, "day", clock=10.0), dimv(k_on),
           SE.lamp(x, 0, k_on, swing=6 * math.sin(t * 1.6) * (1 - k_on)),
           spot(t, x, 30, 1330, 130, 720, k_on, "sv1"),
           person(MAYA, x, y, s, t, 2, arms=(8 + 10 * math.sin(t * 7.5) * walking, 4, 8 - 10 * math.sin(t * 7.5) * walking, 4),
                  stain_k=1, worry=0.6 + 0.4 * k_on, smile=-0.3, gaze=(0.6 if walking else 0, 0.6 * k_on))]
    if glow > 0:
        out.append(f'<circle cx="{x - 18 * s}" cy="{y + 150 * s}" r="{90 + 60 * glow:.0f}" fill="url(#glow)" opacity="{glow:.2f}"/>')
    for i in range(4):  # watching eyes appear in the dark
        ek = e_back(prog(t, T.w(1, 15) + i * 0.15, T.w(1, 15) + i * 0.15 + 0.3))
        if ek > 0:
            ex, ey = [(150, 520), (930, 470), (130, 1060), (950, 1000)][i]
            out.append(eye(ex, ey, 0.9 * ek, 1 - blink(t, i * 1.3), ((x - ex) / 500, 0.3)))
    tm = prog(t, T.w(1, 7), T.w(1, 9) + 0.5)
    if tm > 0 and k_on < 1:
        hud(kinetic(t, T.w(1, 7), W / 2, 330, "10 MINUTES", 90, GOLD, out_t=T.w(1, 11)))
    two_lines(t, T.w(1, 15), 300, "THE ONLY THING", "ANYONE CAN SEE", 84, "#fff", GOLD)
    return camera("".join(out), t, zoom=1.0 + 0.12 * k_on, cx=x, cy=900)


def s2_question(t: float) -> str:
    """CURIOSITY: did they notice? Eyes everywhere, then the question the Short answers."""
    T = tl()
    out = [backdrop("plum", t, w=W, h=H), particles(t, 30, 3, (0, 0, W, H), col="#ffb36b", rmax=4, speed=10, opacity=0.4)]
    k_eyes = prog(t, T.s(2) - 0.1, T.w(2, 3))
    for i in range(6):
        ki = e_back(clamp(k_eyes * 6 - i))
        if ki <= 0:
            continue
        ex, ey = 240 + (i % 3) * 300, 560 + (i // 3) * 200
        out.append(eye(ex, ey, 1.25 * ki, 1 - blink(t, i * 1.7), (math.sin(t * 1.5 + i), 0.3 * math.cos(t + i))))
    out.append(g(backlight(540, 1020, 1.1, "plum") + person(MAYA, 540, 1020, 1.1, t, 3, stain_k=1, worry=1, smile=-0.4, gaze=(0, -0.6))
                 + scribble(760, 900, 80, t), opacity=e_out(prog(t, T.w(2, 7), T.w(2, 9)))))
    hud(kinetic(t, T.w(2, 1), W / 2, 330, "DID THEY NOTICE?", 104, "#fff"))
    two_lines(t, T.w(2, 11), 1500 - 300, "HOW MANY", "ACTUALLY DID?", 80, GOLD)
    return camera("".join(out), t, zoom=1.04, cx=540, cy=900, shake=2)


def two_shot(t: float, maya: dict, dev: dict, mood: str = "sunrise", extra: str = "") -> str:
    s = 1.3
    return (coffee_wall(t, mood) + backlight(280, 960, s, mood) + backlight(800, 960, s, mood)
            + person(MAYA, 280, 960, s, t, 40, **maya) + mug(280, 960 + 118 * s, 0.85 * s)
            + person(DEV, 800, 960, s, t, 41, **dev) + counter(1300) + extra)


def s3_sorry(t: float) -> str:
    """CURIOSITY: the next morning she just says it."""
    T = tl()
    a, b = T.w(3, 6), T.we(3, 13)
    cringe = prog(t, T.w(3, 12), T.w(3, 12) + 0.4)
    bub = ""
    for i, (l, wi) in enumerate([("Sorry about yesterday.", 6), ("The coffee stain.", 9), ("Very professional.", 12)]):
        bub += say(400, 470 + i * 105, l, prog(t, T.w(3, wi), T.w(3, wi) + 0.3), 46, (300, 760) if i == 2 else None)
    body = two_shot(t, dict(arms=(10, -120, 10, -120), smile=lerp(0.2, 0.6, cringe), worry=0.6, blush=0.4 + 0.5 * cringe,
                            mouth_open=talk(t, a, b), gaze=(0.6, 0.3 * cringe)),
                    dict(smile=0.5, gaze=(-1, 0), arms=(8, 4, 30, -110)), extra=bub)
    hud(kinetic(t, T.s(3), W / 2, 330, "THE NEXT MORNING", 84, "#fff", out_t=T.w(3, 5)))
    return camera(body, t, zoom=1.06, cx=lerp(500, 540, prog(t, T.s(3), T.e(3))), cy=900)


def s4_what(t: float) -> str:
    """CURIOSITY: "What stain?" (camera snaps to Dev)."""
    T = tl()
    a = T.w(4, 5)
    hit = e_out(prog(t, a, a + 0.3))
    body = two_shot(t, dict(arms=(10, -120, 10, -120), smile=0.3, worry=0.5, mouth_open=0.45 * prog(t, a + 0.5, a + 0.8), gaze=(0.6, 0)),
                    dict(smile=-0.1, worry=0.8, tilt=-10 * e_out(prog(t, T.w(4, 4), T.w(4, 4) + 0.4)), mouth_open=talk(t, a, T.we(4, 6), 2),
                         gaze=(-0.8, 0), arms=(8, 4, 30, -110)),
                    extra=say(760, 560, '"What stain?"', hit, 64, (790, 740))
                    + "".join(kinetic(t, a + 0.15 * i, 960 - 60 * i, 470 - 50 * i, "?", 100, GOLD) for i in range(2)))
    return camera(body, t, zoom=1.0 + 0.35 * hit, cx=lerp(540, 740, hit), cy=lerp(960, 820, hit), shake=6 * pulse(t, a, 0.4))


def s5_haircut(t: float) -> str:
    """CURIOSITY: Dev laughs; his haircut; a flashback inset: Dev under his own spotlight yesterday."""
    T = tl()
    laugh = 1 - prog(t, T.w(5, 7), T.w(5, 8))
    touch = e_io(prog(t, T.w(5, 10) - 0.3, T.w(5, 10) + 0.2)) * (1 - prog(t, T.w(5, 18), T.w(5, 19)))
    s = 1.25
    body = [coffee_wall(t, "golden"), backlight(280, 1030, s, "golden"), backlight(800, 1030, s, "golden"),
            person(MAYA, 280, 1030, s, t, 40, arms=(10, -120, 10, -120), smile=0.6, gaze=(0.8, 0)), mug(280, 1030 + 118 * s, 0.85 * s),
            person(DEV, 800, 1030, s, t, 41, smile=0.9, happy_eyes=laugh, mouth_open=0.5 * laugh * abs(math.sin(t * 9)),
                   blush=0.4 + 0.4 * laugh, arms=(8, 4, lerp(8, 150, touch), lerp(4, -150, touch)), tilt=4 * laugh * math.sin(t * 8),
                   gaze=(-0.6, 0)), counter(1360)]
    sk = pulse(t, T.w(5, 10), 1.4)
    if sk > 0:
        body.append(g(icon_scissors(960, 820, 1.6), opacity=sk))
    ik = prog(t, T.w(5, 18) - 0.3, T.w(5, 18) + 0.2)
    if ik > 0:  # flashback: Dev in yesterday's meeting, sure everyone was staring at his hair
        inset = ['<rect x="0" y="0" width="760" height="520" rx="30" fill="#1d1840"/>',
                 spot(t, 380, 0, 510, 80, 420, 1.0, "sv5"),
                 person(DEV, 380, 240, 0.8, t, 42, worry=0.9, smile=-0.2, gaze=(0, -0.4), arms=(10, 30, 10, 30)),
                 '<rect x="0" y="440" width="760" height="80" fill="#8a5d3f"/>', icon_scissors(600, 120, 1.2)]
        for i in range(4):
            ex = [80, 180, 580, 680][i]
            inset.append(eye(ex, [320, 130, 270, 380][i], 0.5, 1 - blink(t, i), ((380 - ex) / 300, 0)))
        inset.append('<rect x="0" y="0" width="760" height="520" rx="30" fill="none" stroke="#ffffff" stroke-width="12"/>')
        inset.append(txt(380, 585, "Yesterday, Dev's view", 40, "#fff", stroke=INK, sw=9))
        body.append(g("".join(inset), f"translate(540 470) scale({e_back(ik):.3f}) translate(-380 -260)"))
    else:
        two_lines(t, T.w(5, 10), 330, "A HAIRCUT.", "WAY TOO SHORT.", 90, "#fff", GOLD)
    return camera("".join(body), t, zoom=1.03, cx=540, cy=960)


def s6_never(t: float) -> str:
    """REVELATION (story): Maya hadn't noticed his haircut at all."""
    T = tl()
    k = prog(t, T.w(6, 3), T.w(6, 3) + 0.6)
    s = 1.6
    body = (coffee_wall(t, "golden") + backlight(540, 760, s, "golden")
            + person(MAYA, 540, 760, s, t, 40, arms=(10, -120, 10, -120), smile=lerp(0.2, 0.9, k), happy_eyes=k, worry=0.3 * (1 - k),
                     gaze=(0.8, -0.2), tilt=6 * k) + mug(540, 760 + 118 * s, 1.35) + counter(1330)
            + say(700, 470, "...his haircut?", prog(t, T.w(6, 4), T.w(6, 4) + 0.3), 56, (600, 610), think=True))
    two_lines(t, T.w(6, 1), 280, "SHE HADN'T", "NOTICED AT ALL", 90, GOLD, "#fff")
    return camera(body, t, zoom=1.08, cx=540, cy=900)


def s7_study(t: float) -> str:
    """REVELATION: the 2000 study; the embarrassing T-shirt lands on a student."""
    T = tl()
    st_b = T.w(7, 17) - 0.2
    out = [backdrop("day" if t >= st_b else "paper", t, w=W, h=H)]
    if t < st_b:  # the paper card
        k = e_back(prog(t, T.s(7) - 0.1, T.s(7) + 0.5))
        inner = ['<rect x="90" y="520" width="900" height="700" rx="30" fill="#fffaf0" filter="url(#softshadow)"/>',
                 txt(540, 720, "2000", 170, ACCENT, font="Anton", weight=400),
                 txt(540, 850, "Thomas Gilovich", 56, INK), txt(540, 930, "Victoria Medvec", 56, INK), txt(540, 1010, "Kenneth Savitsky", 56, INK),
                 txt(540, 1120, "Journal of Personality and", 34, "#7a6f66", weight=800),
                 txt(540, 1165, "Social Psychology", 34, "#7a6f66", weight=800)]
        for i, wi in enumerate((3, 5, 8)):
            hk = pulse(t, T.w(7, wi), 0.6)
            if hk > 0:
                inner.append(f'<rect x="250" y="{800 + i * 80}" width="580" height="66" rx="12" fill="{GOLD}" opacity="{0.35 * hk:.2f}"/>')
        out.append(g("".join(inner), f"translate(0 {(1 - k) * 160:.0f})", opacity=min(1, k * 2)))
        hud(kinetic(t, T.w(7, 10), W / 2, 380, "PUT TO THE TEST", 92, "#fff"))
    else:
        lk = e_out(prog(t, T.w(7, 24), T.w(7, 25) + 0.4))
        emb = prog(t, T.w(7, 30), T.w(7, 32) + 0.4)
        out.append(backlight(540, 760, 1.6, "day"))
        out.append(person(STUDENT, 540, 760, 1.6, t, 16, print_="singer" if lk > 0.95 else "", smile=lerp(0.3, -0.4, emb), worry=emb,
                          blush=0.35 + 0.5 * emb, gaze=(0, 0.6 * emb)))
        if lk < 1:  # flying shirt
            fy = lerp(-300, 1000, lk)
            out.append(g(f'<path d="M-150,0 L-60,-40 Q0,-10 60,-40 L150,0 L210,90 L150,130 L140,330 L-140,330 L-150,130 L-210,90 Z" fill="#ffffff" stroke="{INK}" stroke-width="5"/>'
                         + shirt_print(0, 150, 1.6, "singer"), f"translate(540 {fy:.0f}) rotate({(1 - lk) * 25:.1f})"))
        two_lines(t, T.w(7, 27), 300, "A BIG PICTURE", "OF A SINGER", 90, "#fff", GOLD)
    return camera("".join(out), t, zoom=1.03, cx=540 + 15 * math.sin(t * 0.35), cy=960)


def s8_result(t: float) -> str:
    """REVELATION: guessed about half (46%), really about a quarter (23%): twice as high."""
    T = tl()
    out = [backdrop("paper", t, w=W, h=H)]
    out.append(bars(t, 170, 1180, [("They guessed", 46, ACCENT, T.w(8, 2)), ("Really noticed", 23, "#2ba59a", T.w(8, 7))],
                    hmax=640, bw=300, gap=140, note=SRC_NOTE))
    tk = prog(t, T.w(8, 14), T.w(8, 14) + 0.35)
    if tk > 0:
        out.append(f'<path d="M330,580 Q700,430 780,820" stroke="{INK}" stroke-width="9" fill="none" stroke-dasharray="16 12" opacity="{tk:.2f}"/>')
    hud(kinetic(t, T.s(8), W / 2, 300, "THE T-SHIRT STUDY", 80, INK, stroke="#fff", out_t=T.w(8, 14) - 0.1))
    hud(kinetic(t, T.w(8, 14), W / 2, 330, "TWICE AS HIGH", 110, ACCENT, stroke="#fff"))
    return camera("".join(out), t, zoom=1.02 + 0.04 * e_io(prog(t, T.s(8), T.e(8))), cx=540, cy=960)


def s9_inside(t: float) -> str:
    """PAYOFF: the spotlight isn't where she thought: it's inside, and everyone carries their own."""
    T = tl()
    off = e_io(prog(t, T.w(9, 7), T.w(9, 10)))
    inner = e_out(prog(t, T.w(9, 14), T.w(9, 16) + 0.4))
    pull = e_io(prog(t, T.w(9, 17), T.e(9) + 0.3))
    out = [backdrop("dusk", t, w=W, h=H), dimv(0.5)]
    out.append(spot(t, 540, 0, 1150, 120, 620, 1 - off, "sv9"))
    for i, (p, x, y) in enumerate([(PRIYA, 190, 520), (DEV, 890, 520), (BOSS, 190, 1120), (OBS[0], 890, 1120)]):
        if pull > 0:
            out.append(g(f'<circle cx="{x}" cy="{y + 120}" r="{95 + 10 * math.sin(t * 2 + i)}" fill="url(#glow)" opacity="0.9"/>'
                         + person(p, x, y, 0.6, t, 90 + i, smile=0.2, worry=0.5, arms=(10, 30, 10, 30)), opacity=pull))
    out.append(f'<circle cx="540" cy="{900}" r="{200 * inner + 10 * math.sin(t * 2):.0f}" fill="url(#glow)" opacity="{inner:.2f}"/>')
    out.append(person(MAYA, 540, lerp(820, 760, pull), lerp(1.4, 1.0, pull), t, 91, stain_k=1, worry=lerp(0.9, 0.4, inner), smile=lerp(-0.3, 0.3, inner),
                      gaze=(0, 0.5 * inner)))
    two_lines(t, T.w(9, 13), 250, "IT'S ON", "THE INSIDE", 96, GOLD, "#fff", out_t=T.w(9, 17))
    two_lines(t, T.w(9, 17), 250, "EVERYONE CARRIES", "THEIR OWN", 84, "#fff", GOLD)
    return camera("".join(out), t, zoom=1.0, cx=540, cy=960)


# ======================================================================== composition
SCENES = [  # (scene, caption y, transition in, warmth, light leak)
    (s0_spill, 1440, "cut", 0.4, 0.3),
    (s1_spot, 1440, "whip", -0.3, 0.0),
    (s2_question, 1440, "flash", -0.2, 0.0),
    (s3_sorry, 1440, "zoom", 0.5, 0.4),
    (s4_what, 1440, "cut", 0.5, 0.3),
    (s5_haircut, 1440, "cut", 0.5, 0.3),
    (s6_never, 1440, "whip", 0.6, 0.5),
    (s7_study, 1440, "flash", 0.2, 0.0),
    (s8_result, 1440, "whip", 0.1, 0.0),
    (s9_inside, 1440, "zoom", 0.5, 0.4),
]
TRANS = {"cut": 0.0, "flash": 0.22, "whip": 0.28, "zoom": 0.3, "fade": 0.4}


def starts() -> list[float]:
    T = tl()
    return [0.0] + [T.s(i) - 0.15 for i in range(1, len(SCENES))]


def run_scene(fn, t: float) -> str:
    HUD.clear()
    body = fn(t)
    return body + "".join(HUD)


def frame(t: float) -> str:
    T = tl()
    st = starts()
    i = max(k for k, s in enumerate(st) if s <= t)
    fn, cap_y, trans, warm, leak = SCENES[i]
    body = run_scene(fn, t)
    d = TRANS[trans]
    if i > 0 and d and t < st[i] + d:
        k = (t - st[i]) / d
        prev = run_scene(SCENES[i - 1][0], t)
        e = e_io(k)
        if trans == "whip":
            body = (g(prev, f"translate({-W * e:.0f} 0)", extra=' filter="url(#whipblur)"')
                    + g(body, f"translate({W * (1 - e):.0f} 0)", extra=' filter="url(#whipblur)"' if k < 0.85 else ""))
        elif trans == "zoom":
            body = (g(prev, f"translate({W / 2} {H / 2}) scale({1 + 1.5 * e:.3f}) translate({-W / 2} {-H / 2})", opacity=1 - e)
                    + g(body, f"translate({W / 2} {H / 2}) scale({0.7 + 0.3 * e:.3f}) translate({-W / 2} {-H / 2})", opacity=e))
        elif trans == "flash":
            body = body + f'<rect width="{W}" height="{H}" fill="#fff8ec" opacity="{1 - k:.2f}"/>'
        elif trans == "fade":
            body = prev + g(body, opacity=e)
    out = [body, grade(t, warm, 1.0, leak)]
    if cap_y:
        out.append(captions(t, T.groups, KEYWORDS, y=cap_y))
    fo = prog(t, T.duration - 0.5, T.duration)   # no fade-in: the hook shows from frame 1
    if fo > 0:
        out.append(f'<rect width="{W}" height="{H}" fill="#000" opacity="{fo:.2f}"/>')
    return doc("".join(out))


# ======================================================================== sound design
def sound_events() -> list[tuple[float, str, float]]:
    T = tl()
    st = starts()
    return [(0.0, "heartbeat", 0.9), (1.1, "heartbeat", 0.8), (2.2, "heartbeat", 0.9),
            (T.w(0, 8), "whoosh", 0.8), (T.w(0, 8) + 0.35, "hit", 1.0), (T.w(0, 16), "pop", 0.7),
            (st[1], "whoosh", 0.8), (T.w(1, 11), "off", 1.0), (T.w(1, 11) + 0.05, "hit", 0.9), (T.w(1, 15), "heartbeat", 0.9),
            (st[2], "riser", 0.6), (T.w(2, 1), "pop", 0.7), (T.w(2, 11), "hit", 0.7),
            (st[3], "whoosh", 0.7), (T.w(3, 6), "pop", 0.5), (T.w(3, 9), "pop", 0.5), (T.w(3, 12), "pop", 0.5),
            (T.w(4, 5), "hit", 1.0), (T.w(5, 10), "sparkle", 0.6), (T.w(5, 18) - 0.3, "whoosh", 0.7),
            (st[6], "whoosh", 0.7), (T.w(6, 3), "sparkle", 1.0),
            (st[7], "hit", 0.9), (T.w(7, 24), "whoosh", 0.8), (T.w(7, 25) + 0.4, "pop", 0.8),
            (st[8], "whoosh", 0.7), (T.w(8, 2), "pop", 0.7), (T.w(8, 7), "pop", 0.7), (T.w(8, 14), "hit", 1.0),
            (st[9], "whoosh", 0.7), (T.w(9, 7), "off", 0.8), (T.w(9, 14), "sparkle", 1.0), (T.w(9, 17), "sparkle", 0.8)]


def build_audio(out_wav: Path) -> Path:
    T = tl()
    narr = read_wav(DST / "audio" / "narration.wav")
    st = starts()
    music = music_bed(T.duration, [(0, "tense"), (st[2], "quiet"), (st[3], "lift"), (st[7], "tense"),
                                   (st[8], "lift"), (st[9], "warm")])
    return write_wav(out_wav, mix(narr, music, sound_events(), music_gain=0.5, duck=0.4))


# ======================================================================== main
def build_project_audio() -> None:
    """Excerpt from the approved narration at the approved x1.2 tempo (narration_t120.wav + manifest_t120.json),
    read through a temporary folder so no approved file is touched."""
    new_short_project(SRC, DST, VID, TITLE + " (Short)")
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "spotlight-effect"
        (src / "audio").mkdir(parents=True)
        (src / "audio" / "manifest.json").write_bytes((SRC / "audio" / "manifest_t120.json").read_bytes())
        (src / "audio" / "narration.wav").symlink_to(SRC / "audio" / "narration_t120.wav")
        texts = build_excerpt_audio(src, DST, CLIPS, TITLE, gap=GAP, end_pad=END_PAD)
    m = read_json(DST / "audio" / "manifest.json")
    m["narrator"]["source"] = "excerpt of spotlight-effect/audio/narration_t120.wav (approved narration, atempo 1.2)"
    m["narrator"]["tempo"] = round(0.95 * 1.2, 3)
    from modules.common import write_json
    write_json(DST / "audio" / "manifest.json", m)
    atomic_write_text(DST / "scripts" / "script_v001.md", SCRIPT.format(title=TITLE, **{f"p{i}": t for i, t in enumerate(texts)}))


def sheet_times() -> list[float]:
    T = tl()
    st = starts() + [T.duration]
    out = []
    for i in range(len(SCENES)):
        out += [st[i] + (st[i + 1] - st[i]) * f for f in (0.25, 0.6, 0.9)]
    return out


def scene_cuts() -> list[tuple[float, str]]:
    import inspect
    st = starts()
    common = (inspect.getsource(frame), repr(TRANS), sorted(KEYWORDS), (DST / "audio" / "manifest.json").read_bytes(), END_PAD,
              Path(SE.__file__).read_text(encoding="utf-8").split("# ======================================================================== scenes")[0])
    shared = Path(__file__).read_text(encoding="utf-8").split("# ======================================================================== scenes")[0]
    cuts = []
    for i, row in enumerate(SCENES):
        prev = inspect.getsource(SCENES[i - 1][0]) if i else ""
        cuts.append((st[i], scene_key(shared, common, inspect.getsource(row[0]), repr(row[1:]), prev, st[i:i + 2])))
    return cuts


def next_version(ex: Path) -> Path:
    approved = (read_json(DST / "approvals.json", {}) or {}).get("approvals", {}).get("FINAL")
    base = ex / f"{VID}_final_9x16.mp4"
    if not approved:
        return base
    k = 2
    while (ex / f"{VID}_v{k}_9x16.mp4").exists():
        k += 1
    return ex / f"{VID}_v{k}_9x16.mp4"


def finalize() -> dict:
    """Subtitles, metadata, asset registry, final QC (pipeline gates unchanged)."""
    from modules.common import now_iso, write_json
    from modules.final_quality_control import run_final_qc
    from modules.llm import extract_json
    from modules.script_format import load_script
    from modules.subtitle_generator import Word as SWord, build_cues, write_subtitles
    from modules.youtube_metadata import write_metadata
    from workflow.production_pipeline import Project
    p = Project(VID)
    m = read_json(DST / "audio" / "manifest.json")
    write_subtitles(build_cues([SWord(**w) for w in m["words"]]), DST / "subtitles")
    (DST / "metadata").mkdir(exist_ok=True)
    write_metadata(extract_json((DST / "responses" / "metadata.json").read_text(encoding="utf-8")), m,
                   load_script(p.approved_script()), DST / "metadata")
    lic = "Original work of The Human Side, generated in code; no third-party material."
    st = starts() + [m["duration"]]
    assets = [{"id": f"motion_{i:02d}_{fn.__name__}", "file": "stories/spotlight_short_animated.py", "scene": i,
               "source": f"animated scene {fn.__name__} (modules/motion_short.py, illustration-kit characters)",
               "license": "Original animated illustration drawn for The Human Side; no third-party material.",
               "duration": round(st[i + 1] - st[i], 3), "aspect_ratio": "9:16", "created_at": now_iso()}
              for i, (fn, *_r) in enumerate(SCENES)]
    assets += [{"id": "music_bed", "file": "modules/motion_short.py#music_bed", "source": "procedurally generated piano/pad bed",
                "license": lic, "created_at": now_iso()},
               {"id": "sound_effects", "file": "modules/motion_short.py#sfx", "source": "synthesized sound effects",
                "license": lic, "created_at": now_iso()},
               {"id": "fonts", "file": "assets/fonts", "source": "Nunito, Anton", "license": "OFL (SIL Open Font License)", "created_at": now_iso()}]
    write_json(DST / "visuals" / "assets.json", assets)
    (DST / "thumbnails").mkdir(exist_ok=True)
    write_json(DST / "thumbnails" / "thumbnail_report.json", {"text": "n/a (Short: frame chosen in the app)", "issues": [], "passed": True})
    video = DST / "exports" / f"{VID}_final_9x16.mp4"
    rep = run_final_qc(DST, video, "9:16", final=True)
    p.checkpoint("FINAL_QC", rep["result"], video=str(video))
    return rep


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sheet"
    if cmd == "audio":
        build_project_audio()
        print("duration:", tl().duration)
    if cmd == "sheet":
        (DST / "visuals").mkdir(parents=True, exist_ok=True)
        print(still(frame, sheet_times(), DST / "visuals" / "contact_sheet.png", cols=6, scale=0.2))
    if cmd == "frame":
        tt = [float(x) for x in sys.argv[2:]]
        print(still(frame, tt, DST / "visuals" / "frames.png", cols=min(4, len(tt)), scale=0.4))
    if cmd == "finalize":
        r = finalize()
        print("Final QC:", r["result"], [i for i in r["issues"] if i["severity"] != "minor"])
    if cmd == "render":
        import subprocess
        ex = DST / "exports"
        ex.mkdir(parents=True, exist_ok=True)
        silent, stats = render_scenes(frame, scene_cuts(), tl().duration, ex / "_silent_9x16.mp4", ex / "_cache_9x16", workers=4)
        print("scenes:", stats)
        final = master(silent, build_audio(ex / "_mix.wav"), next_version(ex))   # never overwrites an approved export
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(final), "-vf", "scale=720:1280", "-c:v", "libx264", "-crf", "24",
                        "-preset", "medium", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                        str(final.with_name(final.stem.replace("_9x16", "") + "_preview_720p.mp4"))], check=True)
        print(final)
