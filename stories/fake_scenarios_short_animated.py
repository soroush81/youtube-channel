"""Animated Short (9:16) cut from video 7 'Why You Can't Stop Imagining Fake Scenarios'.
Reuses the approved narration at the video's approved x1.2 tempo (narration_t120.wav): no new TTS, zero cost.

Every frame is drawn from the time t (modules/motion_short.py) with the characters and helpers of the animated long video
(stories/fake_scenarios_animated.py), re-composed for the vertical frame.
Structure: HOOK (Noah wins an argument in the shower; it never happened) -> CURIOSITY (Friday 4:00 invite; his twenty
lines vs Lauren's worst two) -> REVELATION (research: in imagined conversations we do most of the talking; then Friday:
Lauren speaks first, none of his lines fit) -> PAYOFF (the real conversation is often kinder).

Run:
  python stories/fake_scenarios_short_animated.py audio      -> project + excerpt narration (data/projects/short-fake-scenarios-animated)
  python stories/fake_scenarios_short_animated.py sheet      -> contact sheet visuals/contact_sheet.png
  python stories/fake_scenarios_short_animated.py render     -> exports/short-fake-scenarios-animated_final_9x16.mp4 (+ 720p preview)
  python stories/fake_scenarios_short_animated.py finalize   -> subtitles, metadata, assets, final QC
"""
from __future__ import annotations

import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules import motion_short as M  # noqa: E402
from stories import spotlight_effect_animated as SE  # noqa: E402
from stories import fake_scenarios_animated as FS  # noqa: E402  (sets 16:9 on import)

M.set_canvas("9:16")
SE.W, SE.H = M.W, M.H
FS.W, FS.H = M.W, M.H   # the long video's helpers (shower, dream...) now draw for the vertical frame
W, H = M.W, M.H

from modules.common import atomic_write_text, read_json  # noqa: E402
from modules.motion_short import (ACCENT, GOLD, INK, MOODS, Word, backdrop, backlight, blink, camera,  # noqa: E402
                                  caption_groups, captions, clamp, doc, e_back, e_io, e_out, g, grade, kinetic, lerp,
                                  master, mix, music_bed, particles, prog, pulse, read_wav, render_scenes, scene_key,
                                  still, txt, wob, write_wav)
from modules.short_excerpt import build_excerpt_audio, new_short_project  # noqa: E402
from stories.fake_scenarios_animated import LANDLORD, LAUREN, NOAH, burst, calendar_card, dream, fist, mini_two, shower  # noqa: E402
from stories.spotlight_effect_animated import laptop, notepad, person, plant, say, talk, walk_bob, wall_clock, window  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "projects" / "why-we-imagine-fake-scenarios"
VID = "short-fake-scenarios-animated"
DST = ROOT / "data" / "projects" / VID
TITLE = "He Won the Argument. It Never Happened."
SRC_NOTE = "Study, 2015 · [S1]"

# (source paragraph, first word, end word (exclusive) or None, section)
CLIPS = [(0, 0, None, "HOOK"), (1, 0, None, "HOOK"),
         (5, 0, 14, "CURIOSITY"), (17, 6, None, "CURIOSITY"),
         (18, 0, 27, "REVELATION [S1]"), (20, 4, None, "REVELATION"), (21, 0, None, "REVELATION"), (22, 0, None, "REVELATION"),
         (35, 6, None, "PAYOFF"),
         (0, 0, None, "PAYOFF", DST / "follow_line")]   # v2: follow line (new TTS, owner approved 2026-12-19)
GAP, END_PAD = 0.28, 1.2

SCRIPT = """---
title: "{title}"
format: short
video_id: short-fake-scenarios-animated
source: "Excerpt of the approved script of 'Why You Can't Stop Imagining Fake Scenarios' (script_v002). Narration reused at the approved x1.2 tempo, no new audio. Animated motion-graphics Short (stories/fake_scenarios_short_animated.py)."
---

## HOOK
{p0}

{p1}

## CURIOSITY
{p2}

{p3}

## REVELATION
{p4} [S1]

{p5}

{p6}

{p7}

## PAYOFF
{p8}

{p9}
"""

KEYWORDS = {"shower,", "winning.", "never", "happened.", "fourth", "friday,", "o'clock.", "twenty", "two,", "worst",
            "ourselves,", "talking", "surprising", "first.", "worried", "none", "nervous", "problem.", "kinder.", "follow"}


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
              out_t: float | None = None, stroke: str = "#141218") -> None:
    hud(kinetic(t, a, W / 2, y, l1, size, col, out_t=out_t, stroke=stroke))
    hud(kinetic(t, a + 0.12, W / 2, y + size * 1.05, l2, size, col2 or col, out_t=out_t, stroke=stroke))


# ======================================================================== vertical sets
def office(t: float, mood: str = "day", clock: float | None = None, door: bool = False) -> str:
    """Office wall for the vertical frame: window, frames, plant, optional clock / door, floor."""
    out = [backdrop(mood, t, w=W, h=H), f'<rect y="1180" width="{W}" height="{H - 1180}" fill="{MOODS[mood]["shadow"]}" opacity="0.25"/>',
           f'<rect y="1174" width="{W}" height="10" fill="#ffffff" opacity="0.35"/>', window(690, 300, 320, 300, t)]
    for fx, fc in ((80, "#ffb48a"), (250, "#9be3c8")):
        out.append(f'<rect x="{fx}" y="330" width="130" height="100" rx="8" fill="#fff6ea"/><rect x="{fx + 13}" y="343" width="104" height="74" rx="4" fill="{fc}"/>')
    if door:
        out.append('<rect x="60" y="560" width="240" height="620" rx="10" fill="#8a5d3f"/><circle cx="270" cy="880" r="12" fill="#f2c46b"/>')
    out.append(plant(960, 1150, 0.8, t))
    if clock is not None:
        out.append(wall_clock(500, 380, 58, clock))
    return "".join(out)


def table(y: float = 1240) -> str:
    return (f'<rect x="-40" y="{y}" width="{W + 80}" height="36" rx="12" fill="#d19a6c"/>'
            f'<rect x="-40" y="{y + 32}" width="{W + 80}" height="{H - y}" fill="#b77b52"/>'
            f'<rect x="-40" y="{y + 32}" width="{W + 80}" height="14" fill="#000" opacity="0.12"/>')


def meeting(t: float, noah: dict, lauren: dict, mood: str = "golden", extra: str = "", s: float = 1.55) -> str:
    """Friday 4:00 two-shot for the vertical frame: Noah left, Lauren right, table in front."""
    return (office(t, mood, clock=16.05) + backlight(270, 1060, s, mood) + backlight(810, 1060, s, mood)
            + person(NOAH, 270, 1060, s, t, 21, **noah) + person(LAUREN, 810, 1060, s, t, 22, **lauren)
            + table(1340) + notepad(810, 1400, 1.3, t, 1.0) + extra)


def pill(x: float, y: float, k: float, fill: str = "#ffffff", label: str = "", rot: float = 0.0) -> str:
    if k <= 0:
        return ""
    inner = (f'<rect x="-56" y="-32" width="112" height="64" rx="26" fill="{fill}"/>'
             + (txt(0, 14, label, 40, "#fff") if label else '<rect x="-34" y="-6" width="68" height="11" rx="5" fill="#c9c2d8"/>'))
    return g(inner, f"translate({x:.0f} {y:.0f}) scale({k:.3f}) rotate({rot:.1f})")


# ======================================================================== scenes
def s0_shower(t: float) -> str:
    """HOOK: Noah in the shower, winning an argument with his manager (the dream bubble is up from frame 1)."""
    T = tl()
    win = prog(t, T.w(0, 6), T.w(0, 7) + 0.3)
    face = dict(smile=lerp(0.4, 1.0, win), mouth_open=talk(t, 0.2, T.e(0), 1), gaze=(0.2, -0.8), tilt=-6 * win, blush=0.3)
    out = [shower(t, 540, 1080, 2.0, "teal", face, arms=fist(t) if win > 0 else (8, 4, 8, 4))]
    inner = mini_two(t, dict(smile=1, happy_eyes=1, arms=fist(t)), dict(smile=-0.6, worry=1, gaze=(0, 1), nod=8),
                     "day", "And another thing!", "...", prog(t, T.w(0, 8), T.w(0, 8) + 0.3), prog(t, T.w(0, 13), T.w(0, 13) + 0.3))
    out.append(dream(110, 250, 860, 540, inner, max(0.85, e_out(prog(t, 0.0, 0.4))), tail=(470, 860), wobble=1, t=t))
    two_lines(t, T.w(0, 16), 120, "THE BEST ARGUMENT", "OF HIS LIFE", 84, "#fff", GOLD)
    return camera("".join(out), t, zoom=1.0 + 0.05 * e_io(prog(t, 0, T.e(0))), cx=540, cy=900)


def s1_never(t: float) -> str:
    """HOOK: the bubble pops: it never happened, and it's the fourth time today."""
    T = tl()
    a = T.w(1, 1)
    pop = prog(t, a, a + 0.35)
    face = dict(smile=lerp(1.0, 0.0, e_out(pop)), gaze=(0.2, -0.8), worry=0.4 * pop)
    out = [shower(t, 540, 1080, 2.0, "teal", face)]
    inner = mini_two(t, dict(smile=1, happy_eyes=1), dict(smile=-0.6, worry=1, gaze=(0, 1)), "day")
    out.append(dream(110, 250, 860, 540, inner, 1.0, tail=(470, 880), t=t, pop=pop))
    out.append(burst(540, 520, t, a, r=340))
    hud(kinetic(t, a, W / 2, 470, "IT NEVER HAPPENED.", 104, GOLD))
    tk = prog(t, T.w(1, 6), T.w(1, 6) + 0.3)
    if tk > 0:  # tally: the 4th time today
        marks = "".join(f'<line x1="{400 + i * 60}" y1="600" x2="{400 + i * 60}" y2="740" stroke="#fff" stroke-width="18" stroke-linecap="round" '
                        f'opacity="{clamp(tk * 4 - i):.2f}"/>' for i in range(4))
        hud(marks + kinetic(t, T.w(1, 6), W / 2, 860, "4TH TIME TODAY", 80, "#fff"))
    return camera("".join(out), t, zoom=1.05, cx=540, cy=900)


def s2_invite(t: float) -> str:
    """CURIOSITY: Monday: a calendar invite from his manager. Friday, 4:00."""
    T = tl()
    ck = prog(t, T.w(2, 3), T.w(2, 3) + 0.5)
    worry = prog(t, T.w(2, 11), T.w(2, 13))
    out = [office(t, "day"), backlight(540, 1020, 1.7, "day"),
           person(NOAH, 540, 1020, 1.7, t, 6, arms=(20, -110, 20, -110), smile=lerp(0.4, -0.2, worry), worry=worry, gaze=(0, -0.7)),
           table(1300), laptop(540, 1340, 1.4, 1.0, back=True)]
    out.append(calendar_card(230, 430, ck, t, "Meeting with Lauren", "FRIDAY · 4:00", ""))
    bell = pulse(t, T.w(2, 3), 0.6)
    if bell > 0:
        out.append(g(f'<path d="M0,-40 C-28,-40 -34,-12 -34,10 L-44,28 L44,28 L34,10 C34,-12 28,-40 0,-40 Z" fill="{GOLD}"/>',
                     f"translate(880 400) rotate({20 * math.sin(t * 30) * bell:.1f})"))
    hud(kinetic(t, T.s(2), W / 2, 300, "MONDAY", 96, "#fff", out_t=T.w(2, 3)))
    return camera("".join(out), t, zoom=1.03 + 0.05 * worry, cx=540, cy=lerp(900, 760, worry))


def s3_lines(t: float) -> str:
    """CURIOSITY: in every rehearsal he has twenty lines; Lauren has two, always the worst two."""
    T = tl()
    out = [backdrop("plum", t, w=W, h=H), particles(t, 30, 3, (0, 0, W, H), col="#ffb36b", rmax=4, speed=10, opacity=0.35)]
    out.append(backlight(280, 1120, 1.45, "plum") + person(NOAH, 280, 1120, 1.45, t, 17, smile=0.7, mouth_open=talk(t, T.w(3, 4), T.we(3, 13), 1), gaze=(1, 0)))
    out.append(backlight(810, 1120, 1.45, "plum") + person(LAUREN, 810, 1120, 1.45, t, 18, smile=-0.6, worry=0.1, gaze=(-1, 0)))
    nk = prog(t, T.w(3, 4), T.w(3, 13) + 0.5)
    for i in range(20):  # his twenty lines
        out.append(pill(130 + (i % 4) * 130, 330 + (i // 4) * 96, e_back(clamp(nk * 20 - i))))
    lk = prog(t, T.w(3, 14), T.w(3, 16) + 0.3)
    for i in range(2):  # her two lines: always the worst two
        out.append(pill(860, 420 + i * 130, e_back(clamp(lk * 2 - i)), "#ff5a5a", "!!", wob(t, i, 8) * 4))
    hud(kinetic(t, T.w(3, 11), 325, 830, "20 LINES", 84, "#fff"))
    hud(kinetic(t, T.w(3, 14), 860, 700, "2 LINES", 70, "#ff8a8a"))
    two_lines(t, T.w(3, 20), 200, "ALWAYS THE", "WORST TWO", 88, GOLD, "#fff")
    return camera("".join(out), t, zoom=1.02, cx=540, cy=960)


def s4_talking(t: float) -> str:
    """REVELATION (research): in imagined conversations most of the talking comes from us."""
    T = tl()
    out = [backdrop("paper", t, w=W, h=H)]
    k = e_out(prog(t, T.w(4, 4), T.w(4, 12)))
    sk = e_back(prog(t, T.w(4, 17), T.w(4, 20)))
    out.append(g(say(0, 0, "me, me, me... and me", 1, 60, fill=ACCENT, col="#fff", width_chars=12), f"translate(330 600) scale({1.3 * e_back(k):.3f})")
               + g(say(0, 0, "them", 1, 30, fill="#ffffff", col="#8a7f76"), f"translate(830 700) scale({1.3 * sk:.3f})"))
    out.append(person(NOAH, 300, 1120, 1.4, t, 18, smile=0.6, mouth_open=talk(t, T.w(4, 4), T.we(4, 16), 1), gaze=(0.6, -0.5))
               + person(LAUREN, 820, 1120, 1.4, t, 19, smile=0.0, gaze=(-1, -0.5)))
    out.append(txt(W / 2, 440, SRC_NOTE, 34, "#8a7f76", weight=800))
    two_lines(t, T.s(4), 200, "IN IMAGINED", "CONVERSATIONS", 84, INK, ACCENT, out_t=T.w(4, 8), stroke="#fff")
    two_lines(t, T.w(4, 8), 200, "MOST OF THE", "TALKING: US", 88, INK, ACCENT, stroke="#fff")
    return camera("".join(out), t, zoom=1.02 + 0.04 * e_io(prog(t, T.s(4), T.e(4))), cx=540, cy=960)


def s5_friday(t: float) -> str:
    """REVELATION (story): Friday, 4:00. Noah walks in with his best line ready."""
    T = tl()
    wk = e_io(prog(t, T.w(5, 3), T.e(5)))
    x = lerp(180, 600, wk)
    moving = 0 < wk < 1
    out = [office(t, "golden", clock=16.0, door=True), backlight(x, 1060, 1.7, "golden"),
           person(NOAH, x, 1060 + walk_bob(t, moving), 1.7, t, 20, smile=0.2, worry=0.5, gaze=(1, 0),
                  arms=(8 + 12 * math.sin(t * 7.5) * moving, 4, 8 - 12 * math.sin(t * 7.5) * moving, 4))]
    out.append(say(x + 60, 620, "Best line: ready.", prog(t, T.w(5, 9), T.w(5, 9) + 0.3), 46, (x, 760), think=True))
    hud(kinetic(t, T.s(5), W / 2, 260, "FRIDAY, 4:00", 120, "#fff"))
    return camera("".join(out), t, zoom=1.04, cx=lerp(450, 600, wk), cy=900)


def s6_first(t: float) -> str:
    """REVELATION: Lauren speaks first: "How are you doing with the workload?" """
    T = tl()
    talking = talk(t, T.w(6, 3), T.e(6), 4)
    q = prog(t, T.w(6, 11), T.w(6, 11) + 0.3)
    w = prog(t, T.w(6, 18), T.w(6, 18) + 0.3)
    body = meeting(t, dict(smile=lerp(0.2, 0.0, q), worry=0.3 + 0.5 * w, gaze=(1, 0), mouth_open=0.3 * w),
                   dict(smile=0.3, worry=0.6 + 0.3 * w, mouth_open=talking, gaze=(-1, 0.2), arms=(20, -110, 20, -110)),
                   extra=say(640, 560, "How are you doing with the workload?", q * (1 - w), 48, (780, 760), width_chars=16)
                   + say(640, 560, "I've been worried I'm giving you too much.", w, 48, (780, 760), width_chars=16))
    two_lines(t, T.s(6), 230, "LAUREN", "SPEAKS FIRST", 96, GOLD, "#fff", out_t=T.w(6, 11))
    return camera(body, t, zoom=1.03 + 0.1 * w, cx=lerp(540, 700, w), cy=lerp(960, 900, w))


def s7_nonefit(t: float) -> str:
    """REVELATION: none of his twenty lines fit; she was nervous too, holding a list she'd rewritten twice."""
    T = tl()
    fall = prog(t, T.w(7, 0), T.w(7, 5) + 0.6)
    body = [meeting(t, dict(smile=0.0, worry=0.9, gaze=(0.6, 0.6), mouth_open=0.2),
                    dict(smile=0.3, worry=0.7, gaze=(-1, 0), arms=(20, -110, 20, -110)))]
    for i in range(20):  # his prepared lines fall away
        f = clamp(fall * 1.6 - i * 0.03)
        if 0 < f < 1:
            x = 90 + (i * 97) % 420
            body.append(g('<rect x="-56" y="-32" width="112" height="64" rx="26" fill="#ffffff"/>',
                          f"translate({x + 40 * math.sin(i):.0f} {380 + f * 1100:.0f}) rotate({f * (60 if i % 2 else -60):.0f})", opacity=1 - f))
    ik = prog(t, T.w(7, 24), T.w(7, 24) + 0.4)
    if ik > 0:  # what he never imagined: Lauren, nervous, rewriting her list
        rew = (t * 1.2) % 1
        inner = (backdrop("dusk", t, w=800, h=500) + person(LAUREN, 400, 230, 0.8, t, 23, worry=1, smile=-0.2, gaze=(0, 0.8), arms=(20, -110, 20, -110))
                 + '<rect x="300" y="380" width="200" height="110" rx="8" fill="#fffbe6"/>'
                 + "".join(f'<line x1="320" y1="{405 + k * 26}" x2="{320 + 160 * clamp(rew * 3 - k)}" y2="{405 + k * 26}" stroke="#6b7fb0" stroke-width="5"/>' for k in range(3))
                 + txt(400, 60, "rewritten twice", 40, "#fff", stroke=INK, sw=8))
        body.append(dream(140, 300, 800, 500, inner, ik, tail=(800, 880), t=t, tint="#f6e6cc"))
    two_lines(t, T.w(7, 0), 200, "NONE OF HIS", "20 LINES FIT", 92, "#fff", GOLD, out_t=T.w(7, 24))
    two_lines(t, T.w(7, 28), 120, "SHE WAS", "NERVOUS TOO", 84, GOLD, "#fff")
    return camera("".join(body), t, zoom=1.03, cx=540, cy=940)


def s8_kinder(t: float) -> str:
    """PAYOFF: back in the shower, a new fake argument starts; he lets it go. The real one is often kinder."""
    T = tl()
    a = T.s(8)
    pop = prog(t, a + 0.3, a + 0.8)
    smile = prog(t, a, a + 0.6)
    face = dict(smile=lerp(0.4, 1.0, smile), happy_eyes=smile, gaze=(0.2, -0.6))
    out = [shower(t, 540, 1080, 2.0, "golden", face)]
    inner = mini_two(t, dict(smile=0.8), dict(smile=-0.5, worry=0.6), "day", other=LANDLORD)
    out.append(dream(160, 280, 760, 470, inner, 1.0, t=t, pop=pop))
    out.append(burst(540, 520, t, a + 0.3, r=320))
    two_lines(t, T.w(8, 2), 400, "THE REAL ONE", "IS OFTEN KINDER", 96, GOLD, "#fff")
    return camera("".join(out), t, zoom=1.04, cx=540, cy=900)


def follow_button(t: float, a: float, bx: float, by: float) -> str:
    """Animated follow pill in channel colors (our own drawing, no platform logo): pops in, cursor clicks, turns to FOLLOWING."""
    k = prog(t, a, a + 0.4)
    if k <= 0:
        return ""
    click = a + 1.1
    done = t >= click
    pill = (f'<rect x="-230" y="-62" width="460" height="124" rx="62" fill="{"#5a4f55" if done else ACCENT}" filter="url(#softshadow)"/>'
            + txt(0, 20, "FOLLOWING" if done else "+ FOLLOW", 56, "#fff"))
    sc = e_back(k) * (1 - 0.08 * pulse(t, click, 0.25))
    cx_ = lerp(bx + 300, bx + 60, e_io(prog(t, a + 0.45, click)))
    cy_ = lerp(by + 220, by + 20, e_io(prog(t, a + 0.45, click)))
    cursor = f'<path d="M0,0 L0,52 L14,40 L24,62 L34,57 L24,36 L42,36 Z" fill="#fff" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
    return g(pill, f"translate({bx} {by}) scale({sc:.3f})") + g(cursor, f"translate({cx_:.0f} {cy_:.0f}) scale(1.4)", opacity=1 - prog(t, click + 0.5, click + 0.9))


def s9_follow(t: float) -> str:
    """END (v2): Noah, relaxed and smiling, waves; follow line on screen with an animated follow button."""
    T = tl()
    a = T.s(9)
    face = dict(smile=1.0, happy_eyes=0.6, gaze=(0, 0), mouth_open=0.0)
    wave = math.sin(t * 8) * 25   # friendly wave
    out = [backdrop("golden", t, w=W, h=H), particles(t, 40, 9, (0, 0, W, H), col="#ffd9a0", rmax=5, speed=12, opacity=0.4),
           backlight(540, 1180, 1.8, "golden"),
           person(NOAH, 540, 1180, 1.8, t, 31, arms=(8, 4, 150, 170 + wave), **face)]
    two_lines(t, a, 260, "FOLLOW FOR MORE", "STORIES LIKE THIS", 88, "#fff", GOLD)
    hud(follow_button(t, T.w(9, 5), W / 2, 560))
    return camera("".join(out), t, zoom=1.0 + 0.04 * e_io(prog(t, a, T.duration)), cx=540, cy=960)


# ======================================================================== composition
SCENES = [  # (scene, caption y, transition in, warmth, light leak)
    (s0_shower, 1500, "cut", 0.3, 0.3),
    (s1_never, 1500, "flash", 0.2, 0.0),
    (s2_invite, 1500, "whip", 0.3, 0.2),
    (s3_lines, 1500, "zoom", -0.1, 0.0),
    (s4_talking, 1500, "whip", 0.2, 0.0),
    (s5_friday, 1500, "flash", 0.5, 0.4),
    (s6_first, 1500, "cut", 0.5, 0.3),
    (s7_nonefit, 1500, "cut", 0.4, 0.2),
    (s8_kinder, 1500, "zoom", 0.6, 0.5),
    (s9_follow, 1500, "flash", 0.6, 0.4),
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
    return [(0.0, "pop", 0.6), (T.w(0, 6), "hit", 0.7), (T.w(0, 8), "pop", 0.6), (T.w(0, 16), "sparkle", 0.6),
            (T.w(1, 1), "hit", 1.0), (T.w(1, 1) + 0.05, "pop", 0.9), (T.w(1, 6), "pop", 0.6),
            (st[2], "whoosh", 0.8), (T.w(2, 3), "sparkle", 0.7),
            (st[3], "whoosh", 0.7), (T.w(3, 11), "pop", 0.6), (T.w(3, 14), "hit", 0.8), (T.w(3, 20), "hit", 0.7),
            (st[4], "whoosh", 0.7), (T.w(4, 4), "pop", 0.7), (T.w(4, 17), "pop", 0.4),
            (st[5], "riser", 0.6), (T.s(5), "hit", 0.8),
            (T.w(6, 11), "pop", 0.6), (T.w(6, 18), "pop", 0.6),
            (T.w(7, 0), "whoosh", 0.8), (T.w(7, 24), "sparkle", 0.8),
            (st[8], "whoosh", 0.7), (T.s(8) + 0.3, "pop", 0.9), (T.w(8, 2), "sparkle", 1.0),
            (T.w(9, 5), "pop", 0.8), (T.w(9, 5) + 1.1, "sparkle", 0.8)]


def build_audio(out_wav: Path) -> Path:
    T = tl()
    narr = read_wav(DST / "audio" / "narration.wav")
    st = starts()
    music = music_bed(T.duration, [(0, "lift"), (st[1], "tense"), (st[4], "quiet"), (st[5], "tense"),
                                   (st[7], "quiet"), (st[8], "warm")])
    return write_wav(out_wav, mix(narr, music, sound_events(), music_gain=0.5, duck=0.4))


# ======================================================================== main
def build_project_audio() -> None:
    """Excerpt from the approved narration at the approved x1.2 tempo (narration_t120.wav + manifest_t120.json),
    read through a temporary folder so no approved file is touched."""
    new_short_project(SRC, DST, VID, TITLE + " (Short)")
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "why-we-imagine-fake-scenarios"
        (src / "audio").mkdir(parents=True)
        (src / "audio" / "manifest.json").write_bytes((SRC / "audio" / "manifest_t120.json").read_bytes())
        (src / "audio" / "narration.wav").symlink_to(SRC / "audio" / "narration_t120.wav")
        texts = build_excerpt_audio(src, DST, CLIPS, TITLE, gap=GAP, end_pad=END_PAD)
    m = read_json(DST / "audio" / "manifest.json")
    m["narrator"]["source"] = "excerpt of why-we-imagine-fake-scenarios/audio/narration_t120.wav (approved narration, atempo 1.2)"
    m["narrator"]["tempo"] = round(0.95 * 1.2, 3)
    from modules.common import write_json
    write_json(DST / "audio" / "manifest.json", m)
    # v001 is approved and stays as is; v002 = v001 + the follow line (owner, 2026-12-19)
    atomic_write_text(DST / "scripts" / "script_v002.md", SCRIPT.format(title=TITLE, **{f"p{i}": t for i, t in enumerate(texts)}))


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
              Path(SE.__file__).read_text(encoding="utf-8").split("# ======================================================================== scenes")[0],
              Path(FS.__file__).read_text(encoding="utf-8").split("# ======================================================================== scenes")[0])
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
    assets = [{"id": f"motion_{i:02d}_{fn.__name__}", "file": "stories/fake_scenarios_short_animated.py", "scene": i,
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
    vs = sorted((DST / "exports").glob(f"{VID}_v*_9x16.mp4"), key=lambda f: int(f.stem.split("_v")[-1].split("_")[0]))
    video = vs[-1] if vs else DST / "exports" / f"{VID}_final_9x16.mp4"   # latest version (v2 = with follow line)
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
