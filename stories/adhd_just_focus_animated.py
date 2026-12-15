"""Video 8 'Why "Just Focus" Doesn't Work (ADHD)', re-made as a fully animated 16:9 video before release (owner rule
2026-12-13: all videos animated and colorful; owner: "تا اون موقع ویدیوی هشت رو شروع کن"). Reuses the approved
script (script_v004) and narration at its approved tempo 1.25 (6:16, ~176 wpm): no TTS cost.

Sensitive topic rules (CLAUDE.md): Ellie has the condition; no diagnosing viewers, no symptom lists, no treatment talk.
The visuals only show what the narration says. Quotes from the Sheffield paper are short (<= 25 words) and attributed.

Run:
  python stories/adhd_just_focus_animated.py sheet         -> visuals/contact_sheet_animated.png
  python stories/adhd_just_focus_animated.py frame 12.3 40 -> visuals/frames_animated.png
  python stories/adhd_just_focus_animated.py render        -> exports/adhd-just-focus_animated_v1_16x9.mp4 (+ 720p preview)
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
from modules.motion_short import (ACCENT, GOLD, INK, MOODS, Look, Word, backdrop, backlight, camera, caption_groups,  # noqa: E402
                                  captions, clamp, doc, e_back, e_in, e_io, e_out, g, grade, heart_path, kinetic, lerp,
                                  master, mix, music_bed, particles, prog, pulse, read_wav, render_scenes, scene_key,
                                  still, text_w, txt, wob, write_wav)
from stories.fake_scenarios_animated import burst, cards_row, dream, subscribe_button, tip_banner, title_card  # noqa: E402
from stories.spotlight_effect_animated import (COUNSELOR, card, hud, mug, person, plant, room, run_scene, say,  # noqa: E402
                                               steam, table_front, talk, walk_bob, wall_clock, window)

W, H = M.W, M.H
ROOT = Path(__file__).resolve().parent.parent
VID = "adhd-just-focus"
P = ROOT / "data" / "projects" / VID
MANIFEST = P / "audio" / "manifest.json"
NARRATION = P / "audio" / "narration_anim.wav"   # = the approved narration.mp3 (tempo 1.25) as wav
END_HOLD = 1.2

ELLIE = Look("#2fae8a", "#f0c4a0", "#7a4a2a", "long")
BEN = Look("#4f6f9f", "#b9825c", "#2a1a12", "curly")
LENA = Look("#e86a92", "#e9b48f", "#3b2418", "bun")
STUDENTS = [Look("#d9a441", "#f1c9a5", "#6b4a2b", "long"), Look("#c9736b", "#8d5a3b", "#1c1410", "curly"),
            Look("#5b6b8c", "#e3b48c", "#3b2418", "short"), Look("#8aa37b", "#c68a5e", "#1f1611", "bun")]
KEYWORDS = {"five-minute", "lazy", "lazy.", "lazy\"", "\"lazy.\"", "focus?", "adhd.", "word", "sentence", "eleven",
            "constantly.", "almost!\"", "three", "start", "time,", "time.", "nine", "early", "exhausting", "cared,",
            "messy.", "careless.", "\"messy,\"", "\"careless\"", "criticism", "stung", "surprised", "explains.", "starting",
            "excuse.\"", "hurt.", "first", "line.\"", "sentence.", "send", "understanding", "support", "blame.", "limits.",
            "help", "teamwork.", "tiny.", "wall.", "person.", "diagnosis.", "professional", "smiles,", "ending"}


# ======================================================================== timeline (approved narration, tempo 1.25)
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
def screen(x: float, y: float, w: float, h: float, typed: str = "Hi Mark.", cursor: bool = True, lines_out: int = 0,
           tabs: int = 0, send_k: float = 0.0, sent: float = 0.0) -> str:
    """Laptop screen with the email to Mark: 'Hi Mark.', crossed-out first lines, browser tabs piling up, Send."""
    out = [f'<rect x="{x - 16}" y="{y - 16}" width="{w + 32}" height="{h + 32}" rx="22" fill="#2b2f3a"/>',
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#ffffff"/>']
    n = min(tabs, 12)
    tw = (w - 20) / max(1, n + 1)
    for i in range(n + 1):
        out.append(f'<rect x="{x + 10 + i * tw:.0f}" y="{y + 8}" width="{tw - 4:.0f}" height="34" rx="8" fill="{"#ffffff" if i == 0 else ["#ffd3a8", "#bde6ff", "#d8f5c8", "#ffd0e4"][i % 4]}" stroke="#d8dbe2" stroke-width="2"/>')
    out.append(f'<rect x="{x}" y="{y + 46}" width="{w}" height="4" fill="#eceef2"/>')
    out.append(txt(x + 30, y + 95, "To: Mark", 26, "#6d6f78", anchor="start"))
    out.append(f'<line x1="{x + 24}" y1="{y + 112}" x2="{x + w - 24}" y2="{y + 112}" stroke="#eceef2" stroke-width="3"/>')
    out.append(txt(x + 30, y + 165, typed, 40, INK, anchor="start", weight=800))
    if cursor:
        out.append(f'<rect x="{x + 34 + text_w(typed, 40) * 0.93:.0f}" y="{y + 132}" width="4" height="42" fill="{INK}"/>')
    for i in range(lines_out):  # first lines, started and crossed out
        yy = y + 210 + i * 34
        out.append(f'<rect x="{x + 30}" y="{yy}" width="{w * 0.55 - i * 30:.0f}" height="12" rx="6" fill="#cfd3dc"/>'
                   f'<line x1="{x + 24}" y1="{yy + 6}" x2="{x + 40 + w * 0.55 - i * 30:.0f}" y2="{yy + 6}" stroke="{ACCENT}" stroke-width="5"/>')
    bx, by = x + w - 150, y + h - 64
    out.append(f'<rect x="{bx - 10}" y="{by - 10}" width="140" height="68" rx="34" fill="{GOLD}" opacity="{0.6 * send_k:.2f}"/>'
               f'<rect x="{bx}" y="{by}" width="120" height="48" rx="24" fill="#2f80ed"/>' + txt(bx + 60, by + 34, "Sent ✓" if sent > 0.5 else "Send", 26, "#fff"))
    return "".join(out)


def desk_scene(t: float, mood: str = "day", ellie: dict | None = None, screen_svg: str = "", clock: float | None = None,
               ex: float = 700, coffee_hot: float = 1.0, night: float = 0.0, extra: str = "") -> str:
    """Ellie at her desk: window, plant, clock, laptop (screen faces the viewer on the right), coffee mug."""
    out = [backdrop(mood, t), f'<rect y="690" width="{W}" height="{H - 690}" fill="{MOODS[mood]["shadow"]}" opacity="0.22"/>',
           window(140, 120, 380, 320, t, night)]
    if clock is not None:
        out.append(wall_clock(640, 200, 70, clock))
    out.append(plant(1820, 700, 0.8, t))
    out.append(backlight(ex, 470, 1.2, mood) + person(ELLIE, ex, 470, 1.2, t, 1, **(ellie or dict(arms=(20, -110, 20, -110)))))
    out.append(table_front(780))
    out.append(mug(ex - 260, 760, 1.0) + (steam(t, ex - 260, 712, 1.0, 0.7 * coffee_hot) if coffee_hot > 0.05 else ""))
    if screen_svg:
        out.append(screen_svg)
    out.append(extra)
    return "".join(out)


def big_screen(t: float, **kw) -> str:
    return screen(1050, 220, 720, 460, **kw)


def phone(x: float, y: float, s: float, name: str, msgs: list[tuple[str, str, float]], buzz: float = 0.0) -> str:
    """Phone with a chat (msgs: (in/out, text, k pop-in))."""
    sh = math.sin(buzz * 60) * 8 * buzz
    b = [f'<rect x="-150" y="-280" width="300" height="560" rx="40" fill="#1f2230"/><rect x="-134" y="-250" width="268" height="500" rx="24" fill="#f4f5f8"/>',
         f'<rect x="-134" y="-250" width="268" height="70" rx="24" fill="#e4e7ef"/>' + txt(0, -205, name, 30, INK)]
    yy = -140
    for who, m, k in msgs:
        if k <= 0:
            continue
        w = min(230, text_w(m, 26) + 40)
        bx = -120 if who == "in" else 120 - w
        b.append(g(f'<rect x="{bx}" y="{yy}" width="{w:.0f}" height="58" rx="22" fill="{"#ffffff" if who == "in" else "#2f80ed"}"/>'
                   + txt(bx + w / 2, yy + 38, m, 24, INK if who == "in" else "#fff"), opacity=min(1, k * 3)))
        yy += 78
    return g("".join(b), f"translate({x + sh:.1f} {y}) scale({s})")


def label(x, y, text, k, col=ACCENT, size=56, rot=-4.0) -> str:
    """Hurtful label that slaps onto the scene (sticky-note style)."""
    if k <= 0:
        return ""
    w = text_w(text, size) + size * 1.1
    sc = lerp(1.8, 1.0, e_out(clamp(k)))
    return g(f'<rect x="{-w / 2:.0f}" y="{-size * 0.95:.0f}" width="{w:.0f}" height="{size * 1.5:.0f}" rx="10" fill="{col}" filter="url(#softshadow)"/>'
             + txt(0, size * 0.25, text, size, "#fff", font="Anton", weight=400), f"translate({x} {y}) rotate({rot}) scale({sc:.3f})", opacity=min(1, k * 3))


def tabs_burst(t: float, a: float, n: int, cx: float, cy: float) -> str:
    """Browser tabs multiplying out of a phone/screen."""
    out = []
    for i in range(n):
        k = e_back(prog(t, a + i * 0.08, a + i * 0.08 + 0.35))
        if k <= 0:
            continue
        ang = -2.6 + i * 0.47
        r = 170 + 40 * (i % 3)
        x, y = cx + math.cos(ang) * r * 1.6, cy + math.sin(ang) * r
        out.append(g(f'<rect x="-70" y="-24" width="140" height="48" rx="12" fill="{["#ffd3a8", "#bde6ff", "#d8f5c8", "#ffd0e4"][i % 4]}" stroke="#ffffff" stroke-width="4"/>'
                     + f'<rect x="-50" y="-6" width="70" height="10" rx="5" fill="#ffffff"/>',
                     f"translate({x:.0f} {y + 6 * math.sin(t * 3 + i):.0f}) rotate({wob(t, i, 3) * 6:.1f}) scale({k:.3f})"))
    return "".join(out)


def sticky(x, y, text, k, rot=-4.0, size=40) -> str:
    if k <= 0:
        return ""
    w = max(260, text_w(text, size) + 60)
    return g(f'<rect x="{-w / 2:.0f}" y="-80" width="{w:.0f}" height="160" fill="#ffe66d" filter="url(#softshadow)"/>' + txt(0, 14, text, size, INK),
             f"translate({x} {y}) rotate({rot}) scale({e_back(clamp(k)):.3f})")


def home(t: float, mood: str = "dusk", night: float = 0.6) -> str:
    out = [backdrop(mood, t), f'<rect y="690" width="{W}" height="{H - 690}" fill="{MOODS[mood]["shadow"]}" opacity="0.25"/>',
           window(1380, 120, 380, 320, t, night), '<rect x="140" y="200" width="200" height="150" rx="8" fill="#fff6ea"/><rect x="156" y="216" width="168" height="118" rx="4" fill="#9be3c8"/>']
    out.append('<rect x="560" y="120" width="10" height="160" fill="#3a2f28"/><path d="M500,280 L630,280 L600,220 L530,220 Z" fill="#ffcf7a"/>'
               '<ellipse cx="565" cy="300" rx="120" ry="30" fill="#ffe7a8" opacity="0.5"/>')
    return "".join(out)


def couple(t: float, e: dict, b: dict, mood: str = "dusk", night: float = 0.6, extra: str = "", table: bool = True) -> str:
    return (home(t, mood, night) + backlight(620, 470, 1.2, mood) + backlight(1300, 470, 1.2, mood)
            + person(ELLIE, 620, 470, 1.2, t, 2, **e) + person(BEN, 1300, 470, 1.2, t, 3, **b)
            + (table_front(800, "#a86f4a") if table else "") + extra)


def quote_card(t: float, k: float, lines: list[str], src: str, x: float = 960, y: float = 420, w: float = 1400) -> str:
    h = 120 + len(lines) * 70
    tf, bg = card(x - w / 2, y - h / 2, w, h, k)
    body = [bg, txt(x - w / 2 + 70, y - h / 2 + 120, "“", 160, ACCENT, font="Anton", weight=400)]
    for i, l in enumerate(lines):
        body.append(txt(x, y - h / 2 + 100 + i * 70, l, 48, INK, weight=800))
    body.append(txt(x, y + h / 2 - 24, src, 28, "#8a7f76", weight=800))
    return g("".join(body), tf)


# ======================================================================== scenes (one per narration paragraph)
def s00_email(t: float) -> str:
    T = tl()
    hrs = lerp(9.23, 16.67, e_io(prog(t, T.w(0, 12), T.w(0, 15) + 0.4)))
    tired = prog(t, T.w(0, 12), T.w(0, 15))
    sc = big_screen(t, typed="Hi Mark.", cursor=(t * 2) % 1 < 0.5)
    body = desk_scene(t, "golden", dict(arms=(20, -110, 20, -110), smile=lerp(0.3, -0.4, tired), worry=0.3 + 0.6 * tired, gaze=(1, 0.2), nod=6 * tired),
                      sc, clock=hrs, coffee_hot=1 - tired)
    hud(kinetic(t, T.w(0, 2), 960, 140, "A FIVE-MINUTE EMAIL", 80, "#fff", out_t=T.w(0, 7)))
    hud(kinetic(t, T.w(0, 8), 640, 340, "9:14", 72, "#fff", out_t=T.w(0, 12)))
    hud(kinetic(t, T.w(0, 13), 640, 340, "4:40", 84, GOLD))
    ring = pulse(t, T.w(0, 20), 1.0)
    if ring > 0:
        body += f'<ellipse cx="1170" cy="372" rx="{150 + 30 * ring:.0f}" ry="{60 + 12 * ring:.0f}" fill="none" stroke="{ACCENT}" stroke-width="10" opacity="{ring:.2f}"/>'
    return camera(body, t, zoom=1.0 + 0.12 * e_io(prog(t, T.w(0, 16), T.e(0))), cx=lerp(960, 1200, prog(t, T.w(0, 16), T.e(0))), cy=480)


def s01_lazy(t: float) -> str:
    T = tl()
    sc = big_screen(t, typed="Hi Mark.", cursor=(t * 2) % 1 < 0.5)
    body = desk_scene(t, "dusk", dict(arms=(20, -110, 20, -110), smile=-0.3, worry=0.8, gaze=(1, 0.2), nod=4), sc, clock=16.7, coffee_hot=0, night=0.4)
    lk = prog(t, T.w(1, 17), T.w(1, 17) + 0.35)
    body += label(700, 260, "LAZY", lk, size=90, rot=-8)
    hud(kinetic(t, T.w(1, 2), 960, 905, "NOT LAZY. TRYING ALL DAY.", 70, "#fff", out_t=T.w(1, 9)))
    hud(kinetic(t, T.w(1, 10), 960, 905, "TONIGHT, SOMEONE SHE LOVES...", 64, GOLD))
    return camera(body, t, zoom=1.04 + 0.08 * lk, cx=lerp(960, 760, lk), cy=480, shake=6 * pulse(t, T.w(1, 17), 0.4))


def s02_why(t: float) -> str:
    T = tl()
    out = [backdrop("plum", t), particles(t, 30, 2, (0, 0, W, H), col="#ffb36b", rmax=4, speed=10, opacity=0.4)]
    out.append(backlight(960, 500, 1.15, "plum") + person(ELLIE, 960, 500, 1.15, t, 4, smile=0.0, worry=0.6, gaze=(0, -0.3)))
    hud(kinetic(t, T.w(2, 1), 960, 150, "WHY CAN'T SHE JUST FOCUS?", 84, "#fff", out_t=T.w(2, 6)))
    tk = prog(t, T.w(2, 6), T.w(2, 8) + 0.3)
    if tk > 0:
        out.append(g(SE.title_tag(960, 210, "ELLIE HAS ADHD", 1, ACCENT, 52), opacity=min(1, tk * 3) * (1 - prog(t, T.w(2, 15), T.w(2, 16)))))
    wk = prog(t, T.w(2, 28), T.w(2, 30) + 0.3)
    if wk > 0:  # a hidden word in a card: we'll get to it
        tf, bg = card(1260, 230, 420, 240, wk, rot=4)
        out.append(g(bg + txt(1470, 330, "ONE WORD", 48, "#8a7f76", font="Anton", weight=400)
                     + '<rect x="1320" y="360" width="300" height="70" rx="14" fill="#3a2f55"/>' + txt(1470, 410, "? ? ?", 46, "#fff"), tf))
    sk = prog(t, T.w(2, 44), T.w(2, 45) + 0.3)
    if sk > 0:
        tf, bg = card(240, 230, 440, 240, sk, rot=-4)
        out.append(g(bg + txt(460, 330, "ONE SENTENCE", 46, "#8a7f76", font="Anton", weight=400) + '<rect x="300" y="360" width="320" height="70" rx="14" fill="#3a2f55"/>'
                     + txt(460, 410, "...", 46, "#fff"), tf))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s03_you(t: float) -> str:
    T = tl()
    out = [backdrop("teal", t)]
    out.append(backlight(560, 470, 1.15, "teal") + person(SE.YOU, 560, 470, 1.15, t, 5, arms=(20, -110, 20, -110), smile=0.1, worry=0.5, gaze=(1, 0)))
    out.append(table_front(790))
    tk = prog(t, T.w(3, 9), T.w(3, 9) + 0.4)
    out.append(sticky(1300, 330, "small task", tk, 3, 44))
    slide = prog(t, T.w(3, 20), T.e(3))
    for i in range(5):  # the day slides past: suns/moons sweeping across
        ph = (slide * 1.2 + i / 5) % 1
        if slide > 0:
            out.append(f'<circle cx="{lerp(2000, -100, ph):.0f}" cy="{620 - math.sin(math.pi * ph) * 380:.0f}" r="34" fill="#fff1c4" opacity="{0.8 * math.sin(math.pi * ph):.2f}"/>')
    hud(kinetic(t, T.w(3, 0), 960, 140, "MAYBE YOU KNOW AN ELLIE", 76, "#fff", out_t=T.w(3, 9)))
    hud(kinetic(t, T.w(3, 22), 960, 905, "THE WHOLE DAY SLIDES PAST IT", 72, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s04_start(t: float) -> str:
    T = tl()
    n = int(len("Hi Mark.") * prog(t, T.w(4, 24), T.we(4, 26)))
    sc = big_screen(t, typed="Hi Mark."[:n], cursor=True)
    body = desk_scene(t, "sunrise", dict(arms=(20, -110, 20, -110), smile=0.5, gaze=(1, 0.2)), sc, clock=9.23)
    tasks = cards_row(t, [1180, 1500], 790, ["confirm Thursday", "attach 1 file"], [T.w(4, 17), T.w(4, 20)], ["#ffffff", "#ffffff"], rot=(-3, 3), size=34)
    body += tasks
    hud(kinetic(t, T.w(4, 0), 960, 120, "9:14", 84, "#fff", out_t=T.w(4, 11)))
    return camera(body, t, zoom=1.03, cx=1000, cy=500)


def s05_phone(t: float) -> str:
    T = tl()
    lit = pulse(t, T.w(5, 2), 1.2)
    tabs = int(12 * prog(t, T.w(5, 16), T.w(5, 20) + 0.4))
    sc = big_screen(t, typed="Hi Mark.", cursor=False, tabs=tabs)
    cold = prog(t, T.w(5, 25), T.e(5))
    body = desk_scene(t, "day", dict(arms=(20, -110, 30, -150), smile=0.5, gaze=(-0.4, 0.8)), sc, coffee_hot=1 - cold, clock=lerp(9.3, 10.5, prog(t, T.s(5), T.e(5))))
    body += g(f'<rect x="-46" y="-80" width="92" height="160" rx="16" fill="#1f2230"/><rect x="-38" y="-70" width="76" height="140" rx="10" fill="{"#bfe3ff" if lit > 0 else "#3b3f4c"}"/>',
              f"translate(820 620) rotate(-10)")
    body += tabs_burst(t, T.w(5, 11), 12, 820, 560)
    if cold > 0:
        hud(kinetic(t, T.w(5, 25), 440, 905, "COLD COFFEE", 64, "#7fd1ff"))
    hud(kinetic(t, T.w(5, 19), 1400, 150, "1 TAB → 12", 80, "#fff"))
    return camera(body, t, zoom=1.03, cx=960, cy=520)


def s06_slips(t: float) -> str:
    T = tl()
    stage2 = t >= T.w(6, 17) - 0.1
    if not stage2:
        lines = int(4 * prog(t, T.w(6, 10), T.w(6, 16) + 0.3))
        sc = big_screen(t, typed="Hi Mark.", cursor=True, lines_out=lines, tabs=12)
        body = desk_scene(t, "day", dict(arms=(20, -110, 20, -110), smile=-0.1, worry=0.6, gaze=(1, 0.2)), sc, coffee_hot=0, clock=11.0)
        tk = e_back(prog(t, T.w(6, 5), T.w(6, 9) + 0.3))
        body += g(say(0, 0, "the email... the email... the email", 1, 34, think=True, fill="#3a2f55", col="#fff"), f"translate(700 120) scale({tk:.3f})")
        hud(kinetic(t, T.w(6, 13), 1410, 760, "4 FIRST LINES", 60, GOLD))
        return camera(body, t, zoom=1.03, cx=960, cy=520)
    # metaphor: attention slips like a hand off a wet glass
    out = [backdrop("teal", t), particles(t, 30, 6, (0, 0, W, H), col="#a6f2e2", rmax=4, speed=8, opacity=0.5)]
    gx, gy = 960, 560
    out.append(f'<path d="M{gx - 150},{gy - 260} L{gx + 150},{gy - 260} L{gx + 120},{gy + 260} L{gx - 120},{gy + 260} Z" fill="#d9f6ff" opacity="0.55" stroke="#ffffff" stroke-width="10"/>'
               f'<path d="M{gx - 130},{gy - 40} L{gx + 130},{gy - 40} L{gx + 118},{gy + 250} L{gx - 118},{gy + 250} Z" fill="#7fd1ff" opacity="0.5"/>')
    for k in range(8):
        ph = (t * 0.7 + k / 8) % 1
        out.append(f'<ellipse cx="{gx - 140 + (k * 41) % 280}" cy="{gy - 200 + ph * 420:.0f}" rx="8" ry="12" fill="#ffffff" opacity="{0.8 * (1 - ph):.2f}"/>')
    cyc = (t - T.w(6, 17)) % 1.6
    slip = e_in(prog(cyc, 0.6, 1.2))
    hx, hy = gx + 170, gy - 120 + slip * 260
    out.append(f'<path d="M{W},{hy + 40:.0f} L{hx + 40:.0f},{hy:.0f}" stroke="{ELLIE.shirt}" stroke-width="70" stroke-linecap="round"/>'
               f'<ellipse cx="{hx:.0f}" cy="{hy:.0f}" rx="60" ry="80" fill="{ELLIE.skin}"/>'
               + "".join(f'<rect x="{hx - 70:.0f}" y="{hy - 60 + j * 34:.0f}" width="70" height="26" rx="13" fill="{ELLIE.skin}"/>' for j in range(4)))
    hud(kinetic(t, T.w(6, 19), 960, 150, "HER ATTENTION SLIPS OFF IT", 80, "#fff"))
    return camera("".join(out), t, zoom=1.03, cx=960, cy=540)


def s07_ben_text(t: float) -> str:
    T = tl()
    buzz = pulse(t, T.w(7, 3), 0.8)
    msgs = [("in", "Did you send the Mark email?", prog(t, T.w(7, 9), T.w(7, 9) + 0.3)), ("out", "Almost!", prog(t, T.w(7, 18), T.w(7, 18) + 0.3))]
    out = [backdrop("sunrise", t), backlight(560, 480, 1.25, "sunrise"),
           person(ELLIE, 560, 480, 1.25, t, 7, arms=(20, -110, 20, -110), smile=lerp(0.2, -0.5, prog(t, T.w(7, 19), T.w(7, 22))),
                  worry=0.5 + 0.5 * prog(t, T.w(7, 22), T.w(7, 25)), gaze=(1, 0.4), blush=0.4 + 0.4 * prog(t, T.w(7, 22), T.w(7, 25)))]
    out.append(phone(1260, 520, 1.25, "Ben", msgs, buzz))
    hud(kinetic(t, T.w(7, 1), 960, 120, "1:00", 80, "#fff", out_t=T.w(7, 9)))
    hud(kinetic(t, T.w(7, 19), 560, 905, "IT'S NOT TRUE.", 76, GOLD))
    return camera("".join(out), t, zoom=1.03 + 0.06 * prog(t, T.w(7, 22), T.e(7)), cx=900, cy=500)


def s08_hours(t: float) -> str:
    T = tl()
    hrs = 11.0 if t < T.w(8, 9) else lerp(11.0, 14.0, e_io(prog(t, T.w(8, 9), T.w(8, 12) + 0.2)))
    sc = big_screen(t, typed="Hi Mark.", cursor=False, tabs=12, lines_out=4)
    body = desk_scene(t, "day", dict(arms=(20, -110, 20, -110), smile=-0.2, worry=0.7, gaze=(-0.6, -0.8) if t < T.w(8, 5) or t > T.w(8, 10) else (1, 0.2)),
                      sc, clock=hrs, coffee_hot=0)
    sp = prog(t, T.w(8, 9), T.w(8, 12))
    if 0 < sp < 1:  # time warp rings around the clock
        for k in range(3):
            body += f'<circle cx="640" cy="200" r="{80 + 60 * ((sp * 3 + k / 3) % 1):.0f}" fill="none" stroke="#fff" stroke-width="6" opacity="{0.6 * (1 - (sp * 3 + k / 3) % 1):.2f}"/>'
    hud(kinetic(t, T.w(8, 13), 960, 905, "WHERE DID THOSE THREE HOURS GO?", 68, GOLD))
    return camera(body, t, zoom=1.0 + 0.15 * e_io(prog(t, T.w(8, 2), T.w(8, 9))) * (1 - prog(t, T.w(8, 13), T.e(8))), cx=700, cy=330)


def s09_logo(t: float) -> str:
    T = tl()
    flash = t < T.w(9, 24)
    if flash:  # last week, 2 a.m., happily redesigning a logo
        out = [backdrop("night", t), particles(t, 40, 9, (0, 0, W, H), col="#a9c4ff", rmax=3, speed=6, opacity=0.5),
               f'<rect width="{W}" height="{H}" fill="#c8a27a" opacity="0.12"/>']
        out.append(backlight(560, 470, 1.2, "night") + person(ELLIE, 560, 470, 1.2, t, 9, arms=(20, -110, 20, -110), smile=1.0, happy_eyes=0.8, gaze=(1, 0.2)))
        out.append(table_front(780, "#5a4a6a"))
        rot = t * 40
        logo = (f'<rect x="1050" y="220" width="720" height="460" rx="8" fill="#ffffff"/>'
                + g(SE.star(0, 0, 120, GOLD) + f'<circle cx="0" cy="0" r="60" fill="{ACCENT}"/>', f"translate(1410 440) rotate({rot:.1f}) scale({1 + 0.1 * math.sin(t * 4):.3f})"))
        for k in range(6):
            out.append(f'<circle cx="{1100 + k * 120}" cy="640" r="22" fill="{["#ff6f91", "#ffc46b", "#2fae8a", "#5fb8ea", "#7a6fa8", ACCENT][k]}"/>')
        out.insert(4, f'<rect x="1034" y="204" width="752" height="492" rx="22" fill="#2b2f3a"/>' + logo)
        hud(kinetic(t, T.w(9, 4), 960, 120, "LAST WEEK, 2 A.M.", 76, "#fff"))
        hud(kinetic(t, T.w(9, 21), 560, 905, "LOVED EVERY MINUTE", 70, GOLD))
        hud(SE.title_tag(1410, 760, "NOBODY ASKED FOR IT", prog(t, T.w(9, 17), T.w(9, 17) + 0.3), "#7a6fa8", 36))
        return camera("".join(out), t, zoom=1.03, cx=960, cy=520)
    out = [backdrop("plum", t)]
    out.append(backlight(960, 500, 1.15, "plum") + person(ELLIE, 960, 500, 1.15, t, 9, smile=0.0, worry=0.5, gaze=(0, -0.3)))
    hud(kinetic(t, T.w(9, 25), 960, 160, "NOT \"CAN'T WORK\"", 84, "#fff"))
    hud(kinetic(t, T.w(9, 31), 960, 905, "CAN'T MAKE HERSELF START THIS", 72, GOLD))
    return camera("".join(out), t, zoom=1.04, cx=960, cy=520)


def s10_time(t: float) -> str:
    T = tl()
    out = [backdrop("paper", t)]
    k = prog(t, T.w(10, 11) - 0.2, T.w(10, 11) + 0.4)
    out.append(title_card(220, 140, 700, 300, k, [("2023 REVIEW", 140, ACCENT, 84), ("adults with ADHD and time", 220, INK, 40)]))
    sk = prog(t, T.w(10, 24), T.w(10, 29))
    n = 9
    for i in range(n):  # the studies it found: only nine in ten years
        kk = e_back(clamp(sk * n - i))
        if kk > 0:
            x, y = 1080 + (i % 3) * 230, 200 + (i // 3) * 170
            mixed = i in (2, 6)   # "a few didn't"
            col = "#2ba59a" if not mixed else "#c9c2b8"
            show = prog(t, T.w(10, 30), T.w(10, 33))
            out.append(g(f'<rect x="-90" y="-60" width="180" height="120" rx="14" fill="#ffffff" filter="url(#softshadow)"/>'
                         + "".join(f'<rect x="-60" y="{-34 + j * 24}" width="{120 - j * 20}" height="10" rx="5" fill="#e3dccf"/>' for j in range(3))
                         + (f'<circle cx="60" cy="38" r="20" fill="{col}" opacity="{show:.2f}"/>' if show > 0 else ""),
                         f"translate({x} {y}) scale({kk:.3f})"))
    hud(kinetic(t, T.w(10, 25), 1310, 760, "ONLY 9 STUDIES IN 10 YEARS", 58, INK, stroke="#fff"))
    hud(kinetic(t, T.w(10, 43), 560, 620, "STILL THIN", 84, ACCENT, stroke="#fff", out_t=T.w(10, 49)))
    lk = prog(t, T.w(10, 59), T.w(10, 61) + 0.3)
    if lk > 0:  # running late: Ellie hurrying, a clock spinning
        out.append(g(person(ELLIE, 560, 640 + walk_bob(t, True), 0.8, t, 10, smile=-0.1, worry=0.7, gaze=(1, 0),
                            arms=(8 + 14 * math.sin(t * 9), 4, 8 - 14 * math.sin(t * 9), 4)) + wall_clock(760, 540, 50, t * 2), opacity=lk))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s11_students(t: float) -> str:
    T = tl()
    out = [backdrop("day", t)]
    k = prog(t, T.w(11, 1), T.w(11, 3) + 0.4)
    out.append(title_card(160, 120, 620, 280, k, [("SMALL STUDY", 90, "#8a7f76", 40), ("54 STUDENTS", 180, ACCENT, 90), ("the Netherlands", 245, INK, 36)]))
    for i, p in enumerate(STUDENTS):
        sk = e_back(prog(t, T.w(11, 11) + i * 0.15, T.w(11, 11) + i * 0.15 + 0.4))
        if sk > 0:
            x = 1000 + i * 230
            out.append(g(person(p, x, 520, 0.7, t, 20 + i, smile=0.3, arms=(10, 30, 10, 30)), f"translate(0 {(1 - sk) * 80:.0f})", opacity=sk))
    out.append(table_front(800))
    ak = e_out(prog(t, T.w(11, 17), T.w(11, 33)))
    if ak > 0:  # link: more attention problems <-> more putting things off
        out.append(f'<rect x="980" y="300" width="{700 * ak:.0f}" height="20" rx="10" fill="{ACCENT}"/>')
        hud(kinetic(t, T.w(11, 20), 1330, 260, "ATTENTION ↔ PUTTING THINGS OFF", 50, "#fff"))
    hud(kinetic(t, T.w(11, 36), 480, 905, "AN EARLY FINDING", 76, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s12_list(t: float) -> str:
    T = tl()
    out = [backdrop("sunrise", t), table_front(700)]
    wk = prog(t, T.w(12, 3), T.w(12, 6))
    out.append(f'<rect x="600" y="160" width="700" height="520" rx="12" fill="#fffbe6" filter="url(#softshadow)" transform="rotate(-2 950 420)"/>')
    out.append(txt(950, 250, "TO DO", 56, INK, font="Anton", weight=400, opacity=wk))
    ek = prog(t, T.w(12, 14), T.w(12, 15) + 0.3)
    out.append(txt(700, 350, "Email Mark", 64, "#2b4a8a", anchor="start", opacity=ek))
    uk = prog(t, T.w(12, 17), T.w(12, 20))
    for j in range(3):
        kk = clamp(uk * 3 - j)
        if kk > 0:
            out.append(f'<path d="M700,{372 + j * 14} L{700 + 330 * kk:.0f},{370 + j * 14}" stroke="{ACCENT}" stroke-width="6" stroke-linecap="round"/>')
    pk = prog(t, T.w(12, 21), T.e(12))
    cols = ["#ff6f91", "#ffc46b", "#2fae8a", "#5fb8ea", "#7a6fa8", "#E0552B", "#3a2f55"]
    for i, c in enumerate(cols):  # pens: picking the right color, again and again
        sel = int(t * 2.5) % len(cols) == i and pk > 0
        out.append(g(f'<rect x="-14" y="-110" width="28" height="200" rx="10" fill="{c}"/><path d="M-14,90 L0,130 L14,90 Z" fill="{c}"/>',
                     f"translate({1420 + i * 60} {520 - (40 if sel else 0)}) rotate({-8 + 3 * math.sin(t + i):.1f})", opacity=1 if pk > 0 else 0.0))
    out.append(person(ELLIE, 300, 520, 1.0, t, 12, arms=(20, -110, 20, -110), smile=0.5, gaze=(1, 0)))
    hud(kinetic(t, T.w(12, 1), 960, 120, "3:00: GET ORGANIZED", 76, "#fff", out_t=T.w(12, 21)))
    hud(kinetic(t, T.w(12, 23), 1600, 905, "20 MINUTES: WHICH PEN?", 60, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=520)


def s13_exhausted(t: float) -> str:
    T = tl()
    sc = big_screen(t, typed="Hi Mark.", cursor=(t * 2) % 1 < 0.5, tabs=12, lines_out=4)
    body = desk_scene(t, "dusk", dict(arms=(20, -110, 20, -110), smile=-0.6, worry=1.0, gaze=(0, 0.8), nod=12), sc, clock=16.67, coffee_hot=0, night=0.5)
    hud(kinetic(t, T.w(13, 0), 960, 120, "4:40", 84, GOLD, out_t=T.w(13, 8)))
    hud(kinetic(t, T.w(13, 26), 960, 905, "THE PART NOBODY SEES", 74, "#fff", out_t=T.w(13, 31)))
    hud(kinetic(t, T.w(13, 31), 960, 905, "IT'S EXHAUSTING", 84, GOLD))
    return camera(body, t, zoom=1.03 + 0.1 * prog(t, T.w(13, 26), T.e(13)), cx=760, cy=460)


def s14_ben_home(t: float) -> str:
    T = tl()
    wk = e_io(prog(t, T.w(14, 2), T.w(14, 4) + 0.5))
    bx = lerp(2200, 1450, wk)
    sc = big_screen(t, typed="Hi Mark.", cursor=False, tabs=12, lines_out=4)
    body = desk_scene(t, "dusk", dict(arms=(20, -110, 20, -110), smile=-0.4, worry=0.9, gaze=(1, 0), nod=6), sc, clock=18.0, coffee_hot=0, night=0.8)
    body += backlight(bx, 470, 1.2, "dusk") + person(BEN, bx, 470 + walk_bob(t, 0 < wk < 1), 1.2, t, 14, smile=-0.1, worry=0.4, gaze=(-0.8, 0.4), nod=5,
                                                  arms=(30, -20, 8, 4))
    hud(kinetic(t, T.w(14, 0), 960, 120, "6:00", 80, "#fff"))
    hud(kinetic(t, T.w(14, 12), 1450, 905, "HE'S TIRED TOO", 66, GOLD))
    return camera(body, t, zoom=1.02, cx=1100, cy=520)


def s15_cared(t: float) -> str:
    T = tl()
    b = dict(smile=-0.5, worry=0.2, gaze=(-1, 0), mouth_open=talk(t, T.s(15), T.e(15), 2), arms=(8, 4, 60, -80))
    e = dict(smile=-0.5, worry=0.9, gaze=(1, 0.3), nod=6, blush=0.5)
    lines = [("You were home all day.", 0), ("It's one email.", 5), ("If you really cared, you'd just do it.", 8)]
    bub = "".join(say(1300, 110 + i * 100, l, prog(t, T.w(15, wi), T.w(15, wi) + 0.3), 40, (1300, 300) if i == 2 else None, width_chars=40)
                  for i, (l, wi) in enumerate(lines))
    body = couple(t, e, b, extra=bub)
    return camera(body, t, zoom=1.04 + 0.08 * prog(t, T.w(15, 8), T.e(15)), cx=lerp(960, 1100, prog(t, T.w(15, 8), T.e(15))), cy=480)


def s16_words(t: float) -> str:
    T = tl()
    out = [backdrop("night", t), particles(t, 30, 16, (0, 0, W, H), col="#a9c4ff", rmax=3, speed=6, opacity=0.4)]
    out.append(backlight(960, 500, 1.2, "night") + person(ELLIE, 960, 500, 1.2, t, 16, smile=-0.4, worry=0.9, gaze=(0, 0.6), nod=8,
                                                       mouth_open=talk(t, T.w(16, 2), T.we(16, 3), 1)))
    out.append(say(960, 140, '"I know."', prog(t, T.w(16, 2), T.w(16, 2) + 0.3) * (1 - prog(t, T.w(16, 5), T.w(16, 6))), 50, (960, 280)))
    for i, (wd, wi, x, y, r) in enumerate([("MESSY", 12, 520, 300, -10), ("CARELESS", 13, 1400, 360, 8), ("LAZY", 14, 960, 200, -4)]):
        out.append(label(x, y, wd, prog(t, T.w(16, wi), T.w(16, wi) + 0.3), ACCENT if wd == "LAZY" else "#7a6fa8", 70, r))
    hud(kinetic(t, T.w(16, 5), 960, 905, "HER WHOLE LIFE", 74, GOLD))
    return camera("".join(out), t, zoom=1.03, cx=960, cy=520)


def s17_sheffield(t: float) -> str:
    T = tl()
    stage2 = t >= T.w(17, 34) - 0.2
    out = [backdrop("paper", t)]
    if not stage2:
        k = prog(t, T.w(17, 3), T.w(17, 8) + 0.4)
        out.append(title_card(200, 140, 760, 330, k, [("UNIVERSITY OF SHEFFIELD", 100, "#8a7f76", 38), ("162 ADULTS", 200, ACCENT, 100),
                                                      ("with ADHD or strong ADHD traits", 270, INK, 36)]))
        qk = prog(t, T.w(17, 20), T.w(17, 23) + 0.3)
        out.append(say(1400, 330, "What criticism do you get from the people closest to you?", qk, 44, width_chars=26))
        hud(kinetic(t, T.w(17, 3), 960, 905, "ONE OPEN QUESTION", 70, INK, stroke="#fff"))
    else:
        out.append(cards_row(t, [460, 860, 1260, 1620], 330, ["disorganized", "running late", "forgetting", "losing focus"],
                             [T.w(17, 45), T.w(17, 46), T.w(17, 48), T.w(17, 49)], ["#ffffff"] * 4, size=40))
        hud(kinetic(t, T.w(17, 41), 960, 160, "MOST CRITICIZED: ATTENTION", 72, INK, stroke="#fff"))
        for wd, wi, x in (("MESSY", 59, 560), ("CARELESS", 60, 960), ("LAZY", 62, 1360)):
            out.append(label(x, 640, wd, prog(t, T.w(17, wi), T.w(17, wi) + 0.3), ACCENT if wd == "LAZY" else "#7a6fa8", 76, (-5, 3, -3)[["MESSY", "CARELESS", "LAZY"].index(wd)]))
        lk = pulse(t, T.w(17, 62) + 0.3, 1.6)
        if lk > 0:
            out.append(f'<ellipse cx="1360" cy="630" rx="{200 + 30 * lk:.0f}" ry="{90 + 14 * lk:.0f}" fill="none" stroke="{ACCENT}" stroke-width="10" opacity="{lk:.2f}"/>')
            hud(kinetic(t, T.w(17, 62) + 0.3, 1360, 880, "THERE'S THAT WORD", 60, ACCENT, stroke="#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s18_quote(t: float) -> str:
    T = tl()
    out = [backdrop("plum", t)]
    k = prog(t, T.w(18, 14) - 0.3, T.w(18, 14) + 0.3)
    out.append(quote_card(t, k, ["implying that it is an easy task", "and if I really cared about", "getting it done I would"],
                          "a participant, Sheffield study (about their mother)", y=380))
    bk = prog(t, T.w(18, 33), T.w(18, 33) + 0.4)
    if bk > 0:
        out.append(g(person(BEN, 960, 860, 0.8, t, 18, smile=-0.4, gaze=(0, -0.5), arms=None), opacity=bk))
        hud(kinetic(t, T.w(18, 33), 960, 905, "ALMOST EXACTLY WHAT BEN SAID", 70, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s19_stung(t: float) -> str:
    T = tl()
    out = [backdrop("dusk", t)]
    hide = prog(t, T.w(19, 12), T.w(19, 15))
    hard = prog(t, T.w(19, 16), T.w(19, 20))
    x = 960
    out.append(backlight(x, 500, 1.15, "dusk") + person(ELLIE, x, 500, 1.15, t, 19, smile=-0.3, worry=0.8, gaze=(0, 0.5),
                                                     arms=(20, -110, 20, -110) if hide > 0 else (8, 4, 8, 4)))
    for i, (wd, r) in enumerate((("MESSY", -8), ("CARELESS", 6), ("LAZY", -3))):  # labels sting, stick to her
        out.append(label(x + (-260, 260, 0)[i], 600 + (0, 30, 140)[i], wd, prog(t, T.w(19, 3) + i * 0.15, T.w(19, 3) + i * 0.15 + 0.3), "#7a6fa8" if i < 2 else ACCENT, 44, r))
    if hide > 0:
        out.append(g(f'<rect x="-160" y="-90" width="320" height="180" rx="12" fill="#ffffff" filter="url(#softshadow)"/>' + txt(0, 15, "diagnosis", 44, "#8a7f76"),
                     f"translate(400 380) rotate(-6) scale({e_back(hide):.3f})") + g(f'<rect x="250" y="290" width="300" height="180" rx="12" fill="#3a2f55"/>', opacity=hide * 0.85))
        hud(kinetic(t, T.w(19, 12), 400, 560, "HIDDEN", 54, "#fff"))
    if hard > 0:
        out.append(g(f'<rect x="1340" y="{560 - 40 * k}" width="200" height="34" rx="6" fill="{["#f2c46b", "#7fd1ae", "#ff8a8a", "#8ab8ff"][k % 4]}"/>' for k in range(int(8 * hard))) if False else "")
        for k in range(int(8 * hard)):
            out.append(f'<rect x="1340" y="{620 - 40 * k}" width="220" height="34" rx="6" fill="{["#f2c46b", "#7fd1ae", "#ff8a8a", "#8ab8ff"][k % 4]}"/>')
        hud(kinetic(t, T.w(19, 17), 1450, 760, "TWICE AS HARD", 54, GOLD))
    hud(kinetic(t, T.w(19, 3), 960, 140, "IT STUNG DEEPLY", 80, "#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=520)


def s20_stay(t: float) -> str:
    T = tl()
    out = [backdrop("golden", t)]
    out.append(backlight(560, 500, 1.1, "golden") + person(ELLIE, 560, 500, 1.1, t, 20, smile=0.1, worry=0.6, gaze=(1, 0)))
    out.append(backlight(1360, 500, 1.1, "golden") + person(BEN, 1360, 500, 1.1, t, 21, smile=0.0, worry=0.4, gaze=(-1, 0)))
    for x, wi in ((560, 5), (1360, 8)):
        rk = pulse(t, T.w(20, wi), 1.2)
        if rk > 0:
            out.append(f'<circle cx="{x}" cy="420" r="{230 + 30 * rk:.0f}" fill="none" stroke="#fff" stroke-width="10" opacity="{rk:.2f}"/>')
    hud(kinetic(t, T.w(20, 15), 960, 905, "THE NEXT PART SURPRISED ME", 72, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s21_explains(t: float) -> str:
    T = tl()
    ex = prog(t, T.w(21, 12), T.w(21, 13) + 0.3)
    body = couple(t, dict(smile=lerp(-0.2, 0.2, ex), worry=0.6, gaze=(1, 0), arms=(8, 4, lerp(8, 60, ex), lerp(4, -80, ex)), mouth_open=talk(t, T.w(21, 12), T.e(21) + 0.3, 1) * 0.6),
                  dict(smile=0.0, worry=0.3, gaze=(-1, 0)), night=1.0)
    ak = prog(t, T.w(21, 9), T.w(21, 11))
    if ak > 0:
        body += g(SE.title_tag(620, 140, "NO \"SORRY\"", 1, "#7a6fa8", 44), opacity=ak * (1 - prog(t, T.w(21, 12), T.w(21, 13))))
    hud(kinetic(t, T.w(21, 12), 960, 905, "SHE EXPLAINS", 84, GOLD))
    return camera(body, t, zoom=1.02, cx=960, cy=520)


def s22_shows(t: float) -> str:
    T = tl()
    out = [backdrop("night", t), particles(t, 30, 22, (0, 0, W, H), col="#a9c4ff", rmax=3, speed=6, opacity=0.4)]
    items = [(T.w(22, 5), lambda: tabs_burst(t, T.w(22, 5), 11, 420, 380)),
             (T.w(22, 8), lambda: screen(760, 180, 420, 300, typed="Hi Mark.", cursor=False, lines_out=4)),
             (T.w(22, 12), lambda: mug(1550, 400, 2.0))]
    for a, fn in items:
        if t >= a - 0.1:
            out.append(g(fn(), opacity=min(1, (t - a + 0.1) * 3)))
    hud(kinetic(t, T.w(22, 5), 420, 620, "11 TABS", 60, "#fff"))
    hud(kinetic(t, T.w(22, 8), 970, 620, "4 FIRST LINES", 60, "#fff"))
    hud(kinetic(t, T.w(22, 12), 1550, 620, "COLD COFFEE", 60, "#7fd1ff"))
    qk = prog(t, T.w(22, 18), T.w(22, 18) + 0.3)
    if qk > 0:
        out.append(g(person(ELLIE, 960, 900, 0.7, t, 22, smile=0.1, worry=0.6, gaze=(0, -0.6), arms=None, mouth_open=talk(t, T.w(22, 18), T.e(22), 2) * 0.6), opacity=qk))
        hud(kinetic(t, T.w(22, 32), 960, 790, "STARTING IS THE HARD PART", 66, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s23_excuse(t: float) -> str:
    T = tl()
    q = prog(t, T.w(23, 9), T.w(23, 9) + 0.3)
    a = prog(t, T.w(23, 17), T.w(23, 17) + 0.3)
    body = couple(t, dict(smile=-0.2, worry=0.8, gaze=(1, 0.2), mouth_open=talk(t, T.w(23, 17), T.e(23), 1) * 0.6, blush=0.5),
                  dict(smile=0.0, worry=0.6, gaze=(-1, 0), mouth_open=talk(t, T.w(23, 9), T.we(23, 13), 2) * 0.6), night=1.0,
                  extra=say(1300, 140, '"Why didn\'t you tell me?"', q * (1 - a), 46, (1300, 300))
                  + say(620, 140, '"Every time I try, it sounds like an excuse."', a, 44, (620, 300), width_chars=26))
    return camera(body, t, zoom=1.03 + 0.06 * a, cx=lerp(1100, 800, a), cy=500)


def s24_hurt(t: float) -> str:
    T = tl()
    flip = prog(t, T.w(24, 9), T.w(24, 11) + 0.4)
    out = [backdrop("dusk", t)]
    out.append(backlight(1300, 480, 1.25, "dusk") + person(BEN, 1300, 480, 1.25, t, 24, smile=lerp(-0.2, 0.1, flip), worry=0.3 + 0.6 * flip, gaze=(-0.8, 0.2), tilt=-6 * flip))
    inner_a = backdrop("paper", t, w=800, h=500) + txt(400, 270, '"she doesn\'t care"', 64, INK)
    out.append(dream(220, 140, 760, 475, inner_a, 1 - 0.0 * flip, t=t, pop=flip, tail=(1060, 380)))
    if flip > 0:
        hk = e_back(prog(t, T.w(24, 16), T.w(24, 18) + 0.3))
        inner_b = backdrop("sunrise", t, w=800, h=500) + heart_path(400, 230, 5.0 * hk + 0.01, fill=ACCENT) + txt(400, 440, "she cared so much it hurt", 46, "#fff", stroke=INK, sw=8)
        out.append(dream(220, 140, 760, 475, inner_b, flip, t=t, tail=(1060, 380)))
    out.append(burst(600, 380, t, T.w(24, 9)))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=520)


def s25_first_line(t: float) -> str:
    T = tl()
    sit = e_io(prog(t, T.w(25, 8), T.w(25, 13)))
    bx = lerp(1600, 1150, sit)
    sc = screen(1250, 240, 560, 360, typed="Hi Mark.", cursor=(t * 2) % 1 < 0.5)
    out = [desk_scene(t, "sunrise", dict(arms=(20, -110, 20, -110), smile=0.4, gaze=(1, 0)), sc, clock=9.0, ex=700, coffee_hot=1.0)]
    out.append(backlight(bx, 470, 1.15, "sunrise") + person(BEN, bx, 480, 1.15, t, 25, smile=0.7, gaze=(-1, 0.2), arms=(30, -100, 8, 4),
                                                         mouth_open=talk(t, T.w(25, 19), T.we(25, 23), 2) * 0.6))
    out.append(mug(bx - 120, 760, 1.0) + steam(t, bx - 120, 712, 1.0))
    ck = prog(t, T.w(25, 3), T.w(25, 7))
    if ck > 0:
        out.append(g(say(1000, 130, '"just focus"', 1, 46) + f'<line x1="880" y1="130" x2="{880 + 240 * ck:.0f}" y2="130" stroke="{ACCENT}" stroke-width="10" stroke-linecap="round"/>',
                     opacity=1 - prog(t, T.w(25, 8), T.w(25, 10))))
    sk = prog(t, T.w(25, 19), T.w(25, 19) + 0.3)
    out.append(say(bx, 130, '"Read me the first line."', sk, 50, (bx, 300)))
    hud(kinetic(t, T.w(25, 24), 960, 905, "THAT'S THE SENTENCE", 84, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=1000, cy=520)


def s26_sent(t: float) -> str:
    T = tl()
    send = prog(t, T.w(26, 5), T.w(26, 6))
    sc = screen(1250, 240, 560, 360, typed="Hi Mark, Thursday works.", cursor=False, send_k=1 - send, sent=send)
    out = [desk_scene(t, "golden", dict(arms=(20, -110, 20, -110), smile=0.9, happy_eyes=send, gaze=(1, 0)), sc, clock=9.1, ex=700, coffee_hot=1.0)]
    out.append(person(BEN, 1150, 480, 1.15, t, 25, smile=0.9, gaze=(-1, 0.2)))
    out.append(burst(1630, 560, t, T.w(26, 6), GOLD))
    hud(kinetic(t, T.w(26, 1), 960, 140, "5 MINUTES", 90, "#fff"))
    hud(kinetic(t, T.w(26, 9), 600, 905, "COFFEE STILL HOT", 70, GOLD))
    return camera("".join(out), t, zoom=1.03, cx=1000, cy=520)


def s27_understanding(t: float) -> str:
    T = tl()
    out = [backdrop("sunrise", t), particles(t, 30, 27, (0, 0, W, H), col="#fff1c4", rmax=5, speed=14, opacity=0.5)]
    hud(kinetic(t, T.w(27, 6), 960, 130, "UNDERSTANDING CHANGED THINGS", 72, "#fff", out_t=T.w(27, 23)))
    lk = prog(t, T.w(27, 20), T.w(27, 22) + 0.3)
    van = prog(t, T.w(27, 27), T.w(27, 29) + 0.4)
    if lk > 0 and t < T.w(27, 38):
        out.append(g(label(560, 420, "LAZY", lk, ACCENT, 90, -6), opacity=1 - van))
        for i in range(10):
            if 0 < van < 1:
                a = i * 0.63
                out.append(f'<circle cx="{560 + math.cos(a) * 260 * van:.0f}" cy="{420 + math.sin(a) * 160 * van:.0f}" r="{12 * (1 - van):.0f}" fill="{ACCENT}"/>')
    qk = prog(t, T.w(27, 24), T.w(27, 25) + 0.3)
    if t < T.w(27, 38):
        out.append(g(quote_card(t, qk, ["The criticism has vanished entirely", "now that we both understand", "why I struggle."], "a participant, Sheffield study",
                                x=1250, y=430, w=1100), opacity=1))
    else:
        ck = prog(t, T.w(27, 38), T.w(27, 39) + 0.4)
        out.append(g(cards_row(t, [600, 1320], 440, ["UNDERSTANDING", "SUPPORT"], [T.w(27, 42), T.w(27, 47)], ["#9be3c8", "#ffe66d"], size=54), opacity=ck))
        out.append(f'<path d="M820,440 L1100,440" stroke="#fff" stroke-width="14" stroke-linecap="round" opacity="{ck:.2f}"/><polygon points="1130,440 1090,415 1090,465" fill="#fff" opacity="{ck:.2f}"/>')
        hud(kinetic(t, T.w(27, 49), 960, 760, "IN PLACE OF BLAME", 80, GOLD, out_t=T.w(27, 52)))
    ck = prog(t, T.w(27, 52), T.w(27, 53) + 0.3)
    if ck > 0:  # channel CTA (soft, story-linked): Ellie and Ben together + our own animated Subscribe button
        out.append(g(backdrop("sunrise", t) + backlight(700, 470, 1.15, "sunrise") + backlight(1220, 470, 1.15, "sunrise")
                     + person(ELLIE, 700, 470, 1.15, t, 27, smile=0.9, happy_eyes=0.5, gaze=(1, 0))
                     + person(BEN, 1220, 470, 1.15, t, 28, smile=0.9, gaze=(-1, 0)) + heart_path(960, 260, 2.2 * e_back(ck) + 0.01, fill=ACCENT),
                     opacity=ck))
        hud(kinetic(t, T.w(27, 62), 760, 905, "STORIES LIKE THIS ONE", 70, GOLD))
        hud(subscribe_button(t, T.w(27, 62)))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s28_limits(t: float) -> str:
    T = tl()
    out = [backdrop("paper", t)]
    items = [("Written answers online, people who chose to take part", T.w(28, 5)), ("How criticism felt, not how often it happens", T.w(28, 19)),
             ("Student study: small, mostly women, no diagnosis", T.w(28, 31)), ("Time research: scarce and mixed", T.w(28, 48)),
             ("Ellie's story: one example, not everyone's", T.w(28, 57))]
    for i, (s, a) in enumerate(items):
        k = e_out(prog(t, a, a + 0.5))
        if k > 0:
            y = 240 + i * 135
            out.append(g(f'<rect x="240" y="{y - 55}" width="1440" height="110" rx="24" fill="#ffffff" filter="url(#softshadow)"/>'
                         f'<circle cx="310" cy="{y}" r="32" fill="{ACCENT}"/>' + txt(310, y + 15, "!", 44, "#fff") + txt(370, y + 15, s, 42, INK, anchor="start"),
                         f"translate({(1 - k) * 80:.0f} 0)", opacity=k))
    hud(kinetic(t, T.w(28, 0), 960, 120, "A FEW HONEST LIMITS", 80, INK, stroke="#fff"))
    return camera("".join(out), t, zoom=1.0, cx=960, cy=540)


def s29_three(t: float) -> str:
    T = tl()
    out = [backdrop("sunrise", t), backlight(330, 500, 1.0, "sunrise"), person(ELLIE, 330, 500, 1.0, t, 29, smile=0.6, gaze=(0.8, -0.4)),
           backlight(620, 500, 1.0, "sunrise"), person(BEN, 620, 500, 1.0, t, 30, smile=0.6, gaze=(0.8, -0.4))]
    for i in range(3):
        k = e_back(prog(t, T.w(29, 9) + i * 0.25, T.w(29, 9) + i * 0.25 + 0.4))
        if k > 0:
            out.append(g('<circle cx="0" cy="0" r="110" fill="#ffffff" filter="url(#softshadow)"/>' + txt(0, 46, str(i + 1), 130, ACCENT, font="Anton", weight=400),
                         f"translate({1040 + i * 290} {520 + 12 * math.sin(t * 2 + i):.0f}) scale({k:.3f})"))
    hud(kinetic(t, T.w(29, 9), 1330, 220, "THREE SMALL THINGS", 84, "#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s30_tip1(t: float) -> str:
    T = tl()
    sw = prog(t, T.w(30, 7), T.w(30, 7) + 0.4)
    body = couple(t, dict(smile=0.3 + 0.4 * sw, gaze=(1, 0)), dict(smile=0.6, gaze=(-1, 0), mouth_open=talk(t, T.w(30, 7), T.we(30, 11), 2) * 0.6, arms=(8, 4, 40, -60)),
                  mood="sunrise", night=0.0, table=True)
    body += g(say(1300, 200, '"Just focus."', 1, 46) + f'<line x1="1170" y1="200" x2="{1170 + 260 * sw:.0f}" y2="200" stroke="{ACCENT}" stroke-width="10"/>', opacity=1 - sw)
    body += say(1300, 200, '"What would help you start?"', sw, 46, (1300, 320))
    hud(tip_banner(t, T.s(30), "1", "Swap \"just focus\" for a question"))
    hud(kinetic(t, T.w(30, 17), 960, 905, "BLAME → TEAMWORK", 84, GOLD))
    return camera(body, t, zoom=1.02, cx=960, cy=520)


def s31_tip2(t: float) -> str:
    T = tl()
    out = [backdrop("teal", t)]
    lower = e_io(prog(t, T.w(31, 23), T.w(31, 25) + 0.5)) * 0.6 + e_io(prog(t, T.w(31, 33), T.w(31, 37) + 0.5)) * 0.25
    wh = 520 * (1 - lower)
    for r in range(int(wh // 70) + 1):  # brick wall
        y = 820 - (r + 1) * 70
        if y < 820 - wh:
            break
        for c in range(4):
            x = 1060 + c * 150 + (75 if r % 2 else 0)
            out.append(f'<rect x="{x}" y="{y}" width="144" height="64" rx="6" fill="#c9733f" stroke="#9c4f2a" stroke-width="4"/>')
    sk = prog(t, T.w(31, 10), T.w(31, 13))
    out.append(cards_row(t, [600], 200, ["write one line"], [T.w(31, 10)], ["#ffe66d"], size=54) if sk > 0 else
               cards_row(t, [600], 200, ["write the email"], [T.s(31)], ["#ffffff"], size=54))
    ex = lerp(700, 1280, e_io(prog(t, T.w(31, 25), T.e(31))))
    out.append(backlight(ex, 520, 1.0, "teal") + person(ELLIE, ex, 520 - (40 if lower > 0.7 else 0), 1.0, t, 31, smile=0.2 + 0.6 * lower, worry=0.5 * (1 - lower), gaze=(1, 0)))
    bk = prog(t, T.w(31, 26), T.w(31, 29))
    if bk > 0:
        out.append(g(person(BEN, ex - 300, 520, 1.0, t, 32, smile=0.7, gaze=(1, 0)), opacity=bk))
    out.append(f'<rect x="0" y="820" width="{W}" height="260" fill="{MOODS["teal"]["shadow"]}" opacity="0.4"/>')
    hud(tip_banner(t, T.s(31), "2", "Make the opening step tiny"))
    hud(kinetic(t, T.w(31, 23), 1360, 905, "LOWER THE WALL", 76, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s32_tip3(t: float) -> str:
    T = tl()
    out = [backdrop("golden", t)]
    sk = e_out(prog(t, T.w(32, 1), T.w(32, 6)))
    out.append(backlight(1260, 480, 1.15, "golden") + person(ELLIE, 1260, 480, 1.15, t, 32, smile=0.6, gaze=(-0.6, 0)))
    out.append(g(f'<rect x="-180" y="-80" width="360" height="160" rx="22" fill="#ffffff" filter="url(#softshadow)"/>' + txt(0, 15, '"she forgot"', 46, INK),
                 f"translate({lerp(1260, 520, sk):.0f} 300)", opacity=sk))
    nk = prog(t, T.w(32, 9), T.w(32, 16))
    if nk > 0:
        out.append(g(f'<rect x="-230" y="-80" width="460" height="160" rx="22" fill="#3a2f55"/>' + txt(0, 15, '"she doesn\'t care"', 44, "#fff")
                     + f'<line x1="-210" y1="0" x2="{-210 + 420 * prog(t, T.w(32, 14), T.w(32, 16) + 0.3):.0f}" y2="0" stroke="{ACCENT}" stroke-width="12"/>',
                     "translate(520 560)", opacity=nk))
        hud(kinetic(t, T.w(32, 9), 520, 440, "≠", 120, "#fff"))
    yk = prog(t, T.w(32, 27), T.w(32, 31))
    if yk > 0:
        out.append(say(1260, 140, "...and how you talk to yourself", yk, 40, (1260, 280), think=True))
    hud(tip_banner(t, T.s(32), "3", "Separate the behavior from the person"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s33_pro(t: float) -> str:
    T = tl()
    out = [backdrop("sunrise", t), plant(1700, 700, 1.0, t),
           backlight(620, 470, 1.15, "sunrise"), person(ELLIE, 620, 470, 1.15, t, 33, smile=0.4, worry=0.3, gaze=(1, 0), mouth_open=talk(t, T.w(33, 11), T.e(33), 2) * 0.4),
           backlight(1300, 470, 1.15, "sunrise"), person(COUNSELOR, 1300, 470, 1.15, t, 34, smile=0.6, gaze=(-1, 0)), table_front(800, "#a86f4a")]
    out.append(mug(900, 780, 0.9) + steam(t, 900, 730, 0.8) + mug(1050, 780, 0.9))
    hud(kinetic(t, T.w(33, 7), 960, 140, "THAT ISN'T A DIAGNOSIS", 76, "#fff", out_t=T.w(33, 11)))
    hud(kinetic(t, T.w(33, 12), 960, 140, "A PROFESSIONAL CAN HELP", 76, GOLD))
    return camera("".join(out), t, zoom=1.03, cx=960, cy=520)


def s34_friday(t: float) -> str:
    T = tl()
    drift = prog(t, T.w(34, 9), T.w(34, 11))
    see = prog(t, T.w(34, 14), T.w(34, 15) + 0.3)
    sc = screen(1250, 240, 560, 360, typed="Hi Mark." if t < T.w(35, 0) else "Hi Mark.", cursor=(t * 2) % 1 < 0.5)
    out = [desk_scene(t, "day", dict(arms=(20, -110, 20, -110), smile=lerp(0.2, 0.7, see), gaze=(lerp(1, -0.6, drift * (1 - see)), lerp(0, -0.6, drift * (1 - see)))),
                      sc, clock=9.1, ex=700)]
    out.append(sticky(1180, 300, '"First line?"', prog(t, T.w(34, 15), T.w(34, 16) + 0.3), -6, 46))
    hud(kinetic(t, T.w(34, 1), 960, 120, "FRIDAY", 84, "#fff", out_t=T.w(34, 7)))
    return camera("".join(out), t, zoom=1.02 + 0.1 * see, cx=lerp(960, 1150, see), cy=lerp(520, 380, see))


def s35_smiles(t: float) -> str:
    T = tl()
    n = int(len("Hi Mark, quick update on Thursday.") * prog(t, T.w(35, 3), T.e(35) + 0.3))
    sc = screen(1250, 240, 560, 360, typed="Hi Mark, quick update on Thursday."[:max(8, n)][:28], cursor=True)
    out = [desk_scene(t, "golden", dict(arms=(20, -110, 20, -110), smile=0.95, happy_eyes=0.6, gaze=(1, 0)), sc, clock=9.2, ex=700)]
    out.append(sticky(1180, 300, '"First line?"', 1.0, -6, 46))
    return camera("".join(out), t, zoom=1.06, cx=1000, cy=420)


def s36_end(t: float) -> str:
    T = tl()
    out = [backdrop("night", t), particles(t, 40, 36, (0, 0, W, H), col="#a9c4ff", rmax=4, speed=10, opacity=0.6)]
    out.append(backlight(360, 470, 1.0, "night") + person(LENA, 360, 470, 1.0, t, 180, smile=0.4, worry=0.3, arms=(8, 4, 150, 170 + 25 * math.sin(t * 8)), gaze=(0.6, 0)))
    out.append(f'<circle cx="1700" cy="140" r="50" fill="#fff4d0"/><circle cx="1720" cy="128" r="46" fill="{MOODS["night"]["top"]}"/>')
    k = e_back(prog(t, T.s(36), T.s(36) + 0.5))
    out.append(g('<rect x="900" y="230" width="880" height="495" rx="26" fill="#ffffff" opacity="0.3" stroke="#ffffff" stroke-width="8" stroke-dasharray="26 16"/>',
                 f"translate(1340 478) scale({k:.3f}) translate(-1340 -478)"))
    hud(kinetic(t, T.w(36, 9), 1340, 170, "ENDING THE DAY", 70, "#fff"))
    ak = prog(t, T.w(36, 13), T.w(36, 13) + 0.4)
    if ak > 0:
        yy = 800 + 8 * math.sin(t * 6)
        out.append(f'<path d="M640,{yy:.0f} L860,{yy:.0f}" stroke="#fff" stroke-width="14" stroke-linecap="round" opacity="{ak:.2f}"/>'
                   f'<polygon points="890,{yy:.0f} 850,{yy - 25:.0f} 850,{yy + 25:.0f}" fill="#fff" opacity="{ak:.2f}"/>')
    out.append(txt(960, 1045, "The Human Side · Psychology Stories", 30, "#ffffff", weight=800, opacity=0.9))
    return camera("".join(out), t, zoom=1.0, cx=960, cy=540)


# ======================================================================== compositor
SCENES = [  # (scene, transition in, warmth, light leak)
    (s00_email, "cut", 0.3, 0.2), (s01_lazy, "cut", 0.0, 0.0), (s02_why, "flash", 0.0, 0.0), (s03_you, "zoom", 0.2, 0.2),
    (s04_start, "whip", 0.4, 0.3), (s05_phone, "cut", 0.3, 0.2), (s06_slips, "zoom", 0.2, 0.0), (s07_ben_text, "whip", 0.4, 0.3),
    (s08_hours, "cut", 0.2, 0.0), (s09_logo, "flash", 0.0, 0.0), (s10_time, "whip", 0.2, 0.0), (s11_students, "whip", 0.2, 0.2),
    (s12_list, "zoom", 0.5, 0.4), (s13_exhausted, "fade", 0.0, 0.0), (s14_ben_home, "cut", 0.1, 0.0), (s15_cared, "cut", 0.1, 0.0),
    (s16_words, "zoom", -0.2, 0.0), (s17_sheffield, "flash", 0.2, 0.0), (s18_quote, "whip", 0.1, 0.0), (s19_stung, "fade", 0.0, 0.0),
    (s20_stay, "flash", 0.5, 0.4), (s21_explains, "fade", 0.2, 0.2), (s22_shows, "zoom", 0.0, 0.0), (s23_excuse, "cut", 0.2, 0.2),
    (s24_hurt, "zoom", 0.3, 0.3), (s25_first_line, "flash", 0.6, 0.5), (s26_sent, "cut", 0.7, 0.6), (s27_understanding, "whip", 0.5, 0.4),
    (s28_limits, "whip", 0.2, 0.0), (s29_three, "whip", 0.5, 0.4), (s30_tip1, "whip", 0.4, 0.3), (s31_tip2, "whip", 0.3, 0.2),
    (s32_tip3, "whip", 0.6, 0.5), (s33_pro, "fade", 0.4, 0.2), (s34_friday, "flash", 0.4, 0.3), (s35_smiles, "cut", 0.7, 0.6),
    (s36_end, "fade", 0.3, 0.3),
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
    ev = [(0.0, "tap", 0.5), (T.w(0, 13), "riser", 0.4), (T.w(1, 17), "hit", 1.0), (T.w(2, 8), "pop", 0.6),
          (T.w(2, 28), "pop", 0.6), (T.w(2, 44), "pop", 0.6), (T.w(5, 2), "buzz", 0.9), (T.w(5, 16), "sparkle", 0.5),
          (T.w(6, 17), "whoosh", 0.7), (T.w(7, 3), "buzz", 1.0), (T.w(7, 18), "send", 0.6), (T.w(7, 19), "heartbeat", 0.8),
          (T.w(8, 9), "rewind", 0.8), (T.w(9, 24), "hit", 0.7), (T.w(10, 43), "hit", 0.6), (T.w(12, 17), "pop", 0.5),
          (T.w(13, 31), "heartbeat", 0.9), (T.w(14, 2), "whoosh", 0.5), (T.w(15, 8), "hit", 0.8), (T.w(16, 12), "hit", 0.7),
          (T.w(16, 13), "hit", 0.7), (T.w(16, 14), "hit", 1.0), (T.w(17, 59), "hit", 0.7), (T.w(17, 60), "hit", 0.7),
          (T.w(17, 62), "hit", 1.0), (T.w(18, 33), "pop", 0.6), (T.w(20, 15), "riser", 0.5), (T.w(21, 12), "sparkle", 0.7),
          (T.w(22, 32), "hit", 0.6), (T.w(24, 9), "pop", 1.0), (T.w(24, 16), "sparkle", 1.0), (T.w(25, 24), "sparkle", 1.0),
          (T.w(26, 5), "send", 1.0), (T.w(26, 6), "sparkle", 0.9), (T.w(27, 27), "sparkle", 0.8), (T.w(27, 62), "pop", 0.7), (T.w(27, 62) + 1.3, "tap", 0.8), (T.w(30, 7), "pop", 0.7),
          (T.w(31, 23), "whoosh", 0.6), (T.w(32, 14), "back", 0.8), (T.w(34, 15), "pop", 0.8), (T.w(35, 1), "sparkle", 0.9)]
    for i, (_, trans, *_r) in enumerate(SCENES):
        if i and trans in ("whip", "zoom"):
            ev.append((st[i], "whoosh", 0.6))
    for k in range(8):
        ev.append((T.w(4, 24) + k * 0.09, "tap", 0.5))
    for k in range(10):
        ev.append((T.w(35, 3) + k * 0.12, "tap", 0.5))
    return ev


def build_audio(out_wav: Path) -> Path:
    T = tl()
    narr = read_wav(NARRATION)
    music = music_bed(T.duration, [(0, "tense"), (T.s(2), "quiet"), (T.s(4), "lift"), (T.s(7), "tense"), (T.s(10), "quiet"),
                                   (T.s(12), "lift"), (T.s(13), "quiet"), (T.s(15), "tense"), (T.s(17), "quiet"), (T.s(20), "lift"),
                                   (T.s(23), "quiet"), (T.s(25), "warm"), (T.s(28), "quiet"), (T.s(29), "warm"), (T.s(33), "quiet"),
                                   (T.s(34), "warm"), (T.s(36), "end")])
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
    fs = Path(__file__).with_name("fake_scenarios_animated.py").read_text(encoding="utf-8").split("# ======================================================================== scenes")[0]
    common = (inspect.getsource(frame), repr(TRANS), sorted(KEYWORDS), MANIFEST.read_bytes(), END_HOLD, CAP_Y, CAP_SIZE, se_shared, fs)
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
