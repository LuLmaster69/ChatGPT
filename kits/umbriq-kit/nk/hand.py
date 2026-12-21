"""Hand-drawn helpers: wobbly lines, write-on reveals, chalk/pencil texture."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageChops, ImageFilter
from .core import K, Canvas, noise2d, col, font, clamp


def wob(pts, seed=0, amp=1.2, step=6):
    """Resample a polyline every `step` units and add smooth wobble."""
    pts = np.asarray(pts, float)
    out = []
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6.28, 3)
    total = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        L = np.linalg.norm(b - a)
        n = max(1, int(L / step))
        d = (b - a) / max(L, 1e-6)
        nrm = np.array([-d[1], d[0]])
        for j in range(n):
            u = j / n
            s = total + u * L
            off = amp * (0.6 * math.sin(s / 23 + ph[0]) + 0.3 * math.sin(s / 9 + ph[1]) + 0.1 * math.sin(s / 3.7 + ph[2]))
            out.append(tuple(a + (b - a) * u + nrm * off))
        total += L
    out.append(tuple(pts[-1]))
    return out


def rect_pts(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0 + 0.5)]


def ell_pts(cx, cy, rx, ry, a0=-100, a1=275, n=60):
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]


def partial(pts, u):
    """Prefix of polyline by arc-length fraction u."""
    if u <= 0:
        return []
    if u >= 1:
        return list(pts)
    P = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    L = cum[-1] * u
    i = int(np.searchsorted(cum, L)) - 1
    i = max(0, min(i, len(seg) - 1))
    f = (L - cum[i]) / max(seg[i], 1e-9)
    return [tuple(p) for p in P[: i + 1]] + [tuple(P[i] + (P[i + 1] - P[i]) * f)]


def stroke(c, pts, u=1.0, fill="#f4f1e8", width=2.4, a=1.0):
    p = partial(pts, u)
    if len(p) >= 2:
        c.line(p, fill, width, a)


def write_text(c, x, y, s, size, fnt, u, fill="#f4f1e8", a=1.0, anchor="mm"):
    """Text revealed left to right (u 0..1) with a soft edge."""
    if u <= 0 or a <= 0:
        return
    lay = c.layer()
    lay.text(x, y, s, size, fnt, fill, a, anchor=anchor)
    if u < 1:
        bb = lay.im.getbbox()
        if not bb:
            return
        x0, x1 = bb[0], bb[2]
        edge = x0 + (x1 - x0 + 30 * K) * u
        ramp = np.clip((edge - np.arange(lay.w)) / (14 * K), 0, 1)
        m = Image.fromarray((np.tile(ramp, (lay.h, 1)) * 255).astype(np.uint8))
        lay.im.putalpha(ImageChops.multiply(lay.im.getchannel("A"), m))
    c.comp(lay.im)


_tex = {}


def chalk_texture(w, h, seed=3, strength=0.55):
    key = (w, h, seed, strength)
    if key not in _tex:
        rng = np.random.default_rng(seed)
        fine = rng.random((h, w)).astype(np.float32)
        coarse = noise2d(w, h, 6 * K, seed, 2)
        t = np.clip(1 - strength * (fine * 0.7 + coarse * 0.6) + 0.25, 0, 1)
        _tex[key] = Image.fromarray((t * 255).astype(np.uint8))
    return _tex[key]


def chalkify(layer, seed=3, strength=0.55):
    """Multiply a layer's alpha by a grainy texture so strokes look like chalk or pencil."""
    tex = chalk_texture(layer.w, layer.h, seed, strength)
    layer.im.putalpha(ImageChops.multiply(layer.im.getchannel("A"), tex))
    return layer
