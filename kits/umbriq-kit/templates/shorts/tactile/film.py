"""TEMPLATE: tactile materiality. The idea is made from a physical material with real shadows and
stop-motion timing (here: paper strips folded on twos). Swap paper for clay, thread, ink or origami.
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
from nk import paper

SLUG, TITLE = "template-tactile", "Template: Paper Folds"
LINES = [
    "Fold a strip of paper in half, and it gets twice as thick.",
    "Each fold doubles it again. Two folds, four layers. Three folds, eight.",
    "Make it from a material, and let the shadows do the explaining.",
]
T, D, SHEET = [], [0.0], []
C = {}


def s(i): return T[i][0]


def setup(t, d):
    T[:] = t
    D[0] = d
    SHEET[:] = [0.3, 0.9, s(1) + 1, s(1) + 3, s(2) + 1, d - 0.5]


def slide_in(t):
    """The strip slides onto the table in the first second, so the film opens on motion."""
    return (1 - eout(t, 0.0, 0.8)) * -420


def layers(t):
    if not T or t < s(1):
        return 2 if t > 1.2 else 1
    return min(16, 2 ** (2 + int((t - s(1)) / 1.6)))


def frame(t, k):
    tt = paper.twos(t)                                   # stop-motion: the material moves on twos
    c = Canvas((232, 224, 208))
    lay = c.layer()
    n = layers(tt)
    h = 10
    top = 470 - n * h / 2
    for q in range(n):
        dx, dy = paper.jitter(tt, 0.8, seed=q)
        lay.rect(120 + dx + slide_in(tt), top + q * h + dy, 360 + dx + slide_in(tt), top + q * h + h - 1 + dy, fill=(250, 246, 236), outline=(200, 190, 170), r=2)
    c.comp(paper.cut(lay))                          # paper grain plus a soft cast shadow
    word = "layer" if n == 1 else "layers"               # QA proofreads "1 layers"
    c.text(240, 160, f"{n} {word}", 34, "disp-b", (60, 44, 30))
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
