"""Drawing in a fixed design space, supersampled 2x, any output size.

Vertical Shorts are the default: a 480x854 design space (NK_PORTRAIT=0 gives 854x480 for longer 16:9 cuts).
Output is full HD by default (1080x1920, or 1920x1080 for 16:9). Set NK_W=480 for a quick small draft;
all geometry scales with it.

Every Canvas.text call on a full-frame canvas is logged for QA (string, box, contrast) and gets an automatic
backing pill when the text would be hard to read on what is under it (see text()).
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PORTRAIT = os.environ.get("NK_PORTRAIT", "1") != "0"   # vertical Shorts by default: 480x854 design space
DW, DH = (480, 854) if PORTRAIT else (854, 480)
W = int(os.environ.get("NK_W") or (1080 if PORTRAIT else 1920))   # output width; NK_W=480 for drafts
# 854 and 480 are rounded design units. Use exact delivery heights at Full HD.
H = {(True, 1080): 1920, (False, 1920): 1080}.get((PORTRAIT, W), int(round(W * DH / DW)) // 2 * 2)
FPS = int(os.environ.get("NK_FPS", 30))
SS = 2                                 # supersampling
K = W * SS / DW                        # design unit -> pixel on the big canvas

FONTDIR = os.environ.get("NK_FONTS", "/usr/share/fonts/opentype/inter/")
FONTS = {
    "inter": "Inter-Regular.otf", "inter-m": "Inter-Medium.otf", "inter-sb": "Inter-SemiBold.otf",
    "inter-b": "Inter-Bold.otf", "inter-k": "Inter-Black.otf", "inter-l": "Inter-Light.otf",
    "inter-i": "Inter-Italic.otf", "disp-b": "InterDisplay-Bold.otf", "disp-k": "InterDisplay-Black.otf",
    "disp-l": "InterDisplay-Light.otf",
}
EXTRA = {
    "serif": "Caladea-Regular.ttf",          # bundled in nk/fonts
    "serif-b": "Caladea-Bold.ttf",
    "serif-i": "Caladea-Italic.ttf",
    "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "ipa": "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "ipa-b": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "pixel": "/usr/share/fonts/opentype/unifont/unifont.otf",
    "jp": "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf",
    "type": os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "c0419bt_.pfb"),
    "type-b": os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "c0583bt_.pfb"),
}
_fc = {}

# Mobile-safe zone for Shorts (design units). YouTube/TikTok cover the top strip, the bottom caption/title area
# and a column of buttons on the right; keep words and the thing being tested inside SAFE and out of BUTTONS.
if PORTRAIT:
    SAFE = (24, 64, DW - 24, DH - 170)
    BUTTONS = (DW - 76, DH * 0.45, DW, DH)
else:
    SAFE = (40, 28, DW - 40, DH - 40)
    BUTTONS = (DW, DH, DW, DH)

TEXTLOG = None        # set to a list by the renderer on sampled frames; Canvas.text appends to it
AUTO_PILL = os.environ.get("NK_AUTOPILL", "1") != "0"


def font(name, size):
    px = max(4, int(round(size * K)))
    key = (name, px)
    if key not in _fc:
        path = EXTRA.get(name) or os.path.join(FONTDIR, FONTS[name])
        local = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", os.path.basename(path))
        if os.path.exists(local):             # bundled copy (works on any PC)
            path = local
        _fc[key] = ImageFont.truetype(path, px)
    return _fc[key]


# ------------------------------------------------------------ timing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lin(t, a, b):
    return clamp((t - a) / (b - a)) if b != a else float(t >= a)


def ss(t, a, b):
    x = lin(t, a, b)
    return x * x * (3 - 2 * x)


def eout(t, a, b, p=3):
    return 1 - (1 - lin(t, a, b)) ** p


def ein(t, a, b, p=3):
    return lin(t, a, b) ** p


def back(t, a, b, s=1.7):
    x = lin(t, a, b) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def spring(t, a, d=0.6, f=3.0, z=5.0):
    """0->1 with a little overshoot."""
    x = max(0.0, t - a) / d
    return 1 - math.exp(-z * x) * math.cos(f * math.pi * x) if t > a else 0.0


def win(t, a, b, d=0.35):
    """Visibility: fade in at a, out at b."""
    return ss(t, a, a + d) * (1 - ss(t, b - d, b))


def mixv(a, b, x):
    return a + (b - a) * x


def hexc(h, a=255):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(a))


def col(c, a=1.0):
    """Colour from '#rrggbb' or tuple with alpha multiplier."""
    if isinstance(c, str):
        c = hexc(c)
    if len(c) == 3:
        c = (*c, 255)
    return (int(c[0]), int(c[1]), int(c[2]), int(round(c[3] * clamp(a))))


def lerpc(c1, c2, x):
    a, b = col(c1), col(c2)
    return tuple(int(round(mixv(a[i], b[i], x))) for i in range(4))


# ------------------------------------------------------------ legibility
def _lin(c):
    c = c / 255.0 if c > 1 else c
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _lum(c):
    """WCAG relative luminance of an (r,g,b[,a]) 0-255 colour."""
    return 0.2126 * _lin(c[0]) + 0.7152 * _lin(c[1]) + 0.0722 * _lin(c[2])


def _lum_arr(a):
    a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def _pill_need(con, busy):
    """0..1, continuous so the backing fades in rather than flickering."""
    need = clamp((4.5 - con) / 2.5) + clamp((busy - 0.10) / 0.12)
    return clamp(need)


def contrast(c1, c2):
    l1, l2 = _lum(col(c1)), _lum(col(c2))
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


# ------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, bg="#000000", size=None):
        self.w, self.h = size or (W * SS, H * SS)
        c = col(bg)
        # Opaque canvases are RGB so translucent drawing blends (Pillow only blends RGBA ink on RGB images).
        self.im = Image.new("RGB", (self.w, self.h), c[:3]) if c[3] == 255 else Image.new("RGBA", (self.w, self.h), c)
        self.d = ImageDraw.Draw(self.im, "RGBA")

    def comp(self, img, pos=(0, 0)):
        """Alpha-composite an RGBA image at pixel position."""
        if img.mode == "RGB":
            self.im.paste(img if self.im.mode == "RGB" else img.convert("RGBA"), pos)
        elif self.im.mode == "RGB":
            self.im.paste(img, pos, img)
        else:
            self.im.alpha_composite(img, pos)

    # coordinates are design units
    @staticmethod
    def p(x):
        return x * K

    def pts(self, pts):
        return [(x * K, y * K) for x, y in pts]

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=1, a=1.0, r=0):
        if a <= 0:
            return
        box = [x0 * K, y0 * K, x1 * K, y1 * K]
        f = col(fill, a) if fill is not None else None
        o = col(outline, a) if outline is not None else None
        if r:
            self.d.rounded_rectangle(box, radius=r * K, fill=f, outline=o, width=int(round(width * K)) if o else 0)
        else:
            self.d.rectangle(box, fill=f, outline=o, width=int(round(width * K)) if o else 0)

    def circle(self, x, y, r, fill=None, outline=None, width=1, a=1.0):
        if a <= 0 or r <= 0:
            return
        self.d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K],
                       fill=col(fill, a) if fill is not None else None,
                       outline=col(outline, a) if outline is not None else None,
                       width=max(1, int(round(width * K))) if outline is not None else 0)

    def ellipse(self, x, y, rx, ry, fill=None, outline=None, width=1, a=1.0):
        if a <= 0:
            return
        self.d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K],
                       fill=col(fill, a) if fill is not None else None,
                       outline=col(outline, a) if outline is not None else None,
                       width=max(1, int(round(width * K))) if outline is not None else 0)

    def poly(self, pts, fill=None, outline=None, width=1, a=1.0):
        if a <= 0 or len(pts) < 3:
            return
        self.d.polygon(self.pts(pts), fill=col(fill, a) if fill is not None else None,
                       outline=col(outline, a) if outline is not None else None,
                       width=max(1, int(round(width * K))) if outline is not None else 0)

    def line(self, pts, fill, width=2, a=1.0, round_caps=True):
        if a <= 0 or len(pts) < 2:
            return
        w = max(1, int(round(width * K)))
        P = self.pts(pts)
        self.d.line(P, fill=col(fill, a), width=w, joint="curve")
        if round_caps and w > 2:
            for (x, y) in (P[0], P[-1]):
                self.d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=col(fill, a))

    def arc(self, x, y, r, a0, a1, fill, width=2, a=1.0):
        if a <= 0 or a1 <= a0:
            return
        self.d.arc([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], a0, a1, fill=col(fill, a),
                   width=max(1, int(round(width * K))))

    def text(self, x, y, s, size=24, fnt="inter-b", fill="#ffffff", a=1.0, anchor="mm", spacing=0.25,
             align="center", stroke=0, stroke_fill="#000000", pill=None, qa=True):
        """Draw text. pill=None decides by itself: when the text would read badly on what is under it
        (contrast below 4.5:1 or a busy texture), a soft rounded backing is drawn first, its strength rising
        smoothly with need so it never pops on and off between frames. pill=True forces it, False turns it off.
        qa=False keeps decorative glyphs (texture letters, dial numerals drawn as art) out of the QA text checks."""
        if a <= 0 or not s:
            return
        f = font(fnt, size)
        kw = dict(font=f, fill=col(fill, a), anchor=anchor)
        if stroke:
            kw.update(stroke_width=int(round(stroke * K)), stroke_fill=col(stroke_fill, a))
        multi = "\n" in s
        ex = dict(spacing=int(size * K * spacing), align=align) if multi else {}
        fn = self.d.multiline_textbbox if multi else self.d.textbbox
        bb = fn((x * K, y * K), s, font=f, anchor=anchor, stroke_width=kw.get("stroke_width", 0), **ex)
        full = (self.w, self.h) == (W * SS, H * SS)
        need, con, busy = 0.0, None, None
        if full and self.im.mode == "RGB" and (pill is not False) and (AUTO_PILL or pill):
            con, busy = self._legibility(bb, col(fill), stroke)
            need = 1.0 if pill else _pill_need(con, busy)
            if need > 0.02:
                pad = size * K * 0.32
                pc = (8, 10, 14) if _lum(col(fill)) > 0.18 else (246, 244, 238)
                self.d.rounded_rectangle([bb[0] - pad * 1.3, bb[1] - pad, bb[2] + pad * 1.3, bb[3] + pad],
                                         radius=pad * 1.6, fill=pc + (int(255 * 0.68 * need * a),))
        if full and TEXTLOG is not None and qa:
            TEXTLOG.append({"s": s, "box": [round(v / K, 1) for v in bb], "size": size,
                            "fill": "#%02x%02x%02x" % col(fill)[:3], "a": round(a, 2),
                            "contrast": None if con is None else round(con, 2),
                            "busy": None if busy is None else round(busy, 3), "pill": round(need, 2)})
        if a < 0.999:
            # Pillow ignores ink alpha for text, so draw a mask and blend it ourselves.
            x0, y0 = int(math.floor(bb[0])) - 2, int(math.floor(bb[1])) - 2
            w, h = int(math.ceil(bb[2])) - x0 + 4, int(math.ceil(bb[3])) - y0 + 4
            if w <= 0 or h <= 0:
                return
            lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            dd = ImageDraw.Draw(lay)
            kw2 = dict(kw)
            kw2["fill"] = col(fill)
            if stroke:
                kw2["stroke_fill"] = col(stroke_fill)
            pos = (x * K - x0, y * K - y0)
            (dd.multiline_text(pos, s, **ex, **kw2) if multi else dd.text(pos, s, **kw2))
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
            self.comp(lay, (x0, y0))
            return
        if multi:
            self.d.multiline_text((x * K, y * K), s, **ex, **kw)
        else:
            self.d.text((x * K, y * K), s, **kw)

    def _legibility(self, bb, fc, stroke):
        """Contrast ratio of the text colour against the median of what is under it, and how busy that is."""
        x0, y0 = max(0, int(bb[0])), max(0, int(bb[1]))
        x1, y1 = min(self.w, int(bb[2]) + 1), min(self.h, int(bb[3]) + 1)
        if x1 - x0 < 2 or y1 - y0 < 2:
            return 21.0, 0.0
        crop = self.im.crop((x0, y0, x1, y1)).reduce(max(1, min(4, (x1 - x0) // 16, (y1 - y0) // 4) or 1))
        a = np.asarray(crop, np.float32) / 255.0
        L = _lum_arr(a)
        bg = float(np.median(L))
        tl = _lum(fc)
        hi, lo = max(tl, bg), min(tl, bg)
        con = (hi + 0.05) / (lo + 0.05)
        if stroke:
            con = max(con, 4.5)            # an outline carries the text on any background
        busy = float(np.std(L))
        return con, busy

    def tsize(self, s, size, fnt="inter-b"):
        b = font(fnt, size).getbbox(s)
        return (b[2] - b[0]) / K, (b[3] - b[1]) / K

    def paste(self, img, x, y, a=1.0, scale=1.0, rot=0.0, anchor="mm"):
        """Paste an RGBA image (pixels at canvas scale) centred at design (x,y)."""
        if a <= 0:
            return
        im = img
        if scale != 1.0:
            nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
            im = im.resize((nw, nh), Image.BICUBIC)
        if rot:
            im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        if a < 1:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
        cx, cy = x * K, y * K
        if anchor == "mm":
            ox, oy = cx - im.width / 2, cy - im.height / 2
        elif anchor == "lt":
            ox, oy = cx, cy
        elif anchor == "mb":
            ox, oy = cx - im.width / 2, cy - im.height
        else:
            ox, oy = cx, cy
        self.comp(im, (int(round(ox)), int(round(oy))))

    def layer(self):
        return Canvas(bg=(0, 0, 0, 0), size=(self.w, self.h))

    def over(self, other, a=1.0):
        im = other.im
        if a < 1:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
        self.comp(im)

    def blur(self, r):
        self.im = self.im.filter(ImageFilter.GaussianBlur(r * K))
        self.d = ImageDraw.Draw(self.im, "RGBA")

    def out(self):
        """Down-sample to output size and return uint8 RGB array."""
        im = self.im.reduce(SS) if SS > 1 else self.im
        return np.asarray(im.convert("RGB"))


def sprite(w, h):
    """Blank RGBA sprite canvas sized in design units."""
    return Canvas(bg=(0, 0, 0, 0), size=(int(w * K), int(h * K)))


# ------------------------------------------------------------ finishing
_fin = {}


def grain(f, k, amt=0.025, seed=7):
    if ("g", amt) not in _fin:
        rng = np.random.default_rng(seed)
        _fin[("g", amt)] = [(rng.normal(0, 255 * amt, (f.shape[0], f.shape[1], 1))).astype(np.float32) for _ in range(5)]
    g = _fin[("g", amt)][k % 5]
    return np.clip(f.astype(np.float32) + g, 0, 255).astype(np.uint8)


def vignette(f, amt=0.3):
    key = ("v", f.shape, amt)
    if key not in _fin:
        h, w = f.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
        _fin[key] = (1 - amt * np.clip(r - 0.4, 0, 1) ** 1.5)[..., None]
    return (f.astype(np.float32) * _fin[key]).astype(np.uint8)


def noise2d(w, h, cell, seed=0, octaves=3):
    """Smooth value noise, float32 0..1, size in pixels."""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for _ in range(octaves):
        gw, gh = max(2, int(w / cell) + 2), max(2, int(h / cell) + 2)
        g = Image.fromarray((rng.random((gh, gw)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += amp * np.asarray(g, np.float32) / 255
        tot += amp
        amp *= 0.5
        cell /= 2
    return out / tot
