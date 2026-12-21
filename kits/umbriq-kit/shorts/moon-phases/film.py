"""Why the Moon Has Phases: one 3D scene seen from two places at once. UMBRIQ Short, 3D test.
Approach: software 3D (nk/three_d.py). The camera starts on Earth looking at the Moon, then rises above
the orbit, and an inset keeps showing what Earth sees. The phase in the inset is not drawn by hand: it is
the same sunlight on the same sphere, seen from Earth. The eclipse shadow edge comes from Earth's shadow
cylinder in the same scene. Sizes and distances are not to scale (said on screen).
    python film.py [speak|voice|sheet|film|qa]
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
while not os.path.isdir(os.path.join(ROOT, "nk")):
    ROOT = os.path.dirname(ROOT)
sys.path.insert(0, ROOT)
import numpy as np
from nk.core import *
from nk import brand
from nk import three_d as T3

SLUG, TITLE = "moon-phases", "Why the Moon Has Phases"
LINES = [
    "The Moon's phases have nothing to do with Earth's shadow.",
    "Sunlight always lights exactly half of the Moon.",
    "As the Moon circles us every 29.5 days, we see a different share of that lit half.",
    "Side-on to the Sun, we see half of the lit half: a quarter Moon.",
    ("Earth's shadow reaches the Moon only in a lunar eclipse, and then its edge is curved and red.", 1.0),
]
T, D, SHEET = [], [0.0], []
SUN = np.array([1.0, 0.0, 0.0])          # sunlight comes from +x
RO, RE, RM = 3.2, 1.0, 0.32              # orbit radius, Earth and Moon radii (not to scale)
SKY = (6, 8, 14)
WARM = (255, 214, 140)
INK = (236, 232, 222)
# a few darker patches on the near side, as directions in the Moon's own frame (+x faces Earth)
MARIA = np.array([[0.9, 0.25, 0.35], [0.8, -0.3, 0.45], [0.95, 0.1, -0.2], [0.7, 0.55, 0.0], [0.85, -0.2, -0.45]])
MARIA /= np.linalg.norm(MARIA, axis=1, keepdims=True)


def s(i): return T[i][0]
def e(i): return T[i][1]


def setup(t, d):
    T[:] = t
    D[0] = d
    SHEET[:] = [0.3, 1.5, s(1) + 1.2, s(1) + 2.6, s(2) + 1.5, s(2) + 4, e(2) - 0.5, s(3) + 1.5, s(4) + 1.2,
                s(4) + 3.2, e(4) - 0.4, d - 0.4]


def theta(t):
    """Where the Moon is on its orbit (degrees from the Sun direction; 0 = new Moon, 180 = full)."""
    if t < s(1):
        return 40 + 80 * clamp(t / max(0.1, s(1)))
    if t < s(2):
        return 120 + 30 * clamp((t - s(1)) / max(0.1, s(2) - s(1)))
    if t < s(3):
        return 150 + 300 * ss(t, s(2) + 0.3, e(2) + 0.2)
    if t < s(4):
        return 450.0
    return 450 + 90 * ss(t, s(4) + 0.2, s(4) + 0.72 * (e(4) - s(4)))


def moon_pos(th):
    a = math.radians(th)
    return np.array([RO * math.cos(a), RO * math.sin(a), 0.0])


def moon_albedo(th, shadow=False):
    """Surface and Earth's shadow, from the sphere's own normals. The Moon keeps one face to Earth."""
    ang = math.radians(th + 180)
    ca, sa = math.cos(ang), math.sin(ang)
    P0 = moon_pos(th)

    def f(n):
        loc = np.stack([ca * n[:, 0] + sa * n[:, 1], -sa * n[:, 0] + ca * n[:, 1], n[:, 2]], 1)
        dark = np.zeros(len(n))
        for m in MARIA:
            dark = np.maximum(dark, np.clip((loc @ m - 0.86) / 0.1, 0, 1))
        base = (0.92 - 0.22 * dark)[:, None] * np.ones((1, 3))
        if shadow:
            P = P0[None, :] + RM * n
            rr = np.sqrt(P[:, 1] ** 2 + P[:, 2] ** 2)
            k = np.clip((RE - rr) / 0.06, 0, 1) * (P[:, 0] < 0)      # inside Earth's shadow cylinder
            red = np.array([0.42, 0.13, 0.08])
            base = base * (1 - k[:, None]) + base * red[None, :] * k[:, None]
        return base
    return f


def earth_albedo(n):
    land = np.clip((np.sin(n[:, 0] * 5.1 + n[:, 2] * 2.3) * np.cos(n[:, 1] * 4.2 - 1) - 0.25) / 0.15, 0, 1)
    ice = np.clip((np.abs(n[:, 2]) - 0.86) / 0.06, 0, 1)
    sea = np.array([0.30, 0.48, 0.86])
    grn = np.array([0.42, 0.56, 0.32])
    out = sea[None] * (1 - land[:, None]) + grn[None] * land[:, None]
    return out * (1 - ice[:, None]) + ice[:, None] * 1.0


def from_earth(th, centre, radius_px):
    """A camera on Earth's surface looking at the Moon, sized so the Moon is radius_px across."""
    m = moon_pos(th)
    d = m / np.linalg.norm(m)
    eye = d * RE * 1.02
    dist = np.linalg.norm(m - eye)
    f = radius_px * dist / RM
    fov = 2 * math.degrees(math.atan((854 / 2) / f))
    return T3.Camera(eye, m, fov=fov, centre=centre)


def overhead(t):
    el = 70 - 34 * ss(t, s(3), s(3) + 2.4)
    az = -90 + 10 * math.sin(t * 0.15) - 25 * ss(t, s(3), s(4) + 2)
    return T3.Camera.orbit(az, el, 29, fov=30, centre=(240, 300))


def sunlight(c, a):
    for q in range(7):
        y = 178 + q * 44
        x1 = 470 - (q % 2) * 14
        c.line([(x1, y), (x1 - 46, y)], fill=WARM, width=2, a=0.55 * a)
        c.poly([(x1 - 50, y), (x1 - 42, y - 5), (x1 - 42, y + 5)], fill=WARM, a=0.55 * a)
    c.text(452, 150, "sunlight", 15, "inter-sb", WARM, a=a, anchor="rm")


def scene(c, cam, th, t):
    T3.stars(c, cam, a=0.8)
    if t >= s(4):                                       # Earth's shadow, a dark band on the orbit plane
        k = ss(t, s(4) + 0.2, s(4) + 1.4)
        quad = [(0, RE, 0), (-5.2, RE, 0), (-5.2, -RE, 0), (0, -RE, 0)]
        S, _ = cam.project(np.array(quad, float))
        c.poly([tuple(p) for p in S], fill=(0, 0, 0), a=0.55 * k)
    T3.line3d(c, cam, T3.ring_points(RO), fill=(140, 150, 175), width=1.2, a=0.7, hidden=((0, 0, 0), RE))
    m = moon_pos(th)
    bodies = [((0, 0, 0), RE, "earth"), (m, RM, "moon")]
    for cen, r, kind in sorted(bodies, key=lambda b: -cam.depth(b[0])):
        if kind == "earth":
            T3.lit_sphere(c, cam, cen, r, (255, 255, 255), light=SUN, ambient=0.05, night=(8, 12, 26),
                          albedo=earth_albedo, rim=(70, 120, 255))
        else:
            T3.lit_sphere(c, cam, cen, r, (230, 226, 214), light=SUN, ambient=0.03, albedo=moon_albedo(th, t >= s(4)))


def inset(c, th, t, a):
    if a <= 0:
        return
    cx, cy, R = 240, 588, 84
    c.circle(cx, cy, R + 3, fill=(30, 34, 44), a=a)
    c.circle(cx, cy, R, fill=(3, 4, 8), a=a)
    cam = from_earth(th, (cx, cy), 62)
    # The real orbit is tilted about 5 degrees, so most full Moons pass above or below Earth's shadow;
    # the shadow is only switched on for the eclipse line, which is what the narration says.
    T3.lit_sphere(c, cam, moon_pos(th), RM, (230, 226, 214), light=SUN, ambient=0.03,
                  albedo=moon_albedo(th, t >= s(4)), a=a)
    c.text(cx, cy - R - 16, "seen from Earth", 14, "inter-sb", INK, a=a)


def frame(t, k):
    c = Canvas(SKY)
    th = theta(t)
    if t < s(1) + 0.2:                                  # on Earth, looking up: the phase changes from frame 1
        cam = from_earth(th, (240, 380), 150)
        T3.stars(c, cam, a=0.6)
        T3.lit_sphere(c, cam, moon_pos(th), RM, (230, 226, 214), light=SUN, ambient=0.03, albedo=moon_albedo(th))
        c.text(240, 110, "not Earth's shadow", 30, "disp-b", INK, a=ss(t, 0.1, 0.5) * (1 - ss(t, s(1) - 0.3, s(1))))
    else:
        u = ss(t, s(1) + 0.2, s(1) + 2.4)               # rise from Earth to above the orbit
        cam = T3.Camera.lerp(from_earth(th, (240, 380), 150), overhead(t), u) if u < 1 else overhead(t)
        scene(c, cam, th, t)
        sunlight(c, ss(t, s(1) + 1.4, s(1) + 2.2))
        if u >= 1:
            rpx = cam.f * RE / cam.depth((0, 0, 0))     # Earth's radius on screen, so the label sits under it
            T3.label3d(c, cam, (0, 0, 0), "Earth", 13, INK, dy=rpx + 14, a=ss(t, s(1) + 2.4, s(1) + 2.9))
        c.text(240, 94, "half is always lit", 24, "disp-b", INK,
               a=ss(t, s(1) + 1.8, s(1) + 2.3) * (1 - ss(t, s(2) - 0.2, s(2) + 0.2)))
        ia = ss(t, s(2), s(2) + 0.6)
        inset(c, th, t, ia)
        if s(2) <= t < s(3) + 0.3:
            day = (th % 360) / 360 * 29.5
            c.text(240, 94, f"day {day:.1f} of 29.5", 22, "mono", INK, a=ss(t, s(2) + 0.2, s(2) + 0.6) * (1 - ss(t, s(3), s(3) + 0.3)))
        if s(3) <= t < s(4):
            k3 = ss(t, s(3) + 0.3, s(3) + 0.9) * (1 - ss(t, s(4) - 0.3, s(4)))
            c.text(240, 94, "quarter Moon", 26, "disp-b", INK, a=k3)
            c.text(240, 124, "half of the lit half", 16, "inter-m", INK, a=k3)
        if t >= s(4):
            k4 = ss(t, s(4) + 0.3, s(4) + 0.9)
            c.text(240, 94, "lunar eclipse", 26, "disp-b", INK, a=k4)
            c.text(240, 124, "the edge is curved, the light red", 16, "inter-m", INK, a=ss(t, s(4) + 3.0, s(4) + 3.6))
        c.text(240, 668, "sizes and distances not to scale", 12, "inter-i", INK, a=0.7 * ss(t, s(1) + 2.4, s(1) + 3.0))
    end = ss(t, D[0] - 1.2, D[0] - 0.8)
    if end > 0:
        c.rect(0, 0, 480, 854, fill=(12, 16, 24), a=0.88 * end)
        brand.stamp(c, 240, 380, 84 * (0.9 + 0.1 * end), a=end)
        c.text(240, 450, "UMBRIQ", 26, "disp-b", (246, 240, 226), a=end)
    return c.out()


def score(sc, T_, dur):
    import nk.music as M_
    M_.progression(sc, ["Am", "F", "C", "G"], 72, 0.0, dur, style="ambient", octave=3, seed=29, gain=0.6)
    sc.fade(0.05, 1.2)


if __name__ == "__main__":
    from nk.build import run
    run(sys.modules[__name__])
