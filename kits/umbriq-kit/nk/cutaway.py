"""Working cross-sections of real objects, drawn to scale in metres. Pillow and NumPy only.

The scene is one drawing. y points up, 1.0 is one metre, and a camera moves over it from the whole object to a
single valve. Three kinds of artwork keep that affordable:

    still   structure, ground, cut walls. Inked once per zoom level on tiles, then only resampled.
    piece   a rigid moving part, inked once in its own metres and afterwards only moved and turned.
    live    water, ropes, people and placement. Redrawn each frame from ONE state, never from a running total.

`pen.zoom` is design units per metre (the frame's short edge is 480 units), so `if pen.zoom > 300:` means
"close enough to draw the bolts". See references/cutaway.md for the method and templates/shorts/cutaway for a scene.

Drawing      Pen: fill() cut() line() rect() circle() tube() shade() flow() place() at() thick()
Camera       View, fly(), Route
Motion       Track, two_bone(), crank_slider(), gear(), spring(), arc(), verify()
On screen    label(), scale_bar(), ruler()
"""
from collections import OrderedDict
from contextlib import contextmanager
from dataclasses import dataclass
import math
import numpy as np
from PIL import Image, ImageDraw
from . import core as C
from .cutouts import ease, pin
from .history import Study

TILE = 360                 # design units per still tile
KEEP = 90                  # tiles held in memory
WEIGHT = {"cut": 1.55, "obj": 1.0, "fine": .62, "hair": .36}      # pen widths in design units


# ------------------------------------------------------------------ colour
def _rgb(c):
    return np.array(C.col(c)[:3], float)


def mix(a, b, t):
    return tuple(int(round(v)) for v in _rgb(a) + (_rgb(b) - _rgb(a)) * t)


@dataclass(frozen=True)
class Look:
    """How the drawing is printed. Change this per film; the geometry and the motion stay the same."""
    paper: str = "#f4ebd7"
    ink: str = "#33261f"
    note: str = "#33261f"          # lettering and leaders
    accent: str = "#a4452c"
    shadow: str = "#4a3440"
    soften: float = .14            # how far every colour sinks into the paper
    mono: float = .12              # how far it loses its own hue
    wobble: float = 1.0
    grain: float = .05
    light: bool = True             # False prints light ink on dark paper

    def tone(self, c):
        v = _rgb(c)
        g = v @ (.299, .587, .114)
        v = v + (g - v) * self.mono
        if self.light:
            v = v + (_rgb(self.paper) - v) * self.soften
        else:                      # value decides how much light ink shows on the dark sheet
            p = _rgb(self.paper)
            v = p * .92 + (_rgb(self.ink) - p) * (.02 + .36 * (g / 255) ** 1.6) + (v - g) * (1 - self.mono)
        return tuple(int(x) for x in np.clip(np.round(v), 0, 255))


LOOKS = {
    "ink": Look(),
    "blueprint": Look(paper="#123250", ink="#e9f1f5", note="#f5f9fa", accent="#ffc568", shadow="#071a2c",
                      soften=0, mono=.5, wobble=.45, grain=.035, light=False),
}

# cut faces: base colour, mark, kind, spacing in design units
CUTS = {
    "castiron": ("#8d8f93", "diag", 5.0), "steel": ("#a9b3bb", "pair", 7.0), "brass": ("#d3a94c", "broken", 5.0),
    "copper": ("#c98157", "diag", 5.0), "lead": ("#82868d", "solid", 0), "rubber": ("#5a5652", "cross", 4.0),
    "plastic": ("#dcd8c9", "cross", 8.0), "glass": ("#c6e0e2", "broken", 9.0), "timber": ("#c99a63", "grain", 6.0),
    "brick": ("#bd6a4d", "pair", 9.0), "stone": ("#c9b898", "diag", 9.0), "concrete": ("#bdb8ab", "dots", 9.0),
    "topsoil": ("#7f6448", "dots", 5.5), "soil": ("#b08d62", "dots", 8.0), "clay": ("#c29a72", "dash", 8.0),
    "gravel": ("#c5b593", "pebble", 10.0), "softrock": ("#b7a58b", "crack", 17.0), "rock": ("#98938f", "crack", 21.0),
}


# ------------------------------------------------------------------ hand
def _lattice(seed):
    return np.random.default_rng(seed).uniform(-1, 1, (256, 256)).astype(np.float32)


_N = [_lattice(i) for i in (3, 5, 8, 13)]


def _noise(n, x, y):
    """Smooth, repeatable noise in -1..1 at any coordinate. The same place always gives the same value."""
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    g = _N[n]
    a, b = g[j & 255, i & 255], g[j & 255, (i + 1) & 255]
    c, d = g[(j + 1) & 255, i & 255], g[(j + 1) & 255, (i + 1) & 255]
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v


def _dense(P, step, closed):
    """Add points so that no gap is longer than step."""
    Q = np.vstack([P, P[:1]]) if closed else P
    d = np.hypot(*(Q[1:] - Q[:-1]).T)
    n = np.maximum(1, np.ceil(d / step)).astype(int)
    out = [Q[k] + (Q[k + 1] - Q[k]) * (np.arange(n[k])[:, None] / n[k]) for k in range(len(d))]
    if not closed:
        out.append(Q[-1:])
    return np.vstack(out)


def _clip_poly(P, x0, y0, x1, y1):
    """Sutherland-Hodgman against a rectangle. Edges it adds lie outside the picture."""
    for axis, lim, sign in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        if len(P) == 0:
            return P
        d = sign * (P[:, axis] - lim)
        nxt, dn = np.roll(P, -1, 0), np.roll(d, -1)
        out = []
        for a, b, da, db in zip(P, nxt, d, dn):
            if da >= 0:
                out.append(a)
            if (da >= 0) != (db >= 0):
                out.append(a + (b - a) * (da / (da - db)))
        P = np.array(out) if out else np.empty((0, 2))
    return P


def _clip_run(P, x0, y0, x1, y1):
    """Split a polyline into the stretches that touch a rectangle (Liang-Barsky per segment)."""
    runs, cur = [], []
    for a, b in zip(P[:-1], P[1:]):
        d, lo, hi = b - a, 0., 1.
        for p, q in ((-d[0], a[0] - x0), (d[0], x1 - a[0]), (-d[1], a[1] - y0), (d[1], y1 - a[1])):
            if p == 0:
                if q < 0:
                    lo = 2.
            elif p < 0:
                lo = max(lo, q / p)
            else:
                hi = min(hi, q / p)
        if lo > hi:
            if cur:
                runs.append(np.array(cur))
            cur = []
            continue
        if not cur or lo > 0:
            if cur:
                runs.append(np.array(cur))
            cur = [a + d * lo]
        cur.append(a + d * hi)
        if hi < 1:
            runs.append(np.array(cur))
            cur = []
    if cur:
        runs.append(np.array(cur))
    return [r for r in runs if len(r) > 1]


_hatch = {}


def _pattern(kind, gap, ink, du, period=96):
    """A seamless tile of pen marks, RGBA, `period` design units square."""
    key = (kind, gap, ink, round(du, 4))
    if key in _hatch:
        return _hatch[key]
    n = max(8, int(round(period * du)))
    s = n / period
    im = Image.new("RGBA", (n, n), (*ink, 0))
    layer = Image.new("L", (n * 3, n * 3), 0)
    d = ImageDraw.Draw(layer)
    r = np.random.default_rng(sum(kind.encode()) + int(gap * 10))
    thin = max(1, int(round(.5 * s)))

    def both(fn):                                       # repeat the marks over neighbours, then keep the middle
        for dx in (0, n, 2 * n):
            for dy in (0, n, 2 * n):
                fn(dx, dy)
    if kind in ("diag", "pair", "broken", "cross"):
        m = max(2, int(round(period / (gap * math.sqrt(2)))))
        for i in range(m):
            o = (i + r.uniform(-.13, .13)) * n / m
            cuts = [0, 1] if kind not in ("broken",) else [0, r.uniform(.25, .4), r.uniform(.6, .75), 1]
            for k in range(len(cuts) - 1):
                a, b = cuts[k] + (.035 if k else 0), cuts[k + 1] - (.035 if k < len(cuts) - 2 else 0)
                both(lambda x, y: d.line([x + o + a * n, y + n - a * n, x + o + b * n, y + n - b * n], 255, thin))
                if kind == "pair":
                    q = 1.9 * s
                    both(lambda x, y: d.line([x + o + q + a * n, y + n - a * n, x + o + q + b * n, y + n - b * n], 255, thin))
                if kind == "cross":
                    both(lambda x, y: d.line([x + o + a * n, y + a * n, x + o + b * n, y + b * n], 255, thin))
    elif kind in ("dots", "pebble", "dash", "crack"):
        for _ in range(int((period / gap) ** 2 * (2.2 if kind == "dots" else 1.0))):
            x0, y0 = r.uniform(0, n, 2)
            if kind == "dots":
                q = r.uniform(.28, .62) * s
                both(lambda x, y: d.ellipse([x + x0 - q, y + y0 - q, x + x0 + q, y + y0 + q], 255))
            elif kind == "pebble":
                a, b = r.uniform(1.4, 3.4) * s, r.uniform(.9, 2.2) * s
                both(lambda x, y: d.ellipse([x + x0 - a, y + y0 - b, x + x0 + a, y + y0 + b], outline=255, width=thin))
            elif kind == "dash":
                a, t = r.uniform(3, 9) * s, r.uniform(-.6, .6) * s
                both(lambda x, y: d.line([x + x0, y + y0, x + x0 + a, y + y0 + t], 255, thin))
            else:                                       # rock: little groups of parallel strokes
                th, size = r.choice([-.95, -.8, .25, -.7]) + r.uniform(-.12, .12), r.uniform(5, 13) * s
                for k in range(r.integers(1, 4)):
                    q, e = 2.3 * s * k, size * (1 - .28 * k)
                    ax, ay = x0 - q * math.sin(th) + .18 * size * k * math.cos(th), y0 + q * math.cos(th) + .18 * size * k * math.sin(th)
                    bend = r.uniform(-.08, .08)
                    pts = [(ax + e * t * math.cos(th + bend * t), ay + e * t * math.sin(th + bend * t)) for t in (0, .5, 1)]
                    both(lambda x, y: d.line([(x + u, y + v) for u, v in pts], 255, thin))
    elif kind == "grain":
        m = int(round(period / gap))
        xs = np.linspace(0, 3 * n, 120)
        for i in range(m * 3):
            y0, ph, am = (i + .5) * n / m, r.uniform(0, 6), r.uniform(.5, 1.3) * s
            ph = ((i % m) * 1.7) % 6
            d.line([(x, y0 + am * math.sin(x * math.tau / n + ph)) for x in xs], 255, thin)
    mask = layer.crop((n, n, 2 * n, 2 * n)).point(lambda v: int(v * .62))
    im.putalpha(mask)
    _hatch[key] = im
    return im


# ------------------------------------------------------------------ pen
class Pen:
    """Draws in metres on one image. Scene code never sees a pixel."""

    def __init__(self, im, left, top, px, du, look, level=None, mask=None, scene=None, live=False):
        self.im, self.d = im, ImageDraw.Draw(im, "RGBA")
        self.mask, self.md = mask, ImageDraw.Draw(mask) if mask is not None else None
        self.left, self.top, self.px, self.du, self.look = left, top, px, du, look
        self.zoom = level or px / du               # design units per metre at this level of detail
        self.scene, self.live = scene, live
        self._f = (0., 0., 1., 0.)                 # local frame: x, y, cos, sin
        self.opacity = 1.

    # -- coordinates
    @contextmanager
    def at(self, x, y, turn=0.):
        """Draw in a local frame. Positive degrees turn anticlockwise, as on a drawing."""
        old = self._f
        X, Y = self._world(np.array([[x, y]], float))[0]
        a = math.atan2(old[3], old[2]) + math.radians(turn)
        self._f = (X, Y, math.cos(a), math.sin(a))
        try:
            yield self
        finally:
            self._f = old

    def _world(self, P):
        x, y, c, s = self._f
        return np.column_stack([x + c * P[:, 0] - s * P[:, 1], y + s * P[:, 0] + c * P[:, 1]])

    def _pix(self, P):
        Q = self._world(P)
        return np.column_stack([(Q[:, 0] - self.left) * self.px, (self.top - Q[:, 1]) * self.px])

    def thick(self, metres, units):
        """A real width, but never thinner on screen than `units`. For pipes and rods seen from far away."""
        return max(metres, units / self.zoom)

    def sees(self, x0, y0, x1, y1, margin=30):
        P = self._pix(np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float))
        m = margin * self.du
        return (P[:, 0].max() > -m and P[:, 0].min() < self.im.width + m
                and P[:, 1].max() > -m and P[:, 1].min() < self.im.height + m)

    def _prepare(self, pts, closed):
        """World points to pixels, clipped to the picture, with the waver of a hand-ruled edge."""
        P = np.asarray(pts, float).reshape(-1, 2)
        Q = self._pix(P)
        m = 26 * self.du
        lim = (-m, -m, self.im.width + m, self.im.height + m)
        if Q[:, 0].max() < lim[0] or Q[:, 0].min() > lim[2] or Q[:, 1].max() < lim[1] or Q[:, 1].min() > lim[3]:
            return []
        inside = Q[:, 0].min() >= lim[0] and Q[:, 0].max() <= lim[2] and Q[:, 1].min() >= lim[1] and Q[:, 1].max() <= lim[3]
        if inside:
            return [Q]
        if closed:
            Q = _clip_poly(Q, *lim)
            return [Q] if len(Q) > 2 else []
        return _clip_run(Q, *lim)

    def _waver(self, Q):
        amp = self.look.wobble * self.du * (.6 if self.live else 1)
        if amp <= 0:
            return Q
        # Look the noise up by place on the drawing, so nothing crawls when the camera moves.
        x = (self.left + Q[:, 0] / self.px - self._f[0]) * self.zoom
        y = (self.top - Q[:, 1] / self.px - self._f[1]) * self.zoom
        c, s = self._f[2], self._f[3]
        x, y = c * x + s * y, c * y - s * x
        dx = .62 * _noise(0, x / 37, y / 37) + .2 * _noise(1, x / 8, y / 8)
        dy = .62 * _noise(2, x / 37, y / 37) + .2 * _noise(3, x / 8, y / 8)
        return Q + amp * np.column_stack([dx, dy])

    def _poly(self, Q, colour, a):
        flat = Q.ravel().tolist()
        self.d.polygon(flat, fill=(*colour, int(round(255 * a * self.opacity))))
        if self.md is not None:
            self.md.polygon(flat, fill=255)

    # -- shapes
    def fill(self, pts, colour, ink="obj", a=1., pool=True):
        """A watercolour wash, darker where pigment collects at the edge, with an inked outline."""
        tone = self.look.tone(colour)
        for Q in self._prepare(pts, True):
            W = self._waver(_dense(Q, 7 * self.du, True))
            self._poly(W, tone, a)
            if pool and a > .5 and self.zoom:
                R = np.vstack([W, W[:1]])
                T = np.vstack([R[1:] - R[:-1], R[1:2] - R[:1]])
                N = np.column_stack([-T[:, 1], T[:, 0]]) / np.maximum(np.hypot(*T.T), 1e-6)[:, None] * 1.5 * self.du
                self.d.polygon(np.vstack([R + N, (R - N)[::-1]]).ravel().tolist(),
                               fill=(*mix(tone, self.look.shadow, .55), int(42 * a * self.opacity)))
        if ink:
            self.line(pts, ink, closed=True)
        return self

    def cut(self, pts, material, ink="cut"):
        """The face the section plane slices through: tone, drafting marks, then the heaviest line in the drawing."""
        base, kind, gap = CUTS[material]
        tone = self.look.tone(base)
        for Q in self._prepare(pts, True):
            W = self._waver(_dense(Q, 7 * self.du, True))
            self._poly(W, tone, 1.)
            if kind == "solid":
                continue
            x0, y0 = np.maximum(np.floor(W.min(0)), 0).astype(int)
            x1, y1 = np.minimum(np.ceil(W.max(0)), (self.im.width, self.im.height)).astype(int)
            if x1 - x0 < 2 * self.du or y1 - y0 < 2 * self.du:
                continue
            face = Image.new("L", (x1 - x0, y1 - y0), 0)
            ImageDraw.Draw(face).polygon((W - (x0, y0)).ravel().tolist(), fill=255)
            mark = mix(tone, self.look.ink, .78 if self.look.light else .6)
            tile = _pattern(kind, gap, mark, self.du)
            n = tile.width
            # anchored to the drawing's own origin, so neighbouring tiles and frames agree
            ox = int(round((self._f[0] - self.left) * self.px)) - x0
            oy = int(round((self.top - self._f[1]) * self.px)) - y0
            sheet = Image.new("RGBA", face.size)
            for yy in range(oy % n - n, face.height, n):
                for xx in range(ox % n - n, face.width, n):
                    sheet.paste(tile, (xx, yy))
            al = sheet.getchannel("A")
            sheet.putalpha(Image.composite(al, Image.new("L", al.size, 0), face))
            self.im.paste(sheet, (int(x0), int(y0)), sheet)
        if ink:
            self.line(pts, ink, closed=True)
        return self

    def line(self, pts, weight="obj", colour=None, closed=False, a=1., dash=None):
        """An inked stroke with uneven pressure. Corners are separate strokes, as a pen would make them."""
        w = (WEIGHT[weight] if isinstance(weight, str) else weight) * self.du
        tone = self.look.tone(colour) if colour is not None else C.col(self.look.ink)[:3]
        P = np.asarray(pts, float).reshape(-1, 2)
        if closed:
            P = np.vstack([P, P[:1]])
        fill = (*tone, int(round(255 * a * self.opacity)))
        for Q in self._prepare(P, False):
            if dash:
                on, off = dash[0] * self.du, dash[1] * self.du
                D = _dense(Q, 2 * self.du, False)
                s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(D, axis=0).T))])
                for k in np.arange(0, s[-1], on + off):
                    keep = D[(s >= k) & (s <= k + on)]
                    if len(keep) > 1:
                        self._stroke(keep, w, fill)
                continue
            for part in _corners(Q):
                self._stroke(part, w, fill)
        return self

    def _stroke(self, Q, w, fill):
        W = self._waver(_dense(Q, 6 * self.du, False))
        if self.live or w < 1.3 * self.du and w < 2.6:
            self.d.line(W.ravel().tolist(), fill=fill, width=max(1, int(round(w))), joint="curve")
            if self.md is not None:
                self.md.line(W.ravel().tolist(), fill=255, width=max(1, int(round(w))), joint="curve")
            return
        T = np.gradient(W, axis=0)
        L = np.maximum(np.hypot(*T.T), 1e-6)[:, None]
        N = np.column_stack([-T[:, 1], T[:, 0]]) / L
        press = 1 + .34 * _noise(1, W[:, 0] / (31 * self.du) + 7, W[:, 1] / (31 * self.du))
        half = (w * .5 * press)[:, None]
        self.d.polygon(np.vstack([W + N * half, (W - N * half)[::-1]]).ravel().tolist(), fill=fill)
        if self.md is not None:
            self.md.polygon(np.vstack([W + N * half, (W - N * half)[::-1]]).ravel().tolist(), fill=255)
        for e, h in ((W[0], half[0, 0]), (W[-1], half[-1, 0])):
            self.d.ellipse([e[0] - h, e[1] - h, e[0] + h, e[1] + h], fill=fill)

    def rect(self, x0, y0, x1, y1, colour=None, ink="obj", cut=None, a=1.):
        P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        if cut:
            return self.cut(P, cut, ink if ink != "obj" else "cut")
        if colour is None:
            return self.line(P, ink, closed=True)
        return self.fill(P, colour, ink, a)

    def circle(self, x, y, r, colour=None, ink="obj", cut=None, a=1.):
        n = int(min(90, max(14, 5 * math.sqrt(r * self.zoom) + 8)))
        P = arc(x, y, r, 0, 360, n)[:-1]
        return self.cut(P, cut) if cut else self.fill(P, colour, ink, a) if colour is not None else self.line(P, ink, closed=True)

    def shade(self, pts, a=.18, light=False):
        """A transparent wash with no outline. Light from the upper left, shadow on the right and underneath."""
        tone = C.col("#fff9ea" if light else self.look.shadow)[:3]
        for Q in self._prepare(pts, True):
            self.d.polygon(self._waver(_dense(Q, 9 * self.du, True)).ravel().tolist(), fill=(*tone, int(255 * a * self.opacity)))
        return self

    def tube(self, x0, y0, x1, y1, colour, ink="obj"):
        """An uncut upright cylinder: flat colour, a bright strip and a shaded side."""
        self.rect(x0, y0, x1, y1, colour, None)
        w = x1 - x0
        self.shade([(x0 + .62 * w, y0), (x1, y0), (x1, y1), (x0 + .62 * w, y1)], .2)
        self.shade([(x0 + .86 * w, y0), (x1, y0), (x1, y1), (x0 + .86 * w, y1)], .17)
        self.shade([(x0 + .16 * w, y0), (x0 + .3 * w, y0), (x0 + .3 * w, y1), (x0 + .16 * w, y1)], .34, light=True)
        if ink:
            self.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], ink, closed=True)
        return self

    def flow(self, path, moved, gap=.1, size=.35, colour="#ffffff", weight="fine", a=.9, lanes=(0.,)):
        """Ink dashes carried along a path. `moved` is the distance in metres the fluid has really travelled,
        so the marks stop when the piston stops and run backwards if you scrub backwards."""
        colour = colour if self.look.light else None             # on a dark sheet the pen itself is the bright line
        P = np.asarray(path, float)
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        for i, off in enumerate(lanes):
            start = (moved + gap * ((i * .382) % 1)) % gap
            for k in np.arange(start - gap, s[-1], gap):
                lo, hi = max(0, k), min(s[-1], k + gap * size)
                if hi <= lo:
                    continue
                q = np.linspace(lo, hi, 5)
                xy = np.column_stack([np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])])
                if off:
                    T = np.gradient(xy, axis=0)
                    T /= np.maximum(np.hypot(*T.T), 1e-9)[:, None]
                    xy = xy + off * np.column_stack([-T[:, 1], T[:, 0]])
                self.line(xy, weight, colour, a=a)
        return self

    def place(self, name, x, y, turn=0.):
        """Put a rigid piece on the drawing with its own origin at (x, y)."""
        self.scene._place(self, name, x, y, turn)
        return self


def _corners(Q, limit=38):
    """Split where the direction jumps."""
    if len(Q) < 3:
        return [Q]
    d = np.diff(Q, axis=0)
    keep = np.hypot(*d.T) > 1e-6
    Q, d = np.vstack([Q[:1], Q[1:][keep]]), d[keep]
    if len(d) < 2:
        return [Q] if len(Q) > 1 else []
    ang = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
    turn = np.abs((np.diff(ang) + 180) % 360 - 180)
    at = [0] + [i + 1 for i in np.nonzero(turn > limit)[0]] + [len(Q) - 1]
    return [Q[a:b + 1] for a, b in zip(at, at[1:]) if b > a]


# ------------------------------------------------------------------ scene
class Scene:
    """Collects the artwork. Decorate functions with still(), piece() and live(), then call draw()."""

    def __init__(self, look="ink"):
        self.look = LOOKS[look] if isinstance(look, str) else look
        self._still, self._front, self._live, self._pieces = [], [], [], {}
        self._tiles, self._art, self._last = OrderedDict(), OrderedDict(), {}

    def still(self, box=None, front=False):
        """fn(pen): structure that never moves. `box` (x0, y0, x1, y1) in metres skips it elsewhere.
        front=True is a cover in front of the moving parts; draw(..., cover=1) shows it, cover=0 removes it."""
        def add(fn):
            (self._front if front else self._still).append((fn, box))
            return fn
        return add

    def piece(self, name, box):
        """fn(pen): a rigid part in its own metres, inked once. `box` must enclose all of it."""
        def add(fn):
            self._pieces[name] = (fn, box)
            return fn
        return add

    def live(self, fn):
        """fn(pen, state): everything that changes. Called in the order defined."""
        self._live.append(fn)
        return fn

    # -- still artwork
    def _tile(self, size, level, ix, iy, front):
        du = min(size) / 480
        key = (round(du, 4), level, ix, iy, front)
        if key in self._tiles:
            self._tiles.move_to_end(key)
            return self._tiles[key]
        n = max(8, int(round(TILE * du)))
        zoom = 2 ** (level / 2)
        span = TILE / zoom                                   # metres across one tile
        im = Image.new("RGB", (2 * n, 2 * n), C.col(self.look.ink if front else self.look.paper)[:3])
        mask = Image.new("L", im.size, 0) if front else None
        left, top = ix * span, (iy + 1) * span
        pen = Pen(im, left, top, 2 * n / span, 2 * n / TILE, self.look, zoom, mask, self)
        for fn, box in self._front if front else self._still:
            if box is None or pen.sees(*box):
                fn(pen)
        im = im.reduce(2)
        arr = np.asarray(im, np.float32) * _grain(n, ix, iy, self.look.grain)[..., None]
        out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        if front:
            mask = mask.reduce(2)
            out = (out, mask) if mask.getbbox() else None
        self._tiles[key] = out
        while len(self._tiles) > KEEP:
            self._tiles.popitem(last=False)
        return out

    def _plate(self, size, view, level, front=False):
        """The still artwork as this camera sees it, resampled from tiles of one level."""
        w, h = size
        n = max(8, int(round(TILE * min(size) / 480)))
        span = TILE / 2 ** (level / 2)
        x0, y1 = view.left, view.top
        x1, y0 = x0 + w / view.px, y1 - h / view.px
        ix0, ix1, iy0, iy1 = (math.floor(v / span) for v in (x0, x1, y0, y1))
        key = (size, level, ix0, ix1, iy0, iy1, front)
        if self._last.get(front, (None,))[0] != key:
            big = ((ix1 - ix0 + 1) * n, (iy1 - iy0 + 1) * n)
            board, veil = Image.new("RGB", big, C.col(self.look.paper)[:3]), Image.new("L", big, 0) if front else None
            for ix in range(ix0, ix1 + 1):
                for iy in range(iy0, iy1 + 1):
                    t = self._tile(size, level, ix, iy, front)
                    spot = ((ix - ix0) * n, (iy1 - iy) * n)
                    if front and t:
                        board.paste(t[0], spot)
                        veil.paste(t[1], spot)
                    elif t and not front:
                        board.paste(t, spot)
            self._last[front] = (key, board, veil)
        _, board, veil = self._last[front]
        k = n / span
        box = ((x0 - ix0 * span) * k, ((iy1 + 1) * span - y1) * k)
        box = (*box, min(board.width, box[0] + w / view.px * k), min(board.height, box[1] + h / view.px * k))
        art = board.resize(size, Image.Resampling.BICUBIC, box)
        return (art, veil.resize(size, Image.Resampling.BILINEAR, box)) if front else art

    # -- rigid pieces
    def _place(self, pen, name, x, y, turn):
        fn, box = self._pieces[name]
        size = max(box[2] - box[0], box[3] - box[1]) * pen.px
        if not pen.live or size > 2600 or size < 3:             # very large on screen: ink only what is visible
            with pen.at(x, y, turn):
                if pen.sees(*box, margin=0):
                    fn(pen)
            return
        level = round(2 * math.log2(pen.zoom))
        key = (name, level, round(pen.du, 4))
        if key not in self._art:
            pad = 5 / pen.zoom
            b = (box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad)
            k = pen.zoom * pen.du * 2                           # drawn at twice the size of the working frame
            dim = (int(math.ceil((b[2] - b[0]) * k / 2) * 2), int(math.ceil((b[3] - b[1]) * k / 2) * 2))
            im, mask = Image.new("RGB", dim, C.col(self.look.ink)[:3]), Image.new("L", dim, 0)
            p = Pen(im, b[0], b[3], k, pen.du * 2, self.look, pen.zoom, mask, self)
            fn(p)
            im = im.reduce(2).convert("RGBA")
            im.putalpha(mask.reduce(2))
            self._art[key] = (im, (-b[0] * k / 2, b[3] * k / 2), k / 2)
            while len(self._art) > 60:
                self._art.popitem(last=False)
        im, origin, k = self._art[key]
        X, Y = pen._pix(np.array([[x, y]], float))[0]
        base = math.degrees(math.atan2(pen._f[3], pen._f[2]))
        pin(origin, (X, Y), -(turn + base), pen.px / k).draw(pen.im, im, pen.opacity)
        pen.d = ImageDraw.Draw(pen.im, "RGBA")

    # -- one frame
    def draw(self, size, view, state=None, cover=0.):
        """A finished RGB frame. It depends only on its arguments, so any frame can be drawn at any time."""
        zoom = view.px / (min(size) / 480)
        at = 2 * math.log2(zoom)
        level = math.ceil(at - 1e-6)
        art = self._plate(size, view, level)
        near = C.clamp((at - (level - .22)) / .22)               # blend into the next level before switching
        if near > 0:
            art = Image.blend(art, self._plate(size, view, level + 1), near)
        big = art.resize((size[0] * 2, size[1] * 2), Image.Resampling.NEAREST)
        pen = Pen(big, view.left, view.top, view.px * 2, min(size) / 240, self.look, 2 ** (level / 2), None, self, True)
        for fn in self._live:
            fn(pen, state)
        if cover > 0 and self._front:
            lid, veil = self._plate(size, view, level, True)
            if veil.getbbox():
                veil = veil.point(lambda v: int(v * min(1, cover)))
                big.paste(lid.resize(big.size, Image.Resampling.NEAREST), (0, 0), veil.resize(big.size, Image.Resampling.NEAREST))
        return big.reduce(2)


_gr = {}


def _grain(n, ix, iy, amt):
    """Uneven wash and paper tooth. The slow part is continuous across tile edges."""
    if n not in _gr:
        _gr[n] = np.random.default_rng(11).normal(0, 1, (n, n)).astype(np.float32)
    s = (np.arange(n, dtype=np.float32) + .5) / n * 4              # 4 cells a tile: the 256-cell noise repeats cleanly
    x, y = np.meshgrid(s + (ix % 256) * 4, s + (-iy % 256) * 4)
    return (1 + amt * .55 * _noise(0, x / 4, y / 4) + amt * .4 * _noise(2, x, y) + amt * .22 * _noise(1, x * 4, y * 4)
            + amt * .22 * _gr[n])


# ------------------------------------------------------------------ camera
@dataclass(frozen=True)
class View:
    """Centre in metres, metres across the frame, frame size in pixels."""
    x: float
    y: float
    w: float
    size: tuple

    @property
    def px(self):
        return self.size[0] / self.w

    @property
    def left(self):
        return self.x - self.w / 2

    @property
    def top(self):
        return self.y + self.size[1] / self.px / 2

    def __call__(self, x, y):
        """World metres to frame pixels."""
        return (x - self.left) * self.px, (self.top - y) * self.px

    def du(self, x, y):
        """World metres to the kit's design units, for lettering on a Canvas."""
        k = min(self.size) / 480
        a, b = self(x, y)
        return a / k, b / k

    @classmethod
    def box(cls, rect, size):
        """Fit a rectangle of the drawing into the part of the frame that phone buttons and captions leave free."""
        x0, y0, x1, y1 = rect
        k = min(size) / 480
        W, H = size[0] / k, size[1] / k
        l, t, r, b = (24, 64, 24, 170) if H > W else (40, 28, 40, 40)
        zoom = min((W - l - r) / (x1 - x0), (H - t - b) / (y1 - y0))       # design units per metre
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        return cls(cx + (r - l) / 2 / zoom, cy - (b - t) / 2 / zoom, W / zoom, tuple(size))


def fly(a, b, u, rho=1.25):
    """The shortest-feeling path between two views: pull back, travel, push in (van Wijk and Nuij, 2003)."""
    if u <= 0:
        return a
    if u >= 1:
        return b
    d = math.hypot(b.x - a.x, b.y - a.y)
    if d < 1e-6 * max(a.w, b.w):
        return View(a.x, a.y, a.w * (b.w / a.w) ** u, a.size)
    r2 = rho * rho
    b0 = (b.w ** 2 - a.w ** 2 + r2 * r2 * d * d) / (2 * a.w * r2 * d)
    b1 = (b.w ** 2 - a.w ** 2 - r2 * r2 * d * d) / (2 * b.w * r2 * d)
    r0, r1 = (math.log(math.sqrt(q * q + 1) - q) if q < 1e7 else -math.log(2 * q) for q in (b0, b1))
    s = u * (r1 - r0)
    w = a.w * math.cosh(r0) / math.cosh(s + r0)
    go = a.w / r2 * (math.cosh(r0) * math.tanh(s + r0) - math.sinh(r0)) / d
    return View(a.x + (b.x - a.x) * go, a.y + (b.y - a.y) * go, w, a.size)


class Route:
    """Camera stops: (arrive, leave, rectangle in metres), with arrive and leave on the film's 0..1 clock."""

    def __init__(self, *stops):
        flat = [v for s in stops for v in s[:2]]
        if any(p > q for p, q in zip(flat, flat[1:])) or any(p[1] >= q[0] for p, q in zip(stops, stops[1:])):
            raise ValueError("camera stops must be in order, with time to travel between them")
        self.stops = stops

    def at(self, u, size):
        s = self.stops
        for k, (a, b, rect) in enumerate(s):
            if u <= b or k == len(s) - 1:
                if u >= a or k == 0:
                    return View.box(rect, size)
                pa = s[k - 1]
                return fly(View.box(pa[2], size), View.box(rect, size), ease(u, pa[1], a))


# ------------------------------------------------------------------ motion
class Track:
    """A smooth curve through (time, value) keys that never overshoots (monotone cubic).
    Equal neighbouring values hold still. Use one for the single quantity that drives the machine."""

    def __init__(self, *keys):
        self.t, self.v = (np.array(q, float) for q in zip(*keys))
        h = np.diff(self.t)
        if len(keys) < 2 or (h <= 0).any():
            raise ValueError("keys need increasing times")
        d = np.diff(self.v) / h
        m = np.concatenate([[d[0]], np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / np.where(d[:-1] + d[1:] == 0, 1, d[:-1] + d[1:]), 0), [d[-1]]])
        self.m, self.h = m, h

    def __call__(self, t):
        t = float(np.clip(t, self.t[0], self.t[-1]))
        k = min(int(np.searchsorted(self.t, t, "right")) - 1, len(self.h) - 1)
        h, u = self.h[k], (t - self.t[k]) / self.h[k]
        return float(self.v[k] * (1 + 2 * u) * (1 - u) ** 2 + h * self.m[k] * u * (1 - u) ** 2
                     + self.v[k + 1] * u * u * (3 - 2 * u) + h * self.m[k + 1] * u * u * (u - 1))


def arc(x, y, r, a0, a1, n=40):
    """Points on a circle, degrees anticlockwise from the right."""
    return [(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]


def two_bone(a, b, l1, l2, side=1):
    """The middle joint between two hinged lengths: elbow, knee or a pair of links.
    side=1 bends to the left of the line a to b. Raises if the ends are out of reach."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    if not abs(l1 - l2) - 1e-9 <= d <= l1 + l2 + 1e-9 or d == 0:
        raise ValueError(f"{d:.3f} m cannot be spanned by links of {l1:.3f} and {l2:.3f} m")
    k = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = side * math.sqrt(max(0, l1 * l1 - k * k))
    return a[0] + (k * dx - h * dy) / d, a[1] + (k * dy + h * dx) / d


def crank_slider(angle, crank, rod, at=(0, 0), axis=0., offset=0.):
    """Crank pin and crosshead for a crank angle in degrees. `axis` is the direction the slider moves in."""
    a = math.radians(angle - axis)
    cx, cy = crank * math.cos(a), crank * math.sin(a)
    if abs(cy - offset) > rod:
        raise ValueError("connecting rod is too short for this crank")
    sx, sy = cx + math.sqrt(rod * rod - (cy - offset) ** 2), offset
    c, s = math.cos(math.radians(axis)), math.sin(math.radians(axis))
    turn = lambda x, y: (at[0] + c * x - s * y, at[1] + s * x + c * y)
    return turn(cx, cy), turn(sx, sy)


def gear(teeth, r, depth=None):
    """Outline of a gear with its pitch circle at r. Meshing gears need r in proportion to teeth."""
    depth = depth or 4.4 * r / teeth
    out, p = [], math.tau / teeth
    for i in range(teeth):
        for f, q in ((-.29, -.5), (-.14, .5), (.14, .5), (.29, -.5)):
            a = (i + f) * p
            out.append(((r + q * depth) * math.cos(a), (r + q * depth) * math.sin(a)))
    return out


def spring(a, b, r, turns):
    """A coil seen from the side, between two points. It stretches with them."""
    u = np.linspace(0, 1, turns * 12 + 1)
    (x0, y0), (x1, y1) = a, b
    d = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / d, (x1 - x0) / d
    k = r * np.sin(u * turns * math.tau) * np.clip(np.minimum(u, 1 - u) * turns * 2, 0, 1)
    return list(zip(x0 + (x1 - x0) * u + nx * k, y0 + (y1 - y0) * u + ny * k))


def verify(motion, rods=(), joints=(), within=(), steps=48, span=(0., 1.)):
    """Check the mechanism itself before anything is drawn. Returns a list of problems, empty when it works.

    motion(phase) returns {name: (x, y) or number}.
    rods    (a, b, length)      the distance between two points never changes
    joints  (a, b)              two points always coincide
    within  (name, low, high)   a number stays in range, such as a stroke or a valve lift
    """
    bad = {}
    for k in range(steps + 1):
        p = span[0] + (span[1] - span[0]) * k / steps
        try:
            m = motion(p)
        except ValueError as err:
            bad.setdefault("motion", f"phase {p:.3f}: {err}")
            continue
        for a, b, n in rods:
            d = math.dist(m[a], m[b])
            if abs(d - n) > 1e-6 * max(1, n):
                bad.setdefault(("rod", a, b), f"{a} to {b} should stay {n:g} m but is {d:.4f} m at phase {p:.3f}")
        for a, b in joints:
            if math.dist(m[a], m[b]) > 1e-6:
                bad.setdefault(("joint", a, b), f"{a} and {b} come apart by {math.dist(m[a], m[b]):.4f} m at phase {p:.3f}")
        for n, lo, hi in within:
            if not lo - 1e-9 <= m[n] <= hi + 1e-9:
                bad.setdefault(n, f"{n} reaches {m[n]:.4f}, outside {lo:g} to {hi:g}, at phase {p:.3f}")
    return list(bad.values())


# ------------------------------------------------------------------ people
def _tube(points, radii, n=9):
    """Outline of a soft limb along a smooth centre line."""
    P = np.asarray(points, float)
    u = np.linspace(0, 1, n * (len(P) - 1) + 1)
    if len(P) == 3:
        q = (4 * P[1] - P[0] - P[2]) / 2                     # passes through the joint, then pull it in slightly
        q = P[1] + (q - P[1]) * .62
        X = ((1 - u) ** 2)[:, None] * P[0] + (2 * u * (1 - u))[:, None] * q + (u ** 2)[:, None] * P[2]
    else:
        k = np.linspace(0, 1, len(P))
        X = np.column_stack([np.interp(u, k, P[:, 0]), np.interp(u, k, P[:, 1])])
    r = np.interp(u, np.linspace(0, 1, len(radii)), radii)
    T = np.gradient(X, axis=0)
    T /= np.maximum(np.hypot(*T.T), 1e-9)[:, None]
    N = np.column_stack([-T[:, 1], T[:, 0]])

    def cap(c, t, rad):
        a = math.degrees(math.atan2(t[1], t[0]))
        return arc(c[0], c[1], rad, a + 90, a - 90, 7)[1:-1]
    return np.vstack([X + N * r[:, None], cap(X[-1], T[-1], r[-1]), (X - N * r[:, None])[::-1], cap(X[0], -T[0], r[0])])


def _soft(P, rounds=2):
    """Round the corners of a closed outline (Chaikin)."""
    P = np.asarray(P, float)
    for _ in range(rounds):
        Q = np.roll(P, -1, 0)
        P = np.stack([.75 * P + .25 * Q, .25 * P + .75 * Q], 1).reshape(-1, 2)
    return P


def person(pen, x, y, h=1.65, face=-1, hands=None, lean=0., dip=0., step=.16, shirt="#b4553f", legs="#4c5f78",
           skin="#a9714b", hair="#2c211d", hat=None, scarf=None, skirt=False, between=None):
    """A side-view worker, standing at (x, y) and facing left (-1) or right (1), drawn for scale and for purpose.

    hands: [near, far] points the two hands must hold. Elbows follow. Raises ValueError when a hand cannot reach,
    so a floating grip never renders. `between` draws whatever is held, after the far arm and before the near arm.
    lean is degrees forward, dip lowers the hips as a share of height. hat and scarf are colours.
    """
    f, H = face, h
    hip = (x - f * .012 * H, y + (.515 - dip) * H)
    a = math.radians(lean)

    def up(d, fwd=0.):                                         # along the spine from the hip, and forward of it
        return hip[0] + f * (math.sin(a) * d + math.cos(a) * fwd), hip[1] + math.cos(a) * d - math.sin(a) * fwd
    sho, neck = up(.285 * H, .004 * H), up(.335 * H, .012 * H)
    n = a * .45                                                # the head stays more level than the back
    skull = (neck[0] + f * (math.sin(n) * .083 + math.cos(n) * .02) * H, neck[1] + (math.cos(n) * .083 - math.sin(n) * .02) * H)

    def t(u, v):                                               # points on the head: u forward, v up
        u, v = u * 1.13 * H, v * 1.13 * H
        return skull[0] + f * (math.cos(n) * u + math.sin(n) * v), skull[1] - math.sin(n) * u + math.cos(n) * v
    dark = lambda c, k=.17: mix(c, "#33242c", k)
    fine = pen.zoom * H > 60

    def leg(dx, colour, tone, shoe):
        foot = (x + f * dx, y + .035 * H)
        knee = two_bone(hip, foot, .255 * H, .25 * H, side=f)
        if skirt:
            pen.fill(_tube([knee, foot], [.03 * H, .019 * H]), tone, "fine")
        else:
            pen.fill(_tube([hip, knee, foot], [.062 * H, .046 * H, .034 * H]), colour, "fine")
        pen.fill([(foot[0] - f * .035 * H, y), (foot[0] + f * .1 * H, y), (foot[0] + f * .098 * H, y + .02 * H),
                  (foot[0] + f * .03 * H, y + .046 * H), (foot[0] - f * .034 * H, y + .044 * H)], shoe, "fine")
        return knee

    def arm(at, target, colour, tone):
        reach, l1, l2 = math.dist(at, target), .172 * H, .168 * H
        if reach > l1 + l2:
            raise ValueError(f"hand is {reach - l1 - l2:.2f} m short of its grip")
        elbow = two_bone(at, target, l1, l2, side=-f)
        pen.fill(_tube([elbow, target], [.028 * H, .019 * H]), tone, "fine")
        cuff = tuple(e + (g - e) * .22 for e, g in zip(elbow, target))
        pen.fill(_tube([at, elbow, cuff], [.045 * H, .037 * H, .034 * H]), colour, "fine")

    def fist(at, tone):
        pen.circle(at[0], at[1], .025 * H, tone, "fine")
        if fine and pen.zoom * H > 220:
            for k in (-.35, .3):
                pen.line([(at[0] - .014 * H, at[1] + k * .02 * H), (at[0] + .012 * H, at[1] + k * .02 * H)], "hair")

    rest = [(sho[0] + f * .03 * H, sho[1] - .31 * H), (sho[0] + f * .06 * H, sho[1] - .3 * H)]
    near, far = hands or rest
    arm((sho[0] + f * .02 * H, sho[1] + .004 * H), far, dark(shirt), dark(skin))
    fist(far, dark(skin))
    if between:
        between()
    front = leg(step, dark(legs), dark(skin), dark("#4a3a30"))
    leg(-step * .7, legs, skin, "#4a3a30")
    pen.fill(_tube([neck, t(-.008, -.03)], [.031 * H, .029 * H]), dark(skin, .08), "fine")
    pen.fill(_tube([up(.0), up(.1 * H), up(.2 * H, .008 * H), up(.295 * H, .004 * H)], [.066 * H, .066 * H, .078 * H, .05 * H]), shirt, "obj")
    if skirt:
        hem = y + .155 * H
        pen.fill(_soft([up(.05 * H, -.072 * H), up(.055 * H, .07 * H), up(-.02 * H, .088 * H), (front[0] + f * .045 * H, front[1] + .01 * H),
                  (max((front[0] + f * .04 * H, x + f * (step + .07 * H)), key=lambda q: q * f), hem),
                  (x + f * .03 * H, hem - .016 * H), (x - f * (step * .7 + .07 * H), hem + .006 * H), up(-.03 * H, -.098 * H)], 1), legs, "obj")
        for k in (-.5, 0., .5):
            pen.line([up(.0, k * .08 * H), (x + f * (.02 + k * (step + .05 * H)), hem + .03 * H)], "hair")
    # skull, nose and jaw in one outline, so the direction of the gaze reads at a glance
    pen.fill(_soft([t(-.05, .03), t(-.056, -.005), t(-.045, -.038), t(-.012, -.052), t(.024, -.06), t(.044, -.05), t(.046, -.034),
              t(.05, -.027), t(.049, -.016), t(.063, -.008), t(.051, .01), t(.048, .034), t(.028, .058), t(-.005, .067), t(-.035, .056)], 1),
             skin, "fine")
    if scarf:
        pen.fill(_soft([t(-.04, -.03), t(-.062, -.02), t(-.1, -.075), t(-.075, -.088), t(-.03, -.052)], 1), dark(scarf), "fine")
        pen.fill(_soft([t(.053, .03), t(.036, .068), t(-.004, .078), t(-.044, .066), t(-.068, .026), t(-.064, -.02), t(-.044, -.04),
                  t(-.026, -.018), t(-.012, .016), t(.018, .032)]), scarf, "fine")
    else:
        pen.fill(_soft([t(.052, .03), t(.036, .066), t(-.005, .074), t(-.042, .06), t(-.064, .02), t(-.056, -.03), t(-.036, -.02),
                  t(-.024, .014), t(.012, .034)]), hair, "fine")
        if hat:
            pen.fill(_soft([t(.1, .03), t(-.085, .038), t(-.062, .05), t(-.05, .088), t(.0, .1), t(.044, .086), t(.052, .048)], 1), hat, "fine")
    if fine:
        pen.circle(*t(.03, .004), .0055 * H, "#201712", None)
        pen.line([t(.046, -.033), t(.03, -.034)], "hair")
        pen.line([t(.018, .019), t(.042, .02)], "hair")
    arm(sho, near, shirt, skin)
    fist(near, skin)
    return {"shoulder": sho, "hip": hip, "head": skull}


# ------------------------------------------------------------------ lettering, in the kit's design units
def label(c, view, at, text, by, u=1., look="ink", size=17, anchor=None, fnt="serif-b"):
    """A note with a leader line to a point on the drawing. `by` is the text position relative to that point,
    in design units. The line draws itself, then the words appear. The text goes through the kit's QA log."""
    if u <= 0:
        return
    lk = LOOKS[look] if isinstance(look, str) else look
    x, y = view.du(*at)
    tx, ty = x + by[0], y + by[1]
    side = anchor or ("lm" if by[0] >= 0 else "rm")
    end = (tx - 6 if side[0] == "l" else tx + 6 if side[0] == "r" else tx, ty)
    g = ease(u, 0, .55)
    c.circle(x, y, 2.6, lk.accent, a=min(1, u * 5))
    c.line([(x, y), (x + (end[0] - x) * g, y + (end[1] - y) * g)], lk.accent, 1.4)
    c.text(tx, ty, text, size, fnt, lk.note, a=ease(u, .4, 1.), anchor=side, align="left" if side[0] == "l" else "right")


def scale_bar(c, view, x, y, look="ink", a=1., most=120):
    """A bar of a round length that always tells the truth about the current zoom."""
    lk = LOOKS[look] if isinstance(look, str) else look
    k = min(view.size) / 480
    per = view.px / k                                        # design units per metre
    best = max((m * 10. ** e for e in range(-4, 4) for m in (1, 2, 5) if m * 10. ** e * per <= most), default=1e-4)
    w = best * per
    name = f"{best:g} m" if best >= 1 else f"{best * 100:g} cm" if best >= .01 else f"{best * 1000:g} mm"
    c.rect(x, y - 2.2, x + w / 2, y + 2.2, lk.note, a=a)
    c.rect(x + w / 2, y - 2.2, x + w, y + 2.2, outline=lk.note, width=1, a=a)
    c.text(x, y - 13, name, 14, "serif-b", lk.note, a=a, anchor="lm")


def ruler(c, view, x, y0, y1, every, look="ink", a=1., unit="m", size=13, side=-1):
    """Depth or height marks beside the object, measured on the drawing itself."""
    lk = LOOKS[look] if isinstance(look, str) else look
    (X, A), (_, B) = view.du(x, y0), view.du(x, y1)
    c.line([(X, A), (X, B)], lk.note, 1, a=a)
    n = int(round(abs(y1 - y0) / every))
    for i in range(n + 1):
        v = y0 + (y1 - y0) * i / n if n else y0
        _, Y = view.du(x, v)
        c.line([(X, Y), (X + side * 6, Y)], lk.note, 1, a=a)
        c.text(X + side * 10, Y, f"{abs(v):g} {unit}", size, "serif-b", lk.note, a=a, anchor="rm" if side < 0 else "lm")


# ------------------------------------------------------------------ film
class Film(Study):
    """Ties a scene to spoken lines. Same clock as the history studies: draw(size, u, t) with u in 0..1,
    and `keys` says where each narrated line starts on that clock."""

    def __init__(self, draw, overlay=None, keys=None, look="ink"):
        super().__init__(draw, "", overlay)
        self.look = LOOKS[look] if isinstance(look, str) else look
        self.cues = keys

    def setup(self, timings, duration, keys=None):
        super().setup(timings, duration, keys or self.cues or tuple(i / len(timings) for i in range(len(timings) + 1)) if timings else (0, 1))

    def frame(self, t, k):
        from . import brand
        u = float(np.interp(t, self.times, self.keys))
        c = C.Canvas()
        c.im.paste(self.draw((C.W, C.H), u, t).resize(c.im.size, Image.Resampling.NEAREST))
        if self.overlay:
            self.overlay(c, u)
        end = ease(t, self.end - 1.1, self.end - .65)
        if end:
            c.rect(0, 0, C.DW, C.DH, fill=self.look.paper, a=.9 * end)
            brand.stamp(c, C.DW / 2, C.DH * .44, 78, a=end)
            c.text(C.DW / 2, C.DH * .44 + 66, "UMBRIQ", 23, "disp-b", self.look.note, a=end)
        return c.out()
