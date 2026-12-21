"""Watercolour look: irregular wash edges, edge darkening, pigment granulation, paper texture, painted on 'twos'.

Usage: wc = Paper(seed); wc.wash(mask_fn, colour, density); ...; img = wc.image()
Masks are drawn with a Canvas-like helper in design units, at canvas resolution.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .core import K, W, H, SS, noise2d, col

_cache = {}


def _noise(key, cell, seed, oct_=3):
    k = (key, cell, seed)
    if k not in _cache:
        _cache[k] = noise2d(W * SS, H * SS, cell * K, seed, oct_).astype(np.float32)
    return _cache[k]


def paper_tex(seed=1):
    k = ("paper", seed)
    if k not in _cache:
        n = noise2d(W * SS, H * SS, 3 * K, seed, 2) * 0.5 + noise2d(W * SS, H * SS, 30 * K, seed + 1, 3) * 0.5
        _cache[k] = (1 - 0.06 * n).astype(np.float32)
    return _cache[k]


class Mask:
    """Draw shapes in design units onto an 'L' mask at canvas scale."""

    def __init__(self):
        self.im = Image.new("L", (W * SS, H * SS), 0)
        self.d = ImageDraw.Draw(self.im)

    def poly(self, pts, v=255):
        self.d.polygon([(x * K, y * K) for x, y in pts], fill=v)
        return self

    def circle(self, x, y, r, v=255):
        self.d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=v)
        return self

    def ellipse(self, x, y, rx, ry, v=255):
        self.d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=v)
        return self

    def rect(self, x0, y0, x1, y1, v=255):
        self.d.rectangle([x0 * K, y0 * K, x1 * K, y1 * K], fill=v)
        return self

    def line(self, pts, w, v=255):
        self.d.line([(x * K, y * K) for x, y in pts], fill=v, width=max(1, int(w * K)), joint="curve")
        return self

    def arr(self):
        return np.asarray(self.im, np.float32) / 255


class Paper:
    def __init__(self, paper="#f4eee2", seed=1, boil=0):
        self.seed, self.boil = seed, boil
        base = np.array(col(paper)[:3], np.float32) / 255
        self.img = np.ones((H * SS, W * SS, 3), np.float32) * base[None, None, :] * paper_tex(seed)[..., None]

    def wash(self, mask, colour, density=0.8, wobble=0.22, soft=2.5, edge=0.45, gran=0.25, grad=None):
        """mask: Mask or float array 0..1. colour: pigment hex. Applied subtractively (multiply)."""
        m = mask.arr() if isinstance(mask, Mask) else mask
        sd = self.seed + 17 * self.boil
        n1 = _noise("w1", 14, sd)
        m0 = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(soft * K)),
                        np.float32) / 255
        m1 = np.clip((m0 + (n1 - 0.5) * wobble - 0.5) * 5 + 0.5, 0, 1)
        blur = np.asarray(Image.fromarray((m1 * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5 * K)),
                          np.float32) / 255
        rim = np.clip(m1 - blur, 0, 1) * 2.2
        g = _noise("g", 2.2, self.seed + 3, 2)
        dens = m1 * density * (1 - gran * 0.5 + gran * g) * (1 + edge * rim)
        if grad is not None:
            dens = dens * grad
        pig = np.array(col(colour)[:3], np.float32) / 255
        # subtractive: paper * (1 - d * (1 - pigment))
        self.img *= 1 - np.clip(dens, 0, 1.3)[..., None] * (1 - pig[None, None, :])

    def ink(self, layer_img):
        """composite an RGBA PIL image (e.g. text/ink lines) on top."""
        a = np.asarray(layer_img, np.float32) / 255
        al = a[..., 3:4]
        self.img = self.img * (1 - al) + a[..., :3] * al

    def image(self):
        return (np.clip(self.img, 0, 1) * 255).astype(np.uint8)


def vgrad(y0, y1, v0=1.0, v1=0.3):
    """vertical density gradient (design units)."""
    ys = (np.arange(H * SS, dtype=np.float32) / K)
    g = np.clip((ys - y0) / max(1e-6, (y1 - y0)), 0, 1)
    g = v0 + (v1 - v0) * g
    return np.repeat(g[:, None], W * SS, axis=1)


def lift(p, mask, soft=6.0, amount=1.0, paper="#f5efe3"):
    """lift pigment back to bare paper inside mask (like blotting a wet wash)."""
    m = mask.arr() if isinstance(mask, Mask) else mask
    sm = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(soft * K)),
                    np.float32) / 255 * amount
    base = np.array(col(paper)[:3], np.float32) / 255 * paper_tex(p.seed)[..., None]
    p.img = p.img * (1 - sm[..., None]) + base * sm[..., None]
