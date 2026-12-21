"""TEMPLATE: era-matched print. Draw the scene in greys, then let nk.engrave turn it into hatching in the
print style of the story's era (woodcut, engraving, topo atlas, manuscript).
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
import numpy as np
from PIL import Image, ImageDraw
from nk import engrave as E

SLUG, TITLE = "template-print", "Template: Engraving"
LINES = [
    "A story from 1850 looks best in the print style of 1850.",
    "Draw the scene in greys, and the kit engraves it line by line.",
    "Keep the type and the paper true to the period too.",
]
T, D, SHEET = [], [0.0], []


def s(i): return T[i][0]


def setup(t, d):
    T[:] = t
    D[0] = d
    SHEET[:] = [0.3, 0.9, s(1) + 1, s(2) + 1, d - 0.5]


def value(t, w, h):
    """The scene in greys: a hill, a sun and a moving cloud. White is paper, black is darkest ink."""
    im = Image.new("L", (w, h), 255)
    g = ImageDraw.Draw(im)
    k = w / 480
    sx = (240 + 60 * math.sin(t * 0.4)) * k
    g.ellipse([sx - 60 * k, 200 * k, sx + 60 * k, 320 * k], fill=200)
    g.polygon([(0, 640 * k), (160 * k, 480 * k), (300 * k, 560 * k), (480 * k, 430 * k), (w, h), (0, h)], fill=70)
    cx = (-120 + (t * 40) % 720) * k
    g.ellipse([cx, 330 * k, cx + 150 * k, 390 * k], fill=150)
    return np.asarray(im, np.float32) / 255.0


def frame(t, k):
    from nk.core import W as W_, H as H_, SS as SS_
    w, h = W_ * SS_, H_ * SS_
    v = value(t, w, h)
    arr = E.engrave(1.0 - v, boil=int(t * 8))       # engrave() wants darkness, 1 = black ink
    c = Canvas((244, 236, 216))
    c.comp(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)))
    c.text(240, 120, "The Engraver's Hill", 30, "serif-b", (34, 26, 22), a=ss(t, 0.1, 0.5))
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
