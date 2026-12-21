"""TEMPLATE: first-3-second participation. The viewer experiences the effect before any explanation.
Here: the Hermann grid (grey dots appear at the crossings, though none are drawn). QA_CLEAR keeps every
caption and label off the test area while the viewer is looking.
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

SLUG, TITLE = "template-participation", "Template: Grey Dots"
LINES = [
    ("Look at the white crossings. Do you see grey dots?", 1.2),
    "There are none. Stare at one crossing, and its dot vanishes.",
    "Your eye boosts edges, so the open crossings look darker than the streets.",
]
T, D, SHEET = [], [0.0], []
GX, GY, SQ, STREET, NN = 40, 200, 70, 14, 5   # never name a constant GAP, LEAD or TAIL: build reads those
GRID = (GX, GY, GX + NN * (SQ + STREET) - STREET, GY + NN * (SQ + STREET) - STREET)
QA_STILL, QA_CLEAR = [], []


def s(i): return T[i][0]
def e(i): return T[i][1]


def setup(t, d):
    T[:] = t
    D[0] = d
    QA_CLEAR[:] = [(0.6, e(0) + 1.0, (GRID[0] - 8, GRID[1], GRID[2] + 8, GRID[3]))]
    SHEET[:] = [0.3, 0.9, s(1) + 1, s(2) + 1, d - 0.5]


def drift(t):
    """A slow sideways sway: enough motion that the film never freezes, too slow to spoil the effect."""
    return 6 * math.sin(t * 0.9)


def frame(t, k):
    c = Canvas((250, 250, 250))
    for r in range(NN):
        for q in range(NN):
            u = eout(t, 0.03 * (r + q), 0.03 * (r + q) + 0.45)     # the grid snaps in within the first second
            x, y = GX + q * (SQ + STREET) + drift(t), GY + r * (SQ + STREET)
            sz = SQ * (0.6 + 0.4 * u)
            c.rect(x + (SQ - sz) / 2, y + (SQ - sz) / 2, x + (SQ + sz) / 2, y + (SQ + sz) / 2, fill=(14, 14, 14), a=u)
    if t > s(1) + 0.8:                                   # proof: one crossing is shown truly white
        cx, cy = drift(t) + GX + 2 * (SQ + STREET) - STREET / 2, GY + 2 * (SQ + STREET) - STREET / 2
        c.circle(cx, cy, 26, outline=(220, 40, 40), width=3, a=ss(t, s(1) + 0.8, s(1) + 1.2))
    end_card(c, t)
    return c.out()


def score(sc, T_, dur):
    """Add any film-specific sound here. The build reads sound-plan.json separately."""
    pass


def end_card(c, t):
    """Channel mark over the last second. The film keeps moving underneath, so the end never freezes."""
    end = ss(t, D[0] - 1.2, D[0] - 0.8)
    if end > 0:
        c.rect(0, 0, 480, 854, fill=(12, 16, 24), a=0.88 * end)
        brand.stamp(c, 240, 380, 84 * (0.9 + 0.1 * end), a=end)
        c.text(240, 450, "UMBRIQ", 26, "disp-b", (246, 240, 226), a=end)


if __name__ == "__main__":
    from nk.build import run
    run(sys.modules[__name__])
