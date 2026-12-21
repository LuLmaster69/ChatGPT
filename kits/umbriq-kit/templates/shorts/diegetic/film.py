"""TEMPLATE: diegetic UI. The container is a real device: here a radar scope with a typed readout.
Swap the device (thermal camera, receipt printer, telemetry HUD, postage stamp) but keep the rule:
everything on screen is something that device would really show.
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

SLUG, TITLE = "template-diegetic", "Template: Radar"
LINES = [
    "One blip on the screen, and the whole story hangs on it.",
    "The beam sweeps once every two seconds. Watch what it finds.",
    "Swap this device for yours, and keep every label true to it.",
]
T, D, SHEET = [], [0.0], []
GREEN, DIM, BG = (90, 255, 140), (30, 90, 50), (6, 14, 10)
CX, CY, R = 240, 330, 190


def s(i): return T[i][0]


def setup(t, d):
    T[:] = t
    D[0] = d
    SHEET[:] = [0.3, 0.9, s(1) + 1, s(2) + 1, d - 0.5]


def frame(t, k):
    c = Canvas(BG)
    for rr in (R, R * 2 / 3, R / 3):
        c.circle(CX, CY, rr, outline=DIM, width=2)
    c.line([(CX - R, CY), (CX + R, CY)], fill=DIM, width=1)
    c.line([(CX, CY - R), (CX, CY + R)], fill=DIM, width=1)
    ang = t * math.pi                                    # one sweep every two seconds, from frame 0
    for q in range(14):                                  # fading trail behind the beam
        a2 = ang - q * 0.05
        c.line([(CX, CY), (CX + R * math.cos(a2), CY + R * math.sin(a2))], fill=GREEN, width=3, a=0.5 * (1 - q / 14))
    bx, by = CX + 110, CY - 70
    hit = (math.atan2(by - CY, bx - CX) - ang) % (2 * math.pi)
    c.circle(bx, by, 7, fill=GREEN, a=max(0.15, 1 - hit / 4))
    typed = "TRACK 01 · BRG 032 · RNG 140 KM"
    n = int(clamp((t - 0.2) * 18, 0, len(typed)))
    c.text(48, 590, typed[:n] + ("_" if int(t * 3) % 2 else ""), 18, "mono", GREEN, anchor="lm")
    c.text(240, 100, "RADAR 2", 26, "mono", GREEN, a=ss(t, 0.1, 0.4))
    end_card(c, t)
    return c.out()


def score(sc, T_, dur):
    """Add any film-specific sound here. The build reads sound-plan.json separately."""
    pass


def end_card(c, t):
    """Channel mark over the last second. The film keeps moving underneath, so the end never freezes."""
    end = ss(t, D[0] - 1.2, D[0] - 0.8)
    if end > 0:
        c.rect(0, 0, 480, 854, fill=(12, 16, 24), a=0.88 * end)
        brand.stamp(c, 240, 380, 84 * (0.9 + 0.1 * end), a=end)
        c.text(240, 450, "UMBRIQ", 26, "disp-b", (246, 240, 226), a=end)


if __name__ == "__main__":
    from nk.build import run
    run(sys.modules[__name__])
