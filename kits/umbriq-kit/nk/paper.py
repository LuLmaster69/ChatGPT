"""Paper cut-out look: texture, drop shadows, 'on twos' stop-motion timing."""
import math
import numpy as np
from PIL import Image, ImageFilter, ImageChops
from .core import K, W, H, SS, noise2d

_tex = {}


def texture(w, h, seed=11, strength=0.10):
    """Fibrous paper grain as an 'L' multiply mask (255 = no change)."""
    key = (w, h, seed, strength)
    if key not in _tex:
        n = noise2d(w, h, 6 * K, seed, 3) * 0.6 + noise2d(w, h, 40 * K, seed + 1, 2) * 0.4
        fib = np.random.default_rng(seed).normal(0, 1, (h, w)).astype(np.float32)
        fib = np.asarray(Image.fromarray(((fib * 20 + 128).clip(0, 255)).astype(np.uint8)).filter(ImageFilter.BoxBlur(1)), np.float32) / 255
        m = 1 - strength * (0.7 * n + 0.3 * fib)
        _tex[key] = Image.fromarray((m * 255).clip(0, 255).astype(np.uint8), "L")
    return _tex[key]


def cut(layer, dx=3.0, dy=4.0, blur=3.0, alpha=0.38, strength=0.10, seed=11):
    """Turn a transparent RGBA layer (pixels at canvas scale) into a paper cut-out with a soft shadow."""
    im = layer.im if hasattr(layer, "im") else layer
    w, h = im.size
    a = im.getchannel("A")
    sh = a.filter(ImageFilter.GaussianBlur(blur * K)).point(lambda v: int(v * alpha))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (20, 12, 8, 0))
    shadow.putalpha(sh)
    out.alpha_composite(shadow, (int(dx * K), int(dy * K)))
    rgb = im.convert("RGB")
    t = texture(w, h, seed, strength).convert("RGB")
    rgb = ImageChops.multiply(rgb, t)
    top = rgb.convert("RGBA")
    top.putalpha(a)
    out.alpha_composite(top)
    return out


def twos(t, fps=12):
    """Hold time on 12 fps steps (stop-motion feel)."""
    return math.floor(t * fps) / fps


def jitter(t, amt=0.6, fps=12, seed=0):
    """Small per-held-frame offset, as if the paper piece was moved by hand."""
    k = int(math.floor(t * fps))
    r = np.random.default_rng(k * 7919 + seed)
    return float(r.uniform(-amt, amt)), float(r.uniform(-amt, amt))
