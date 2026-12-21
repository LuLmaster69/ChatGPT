"""Comic-book helpers: Ben-Day halftone dots from a shade field, bursts, caption boxes, speech bubbles."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .core import K, W, H, SS, col, Canvas

_grid = {}


def _uv(cell, angle):
    key = (cell, angle)
    if key not in _grid:
        h, w = H * SS, W * SS
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        a = math.radians(angle)
        u = (xx * math.cos(a) + yy * math.sin(a)) / (cell * K)
        v = (-xx * math.sin(a) + yy * math.cos(a)) / (cell * K)
        du, dv = u - np.floor(u) - 0.5, v - np.floor(v) - 0.5
        _grid[key] = np.sqrt(du * du + dv * dv)
    return _grid[key]


def shade_mask():
    return Image.new("L", (W * SS, H * SS), 0)


def halftone(c, shade, colour, cell=6.0, angle=45, gain=1.0):
    """shade: 'L' PIL image or float array 0..1 at canvas scale. Dots grow with shade."""
    s = np.asarray(shade, np.float32) / 255 if isinstance(shade, Image.Image) else shade
    r = 0.62 * np.sqrt(np.clip(s * gain, 0, 1))
    d = _uv(cell, angle)
    m = np.clip((r - d) * 6 * K * cell / 6 + 0.5, 0, 1)
    if m.max() <= 0:
        return
    lay = Image.new("RGBA", (W * SS, H * SS), col(colour))
    lay.putalpha(Image.fromarray((m * 255).astype(np.uint8), "L"))
    c.comp(lay)


def linear(x0, y0, x1, y1, v0=0.0, v1=1.0):
    h, w = H * SS, W * SS
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = (x1 - x0) * K, (y1 - y0) * K
    L2 = dx * dx + dy * dy
    t = ((xx - x0 * K) * dx + (yy - y0 * K) * dy) / max(L2, 1e-6)
    return v0 + (v1 - v0) * np.clip(t, 0, 1)


def burst(c, x, y, r, n=12, fill="#ffd400", outline="#111111", width=4, rot=0.0, a=1.0, jag=0.62):
    pts = []
    for k in range(n * 2):
        ang = rot + math.pi * k / n
        rr = r if k % 2 == 0 else r * jag
        pts.append((x + rr * math.cos(ang), y + rr * 0.72 * math.sin(ang)))
    c.poly(pts, fill=fill, a=a)
    c.line(pts + [pts[0]], outline, width, a=a)


def caption(c, x, y, text, size=20, fill="#ffe35a", ink="#111111", a=1.0, pad=10, fnt="disp-k"):
    lines = text.split("\n")
    ws = [c.tsize(l, size, fnt)[0] for l in lines]
    w = max(ws) + pad * 2
    h = len(lines) * size * 1.25 + pad * 1.4
    c.rect(x, y, x + w, y + h, fill=fill, a=a)
    c.line([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], ink, 3, a=a)
    for j, l in enumerate(lines):
        c.text(x + pad, y + pad * 0.8 + size * 0.62 + j * size * 1.25, l, size, fnt, ink, a, anchor="lm")
    return w, h


def bubble(c, x, y, text, size=22, tail=(0, 40), a=1.0, fnt="disp-k"):
    w = c.tsize(text, size, fnt)[0] + 40
    h = size * 2.1
    tx, ty = x + tail[0], y + h / 2 + tail[1]
    c.poly([(x - 14, y + h / 2 - 8), (x + 14, y + h / 2 - 8), (tx, ty)], fill="#ffffff", a=a)
    c.line([(x - 14, y + h / 2 - 6), (tx, ty), (x + 14, y + h / 2 - 6)], "#111111", 3, a=a)
    c.ellipse(x, y, w / 2, h / 2, fill="#ffffff", outline="#111111", width=3, a=a)
    c.text(x, y, text, size, fnt, "#111111", a)
