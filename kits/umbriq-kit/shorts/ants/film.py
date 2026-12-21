"""The Ants' Shortcut: the double-bridge experiment as a live simulation (antsim.py). UMBRIQ Short.
Approach: live procedural simulation; the rules run on screen and the share bar is read from the run itself.
Style: sand table from above, wooden bridges, a purple pheromone glow, tiny ants. Seed fixed, not tuned.
    python film.py [speak|voice|sheet|film|qa]
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
while not os.path.isdir(os.path.join(ROOT, "nk")):
    ROOT = os.path.dirname(ROOT)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw
from nk.core import *
from nk import brand
import antsim as A

SLUG, TITLE = "ants", "The Ants' Shortcut"
LINES = [
    "No ant knows the map. So how do they find the shortest way to food?",
    "In 1989, biologists gave Argentine ants two bridges: one short, one long.",
    "Each ant picks a bridge at random, and leaves a scent trail as it walks.",
    ("The short bridge gets its ants back sooner, so its scent builds faster, and more ants follow it.", 1.5),
    ("Old scent fades, so the long bridge goes quiet. No ant is in charge.", 1.5),
    ("Computer scientists copied the trick to plan delivery routes. It's called ant colony optimization.", 0.6),
]
QA_WORDS = ["pheromone"]
T, D, SHEET = [], [0.0], []
C = {}
INK = (40, 30, 24)
WOOD, WOOD2 = (196, 156, 104), (150, 112, 70)
PHER = (150, 70, 200)
SIM_RATE = 1.4          # simulated seconds per film second (the clock on screen shows simulated time)


def s(i): return T[i][0]
def e(i): return T[i][1]
def sim0(): return s(1) + 2.4   # the sim starts as soon as the bridges are built, so the picture never stands still


def setup(t, d):
    T[:] = t
    D[0] = d
    from nk.core import W as W_, H as H_, SS as SS_
    w, h = W_ * SS_, H_ * SS_
    n = noise2d(w, h, 2, seed=106, octaves=2)
    n2 = noise2d(w, h, 80, seed=9, octaves=3)
    base = np.array([222, 196, 150], np.float32)
    img = base[None, None, :] * (0.92 + 0.10 * n[:, :, None] + 0.06 * n2[:, :, None])
    C["sand"] = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    C["sim"] = A.simulate(0, max(1.0, (d - sim0() + 1) * SIM_RATE))
    C["pts"] = {b: [A.bez(A.FORK, c, A.JOIN, u) for u in np.linspace(0, 1, 80)] for b, c in A.CTRL.items()}
    SHEET[:] = [0.3, 0.9, s(0) + 3, s(1) + 2.5, s(2) + 3, s(3) + 2, s(3) + 6, s(4) + 2, s(4) + 5, s(5) + 1.5,
                s(5) + 5, d - 0.5]


def canvas():
    c = Canvas("#000000")
    c.im = C["sand"].copy()
    c.d = ImageDraw.Draw(c.im, "RGBA")
    return c


def bridges(c, tau=None, a=1.0, grow=1.0):
    mx = max(1.0, max(tau.values())) if tau else 1.0
    for b, pts in C["pts"].items():
        p = pts[:max(2, int(len(pts) * grow))]
        c.line([A.NEST, A.FORK], fill=WOOD2, width=24, a=a)
        c.line([A.JOIN, A.FOOD], fill=WOOD2, width=24, a=a)
        c.line(p, fill=WOOD2, width=24, a=a)
        c.line(p, fill=WOOD, width=18, a=a)
        c.line([A.NEST, A.FORK], fill=WOOD, width=18, a=a)
        c.line([A.JOIN, A.FOOD], fill=WOOD, width=18, a=a)
        if tau:
            c.line(pts, fill=PHER, width=12, a=0.65 * min(1.0, tau[b] / mx) * a)
    c.circle(A.NEST[0], A.NEST[1], 20, fill=(60, 40, 26), a=a)
    c.text(A.NEST[0] + 40, A.NEST[1], "nest", 15, "inter-sb", INK, a=a, anchor="lm")
    c.rect(A.FOOD[0] - 15, A.FOOD[1] - 15, A.FOOD[0] + 15, A.FOOD[1] + 15, fill=(250, 250, 246), a=a,
           outline=(200, 200, 200), width=1)
    c.text(A.FOOD[0] + 40, A.FOOD[1], "food", 15, "inter-sb", INK, a=a, anchor="lm")
    c.text(318, 415, "short", 16, "inter-sb", INK, a=a * grow, anchor="lm")
    c.text(150, 415, "long", 16, "inter-sb", INK, a=a * grow, anchor="mm")


def ant(c, x, y, ang, a=1.0):
    ca, sa = math.cos(ang), math.sin(ang)
    for q in (-1, 0, 1):
        lx, ly = ca * q * 2.5, sa * q * 2.5
        c.line([(x + lx - sa * 4, y + ly + ca * 4), (x + lx + sa * 4, y + ly - ca * 4)], fill=INK, width=0.8, a=a)
    c.ellipse(x, y, 4.2, 4.2, fill=INK, a=a)
    c.circle(x + ca * 4.5, y + sa * 4.5, 2.0, fill=INK, a=a)


def wanderers(c, t, a=1.0):
    rng = np.random.default_rng(3)
    for q in range(46):
        x0, y0 = rng.uniform(50, 400), rng.uniform(170, 660)
        sp, ph = rng.uniform(0.5, 1.1), rng.uniform(0, 6.28)
        ang = ph + t * sp * (1 if q % 2 else -1)
        x, y = x0 + 34 * math.cos(ang), y0 + 34 * math.sin(ang * 1.3)
        ant(c, x, y, ang + (1.57 if q % 2 else -1.57), a)


def frame(t, k):
    c = canvas()
    i = max([j for j in range(len(T)) if t >= s(j) - 0.2] or [0])
    a = lambda j, d0=0.0, d1=0.6: ss(t, s(j) + d0, s(j) + d0 + d1)
    if i == 0:
        wanderers(c, t)                          # ants are already scurrying at 0:00
        c.text(240, 100, "No map.", 40, "disp-b", INK, a=ss(t, 0.1, 0.5))
    elif i == 1 and t < sim0():
        wanderers(c, t, 1 - a(1, 0, 0.5))
        bridges(c, a=a(1, 0.1), grow=eout(t, s(1) + 0.3, s(1) + 2.2))
        c.text(240, 100, "1989: two bridges", 30, "disp-b", INK, a=a(1, 0.6))
    elif i <= 4:
        st = max(0.0, (t - sim0()) * SIM_RATE)
        fi = max(0, min(len(C["sim"]) - 1, int(st * 30)))
        pos, tau, share = C["sim"][fi]
        prev = C["sim"][max(0, fi - 2)][0]
        bridges(c, tau=tau)
        for q, (x, y, _) in enumerate(pos):
            ang = math.atan2(y - prev[q][1], x - prev[q][0]) if q < len(prev) else 0
            ant(c, x, y, ang)
        if i >= 2:                               # the share bar waits until the title has gone
            u = a(2, 0.0, 0.8)
            c.rect(60, 114, 420, 126, fill=(250, 244, 230), a=0.9 * u, r=6)
            c.rect(60, 114, 60 + 360 * share, 126, fill=PHER, a=0.85 * u, r=6)
            c.text(60, 146, f"short bridge {share * 100:.0f}%", 16, "inter-sb", INK, a=u, anchor="lm")
        c.text(60, 676, f"sim clock {st:.1f} s", 13, "mono", INK, a=0.8, anchor="lm")
        if i == 1:
            c.text(240, 100, "1989: two bridges", 30, "disp-b", INK, a=1 - a(2, 0.0, 0.4))
        if i == 2:
            c.text(240, 84, "scent trail", 22, "disp-b", PHER, a=a(2, 2.0))
        if i == 4:
            c.text(240, 84, "no ant in charge", 22, "disp-b", INK, a=a(4, 2.5))
    else:
        u = a(5, 0.0, 0.8)
        rng = np.random.default_rng(1992)
        P = rng.uniform([70, 190], [410, 640], (12, 2))
        cen = P.mean(0)
        order = sorted(range(12), key=lambda q: math.atan2(P[q][1] - cen[1], P[q][0] - cen[0]))
        route = [tuple(P[q]) for q in order + [order[0]]]
        c.rect(0, 0, 480, 854, fill=(250, 244, 230), a=0.9 * u)
        nseg = int(ss(t, s(5) + 0.8, s(5) + 4.5) * len(route))
        if nseg > 1:
            c.line(route[:nseg], fill=PHER, width=4, a=u)
        for p in P:
            c.circle(p[0], p[1], 7, fill=INK, a=u)
        if nseg >= len(route):                   # one ant keeps walking the finished route
            L = [math.dist(route[q], route[q + 1]) for q in range(len(route) - 1)]
            d = ((t - s(5) - 4.5) * 120) % sum(L)
            q = 0
            while d > L[q]:
                d -= L[q]; q += 1
            (x0, y0), (x1, y1) = route[q], route[q + 1]
            f = d / L[q]
            ant(c, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, math.atan2(y1 - y0, x1 - x0), u)
        c.text(240, 100, "ant colony optimization", 26, "disp-b", INK, a=u)
        c.text(240, 664, "route drawn for illustration", 13, "inter-i", INK, a=a(5, 2.0))
    end = ss(t, D[0] - 1.2, D[0] - 0.8)
    if end > 0:
        c.rect(0, 0, 480, 854, fill=(12, 16, 24), a=0.88 * end)
        brand.stamp(c, 240, 380, 84 * (0.9 + 0.1 * end), a=end)
        c.text(240, 450, "UMBRIQ", 26, "disp-b", (246, 240, 226), a=end)
    return c.out()


def score(sc, T_, dur):
    import nk.music as M_
    # a soft plucked bed; no tick on every line any more (the review: decorative clicks fatigue)
    M_.progression(sc, ["C", "G", "Am", "F"], 96, 0.0, dur, style="arp", octave=4, seed=106, gain=0.7)
    sc.fade(0.05, 1.2)


if __name__ == "__main__":
    from nk.build import run
    run(sys.modules[__name__])
