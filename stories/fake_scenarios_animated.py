"""Video 7 'Why You Can't Stop Imagining Fake Scenarios', re-made as a fully animated 16:9 video (owner rule 2026-12-13:
all videos animated and colorful; refresh before release). Reuses the approved script (script_v002) and narration
(no TTS cost), sped up x1.2 like video 6 (~175 wpm; owner: "باشه، برو جلو").

Every frame is drawn from the time t (modules/motion_short.py) with the drawing helpers of
stories/spotlight_effect_animated.py: live-face characters, "dream" bubbles that hold the imagined conversations,
the real conversation that goes differently, animated research cards (only the numbers the narration says),
word-synced captions, original music + SFX, and the soft mid-video CTA with an animated Subscribe button.

New files only: the approved render, script and audio stay untouched.

Run:
  python stories/fake_scenarios_animated.py sheet         -> visuals/contact_sheet_animated.png
  python stories/fake_scenarios_animated.py frame 12.3 40 -> visuals/frames_animated.png
  python stories/fake_scenarios_animated.py render        -> exports/why-we-imagine-fake-scenarios_animated_v1_16x9.mp4 (+ 720p preview)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules import motion_short as M  # noqa: E402
from stories import spotlight_effect_animated as SE  # noqa: E402  (sets the 16:9 canvas)

M.set_canvas("16:9")
from modules.common import read_json  # noqa: E402
from modules.motion_short import (ACCENT, GOLD, INK, MOODS, Look, Word, backdrop, backlight, blink, camera,  # noqa: E402
                                  caption_groups, captions, clamp, doc, e_back, e_in, e_io, e_out, g, grade, kinetic,
                                  lerp, master, mix, music_bed, particles, prog, pulse, read_wav, render_scenes,
                                  scene_key, still, text_w, txt, wob, write_wav)
from stories.spotlight_effect_animated import (COUNSELOR, MAYA, YOU, card, dim, eye, hud, laptop, mug, person, plant,  # noqa: E402
                                               room, run_scene, say, scribble, steam, table_front, talk, walk_bob,
                                               wall_clock, window)

W, H = M.W, M.H
ROOT = Path(__file__).resolve().parent.parent
VID = "why-we-imagine-fake-scenarios"
P = ROOT / "data" / "projects" / VID
MANIFEST = P / "audio" / "manifest_t120.json"
NARRATION = P / "audio" / "narration_t120.wav"
END_HOLD = 1.2

NOAH = Look("#6c4fd1", "#d9a07a", "#2b1d16", "short")
LAUREN = Look("#3f7fbf", "#f1c9a5", "#8a4b2a", "bun")
ROOMIE = Look("#8aa37b", "#8d5a3b", "#1c1410", "curly")
COLLEAGUE = Look("#c9736b", "#e3b48c", "#3b2418", "long")
LANDLORD = Look("#7a6fa8", "#e0ac86", "#9a9a9a", "short")
KEYWORDS = {"shower", "winning", "never", "happened.", "rehearse", "replay", "embarrassing", "lines.", "theirs.",
            "dramatic", "friday,", "furious", "sure,", "problem.\"", "imagined", "interactions.", "rehearsal:", "half",
            "before", "version", "nobody.", "rehearse", "future.", "planning.", "ready.", "twenty", "worst",
            "conflict-linkage.", "replaying", "alive.", "first.", "worried", "nervous", "truth:", "easiest", "nine",
            "ten", "third", "better", "channel", "limits.", "replaying?", "better", "sentence", "professional.",
            "alone.", "laughs,", "kinder.", "movie"}


# ======================================================================== timeline (approved narration x1.2)
class TL:
    def __init__(self) -> None:
        m = read_json(MANIFEST)
        self.duration = m["duration"] + END_HOLD
        self.segs = m["segments"]
        self.by_seg = [[Word(w["text"], w["start"], w["end"]) for w in m["words"] if w["paragraph"] == i]
                       for i in range(len(self.segs))]
        self.groups = caption_groups([Word(w["text"], w["start"], w["end"]) for w in m["words"]], max_chars=30, max_words=6)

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


# ======================================================================== drawing helpers
def dream(x: float, y: float, w: float, h: float, inner: str, k: float, vw: float = 800, vh: float = 500,
          tail: tuple[float, float] | None = None, wobble: float = 0.0, t: float = 0.0, tint: str = "#fff6e8",
          pop: float = 0.0) -> str:
    """Imagined-scene bubble: a cloudy white frame holding a mini scene (drawn in a vw x vh viewBox).
    k 0..1 pops it in; pop 0..1 bursts it (scale up + fade); wobble makes it breathe."""
    if k <= 0 or pop >= 1:
        return ""
    cid = f"dr{int(x)}{int(y)}{int(w)}"
    bumps = []
    n = max(6, int((w + h) / 90))
    for i in range(n):
        a = 2 * math.pi * i / n
        bx = x + w / 2 + math.cos(a) * (w / 2 + 6)
        by = y + h / 2 + math.sin(a) * (h / 2 + 6)
        bumps.append(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="{min(w, h) * 0.16 + 6 * math.sin(t * 2 + i) * wobble:.0f}" fill="#ffffff"/>')
    tl_ = ""
    if tail:
        tx, ty = tail
        for f, r in ((0.45, 22), (0.72, 14), (0.9, 9)):
            tl_ += f'<circle cx="{lerp(x + w / 2, tx, f):.0f}" cy="{lerp(y + h, ty, f):.0f}" r="{r}" fill="#ffffff"/>'
    body = (tl_ + "".join(bumps) + f'<rect x="{x - 10}" y="{y - 10}" width="{w + 20}" height="{h + 20}" rx="{min(w, h) * 0.3:.0f}" fill="#ffffff"/>'
            f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{min(w, h) * 0.25:.0f}"/></clipPath>'
            f'<g clip-path="url(#{cid})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{tint}"/>'
            f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {vw} {vh}" preserveAspectRatio="xMidYMid slice">{inner}</svg></g>')
    cx, cy = x + w / 2, y + h / 2
    sc = e_back(clamp(k)) * (1 + 0.4 * e_out(pop))
    return g(body, f"translate({cx:.0f} {cy:.0f}) scale({sc:.3f}) translate({-cx:.0f} {-cy:.0f})", opacity=min(1, k * 3) * (1 - pop))


def burst(cx: float, cy: float, t: float, a: float, col: str = "#ffffff", n: int = 12, r: float = 260) -> str:
    """Bubble-pop sparks at time a."""
    k = prog(t, a, a + 0.5)
    if k <= 0 or k >= 1:
        return ""
    out = []
    for i in range(n):
        ang = 2 * math.pi * i / n
        r0, r1 = r * 0.6 * k, r * (0.6 + 0.6 * k)
        out.append(f'<line x1="{cx + math.cos(ang) * r0:.0f}" y1="{cy + math.sin(ang) * r0:.0f}" x2="{cx + math.cos(ang) * r1:.0f}" '
                   f'y2="{cy + math.sin(ang) * r1:.0f}" stroke="{col}" stroke-width="10" stroke-linecap="round" opacity="{1 - k:.2f}"/>')
    return "".join(out)


def shower(t: float, x: float, y: float, s: float, mood: str = "teal", face: dict | None = None, arms=(8, 4, 8, 4), water: float = 1.0) -> str:
    """Bathroom: tiles, shower head with running water, Noah from the shoulders up behind a striped curtain."""
    out = [backdrop(mood, t)]
    for c in range(0, W + 120, 120):
        out.append(f'<line x1="{c}" y1="0" x2="{c}" y2="{H}" stroke="#ffffff" stroke-opacity="0.16" stroke-width="5"/>')
    for r in range(0, H, 120):
        out.append(f'<line x1="0" y1="{r}" x2="{W}" y2="{r}" stroke="#ffffff" stroke-opacity="0.16" stroke-width="5"/>')
    hx = x + 130 * s
    out.append(f'<path d="M{W},{60} L{hx + 40:.0f},60 L{hx + 40:.0f},90" stroke="#c9ced8" stroke-width="16" fill="none"/>'
               f'<ellipse cx="{hx:.0f}" cy="105" rx="70" ry="24" fill="#c9ced8"/>')
    for k in range(9):  # water
        ph = (t * 2.2 + k * 0.37) % 1
        wx = hx - 50 + k * 12 + 30 * ph * (k - 4) / 4
        out.append(f'<line x1="{wx:.0f}" y1="{120 + ph * 500:.0f}" x2="{wx + 4 * (k - 4) / 4:.0f}" y2="{170 + ph * 500:.0f}" stroke="#d9f6ff" '
                   f'stroke-width="5" stroke-linecap="round" opacity="{water * 0.8 * (1 - ph):.2f}"/>')
    out.append(backlight(x, y, s, mood))
    out.append(person(NOAH, x, y, s, t, 3, arms=arms, **(face or {})))
    cy = y + 150 * s  # curtain
    stripes = "".join(f'<rect x="{-40 + i * 110}" y="{cy:.0f}" width="55" height="{H - cy + 20:.0f}" fill="#ffffff" opacity="0.22"/>' for i in range(20))
    out.append(f'<path d="M-40,{cy:.0f} ' + " ".join(f"Q{i * 110 + 55},{cy + 26:.0f} {i * 110 + 110},{cy:.0f}" for i in range(-1, 19))
               + f' L{W + 40},{H + 20} L-40,{H + 20} Z" fill="#ff7aa2"/>' + stripes
               + f'<rect x="-40" y="{cy - 18:.0f}" width="{W + 80}" height="12" fill="#c9ced8"/>')
    for k in range(5):  # steam
        ph = (t * 0.25 + k / 5) % 1
        out.append(f'<ellipse cx="{(k * 420 + t * 30) % (W + 300) - 150:.0f}" cy="{700 - ph * 500:.0f}" rx="220" ry="70" fill="#ffffff" opacity="{0.14 * math.sin(math.pi * ph):.2f}"/>')
    return "".join(out)


def mini_two(t: float, a: dict | None = None, b: dict | None = None, mood: str = "day", la: str = "", lb: str = "",
             ka: float = 0.0, kb: float = 0.0, other: Look = LAUREN) -> str:
    """Mini scene (800x500) for dream bubbles: Noah left, another person right, optional speech lines."""
    return (backdrop(mood, t, w=800, h=500) + person(NOAH, 230, 250, 0.75, t, 11, **(a or {}))
            + person(other, 580, 250, 0.75, t, 12, **(b or {}))
            + (say(250, 70, la, ka, 34, (240, 150), width_chars=18) if la else "")
            + (say(560, 70, lb, kb, 34, (580, 150), width_chars=18) if lb else ""))


def office(t: float, mood: str = "day", clock: float | None = None, door: bool = False, screen: str = "") -> str:
    return room(t, mood, screen=screen, clock=clock, door=door)


def bedroom(t: float, x: float, y: float, s: float, face: dict, hours: float = 1.0) -> str:
    out = [backdrop("night", t), particles(t, 30, 8, (0, 0, W, 600), col="#a9c4ff", rmax=3, speed=6, opacity=0.5),
           window(1380, 140, 380, 330, t, night=1.0), wall_clock(260, 230, 80, hours)]
    out.append(f'<rect x="{x - 330 * s:.0f}" y="{y - 120 * s:.0f}" width="{660 * s:.0f}" height="{200 * s:.0f}" rx="30" fill="#6b4a8a"/>')  # headboard
    out.append(f'<ellipse cx="{x:.0f}" cy="{y - 10 * s:.0f}" rx="{170 * s:.0f}" ry="{60 * s:.0f}" fill="#f3efe8"/>')  # pillow
    out.append(person(NOAH, x, y, s, t, 8, arms=(8, 4, 8, 4), **face))
    out.append(f'<path d="M{x - 380 * s:.0f},{y + 130 * s:.0f} Q{x:.0f},{y + 80 * s:.0f} {x + 380 * s:.0f},{y + 130 * s:.0f} L{x + 400 * s:.0f},{H + 20} L{x - 400 * s:.0f},{H + 20} Z" fill="#4a6cc2"/>'
               f'<path d="M{x - 380 * s:.0f},{y + 130 * s:.0f} Q{x:.0f},{y + 80 * s:.0f} {x + 380 * s:.0f},{y + 130 * s:.0f}" stroke="#ffffff" stroke-opacity="0.5" stroke-width="16" fill="none"/>')
    out.append(f'<rect x="{x + 430 * s:.0f}" y="{y + 60 * s:.0f}" width="{200 * s:.0f}" height="{220 * s:.0f}" rx="12" fill="#3b2f55"/>'
               f'<rect x="{x + 470 * s:.0f}" y="{y + 20 * s:.0f}" width="{120 * s:.0f}" height="{44 * s:.0f}" rx="10" fill="#1c1430"/>'
               + txt(x + 530 * s, y + 54 * s, f"{int(hours) or 12}:{int(hours * 60) % 60:02d}", 30 * s, "#ff6b6b", font="Anton", weight=400))
    return "".join(out)


def calendar_card(x: float, y: float, k: float, t: float, title: str, when: str, sub: str) -> str:
    tf, bg = card(x, y, 620, 330, k, rot=-2)
    body = [bg, f'<rect x="{x}" y="{y}" width="620" height="80" rx="28" fill="{ACCENT}"/><rect x="{x}" y="{y + 50}" width="620" height="30" fill="{ACCENT}"/>',
            txt(x + 310, y + 56, "CALENDAR INVITE", 36, "#fff", font="Anton", weight=400),
            txt(x + 310, y + 150, title, 44, INK), txt(x + 310, y + 225, when, 56, ACCENT, font="Anton", weight=400),
            txt(x + 310, y + 295, sub, 34, "#8a7f76", weight=800)]
    return g("".join(body), tf)


def email_ui(x: float, y: float, w: float, h: float, typed: str, cursor: bool, send_glow: float, del_k: float = 0.0) -> str:
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="#ffffff" filter="url(#softshadow)"/>',
           f'<rect x="{x}" y="{y}" width="{w}" height="70" rx="18" fill="#3b3f4c"/><rect x="{x}" y="{y + 40}" width="{w}" height="30" fill="#3b3f4c"/>',
           txt(x + 40, y + 48, "New message", 30, "#fff", anchor="start"),
           txt(x + 40, y + 120, "To: Lauren", 32, "#6d6f78", anchor="start"),
           f'<line x1="{x + 30}" y1="{y + 145}" x2="{x + w - 30}" y2="{y + 145}" stroke="#e3e3e8" stroke-width="3"/>']
    lines = SE._wrap(typed, 30) if typed else [""]
    for i, l in enumerate(lines):
        out.append(txt(x + 40, y + 210 + i * 52, l, 38, INK, anchor="start", weight=700))
    if cursor:
        lx = x + 40 + text_w(lines[-1], 38) * 0.93 + 4
        out.append(f'<rect x="{lx:.0f}" y="{y + 178 + (len(lines) - 1) * 52}" width="4" height="40" fill="{INK}"/>')
    bx, by = x + w - 220, y + h - 100
    out.append(f'<rect x="{bx - 12}" y="{by - 12}" width="204" height="84" rx="42" fill="{GOLD}" opacity="{0.5 * send_glow:.2f}"/>'
               f'<rect x="{bx}" y="{by}" width="180" height="60" rx="30" fill="#2f80ed"/>' + txt(bx + 90, by + 42, "Send", 32, "#fff"))
    return "".join(out)


def train(t: float, mood: str = "dusk") -> str:
    """Train carriage: window band with scenery sliding past, seats, poles."""
    out = [backdrop(mood, t), f'<rect x="0" y="140" width="{W}" height="400" fill="#ffd9a8" opacity="0.35"/>']
    for k in range(6):
        hx = (k * 420 - t * 260) % (W + 420) - 210
        out.append(f'<ellipse cx="{hx:.0f}" cy="520" rx="260" ry="120" fill="{MOODS[mood]["shadow"]}" opacity="0.6"/>')
    for k in range(8):
        px = (k * 300 - t * 520) % (W + 300) - 150
        out.append(f'<rect x="{px:.0f}" y="300" width="14" height="240" fill="#3a2f55" opacity="0.6"/>')
    for wx in range(0, W, 480):
        out.append(f'<rect x="{wx}" y="120" width="40" height="440" fill="#d8dce6"/>')
    out.append(f'<rect x="0" y="100" width="{W}" height="40" fill="#d8dce6"/><rect x="0" y="540" width="{W}" height="{H - 540}" fill="#c9ced8"/>'
               f'<rect x="0" y="540" width="{W}" height="14" fill="#9aa0ad"/>')
    return "".join(out)


def seat(x: float, y: float, col: str = "#3f7fbf") -> str:
    return (f'<rect x="{x - 170}" y="{y}" width="340" height="300" rx="40" fill="{col}"/>'
            f'<rect x="{x - 200}" y="{y + 200}" width="400" height="90" rx="30" fill="{col}"/>')


def kitchen(t: float, mood: str = "sunrise") -> str:
    out = [backdrop(mood, t), f'<rect y="690" width="{W}" height="{H - 690}" fill="{MOODS[mood]["shadow"]}" opacity="0.22"/>',
           window(1350, 120, 400, 320, t)]
    out.append('<rect x="160" y="420" width="240" height="340" rx="22" fill="#3b3f4c"/><rect x="186" y="446" width="188" height="80" rx="12" fill="#5d6272"/>'
               f'<circle cx="240" cy="486" r="16" fill="{ACCENT}"/><circle cx="300" cy="486" r="16" fill="#7fd1ae"/>'
               '<rect x="240" y="570" width="80" height="28" fill="#2a2d36"/>' + mug(280, 720, 0.85) + steam(t, 280, 676, 0.9))
    for k in range(3):  # drips into the mug
        ph = (t * 1.6 + k / 3) % 1
        out.append(f'<circle cx="280" cy="{600 + ph * 80:.0f}" r="6" fill="#7a4a2a" opacity="{1 - ph:.2f}"/>')
    out.append(plant(1250, 700, 0.8, t))
    out.append('<rect x="-40" y="760" width="2000" height="40" fill="#d19a6c"/><rect x="-40" y="800" width="2000" height="300" fill="#b77b52"/>')
    return "".join(out)


def title_card(x, y, w, h, k, lines: list[tuple[str, float, str, str]], rot: float = -1.5, fill: str = "#fffaf0") -> str:
    tf, bg = card(x, y, w, h, k, fill=fill, rot=rot)
    return g(bg + "".join(txt(x + w / 2, y + yy, s, size, col, font="Anton" if col == ACCENT else "Nunito",
                              weight=400 if col == ACCENT else 900) for s, yy, col, size in [(a, b, c, d) for a, b, c, d in lines]), tf)


def cards_row(t: float, xs: list[float], y: float, labels: list[str], times: list[float], fills: list[str], rot=(-4, 2, -2, 3), size=40) -> str:
    out = []
    for i, (x, lab, t0, f) in enumerate(zip(xs, labels, times, fills)):
        k = e_back(prog(t, t0, t0 + 0.4))
        if k <= 0:
            continue
        w = text_w(lab, size) + 80
        out.append(g(f'<rect x="{-w / 2:.0f}" y="-60" width="{w:.0f}" height="120" rx="26" fill="{f}" filter="url(#softshadow)"/>'
                     + txt(0, size * 0.36, lab, size, INK if f != INK else "#fff"),
                     f"translate({x:.0f} {y + 8 * math.sin(t * 2 + i):.0f}) rotate({rot[i % len(rot)]}) scale({k:.3f})"))
    return "".join(out)


def subscribe_button(t: float, a: float, bx: float = 1560, by: float = 880) -> str:
    """Animated subscribe pill in channel colors (our own drawing, no platform logo): pops in, cursor clicks, bell rings."""
    k = prog(t, a, a + 0.4)
    if k <= 0:
        return ""
    click = a + 1.3
    done = t >= click
    ring = pulse(t, click, 0.8)
    pill = (f'<rect x="-190" y="-48" width="380" height="96" rx="48" fill="{"#5a4f55" if done else ACCENT}" filter="url(#softshadow)"/>'
            + txt(-30, 14, "SUBSCRIBED" if done else "SUBSCRIBE", 34 if done else 40, "#fff")
            + g(f'<path d="M0,-26 C-18,-26 -22,-8 -22,6 L-28,18 L28,18 L22,6 C22,-8 18,-26 0,-26 Z" fill="{GOLD}"/><circle cx="0" cy="24" r="7" fill="{GOLD}"/>',
                f"translate(140 0) rotate({18 * math.sin(t * 30) * ring:.1f})"))
    sc = e_back(k) * (1 - 0.08 * pulse(t, click, 0.25))
    cx_ = lerp(bx + 260, bx + 40, e_io(prog(t, a + 0.5, click)))
    cy_ = lerp(by + 160, by + 10, e_io(prog(t, a + 0.5, click)))
    cursor = f'<path d="M0,0 L0,52 L14,40 L24,62 L34,57 L24,36 L42,36 Z" fill="#fff" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
    return g(pill, f"translate({bx} {by}) scale({sc:.3f})") + g(cursor, f"translate({cx_:.0f} {cy_:.0f})", opacity=1 - prog(t, click + 0.6, click + 1.0))


def tip_banner(t: float, a: float, n: str, text: str) -> str:
    k = e_back(prog(t, a - 0.2, a + 0.3))
    if k <= 0:
        return ""
    w = text_w(text, 52) + 190
    return g(f'<rect x="{960 - w / 2:.0f}" y="50" width="{w:.0f}" height="110" rx="55" fill="#ffffff" filter="url(#softshadow)"/>'
             f'<circle cx="{960 - w / 2 + 60:.0f}" cy="105" r="40" fill="{ACCENT}"/>' + txt(960 - w / 2 + 60, 123, n, 52, "#fff", font="Anton", weight=400)
             + txt(960 + 40, 123, text, 52, INK), f"translate(960 105) scale({k:.3f}) translate(-960 -105)")


def fist(t: float) -> tuple:
    """Right arm pumping (arms tuple for person)."""
    return (8, 4, 150 + 15 * math.sin(t * 9), 170)


# ======================================================================== scenes (one per narration paragraph)
def s00_shower(t: float) -> str:
    T = tl()
    win = prog(t, T.w(0, 6), T.w(0, 7) + 0.3)
    talking = talk(t, 0.3, T.e(0), 1)
    face = dict(smile=lerp(0.4, 1.0, win), mouth_open=talking, gaze=(0.7, -0.4), tilt=-6 * win, blush=0.3)
    out = [shower(t, 560, 560, 1.5, "teal", face, arms=fist(t) if win > 0 else (8, 4, 8, 4))]
    k = e_out(prog(t, 0.0, 0.5))
    inner = mini_two(t, dict(smile=1, happy_eyes=1, arms=fist(t)), dict(smile=-0.6, worry=1, gaze=(0, 1), nod=8),
                     "day", "And another thing!", "...", prog(t, T.w(0, 8), T.w(0, 8) + 0.3), prog(t, T.w(0, 13), T.w(0, 13) + 0.3))
    out.append(dream(1000, 120, 760, 475, inner, k, tail=(760, 380), wobble=1, t=t))
    hud(kinetic(t, T.w(0, 16), 960, 905, "THE BEST ARGUMENT OF HIS LIFE", 72, "#fff"))
    return camera("".join(out), t, zoom=1.0 + 0.05 * e_io(prog(t, 0, T.e(0))), cx=960, cy=540)


def s01_never(t: float) -> str:
    T = tl()
    a = T.w(1, 1)
    pop = prog(t, a, a + 0.35)
    face = dict(smile=lerp(1.0, 0.0, e_out(pop)), mouth_open=0.0, gaze=(0.7, -0.4), worry=0.4 * pop)
    out = [shower(t, 560, 560, 1.5, "teal", face, arms=(8, 4, 8, 4))]
    inner = mini_two(t, dict(smile=1, happy_eyes=1), dict(smile=-0.6, worry=1, gaze=(0, 1)), "day")
    out.append(dream(1000, 120, 760, 475, inner, 1.0, tail=(760, 380), t=t, pop=pop))
    out.append(burst(1380, 360, t, a))
    hud(kinetic(t, a, 1380, 300, "IT NEVER HAPPENED.", 92, GOLD))
    tk = prog(t, T.w(1, 6), T.w(1, 6) + 0.3)
    if tk > 0:  # tally: the 4th time today
        marks = "".join(f'<line x1="{1180 + i * 40}" y1="470" x2="{1180 + i * 40}" y2="590" stroke="#fff" stroke-width="16" stroke-linecap="round" '
                        f'opacity="{clamp(tk * 4 - i):.2f}"/>' for i in range(4))
        hud(marks + kinetic(t, T.w(1, 6), 1500, 560, "TODAY", 70, "#fff"))
    return camera("".join(out), t, zoom=1.05, cx=900, cy=540)


def s02_why(t: float) -> str:
    T = tl()
    out = [backdrop("plum", t), particles(t, 30, 2, (0, 0, W, H), col="#ffb36b", rmax=4, speed=10, opacity=0.4)]
    out.append(backlight(960, 520, 1.0, "plum") + person(NOAH, 960, 520, 1.0, t, 4, smile=0.1, gaze=(math.sin(t * 1.2), -0.3), worry=0.4))
    rk = e_out(prog(t, T.w(2, 9), T.w(2, 9) + 0.5))
    pk = e_out(prog(t, T.w(2, 15), T.w(2, 15) + 0.5))
    if rk > 0:  # rehearse -> future
        out.append(g(f'<path d="M1180,450 L{1180 + 420 * rk:.0f},450" stroke="{GOLD}" stroke-width="22" stroke-linecap="round"/>'
                     f'<polygon points="{1220 + 420 * rk:.0f},450 {1170 + 420 * rk:.0f},415 {1170 + 420 * rk:.0f},485" fill="{GOLD}"/>'))
        out.append(dream(1360, 180, 380, 220, mini_two(t, dict(smile=0.6), dict(smile=0.0)), rk, t=t))
        hud(kinetic(t, T.w(2, 9), 1500, 560, "REHEARSE", 70, GOLD))
    if pk > 0:  # replay <- past
        out.append(g(f'<path d="M740,450 L{740 - 420 * pk:.0f},450" stroke="#7fd1ff" stroke-width="22" stroke-linecap="round"/>'
                     f'<polygon points="{700 - 420 * pk:.0f},450 {750 - 420 * pk:.0f},415 {750 - 420 * pk:.0f},485" fill="#7fd1ff"/>'))
        out.append(dream(180, 180, 380, 220, mini_two(t, dict(smile=-0.3, worry=0.6), dict(smile=0.3), "dusk"), pk, t=t, tint="#e8eefc"))
        hud(kinetic(t, T.w(2, 15), 420, 560, "REPLAY", 70, "#7fd1ff"))
    hud(kinetic(t, T.w(2, 1), 960, 150, "WHY DO WE DO THIS?", 90, "#fff", out_t=T.w(2, 21)))
    hud(kinetic(t, T.w(2, 21), 960, 150, "RESEARCHERS LOOKED INSIDE", 80, "#fff", out_t=T.w(2, 29)))
    hud(kinetic(t, T.w(2, 35), 960, 905, "A LOT LESS EMBARRASSING", 80, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s03_you(t: float) -> str:
    T = tl()
    drive = t >= T.w(3, 16) - 0.2
    talking = talk(t, T.w(3, 9), T.e(3), 3)
    if not drive:  # in bed, telling someone off
        out = [bedroom(t, 960, 520, 1.1, dict(smile=0.4, mouth_open=talking, gaze=(0.5, -0.6), tilt=-4), hours=23.7)]
        out[0] = out[0].replace(NOAH.shirt, YOU.shirt)
        out.append(dream(1200, 90, 560, 330, mini_two(t, dict(smile=0.5, mouth_open=talking), dict(smile=-0.3, worry=0.7), "sunrise", other=COLLEAGUE), 1.0, t=t,
                         tail=(1080, 360)))
        hud(kinetic(t, T.w(3, 0), 960, 150, "MAYBE YOU KNOW THIS", 80, "#fff"))
    else:  # driving
        out = [backdrop("sunrise", t), f'<path d="M760,{H} L940,420 L980,420 L1160,{H} Z" fill="#5b5f6b"/>']
        for k in range(5):
            ph = (t * 1.4 + k / 5) % 1
            out.append(f'<rect x="{955 - 4 - 18 * ph:.0f}" y="{420 + ph ** 2 * 660:.0f}" width="{8 + 36 * ph:.0f}" height="{20 + 90 * ph:.0f}" fill="#fff" opacity="0.9"/>')
        out.append(f'<rect x="0" y="0" width="{W}" height="110" fill="#2a2d36"/><rect x="0" y="0" width="160" height="{H}" fill="#2a2d36"/><rect x="{W - 160}" y="0" width="160" height="{H}" fill="#2a2d36"/>')
        out.append(backlight(960, 560, 1.15, "sunrise") + person(YOU, 960, 560, 1.15, t, 5, arms=(25, -100, 25, -100), smile=0.6, mouth_open=talking, gaze=(0, -0.2)))
        out.append(f'<circle cx="960" cy="840" r="190" fill="none" stroke="#2a2d36" stroke-width="40"/><rect x="0" y="880" width="{W}" height="200" fill="#3b3f4c"/>')
        lk = prog(t, T.w(3, 32), T.w(3, 32) + 0.4)
        out.append(say(520, 300, "Your lines", lk, 44) + say(1400, 300, "...and theirs", prog(t, T.w(3, 36), T.w(3, 36) + 0.4), 44))
        hud(kinetic(t, T.w(3, 29), 960, 905, "THREE YEARS AGO", 70, GOLD, out_t=T.w(3, 32)))
    return camera("".join(out), t, zoom=1.03, cx=960, cy=540)


def s04_dramatic(t: float) -> str:
    T = tl()
    out = [backdrop("night", t)]
    k = e_out(prog(t, T.s(4) - 0.1, T.s(4) + 0.4))
    flash = 0.6 * pulse(t, T.w(4, 5), 0.4) + 0.4 * pulse(t, T.w(4, 5) + 0.9, 0.3)
    inner = (backdrop("dusk", t, w=800, h=500) + f'<rect width="800" height="500" fill="#ffffff" opacity="{flash:.2f}"/>'
             + f'<polyline points="600,0 560,120 620,120 560,260" stroke="{GOLD}" stroke-width="16" fill="none" opacity="{0.3 + flash:.2f}"/>'
             + person(NOAH, 230, 250, 0.75, t, 11, smile=1, arms=fist(t), mouth_open=0.5) + person(LAUREN, 580, 270, 0.75, t, 12, smile=-0.7, worry=1, tilt=-12))
    out.append(dream(240, 130, 900, 560, inner, k, vw=800, vh=500, wobble=1, t=t))
    rk = e_back(prog(t, T.w(4, 7), T.w(4, 7) + 0.4))
    if rk > 0:  # real life: a small, quiet frame
        real = (backdrop("day", t, w=800, h=500) + person(NOAH, 300, 260, 0.7, t, 13, smile=0.2) + person(LAUREN, 520, 260, 0.7, t, 14, smile=0.3))
        out.append(g(f'<rect x="1330" y="330" width="380" height="240" rx="16" fill="#ffffff"/><svg x="1340" y="340" width="360" height="220" viewBox="0 0 800 500">{real}</svg>',
                     f"translate(1520 450) scale({rk:.3f}) translate(-1520 -450)"))
        hud(kinetic(t, T.w(4, 7), 1520, 650, "REAL LIFE", 56, "#fff"))
    hud(kinetic(t, T.w(4, 3), 700, 905, "ALWAYS MORE DRAMATIC", 84, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540, shake=6 * flash)


def s05_invite(t: float) -> str:
    T = tl()
    ck = prog(t, T.w(5, 3), T.w(5, 3) + 0.5)
    worry = prog(t, T.w(5, 14), T.w(5, 16))
    out = [office(t, "day"), backlight(560, 470, 1.25, "day"),
           person(NOAH, 560, 470, 1.25, t, 6, arms=(20, -110, 20, -110), smile=lerp(0.4, -0.2, worry), worry=worry, gaze=(0.8, 0.2)),
           table_front(800), laptop(560, 790, 1.1, 1.0, back=True)]
    out.append(calendar_card(1060, 200, ck, t, "Meeting with Lauren", "FRIDAY · 4:00", "(no subject)" if t > T.w(5, 14) else ""))
    bell = pulse(t, T.w(5, 3), 0.6)
    if bell > 0:
        out.append(g(f'<path d="M0,-40 C-28,-40 -34,-12 -34,10 L-44,28 L44,28 L34,10 C34,-12 28,-40 0,-40 Z" fill="{GOLD}"/>', f"translate(1700 200) rotate({20 * math.sin(t * 30) * bell:.1f})"))
    hud(kinetic(t, T.w(5, 1), 960, 140, "MONDAY", 80, "#fff", out_t=T.w(5, 11)))
    return camera("".join(out), t, zoom=1.03 + 0.05 * worry, cx=lerp(960, 1100, worry), cy=520)


def s06_two(t: float) -> str:
    T = tl()
    gk = e_out(prog(t, T.w(6, 13), T.w(6, 17)))
    out = [office(t, "golden", clock=17.5), backlight(860, 470, 1.25, "golden")]
    if gk > 0:  # his "second self", doing the other person's work
        out.append(g(person(NOAH, 860 + 360 * gk, 470, 1.25, t, 17, arms=(20, -110, 20, -110), smile=-0.2, worry=0.8), opacity=0.45 * gk))
    out.append(person(NOAH, 860, 470, 1.25, t, 7, arms=(20, -110, 20, -110), smile=-0.1, worry=0.7, gaze=(0, 0.6)))
    out.append(table_front(800))
    for i in range(int(4 + 8 * prog(t, T.w(6, 8), T.w(6, 18)))):  # folders pile up
        out.append(f'<rect x="{420 + (i % 2) * 20}" y="{770 - i * 22}" width="220" height="20" rx="4" fill="{["#f2c46b", "#7fd1ae", "#ff8a8a", "#8ab8ff"][i % 4]}"/>')
    out.append(laptop(1100, 790, 1.0))
    tk = prog(t, T.w(6, 24), T.w(6, 24) + 0.35)
    out.append(say(1450, 260, "It's too much.", tk * (1 - prog(t, T.w(6, 27), T.w(6, 29))), 50, (1100, 330), think=True, fill="#3a2f55", col="#fff"))
    hud(kinetic(t, T.w(6, 9), 960, 140, "TWO MONTHS. TWO PEOPLE'S WORK.", 76, "#fff", out_t=T.w(6, 24)))
    hud(kinetic(t, T.w(6, 27), 960, 905, "HE'S JUST NEVER SAID IT", 72, GOLD))
    return camera("".join(out), t, zoom=1.04, cx=960, cy=520)


def s07_train(t: float) -> str:
    T = tl()
    anger = prog(t, T.w(7, 30), T.w(7, 34) + 0.3)
    out = [train(t, "dusk"), seat(520, 560, "#7a6fa8")]
    talking = talk(t, T.w(7, 11), T.e(7), 2) * 0.6
    out.append(person(NOAH, 520, 520, 1.15, t, 9, arms=(15, -40, 15, -40), smile=lerp(0.1, -0.7, anger), worry=0.3 * (1 - anger),
                      blush=0.35 + 0.6 * anger, mouth_open=talking, gaze=(0.8, -0.5), tilt=-5 * anger))
    lines = [("Lauren, it's too much.", 11, "a"), ('"Everyone\'s busy, Noah."', 17, "b"), ("But I'm doing two jobs!", 20, "a"),
             ('"Then work faster."', 26, "b")]
    inner = [backdrop("day", t, w=800, h=500), person(NOAH, 200, 300, 0.75, t, 11, smile=lerp(0.2, -0.7, anger), blush=0.4 + 0.5 * anger),
             person(LAUREN, 600, 300, 0.75, t, 12, smile=-0.5, worry=0.1, gaze=(-1, 0))]
    cur = [l for l in lines if t >= T.w(7, l[1])]
    if cur:
        txt_, wi, who = cur[-1]
        inner.append(say(250 if who == "a" else 550, 90, txt_, prog(t, T.w(7, wi), T.w(7, wi) + 0.3), 40, (200 if who == "a" else 600, 180), width_chars=20))
    out.append(dream(980, 110, 800, 500, "".join(inner), e_out(prog(t, T.w(7, 4), T.w(7, 6))), tail=(700, 330), wobble=1, t=t))
    if anger > 0:
        for i in range(3):
            ph = (t * 1.5 + i / 3) % 1
            out.append(f'<path d="M{480 + i * 40},{300 - ph * 80:.0f} q10,-20 0,-40" stroke="#ff6b6b" stroke-width="8" fill="none" opacity="{anger * (1 - ph):.2f}"/>')
    hud(kinetic(t, T.w(7, 33), 960, 905, "FURIOUS AT A CONVERSATION THAT HASN'T HAPPENED", 58, GOLD))
    return camera("".join(out), t, zoom=1.03 + 0.06 * anger, cx=900, cy=500, shake=3 * anger)


def s08_night(t: float) -> str:
    T = tl()
    flip = t >= T.w(8, 34)
    out = [bedroom(t, 560, 560, 1.05, dict(smile=-0.1 if not flip else 0.7, worry=0.5 if not flip else 0, gaze=(0.6, -0.7), blink_k=0), hours=1.0)]
    k = e_out(prog(t, T.w(8, 9), T.w(8, 13)))
    said = prog(t, T.w(8, 30), T.w(8, 30) + 0.3)
    no = prog(t, T.w(8, 40), T.w(8, 40) + 0.3)
    give = e_io(prog(t, T.w(8, 20), T.w(8, 24)))
    inner = [backdrop("paper", t, w=800, h=500), f'<rect width="800" height="500" fill="#c8a27a" opacity="0.25"/>',
             person(NOAH, 160, 300, 0.7, t, 11, smile=0.3 if not flip else 0.8, worry=0.5 if not flip else 0, gaze=(1, 0), arms=fist(t) if flip and no > 0 else (8, 4, 8, 4)),
             person(LAUREN, 420, 300, 0.7, t, 12, smile=0.3, gaze=(1, 0)), person(COLLEAGUE, 660, 300, 0.7, t, 13, smile=0.6, gaze=(-1, 0))]
    fx = lerp(420, 660, give) if not flip else lerp(660, 160, e_io(prog(t, T.w(8, 44), T.w(8, 46))))
    inner.append(f'<rect x="{fx - 50:.0f}" y="330" width="100" height="70" rx="6" fill="#f2c46b" stroke="{INK}" stroke-width="4"/>')
    if not flip:
        inner.append(say(200, 80, '"Sure, no problem."', said, 40, (170, 180)))
    else:
        inner.append(say(200, 80, '"No."', no, 54, (170, 180)))
        if t > T.w(8, 45):
            inner.append(SE.star(160, 140, 46 * e_back(prog(t, T.w(8, 45), T.w(8, 45) + 0.4)), GOLD))
    out.append(dream(980, 80, 820, 512, "".join(inner), k, tail=(760, 360), t=t, tint="#f6e6cc"))
    hud(kinetic(t, T.w(8, 2), 960, 905, "1 A.M.", 80, "#fff", out_t=T.w(8, 14)))
    hud(kinetic(t, T.w(8, 16), 1390, 640, "LAST SPRING", 56, GOLD, out_t=T.w(8, 34)))
    hud(kinetic(t, T.w(8, 34), 1390, 640, "REPLAY: THIS TIME HE WINS", 50, GOLD))
    return camera("".join(out), t, zoom=1.03, cx=960, cy=520)


def s09_away(t: float) -> str:
    T = tl()
    out = [backdrop("sunrise", t)]
    days = ["MON", "TUE", "WED", "THU", "FRI"]
    for i, d in enumerate(days):
        k = e_back(prog(t, T.s(9) + i * 0.12, T.s(9) + i * 0.12 + 0.35))
        x = 330 + i * 315
        hl = i == 4
        out.append(g(f'<rect x="-130" y="-150" width="260" height="300" rx="26" fill="{"#ffffff" if not hl else ACCENT}" filter="url(#softshadow)"/>'
                     + txt(0, -60, d, 56, INK if not hl else "#fff", font="Anton", weight=400)
                     + (txt(0, 70, "4:00", 64, "#fff", font="Anton", weight=400) if hl else
                        f'<line x1="-60" y1="40" x2="60" y2="40" stroke="#e0e0e6" stroke-width="10" stroke-linecap="round"/>'
                        + (f'<path d="M-50,-10 L50,90 M50,-10 L-50,90" stroke="{ACCENT}" stroke-width="14" stroke-linecap="round" opacity="0.85"/>' if i == 0 else "")),
                     f"translate({x} {470 + (8 * math.sin(t * 2.5) if hl else 0):.0f}) scale({k:.3f})"))
    nk = prog(t, T.w(9, 7), T.w(9, 7) + 0.4)
    if nk > 0:  # the sticky note to come back to
        out.append(g(f'<rect x="-200" y="-90" width="400" height="180" fill="#ffe66d" filter="url(#softshadow)"/>'
                     + txt(0, 15, '"Sure, no problem."', 42, INK) + f'<circle cx="0" cy="-80" r="16" fill="{ACCENT}"/>',
                     f"translate(960 820) rotate({-4 + 2 * math.sin(t * 2):.1f}) scale({e_back(nk):.3f})"))
    hud(kinetic(t, T.w(9, 4), 960, 170, "STILL FOUR DAYS AWAY", 84, "#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s10_name(t: float) -> str:
    T = tl()
    out = [backdrop("paper", t)]
    k = prog(t, T.s(10) - 0.1, T.s(10) + 0.5)
    out.append(title_card(360, 170, 1200, 300, k, [("IMAGINED INTERACTIONS", 150, ACCENT, 110), ("conversations we play in our heads", 240, INK, 44)]))
    dk = e_back(prog(t, T.w(10, 25), T.w(10, 27) + 0.3))
    if dk > 0:  # the diary, pages flipping, 3 months
        flip = (t * 3) % 1
        out.append(g(f'<rect x="-260" y="-170" width="520" height="340" rx="16" fill="#8a5d3f"/><rect x="-240" y="-155" width="230" height="310" fill="#fffaf0"/>'
                     f'<rect x="10" y="-155" width="230" height="310" fill="#fffaf0"/>'
                     + "".join(f'<line x1="{-220 + (j // 6) * 250}" y1="{-120 + (j % 6) * 48}" x2="{-40 + (j // 6) * 250}" y2="{-120 + (j % 6) * 48}" stroke="#9bb0d8" stroke-width="6"/>' for j in range(12))
                     + f'<path d="M10,-155 Q{10 + 230 * (1 - flip):.0f},{-180 + 30 * flip:.0f} {10 + 230 * (1 - 2 * flip):.0f},-155 L{10 + 230 * (1 - 2 * flip):.0f},155 L10,155 Z" fill="#fff4dc" stroke="#d8c9b0" stroke-width="3"/>',
                     f"translate(700 760) scale({dk * 0.9:.3f})"))
        hud(kinetic(t, T.w(10, 31), 1320, 780, "ALMOST 3 MONTHS", 84, ACCENT, stroke="#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s11_rehearsal(t: float) -> str:
    T = tl()
    out = [backdrop("paper", t)]
    a = T.w(11, 19)
    k = e_out(prog(t, a, a + 1.0))
    cx, cy, r = 560, 560, 260   # gauge: "nearly half" of the diary entries
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#ffffff" filter="url(#softshadow)"/>')
    ang = math.radians(170 * k)  # nearly half of the circle
    x1, y1 = cx + r * math.sin(ang), cy - r * math.cos(ang)
    if k > 0:
        out.append(f'<path d="M{cx},{cy} L{cx},{cy - r} A{r},{r} 0 {1 if ang > math.pi else 0},1 {x1:.1f},{y1:.1f} Z" fill="{ACCENT}"/>')
    for i in range(14):  # the entries
        a2 = math.radians(i / 14 * 360)
        out.append(f'<rect x="{cx + math.sin(a2) * (r + 70) - 22:.0f}" y="{cy - math.cos(a2) * (r + 70) - 28:.0f}" width="44" height="56" rx="6" fill="{ACCENT if i < 6 and k > i / 14 * 2 else "#fffaf0"}" stroke="#c9b9a6" stroke-width="3"/>')
    hud(kinetic(t, T.w(11, 7), 560, 170, "#1 REASON: REHEARSAL", 72, INK, stroke="#fff", out_t=T.w(11, 25)))
    hud(kinetic(t, a, 560, 590, "NEARLY HALF", 70, "#fff", stroke=INK, sw=12))
    tk = e_out(prog(t, T.w(11, 25), T.w(11, 25) + 0.6))
    if tk > 0:  # timeline: most imagined talks come before the real one
        out.append(g(f'<line x1="1060" y1="700" x2="1800" y2="700" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'
                     f'<rect x="1500" y="600" width="20" height="200" rx="10" fill="{ACCENT}"/>'
                     + txt(1510, 860, "the real talk", 36, INK)
                     + "".join(f'<circle cx="{1100 + i * 38 + (i % 3) * 6}" cy="{660 - (i % 4) * 24}" r="16" fill="#2ba59a" opacity="{clamp(tk * 12 - i):.2f}"/>' for i in range(10))
                     + "".join(f'<circle cx="{1580 + i * 60}" cy="{660 - i * 24}" r="16" fill="#2ba59a" opacity="{clamp(tk * 12 - 10 - i):.2f}"/>' for i in range(2))))
        hud(kinetic(t, T.w(11, 31), 1270, 520, "BEFORE", 80, "#2ba59a", stroke="#fff"))
        hud(kinetic(t, T.w(11, 36), 1720, 520, "AFTER", 56, "#8a7f76", stroke="#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s12_versions(t: float) -> str:
    T = tl()
    out = [kitchen(t, "sunrise"), backlight(800, 470, 1.2, "sunrise")]
    talking = talk(t, T.w(12, 8), T.e(12), 5)
    arm_ = (8, 4, 60 + 40 * math.sin(t * 3), -70)
    out.append(person(NOAH, 800, 470, 1.2, t, 12, arms=arm_, smile=0.5, mouth_open=talking, gaze=(0.6, -0.5)))
    out.append(cards_row(t, [1260, 1500, 1740], 300, ["CALM", "I QUIT!", "SHE'S SORRY"], [T.w(12, 9), T.w(12, 15), T.w(12, 22)],
                         ["#9be3c8", "#ff8a8a", "#ffe66d"]))
    hud(kinetic(t, T.w(12, 1), 960, 150, "WEDNESDAY: A VERSION FOR EVERYTHING", 66, "#fff", out_t=T.w(12, 9)))
    return camera("".join(out), t, zoom=1.03, cx=1000, cy=520)


def s13_roommate(t: float) -> str:
    T = tl()
    rk = e_io(prog(t, T.s(13), T.w(13, 3) + 0.3))
    freeze = prog(t, T.w(13, 4), T.w(13, 4) + 0.2)
    out = [kitchen(t, "sunrise"), backlight(800, 470, 1.2, "sunrise")]
    out.append(person(NOAH, 800, 470, 1.2, t, 12, arms=(8, 4, lerp(60, 20, freeze), -70), smile=lerp(0.5, 0.1, freeze), worry=freeze,
                      mouth_open=talk(t, T.s(13) - 1, T.w(13, 4), 5) + 0.3 * talk(t, T.w(13, 9), T.e(13)), blush=0.35 + 0.6 * freeze,
                      gaze=(lerp(0.6, 1, freeze), 0)))
    rx = lerp(2200, 1450, rk)
    out.append(person(ROOMIE, rx, 480 + walk_bob(t, 0 < rk < 1), 1.15, t, 13, smile=0.3, worry=0.5, tilt=-8 * freeze, gaze=(-1, 0),
                      mouth_open=talk(t, T.w(13, 4), T.we(13, 8), 3)))
    out.append(say(1450, 160, '"Who are you talking to?"', prog(t, T.w(13, 4), T.w(13, 4) + 0.3), 46, (1440, 300)))
    out.append(say(560, 200, '"Nobody."', prog(t, T.w(13, 9), T.w(13, 9) + 0.3), 52, (760, 320)))
    return camera("".join(out), t, zoom=1.02 + 0.08 * freeze, cx=1050, cy=500, shake=3 * pulse(t, T.w(13, 4), 0.3))


def s14_email(t: float) -> str:
    T = tl()
    msg = "Hi Lauren, could we move Friday to next week?"
    t0, t1 = T.w(14, 9), T.we(14, 17)
    n = int(len(msg) * prog(t, t0, t1))
    d0 = T.w(14, 31)
    nd = int(len(msg) * e_in(prog(t, d0, d0 + 1.0)))
    typed = msg[: max(0, n - nd)] if t >= d0 else msg[:n]
    out = [backdrop("night", t), particles(t, 30, 14, (0, 0, W, H), col="#a9c4ff", rmax=3, speed=6, opacity=0.4)]
    out.append(f'<circle cx="960" cy="520" r="620" fill="url(#glow)" opacity="0.16"/>')
    out.append(email_ui(460, 160, 1000, 560, typed, (t * 2) % 1 < 0.5, 0.5 + 0.5 * math.sin(t * 6) if T.w(14, 18) <= t < d0 else 0.0))
    ck = e_io(prog(t, T.w(14, 18), T.w(14, 20)))
    cx_, cy_ = lerp(1500, 1350, ck), lerp(900, 670, ck)
    cur = f'<path d="M0,0 L0,52 L14,40 L24,62 L34,57 L24,36 L42,36 Z" fill="#fff" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
    out.append(g(cur, f"translate({cx_ + wob(t, 2, 6) * 4:.0f} {cy_ + wob(t, 3, 6) * 4:.0f})", opacity=1 - prog(t, d0 - 0.2, d0)))
    if T.w(14, 25) <= t < d0:
        hud(kinetic(t, T.w(14, 25), 960, 905, "A FULL MINUTE", 80, GOLD, out_t=d0))
    hud(kinetic(t, T.w(14, 41), 960, 905, "ANOTHER WEEK OF REHEARSING", 76, "#fff"))
    hud(kinetic(t, T.s(14), 960, 110, "THURSDAY NIGHT", 70, "#fff", out_t=T.w(14, 18)))
    return camera("".join(out), t, zoom=1.0 + 0.1 * e_io(prog(t, T.w(14, 18), T.w(14, 28))), cx=lerp(960, 1300, ck), cy=lerp(520, 640, ck))


def s15_belgium(t: float) -> str:
    T = tl()
    stage2 = t >= T.w(15, 26) - 0.2
    out = [backdrop("day" if not stage2 else "teal", t)]
    if not stage2:
        out.append(title_card(160, 140, 640, 260, prog(t, T.w(15, 5), T.w(15, 5) + 0.5), [("STUDY", 100, "#8a7f76", 40), ("BELGIUM", 200, ACCENT, 100)]))
        bored = 0.6
        out.append(backlight(1300, 480, 1.1, "day") + person(SE.STUDENT, 1300, 480, 1.1, t, 15, smile=-0.2, worry=0.2, gaze=(0.2, 0.9), nod=6 * bored, arms=(20, -110, 20, -110)))
        out.append(table_front(810) + laptop(1300, 800, 1.0))
        pk = prog(t, T.w(15, 19), T.w(15, 19) + 0.3)
        out.append(say(1300, 150, "Where was your mind just now?", pk, 46, (1300, 300)))
        ring = pulse(t, T.w(15, 11), 0.7)
        if ring > 0:
            out.append(f'<circle cx="1550" cy="300" r="{40 + 60 * ring:.0f}" fill="none" stroke="{ACCENT}" stroke-width="10" opacity="{ring:.2f}"/>')
    else:
        out.append(backlight(960, 520, 1.1, "teal") + person(SE.STUDENT, 960, 520, 1.1, t, 15, smile=0.3, gaze=(0.9, -0.5)))
        fk = e_out(prog(t, T.w(15, 33), T.w(15, 35) + 0.4))
        out.append(f'<path d="M820,260 L520,260" stroke="#ffffff" stroke-width="16" stroke-linecap="round" opacity="0.5"/>'
                   f'<polygon points="490,260 540,230 540,290" fill="#ffffff" opacity="0.5"/>' + txt(560, 220, "past", 40, "#fff", opacity=0.6))
        out.append(f'<path d="M1100,260 L{1100 + 520 * fk:.0f},260" stroke="{GOLD}" stroke-width="30" stroke-linecap="round"/>'
                   f'<polygon points="{1140 + 520 * fk:.0f},260 {1080 + 520 * fk:.0f},215 {1080 + 520 * fk:.0f},305" fill="{GOLD}"/>')
        hud(kinetic(t, T.w(15, 35), 1450, 170, "FORWARD, INTO THE FUTURE", 60, GOLD))
        ik = prog(t, T.w(15, 45), T.w(15, 46) + 0.4)
        if ik > 0:  # inner speech: words floating around the head
            for i, wd in enumerate(["Friday", "say it", "too much", "plan", "ready"]):
                a = t * 0.6 + i * 1.25
                out.append(txt(960 + math.cos(a) * 320, 420 + math.sin(a) * 130, wd, 40, "#fff", opacity=ik * 0.9))
            hud(kinetic(t, T.w(15, 45), 960, 905, "INNER SPEECH, ABOUT THINGS THAT MATTER", 60, "#fff"))
    return camera("".join(out), t, zoom=1.03, cx=960, cy=540)


def s16_planning(t: float) -> str:
    T = tl()
    out = [backdrop("golden", t), backlight(700, 470, 1.2, "golden"),
           person(NOAH, 700, 470, 1.2, t, 16, arms=(8, 4, 20, -120), smile=0.4, gaze=(0.8, 0))]
    sk = e_back(prog(t, T.w(16, 16), T.w(16, 16) + 0.35))
    if sk > 0:
        out.append(g(f'<rect x="-260" y="-80" width="520" height="160" rx="20" fill="none" stroke="{ACCENT}" stroke-width="14"/>'
                     + txt(0, 34, "PLANNING", 100, ACCENT, font="Anton", weight=400), f"translate(1330 330) rotate(-8) scale({lerp(1.6, 1, sk):.3f})", opacity=min(1, sk)))
    ck = prog(t, T.w(16, 17), T.e(16))
    for i, item in enumerate(["what to say", "when to say it", "what she might say"]):
        k = clamp(ck * 3 - i)
        if k > 0:
            out.append(g(f'<rect x="1080" y="{530 + i * 90}" width="56" height="56" rx="10" fill="#fff"/>'
                         + f'<path d="M1092,{558 + i * 90} l14,14 l24,-28" stroke="#2ba59a" stroke-width="10" fill="none" stroke-linecap="round" opacity="{k:.2f}"/>'
                         + txt(1160, 572 + i * 90, item, 44, "#fff", anchor="start", stroke=INK, sw=8), opacity=min(1, k * 2)))
    hud(kinetic(t, T.w(16, 23), 960, 905, "YOUR MIND TRYING TO GET READY", 76, "#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s17_lines(t: float) -> str:
    T = tl()
    out = [backdrop("plum", t)]
    out.append(backlight(400, 500, 1.0, "plum") + person(NOAH, 400, 500, 1.0, t, 17, smile=0.7, mouth_open=talk(t, T.w(17, 10), T.we(17, 19), 1), gaze=(1, 0)))
    out.append(backlight(1520, 500, 1.0, "plum") + person(LAUREN, 1520, 500, 1.0, t, 18, smile=-0.6, worry=0.1, gaze=(-1, 0)))
    nk = prog(t, T.w(17, 10), T.w(17, 19) + 0.5)
    for i in range(20):  # his twenty lines
        k = e_back(clamp(nk * 20 - i))
        if k > 0:
            x, y = 640 + (i % 5) * 120, 150 + (i // 5) * 95
            out.append(g(f'<rect x="-50" y="-30" width="100" height="60" rx="24" fill="#ffffff"/><rect x="-30" y="-6" width="60" height="10" rx="5" fill="#c9c2d8"/>',
                         f"translate({x} {y}) scale({k:.3f})"))
    lk = prog(t, T.w(17, 20), T.w(17, 22) + 0.3)
    for i in range(2):  # her two lines: always the worst two
        k = e_back(clamp(lk * 2 - i))
        if k > 0:
            out.append(g(f'<rect x="-80" y="-34" width="160" height="68" rx="26" fill="#ff5a5a"/>' + txt(0, 14, "!!", 40, "#fff"),
                         f"translate({1290 + i * 0} {230 + i * 110}) scale({k:.3f}) rotate({wob(t, i, 8) * 4:.1f})"))
    hud(kinetic(t, T.w(17, 17), 880, 600, "20 LINES", 84, "#fff"))
    hud(kinetic(t, T.w(17, 20), 1290, 470, "2 LINES", 64, "#ff8a8a"))
    hud(kinetic(t, T.w(17, 26), 960, 905, "ALWAYS THE WORST TWO", 76, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s18_talking(t: float) -> str:
    T = tl()
    stage2 = t >= T.w(18, 27) - 0.2
    out = [backdrop("paper", t)]
    if not stage2:
        k = e_out(prog(t, T.w(18, 8), T.w(18, 16)))
        sk = e_back(prog(t, T.w(18, 17), T.w(18, 20)))
        out.append(g(say(0, 0, "me, me, me... and me", 1, 64, fill=ACCENT, col="#fff"), f"translate(760 420) scale({e_back(k):.3f})")
                   + g(say(0, 0, "them", 1, 30, fill="#ffffff", col="#8a7f76"), f"translate(1460 430) scale({sk:.3f})"))
        out.append(person(NOAH, 760, 720, 0.7, t, 18, smile=0.6, mouth_open=talk(t, T.w(18, 8), T.we(18, 16), 1), gaze=(1, -0.5))
                   + person(LAUREN, 1460, 720, 0.7, t, 19, smile=0.0, gaze=(-1, -0.5)))
        hud(kinetic(t, T.w(18, 8), 960, 200, "MOST OF THE TALKING: US", 72, INK, stroke="#fff"))
        hud(kinetic(t, T.w(18, 18), 960, 600, "MUCH LESS ROOM FOR THEM", 64, "#8a7f76", stroke="#fff"))
    else:  # conflict-linkage: a chain linking two real fights
        ck = e_out(prog(t, T.w(18, 37), T.w(18, 44)))
        for x, lab in ((430, "fight #1"), (1490, "fight #2")):
            out.append(f'<circle cx="{x}" cy="460" r="150" fill="#ff8a8a"/>')
            out.append(g(scribble(x, 460, 90, t, col="#c2410c"), opacity=0.35) + txt(x, 478, lab, 46, "#fff", stroke=INK, sw=8))
        for i in range(int(9 * ck)):
            x = 620 + i * 85
            out.append(f'<ellipse cx="{x}" cy="460" rx="50" ry="28" fill="none" stroke="#5a4f55" stroke-width="14" transform="rotate({30 if i % 2 else -30} {x} 460)"/>')
        hud(kinetic(t, T.w(18, 45), 960, 230, "CONFLICT-LINKAGE", 110, ACCENT, stroke="#fff"))
        hud(kinetic(t, T.w(18, 37), 960, 700, "KEEPING THE ARGUMENT GOING", 60, INK, stroke="#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s19_loop(t: float) -> str:
    T = tl()
    out = [backdrop("night", t), particles(t, 30, 19, (0, 0, W, H), col="#a9c4ff", rmax=3, speed=8, opacity=0.4)]
    sp = t * 3 * (1 if t < T.w(19, 20) else 0.4)
    out.append(backlight(560, 520, 1.0, "night") + person(NOAH, 560, 520, 1.0, t, 19, smile=-0.5, worry=0.8, gaze=(math.sin(sp), -0.6)))
    for i in range(3):  # the fight going round and round his head
        a = sp + i * 2.09
        out.append(g(SE.say(0, 0, ["again", "and again", "again"][i], 1.0, 36, fill="#ff8a8a", col="#fff"),
                     f"translate({560 + math.cos(a) * 300:.0f} {330 + math.sin(a) * 90:.0f})"))
    rk = prog(t, T.w(19, 20), T.w(19, 21) + 0.4)
    if rk > 0:
        out.append(g(f'<rect x="1080" y="230" width="680" height="170" rx="30" fill="#2ba59a"/>' + txt(1420, 300, "REHEARSING", 56, "#fff", font="Anton", weight=400)
                     + txt(1420, 370, "prepares you", 44, "#fff"), opacity=rk))
    pk = prog(t, T.w(19, 23), T.w(19, 24) + 0.4)
    if pk > 0:
        out.append(g(f'<rect x="1080" y="450" width="680" height="170" rx="30" fill="#e0552b"/>' + txt(1420, 520, "REPLAYING", 56, "#fff", font="Anton", weight=400)
                     + txt(1420, 590, "can keep the fight alive", 44, "#fff"), opacity=pk))
    hud(kinetic(t, T.w(19, 10), 560, 905, "CAUGHT IN IT", 76, "#ff8a8a", out_t=T.w(19, 20)))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s20_friday(t: float) -> str:
    T = tl()
    wk = e_io(prog(t, T.w(20, 7), T.e(20)))
    x = lerp(300, 1000, wk)
    out = [office(t, "golden", clock=16.0, door=True), backlight(x, 480, 1.2, "golden"),
           person(NOAH, x, 480 + walk_bob(t, 0 < wk < 1), 1.2, t, 20, smile=0.2, worry=0.5, gaze=(1, 0),
                  arms=(8 + 12 * math.sin(t * 7.5) * (0 < wk < 1), 4, 8 - 12 * math.sin(t * 7.5) * (0 < wk < 1), 4))]
    out.append(say(x - 40, 120, "Best line: ready.", prog(t, T.w(20, 13), T.w(20, 13) + 0.3), 42, (x, 260), think=True))
    hud(kinetic(t, T.w(20, 0), 960, 150, "HERE'S THE SURPRISING PART", 76, GOLD, out_t=T.w(20, 4)))
    hud(kinetic(t, T.w(20, 4), 960, 150, "FRIDAY, 4:00", 100, "#fff"))
    return camera("".join(out), t, zoom=1.04, cx=lerp(700, 1000, wk), cy=520)


def meeting(t: float, noah: dict, lauren: dict, mood: str = "golden", extra: str = "") -> str:
    return (office(t, mood, clock=16.05) + backlight(560, 470, 1.2, mood) + backlight(1360, 470, 1.2, mood)
            + person(NOAH, 560, 470, 1.2, t, 21, **noah) + person(LAUREN, 1360, 470, 1.2, t, 22, **lauren)
            + table_front(800) + extra)


def s21_first(t: float) -> str:
    T = tl()
    talking = talk(t, T.w(21, 3), T.e(21), 4)
    q = prog(t, T.w(21, 11), T.w(21, 11) + 0.3)
    w = prog(t, T.w(21, 18), T.w(21, 18) + 0.3)
    body = meeting(t, dict(smile=lerp(0.2, 0.0, q), worry=0.3 + 0.5 * w, gaze=(1, 0), mouth_open=0.3 * w),
                   dict(smile=0.3, worry=0.6 + 0.3 * w, mouth_open=talking, gaze=(-1, 0.2), arms=(20, -110, 20, -110)),
                   extra=SE.notepad(1360, 680, 1.0, t, 1.0)
                   + say(1340, 120, "How are you doing with the workload?", q * (1 - w), 44, (1340, 290))
                   + say(1340, 120, "I've been worried I'm giving you too much.", w, 44, (1340, 290)))
    hud(kinetic(t, T.s(21), 960, 905, "LAUREN SPEAKS FIRST", 72, GOLD, out_t=T.w(21, 11)))
    return camera(body, t, zoom=1.04 + 0.1 * w, cx=lerp(960, 1200, w), cy=500)


def s22_nonefit(t: float) -> str:
    T = tl()
    fall = prog(t, T.w(22, 0), T.w(22, 5) + 0.6)
    body = [meeting(t, dict(smile=0.0, worry=0.9, gaze=(0.6, 0.6), mouth_open=0.2), dict(smile=0.3, worry=0.7, gaze=(-1, 0), arms=(20, -110, 20, -110)),
                    extra=SE.notepad(1360, 680, 1.0, t, 1.0))]
    for i in range(20):  # his prepared lines fall away
        f = clamp(fall * 1.6 - i * 0.03)
        if 0 < f < 1:
            x = 300 + (i * 97) % 560
            body.append(g(f'<rect x="-50" y="-30" width="100" height="60" rx="24" fill="#ffffff"/>',
                          f"translate({x + 40 * math.sin(i):.0f} {100 + f * 900:.0f}) rotate({f * (60 if i % 2 else -60):.0f})", opacity=1 - f))
    ik = prog(t, T.w(22, 24), T.w(22, 24) + 0.4)
    if ik > 0:  # what he never imagined: Lauren, nervous, rewriting her list
        rew = (t * 1.2) % 1
        inner = (backdrop("dusk", t, w=800, h=500) + person(LAUREN, 400, 230, 0.8, t, 23, worry=1, smile=-0.2, gaze=(0, 0.8), arms=(20, -110, 20, -110))
                 + f'<rect x="300" y="380" width="200" height="110" rx="8" fill="#fffbe6"/>'
                 + "".join(f'<line x1="320" y1="{405 + k * 26}" x2="{320 + 160 * clamp(rew * 3 - k)}" y2="{405 + k * 26}" stroke="#6b7fb0" stroke-width="5"/>' for k in range(3))
                 + txt(400, 60, "rewritten twice", 40, "#fff", stroke=INK, sw=8))
        body.append(dream(1220, 40, 640, 400, inner, ik, tail=(1360, 260), t=t, tint="#f6e6cc"))
    hud(kinetic(t, T.w(22, 0), 560, 905, "NONE OF HIS 20 LINES FIT", 72, "#fff", out_t=T.w(22, 24)))
    hud(kinetic(t, T.w(22, 28), 960, 905, "SHE WAS NERVOUS TOO", 76, GOLD))
    return camera("".join(body), t, zoom=1.03, cx=960, cy=520)


def s23_truth(t: float) -> str:
    T = tl()
    xk = prog(t, T.w(23, 4), T.w(23, 8))
    tk = prog(t, T.w(23, 9), T.w(23, 9) + 0.3)
    body = meeting(t, dict(smile=0.2 + 0.3 * tk, worry=0.4, gaze=(1, 0), mouth_open=talk(t, T.w(23, 9), T.e(23), 7), arms=(8, 4, 30, -90)),
                   dict(smile=0.4, worry=0.4, gaze=(-1, 0), arms=(20, -110, 20, -110)), extra=SE.notepad(1360, 680, 1.0, t, 1.0))
    sk = prog(t, T.w(23, 5), T.w(23, 5) + 0.3)
    strike = f'<line x1="-230" y1="0" x2="{-230 + 460 * xk:.0f}" y2="0" stroke="{ACCENT}" stroke-width="12" stroke-linecap="round"/>' if xk > 0 else ""
    note = g(say(0, 0, '"Sure, no problem."', 1, 46, fill="#ffe66d") + strike, f"translate(560 160) rotate(-3)", opacity=sk * (1 - prog(t, T.w(23, 9), T.w(23, 10))))
    body += note + say(600, 160, '"It\'s too much."', tk, 60, (580, 300))
    hud(kinetic(t, T.w(23, 12), 960, 905, "THE TRUTH", 90, GOLD))
    return camera(body, t, zoom=1.06, cx=820, cy=480)


def s24_talk(t: float) -> str:
    T = tl()
    mk = e_io(prog(t, T.w(24, 5), T.w(24, 10)))
    body = meeting(t, dict(smile=0.8, gaze=(1, 0), mouth_open=talk(t, T.s(24), T.w(24, 5), 2), happy_eyes=prog(t, T.w(24, 11), T.w(24, 13))),
                   dict(smile=0.8, gaze=(-1, 0), mouth_open=talk(t, T.s(24), T.w(24, 5), 4), arms=(20, -110, 20, -110)), mood="sunrise")
    clock = 16.05 + 0.33 * prog(t, T.s(24), T.w(24, 5))
    body += f'<rect x="1150" y="130" width="140" height="140" fill="{MOODS["sunrise"]["bottom"]}"/>' + wall_clock(1220, 200, 62, clock)
    fx = lerp(560, 2200, mk)  # the project folder slides off to someone else
    body += f'<rect x="{fx - 80:.0f}" y="730" width="160" height="60" rx="8" fill="#f2c46b" stroke="{INK}" stroke-width="4"/>' + txt(fx, 772, "PROJECT", 28, INK)
    hud(kinetic(t, T.w(24, 3), 960, 150, "20 MINUTES", 80, "#fff", out_t=T.w(24, 11)))
    hud(kinetic(t, T.w(24, 12), 960, 905, "THE EASIEST HARD CONVERSATION", 76, GOLD))
    return camera(body, t, zoom=1.03, cx=960, cy=520)


def s25_worries(t: float) -> str:
    T = tl()
    out = [backdrop("paper", t)]
    out.append(f'<path d="M140,520 L840,520" stroke="{INK}" stroke-width="6"/>')
    hk = e_out(prog(t, T.w(25, 0), T.w(25, 10)))
    out.append(g(dream(160, 230, 420, 260, backdrop("dusk", t, w=800, h=500) + f'<polyline points="500,0 460,120 520,120 460,260" stroke="{GOLD}" stroke-width="16" fill="none"/>', 1.0, t=t)
                 + txt(370, 580, "the movie in our head", 36, INK), opacity=hk))
    out.append(g(f'<rect x="1340" y="300" width="420" height="200" rx="16" fill="#cfe8ff"/>' + txt(1550, 580, "real life", 36, INK), opacity=hk))
    out.append(g(f'<path d="M640,400 L1290,400" stroke="{ACCENT}" stroke-width="10" stroke-dasharray="20 14"/>' + txt(965, 370, "THE GAP", 48, ACCENT, font="Anton", weight=400), opacity=prog(t, T.w(25, 1), T.w(25, 2))))
    sk = prog(t, T.w(25, 18), T.w(25, 18) + 0.5)
    if sk > 0:  # the worry study: ten days of written worries
        out = [backdrop("paper", t)]
        out.append(title_card(200, 120, 640, 240, sk, [("SMALL STUDY", 90, "#8a7f76", 40), ("WORRIES, 10 DAYS", 180, ACCENT, 70)]))
        wk = prog(t, T.w(25, 31), T.w(25, 37) + 0.4)
        for i in range(10):
            k = e_back(clamp(wk * 10 - i))
            if k > 0:
                out.append(g(f'<rect x="-90" y="-55" width="180" height="110" rx="10" fill="#ffe66d" filter="url(#softshadow)"/>'
                             + "".join(f'<line x1="-60" y1="{-20 + j * 22}" x2="60" y2="{-20 + j * 22}" stroke="#c9a640" stroke-width="5"/>' for j in range(3)),
                             f"translate({1020 + (i % 5) * 170} {300 + (i // 5) * 160}) rotate({(-4, 3, -2, 5, -3)[i % 5]}) scale({k:.3f})"))
        gk = prog(t, T.w(25, 44), T.w(25, 44) + 0.3)
        if gk > 0:
            hud(kinetic(t, T.w(25, 44), 700, 640, "TAKE A GUESS", 84, INK, stroke="#fff"))
            hud(kinetic(t, T.w(25, 47), 560, 800, "HALF?", 90, ACCENT, stroke="#fff"))
            hud(kinetic(t, T.w(25, 48), 960, 800, "A QUARTER?", 90, "#2ba59a", stroke="#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s26_nine(t: float) -> str:
    T = tl()
    out = [backdrop("sunrise", t), particles(t, 30, 26, (0, 0, W, H), col="#fff1c4", rmax=5, speed=16, opacity=0.5)]
    gone = prog(t, T.w(26, 6), T.w(26, 11) + 0.6)
    for i in range(10):
        f = clamp(gone * 1.4 - i * 0.04) if i < 9 else 0.0
        if f >= 1:
            continue
        x, y = 560 + (i % 5) * 200, 330 + (i // 5) * 220
        if i == 9:
            x, y = 1360, 550
        dy = -f * 500
        out.append(g(f'<rect x="-90" y="-60" width="180" height="120" rx="12" fill="#ffe66d" filter="url(#softshadow)"/>'
                     + "".join(f'<line x1="-60" y1="{-22 + j * 22}" x2="60" y2="{-22 + j * 22}" stroke="#c9a640" stroke-width="5"/>' for j in range(3)),
                     f"translate({x} {y + dy:.0f}) rotate({f * 40 * (1 if i % 2 else -1):.0f}) scale({1 - 0.5 * f:.3f})", opacity=1 - f))
    hud(kinetic(t, T.w(26, 5), 760, 200, "ABOUT 9 IN 10 NEVER CAME TRUE", 72, "#fff"))
    bk = prog(t, T.w(26, 18), T.w(26, 20) + 0.4)
    if bk > 0:  # of the few that did: almost a third turned out better
        out.append(g(SE.star(1360, 420, 70 * e_back(bk), GOLD) + f'<circle cx="1360" cy="550" r="{150 + 10 * math.sin(t * 3):.0f}" fill="url(#glow)" opacity="0.6"/>', opacity=bk))
        hud(kinetic(t, T.w(26, 18), 1360, 800, "ALMOST 1/3 OF THE REST:", 54, "#fff"))
        hud(kinetic(t, T.w(26, 23), 1360, 890, "BETTER THAN EXPECTED", 64, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s27_cta(t: float) -> str:
    T = tl()
    out = [backdrop("golden", t), particles(t, 30, 27, (0, 0, W, H), col="#fff1c4", rmax=5, speed=20, opacity=0.6)]
    shots = [(NOAH, "teal"), (MAYA, "sunrise"), (SE.DEV, "plum")]
    for i, (p, mood) in enumerate(shots):
        k = prog(t, T.s(27) + i * 0.25, T.s(27) + i * 0.25 + 0.5)
        x = 420 + i * 540
        tf, bg = card(x - 220, 260, 440, 480, k, rot=(-3, 2, -2)[i])
        out.append(g(f'<svg x="0" y="0" width="{W}" height="{H}"><clipPath id="cf{i}"><rect x="{x - 200}" y="280" width="400" height="380" rx="18"/></clipPath></svg>' + bg
                     + g(f'<rect x="{x - 200}" y="280" width="400" height="380" rx="18" fill="{MOODS[mood]["bottom"]}"/>' + person(p, x, 420, 0.8, t, 120 + i, smile=0.8, arms=None),
                         extra=f' clip-path="url(#cf{i})"'), tf))
    hud(kinetic(t, T.w(27, 10), 860, 905, "STORIES LIKE THIS ONE", 84, "#fff"))
    hud(subscribe_button(t, T.w(27, 11)))
    return camera("".join(out), t, zoom=1.02 + 0.03 * math.sin(t * 0.5), cx=960, cy=540)


def s28_limits(t: float) -> str:
    T = tl()
    out = [backdrop("paper", t)]
    items = [("Small studies, mostly college students", T.w(28, 5)), ("Based on what people wrote down", T.w(28, 13)),
             ("Worry study: people with an anxiety disorder", T.w(28, 25)), ("Not tested: does rehearsing help?", T.w(28, 45))]
    for i, (s, a) in enumerate(items):
        k = e_out(prog(t, a, a + 0.5))
        if k > 0:
            y = 260 + i * 150
            out.append(g(f'<rect x="300" y="{y - 60}" width="1320" height="120" rx="24" fill="#ffffff" filter="url(#softshadow)"/>'
                         f'<circle cx="370" cy="{y}" r="34" fill="{ACCENT}"/>' + txt(370, y + 16, "!", 46, "#fff")
                         + txt(440, y + 16, s, 46, INK, anchor="start"), f"translate({(1 - k) * 80:.0f} 0)", opacity=k))
    hud(kinetic(t, T.w(28, 0), 960, 130, "A FEW HONEST LIMITS", 84, INK, stroke="#fff"))
    return camera("".join(out), t, zoom=1.0, cx=960, cy=540)


def s29_three(t: float) -> str:
    T = tl()
    out = [backdrop("sunrise", t), backlight(420, 500, 1.1, "sunrise"),
           person(NOAH, 420, 500, 1.1, t, 130, arms=(8, 4, 20, -150), smile=0.4, gaze=(0.6, -0.5), tilt=-5)]
    for i in range(3):
        k = e_back(prog(t, T.w(29, 13) + i * 0.25, T.w(29, 13) + i * 0.25 + 0.4))
        if k > 0:
            x = 980 + i * 300
            out.append(g('<circle cx="0" cy="0" r="110" fill="#ffffff" filter="url(#softshadow)"/>' + txt(0, 46, str(i + 1), 130, ACCENT, font="Anton", weight=400),
                         f"translate({x} {520 + 12 * math.sin(t * 2 + i):.0f}) scale({k:.3f})"))
    hud(kinetic(t, T.w(29, 13), 1280, 220, "THREE SMALL THINGS", 84, "#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s30_tip1(t: float) -> str:
    T = tl()
    out = [backdrop("teal", t)]
    step = e_io(prog(t, T.w(30, 29), T.w(30, 33)))
    rk = prog(t, T.w(30, 18), T.w(30, 18) + 0.4)
    rx = 1300
    out.append(g(f'<ellipse cx="{rx}" cy="830" rx="330" ry="80" fill="none" stroke="#ff8a8a" stroke-width="16" stroke-dasharray="30 18" transform="rotate(0)"/>'
                 + txt(rx, 960, "ROUND 12", 60, "#ff8a8a", font="Anton", weight=400), opacity=rk))
    x = lerp(rx, 1800, step) if rk > 0 else 560
    out.append(backlight(x, 470, 1.1, "teal") + person(NOAH, x, 470 + walk_bob(t, 0 < step < 1), 1.1, t, 31, smile=lerp(-0.2, 0.7, step), worry=0.5 * (1 - step), gaze=(0.6, 0)))
    if rk <= 0:
        out.append(cards_row(t, [1150, 1550], 360, ["REHEARSING →", "← REPLAYING"], [T.w(30, 4), T.w(30, 6)], ["#9be3c8", "#ff8a8a"]))
    hud(tip_banner(t, T.s(30), "1", "Rehearsing or replaying?"))
    hud(kinetic(t, T.w(30, 29), 960, 905, "YOU'RE ALLOWED TO STEP OUT", 76, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s31_tip2(t: float) -> str:
    T = tl()
    out = [backdrop("sunrise", t), backlight(420, 520, 1.1, "sunrise"), person(NOAH, 420, 520, 1.1, t, 32, smile=0.5, gaze=(0.8, -0.4))]
    moods = [(T.s(31), dict(smile=-0.7, worry=0.0), "worst line"), (T.w(31, 21), dict(smile=0.0, worry=0.4, nod=10), "tired"),
             (T.w(31, 23), dict(smile=-0.1, worry=1.0), "nervous"), (T.w(31, 25), dict(smile=0.9, happy_eyes=0.6), "on your side")]
    cur = [m for m in moods if t >= m[0]][-1] if t >= moods[0][0] else moods[0]
    inner = backdrop("day", t, w=800, h=500) + person(LAUREN, 400, 250, 0.8, t, 33, **cur[1]) + txt(400, 470, cur[2], 44, "#fff", stroke=INK, sw=9)
    out.append(dream(900, 140, 820, 512, inner, e_out(prog(t, T.s(31), T.s(31) + 0.5)), tail=(620, 380), t=t, wobble=1))
    hud(tip_banner(t, T.s(31), "2", "Give them better lines"))
    hud(kinetic(t, T.w(31, 30), 960, 905, "MIGHT BE CLOSER TO THE TRUTH", 72, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s32_tip3(t: float) -> str:
    T = tl()
    out = [backdrop("golden", t), table_front(760)]
    wk = prog(t, T.w(32, 1), T.w(32, 8))
    out.append(f'<rect x="560" y="300" width="800" height="440" rx="14" fill="#fffbe6" filter="url(#softshadow)" transform="rotate(-2 960 520)"/>')
    for k in range(6):
        out.append(f'<line x1="610" y1="{400 + k * 60}" x2="1310" y2="{400 + k * 60}" stroke="#e8d9b5" stroke-width="4"/>')
    line = "It's too much for one person."
    n = int(len(line) * wk)
    out.append(txt(640, 470, line[:n], 54, "#2b4a8a", anchor="start", font="Nunito", weight=800))
    sk = prog(t, T.w(32, 9), T.w(32, 12))  # the whole speech: crossed out
    if sk > 0:
        for k in range(3):
            out.append(f'<line x1="640" y1="{580 + k * 50}" x2="{640 + 600 * clamp(sk * 3 - k)}" y2="{580 + k * 50}" stroke="#c9b9a6" stroke-width="16" stroke-linecap="round"/>')
    hk = pulse(t, T.w(32, 13), 1.2)
    if hk > 0:
        out.append(f'<rect x="630" y="420" width="{text_w(line, 54) * 0.95:.0f}" height="70" rx="10" fill="{GOLD}" opacity="{0.4 * hk:.2f}"/>')
    hud(tip_banner(t, T.s(32), "3", "Write down the one line"))
    hud(kinetic(t, T.w(32, 27), 960, 905, "THE OTHER PERSON GETS TO TALK TOO", 66, "#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=520)


def s33_pro(t: float) -> str:
    T = tl()
    out = [backdrop("sunrise", t), plant(1700, 700, 1.0, t),
           backlight(620, 470, 1.15, "sunrise"), person(NOAH, 620, 470, 1.15, t, 34, smile=0.3, worry=0.4, gaze=(1, 0), mouth_open=talk(t, T.s(33), T.w(33, 18), 2) * 0.5),
           backlight(1300, 470, 1.15, "sunrise"), person(COUNSELOR, 1300, 470, 1.15, t, 35, smile=0.6, gaze=(-1, 0)), table_front(800, "#a86f4a")]
    out.append(mug(900, 780, 0.9) + steam(t, 900, 730, 0.8) + mug(1050, 780, 0.9))
    hud(kinetic(t, T.w(33, 24), 960, 150, "YOU DON'T HAVE TO SORT IT OUT ALONE", 66, "#fff"))
    return camera("".join(out), t, zoom=1.03, cx=960, cy=520)


def s34_saturday(t: float) -> str:
    T = tl()
    k = e_out(prog(t, T.w(34, 9), T.w(34, 11) + 0.4))
    talking = talk(t, T.w(34, 9), T.e(34) + 0.3, 1)
    out = [shower(t, 560, 560, 1.5, "golden", dict(smile=0.4, mouth_open=talking, gaze=(0.7, -0.4)), arms=fist(t) if k > 0.5 else (8, 4, 8, 4))]
    inner = mini_two(t, dict(smile=0.8, arms=fist(t)), dict(smile=-0.5, worry=0.6), "day", "About that rent...", "", prog(t, T.w(34, 14), T.w(34, 14) + 0.3), other=LANDLORD)
    out.append(dream(1000, 120, 760, 475, inner, k, tail=(760, 380), wobble=1, t=t))
    hud(kinetic(t, T.w(34, 1), 960, 905, "SATURDAY MORNING", 76, "#fff", out_t=T.w(34, 9)))
    hud(kinetic(t, T.w(34, 15), 1380, 680, "THE LANDLORD THIS TIME", 56, GOLD))
    return camera("".join(out), t, zoom=1.03, cx=960, cy=540)


def s35_kinder(t: float) -> str:
    T = tl()
    laugh = prog(t, T.w(35, 1), T.w(35, 1) + 0.3)
    pop = prog(t, T.w(35, 3), T.w(35, 5))
    face = dict(smile=lerp(0.4, 1.0, laugh), happy_eyes=laugh, mouth_open=0.5 * laugh * abs(math.sin(t * 9)) * (1 - prog(t, T.w(35, 6), T.w(35, 8))), gaze=(0.3, -0.2))
    out = [shower(t, 760, 560, 1.5, "golden", face)]
    inner = mini_two(t, dict(smile=0.8), dict(smile=-0.5, worry=0.6), "day", other=LANDLORD)
    out.append(dream(1150, 120, 640, 400, inner, 1.0, t=t, pop=pop))
    out.append(burst(1470, 320, t, T.w(35, 3)))
    hud(kinetic(t, T.w(35, 9), 960, 150, "THE REAL CONVERSATION IS OFTEN KINDER", 66, GOLD))
    return camera("".join(out), t, zoom=1.04, cx=900, cy=520)


def s36_end(t: float) -> str:
    T = tl()
    out = [backdrop("golden", t), particles(t, 30, 36, (0, 0, W, H), col="#fff1c4", rmax=5, speed=16, opacity=0.5)]
    out.append(backlight(360, 470, 1.0, "golden") + person(MAYA, 360, 470, 1.0, t, 180, smile=0.6, worry=0.4, stain_k=1, arms=(8, 4, 150, 170 + 25 * math.sin(t * 8)), gaze=(0.6, 0)))
    k = e_back(prog(t, T.s(36), T.s(36) + 0.5))
    # space for YouTube's end-screen video element (the owner adds it in Studio)
    out.append(g('<rect x="900" y="230" width="880" height="495" rx="26" fill="#ffffff" opacity="0.35" stroke="#ffffff" stroke-width="8" stroke-dasharray="26 16"/>',
                 f"translate(1340 478) scale({k:.3f}) translate(-1340 -478)"))
    hud(kinetic(t, T.w(36, 0), 1340, 170, "MAYA'S STORY", 70, "#fff"))
    ak = prog(t, T.w(36, 16), T.w(36, 16) + 0.4)
    if ak > 0:
        yy = 800 + 8 * math.sin(t * 6)
        out.append(f'<path d="M640,{yy:.0f} L860,{yy:.0f}" stroke="#fff" stroke-width="14" stroke-linecap="round" opacity="{ak:.2f}"/>'
                   f'<polygon points="890,{yy:.0f} 850,{yy - 25:.0f} 850,{yy + 25:.0f}" fill="#fff" opacity="{ak:.2f}"/>')
    out.append(txt(960, 1045, "The Human Side · Psychology Stories", 30, "#ffffff", weight=800, opacity=0.9))
    return camera("".join(out), t, zoom=1.0, cx=960, cy=540)


# ======================================================================== compositor
SCENES = [  # (scene, transition in, warmth, light leak)
    (s00_shower, "cut", 0.3, 0.3), (s01_never, "cut", 0.1, 0.0), (s02_why, "flash", 0.0, 0.0), (s03_you, "zoom", 0.2, 0.2),
    (s04_dramatic, "flash", -0.1, 0.0), (s05_invite, "whip", 0.3, 0.2), (s06_two, "cut", 0.4, 0.3), (s07_train, "zoom", 0.2, 0.2),
    (s08_night, "fade", -0.1, 0.0), (s09_away, "whip", 0.4, 0.3), (s10_name, "flash", 0.2, 0.2), (s11_rehearsal, "whip", 0.2, 0.0),
    (s12_versions, "zoom", 0.5, 0.4), (s13_roommate, "cut", 0.5, 0.4), (s14_email, "whip", -0.1, 0.0), (s15_belgium, "flash", 0.2, 0.2),
    (s16_planning, "whip", 0.5, 0.4), (s17_lines, "zoom", 0.1, 0.0), (s18_talking, "whip", 0.2, 0.0), (s19_loop, "fade", -0.1, 0.0),
    (s20_friday, "flash", 0.5, 0.4), (s21_first, "cut", 0.5, 0.4), (s22_nonefit, "cut", 0.4, 0.3), (s23_truth, "zoom", 0.5, 0.4),
    (s24_talk, "cut", 0.6, 0.5), (s25_worries, "whip", 0.2, 0.0), (s26_nine, "flash", 0.5, 0.4), (s27_cta, "zoom", 0.6, 0.5),
    (s28_limits, "whip", 0.2, 0.0), (s29_three, "whip", 0.5, 0.4), (s30_tip1, "whip", 0.3, 0.2), (s31_tip2, "whip", 0.5, 0.4),
    (s32_tip3, "whip", 0.6, 0.5), (s33_pro, "fade", 0.4, 0.2), (s34_saturday, "flash", 0.5, 0.4), (s35_kinder, "cut", 0.6, 0.5),
    (s36_end, "fade", 0.7, 0.6),
]
TRANS = {"cut": 0.0, "flash": 0.22, "whip": 0.3, "zoom": 0.35, "fade": 0.45}
CAP_Y, CAP_SIZE = 1046, 44


def starts() -> list[float]:
    T = tl()
    return [0.0] + [T.s(i) - 0.15 for i in range(1, len(SCENES))]


def frame(t: float) -> str:
    T = tl()
    st = starts()
    i = max(k for k, s in enumerate(st) if s <= t)
    fn, trans, warm, leak = SCENES[i]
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
    out = [body, grade(t, warm, 0.8, leak), captions(t, T.groups, KEYWORDS, y=CAP_Y, size=CAP_SIZE)]
    fo = prog(t, T.duration - 0.6, T.duration)
    if fo > 0:
        out.append(f'<rect width="{W}" height="{H}" fill="#000" opacity="{fo:.2f}"/>')
    return doc("".join(out))


# ======================================================================== sound
def sound_events() -> list[tuple[float, str, float]]:
    T = tl()
    st = starts()
    ev = [(0.0, "sparkle", 0.6), (T.w(0, 7), "hit", 0.8), (T.w(1, 1), "pop", 1.0), (T.w(1, 1) + 0.05, "hit", 0.7),
          (T.w(2, 9), "whoosh", 0.6), (T.w(2, 15), "rewind", 0.7), (T.w(4, 5), "hit", 1.0), (T.w(5, 3), "buzz", 0.9),
          (T.w(6, 24), "heartbeat", 0.7), (T.w(7, 17), "pop", 0.5), (T.w(7, 26), "pop", 0.5), (T.w(7, 34), "hit", 0.8),
          (T.w(8, 9), "riser", 0.5), (T.w(8, 34), "rewind", 0.9), (T.w(8, 40), "hit", 0.9), (T.w(8, 45), "sparkle", 0.9),
          (T.w(9, 7), "pop", 0.7), (T.w(10, 6), "hit", 0.8), (T.w(11, 19), "riser", 0.5), (T.w(11, 31), "pop", 0.6),
          (T.w(12, 9), "pop", 0.6), (T.w(12, 15), "pop", 0.6), (T.w(12, 22), "pop", 0.6), (T.w(13, 4), "hit", 0.9),
          (T.w(14, 31), "back", 0.8), (T.w(15, 11), "buzz", 0.8), (T.w(15, 35), "whoosh", 0.8), (T.w(16, 16), "hit", 1.0),
          (T.w(17, 20), "pop", 0.8), (T.w(18, 45), "hit", 0.9), (T.w(19, 20), "sparkle", 0.6), (T.w(21, 18), "heartbeat", 0.9),
          (T.w(22, 0), "whoosh", 0.7), (T.w(23, 9), "hit", 0.8), (T.w(24, 12), "sparkle", 1.0), (T.w(25, 44), "riser", 0.5),
          (T.w(26, 6), "whoosh", 0.8), (T.w(26, 18), "sparkle", 1.0), (T.w(27, 11) + 1.3, "pop", 0.9), (T.w(27, 11) + 1.3, "sparkle", 0.6),
          (T.w(32, 13), "sparkle", 0.7), (T.w(35, 3), "pop", 1.0), (T.w(35, 9), "sparkle", 0.9)]
    for i, (_, trans, *_r) in enumerate(SCENES):
        if i and trans in ("whip", "zoom"):
            ev.append((st[i], "whoosh", 0.6))
    a, b = T.w(14, 9), T.we(14, 17)
    for k in range(0, 46, 2):
        ev.append((a + (b - a) * k / 46, "tap", 0.5))
    for i in range(int(20)):
        ev.append((T.w(17, 10) + (T.w(17, 19) + 0.5 - T.w(17, 10)) * i / 20, "tap", 0.3))
    return ev


def build_audio(out_wav: Path) -> Path:
    T = tl()
    narr = read_wav(NARRATION)
    music = music_bed(T.duration, [(0, "lift"), (T.s(1), "quiet"), (T.s(5), "tense"), (T.s(10), "lift"), (T.s(12), "warm"),
                                   (T.s(14), "quiet"), (T.s(15), "lift"), (T.s(19), "tense"), (T.s(20), "quiet"), (T.s(23), "warm"),
                                   (T.s(25), "lift"), (T.s(28), "quiet"), (T.s(29), "warm"), (T.s(33), "quiet"), (T.s(34), "warm"),
                                   (T.s(36), "end")])
    return write_wav(out_wav, mix(narr, music, sound_events(), music_gain=0.42, duck=0.4))


# ======================================================================== main
def sheet_times() -> list[float]:
    st = starts() + [tl().duration]
    return [st[i] + (st[i + 1] - st[i]) * f for i in range(len(SCENES)) for f in (0.35, 0.85)]


def scene_cuts() -> list[tuple[float, str]]:
    import inspect
    st = starts() + [tl().duration]
    src = Path(__file__).read_text(encoding="utf-8")
    shared = src.split("# ======================================================================== scenes")[0]
    se_shared = Path(SE.__file__).read_text(encoding="utf-8").split("# ======================================================================== scenes")[0]
    common = (inspect.getsource(frame), repr(TRANS), sorted(KEYWORDS), MANIFEST.read_bytes(), END_HOLD, CAP_Y, CAP_SIZE,
              inspect.getsource(meeting), se_shared)
    cuts = []
    for i, row in enumerate(SCENES):
        prev = inspect.getsource(SCENES[i - 1][0]) if i else ""
        cuts.append((st[i], scene_key(shared, common, inspect.getsource(row[0]), repr(row[1:]), prev, st[i:i + 2])))
    return cuts


def next_export(ex: Path) -> Path:
    k = 1
    while (ex / f"{VID}_animated_v{k}_16x9.mp4").exists():
        k += 1
    return ex / f"{VID}_animated_v{k}_16x9.mp4"


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sheet"
    vis = P / "visuals"
    vis.mkdir(parents=True, exist_ok=True)
    if cmd == "sheet":
        print(still(frame, sheet_times(), vis / "contact_sheet_animated.png", cols=8, scale=0.16))
    elif cmd == "frame":
        tt = [float(x) for x in sys.argv[2:]]
        print(still(frame, tt, vis / "frames_animated.png", cols=min(3, len(tt)), scale=0.4))
    elif cmd == "render":
        import subprocess
        ex = P / "exports"
        ex.mkdir(parents=True, exist_ok=True)
        silent, stats = render_scenes(frame, scene_cuts(), tl().duration, ex / "_silent_animated_16x9.mp4", ex / "_cache_animated_16x9", workers=4)
        print("scenes:", stats)
        final = master(silent, build_audio(ex / "_mix_animated.wav"), next_export(ex))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(final), "-vf", "scale=1280:720", "-c:v", "libx264", "-crf", "25",
                        "-preset", "medium", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                        str(final.with_name(final.stem.replace("_16x9", "") + "_preview_720p.mp4"))], check=True)
        print(final)
