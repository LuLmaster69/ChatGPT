"""TEMPLATE: live procedural simulation. The rules run on screen, and every number shown is read from
the run itself (here: flocking boids, with the spread of headings counted live). Start the sim at 0:00.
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

SLUG, TITLE = "template-simulation", "Template: Flock"
LINES = [
    "Nobody leads this flock. Each bird follows three rules.",
    "Keep apart. Match your neighbours. Stay with the group.",
    "The number on screen is counted from the birds you are watching.",
]
T, D, SHEET = [], [0.0], []
C = {}
N = 90


def s(i): return T[i][0]


def simulate(dur, fps=30, seed=7):
    rng = np.random.default_rng(seed)
    p = rng.uniform([60, 160], [420, 620], (N, 2))
    v = rng.normal(0, 1, (N, 2)) * 60
    out = []
    dt = 1 / fps
    for _ in range(int(dur * fps) + 2):
        d = p[:, None, :] - p[None, :, :]
        dist = np.hypot(d[..., 0], d[..., 1]) + np.eye(N) * 1e6
        near = dist < 90
        cnt = near.sum(1)[:, None] + 1e-9
        align = (near[..., None] * v[None]).sum(1) / cnt - v
        coh = (near[..., None] * p[None]).sum(1) / cnt - p
        sep = ((dist < 18)[..., None] * d).sum(1)
        v += dt * (2.0 * align + 1.0 * coh * near.any(1)[:, None] + 3.0 * sep)
        v += dt * (np.array([240, 400]) - p) * 0.15          # a soft pull toward the middle
        lo, hi = np.array([60, 190]), np.array([420, 640])   # and a firm turn at the edges of the frame
        v += dt * 400 * ((p < lo).astype(float) - (p > hi).astype(float))
        sp = np.hypot(v[:, 0], v[:, 1])[:, None]
        v *= np.clip(80 / (sp + 1e-9), 0.6, 1.4)
        p += v * dt
        hd = np.arctan2(v[:, 1], v[:, 0])
        order = float(np.hypot(np.cos(hd).mean(), np.sin(hd).mean()))
        out.append((p.copy(), hd.copy(), order))
    return out


def setup(t, d):
    T[:] = t
    D[0] = d
    C["sim"] = simulate(d)
    SHEET[:] = [0.3, 0.9, s(1) + 1, s(2) + 1, d - 0.5]


def frame(t, k):
    c = Canvas((236, 240, 244))
    p, hd, order = C["sim"][min(len(C["sim"]) - 1, int(t * 30))]
    for (x, y), h in zip(p, hd):
        tip = (x + 8 * math.cos(h), y + 8 * math.sin(h))
        l = (x + 4 * math.cos(h + 2.5), y + 4 * math.sin(h + 2.5))
        r = (x + 4 * math.cos(h - 2.5), y + 4 * math.sin(h - 2.5))
        c.poly([tip, l, r], fill=(30, 40, 60))
    c.text(60, 120, f"heading agreement {order * 100:.0f}%", 18, "inter-sb", (30, 40, 60), anchor="lm")
    c.rect(60, 136, 420, 146, fill=(210, 216, 224), r=5)
    c.rect(60, 136, 60 + 360 * order, 146, fill=(60, 110, 200), r=5)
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
