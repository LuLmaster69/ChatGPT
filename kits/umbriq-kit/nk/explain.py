"""Building blocks for narrated explainers: maps that move, numbers that compare, sources on screen.

Each function draws one thing onto an nk Canvas for one frame, and takes a progress value u (0..1) so
the film decides the timing. They are parts, not a look: change colours, fonts and line weights per film.
See references/visual-portfolio.md for when each one helps and when it doesn't.

Maps            land(), project_rings(), view(), draw_land(), advance(), front(), counter(), place()
Numbers         compare_bars(), delta_table(), tally()
Sources         photo(), callout(), quote(), highlight(), credit(), stamp_date()
Structure       timeline(), zoom_frame(), chapter_card()
"""
import json, math, os
import numpy as np
from PIL import Image, ImageOps, ImageEnhance, ImageDraw

from .core import Canvas, K, W, H, SS, col, ss, eout, clamp, lerpc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAND = os.path.join(ROOT, "assets", "geo", "ne_110m_land.geojson")   # Natural Earth, public domain


# ================================================================== maps
def land(path=LAND):
    """Outer rings of every land polygon as [lon, lat] arrays."""
    d = json.load(open(path))
    out = []
    for f in d["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        out += [np.array(p[0], float) for p in polys]
    return out


def view(lon0, lat0, lon1, lat1, box=(24, 120, 456, 690)):
    """A plain equirectangular window onto [lon0..lon1] x [lat0..lat1], fitted into box (design units).
    Returns f(lon, lat) -> (x, y). Good to about 30 degrees across; for whole continents project with geo.py."""
    bx0, by0, bx1, by1 = box
    kx = (bx1 - bx0) / (lon1 - lon0)
    ky = kx * 1.0 / max(0.2, math.cos(math.radians((lat0 + lat1) / 2)))
    cy = (by0 + by1) / 2
    mid = (lat0 + lat1) / 2

    def f(lon, lat):
        return bx0 + (lon - lon0) * kx, cy - (lat - mid) * ky
    f.k = kx
    return f


def lerp_view(v0, v1, u):
    """Ease between two views (a camera move on a map: theatre -> sector). u 0..1."""
    def f(lon, lat):
        a, b = v0(lon, lat), v1(lon, lat)
        return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
    return f


def project_rings(rings, f):
    return [[f(lo, la) for lo, la in r] for r in rings]


def draw_land(c, rings_xy, fill="#d9d2c0", sea=None, outline="#8a8170", width=1.2, a=1.0):
    if sea is not None:
        c.rect(0, 0, W * SS / K, H * SS / K, fill=sea, a=a)  # whole frame
    for r in rings_xy:
        if len(r) > 2:
            c.poly(r, fill=fill, a=a)
            c.line(r + [r[0]], fill=outline, width=width, a=a, round_caps=False)


def _path_upto(pts, u):
    """The first fraction u of a polyline (by length), plus the heading at its tip."""
    P = np.asarray(pts, float)
    seg = np.hypot(*(P[1:] - P[:-1]).T)
    L = seg.sum()
    if L <= 0 or u <= 0:
        return [tuple(P[0])], 0.0
    d = clamp(u) * L
    out = [tuple(P[0])]
    for i, s_ in enumerate(seg):
        if d <= s_:
            q = P[i] + (P[i + 1] - P[i]) * (d / max(s_, 1e-9))
            out.append(tuple(q))
            return out, math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0])
        d -= s_
        out.append(tuple(P[i + 1]))
    return out, math.atan2(P[-1][1] - P[-2][1], P[-1][0] - P[-2][0])


def smooth(pts, n=60):
    """Catmull-Rom through a few hand-placed points, so an arrow bends like a movement, not a ruler."""
    P = np.asarray(pts, float)
    if len(P) < 3:
        return [tuple(p) for p in P]
    P = np.vstack([P[0], P, P[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, max(2, n // (len(P) - 3)), endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                                     + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)))
    out.append(tuple(P[-2]))
    return out


def advance(c, pts, u, fill="#b8322a", width=14, head=1.0, a=1.0, outline="#ffffff", taper=True):
    """A movement arrow that grows along pts as u goes 0 -> 1. Wide and tapering at the tail, like a
    hand-drawn operations map. pts in design units (use smooth() for curves)."""
    if u <= 0 or a <= 0:
        return
    path, ang = _path_upto(pts, u)
    if len(path) < 2:
        return
    n = len(path)
    widths = [width * (0.45 + 0.55 * i / max(1, n - 1)) if taper else width for i in range(n)]
    left, right = [], []
    for i, (x, y) in enumerate(path):
        j0, j1 = max(0, i - 1), min(n - 1, i + 1)
        dx, dy = path[j1][0] - path[j0][0], path[j1][1] - path[j0][1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        left.append((x + nx * widths[i] / 2, y + ny * widths[i] / 2))
        right.append((x - nx * widths[i] / 2, y - ny * widths[i] / 2))
    hx, hy = path[-1]
    hl, hw = width * 1.5 * head, width * 1.25 * head
    ca, sa = math.cos(ang), math.sin(ang)
    tip = (hx + ca * hl, hy + sa * hl)
    wing = [(hx - sa * hw, hy + ca * hw), tip, (hx + sa * hw, hy - ca * hw)]
    body = left + right[::-1]
    if outline:
        c.line(body + [body[0]], fill=outline, width=3, a=a * 0.9, round_caps=False)
        c.poly(wing, outline=outline, width=3, a=a * 0.9)
    c.poly(body, fill=fill, a=a)
    c.poly(wing, fill=fill, a=a)


def front(c, line_a, line_b, u, fill="#b8322a", width=3.5, teeth=True, side=1, a=1.0, step=18):
    """A front line that moves from line_a to line_b (same number of points) as u goes 0 -> 1.
    teeth=True adds small triangles on one side (side=+1/-1) to show who faces where."""
    A, B = np.asarray(line_a, float), np.asarray(line_b, float)
    P = A + (B - A) * clamp(u)
    pts = [tuple(p) for p in P]
    c.line(pts, fill=fill, width=width, a=a)
    if not teeth:
        return
    seg = np.hypot(*(P[1:] - P[:-1]).T)
    d = step / 2
    acc = 0.0
    for i, s_ in enumerate(seg):
        while acc + s_ >= d:
            f = (d - acc) / max(s_, 1e-9)
            x, y = P[i] + (P[i + 1] - P[i]) * f
            dx, dy = (P[i + 1] - P[i]) / max(s_, 1e-9)
            nx, ny = -dy * side, dx * side
            c.poly([(x - dx * 5, y - dy * 5), (x + dx * 5, y + dy * 5), (x + nx * 7, y + ny * 7)], fill=fill, a=a)
            d += step
        acc += s_


def counter(c, x, y, kind="infantry", label=None, size=1.0, frame="#1d2a44", fill="#9fb7d9", a=1.0, side="friend",
            echelon=None):
    """A unit marker in the plain public map-symbol style: a frame with an icon inside.
    kind: infantry (crossed lines), armour (oval), artillery (dot), recon (one diagonal), hq (flag stub),
    supply, air, naval, generic. side='enemy' draws a diamond frame (the usual convention).
    echelon: text drawn above the frame, e.g. 'XX' for a division, 'III' for a regiment."""
    if a <= 0:
        return
    w, h = 34 * size, 22 * size
    if side == "enemy":
        r = 18 * size
        c.poly([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=fill, outline=frame, width=2.2 * size, a=a)
        w, h = r * 1.1, r * 0.8
    else:
        c.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill=fill, outline=frame, width=2.2 * size, a=a)
    x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    lw = 1.8 * size
    if kind == "infantry":
        c.line([(x0, y0), (x1, y1)], fill=frame, width=lw, a=a, round_caps=False)
        c.line([(x0, y1), (x1, y0)], fill=frame, width=lw, a=a, round_caps=False)
    elif kind == "armour":
        c.ellipse(x, y, w * 0.32, h * 0.26, outline=frame, width=lw, a=a)
    elif kind == "artillery":
        c.circle(x, y, 3.2 * size, fill=frame, a=a)
    elif kind == "recon":
        c.line([(x0, y1), (x1, y0)], fill=frame, width=lw, a=a, round_caps=False)
    elif kind == "mech":
        c.line([(x0, y0), (x1, y1)], fill=frame, width=lw, a=a, round_caps=False)
        c.line([(x0, y1), (x1, y0)], fill=frame, width=lw, a=a, round_caps=False)
        c.ellipse(x, y, w * 0.32, h * 0.26, outline=frame, width=lw, a=a)
    elif kind == "supply":
        c.line([(x0, y + h * 0.2), (x1, y + h * 0.2)], fill=frame, width=lw, a=a, round_caps=False)
    elif kind == "hq":
        c.line([(x0, y1), (x0, y1 + 14 * size)], fill=frame, width=lw, a=a, round_caps=False)
    if echelon:
        c.text(x, y0 - 7 * size, echelon, int(10 * size), "inter-b", frame, a=a, qa=False)
    if label:
        c.text(x, y1 + 11 * size, label, int(12 * size), "inter-sb", frame, a=a)


def place(c, x, y, name, dot="#1a1a1a", size=13, a=1.0, anchor="lm", dx=8, capital=False):
    """A labelled place on a map. Labels go to the right by default; pass anchor='rm', dx=-8 near the right edge."""
    if capital:
        c.rect(x - 4, y - 4, x + 4, y + 4, fill="#ffffff", outline=dot, width=2, a=a)
    else:
        c.circle(x, y, 3.6, fill=dot, a=a)
    c.text(x + dx, y, name, size, "inter-sb", dot, a=a, anchor=anchor)


# ================================================================== numbers
def compare_bars(c, rows, u, x=40, y=200, w=400, row_h=56, before="#5f6b78", after="#b03a24", ink="#1a1a1a",
                 labels=("before", "after"), a=1.0, shared=False):
    """Paired bars for 'then vs now' (one row per thing: (name, before, after)). Bars grow with u and the
    percentage change appears once they have landed. Each row has its own scale by default, because the
    point is the change within a row (men in thousands next to guns in dozens); shared=True puts every row
    on one scale when the rows are the same kind of thing."""
    if a <= 0:
        return
    top_all = max(max(b, f) for _, b, f in rows) or 1
    bw = w * 0.62
    c.text(x, y - 26, labels[0], 13, "inter-sb", before, a=a * ss(u, 0, 0.2), anchor="lm")
    c.text(x + c.tsize(labels[0], 13, "inter-sb")[0] + 18, y - 26, labels[1], 13, "inter-sb", after,
           a=a * ss(u, 0, 0.2), anchor="lm")
    for i, (name, b, f) in enumerate(rows):
        yy = y + i * row_h
        top = top_all if shared else (max(b, f) or 1)
        g = eout(u, 0.05 + i * 0.08, 0.55 + i * 0.08)
        c.text(x, yy, name, 15, "inter-sb", ink, a=a, anchor="lm")
        c.rect(x, yy + 12, x + bw * b / top * g, yy + 22, fill=before, a=a)
        c.rect(x, yy + 26, x + bw * f / top * g, yy + 36, fill=after, a=a)
        if b:
            pct = (f - b) / b * 100
            s_ = ("+" if pct >= 0 else "−") + f"{abs(pct):.0f}%"
            k = ss(u, 0.6 + i * 0.08, 0.8 + i * 0.08)
            c.text(x + w, yy + 24, s_, 22, "disp-b", after if pct >= 0 else before, a=a * k, anchor="rm")


def delta_table(c, rows, u, x=40, y=200, w=400, row_h=40, ink="#1a1a1a", up="#2f7d4a", down="#b8322a", a=1.0,
                head=("", "before", "after", "change")):
    """A small table that fills row by row: (name, before, after). Numbers are printed exactly as given,
    so write them as the source does."""
    cols = [x, x + w * 0.46, x + w * 0.68, x + w]
    for j, hname in enumerate(head):
        c.text(cols[j], y, hname, 12, "inter-sb", ink, a=a * 0.7 * ss(u, 0, 0.15), anchor="lm" if j == 0 else "rm")
    for i, (name, b, f) in enumerate(rows):
        k = ss(u, 0.1 + i * 0.1, 0.25 + i * 0.1)
        yy = y + (i + 1) * row_h
        c.line([(x, yy - row_h / 2), (x + w, yy - row_h / 2)], fill=ink, width=0.8, a=a * 0.25 * k)
        c.text(cols[0], yy, name, 15, "inter-sb", ink, a=a * k, anchor="lm")
        c.text(cols[1], yy, f"{b:,}", 15, "inter", ink, a=a * k, anchor="rm")
        c.text(cols[2], yy, f"{f:,}", 15, "inter-b", ink, a=a * k, anchor="rm")
        if b:
            pct = (f - b) / b * 100
            c.text(cols[3], yy, ("+" if pct >= 0 else "−") + f"{abs(pct):.0f}%", 15, "inter-b",
                   up if pct >= 0 else down, a=a * k, anchor="rm")


def tally(c, n, u, x=40, y=300, cols=10, cell=40, icon=None, fill="#1a1a1a", lost=0, lost_fill="#b8322a", a=1.0):
    """n small icons laid out in a grid, appearing with u; the last `lost` of them turn lost_fill and drop.
    One icon per thing when n is small enough to count (under ~200) makes a number felt, not read.
    icon(c, x, y, colour, alpha) draws one; default is a dot."""
    shown = int(round(n * clamp(u)))
    for i in range(shown):
        cx, cy = x + (i % cols) * cell + cell / 2, y + (i // cols) * cell + cell / 2
        is_lost = i >= n - lost
        colr = lost_fill if is_lost else fill
        (icon or (lambda c_, x_, y_, f_, a_: c_.circle(x_, y_, cell * 0.28, fill=f_, a=a_)))(c, cx, cy, colr, a)


# ================================================================== sources
def treat(img, mode="mono", contrast=1.1, grain=0.0, seed=0):
    """Prepare a source image once (in setup): 'mono' greyscale, 'sepia', 'duotone' or 'none'.
    The same treatment for every photo in a film is what makes mixed archives look like one story."""
    im = img.convert("RGB")
    if mode in ("mono", "sepia", "duotone"):
        g = ImageOps.grayscale(im)
        g = ImageEnhance.Contrast(g).enhance(contrast)
        if mode == "mono":
            im = g.convert("RGB")
        elif mode == "sepia":
            im = ImageOps.colorize(g, (38, 28, 20), (240, 226, 196))
        else:
            im = ImageOps.colorize(g, (16, 28, 48), (236, 222, 190))
    if grain:
        a = np.asarray(im, np.float32)
        rng = np.random.default_rng(seed)
        a += rng.normal(0, 255 * grain, a.shape[:2])[:, :, None]
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return im


def photo(c, img, u, box=(24, 150, 456, 600), z0=1.0, z1=1.12, f0=(0.5, 0.5), f1=(0.5, 0.5), a=1.0,
          border="#f3eee2", border_w=6, shadow=True):
    """A still that slowly pushes in and drifts (the documentary move on a photograph).
    img: a PIL image prepared in setup (treat()). z0/z1: zoom at u=0 and u=1 (1.0 = fills the box).
    f0/f1: the point of interest as fractions of the image, so the move travels to what the narration names.
    Keep zoom under ~1.35 unless the source photo is much larger than the frame, or it goes soft."""
    if a <= 0:
        return
    bx0, by0, bx1, by1 = box
    pw, ph = int((bx1 - bx0) * K), int((by1 - by0) * K)
    e = ss(u, 0, 1)
    z = z0 + (z1 - z0) * e
    fx, fy = f0[0] + (f1[0] - f0[0]) * e, f0[1] + (f1[1] - f0[1]) * e
    iw, ih = img.size
    base = max(pw / iw, ph / ih)
    sc = base * z
    cw, ch = pw / sc, ph / sc
    cx = clamp(fx * iw, cw / 2, iw - cw / 2)
    cy = clamp(fy * ih, ch / 2, ih - ch / 2)
    crop = img.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((pw, ph), Image.LANCZOS)
    if shadow:
        c.rect(bx0 + 4, by0 + 6, bx1 + 4, by1 + 6, fill=(0, 0, 0), a=0.25 * a)
    if border_w:
        c.rect(bx0 - border_w, by0 - border_w, bx1 + border_w, by1 + border_w, fill=border, a=a)
    lay = crop.convert("RGBA")
    if a < 1:
        lay.putalpha(int(255 * a))
    c.comp(lay, (int(bx0 * K), int(by0 * K)))


def callout(c, x, y, tx, ty, text, u, ink="#ffffff", ring=True, size=15, a=1.0, r=16):
    """Point at something: a ring round it, a leader line that draws itself, then the label.
    (x, y) is the thing, (tx, ty) where the label sits. Keep labels to a few words."""
    if u <= 0 or a <= 0:
        return
    k1, k2 = ss(u, 0, 0.35), ss(u, 0.3, 0.7)
    if ring:
        c.arc(x, y, r, -90, -90 + 360 * k1, fill=ink, width=2.6, a=a)
    sx, sy = x + (tx - x) * (r / max(1, math.hypot(tx - x, ty - y))), y + (ty - y) * (r / max(1, math.hypot(tx - x, ty - y)))
    ex, ey = sx + (tx - sx) * k2, sy + (ty - sy) * k2
    if k2 > 0:
        c.line([(sx, sy), (ex, ey)], fill=ink, width=2, a=a)
    c.text(tx, ty, text, size, "inter-b", ink, a=a * ss(u, 0.6, 1.0), anchor="lm" if tx >= x else "rm", pill=True)


def quote(c, text, cite, u, x=40, y=230, w=400, size=24, ink="#1a1a1a", accent="#b8322a", paper="#f3eee2", a=1.0,
          words_per_sec=None, t=None, t0=None):
    """A quoted line from a source, with who said it and where. The words appear in order, by u, or by the
    clock when t/t0/words_per_sec are given (so it keeps pace with the narrator reading it).
    Quote exactly; mark your own cuts with … and additions with [square brackets]."""
    if a <= 0:
        return
    words = text.split()
    if t is not None and words_per_sec:
        n = int(clamp((t - t0) * words_per_sec / len(words)) * len(words) + 0.999)
    else:
        n = int(len(words) * clamp(u) + 0.999)
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if c.tsize(trial, size, "inter-m")[0] > w - 30 and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = trial
    lines.append(cur)
    lh = size * 1.35
    h = lh * len(lines) + 70
    c.rect(x, y, x + w, y + h, fill=paper, a=a * ss(u, 0, 0.15), r=6)
    c.rect(x, y, x + 6, y + h, fill=accent, a=a * ss(u, 0, 0.15))
    c.text(x + 22, y + 26, "\u201c", 54, "disp-b", accent, a=a * ss(u, 0, 0.2), anchor="lm", qa=False)
    shown = 0
    for i, ln in enumerate(lines):
        ws = ln.split()
        take = max(0, min(len(ws), n - shown))
        shown += len(ws)
        if take:
            c.text(x + 22, y + 48 + i * lh, " ".join(ws[:take]), size, "inter-m", ink, a=a, anchor="lm")
    c.text(x + w - 16, y + h - 18, "— " + cite, 13, "inter-i", ink, a=a * ss(u, 0.75, 1.0), anchor="rm")


def highlight(c, box, u, fill="#ffd84a", a=0.55):
    """A marker stroke that sweeps left to right over a line of a document or a caption on a photo.
    Draw it before the text it marks, so the words stay on top."""
    x0, y0, x1, y1 = box
    k = eout(u, 0, 1)
    if k > 0:
        c.rect(x0, y0, x0 + (x1 - x0) * k, y1, fill=fill, a=a, r=2)


def credit(c, text, a=1.0, x=None, y=None, ink="#ffffff", size=11):
    """The source line under a photo or clip: 'Photo: US National Archives, public domain'.
    Default place is the lower left, just above the Shorts caption zone, inside the safe margin."""
    from .core import SAFE
    x = SAFE[0] + 2 if x is None else x
    y = SAFE[3] - 14 if y is None else y
    c.text(x, y, text, size, "inter-m", ink, a=a, anchor="lm", pill=True)


def stamp_date(c, text, x=456, y=140, u=1.0, ink="#ffffff", size=16, a=1.0):
    """A date or place stamp on footage or a photo ('14 Oct 1943 · near Kursk'), typed out by u."""
    n = int(len(text) * clamp(u) + 0.999)
    if n:
        c.text(x, y, text[:n], size, "mono", ink, a=a, anchor="rm", pill=True)


# ================================================================== structure
def timeline(c, events, now, x0=70, x1=410, y=700, ink="#1a1a1a", accent="#b8322a", a=1.0, span=None, size=13):
    """A horizontal strip of dated events with a marker at `now` (a year or any number on the same scale).
    events: [(when, label), ...]. Labels alternate above and below so neighbours don't collide.
    span=(first, last) fixes the scale; by default it is the events' own range."""
    lo, hi = span or (min(e for e, _ in events), max(e for e, _ in events))
    X = lambda v: x0 + (x1 - x0) * (v - lo) / max(1e-9, hi - lo)
    c.line([(x0, y), (x1, y)], fill=ink, width=2, a=a)
    for i, (when, label) in enumerate(events):
        xx = X(when)
        on = now >= when
        c.circle(xx, y, 5 if on else 3.5, fill=accent if on else ink, a=a)
        dy = -18 if i % 2 == 0 else 20
        c.text(xx, y + dy, label, size, "inter-sb", ink, a=a * (1.0 if on else 0.45))
    if lo <= now <= hi:
        c.poly([(X(now) - 6, y - 32), (X(now) + 6, y - 32), (X(now), y - 23)], fill=accent, a=a)


def zoom_frame(c, src, dst, u, ink="#ffffff", a=1.0):
    """The box that shows where a closer view came from: draws a rectangle round src, then lines out to
    dst (the inset or the next shot) as u grows. Boxes are (x0, y0, x1, y1) in design units."""
    sx0, sy0, sx1, sy1 = src
    c.rect(sx0, sy0, sx1, sy1, outline=ink, width=2.2, a=a * ss(u, 0, 0.3))
    k = ss(u, 0.25, 0.8)
    if k > 0:
        dx0, dy0, dx1, dy1 = dst
        for (ax, ay), (bx, by) in (((sx0, sy0), (dx0, dy0)), ((sx1, sy0), (dx1, dy0)),
                                   ((sx0, sy1), (dx0, dy1)), ((sx1, sy1), (dx1, dy1))):
            c.line([(ax, ay), (ax + (bx - ax) * k, ay + (by - ay) * k)], fill=ink, width=1.2, a=a * 0.7)
        c.rect(dx0, dy0, dx1, dy1, outline=ink, width=2.2, a=a * ss(u, 0.7, 1.0))


def chapter_card(c, number, title, u, ink="#ffffff", accent="#ff8a66", y=110, a=1.0):
    """A small chapter marker that slides in over the picture (never a full-screen title card):
    a number and two to four words. For long films with chapters in the description."""
    k = eout(u, 0, 0.4) * (1 - ss(u, 0.8, 1.0))
    if k <= 0:
        return
    x = 24 - 200 * (1 - eout(u, 0, 0.4))
    c.rect(x, y - 22, x + 18 + c.tsize(title, 20, "disp-b")[0] + 56, y + 22, fill=(10, 12, 16), a=0.72 * k * a, r=4)
    c.text(x + 16, y, f"{number:02d}", 16, "mono", accent, a=k * a, anchor="lm")
    c.text(x + 52, y, title, 20, "disp-b", ink, a=k * a, anchor="lm")
