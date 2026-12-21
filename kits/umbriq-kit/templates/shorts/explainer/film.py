"""TEMPLATE: map-and-numbers explainer (nk/explain.py). A route grows on a real coastline, a zoom box shows
where the close-up comes from, the change is shown as bars with the percentage, and a timeline closes it.
Swap any part: references/visual-portfolio.md lists other ways to show the same idea.
To add a photo or clip: put it in assets/, and
draw it with E.photo(...). This template shows the photo block only when assets/photo.jpg exists.
    python film.py [speak|voice|sheet|film|qa]
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
while not os.path.isdir(os.path.join(ROOT, "nk")):
    ROOT = os.path.dirname(ROOT)
sys.path.insert(0, ROOT)
from nk.core import *
from nk import brand
from nk import explain as E

SLUG, TITLE = "template-explainer", "Template: The Panama Shortcut"
LINES = [
    "Before 1914, a ship from New York to San Francisco sailed all the way around South America.",
    "That trip was about 22,500 km.",
    "The Panama Canal cut it to about 9,500 km.",
    ("France began digging in 1881 and gave up. The United States finished the canal in 1914.", 0.8),
]
T, D, SHEET = [], [0.0], []
C = {}
SEA, LANDC, COAST, INK = (196, 214, 222), (234, 226, 206), (138, 128, 110), (26, 26, 30)
RED, BLUE = (176, 58, 36), (36, 84, 150)
NY, SF, PAN = (-74.0, 40.7), (-122.4, 37.8), (-79.6, 9.1)
HORN = [NY, (-66, 30), (-40, 5), (-35, -8), (-50, -38), (-66, -57), (-78, -50), (-77, -20), (-84, 0),
        (-105, 18), SF]
CANAL = [NY, (-74, 25), (-78, 16), PAN, (-86, 9), (-106, 20), SF]


def s(i): return T[i][0]


def setup(t, d):
    T[:] = t
    D[0] = d
    C["rings"] = E.land()
    p = os.path.join(HERE, "assets", "photo.jpg")
    C["photo"] = E.treat(__import__("PIL.Image", fromlist=["Image"]).open(p), "sepia") if os.path.exists(p) else None
    SHEET[:] = [0.3, s(0) + 2, s(0) + 4, s(1) + 1, s(2) + 1, s(2) + 3, s(3) + 1, s(3) + 3, d - 2, d - 0.4]


def frame(t, k):
    c = Canvas(SEA)
    if t >= s(3) + 0.5:                                  # the map is fully covered by now: skip drawing it
        return closing(c, t)
    # the map never stands still: a slow push in towards Panama while the narrator talks
    z = ss(t, 0, s(3)) * 0.18
    v = E.view(-132 + 14 * z, -60 + 30 * z, -28 - 40 * z, 52 - 22 * z, box=(24, 150, 456, 670))
    E.draw_land(c, E.project_rings(C["rings"], v), fill=LANDC, outline=COAST)
    C["horn"] = E.smooth([v(*p) for p in HORN], 120)
    C["canal"] = E.smooth([v(*p) for p in CANAL], 80)
    E.place(c, *v(*NY), "New York", INK, 14)
    E.place(c, *v(*SF), "San Francisco", INK, 14)
    E.advance(c, C["horn"], eout(t, 0.2, s(1)), fill=RED, width=10)      # the route grows from frame 1
    if t >= s(1):
        km = int(22500 * ss(t, s(1), s(1) + 1.4) / 100) * 100
        c.text(240, 112, f"{km:,} km", 30, "disp-b", RED)
    if t >= s(2):
        E.advance(c, C["canal"], eout(t, s(2), s(2) + 1.6), fill=BLUE, width=10)
        px, py = v(*PAN)
        E.callout(c, px, py, px - 40, py + 70, "Panama Canal", ss(t, s(2) + 1.2, s(2) + 2.4), ink=INK)
    if s(2) <= t < s(3):
        km = int(9500 * ss(t, s(2) + 0.3, s(2) + 1.6) / 100) * 100
        c.text(240, 144, f"{km:,} km", 24, "disp-b", BLUE, a=ss(t, s(2) + 0.2, s(2) + 0.6))
    if t >= s(3):
        return closing(c, t)
    end_card(c, t)
    return c.out()


def closing(c, t):
    u = ss(t, s(3), s(3) + 0.5)
    c.rect(0, 0, 480, 854, fill=(244, 238, 226), a=u)
    E.compare_bars(c, [("New York to San Francisco, km", 22500, 9500)], ss(t, s(3) + 0.3, s(3) + 2.2), y=190,
                   labels=("around South America", "through the canal"), before=RED, after=BLUE, a=u)
    E.timeline(c, [(1881, "France starts"), (1889, "gives up"), (1904, "US starts"), (1914, "opens")],
               1881 + 33 * ss(t, s(3) + 0.5, D[0] - 1.3), y=350, a=u, accent=BLUE, x1=380)
    if C["photo"] is not None:
        E.photo(c, C["photo"], ss(t, s(3), D[0]), box=(60, 540, 420, 660), z1=1.15, a=u)
    end_card(c, t)
    return c.out()


def score(sc, T_, dur):
    """Add any film-specific sound here. The build reads sound-plan.json separately."""
    pass


def end_card(c, t):
    end = ss(t, D[0] - 1.2, D[0] - 0.8)
    if end > 0:
        c.rect(0, 0, 480, 854, fill=(12, 16, 24), a=0.88 * end)
        brand.stamp(c, 240, 380, 84 * (0.9 + 0.1 * end), a=end)
        c.text(240, 450, "UMBRIQ", 26, "disp-b", (246, 240, 226), a=end)


if __name__ == "__main__":
    from nk.build import run
    run(sys.modules[__name__])
