"""Video 9 'Why Positive Thinking Doesn't Work (And What Does)', re-made as a fully animated 16:9 video before release
(owner 2026-12-13: "۱.۱۰ خوبه، ضبط کن و انیمیشنیش کن"). Script v004 (no researcher names in the narration), tempo 1.10.

Run:
  python stories/positive_thinking_animated.py sheet         -> visuals/contact_sheet_animated.png
  python stories/positive_thinking_animated.py frame 12.3 40 -> visuals/frames_animated.png
  python stories/positive_thinking_animated.py render        -> exports/positive-thinking_animated_v1_16x9.mp4 (+ 720p preview)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules import motion_short as M  # noqa: E402
from stories import spotlight_effect_animated as SE  # noqa: E402

M.set_canvas("16:9")
from modules.motion_short import (ACCENT, GOLD, INK, MOODS, Look, backdrop, backlight, camera, captions, clamp, doc,  # noqa: E402
                                  e_back, e_in, e_io, e_out, g, grade, heart_path, kinetic, lerp, master, mix, music_bed,
                                  particles, prog, pulse, read_wav, render_scenes, scene_key, still, text_w, txt, wob,
                                  write_wav)
from stories.adhd_just_focus_animated import TL, label, phone, sticky  # noqa: E402
from stories.fake_scenarios_animated import burst, cards_row, dream, kitchen, tip_banner, title_card  # noqa: E402
from stories.spotlight_effect_animated import (card, hud, mug, person, plant, run_scene, say, steam, table_front, talk,  # noqa: E402
                                               walk_bob, wall_clock, window)

W, H = M.W, M.H
ROOT = Path(__file__).resolve().parent.parent
VID = "positive-thinking"
P = ROOT / "data" / "projects" / VID
MANIFEST = P / "audio" / "manifest.json"
NARRATION = P / "audio" / "narration_anim.wav"
END_HOLD = 1.2

NORA = Look("#1f9fb8", "#e8b896", "#5a3a22", "long")
JESS = Look("#e0607e", "#9a6444", "#1f1611", "curly")
STRANGER = Look("#8aa37b", "#f1c9a5", "#a0522d", "short")
LENA = Look("#e86a92", "#e9b48f", "#3b2418", "bun")
CROWD = [Look("#d9a441", "#f1c9a5", "#6b4a2b", "long"), Look("#5b6b8c", "#c68a5e", "#1f1611", "short"),
         Look("#c9736b", "#e3b48c", "#3b2418", "bun"), Look("#7a6fa8", "#8d5a3b", "#1c1410", "curly")]
KEYWORDS = {"two", "years,", "head.", "bakery.", "wonderful.", "desk.", "positive,", "surprising", "feeling.", "sentence",
            "\"if.\"", "started.", "logo.", "bread", "happy.", "soon.\"", "\"soon\"", "lazy.", "never", "touches?", "fewer",
            "less", "money.", "brighter", "fantasy,", "done.", "hope.", "now,", "twist.", "problem.", "energized", "down.",
            "taste", "win.", "relaxes,", "café", "planning", "stings.", "further.", "three", "outcome.", "obstacle",
            "inside", "matters.", "\"not", "yet.\"", "plan.", "halves:", "\"if", "then", "once,", "sixty", "percent",
            "easy.", "harder.", "phone,", "fear.", "note.", "decided.", "flour.", "limits.", "dream.", "starting", "honest,",
            "kind", "specific", "loaves.", "good.\"", "\"if.\"", "here."}


_T: TL | None = None


def tl() -> TL:
    global _T
    if _T is None:
        import stories.adhd_just_focus_animated as A
        A.MANIFEST = MANIFEST  # TL reads the module-level manifest path
        _T = A.TL()
    return _T


# ======================================================================== drawing helpers
def loaf(x, y, s=1.0, rot=0.0) -> str:
    return g(f'<ellipse cx="0" cy="0" rx="70" ry="40" fill="#d98b3a"/><ellipse cx="0" cy="-8" rx="60" ry="28" fill="#eaa557"/>'
             + "".join(f'<path d="M{-36 + k * 24},-22 q10,12 0,26" stroke="#b86a24" stroke-width="6" fill="none" stroke-linecap="round"/>' for k in range(4)),
             f"translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.3f})")


def bakery(t: float, name: str = "NORA'S", line_k: float = 0.0, glow: float = 1.0) -> str:
    """Dream bakery in an 800x500 viewBox: striped awning, warm window with loaves, steam, a line out the door."""
    out = [backdrop("sunrise", t, w=800, h=500), '<rect y="400" width="800" height="100" fill="#c98a5a"/>',
           '<rect x="150" y="120" width="500" height="290" fill="#fff1dc"/>']
    for k in range(10):
        out.append(f'<path d="M{150 + k * 50},120 l50,0 l-4,56 q-21,18 -42,0 Z" fill="{"#E0552B" if k % 2 == 0 else "#ffffff"}"/>')
    out.append(f'<rect x="230" y="70" width="340" height="56" rx="12" fill="#3a2f55"/>' + txt(400, 112, name, 40, GOLD, font="Anton", weight=400))
    out.append(f'<rect x="190" y="200" width="250" height="160" rx="10" fill="#ffd27e" opacity="{0.6 + 0.4 * glow:.2f}"/>')
    for i, (lx, ly) in enumerate(((250, 300), (330, 300), (290, 250), (380, 255))):
        out.append(loaf(lx, ly, 0.6))
    out.append('<rect x="480" y="210" width="120" height="200" rx="8" fill="#8a5d3f"/><circle cx="585" cy="310" r="7" fill="#f2c46b"/>')
    for k in range(3):
        ph = (t * 0.5 + k / 3) % 1
        out.append(f'<path d="M{280 + k * 50},{190 - ph * 60:.0f} q12,-14 0,-28 q-12,-14 0,-28" stroke="#ffffff" stroke-width="7" fill="none" opacity="{0.7 * (1 - ph):.2f}" stroke-linecap="round"/>')
    n = int(5 * clamp(line_k))
    for i in range(n):
        out.append(person(CROWD[i % 4], 660 + i * 70, 330, 0.32, t, 40 + i, smile=0.6, arms=None))
    return "".join(out)


def desk(t: float, mood: str = "day", nora: dict | None = None, clock: float | None = None, extra: str = "", night: float = 0.0) -> str:
    out = [backdrop(mood, t), f'<rect y="690" width="{W}" height="{H - 690}" fill="{MOODS[mood]["shadow"]}" opacity="0.22"/>',
           window(1380, 120, 380, 320, t, night)]
    if clock is not None:
        out.append(wall_clock(1220, 200, 62, clock))
    out.append(plant(150, 700, 0.8, t))
    out.append(backlight(760, 470, 1.2, mood) + person(NORA, 760, 470, 1.2, t, 1, **(nora or dict(arms=(20, -110, 20, -110)))))
    out.append(table_front(780))
    out.append('<rect x="980" y="560" width="420" height="230" rx="14" fill="#2b2f3a"/><rect x="996" y="576" width="388" height="198" rx="8" fill="#e8eef8"/>'
               + "".join(f'<rect x="1020" y="{600 + k * 34}" width="{300 - k * 40}" height="16" rx="8" fill="#b9c4d6"/>' for k in range(5)))
    out.append(mug(560, 760, 1.0))
    out.append(extra)
    return "".join(out)


def bedroom9(t: float, k_dream: float, inner: str, face: dict, mood: str = "night") -> str:
    out = [backdrop(mood, t), particles(t, 30, 3, (0, 0, W, H), col="#a9c4ff", rmax=3, speed=6, opacity=0.5),
           window(1450, 110, 330, 280, t, 1.0),
           '<rect x="160" y="620" width="1000" height="80" rx="30" fill="#5b4a8a"/><rect x="160" y="680" width="1000" height="140" fill="#3f3466"/>',
           '<rect x="180" y="560" width="220" height="90" rx="40" fill="#ffffff"/>']
    out.append(g(person(NORA, 0, 0, 0.9, t, 3, arms=None, **face), "translate(470 600) rotate(-80)"))
    out.append('<rect x="400" y="600" width="700" height="110" rx="40" fill="#e0607e" opacity="0.9"/>')
    out.append(dream(700, 90, 700, 440, inner, k_dream, t=t, wobble=1.0, tail=(470, 520)))
    return "".join(out)


def street(t: float, mood: str = "day", sign: str = "FOR RENT", sign_col: str = "#ffffff", new_k: float = 0.0) -> str:
    """The empty shop on the corner."""
    out = [backdrop(mood, t), '<rect y="760" width="1920" height="320" fill="#9aa3ad"/><rect y="740" width="1920" height="30" fill="#c9ced6"/>',
           '<rect x="980" y="180" width="760" height="580" fill="#e9d3b5"/><rect x="980" y="160" width="760" height="40" fill="#b88a60"/>',
           '<rect x="1040" y="300" width="420" height="320" fill="#cfe7f3"/><rect x="1500" y="320" width="180" height="420" fill="#8a5d3f"/>']
    out.append(f'<g transform="rotate(-4 1250 450)"><rect x="1120" y="400" width="260" height="110" rx="10" fill="{sign_col}" stroke="#3a2f55" stroke-width="6"/>'
               + txt(1250, 472, sign, 42 if len(sign) < 10 else 32, "#3a2f55", font="Anton", weight=400) + "</g>")
    if new_k > 0:
        for k in range(10):
            out.append(g(f'<path d="M{980 + k * 76},200 l76,0 l-4,60 q-34,20 -68,0 Z" fill="{"#2f9e6a" if k % 2 == 0 else "#ffffff"}"/>', opacity=new_k))
    return "".join(out)


def gauge(cx, cy, r, val: float, label_: str, col: str = ACCENT) -> str:
    a = math.pi * (1 - clamp(val))
    return (f'<path d="M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r},{cy}" stroke="#e3dccf" stroke-width="{r * 0.22:.0f}" fill="none" stroke-linecap="round"/>'
            f'<path d="M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r * math.cos(a):.0f},{cy - r * math.sin(a):.0f}" stroke="{col}" stroke-width="{r * 0.22:.0f}" fill="none" stroke-linecap="round"/>'
            f'<line x1="{cx}" y1="{cy}" x2="{cx + r * 0.8 * math.cos(a):.0f}" y2="{cy - r * 0.8 * math.sin(a):.0f}" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
            f'<circle cx="{cx}" cy="{cy}" r="16" fill="{INK}"/>' + txt(cx, cy + 70, label_, 40, INK))


def battery(x, y, val: float) -> str:
    col = "#2fae6a" if val > 0.5 else ("#f2b33d" if val > 0.25 else ACCENT)
    return (f'<rect x="{x}" y="{y}" width="300" height="140" rx="22" fill="#ffffff" stroke="{INK}" stroke-width="10"/>'
            f'<rect x="{x + 300}" y="{y + 45}" width="24" height="50" rx="6" fill="{INK}"/>'
            f'<rect x="{x + 16}" y="{y + 16}" width="{268 * clamp(val):.0f}" height="108" rx="12" fill="{col}"/>')


def fridge(t: float, note: str = "", note_k: float = 0.0) -> str:
    out = ['<rect x="1380" y="140" width="380" height="640" rx="30" fill="#e9f1f7" stroke="#b9c6d3" stroke-width="6"/>',
           '<line x1="1380" y1="380" x2="1760" y2="380" stroke="#b9c6d3" stroke-width="6"/><rect x="1410" y="250" width="16" height="90" rx="8" fill="#9aa8b6"/>',
           '<rect x="1410" y="420" width="16" height="120" rx="8" fill="#9aa8b6"/>']
    if note_k > 0:
        out.append(g(f'<rect x="-130" y="-90" width="260" height="180" fill="#ffe66d" filter="url(#softshadow)"/>'
                     + "".join(txt(0, -36 + i * 40, ln, 28, INK) for i, ln in enumerate(note.split("|"))),
                     f"translate(1570 560) rotate(-5) scale({e_back(clamp(note_k)):.3f})"))
    return "".join(out)


def three_steps(t: float, a: float, active: int = -1, labels=("BEST OUTCOME", "INNER OBSTACLE", "IF... THEN PLAN")) -> str:
    out = []
    cols = ["#ffd27e", "#ff8a8a", "#9be3c8"]
    for i, lab in enumerate(labels):
        k = e_back(prog(t, a + i * 0.25, a + i * 0.25 + 0.4))
        if k <= 0:
            continue
        x = 400 + i * 560
        big = 1.12 if i == active else 1.0
        out.append(g(f'<rect x="-230" y="-120" width="460" height="240" rx="30" fill="{cols[i]}" filter="url(#softshadow)"/>'
                     + f'<circle cx="0" cy="-60" r="44" fill="#ffffff"/>' + txt(0, -42, str(i + 1), 56, ACCENT, font="Anton", weight=400)
                     + txt(0, 60, lab, 40, INK), f"translate({x} 470) scale({k * big:.3f})", opacity=1 if active in (-1, i) else 0.45))
    return "".join(out)


# ======================================================================== scenes (one per narration paragraph)
def s00_quit(t: float) -> str:
    T = tl()
    inner = (backdrop("golden", t, w=800, h=500) + '<rect x="0" y="380" width="800" height="120" fill="#b77b52"/>'
             + person(NORA, 300, 170, 0.6, t, 5, smile=1.0, happy_eyes=0.8, arms=(150, 170 + 20 * math.sin(t * 6), 8, 4))
             + g('<rect x="-60" y="-40" width="120" height="80" rx="8" fill="#ffffff"/>' + txt(0, 10, "I QUIT", 28, ACCENT, font="Anton", weight=400),
                 f"translate({lerp(420, 620, prog(t, T.w(0, 5), T.w(0, 7)))} {lerp(260, 120, prog(t, T.w(0, 5), T.w(0, 7)))}) rotate({t * 90 % 360:.0f})"))
    pop = prog(t, T.w(0, 11), T.w(0, 13))
    body = bedroom9(t, prog(t, T.w(0, 3), T.w(0, 4) + 0.3), inner, dict(smile=0.8, blink_k=1.0))
    body += g(dream(700, 90, 700, 440, "", 0), opacity=0)
    hud(kinetic(t, T.w(0, 0), 960, 905, "EVERY NIGHT FOR 2 YEARS", 66, "#fff", out_t=T.w(0, 11)))
    hud(kinetic(t, T.w(0, 11), 960, 905, "ONLY IN HER HEAD", 78, GOLD))
    return camera(body, t, zoom=1.03 + 0.06 * pop, cx=1000, cy=420)


def s01_desk(t: float) -> str:
    T = tl()
    back = t >= T.w(1, 9) - 0.1
    if not back:
        inner = bakery(t, line_k=0.4)
        body = bedroom9(t, 1.0, inner, dict(smile=1.0, blink_k=1.0))
        hud(kinetic(t, T.w(1, 6), 1050, 600, "IT FEELS WONDERFUL", 64, GOLD))
        return camera(body, t, zoom=1.04, cx=1050, cy=330)
    body = desk(t, "day", dict(arms=(20, -110, 20, -110), smile=-0.2, worry=0.3, gaze=(1, 0.3)), clock=9.0)
    hud(kinetic(t, T.w(1, 10), 760, 140, "EVERY MORNING: THE SAME DESK", 64, "#fff"))
    return camera(body, t, zoom=1.03, cx=900, cy=500)


def s02_why(t: float) -> str:
    T = tl()
    out = [backdrop("plum", t), particles(t, 30, 2, (0, 0, W, H), col="#ffb36b", rmax=4, speed=10, opacity=0.4),
           backlight(960, 500, 1.1, "plum"), person(NORA, 960, 500, 1.1, t, 2, smile=0.0, worry=0.5, gaze=(0, -0.3))]
    out.append(cards_row(t, [420, 1500], 300, ["THINK POSITIVE", "PICTURE WHAT YOU WANT"], [T.w(2, 5), T.w(2, 7)], ["#ffffff", "#ffffff"], size=40))
    hud(kinetic(t, T.w(2, 11), 960, 140, "WHY ISN'T IT WORKING?", 84, "#fff", out_t=T.w(2, 33)))
    sk = prog(t, T.w(2, 44), T.w(2, 46) + 0.3)
    if sk > 0:
        out.append(sticky(1450, 680, "If ...", sk, -6, 60))
    wk = pulse(t, T.w(2, 51), 2.0)
    if wk > 0:
        out.append(f'<circle cx="1450" cy="680" r="{170 + 20 * wk:.0f}" fill="none" stroke="{ACCENT}" stroke-width="10" opacity="{wk:.2f}"/>')
        hud(kinetic(t, T.w(2, 53), 960, 905, "HOLD ON TO THAT WORD", 72, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s03_you(t: float) -> str:
    T = tl()
    out = [backdrop("teal", t), backlight(560, 480, 1.1, "teal"), person(SE.YOU, 560, 480, 1.1, t, 4, smile=0.3, gaze=(1, -0.3))]
    out.append(cards_row(t, [1150, 1450, 1720], 300, ["new job", "a move", "build it"], [T.w(3, 7), T.w(3, 10), T.w(3, 12)],
                         ["#ffd27e", "#9be3c8", "#ffc0d0"], size=40))
    hud(kinetic(t, T.w(3, 22), 1350, 760, "YOU JUST HAVEN'T STARTED", 60, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s04_scroll(t: float) -> str:
    T = tl()
    out = [backdrop("night", t), particles(t, 30, 4, (0, 0, W, H), col="#a9c4ff", rmax=3, speed=6, opacity=0.5),
           backlight(500, 480, 1.15, "night"),
           person(NORA, 500, 480, 1.15, t, 6, arms=(20, -110, 30, -150), smile=0.8, gaze=(0.5, 0.6))]
    st = int(prog(t, T.w(4, 5), T.w(4, 9)) * 6)
    ph = [("in", "bakery photo", 1.0)] if st >= 1 else []
    out.append(g(f'<rect x="-46" y="-80" width="92" height="160" rx="16" fill="#1f2230"/><rect x="-38" y="-70" width="76" height="140" rx="10" fill="#ffd27e"/>'
                 + loaf(0, -10 - (t * 60 % 60), 0.35) + loaf(0, 50 - (t * 60 % 60), 0.35), "translate(610 640) rotate(-10)"))
    lk = prog(t, T.w(4, 10), T.w(4, 13))
    if lk > 0:  # sketching a logo
        out.append(g('<rect x="-200" y="-140" width="400" height="280" rx="10" fill="#fffaf0" filter="url(#softshadow)"/>'
                     + f'<circle cx="0" cy="-10" r="{90 * lk:.0f}" fill="none" stroke="{ACCENT}" stroke-width="10"/>'
                     + txt(0, 10, "NORA'S", 46, "#3a2f55", font="Anton", weight=400, opacity=lk), "translate(1200 330) rotate(3)"))
    bk = prog(t, T.w(4, 15), T.w(4, 19))
    if bk > 0:
        out.append(g(loaf(1200, 700, 1.5) + steam(t, 1180, 640, 1.2) + steam(t, 1240, 640, 1.2), opacity=bk))
        hud(kinetic(t, T.w(4, 19), 1200, 860, "6 A.M. BREAD", 56, GOLD))
    sk = prog(t, T.w(4, 30), T.w(4, 31) + 0.3)
    if sk > 0:
        out.append(person(STRANGER, 1650, 520, 0.8, t, 7, smile=1.0, happy_eyes=1.0, arms=(8, 4, 60, -80)))
        out.append(say(1500, 150, '"Best thing I\'ve ever eaten."', sk, 40, (1620, 330)))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=520)


def s05_asleep(t: float) -> str:
    T = tl()
    body = bedroom9(t, 1 - prog(t, T.w(5, 2), T.w(5, 4)), bakery(t, line_k=1.0), dict(smile=0.9, blink_k=1.0))
    for i in range(3):
        k = prog(t, T.w(5, 2) + i * 0.4, T.w(5, 2) + i * 0.4 + 1.2)
        if 0 < k < 1:
            body += txt(560 + i * 50 + k * 60, 520 - k * 160 - i * 30, "z", 60 + i * 14, "#ffffff", font="Anton", weight=400, opacity=1 - k)
    hud(kinetic(t, T.w(5, 5), 960, 905, "LIKE SHE DID SOMETHING TODAY", 66, GOLD))
    return camera(body, t, zoom=1.02, cx=900, cy=520)


def s06_lunch(t: float) -> str:
    T = tl()
    out = [backdrop("golden", t), f'<rect y="690" width="{W}" height="{H - 690}" fill="{MOODS["golden"]["shadow"]}" opacity="0.22"/>',
           window(820, 110, 300, 260, t)]
    out.append(backlight(560, 480, 1.15, "golden") + person(NORA, 560, 480, 1.15, t, 8, smile=lerp(0.2, 0.7, prog(t, T.w(6, 16), T.w(6, 17))), gaze=(1, 0),
                                                         mouth_open=talk(t, T.w(6, 18), T.we(6, 20), 1) * 0.6))
    out.append(backlight(1360, 480, 1.15, "golden") + person(JESS, 1360, 480, 1.15, t, 9, smile=0.5, gaze=(-1, 0), mouth_open=talk(t, T.w(6, 5), T.we(6, 15), 2) * 0.6))
    out.append(table_front(790, "#a86f4a") + mug(820, 760, 0.9) + mug(1100, 760, 0.9))
    out.append(say(1360, 140, '"Did you call about the empty shop?"', prog(t, T.w(6, 6), T.w(6, 6) + 0.3) * (1 - prog(t, T.w(6, 17), T.w(6, 18))), 42, (1360, 300)))
    out.append(say(560, 140, '"Not yet. Soon."', prog(t, T.w(6, 18), T.w(6, 18) + 0.3), 46, (560, 300)))
    hud(kinetic(t, T.w(6, 21), 960, 905, '"SOON" FOR MONTHS', 76, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=520)


def s07_never(t: float) -> str:
    T = tl()
    out = [backdrop("dusk", t), backlight(560, 480, 1.15, "dusk"), person(NORA, 560, 480, 1.15, t, 10, smile=0.0, worry=0.5, gaze=(1, -0.2))]
    out.append(label(560, 200, "LAZY", prog(t, T.w(7, 2), T.w(7, 2) + 0.3) * (1 - prog(t, T.w(7, 3), T.w(7, 4))), "#7a6fa8", 64, -6))
    if t > T.w(7, 3):
        out.append(f'<line x1="440" y1="200" x2="{440 + 240 * prog(t, T.w(7, 3), T.w(7, 4)):.0f}" y2="200" stroke="{ACCENT}" stroke-width="12"/>')
    bk = prog(t, T.w(7, 9), T.w(7, 10) + 0.4)
    if bk > 0:
        out.append(dream(1060, 180, 720, 450, bakery(t), bk, t=t))
    nk = prog(t, T.w(7, 21), T.w(7, 25))
    if nk > 0:  # an invisible wall in front of it
        out.append(f'<rect x="1020" y="150" width="{20 + 0 * nk}" height="520" fill="#ffffff" opacity="{0.8 * nk:.2f}"/>')
    hud(kinetic(t, T.w(7, 16), 960, 905, "THE ONE THING SHE NEVER TOUCHES", 64, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=520)


def s08_grads(t: float) -> str:
    T = tl()
    out = [backdrop("paper", t)]
    k = prog(t, T.w(8, 0), T.w(8, 2) + 0.4)
    out.append(title_card(160, 110, 600, 240, k, [("STUDY, 2002", 100, ACCENT, 70), ("young graduates · Germany", 180, INK, 38)]))
    for i, p in enumerate(CROWD):
        sk = e_back(prog(t, T.w(8, 7) + i * 0.15, T.w(8, 7) + i * 0.15 + 0.4))
        if sk > 0:
            dreamy = i < 2
            out.append(g(person(p, 220 + i * 170, 620, 0.62, t, 20 + i, smile=0.9 if dreamy else 0.3, happy_eyes=0.8 if dreamy else 0, arms=None), opacity=sk))
            if dreamy:
                out.append(g(SE.star(220 + i * 170, 420, 40, GOLD), opacity=sk))
    yk = prog(t, T.w(8, 18), T.w(8, 24))
    if yk > 0:
        hud(kinetic(t, T.w(8, 21), 560, 905, "2 YEARS LATER", 70, INK, stroke="#fff"))
    rows = [("applications", T.w(8, 32)), ("job offers", T.w(8, 37)), ("money", T.w(8, 44))]
    for i, (lab, a) in enumerate(rows):
        rk = e_out(prog(t, a, a + 0.6))
        if rk > 0:
            y = 300 + i * 170
            out.append(txt(1080, y + 12, lab, 44, INK, anchor="start"))
            out.append(f'<rect x="1080" y="{y + 40}" width="{600 * rk:.0f}" height="36" rx="18" fill="#2ba59a"/>')
            out.append(f'<rect x="1080" y="{y + 84}" width="{360 * rk:.0f}" height="36" rx="18" fill="{ACCENT}"/>')
    lk = prog(t, T.w(8, 32), T.w(8, 33))
    if lk > 0:
        out.append(g(f'<rect x="1080" y="790" width="30" height="30" rx="8" fill="{ACCENT}"/>' + txt(1124, 815, "most positive daydreams", 32, INK, anchor="start")
                     + f'<rect x="1080" y="840" width="30" height="30" rx="8" fill="#2ba59a"/>' + txt(1124, 865, "the others", 32, INK, anchor="start"), opacity=lk))
    return camera("".join(out), t, zoom=1.0, cx=960, cy=540)


def s09_pattern(t: float) -> str:
    T = tl()
    out = [backdrop("day", t)]
    icons = [heart_path(0, -20, 1.4, fill=ACCENT),
             '<rect x="-50" y="-80" width="100" height="120" rx="10" fill="#e9eef7" stroke="#5b6b8c" stroke-width="6"/>'
             + "".join(f'<rect x="-32" y="{-58 + j * 24}" width="64" height="8" rx="4" fill="#5b6b8c"/>' for j in range(4)),
             '<rect x="-80" y="-40" width="160" height="50" rx="25" fill="#f2c9a0" transform="rotate(-30)"/><rect x="-20" y="-40" width="40" height="50" fill="#ffffff" transform="rotate(-30)"/>']
    items = [("a crush", icons[0], T.w(9, 6)), ("an exam", icons[1], T.w(9, 10)), ("hip surgery", icons[2], T.w(9, 15))]
    for i, (lab, ic, a) in enumerate(items):
        k = e_back(prog(t, a, a + 0.4))
        if k > 0:
            out.append(g('<rect x="-220" y="-150" width="440" height="300" rx="30" fill="#ffffff" filter="url(#softshadow)"/>'
                         + g(ic, "translate(0 -10)") + txt(0, 110, lab, 44, INK), f"translate({420 + i * 540} 400) rotate({(-3, 2, -2)[i]}) scale({k:.3f})"))
    bk = prog(t, T.w(9, 20), T.w(9, 27))
    if bk > 0:
        sun = f'<circle cx="560" cy="780" r="{40 + 60 * bk:.0f}" fill="{GOLD}" opacity="0.9"/>'
        out.append(sun + battery(1200, 720, 1 - 0.8 * bk))
        hud(kinetic(t, T.w(9, 20), 960, 905, "BRIGHTER FANTASY, LESS DONE", 66, INK, stroke="#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s10_key(t: float) -> str:
    T = tl()
    out = [backdrop("teal", t)]
    stage = 0 if t < T.w(10, 21) else (1 if t < T.w(10, 36) else 2)
    if stage == 0:  # belief from experience -> more effort
        out.append(backlight(560, 480, 1.1, "teal") + person(NORA, 560, 480, 1.1, t, 11, smile=0.6, gaze=(1, 0), arms=(8, 4, 60, -80)))
        out.append(cards_row(t, [1300], 300, ["I've done hard things before"], [T.w(10, 9)], ["#ffffff"], size=42))
        ak = e_out(prog(t, T.w(10, 15), T.w(10, 18)))
        out.append(f'<path d="M1100,{700 - 220 * ak:.0f} L1300,{700 - 220 * ak:.0f}" stroke="#2fae6a" stroke-width="18" stroke-linecap="round"/>' if ak > 0 else "")
        hud(kinetic(t, T.w(10, 15), 1300, 760, "MORE EFFORT", 70, GOLD))
    elif stage == 1:
        out.append(backlight(960, 500, 1.1, "teal") + person(NORA, 960, 500, 1.1, t, 11, smile=0.4, gaze=(0, -0.4)))
        fl = math.sin(t * 2) * 20
        out.append(dream(1150, 140 + fl, 600, 380, bakery(t), 1, t=t, wobble=1))
        out.append(f'<path d="M1450,{530 + fl:.0f} Q1460,700 1400,760" stroke="#ffffff" stroke-width="6" stroke-dasharray="14 14" fill="none"/>'
                   + f'<line x1="1380" y1="740" x2="1440" y2="790" stroke="{ACCENT}" stroke-width="10"/><line x1="1440" y1="740" x2="1380" y2="790" stroke="{ACCENT}" stroke-width="10"/>')
        hud(kinetic(t, T.w(10, 21), 960, 140, "NOT HOPE. DREAMING THAT FLOATS FREE", 58, "#fff"))
    else:
        out.append(backlight(560, 480, 1.1, "teal") + person(NORA, 560, 480, 1.1, t, 11, smile=0.9, happy_eyes=0.6, gaze=(1, -0.2)))
        out.append(dream(980, 160, 700, 440, bakery(t, line_k=1), 1, t=t))
        hud(kinetic(t, T.w(10, 48), 1330, 760, "ENJOY THE FUTURE NOW", 64, GOLD))
        hud(kinetic(t, T.w(10, 52), 1330, 860, "INSTEAD OF THE HARD PART", 54, "#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s11_twist(t: float) -> str:
    T = tl()
    out = [backdrop("plum", t), particles(t, 40, 12, (0, 0, W, H), col="#ffb36b", rmax=5, speed=12, opacity=0.5)]
    hk = e_back(prog(t, T.w(11, 2), T.w(11, 3) + 0.3))
    flip = prog(t, T.w(11, 6), T.w(11, 7) + 0.4)
    out.append(g(heart_path(0, 0, 6.0, fill=lerp_col(flip)), f"translate(960 460) scale({hk:.3f}) rotate({flip * 8:.1f})"))
    hud(kinetic(t, T.w(11, 4), 960, 160, "HERE'S THE TWIST", 90, "#fff"))
    hud(kinetic(t, T.w(11, 11), 960, 905, "IT MIGHT BE THE PROBLEM", 78, GOLD))
    out.append(burst(960, 460, t, T.w(11, 6), GOLD))
    return camera("".join(out), t, zoom=1.0 + 0.06 * flip, cx=960, cy=500, shake=5 * pulse(t, T.w(11, 6), 0.3))


def lerp_col(k: float) -> str:
    return "#ff6f91" if k < 0.5 else "#7a6fa8"


def s12_energy(t: float) -> str:
    T = tl()
    out = [backdrop("paper", t)]
    k = prog(t, T.w(12, 0), T.w(12, 2) + 0.4)
    out.append(title_card(160, 100, 560, 200, k, [("EXPERIMENTS", 90, ACCENT, 60), ("students imagine an ideal future", 160, INK, 32)]))
    ek = prog(t, T.w(12, 9), T.w(12, 12))
    out.append(battery(240, 420, 1 - 0.65 * ek))
    hud(kinetic(t, T.w(12, 9), 390, 650, "LESS ENERGIZED", 52, INK, stroke="#fff"))
    bk = prog(t, T.w(12, 17), T.w(12, 25))
    if t > T.w(12, 13):
        out.append(gauge(960, 560, 170, 0.75 - 0.4 * bk, "blood pressure"))
    wk = prog(t, T.w(12, 26), T.w(12, 30) + 0.4)
    if wk > 0:
        days = ["M", "T", "W", "T", "F"]
        for i, d in enumerate(days):
            done = i < 2
            out.append(g(f'<rect x="-50" y="-50" width="100" height="100" rx="18" fill="#ffffff" filter="url(#softshadow)"/>' + txt(0, -10, d, 36, INK)
                         + (txt(0, 36, "✓", 40, "#2fae6a") if done and t > T.w(12, 35) else ""), f"translate({1360 + (i % 3) * 140} {420 + (i // 3) * 140})", opacity=wk))
        hud(kinetic(t, T.w(12, 33), 1500, 760, "LESS DONE THAT WEEK", 50, INK, stroke="#fff"))
    return camera("".join(out), t, zoom=1.0, cx=960, cy=540)


def s13_taste(t: float) -> str:
    T = tl()
    stage2 = t >= T.w(13, 22) - 0.1
    if not stage2:
        out = [backdrop("golden", t), backlight(760, 480, 1.15, "golden"),
               person(NORA, 760, 480, 1.15, t, 13, smile=1.0, happy_eyes=1.0, gaze=(1, -0.3), arms=(8, 4, 80, -130))]
        out.append(g(loaf(0, 0, 1.0), f"translate(1000 {380 + 10 * math.sin(t * 3):.0f}) rotate(-20)"))
        tk = e_back(prog(t, T.w(13, 9), T.w(13, 12) + 0.3))
        out.append(g('<path d="M0,-80 L24,-24 L84,-24 L36,12 L54,70 L0,36 L-54,70 L-36,12 L-84,-24 L-24,-24 Z" fill="#ffcc2e"/>' + txt(0, 120, "WIN", 50, "#fff", font="Anton", weight=400, stroke=INK, sw=6),
                     f"translate(1350 330) scale({tk:.3f})"))
        hud(kinetic(t, T.w(13, 7), 1350, 600, "A SMALL TASTE OF THE WIN", 54, "#fff"))
        rk = prog(t, T.w(13, 13), T.w(13, 21))
        if rk > 0:
            hud(kinetic(t, T.w(13, 13), 960, 905, "LIKE THE WORK IS ALREADY DONE", 66, GOLD))
        return camera("".join(out), t, zoom=1.02 + 0.04 * rk, cx=960, cy=520)
    body = bedroom9(t, 1, bakery(t, line_k=1), dict(smile=1.0, blink_k=1.0))
    body += wall_clock(1250, 520, 60, 23.0)
    hud(kinetic(t, T.w(13, 25), 960, 905, "NORA, 11 P.M., EVERY NIGHT", 66, GOLD))
    return camera(body, t, zoom=1.03, cx=960, cy=480)


def s14_cafe(t: float) -> str:
    T = tl()
    new = prog(t, T.w(14, 11), T.w(14, 13) + 0.3)
    walk = e_io(prog(t, T.w(14, 3), T.w(14, 9)))
    sign = "FOR RENT" if new < 0.5 else "NEW CAFÉ SOON"
    out = [street(t, "day", sign, "#ffffff" if new < 0.5 else "#ffe66d", new)]
    nx = lerp(-150, 620, walk)
    out.append(backlight(nx, 500, 1.1, "day") + person(NORA, nx, 500 + walk_bob(t, 0 < walk < 1), 1.1, t, 14,
                                                     smile=lerp(0.5, -0.6, prog(t, T.w(14, 17), T.w(14, 22))), worry=prog(t, T.w(14, 17), T.w(14, 22)),
                                                     gaze=(1, -0.2), arms=(8 + 14 * math.sin(t * 9) * (0 < walk < 1), 4, 8 - 14 * math.sin(t * 9) * (0 < walk < 1), 4)))
    out.append(burst(1250, 450, t, T.w(14, 11)))
    hud(kinetic(t, T.w(14, 1), 400, 140, "ONE SATURDAY", 76, "#fff"))
    hud(kinetic(t, T.w(14, 18), 960, 905, "SOMEONE ELSE IS OPENING A CAFÉ", 66, GOLD))
    return camera("".join(out), t, zoom=1.02 + 0.08 * prog(t, T.w(14, 17), T.e(14)), cx=lerp(960, 900, new), cy=500)


def s15_call(t: float) -> str:
    T = tl()
    out = [backdrop("night", t, w=960), g(backdrop("dusk", t, w=960), "translate(960 0)"),
           f'<rect x="954" y="0" width="12" height="{H}" fill="#ffffff"/>']
    out.append(person(NORA, 480, 470, 1.1, t, 15, arms=(8, 4, 150, 165), smile=-0.4, worry=0.8, gaze=(1, 0),
                      mouth_open=talk(t, T.w(15, 5), T.we(15, 12), 1) * 0.7))
    out.append(person(JESS, 1440, 470, 1.1, t, 16, arms=(150, 165, 8, 4), smile=0.2, worry=0.2, gaze=(-1, 0),
                      mouth_open=talk(t, T.w(15, 23), T.e(15), 2) * 0.6))
    out.append(say(480, 140, '"Two years!"', prog(t, T.w(15, 5), T.w(15, 5) + 0.3) * (1 - prog(t, T.w(15, 13), T.w(15, 14))), 50, (480, 280)))
    qk = prog(t, T.w(15, 13), T.w(15, 18))
    if 0 < qk < 1:
        out.append(txt(1440, 220, "...", 80, "#fff"))
    out.append(say(1440, 140, '"Thinking about it, or planning it?"', prog(t, T.w(15, 23), T.w(15, 23) + 0.3), 44, (1440, 280)))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s16_stings(t: float) -> str:
    T = tl()
    out = [backdrop("night", t), particles(t, 30, 16, (0, 0, W, H), col="#a9c4ff", rmax=3, speed=6, opacity=0.4),
           backlight(960, 500, 1.2, "night"), person(NORA, 960, 500, 1.2, t, 16, smile=-0.5, worry=0.9, gaze=(0, 0.7), nod=8, blush=0.5)]
    hud(kinetic(t, T.w(16, 0), 960, 160, "IT STINGS", 96, "#fff"))
    hud(kinetic(t, T.w(16, 2), 960, 905, "SHE KNOWS THE ANSWER", 76, GOLD))
    return camera("".join(out), t, zoom=1.03 + 0.05 * prog(t, T.s(16), T.e(16)), cx=960, cy=480)


def s17_what(t: float) -> str:
    T = tl()
    out = [backdrop("sunrise", t), particles(t, 30, 17, (0, 0, W, H), col="#fff1c4", rmax=5, speed=12, opacity=0.5)]
    if t < T.w(17, 14):
        out.append(dream(260, 200, 600, 380, bakery(t), 1, t=t))
        sk = e_out(prog(t, T.w(17, 10), T.w(17, 13)))
        out.append(f'<path d="M900,{560 - 0 * sk} L{900 + 400 * sk:.0f},{560 - 120 * sk:.0f}" stroke="#ffffff" stroke-width="16" stroke-linecap="round"/>')
        out.append(g(f'<rect x="-80" y="-40" width="160" height="80" rx="20" fill="#ffffff"/>' + txt(0, 14, "STEP", 40, ACCENT, font="Anton", weight=400),
                     f"translate(1400 430) scale({e_back(sk):.3f})"))
        hud(kinetic(t, T.w(17, 4), 960, 140, "NOT DREAMING LESS", 80, "#fff", out_t=T.w(17, 7)))
        hud(kinetic(t, T.w(17, 7), 960, 140, "DREAM + ONE STEP FURTHER", 80, "#fff"))
    else:
        k = prog(t, T.w(17, 14), T.w(17, 16) + 0.4)
        out.append(title_card(160, 140, 640, 280, k, [("SMALL STUDY", 90, "#8a7f76", 40), ("HIGH SCHOOL", 170, ACCENT, 70), ("30 minutes · before a big test", 240, INK, 34)]))
        out.append(three_steps(t, T.w(17, 33)) if t > T.w(17, 33) else "")
        if t < T.w(17, 33):
            for i, p in enumerate(CROWD):
                out.append(person(p, 1100 + i * 190, 560, 0.65, t, 30 + i, smile=0.3, arms=(20, -110, 20, -110)))
            out.append(table_front(820))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s18_obstacle(t: float) -> str:
    T = tl()
    out = [backdrop("teal", t), three_steps(t, -10, 0 if t < T.w(18, 5) else 1)]
    ik = prog(t, T.w(18, 19), T.w(18, 20) + 0.4)
    if ik > 0:
        out.append(g('<rect x="-200" y="-70" width="400" height="140" rx="70" fill="#3a2f55"/>' + txt(0, 16, "INSIDE YOU", 50, "#fff", font="Anton", weight=400),
                     f"translate(960 800) scale({e_back(ik):.3f})"))
    dk = prog(t, T.w(18, 31), T.w(18, 31) + 0.3)
    out.append(say(420, 200, '"We\'re already there."', dk * (1 - prog(t, T.w(18, 37), T.w(18, 38))), 42))
    ok = prog(t, T.w(18, 37), T.w(18, 37) + 0.3)
    out.append(say(1500, 200, '"Not yet. Something has to happen first."', ok, 40, width_chars=22))
    hud(kinetic(t, T.w(18, 21), 960, 905, "THAT SECOND STEP MATTERS", 66, GOLD, out_t=T.w(18, 31)) if t < T.w(18, 31) else "")
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s19_notyet(t: float) -> str:
    T = tl()
    out = [backdrop("night", t), particles(t, 30, 19, (0, 0, W, H), col="#a9c4ff", rmax=3, speed=6, opacity=0.5)]
    out.append(dream(560, 120, 800, 500, bakery(t, line_k=1.0), 1, t=t, wobble=1))
    nk = pulse(t, T.w(19, 6), 2.5)
    out.append(g(f'<rect x="-170" y="-60" width="340" height="120" rx="20" fill="#ffffff" stroke="{ACCENT}" stroke-width="8" stroke-dasharray="20 14"/>'
                 + txt(0, 18, '"NOT YET"?', 50, "#c9c2b8", font="Anton", weight=400), "translate(360 760) rotate(-5)", opacity=0.4 + 0.6 * nk))
    hud(kinetic(t, T.w(19, 10), 1250, 905, "IT ENDS AT THE LINE OUT THE DOOR", 58, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=500)


def s20_plan(t: float) -> str:
    T = tl()
    out = [backdrop("sunrise", t)]
    if t < T.w(20, 15):
        out.append(three_steps(t, -10, 2))
        ck = prog(t, T.w(20, 7), T.w(20, 9) + 0.3)
        out.append(g(say(960, 820, '"I\'ll try harder."', 1, 46) + f'<line x1="780" y1="820" x2="{780 + 360 * prog(t, T.w(20, 9), T.w(20, 10)):.0f}" y2="820" stroke="{ACCENT}" stroke-width="10"/>', opacity=ck))
        return camera("".join(out), t, zoom=1.02, cx=960, cy=540)
    # IF | THEN card
    ik = e_back(prog(t, T.w(20, 15), T.w(20, 15) + 0.4))
    jk = e_back(prog(t, T.w(20, 18), T.w(20, 18) + 0.4))
    out.append(g('<rect x="-380" y="-150" width="760" height="300" rx="30" fill="#ffffff" filter="url(#softshadow)"/>' + txt(0, -20, "IF", 110, ACCENT, font="Anton", weight=400)
                 + txt(0, 80, "the obstacle shows up", 44, INK), f"translate(560 420) scale({ik:.3f})"))
    out.append(g('<rect x="-380" y="-150" width="760" height="300" rx="30" fill="#ffffff" filter="url(#softshadow)"/>' + txt(0, -20, "THEN", 110, "#2fae6a", font="Anton", weight=400)
                 + txt(0, 80, "one small thing, right then", 44, INK), f"translate(1380 420) scale({jk:.3f})"))
    if t > T.w(20, 23):
        h1 = pulse(t, T.w(20, 24), 1.5)
        h2 = pulse(t, T.w(20, 34), 1.5)
        out.append(f'<rect x="170" y="260" width="780" height="320" rx="34" fill="none" stroke="{GOLD}" stroke-width="12" opacity="{h1:.2f}"/>')
        out.append(f'<rect x="990" y="260" width="780" height="320" rx="34" fill="none" stroke="{GOLD}" stroke-width="12" opacity="{h2:.2f}"/>')
    dk = prog(t, T.w(20, 43), T.w(20, 48))
    if dk > 0:
        hud(kinetic(t, T.w(20, 43), 960, 760, "DECIDE ONCE, AHEAD OF TIME", 66, GOLD))
    ak = prog(t, T.w(20, 54), T.w(20, 60))
    if ak > 0:
        hud(kinetic(t, T.w(20, 55), 960, 880, "NO ARGUING WITH YOURSELF", 56, "#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s21_sixty(t: float) -> str:
    T = tl()
    out = [backdrop("day", t)]
    k = e_out(prog(t, T.w(21, 9), T.w(21, 14) + 0.3))
    for i, (lab, h, col) in enumerate((("different essay", 300, "#c9c2b8"), ("all three steps", 300 * 1.6, "#2fae6a"))):
        x = 640 + i * 420
        out.append(f'<rect x="{x}" y="{820 - h * k:.0f}" width="260" height="{h * k:.0f}" rx="20" fill="{col}"/>' + txt(x + 130, 880, lab, 38, INK))
    if k > 0.8:
        hud(kinetic(t, T.w(21, 13), 1190, 220, "60%+ MORE PRACTICE", 70, ACCENT, stroke="#fff"))
    hud(kinetic(t, T.w(21, 0), 400, 140, "OVER THE SUMMER", 60, "#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s22_tries(t: float) -> str:
    T = tl()
    out = [kitchen(t, "golden"), backlight(700, 470, 1.15, "golden"),
           person(NORA, 700, 470, 1.15, t, 22, arms=(20, -110, 20, -110), smile=0.8, gaze=(1, -0.3))]
    out.append(dream(980, 120, 760, 470, bakery(t, line_k=prog(t, T.w(22, 16), T.w(22, 20))), prog(t, T.w(22, 4), T.w(22, 5) + 0.3), t=t))
    hud(kinetic(t, T.w(22, 0), 500, 150, "SO NORA TRIES IT", 66, "#fff"))
    hud(three_steps(t, -10, 0) if False else "")
    out.append(g('<circle cx="0" cy="0" r="40" fill="#ffffff"/>' + txt(0, 18, "1", 50, ACCENT, font="Anton", weight=400), "translate(980 130)"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=520)


def s23_harder(t: float) -> str:
    T = tl()
    out = [backdrop("dusk", t), g('<circle cx="0" cy="0" r="40" fill="#ffffff"/>' + txt(0, 18, "2", 50, ACCENT, font="Anton", weight=400), "translate(120 120)")]
    stage = 0 if t < T.w(23, 13) else (1 if t < T.w(23, 28) else 2)
    out.append(backlight(560, 480, 1.15, "dusk") + person(NORA, 560, 480, 1.15, t, 23, smile=-0.2, worry=0.6, gaze=(1, 0) if stage else (0.6, -0.5),
                                                       arms=(20, -110, 30, -150) if stage == 1 else (8, 4, 8, 4)))
    if stage == 0:
        mk = prog(t, T.w(23, 9), T.w(23, 12))
        out.append(g(txt(1300, 420, "$", 200, "#2fae6a", font="Anton", weight=400) + f'<line x1="1200" y1="280" x2="{1200 + 200 * mk:.0f}" y2="{280 + 180 * mk:.0f}" stroke="{ACCENT}" stroke-width="16"/>', opacity=1))
        hud(kinetic(t, T.w(23, 4), 1300, 600, "WHAT'S REALLY STOPPING HER?", 54, "#fff"))
    elif stage == 1:
        out.append(g(f'<rect x="-46" y="-80" width="92" height="160" rx="16" fill="#1f2230"/><rect x="-38" y="-70" width="76" height="140" rx="10" fill="#bfe3ff"/>', "translate(680 600) rotate(-10)"))
        out.append(wall_clock(1300, 380, 120, lerp(19, 23, prog(t, T.w(23, 22), T.w(23, 27) + 0.5))))
        hud(kinetic(t, T.w(23, 15), 1300, 620, "HOME TIRED → PHONE", 56, "#fff"))
        hud(kinetic(t, T.w(23, 24), 1300, 720, "THE EVENING IS GONE", 56, GOLD))
    else:
        fk = prog(t, T.w(23, 31), T.w(23, 33) + 0.3)
        out.append(say(1300, 300, "What if I really try... and it doesn't work?", fk, 42, (700, 300), think=True, width_chars=22))
        hud(kinetic(t, T.w(23, 31), 1300, 760, "A QUIETER FEAR", 70, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=520)


def s24_note(t: float) -> str:
    T = tl()
    out = [kitchen(t, "sunrise"), fridge(t, "If I get home tired|and reach for my phone,|then I'll bake|one recipe.", prog(t, T.w(24, 33), T.w(24, 35) + 0.3)),
           g('<circle cx="0" cy="0" r="40" fill="#ffffff"/>' + txt(0, 18, "3", 50, ACCENT, font="Anton", weight=400), "translate(120 120)")]
    out.append(backlight(820, 480, 1.15, "sunrise") + person(NORA, 820, 480, 1.15, t, 24, smile=0.6, gaze=(1, 0.3), arms=(20, -110, 20, -110) if t < T.w(24, 33) else (8, 4, 80, -100)))
    wk = prog(t, T.w(24, 2), T.w(24, 8))
    if t < T.w(24, 33):
        n = int(len("If I get home tired...") * prog(t, T.w(24, 18), T.w(24, 32)))
        out.append(g('<rect x="-200" y="-110" width="400" height="220" fill="#ffe66d" filter="url(#softshadow)"/>'
                     + txt(0, -30, "If"[:max(0, min(2, n))] if n < 3 else "If I get home tired...", 46 if n < 3 else 32, INK)
                     + (txt(0, 30, "then I'll bake one recipe.", 30, INK) if t > T.w(24, 28) else ""),
                     f"translate(1150 650) rotate(-3) scale({e_back(wk):.3f})"))
    ik = pulse(t, T.w(24, 18), 2.0)
    if ik > 0:
        hud(kinetic(t, T.w(24, 15), 1150, 380, '"IF."', 110, ACCENT, stroke="#fff"))
    return camera("".join(out), t, zoom=1.03 + 0.06 * prog(t, T.w(24, 33), T.e(24)), cx=lerp(1050, 1350, prog(t, T.w(24, 33), T.e(24))), cy=480)


def s25_tuesday(t: float) -> str:
    T = tl()
    walk = e_io(prog(t, T.w(25, 3), T.w(25, 6)))
    sees = prog(t, T.w(25, 17), T.w(25, 21))
    down = prog(t, T.w(25, 31), T.w(25, 35))
    flour = prog(t, T.w(25, 36), T.e(25))
    nx = lerp(-100, 820, walk)
    out = [kitchen(t, "dusk"), fridge(t, "If I get home tired|and reach for my phone,|then I'll bake|one recipe.", 1.0)]
    reach = prog(t, T.w(25, 10), T.w(25, 16)) * (1 - down)
    out.append(backlight(nx, 480, 1.15, "dusk") + person(NORA, nx, 480 + walk_bob(t, 0 < walk < 1), 1.15, t, 25,
                                                      smile=lerp(-0.2, 0.7, sees), worry=0.4 * (1 - sees), gaze=(1, 0.3) if sees > 0.5 else (0, 0.7),
                                                      arms=(8, 4, lerp(8, 40, reach), lerp(4, -60, reach)) if flour <= 0 else (20, -110, 20, -110)))
    if reach > 0.2:
        out.append(g(f'<rect x="-30" y="-50" width="60" height="100" rx="10" fill="#1f2230"/>', f"translate({nx + 150:.0f} 620) rotate(-20)", opacity=reach))
    if sees > 0:
        out.append(f'<rect x="1430" y="460" width="280" height="200" fill="none" stroke="{GOLD}" stroke-width="12" opacity="{pulse(t, T.w(25, 19), 1.5):.2f}"/>')
    if flour > 0:
        out.append(g('<rect x="-90" y="-120" width="180" height="200" rx="20" fill="#fffaf0" stroke="#d6c9b2" stroke-width="6"/>' + txt(0, 0, "FLOUR", 40, "#8a7f76", font="Anton", weight=400),
                     f"translate(1150 690) scale({e_back(flour):.3f})"))
        for i in range(12):
            a = t * 2 + i
            out.append(f'<circle cx="{1150 + math.cos(a) * 140 * flour:.0f}" cy="{560 - abs(math.sin(a)) * 120 * flour:.0f}" r="6" fill="#ffffff" opacity="{0.8 * flour:.2f}"/>')
    hud(kinetic(t, T.w(25, 0), 450, 140, "TUESDAY, 7 P.M.", 70, "#fff"))
    hud(kinetic(t, T.w(25, 28), 960, 905, "IT'S ALREADY DECIDED", 76, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=520)


def s26_limits(t: float) -> str:
    T = tl()
    out = [backdrop("paper", t)]
    items = [("First study: links, not cause", T.w(26, 4)), ("Energy experiments: short, with students", T.w(26, 11)),
             ("Planning study: small, one school, teens", T.w(26, 19)), ("Nora's story: one example, not a promise", T.w(26, 30))]
    for i, (s, a) in enumerate(items):
        k = e_out(prog(t, a, a + 0.5))
        if k > 0:
            y = 280 + i * 150
            out.append(g(f'<rect x="240" y="{y - 60}" width="1440" height="120" rx="24" fill="#ffffff" filter="url(#softshadow)"/>'
                         f'<circle cx="310" cy="{y}" r="32" fill="{ACCENT}"/>' + txt(310, y + 15, "!", 44, "#fff") + txt(370, y + 15, s, 44, INK, anchor="start"),
                         f"translate({(1 - k) * 80:.0f} 0)", opacity=k))
    hud(kinetic(t, T.w(26, 0), 960, 130, "A FEW HONEST LIMITS", 80, INK, stroke="#fff"))
    return camera("".join(out), t, zoom=1.0, cx=960, cy=540)


def s27_three(t: float) -> str:
    T = tl()
    out = [backdrop("sunrise", t), backlight(420, 500, 1.1, "sunrise"), person(NORA, 420, 500, 1.1, t, 27, smile=0.8, gaze=(1, -0.3))]
    for i in range(3):
        k = e_back(prog(t, T.w(27, 1) + i * 0.15, T.w(27, 1) + i * 0.15 + 0.4))
        if k > 0:
            out.append(g('<circle cx="0" cy="0" r="110" fill="#ffffff" filter="url(#softshadow)"/>' + txt(0, 46, str(i + 1), 130, ACCENT, font="Anton", weight=400),
                         f"translate({1000 + i * 290} {500 + 12 * math.sin(t * 2 + i):.0f}) scale({k:.3f})"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s28_tip1(t: float) -> str:
    T = tl()
    out = [backdrop("teal", t), dream(220, 230, 600, 380, bakery(t), 1, t=t)]
    lk = e_out(prog(t, T.w(28, 8), T.w(28, 13)))
    out.append(f'<rect x="900" y="560" width="20" height="260" fill="#ffffff"/><rect x="1700" y="560" width="20" height="260" fill="#3a2f55"/>'
               + txt(910, 540, "START", 40, "#fff", font="Anton", weight=400) + txt(1710, 540, "FINISH", 40, "#3a2f55", font="Anton", weight=400))
    nx = lerp(910, 1080, lk)
    out.append(person(NORA, nx, 560, 0.7, t, 28, smile=0.8, gaze=(1, 0), arms=(8 + 14 * math.sin(t * 9), 4, 8 - 14 * math.sin(t * 9), 4)))
    hud(tip_banner(t, T.s(28), "1", "Keep the dream: a starting line"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s29_tip2(t: float) -> str:
    T = tl()
    out = [backdrop("golden", t), backlight(760, 480, 1.15, "golden"),
           person(NORA, 760, 480, 1.15, t, 29, smile=0.4, gaze=(1, 0.2), arms=(8, 4, 60, -80))]
    k = e_back(prog(t, T.w(29, 1), T.w(29, 4) + 0.3))
    out.append(g('<rect x="-230" y="-90" width="460" height="180" rx="22" fill="#3a2f55"/>' + txt(0, -10, "tired → phone", 44, "#fff")
                 + txt(0, 50, "fear it won't work", 36, "#ffb3c1"), f"translate(1350 400) scale({k:.3f})"))
    hk = prog(t, T.w(29, 9), T.w(29, 14))
    if hk > 0:
        out.append(heart_path(1560, 260, 1.6 * e_back(hk) + 0.01, fill=ACCENT))
    hud(tip_banner(t, T.s(29), "2", "Name the real obstacle, kindly"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s30_tip3(t: float) -> str:
    T = tl()
    out = [kitchen(t, "sunrise"), fridge(t, "If ... then ...|one exact moment", prog(t, T.w(30, 1), T.w(30, 5)))]
    sk = prog(t, T.w(30, 10), T.w(30, 14))
    if sk > 0:
        out.append(g(say(700, 300, '"someday, try harder"', 1, 40) + f'<line x1="520" y1="300" x2="{520 + 360 * sk:.0f}" y2="300" stroke="{ACCENT}" stroke-width="10"/>', opacity=1))
        hud(kinetic(t, T.w(30, 10), 700, 500, "SPECIFIC BEATS BIG", 64, GOLD))
    hud(tip_banner(t, T.s(30), "3", 'One "if, then" for that moment'))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s31_market(t: float) -> str:
    T = tl()
    out = [backdrop("day", t), '<rect y="760" width="1920" height="320" fill="#c9b08f"/>']
    for k in range(12):
        out.append(f'<path d="M{560 + k * 70},220 l70,0 l-4,70 q-31,22 -62,0 Z" fill="{"#E0552B" if k % 2 == 0 else "#ffffff"}"/>')
    out.append('<rect x="560" y="200" width="840" height="30" fill="#8a5d3f"/><rect x="580" y="230" width="16" height="420" fill="#8a5d3f"/><rect x="1364" y="230" width="16" height="420" fill="#8a5d3f"/>')
    out.append(backlight(980, 420, 1.0, "day") + person(NORA, 980, 400, 1.0, t, 31, smile=0.9, gaze=(1, 0), arms=(20, -110, 20, -110)))
    out.append('<rect x="540" y="620" width="880" height="40" rx="10" fill="#b77b52"/><rect x="560" y="660" width="840" height="140" fill="#e9d3b5"/>')
    n = int(12 * prog(t, T.w(31, 12), T.w(31, 13) + 0.6))
    for i in range(n):
        out.append(loaf(640 + (i % 6) * 130, 590 - (i // 6) * 36, 0.55))
    sk = prog(t, T.w(31, 15), T.w(31, 17))
    if sk > 0:
        sx = lerp(2100, 1580, e_io(sk))
        out.append(person(STRANGER, sx, 470, 1.0, t, 32, smile=1.0, happy_eyes=prog(t, T.w(31, 22), T.w(31, 23)), gaze=(-1, 0),
                          arms=(8, 4, 80, -130), mouth_open=talk(t, T.w(31, 23), T.e(31), 2) * 0.6))
        out.append(say(1580, 140, '"This is really good."', prog(t, T.w(31, 23), T.w(31, 23) + 0.3), 46, (1580, 300)))
    hud(kinetic(t, T.w(31, 0), 400, 140, "TWO MONTHS LATER", 64, "#fff"))
    hud(kinetic(t, T.w(31, 12), 980, 905, "12 LOAVES", 76, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=1000, cy=520)


def s32_dream_if(t: float) -> str:
    T = tl()
    inner = bakery(t, line_k=1) + g('<rect x="-110" y="-70" width="220" height="140" fill="#ffe66d"/>' + txt(0, 24, "If...", 60, INK),
                                    f"translate(640 410) rotate(-6) scale({e_back(prog(t, T.w(32, 13), T.w(32, 13) + 0.4)):.3f})")
    body = bedroom9(t, 1, inner, dict(smile=0.9, blink_k=1.0))
    hud(kinetic(t, T.w(32, 8), 960, 905, 'NOW THE DREAM ENDS WITH "IF."', 66, GOLD))
    return camera(body, t, zoom=1.03, cx=1050, cy=380)


def s33_end(t: float) -> str:
    T = tl()
    out = [backdrop("night", t), particles(t, 40, 33, (0, 0, W, H), col="#a9c4ff", rmax=4, speed=10, opacity=0.6)]
    out.append(backlight(360, 470, 1.0, "night") + person(LENA, 360, 470, 1.0, t, 180, smile=0.4, worry=0.3, arms=(8, 4, 150, 170 + 25 * math.sin(t * 8)), gaze=(0.6, 0)))
    out.append(f'<circle cx="1700" cy="140" r="50" fill="#fff4d0"/><circle cx="1720" cy="128" r="46" fill="{MOODS["night"]["top"]}"/>')
    k = e_back(prog(t, T.s(33), T.s(33) + 0.5))
    out.append(g('<rect x="900" y="230" width="880" height="495" rx="26" fill="#ffffff" opacity="0.3" stroke="#ffffff" stroke-width="8" stroke-dasharray="26 16"/>',
                 f"translate(1340 478) scale({k:.3f}) translate(-1340 -478)"))
    hud(kinetic(t, T.w(33, 2), 1340, 170, "WHERE PLANS GO TO HIDE", 64, "#fff"))
    ak = prog(t, T.w(33, 11), T.w(33, 11) + 0.4)
    if ak > 0:
        yy = 800 + 8 * math.sin(t * 6)
        out.append(f'<path d="M640,{yy:.0f} L860,{yy:.0f}" stroke="#fff" stroke-width="14" stroke-linecap="round" opacity="{ak:.2f}"/>'
                   f'<polygon points="890,{yy:.0f} 850,{yy - 25:.0f} 850,{yy + 25:.0f}" fill="#fff" opacity="{ak:.2f}"/>')
    out.append(txt(960, 1045, "The Human Side · Psychology Stories", 30, "#ffffff", weight=800, opacity=0.9))
    return camera("".join(out), t, zoom=1.0, cx=960, cy=540)


# ======================================================================== compositor
SCENES = [
    (s00_quit, "cut", 0.3, 0.2), (s01_desk, "zoom", 0.2, 0.2), (s02_why, "flash", 0.0, 0.0), (s03_you, "whip", 0.2, 0.2),
    (s04_scroll, "fade", 0.1, 0.0), (s05_asleep, "fade", 0.2, 0.2), (s06_lunch, "whip", 0.5, 0.4), (s07_never, "zoom", 0.2, 0.0),
    (s08_grads, "flash", 0.2, 0.0), (s09_pattern, "whip", 0.2, 0.0), (s10_key, "whip", 0.3, 0.2), (s11_twist, "flash", 0.0, 0.0),
    (s12_energy, "whip", 0.2, 0.0), (s13_taste, "zoom", 0.5, 0.4), (s14_cafe, "whip", 0.3, 0.2), (s15_call, "cut", 0.1, 0.0),
    (s16_stings, "zoom", -0.1, 0.0), (s17_what, "flash", 0.5, 0.4), (s18_obstacle, "whip", 0.3, 0.2), (s19_notyet, "fade", 0.1, 0.0),
    (s20_plan, "whip", 0.5, 0.3), (s21_sixty, "whip", 0.4, 0.3), (s22_tries, "zoom", 0.6, 0.4), (s23_harder, "whip", 0.2, 0.0),
    (s24_note, "flash", 0.6, 0.5), (s25_tuesday, "whip", 0.4, 0.3), (s26_limits, "whip", 0.2, 0.0), (s27_three, "whip", 0.5, 0.4),
    (s28_tip1, "whip", 0.4, 0.3), (s29_tip2, "whip", 0.5, 0.4), (s30_tip3, "whip", 0.6, 0.5), (s31_market, "flash", 0.7, 0.6),
    (s32_dream_if, "fade", 0.4, 0.3), (s33_end, "fade", 0.3, 0.3),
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
    ev = [(0.0, "sparkle", 0.6), (T.w(0, 5), "pop", 0.8), (T.w(0, 11), "back", 0.7), (T.w(1, 9), "whoosh", 0.6), (T.w(2, 46), "pop", 0.7),
          (T.w(2, 51), "sparkle", 0.8), (T.w(4, 30), "sparkle", 0.6), (T.w(6, 6), "pop", 0.5), (T.w(7, 2), "hit", 0.6),
          (T.w(8, 32), "hit", 0.6), (T.w(9, 20), "back", 0.6), (T.w(11, 6), "hit", 1.0), (T.w(12, 24), "back", 0.6),
          (T.w(13, 9), "sparkle", 0.8), (T.w(14, 11), "hit", 0.9), (T.w(15, 23), "heartbeat", 0.8), (T.w(16, 1), "heartbeat", 0.8),
          (T.w(17, 33), "pop", 0.7), (T.w(18, 37), "pop", 0.7), (T.w(20, 15), "pop", 0.8), (T.w(20, 18), "pop", 0.8),
          (T.w(21, 13), "riser", 0.6), (T.w(23, 31), "heartbeat", 0.7), (T.w(24, 15), "sparkle", 1.0), (T.w(24, 33), "tap", 0.8),
          (T.w(25, 19), "sparkle", 0.9), (T.w(25, 36), "pop", 0.7), (T.w(31, 12), "sparkle", 0.8), (T.w(31, 23), "sparkle", 1.0),
          (T.w(32, 13), "sparkle", 0.9)]
    for i, (_, trans, *_r) in enumerate(SCENES):
        if i and trans in ("whip", "zoom"):
            ev.append((st[i], "whoosh", 0.6))
    for k in range(10):
        ev.append((T.w(24, 18) + k * 0.12, "tap", 0.4))
    return ev


def build_audio(out_wav: Path) -> Path:
    T = tl()
    narr = read_wav(NARRATION)
    music = music_bed(T.duration, [(0, "warm"), (T.s(2), "quiet"), (T.s(4), "warm"), (T.s(7), "quiet"), (T.s(11), "tense"),
                                   (T.s(14), "tense"), (T.s(16), "quiet"), (T.s(17), "lift"), (T.s(22), "warm"), (T.s(23), "quiet"),
                                   (T.s(24), "lift"), (T.s(26), "quiet"), (T.s(27), "warm"), (T.s(31), "lift"), (T.s(33), "end")])
    return write_wav(out_wav, mix(narr, music, sound_events(), music_gain=0.42, duck=0.4))


# ======================================================================== main
def sheet_times() -> list[float]:
    st = starts() + [tl().duration]
    return [st[i] + (st[i + 1] - st[i]) * f for i in range(len(SCENES)) for f in (0.35, 0.85)]


def scene_cuts() -> list[tuple[float, str]]:
    import inspect
    st = starts() + [tl().duration]
    sep = "# ======================================================================== scenes"
    shared = Path(__file__).read_text(encoding="utf-8").split(sep)[0]
    others = [Path(__file__).with_name(n).read_text(encoding="utf-8").split(sep)[0]
              for n in ("spotlight_effect_animated.py", "fake_scenarios_animated.py", "adhd_just_focus_animated.py")]
    common = (inspect.getsource(frame), repr(TRANS), sorted(KEYWORDS), MANIFEST.read_bytes(), END_HOLD, CAP_Y, CAP_SIZE, *others)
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
