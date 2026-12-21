"""Local 2D motion and document inserts, in pixels. Pillow only.

Use one Pose per layer, then compose it with the camera. Never resample a
previous frame. Positive degrees turn clockwise. See references/history-scenes.md.
"""
from dataclasses import dataclass
from math import ceil, cos, floor, radians, sin, tau
from PIL import Image, ImageChops, ImageDraw, ImageFilter


def ease(t, start, end):
    """A cue in seconds with constant holds on both sides."""
    if end <= start:
        raise ValueError("end must follow start")
    x = min(1., max(0., (t - start) / (end - start)))
    return x*x*(3 - 2*x)


@dataclass(frozen=True)
class Pose:
    """Similarity transform from local to parent pixels. A @ B applies B first."""
    a: float = 1
    b: float = 0
    x: float = 0
    y: float = 0

    def __call__(self, x, y):
        return self.x + self.a*x - self.b*y, self.y + self.b*x + self.a*y

    def __matmul__(self, child):
        return Pose(self.a*child.a - self.b*child.b, self.b*child.a + self.a*child.b,
                    *self(child.x, child.y))

    def draw(self, frame, layer, opacity=1.):
        """Composite RGB/RGBA at subpixel precision. Only sample the visible rectangle."""
        if opacity <= 0:
            return
        if frame.mode not in ('RGB', 'RGBA'):
            raise ValueError('frame must be RGB or RGBA')
        det = self.a**2 + self.b**2
        if det <= 0:
            raise ValueError('singular pose')
        w, h = layer.size
        xx, yy = zip(self(0, 0), self(0, h), self(w, 0), self(w, h))
        l, t = max(0, floor(min(xx))), max(0, floor(min(yy)))
        r, d = min(frame.width, ceil(max(xx))), min(frame.height, ceil(max(yy)))
        if r <= l or d <= t:
            return
        # Inverse map relative to the clipped output. Pillow premultiplies RGBA
        # for bicubic sampling, so transparent pixels cannot leave a black halo.
        a, b = self.a/det, self.b/det
        dx, dy = l-self.x, t-self.y
        matrix = a, b, a*dx+b*dy, -b, a, a*dy-b*dx
        if layer.mode == 'RGB' and opacity >= 1 and self.b == 0 and self.a > 0:
            # Scans and clean plates need neither a full alpha channel nor a
            # premultiplication pass. Sample the exact visible part of the source.
            x1, y1 = max(0., dx*a), max(0., dy*a)
            x2, y2 = min(w, (r-self.x)*a), min(h, (d-self.y)*a)
            if x2 > x1 and y2 > y1:
                frame.paste(layer.resize((r-l,d-t), Image.Resampling.LANCZOS, (x1,y1,x2,y2)), (l,t))
            return
        src = layer if layer.mode == 'RGBA' else layer.convert('RGBA')
        tile = src.transform((r-l, d-t), Image.Transform.AFFINE, matrix, Image.Resampling.BICUBIC)
        if opacity < 1:
            tile.putalpha(tile.getchannel('A').point(lambda v: round(v*opacity)))
        if frame.mode == 'RGBA':
            frame.alpha_composite(tile, (l, t))
        else:
            frame.paste(tile, (l, t), tile)


def pin(pivot, at, degrees=0., scale=1.):
    """Map a local pivot to an exact point, independent of angle and scale."""
    if scale <= 0:
        raise ValueError('positive scale required')
    a, b = scale*cos(radians(degrees)), scale*sin(radians(degrees))
    u, v = pivot
    return Pose(a, b, at[0] - a*u + b*v, at[1] - b*u - a*v)


def sway(t, pivot, degrees=.65, period=4.7, phase=0.):
    """Rock about a seat, waist or feet. Phase in cycles. The pivot stays put."""
    if period <= 0:
        raise ValueError('positive period required')
    return pin(pivot, pivot, degrees*sin(tau*(t/period + phase)))


def lift(still, mask, clean, feather=0.):
    """Lift a registered detail, returning (backplate, RGBA patch, source origin).

    mask is a polygon in source pixels or an L image (white moves). clean is a
    same-size image of what the moving subject reveals. No automatic inpainting.
    """
    if clean.size != still.size or feather < 0:
        raise ValueError("clean plate must match still and feather must be nonnegative")
    if not isinstance(mask, Image.Image):
        points = list(mask)
        if len(points) < 3 or any(not (0 <= x <= still.width and 0 <= y <= still.height)
                                  for x, y in points):
            raise ValueError("polygon needs at least three points inside the image")
        mask = Image.new('L', still.size)
        ImageDraw.Draw(mask).polygon(points, fill=255)
    if mask.mode != 'L' or mask.size != still.size or mask.getbbox() is None:
        raise ValueError("supply a nonempty, registered grayscale mask")
    # Fully replace old ink even under the soft edge of the moving cutout.
    hole = mask.point(lambda v: 255 if v else 0)
    back = Image.composite(clean.convert(still.mode), still, hole)
    if feather:
        mask = mask.filter(ImageFilter.GaussianBlur(feather))
    box = mask.getbbox()
    detail = still.crop(box).convert('RGBA')
    detail.putalpha(ImageChops.multiply(detail.getchannel('A'), mask.crop(box)))
    return back, detail, box[:2]


def _box(rect, size=None):
    x0, y0, x1, y1 = rect
    if x0 >= x1 or y0 >= y1 or (size and (x0 < 0 or y0 < 0 or x1 > size[0] or y1 > size[1])):
        raise ValueError(f'invalid rectangle {rect} for {size}')
    return x1-x0, y1-y0


def fit(rect, dest, cover=False):
    """Preserve aspect. Contain by default, cover only for art with bleed."""
    w, h = _box(rect)
    W, H = _box(dest)
    scale = (max if cover else min)(W/w, H/h)
    return pin((rect[0]+w/2, rect[1]+h/2), (dest[0]+W/2, dest[1]+H/2), scale=scale)


def evidence(frame, original, window, detail, travel, mark=None, amount=0.,
             colour=(249, 190, 38), strength=.47):
    """Full source → detail → stable emphasis, clipped to a fixed viewport.

    window is in frame pixels. detail and optional mark are in source pixels.
    travel and amount run 0..1. A multiply wash keeps printed black ink black.
    The input image is never modified. Returns a source-to-frame Pose.
    """
    _box(window, frame.size)
    _box(detail, original.size)
    if mark:
        _box(mark, original.size)
        if any(mark[i] < detail[i] or mark[i+2] > detail[i+2] for i in range(2)):
            raise ValueError('mark must lie inside detail')
    if not all(0 <= x <= 1 for x in (travel, amount, strength)):
        raise ValueError('travel, amount and strength must be between 0 and 1')
    x, y, r, b = map(int, window)
    width, height = r-x, b-y
    if min(width, height) < 1:
        raise ValueError('empty window')
    # Interpolate the source regions. Each remains fully inside the viewport.
    region = tuple(v+(d-v)*travel for v, d in zip((0, 0, *original.size), detail))
    camera = fit(region, (0, 0, width, height))
    tile = frame.crop((x, y, r, b))
    camera.draw(tile, original)
    if mark and amount:
        l, t, right, bot = mark
        box = tuple(round(v) for v in (*camera(l, t), *camera(l+(right-l)*amount, bot)))
        ink = tile.crop(box)
        wash = Image.new(ink.mode, ink.size, colour)
        tile.paste(Image.blend(ink, ImageChops.multiply(ink, wash), strength), box[:2])
    frame.paste(tile, (x, y))
    return Pose(x=x, y=y) @ camera
