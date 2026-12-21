"""Pixel-art canvas: draw at 214x120, scale up with nearest neighbour."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from .core import W, H
import os

PW, PH = 214, 120
_F = {}


def pfont(size=16):
    if size not in _F:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "unifont.otf")
        if not os.path.exists(p):
            p = "/usr/share/fonts/opentype/unifont/unifont.otf"
        _F[size] = ImageFont.truetype(p, size)
    return _F[size]


_rc = {}


def rgb(h):
    if h in _rc:
        return _rc[h]
    k = h
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    _rc[k] = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.uint8)
    return _rc[k]


def _unused(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.uint8)


class Pix:
    def __init__(self, bg="#000000"):
        self.a = np.empty((PH, PW, 3), np.uint8)
        self.a[:] = rgb(bg)

    def rect(self, x0, y0, x1, y1, c):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        self.a[max(0, y0):max(0, min(PH, y1)), max(0, x0):max(0, min(PW, x1))] = rgb(c)

    def px(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < PW and 0 <= y < PH:
            self.a[y, x] = rgb(c)

    def line(self, x0, y0, x1, y1, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n):
            u = i / max(1, n - 1)
            self.px(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, c)

    def vgrad(self, y0, y1, cols, dither=True):
        """Banded gradient with ordered dithering between bands (classic pixel sky)."""
        bay = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
        n = len(cols) - 1
        for y in range(int(y0), int(y1)):
            u = (y - y0) / max(1, (y1 - y0 - 1)) * n
            i = min(int(u), n - 1)
            f = u - i
            for x in range(PW):
                c = cols[i + 1] if (dither and f > bay[y % 4, x % 4]) else cols[i]
                self.a[y, x] = rgb(c)

    def sprite(self, art, x, y, pal, flip=False, scale=1):
        rows = art.strip("\n").split("\n")
        for j, row in enumerate(rows):
            if flip:
                row = row[::-1]
            for i, ch in enumerate(row):
                if ch in pal:
                    if scale == 1:
                        self.px(x + i, y + j, pal[ch])
                    else:
                        self.rect(x + i * scale, y + j * scale, x + (i + 1) * scale, y + (j + 1) * scale, pal[ch])

    def text(self, x, y, s, c="#ffffff", size=16, anchor="la", shadow=None, scale=1):
        f = pfont(size)
        bb = f.getbbox(s)
        w, h = bb[2] - bb[0] + 2, bb[3] + 2
        im = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(im)
        d.fontmode = "1"
        d.text((-bb[0] + 1, 0), s, fill=255, font=f)
        m = np.asarray(im) > 127
        if scale > 1:
            m = m.repeat(scale, 0).repeat(scale, 1)
        hh, ww = m.shape
        if anchor[0] == "m":
            x -= ww // 2
        elif anchor[0] == "r":
            x -= ww
        if anchor[1] == "m":
            y -= hh // 2
        x, y = int(x), int(y)
        if shadow:
            self._mask(m, x + 1, y + 1, shadow)
        self._mask(m, x, y, c)

    def _mask(self, m, x, y, c):
        hh, ww = m.shape
        X0, Y0 = max(0, x), max(0, y)
        X1, Y1 = min(PW, x + ww), min(PH, y + hh)
        if X1 <= X0 or Y1 <= Y0:
            return
        sub = m[Y0 - y:Y1 - y, X0 - x:X1 - x]
        self.a[Y0:Y1, X0:X1][sub] = rgb(c)

    def box(self, x0, y0, x1, y1, fill="#10141f", border="#f4f4f4"):
        """RPG-style text box."""
        self.rect(x0, y0, x1, y1, border)
        self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, "#000000")
        self.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, fill)

    def out(self):
        s = 4
        big = self.a.repeat(s, 0).repeat(s, 1)              # 856x480
        big = big[:, 1:855]
        if W != 854:
            big = np.asarray(Image.fromarray(big).resize((W, H), Image.NEAREST))
        return big
