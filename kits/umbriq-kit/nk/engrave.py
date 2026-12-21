"""Line-engraving look: turn a greyscale 'value' image into hatching, with an optional spot colour.

draw your scene in greys (white = paper, black = darkest), then call engrave().
"""
import math
import numpy as np
from PIL import Image
from .core import K

_g = {}


def _grid(w, h):
    if (w, h) not in _g:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / K
        _g[(w, h)] = (xx, yy)
    return _g[(w, h)]


def hatch(v, angle=-35.0, period=4.2, offset=0.0, wob=0.6, seed=0):
    """Ink mask (0..1) from darkness v (0..1): parallel lines whose thickness grows with darkness."""
    h, w = v.shape
    xx, yy = _grid(w, h)
    a = math.radians(angle)
    u = (xx * math.cos(a) + yy * math.sin(a)) / period + offset
    u = u + wob * 0.08 * np.sin(xx * 0.05 + seed) * np.sin(yy * 0.043 + seed * 1.7)
    f = np.abs((u % 1.0) - 0.5) * 2          # 0 at line centre, 1 between lines
    edge = 0.12
    return np.clip((v * 1.05 - f) / edge + 0.5, 0, 1)


def engrave(value, spot=None, paper=(244, 236, 216), ink=(34, 26, 22), spot_ink=(120, 62, 22), boil=0, period=4.2):
    """value: HxW float darkness 0..1 (canvas resolution). spot: optional HxW 0..1 mask printed in spot_ink.
    boil: integer that shifts the line phase a little (hand-drawn 'line boil')."""
    off = 0.13 * (boil % 3)
    m1 = hatch(value, -35, period, off, seed=boil % 5)
    m2 = hatch(np.clip(value - 0.45, 0, 1) * 1.8, 55, period * 1.1, off * 0.7, seed=3 + boil % 5)
    m3 = hatch(np.clip(value - 0.8, 0, 1) * 5.0, 10, period * 0.9, off, seed=7)
    m = np.clip(m1 + m2 + m3, 0, 1)
    out = np.empty(value.shape + (3,), np.float32)
    out[:] = paper
    if spot is not None:
        sm = hatch(np.clip(spot, 0, 1) * 0.75, 0.0, period * 0.75, off) * (spot > 0.02) + 0.35 * spot
        sm = np.clip(sm, 0, 1)[..., None]
        out = out * (1 - sm) + np.array(spot_ink, np.float32) * sm
    out = out * (1 - m[..., None]) + np.array(ink, np.float32) * m[..., None]
    return out


def to_value(img):
    """PIL image (RGB/L) drawn in greys -> darkness array 0..1."""
    a = np.asarray(img.convert("L"), np.float32) / 255.0
    return 1.0 - a
