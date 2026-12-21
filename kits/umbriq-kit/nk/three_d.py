"""Small software 3D for Shorts: a camera, lit spheres, flat-shaded meshes and lines in space.

It draws onto the same nk Canvas as everything else, so a 3D shot goes through the same voice, mix,
captions and QA as a 2D one, renders on a CPU in seconds, and can be mixed with 2D labels in one frame.
Use it when depth or a change of viewpoint *is* the explanation (an orbit seen from above and then from
the ground, a shape turned to show its hidden side). For heavy scenes (thousands of faces, textures,
soft shadows) the Three.js path in studio.py may suit better; the engine is chosen per video (see SKILL.md).

    cam = Camera(eye=(0, -6, 3), target=(0, 0, 0), fov=40)
    lit_sphere(c, cam, (0, 0, 0), 1.0, colour=(70, 110, 190), light=(1, 0, 0))
    draw_mesh(c, cam, *box(1, 1, 1), colour=(200, 180, 120), light=(1, -1, 2))
    line3d(c, cam, ring_points(3.0), fill="#ffffff", width=1.5)

Coordinates: right-handed, z up. Light is a direction pointing *towards* the light.
"""
import math
import numpy as np
from PIL import Image

from .core import K, W, H, SS, DW, DH, col

DESIGN_W, DESIGN_H = DW, DH


def _n(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


class Camera:
    """A pinhole camera. fov is the vertical field of view in degrees; centre is where the view's middle
    sits on the frame (design units), so a 3D shot can share the frame with 2D panels."""

    def __init__(self, eye, target=(0, 0, 0), up=(0, 0, 1), fov=40.0, centre=None):
        self.eye = np.asarray(eye, float)
        self.target = np.asarray(target, float)
        self.fwd = _n(self.target - self.eye)
        up = np.asarray(up, float)
        if abs(np.dot(self.fwd, _n(up))) > 0.999:
            up = np.array([0.0, 1.0, 0.0])
        self.right = _n(np.cross(self.fwd, up))
        self.up = np.cross(self.right, self.fwd)
        self.f = (DESIGN_H / 2) / math.tan(math.radians(fov) / 2)
        self.cx, self.cy = centre or (DESIGN_W / 2, DESIGN_H / 2)

    @staticmethod
    def orbit(az, el, dist, target=(0, 0, 0), fov=40.0, centre=None):
        """A camera on a sphere round target: az degrees round z, el degrees above the ground plane."""
        a, e = math.radians(az), math.radians(el)
        t = np.asarray(target, float)
        eye = t + dist * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
        return Camera(eye, t, fov=fov, centre=centre)

    @staticmethod
    def lerp(c0, c1, u, fov=None):
        """A smooth move between two cameras (eye and target both glide)."""
        e = c0.eye + (c1.eye - c0.eye) * u
        t = c0.target + (c1.target - c0.target) * u
        f0 = 2 * math.degrees(math.atan((DESIGN_H / 2) / c0.f))
        f1 = 2 * math.degrees(math.atan((DESIGN_H / 2) / c1.f))
        return Camera(e, t, fov=fov or f0 + (f1 - f0) * u,
                      centre=(c0.cx + (c1.cx - c0.cx) * u, c0.cy + (c1.cy - c0.cy) * u))

    def cam_space(self, P):
        d = np.asarray(P, float) - self.eye
        return np.stack([d @ self.right, d @ self.up, d @ self.fwd], -1)

    def project(self, P):
        """World points (..., 3) -> design-unit screen points (..., 2) and depth (...)."""
        q = self.cam_space(P)
        z = np.maximum(q[..., 2], 1e-6)
        return np.stack([self.cx + self.f * q[..., 0] / z, self.cy - self.f * q[..., 1] / z], -1), q[..., 2]

    def depth(self, P):
        return float(self.cam_space(P)[..., 2])


# ------------------------------------------------------------------ spheres (exact, per pixel)
def lit_sphere(c, cam, centre, r, colour=(200, 200, 200), light=(1, 0, 0), ambient=0.06, night=None,
               albedo=None, rim=None, soft=0.04, a=1.0):
    """A sphere shaded per pixel: crisp silhouette, a real terminator, optional night colour and surface.
    albedo(n) -> (N,) or (N,3) multiplier from unit normals in world space (for patterns: maria, bands, a
    latitude grid); rim=(r,g,b) adds a thin atmosphere-like edge glow. Draw far objects first (sort by
    cam.depth(centre))."""
    if a <= 0:
        return
    C_ = np.asarray(centre, float)
    (sx, sy), z = cam.project(C_)
    if z <= r:
        return
    rad = cam.f * r / math.sqrt(max(z * z - r * r, 1e-9)) * 1.04 + 2
    x0, y0 = int(math.floor((sx - rad) * K)), int(math.floor((sy - rad) * K))
    x1, y1 = int(math.ceil((sx + rad) * K)), int(math.ceil((sy + rad) * K))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(c.w, x1), min(c.h, y1)
    if X1 <= X0 or Y1 <= Y0:
        return
    px = (np.arange(X0, X1) + 0.5) / K
    py = (np.arange(Y0, Y1) + 0.5) / K
    gx, gy = np.meshgrid(px, py)
    d = (cam.right[None, None] * ((gx - cam.cx) / cam.f)[..., None]
         - cam.up[None, None] * ((gy - cam.cy) / cam.f)[..., None] + cam.fwd[None, None])
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    oc = cam.eye - C_
    b = d @ oc
    dperp = np.sqrt(np.maximum(oc @ oc - b * b, 0))
    pix = z / cam.f / K
    alpha = np.clip((r - dperp) / pix + 0.5, 0, 1)
    if not alpha.any():
        return
    disc = np.maximum(r * r - dperp * dperp, 0)
    t = -b - np.sqrt(disc)
    P = cam.eye + d * t[..., None]
    nrm = (P - C_) / r
    L = _n(light)
    lam = nrm @ L
    day = np.clip((lam + soft) / (2 * soft), 0, 1) * np.clip(lam, 0, 1) ** 0.5 if soft else np.clip(lam, 0, 1)
    base = np.asarray(colour, float)[None, None, :]
    if albedo is not None:
        al = albedo(nrm.reshape(-1, 3)).reshape(nrm.shape[:2] + (-1,))
        base = base * al
    shade = ambient + (1 - ambient) * day
    rgb = base * shade[..., None]
    if night is not None:
        nk = np.clip(-lam * 4, 0, 1)[..., None]
        rgb = rgb + np.asarray(night, float)[None, None] * nk
    if rim is not None:
        edge = np.clip(1 - np.abs(nrm @ (-cam.fwd)), 0, 1) ** 3 * np.clip(lam + 0.3, 0, 1)
        rgb = rgb + np.asarray(rim, float)[None, None] * edge[..., None]
    img = np.dstack([np.clip(rgb, 0, 255), alpha * 255 * a]).astype(np.uint8)
    c.comp(Image.fromarray(img, "RGBA"), (X0, Y0))


# ------------------------------------------------------------------ meshes (flat shaded, painter's order)
def uv_sphere(n=24, r=1.0):
    V, F = [], []
    for i in range(n + 1):
        th = math.pi * i / n
        for j in range(2 * n):
            ph = 2 * math.pi * j / (2 * n)
            V.append((r * math.sin(th) * math.cos(ph), r * math.sin(th) * math.sin(ph), r * math.cos(th)))
    for i in range(n):
        for j in range(2 * n):
            a_, b_ = i * 2 * n + j, i * 2 * n + (j + 1) % (2 * n)
            F.append((a_, a_ + 2 * n, b_ + 2 * n, b_))
    return np.array(V), F


def box(sx=1.0, sy=1.0, sz=1.0):
    x, y, z = sx / 2, sy / 2, sz / 2
    V = np.array([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)])
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return V, F


def cylinder(r=0.5, h=1.0, n=24):
    V = [(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z) for z in (-h / 2, h / 2) for j in range(n)]
    F = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]
    F += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    return np.array(V, float), F


def prism(outline, h=1.0):
    """Extrude a 2D outline [(x, y), ...] (counter-clockwise) to height h: buildings, coins, map blocks."""
    n = len(outline)
    V = [(x, y, 0.0) for x, y in outline] + [(x, y, h) for x, y in outline]
    F = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]
    F += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    return np.array(V, float), F


def transform(V, scale=1.0, rot_z=0.0, rot_x=0.0, move=(0, 0, 0)):
    V = np.asarray(V, float) * scale
    cz, sz = math.cos(math.radians(rot_z)), math.sin(math.radians(rot_z))
    cx, sx = math.cos(math.radians(rot_x)), math.sin(math.radians(rot_x))
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    return V @ (Rz @ Rx).T + np.asarray(move, float)


def draw_mesh(c, cam, V, F, colour=(200, 200, 200), light=(1, -1, 2), ambient=0.25, edge=None, edge_w=1.0,
              cull=True, a=1.0, face_colours=None):
    """Flat-shaded faces, far ones first. Fine up to a few thousand faces per frame; draft at NK_W=480 if a scene is heavy.
    edge=(r,g,b) outlines each face (a drafting look); face_colours overrides colour per face."""
    V = np.asarray(V, float)
    S, Z = cam.project(V)
    L = _n(light)
    items = []
    for fi, f in enumerate(F):
        P = V[list(f)]
        nrm = np.cross(P[1] - P[0], P[2] - P[0])
        nn = np.linalg.norm(nrm)
        if nn < 1e-12:
            continue
        nrm /= nn
        cen = P.mean(0)
        if cull and np.dot(nrm, cam.eye - cen) <= 0:
            continue
        if (Z[list(f)] <= 0.01).any():
            continue
        lam = max(0.0, float(np.dot(nrm, L)))
        base = np.asarray(face_colours[fi] if face_colours is not None else colour, float)
        rgb = tuple(int(v) for v in np.clip(base * (ambient + (1 - ambient) * lam), 0, 255))
        items.append((float(Z[list(f)].mean()), [tuple(S[k]) for k in f], rgb))
    for _, pts, rgb in sorted(items, key=lambda q: -q[0]):
        c.poly(pts, fill=rgb, a=a)
        if edge is not None:
            c.line(pts + [pts[0]], fill=edge, width=edge_w, a=a, round_caps=False)


# ------------------------------------------------------------------ lines and points in space
def ring_points(r=1.0, n=120, centre=(0, 0, 0), tilt=0.0):
    t = np.linspace(0, 2 * math.pi, n + 1)
    P = np.stack([r * np.cos(t), r * np.sin(t), np.zeros_like(t)], 1)
    if tilt:
        P = transform(P, rot_x=tilt)
    return P + np.asarray(centre, float)


def behind_sphere(cam, P, centre, r):
    """True for each point that the sphere hides from the camera."""
    P = np.atleast_2d(np.asarray(P, float))
    d = P - cam.eye
    L = np.linalg.norm(d, axis=1)
    d = d / L[:, None]
    oc = cam.eye - np.asarray(centre, float)
    b = d @ oc
    disc = b * b - (oc @ oc - r * r)
    t = -b - np.sqrt(np.maximum(disc, 0))
    return (disc > 0) & (t > 0) & (t < L - 1e-6)


def line3d(c, cam, P, fill="#ffffff", width=1.5, a=1.0, hidden=None, hidden_a=0.25):
    """A polyline in space. hidden=(centre, r) dims the parts a sphere hides (an orbit passing behind a planet)."""
    P = np.asarray(P, float)
    S, Z = cam.project(P)
    hid = behind_sphere(cam, P, *hidden) if hidden is not None else np.zeros(len(P), bool)
    run, state = [], None
    for k in range(len(P)):
        if Z[k] <= 0.01:
            continue
        h = bool(hid[k])
        if state is None or h == state:
            run.append(tuple(S[k]))
        else:
            run.append(tuple(S[k]))
            c.line(run, fill=fill, width=width, a=a * (hidden_a if state else 1.0))
            run = [tuple(S[k])]
        state = h
    if len(run) > 1:
        c.line(run, fill=fill, width=width, a=a * (hidden_a if state else 1.0))


def label3d(c, cam, P, text, size=14, ink="#ffffff", dx=0, dy=-18, a=1.0, fnt="inter-sb"):
    """A 2D label pinned to a point in space (stays upright and readable however the camera moves)."""
    (x, y), z = cam.project(np.asarray(P, float))
    if z > 0.01:
        c.text(float(x) + dx, float(y) + dy, text, size, fnt, ink, a=a)


def stars(c, cam, n=260, seed=5, a=1.0, r=60.0):
    """A fixed star field on a far sphere: moves correctly with the camera, so pans read as real turns."""
    rng = np.random.default_rng(seed)
    P = _n(rng.normal(size=(n, 3))) * r + cam.target
    S, Z = cam.project(P)
    mag = rng.uniform(0.25, 1.0, n)
    for (x, y), z, m in zip(S, Z, mag):
        if z > 0 and -5 < x < DESIGN_W + 5 and -5 < y < DESIGN_H + 5:
            c.circle(float(x), float(y), 0.5 + 0.9 * m, fill=(255, 255, 255), a=a * m)
