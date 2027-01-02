"""Moving shots for "Why You Feel Relieved When the Date Is Over" (people-who-prefer-being-single).

STAGE: MOVING SAMPLE of shots 3, 4, 35, 36 (owner, 2026-12-31: "اوکیه، نمونهٔ متحرک رو بساز"). The other shots wait for the owner's OK.
Every function takes t = seconds on the narration clock. Sets, colours and the character rig are the ones of the storyboard
(stories/single_life_anim.py); what is new here is the acting: shoulders that move on their own (the neck gets shorter, the head stays),
planted feet, and hands that follow a little later.

Run:  python stories/single_life_motion.py sheet OUT.png        # key moments, fast check
      python stories/single_life_motion.py sample OUT.mp4       # the joined sample with narration and captions
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.character import _mix, _shade, _shoe, _taper, character as rig, ease_io  # noqa: E402
from modules.style import P  # noqa: E402
from stories.single_life_anim import HOME, INK, LENA, POLITE, ROOT, E, R, cam, counter_phone, doc, glow, hall, hands, kitchen  # noqa: E402

AUDIO = ROOT / "data/projects/people-who-prefer-being-single/audio"


def K(t, *keys, fn=ease_io):
    """Value at t between keys (time, value): eased from each key to the next. Numbers or expression dicts."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if t < b:
            return _mix(u, v, fn((t - a) / (b - a)))
    return keys[-1][1]


def fall(u):
    """Lets go: starts slowly, lands with weight, settles a touch above the lowest point."""
    u = max(0.0, min(1.0, u))
    return 1.10 * (u / .72) ** 2.2 if u < .72 else 1.10 - .10 * ease_io((u - .72) / .28)


def damped(t, t0, amp, hz=1.1, decay=1.5):
    return amp * math.exp(-decay * (t - t0)) * math.sin(2 * math.pi * hz * (t - t0)) if t > t0 else 0.0


# ------------------------------------------------------------------------------------------------ the acting figure
def legs(p, x, y, s, feet) -> str:
    """Legs from the hips to two given feet: a planted foot stays where it is while the body moves over it."""
    c = p["pants"]
    o = f'<path d="M{x - 88 * s},{y + 284 * s} H{x + 88 * s} L{x + 82 * s},{y + 372 * s} Q{x},{y + 392 * s} {x - 82 * s},{y + 372 * s} Z" fill="{c}"/>'
    for d, (fx, fy) in zip((-1, 1), feet):
        hx, hy, col = x + d * 46 * s, y + 318 * s, c if d > 0 else _shade(c, -.12)
        dx, dy = fx - hx, fy - hy
        L = min(math.hypot(dx, dy), 419.9 * s)
        a = (215 ** 2 - 205 ** 2) * s * s / (2 * L) + L / 2
        b = math.sqrt(max(0, (215 * s) ** 2 - a * a))
        side = min(1, abs(dx - d * 12 * s) / (60 * s))                      # stepping: a real knee; standing: it bends toward us, so barely sideways
        b = -b * side
        b -= d * min(9 * s, abs(b) + 6 * s) * (1 - side)
        q = math.hypot(dx, dy)
        kx, ky = hx + dx / q * a + dy / q * b, hy + dy / q * a - dx / q * b
        o += _taper((hx, hy), (kx, ky), 76 * s, 58 * s, col) + _taper((kx, ky), (fx, fy), 58 * s, 54 * s, col) + R(fx - 30 * s, fy - 10 * s, 60 * s, 12 * s, _shade(c, -.2), 5 * s, .55) + _shoe(fx, fy + 4 * s, s, d, p["shoes"])
    return o


def lena(t, x, y, s, e, up=lambda t: 0.0, nod=0.0, sink=0.0, p=LENA, feet=None, pose=(-106, 290, 106, 290), held=None, seed="lena-single", **kw) -> str:
    """up(t) = how high the shoulders are (units of s, 0 = normal). The head keeps its place, so the neck shortens or lengthens;
    hands arrive ~0.1 s after the shoulders. nod = head down, sink = knees give way."""
    u = up(t)
    lag = max(-5.0, min(5.0, .35 * (u - up(t - .08))))                    # small: a big delay would push the elbows out like wings
    yy = y + sink * s
    ft = feet or [(x + d * 58 * s, y + 732 * s) for d in (-1, 1)]
    o = E((ft[0][0] + ft[1][0]) / 2, y + 770 * s, 150 * s, 22 * s, "#3a2a1e", .16) + legs(p, x, yy, s, ft)
    lx, ly, rx, ry = pose
    o += rig(p, x, yy - u * s, s, t, expr=e, head_dy=nod + .68 * u, pose=hands(lx, ly + lag, rx, ry + lag), full=False, shadow=False, seed=seed, held=held, **kw)
    return f'<g filter="url(#lift)">{o}</g>'


HOOK = (812, 336)
CARRY = [(-47, 187), (-53, -20), (-27, -33), (0, -32), (30, -33), (56, -17), (46, 190), (0, 210)]     # over her arm
HUNG = [(-66, 340), (-58, 120), (-54, 30), (0, 0), (46, 30), (52, 120), (60, 340), (0, 340)]          # on the hook


def coat(x, y, k, rot=0.0) -> str:
    q = [(x + a[0] + (b[0] - a[0]) * k, y + a[1] + (b[1] - a[1]) * k) for a, b in zip(CARRY, HUNG)]
    f = [f"{a:.1f},{b:.1f}" for a, b in q]
    return (f'<g transform="rotate({rot:.2f} {x} {y})"><path d="M{f[0]} L{f[1]} Q{f[2]} {f[3]} Q{f[4]} {f[5]} L{f[6]} Q{f[7]} {f[0]} Z" fill="#a8876a"/>'
            f'<path d="M{q[3][0] + 4:.1f},{q[3][1] + 12:.1f} L{q[7][0] + 4:.1f},{q[7][1] - 6:.1f}" stroke="{_shade("#a8876a", -.16)}" stroke-width="5"/></g>')


# ------------------------------------------------------------------------------------------------ expressions
TIRED = dict(brow_in=2, brow_out=-1, eye=.72, smile=.12, open=0)
BREATH = dict(brow_in=4, brow_out=2, eye=.9, smile=.05, open=.10)
REST = dict(brow_in=3, brow_out=0, eye=.04, smile=.38, open=.06)          # eyes closed, breath out
FINALLY = dict(brow_in=2, brow_out=0, eye=.04, smile=.66, open=0)
TENSE = dict(brow_in=8, brow_out=2, eye=1.12, smile=-.22, open=0)
CUT = dict(brow_in=8, brow_out=-1, eye=.04, smile=-.12, open=.08)         # eyes closed, brows still tight
NOTICE = dict(brow_in=7, brow_out=1, eye=1.02, smile=-.16, open=0)


# ------------------------------------------------------------------------------------------------ shots
def shot3(t):
    """7.5-10.3 She steps in, hangs up the coat, pushes the door shut with her heel."""
    s, y = .76, 330
    opn = K(t, (7.5, .45), (7.95, 1), (9.55, 1), (10.3, .10))
    x = K(t, (7.5, 566), (7.62, 570), (8.62, 668), (9.3, 668), (9.62, 676), (10.3, 660))
    fy = y + 732 * s

    def foot(*k):                                                         # (start, end, x0, x1, lift)
        fx, up = k[0][2], 0
        for a, b, x0, x1, h in k:
            if t >= a:
                q = min(1, (t - a) / (b - a))
                fx, up = x0 + (x1 - x0) * ease_io(q), h * math.sin(math.pi * q)
        return fx, fy - up
    L, Rr = foot((7.9, 8.3, 522, 624, 24), (9.3, 9.62, 624, 508, 40), (9.68, 10.16, 508, 612, 14)), foot((7.5, 7.9, 610, 676, 22), (8.3, 8.6, 676, 712, 14))
    bob = -5 * abs(math.sin((x - 566) / 34))
    k = K(t, (8.92, 0), (9.16, 1))
    hung = t >= 9.1
    reach = K(t, (8.42, 0), (8.96, 1), (9.16, 1), (9.62, 0))
    hx, hy = (HOOK[0] - x) / s, (HOOK[1] - 6 - y) / s
    low = (40, 170) if t < 9.1 else (106, 288)
    pose = (-106 + 22 * reach, 288, low[0] + (hx - low[0]) * reach + 40 * math.sin(math.pi * reach), low[1] + (hy - low[1]) * reach)
    o = hall(True, opn, coat=False)
    if hung:
        o += coat(*HOOK, k, damped(t, 9.1, 7))
    held = None if hung else (lambda h, s_: coat(h[1][0] + (HOOK[0] - h[1][0]) * k, h[1][1] + (HOOK[1] - h[1][1]) * k, k, 5 * math.sin((x - 566) / 17) * (x < 667)))
    o += lena(t, x, y + bob, s, K(t, (8.5, TIRED), (8.8, POLITE), (9.2, POLITE), (9.6, TIRED)), up=lambda q: 5 * K(q, (8.4, 0), (8.95, 1), (9.2, 1), (9.6, 0)),
              feet=(L, Rr), pose=pose, held=held, look=[(7, .35), (8.25, .8), (9.2, -.7), (10.0, .1)], tilt=K(t, (8.4, -1), (8.9, 3), (9.3, 0)), lean=K(t, (7.5, 3), (8.6, 1), (9.3, 0), (9.6, 4), (10.2, -1)))
    return doc(cam(o, K(t, (7.5, 1.0), (10.3, 1.07), fn=lambda u: u), 960 - 40 * (t - 7.5) / 2.8, 540))


def drop_home(t, breath, go, more=None):
    """The shoulders at home: a full breath, a short hold, a slow even fall; later a second, deeper breath out."""
    v = K(t, (breath, 0), (breath + .6, 29))
    if t > go:
        v = 29 - 36 * K(t, (go, 0), (go + .72, 1), fn=fall)
    if more and t > more:
        v += K(t, (more, 0), (more + .35, 5), (more + 1.15, -6))
    return v


def drop_escape(t, go):
    """The shoulders in the kitchen: held at her ears, then gone in a quarter of a second, like a cut string."""
    return 31 - 44 * K(t, (go, 0), (go + .30, 1), fn=fall)


def shot4(t):
    """10.3-15.0 Frame A. The door clicks, a breath in, the shoulders come down."""
    go = 11.80
    up = lambda q: drop_home(q, 10.82, go, 13.45)  # noqa: E731
    f = K(t, (go + .08, 0), (go + .9, 1))
    more = K(t, (13.55, 0), (14.4, 1))
    o = hall(True, K(t, (10.3, .10), (10.5, 0), fn=lambda u: u * u), coat=False) + coat(*HOOK, 1, damped(t, 9.1, 7, decay=.9))
    o += lena(t, K(t, (10.3, 520), (10.62, 500)), 372, .70, K(t, (10.55, TIRED), (11.0, BREATH), (11.8, BREATH), (12.3, REST), (13.5, REST), (14.2, FINALLY)), up=up,
              nod=2 - 5 * K(t, (10.85, 0), (11.4, 1), (11.85, 1), (12.4, 0)) + 9 * f + 3 * more, sink=9 * f + 3 * more, tilt=K(t, (11.9, 0), (12.8, 5), (13.6, 5), (14.6, 8)),
              lean=K(t, (10.3, 2), (10.7, -1)), look=[(10, .25), (10.7, 0)])
    o += glow(1200, 560, 700, .16 * f + .14 * more)
    return doc(cam(o, K(t, (10.3, 1.52), (15.0, 1.66), fn=lambda u: u), 640 - 30 * (t - 10.3) / 4.7, 470), "happiness")


def sponge(rot):
    return lambda h, s: f'<g transform="rotate({rot:.1f} {h[1][0]} {h[1][1]})">{R(h[1][0] - 50 * s, h[1][1] + 6 * s, 100 * s, 42 * s, "#e6b75a", 12)}</g>'


GO = 170.80          # "dropped"
BOTH = 176.16        # "shoulders" in "Same shoulders"


def escape_up(t):
    if t < 175.5:
        return drop_escape(t, GO) + K(t, (172.7, 0), (174.6, 7))
    if t < BOTH:
        return K(t, (175.5, -6), (176.05, 31))
    return drop_escape(t, BOTH) + K(t, (177.6, 0), (180.6, 34))


def escape(t) -> str:
    """Lena at the counter, one take through 35 and 36."""
    f = K(t, (GO + .08, 0), (GO + .42, 1), (173.7, 1), (174.5, .35), (175.5, .35), (176.0, .1), (BOTH + .08, .1), (BOTH + .42, 1), (177.7, 1), (179.6, .25))
    e = K(t, (GO + .02, TENSE), (GO + .2, CUT), (173.6, CUT), (174.15, NOTICE), (175.7, NOTICE), (176.0, TENSE), (BOTH + .04, TENSE), (BOTH + .24, CUT), (177.7, CUT), (178.2, NOTICE), (180.6, dict(NOTICE, brow_in=9, smile=-.28)))
    grip = K(t, (GO + .1, 0), (GO + .5, 1))
    away = K(t, (GO + .15, 0), (GO + 1.1, 1), (173.8, 1), (174.6, .4), (177.8, .4), (179.6, .1))
    lit = K(t, (172.4, .55), (173.0, .30), (178.2, .30), (178.7, .55), (180.8, .42))
    return kitchen(True, .45) + counter_phone(True, lit) + lena(t, 500 - 5 * away, 372, .70, e, p=HOME, seed="lena-kitchen", up=escape_up, nod=6 + 19 * f, sink=6 * f, tilt=9 * f, lean=5 - 5 * away,
                                                               look=[(169, .6), (174.0, .62), (176.0, .3), (178.0, .6)], gaze_y=K(t, (173.6, .7), (176, .7), (176.2, .4), (178.3, .75)),
                                                               pose=(-106, 290, 100 + 4 * grip, 272 + 18 * grip), held=sponge(2 + 13 * grip))


TINT = f'<rect width="1920" height="1080" fill="#cfd9e4" opacity=".35" style="mix-blend-mode:multiply"/>'


def home_again(t) -> str:
    """Last Friday, beside tonight: the same start, but this side stays down."""
    up = lambda q: drop_home(q, 175.5, BOTH, 178.7)  # noqa: E731
    f, more = K(t, (BOTH + .08, 0), (BOTH + .9, 1)), K(t, (178.6, 0), (180.2, 1))
    return (hall(True, 0, coat=False) + coat(*HOOK, 1, .7 * math.sin(t * 2.1)) + glow(1000, 560, 760, .16 + .5 * more) + lena(t, 500, 372, .70, K(t, (176.1, BREATH), (176.6, REST), (178.7, REST), (179.6, FINALLY)), up=up, nod=-2 + 12 * f + 3 * more, sink=9 * f, tilt=5 * f + 3 * more))


def shot35_36(t):
    """169.6-181.0 Frame B, held on the recorded pause; then last Friday slides in beside it. No cut: tonight cools while she watches the phone."""
    q = K(t, (175.32, 0), (176.02, 1))
    push = K(t, (169.6, 0), (174.6, 1), fn=lambda u: u)
    k, cx, cy, dx = 1.52 + .10 * push, 640 - 25 * push, 470, 0
    k, cx, cy, dx = (a + (b - a) * q for a, b in zip((k, cx, cy, dx), (1.4, 500, 500, 480)))
    k += .05 * K(t, (176.2, 0), (181, 1), fn=lambda u: u)
    b = cam(escape(t), k, cx, cy, dx=dx) + TINT
    cold = K(t, (177.6, 0), (180.6, 1))
    if cold:
        b += f'<rect width="1920" height="1080" fill="#8fabc4" opacity="{.40 * cold:.3f}" style="mix-blend-mode:multiply"/>'
    if q <= 0:
        return doc(b)
    X = 968 * q
    a = cam(home_again(t), k if q >= 1 else 1.4, 500, 500, dx=-480 + (X - 968))
    return doc(f'<clipPath id="ka">{R(X, 0, 1920, 1080, "#fff")}</clipPath><g clip-path="url(#ka)">{b}</g><clipPath id="kb">{R(0, 0, max(0.1, X), 1080, "#fff")}</clipPath><g clip-path="url(#kb)">{a}</g>' + R(X - 16, 0, 16, 1080, "#fffaf3"))


SCENES = [("s3", 7.5, 10.3, shot3), ("s4", 10.3, 15.0, shot4), ("s35", 169.6, 181.0, shot35_36)]


# ------------------------------------------------------------------------------------------------ output
def frame(t):
    return next(fn for _, a, b, fn in SCENES if a <= t < b)(t)


def sheet(out, times, cols=4, cw=480) -> None:
    import tempfile
    from concurrent.futures import ThreadPoolExecutor

    from PIL import Image

    from modules.illustration_kit import render_svg
    from stories.single_life_anim import sheets
    with tempfile.TemporaryDirectory() as td, ThreadPoolExecutor(4) as ex:
        fs = list(ex.map(lambda q: (f"{q[1]:.2f}", render_svg(frame(q[1]), Path(td) / f"{q[0]}.png", 1920, 1080)), enumerate(times)))
        sheets(fs, str(Path(out).with_suffix("")), cols=cols, cw=cw, per=40)


def _part(a):
    from modules.svg_anim import render_animation
    fn, t0, t1, png = a
    return render_animation(fn, t0, t1, png, 1920, 1080)


def sample(out: Path, only=()) -> None:
    """only = scene names to draw again; the other parts are reused."""
    from modules.video_editor import build_ass, word_caption_events
    out = Path(out)
    work = out.parent / f"{out.stem}_parts"
    work.mkdir(parents=True, exist_ok=True)
    jobs = []
    for name, a, b, fn in SCENES:
        n = round((b - a) * 30)
        cuts = list(range(0, n, 72)) + [n]
        if len(cuts) > 2 and cuts[-1] - cuts[-2] < 24:
            cuts.pop(-2)
        jobs += [(fn, a + i / 30, a + j / 30, work / f"{name}_{i:04d}.png") for i, j in zip(cuts, cuts[1:])]
    with ProcessPoolExecutor(4) as ex:
        todo = [j for j in jobs if not only or j[3].name.split('_')[0] in only or not j[3].with_suffix('.anim.json').exists()]
        list(ex.map(_part, todo))
    clips = [j[3].with_suffix('.anim.mp4') for j in jobs]
    (work / "list.txt").write_text("".join(f"file '{c}'\n" for c in clips))
    words, shift, cutsa = json.loads((AUDIO / "manifest.json").read_text())["words"], 0.0, []
    ws = []
    for a, b in ((7.5, 15.0), (169.6, 181.0)):
        ws += [{**w, "start": w["start"] - a + shift, "end": min(w["end"], b) - a + shift} for w in words if a <= w["start"] < b - .4]
        cutsa.append(f"[1:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b - a - .12}:d=0.12[a{len(cutsa)}]")
        shift += b - a
    ass = build_ass(1920, 1080, [], None, False).rstrip("\n") + "\n" + "\n".join(word_caption_events(ws)) + "\n"
    (work / "cap.ass").write_text(ass)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", work / "list.txt", "-i", AUDIO / "narration.wav", "-filter_complex",
                    ";".join(cutsa) + f";[a0][a1]concat=n=2:v=0:a=1[a];[0:v]ass={work / 'cap.ass'}:fontsdir={ROOT / 'assets/fonts'},format=yuv420p[v]", "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)


if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        sheet(sys.argv[2], [float(q) for q in sys.argv[3:]] or [7.5, 7.8, 8.1, 8.45, 8.7, 8.98, 9.2, 9.45, 9.65, 9.95, 10.25, 10.35, 10.7, 11.45, 11.95, 12.2, 12.55, 13.8, 14.9, 169.7,
                                                                170.78, 170.92, 171.1, 172.5, 174.0, 174.9, 175.6, 175.85, 176.1, 176.3, 176.8, 177.5, 178.6, 180.0, 180.95])
    else:
        sample(Path(sys.argv[2]), sys.argv[3:])
