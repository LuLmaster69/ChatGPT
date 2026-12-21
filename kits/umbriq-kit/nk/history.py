"""Glue for the four history templates. The motion primitives live in cutouts.py."""
from pathlib import Path
from PIL import Image
from . import core as C, brand
from .cutouts import ease

ROOT = Path(__file__).resolve().parents[1]
PRINT = ROOT / 'projects/london/assets/trial2.jpg'
GOLD, PAPER, NIGHT = '#f3c276', '#fff9ea', '#0e1b21'


def load(path, mode='RGB'):
    with Image.open(path) as im:
        return im.convert(mode)


def score(sc, timings, duration):
    """Add any film-specific sound here. The build reads sound-plan.json separately."""
    pass


class Study:
    """The four example lines land at 0, .25, .50 and .75 in the animation.

    For a different script pass one increasing key per line plus the end key.
    The preview CLI instead runs straight through u=0..1 without narration.
    """
    def __init__(self, draw, credit, overlay=None):
        self.draw, self.credit, self.overlay = draw, credit, overlay
        self.sheet, self.holds = [], []

    def setup(self, timings, duration, keys=(0, .25, .5, .75, 1)):
        self.end = duration
        self.times = [line[0] for line in timings] + [duration]
        self.times[0] = 0
        self.keys = list(keys)
        if not timings:
            self.keys, self.times = [0, 1], [0, duration]
        if (len(self.keys) != len(self.times) or self.keys[0] != 0 or self.keys[-1] != 1
                or any(a >= b for seq in (self.keys, self.times) for a, b in zip(seq, seq[1:]))):
            raise ValueError('use one increasing animation key per line plus the end key')
        self.sheet[:] = [duration * f for f in (.01, .13, .23, .32, .42, .49, .56, .64, .73, .83, .91, .98)]

    def frame(self, t, k):
        # A real Short keeps its QA text log, closing mark.
        import numpy as np
        u = float(np.interp(t, self.times, self.keys))
        c = C.Canvas()
        c.im.paste(self.draw((C.W, C.H), u, t).resize(c.im.size, Image.Resampling.NEAREST))
        if self.overlay:
            self.overlay(c, u)
        end = ease(t, self.end-1.1, self.end-.65)
        if end:
            c.rect(0, 0, C.DW, C.DH, fill=NIGHT, a=.88*end)
            brand.stamp(c, C.DW/2, C.DH*.44, 78, a=end)
            c.text(C.DW/2, C.DH*.44+66, 'UMBRIQ', 23, 'disp-b', PAPER, a=end)
        return c.out()
