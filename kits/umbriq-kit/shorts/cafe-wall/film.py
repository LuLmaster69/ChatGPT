"""Straight Lines: the café wall illusion. UMBRIQ Short, approach: first-3-second participation.
The wall builds itself in the first second, the question lands while you are already looking, and the
viewer ends by testing it with a ruler. Every tile row and mortar line is drawn exactly horizontal.
    python film.py [speak|voice|sheet|film|qa]
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
while not os.path.isdir(os.path.join(ROOT, "nk")):
    ROOT = os.path.dirname(ROOT)
sys.path.insert(0, ROOT)
from nk.core import *
from nk import brand

SLUG, TITLE = "cafe-wall", "Straight Lines"
LINES = [
    ("Do these lines look sloped to you?", 1.4),
    "They're perfectly straight and parallel. Watch the tiles line up.",
    "It's the café wall illusion, named by Richard Gregory in 1973, after a café in Bristol.",
    "The trick is shifted rows of dark and light tiles, with a thin mortar line in a shade between the two.",
    ("Don't trust me. Pause, and hold a ruler against your screen.", 0.6),
]
T, D, SHEET = [], [0.0], []
DARK, LIGHT, MORTAR, PLASTER, RED = (22, 22, 26), (246, 243, 236), (126, 126, 126), (236, 230, 218), (214, 58, 46)
TW, TH = 52, 34                     # smaller tiles, more rows: the slope reads more strongly on a phone
SHIFTS = [0, 13, 26, 13] * 3 + [0, 13]
WY = 196                            # top of the wall
WALL = (0, WY, 480, WY + len(SHIFTS) * TH)
QA_STILL, QA_CLEAR = [], []


def s(i): return T[i][0]
def e(i): return T[i][1]


def setup(t, d):
    T[:] = t
    D[0] = d
    SHEET[:] = [0.25, 0.6, 1.2, s(1) + 1.0, s(1) + 2.4, s(1) + 3.4, s(2) + 2, s(3) + 2.5, s(3) + 5, s(4) + 1.5, d - 0.6]
    # the wall must stay clean while the viewer looks at it and while they test it
    QA_CLEAR[:] = [(0.9, e(0) + 1.2, WALL), (s(4), d - 1.6, WALL)]
    QA_STILL[:] = [(s(4) - 0.6, d - 1.1)]


def drift(t):
    """The whole wall drifts slowly sideways (every row by the same amount, so the lines stay horizontal),
    except while the viewer holds a ruler to it."""
    t = min(t, s(4)) if T else t
    return -7.0 * t


def wall(c, t, align=0.0, mortar=1.0):
    pan = drift(t) % (2 * TW)
    for r, sh in enumerate(SHIFTS):
        y = WY + r * TH
        # build-in: each row slides in from alternating sides in the first second
        u = eout(t, 0.04 * r, 0.04 * r + 0.55)
        slide = (1 - u) * (520 if r % 2 else -520)
        off = sh * (1 - align) + slide + pan
        c.rect(0, y, 480, y + TH, fill=LIGHT, a=min(1, u * 3))
        for q in range(-3, 10):
            x = off + q * 2 * TW
            c.rect(x, y, x + TW, y + TH, fill=DARK, a=min(1, u * 3))
        if mortar > 0:
            c.rect(0, y + TH - 1.2, 480, y + TH + 1.2, fill=MORTAR, a=mortar * min(1, u * 3))


def frame(t, k):
    i = max([j for j in range(len(T)) if t >= s(j) - 0.2] or [0])
    a = lambda j, d0=0.0, d1=0.45: ss(t, s(j) + d0, s(j) + d0 + d1)
    c = Canvas(PLASTER)
    align = 0.0
    if i == 1:
        align = ss(t, s(1) + 0.9, s(1) + 2.4) * (1 - ss(t, e(1) + 0.2, e(1) + 1.0))
    wall(c, t, align)
    if i == 1:   # red rules over each mortar line once the tiles have lined up
        ra = ss(t, s(1) + 2.6, s(1) + 3.0) * (1 - ss(t, e(1), e(1) + 0.5))
        for r in range(1, len(SHIFTS)):
            y = WY + r * TH
            c.line([(0, y), (480, y)], fill=RED, width=1.6, a=ra)
    if i == 0:
        c.text(240, 120, "Sloped?", 46, "disp-b", DARK, a=ss(t, 0.15, 0.5))
    elif i == 1:
        c.text(240, 120, "Perfectly straight.", 36, "disp-b", DARK, a=a(1))
    elif i == 2:
        c.text(240, 108, "the café wall illusion", 30, "disp-b", DARK, a=a(2))
        c.text(240, 150, "Richard Gregory, 1973", 20, "inter-sb", DARK, a=a(2, 1.2))
    elif i == 3:
        c.text(240, 108, "shifted rows", 30, "disp-b", DARK, a=a(3))
        c.text(240, 150, "+ a mid-grey mortar line", 22, "inter-sb", DARK, a=a(3, 2.2))
    else:
        c.text(240, 108, "Pause.", 44, "disp-b", DARK, a=a(4))
        c.text(240, 152, "Check with a ruler.", 24, "inter-sb", DARK, a=a(4, 0.9))
    end = ss(t, D[0] - 1.3, D[0] - 0.9)
    if end > 0:
        c.rect(0, 0, 480, 854, fill=(12, 16, 24), a=0.86 * end)
        brand.stamp(c, 240, 380, 84 * (0.9 + 0.1 * end), a=end)
        c.text(240, 450, "UMBRIQ", 26, "disp-b", (246, 240, 226), a=end)
    return c.out()


def score(sc, T_, dur):
    import nk.music as M_
    M_.progression(sc, ["F", "C", "Dm", "Bb"], 92, 0.0, dur, style="piano", octave=4, seed=113)
    sc.fade(0.05, 1.2)


if __name__ == "__main__":
    from nk.build import run
    run(sys.modules[__name__])
