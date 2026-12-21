"""UMBRIQ channel mark (brand/umbriq-mark.png): a rounded tile or the bare mark, for the end card or a corner.

    from nk import brand
    brand.stamp(cv, x, y, size=44, a=1.0, kind="tile")   # kind "tile" (navy tile) or "mark" (no background)

Keep it small and out of the way during the film; the end card can show it larger with the channel name.
"""
import os
import numpy as np
from PIL import Image, ImageDraw
from .core import K

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.environ.get("NK_BRAND_MARK", os.path.join(ROOT, "brand", "umbriq-mark.png"))
NAVY = (19, 35, 58)
_cache = {}


def _src():
    if "src" not in _cache:
        _cache["src"] = Image.open(PATH).convert("RGB")
    return _cache["src"]


def image(px, kind="tile"):
    key = (px, kind)
    if key in _cache:
        return _cache[key]
    im = _src()
    if kind == "mark":
        a = np.asarray(im, np.int16)
        d = np.abs(a - np.array(NAVY)).sum(axis=2)
        alpha = np.clip((d - 10) * 12, 0, 255).astype(np.uint8)
        rgba = np.dstack([np.asarray(im), alpha])
        out = Image.fromarray(rgba, "RGBA").crop((140, 140, 640, 640))
    else:
        out = im.convert("RGBA")
        m = Image.new("L", out.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, out.size[0] - 1, out.size[1] - 1], radius=int(out.size[0] * 0.22),
                                            fill=255)
        out.putalpha(m)
    out = out.resize((px, px), Image.LANCZOS)
    _cache[key] = out
    return out


def stamp(cv, x, y, size=44, a=1.0, kind="tile"):
    """Draw the mark centred at design (x, y), `size` design units wide."""
    if a <= 0:
        return
    cv.paste(image(max(4, int(round(size * K))), kind), x, y, a=a)
