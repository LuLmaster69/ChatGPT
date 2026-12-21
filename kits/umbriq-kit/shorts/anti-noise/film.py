"""Silence from Sound: a hum cancelled by its own upside-down copy. UMBRIQ Short.
Approaches: diegetic UI (a studio console is the explanation) + first-3-second participation (you hear it).
The hum is on the proof bus: never ducked or filtered, and it is made by the same function the scope draws,
so picture and sound can't drift apart. The demos sit in the pauses between lines, never under the voice.
    python film.py [speak|voice|sheet|film|qa]
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
while not os.path.isdir(os.path.join(ROOT, "nk")):
    ROOT = os.path.dirname(ROOT)
sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageDraw
from nk.core import *
from nk import brand

SLUG, TITLE = "anti-noise", "Silence from Sound"
LINES = [
    ("Listen to this hum.", 2.4),
    ("Now the same hum, flipped upside down.", 2.4),
    ("It sounds the same. Now play both at once.", 3.2),
    "Silence. Every peak fills a trough. That's destructive interference.",
    "Noise-cancelling headphones do this live: a microphone hears the world, and a speaker plays it back flipped.",
    "It works best on steady, low drones, like an engine. High sounds are left to the ear cushions.",
    ("Put headphones on, and play it again.", 0.4),
]
T, D, SHEET = [], [0.0], []
METAL, SCREEN, PHOS = (58, 60, 64), (8, 22, 14), (90, 255, 140)
BLUE, ORANGE, WHITE, DYMO = (90, 170, 255), (255, 150, 60), (240, 240, 236), (20, 20, 22)
HUM_F = 220.0                     # 220 Hz base (110 Hz was too faint on phone speakers)
HARM = [(1, 1.0), (2, 0.45), (3, 0.25), (5, 0.12)]
SC = (24, 120, 456, 420)          # scope screen
C = {}


def hum_wave(ph):
    return sum(a * np.sin(2 * np.pi * n * ph) for n, a in HARM) / 1.6


def s(i): return T[i][0]
def e(i): return T[i][1]


def setup(t, d):
    T[:] = t
    D[0] = d
    SHEET[:] = [0.3, e(0) + 1.0, e(1) + 1.0, e(2) + 0.6, e(2) + 2.6, s(3) + 2, s(4) + 3, s(5) + 3, s(6) + 1, d - 0.5]


def levels(t):
    """(ch1 gain, ch2 gain) for the story: hum alone, flipped alone, both (cancel), then quiet."""
    g1 = g2 = 0.0
    if e(0) <= t < s(1):
        g1 = ss(t, e(0), e(0) + 0.12)
    elif s(1) <= t < s(1) + 0.4:
        g1 = 1 - ss(t, s(1), s(1) + 0.4)
    if e(1) <= t < s(2):
        g2 = ss(t, e(1), e(1) + 0.12)
    elif s(2) <= t < s(2) + 0.4:
        g2 = 1 - ss(t, s(2), s(2) + 0.4)
    if e(2) <= t < s(4):
        g1 = ss(t, e(2), e(2) + 0.12)
        g2 = ss(t, e(2) + 1.0, e(2) + 2.2)
    if s(4) <= t < s(4) + 0.5:
        g1 = g2 = 1 - ss(t, s(4), s(4) + 0.5)
    return g1, g2


def panel(c):
    if "panel" not in C:
        b = Canvas(METAL)
        w, h = b.w, b.h
        nz = noise2d(w // 16, h, 2, seed=69, octaves=2)
        g = np.asarray(Image.fromarray((nz * 255).astype(np.uint8), "L").resize((w, h), Image.BILINEAR), np.float32) / 255
        arr = np.asarray(b.im).astype(np.float32) * (0.86 + 0.24 * g[..., None])
        b.im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
        b.d = ImageDraw.Draw(b.im, "RGBA")
        for x in (18, 462):
            for y in (18, 836):
                b.circle(x, y, 6, fill=(120, 122, 126))
                b.line([(x - 4, y), (x + 4, y)], (50, 50, 54), 1.5)
        b.rect(SC[0] - 10, SC[1] - 10, SC[2] + 10, SC[3] + 10, fill=(24, 24, 28), r=16)
        b.rect(*SC, fill=SCREEN, r=10)
        for gx in range(9):
            x = SC[0] + (SC[2] - SC[0]) * gx / 8
            b.line([(x, SC[1] + 2), (x, SC[3] - 2)], (30, 70, 44), 1)
        for gy in range(7):
            y = SC[1] + (SC[3] - SC[1]) * gy / 6
            b.line([(SC[0] + 2, y), (SC[2] - 2, y)], (30, 70, 44), 1)
        b.rect(150, 440, 152, 676, fill=(30, 30, 34))
        b.rect(278, 440, 280, 676, fill=(30, 30, 34))
        for k, nm in enumerate(["CH 1", "CH 2"]):
            x = 85 + k * 130
            b.text(x, 454, nm, 14, "inter-b", (210, 212, 216))
            b.rect(x - 7, 560, x + 7, 668, fill=(20, 20, 22), r=6)
        C["panel"] = b.im.copy()
    c.im.paste(C["panel"])


def vu(c, x, y, level, label):
    c.rect(x - 48, y - 36, x + 48, y + 36, fill=(240, 222, 170), outline=(20, 20, 22), width=3, r=6)
    for k in range(11):
        th = math.radians(-140 + k * 10)
        r0, r1 = 31, 37 if k % 5 == 0 else 34
        c.line([(x + r0 * math.cos(th), y + 26 + r0 * math.sin(th)), (x + r1 * math.cos(th), y + 26 + r1 * math.sin(th))],
               (200, 30, 30) if k > 7 else (30, 30, 30), 1.5)
    c.text(x, y + 13, label, 10, "inter-b", (40, 40, 40))
    th = math.radians(-140 + 100 * clamp(level))
    c.line([(x, y + 30), (x + 37 * math.cos(th), y + 30 + 37 * math.sin(th))], (20, 20, 20), 2)


def fader(c, x, level):
    y = 664 - 100 * level
    c.rect(x - 20, y - 10, x + 20, y + 10, fill=(30, 30, 34), r=4)
    c.rect(x - 18, y - 2, x + 18, y + 2, fill=WHITE)


def button(c, x, y, lab, on, colr):
    c.circle(x, y, 15, fill=(28, 28, 30))
    c.circle(x, y, 12, fill=colr if on else (70, 70, 74))
    if on:
        c.circle(x, y, 20, fill=colr, a=0.25)
    c.text(x, y + 1, lab, 13, "inter-b", (20, 20, 20) if on else (190, 190, 194), pill=False)


def dymo(c, x, y, txt, a=1.0, size=17):
    if a <= 0.01:
        return
    w = c.tsize(txt, size, "inter-b")[0] + 24
    c.rect(x - w / 2, y - size * 0.9, x + w / 2, y + size * 0.9, fill=DYMO, a=a, r=3)
    c.text(x, y + 1, txt, size, "inter-b", (236, 236, 236), a=a)


def trace(c, f, ycen, amp, colr, a=1.0, w=2.4, x0=SC[0] + 6, x1=SC[2] - 6, upto=1.0):
    if a <= 0.01 or upto <= 0.02:
        return
    n = max(2, int(120 * upto))
    pts = [(x0 + (x1 - x0) * j / 119, ycen - amp * float(f(j / 119))) for j in range(n)]
    c.line(pts, colr, w, a=a)
    c.line(pts, colr, w * 3, a=0.18 * a)


def headphone(c, t, a):
    c.rect(SC[0] + 4, SC[1] + 4, SC[2] - 4, SC[3] - 4, fill=SCREEN, a=a)
    c.arc(240, 370, 120, 180, 360, PHOS, 3, a=a)
    c.text(240, 396, "your ear", 14, "inter-m", PHOS, a=a)
    c.circle(76, 200, 11, outline=PHOS, width=2.5, a=a)
    c.text(76, 172, "mic", 13, "inter-m", PHOS, a=a)
    c.rect(196, 182, 284, 218, outline=PHOS, width=2.5, a=a, r=6)
    c.text(240, 200, "flip", 15, "inter-b", PHOS, a=a)
    c.poly([(370, 228), (390, 218), (390, 278), (370, 268)], outline=PHOS, width=2.5, a=a)
    c.text(390, 172, "speaker", 13, "inter-m", PHOS, a=a)
    c.line([(88, 200), (196, 200)], PHOS, 2, a=a)
    c.line([(284, 200), (380, 220)], PHOS, 2, a=a)
    ph = t * 1.5
    trace(c, lambda u: np.sin(2 * np.pi * (u * 2 - ph)), 300, 16, BLUE, a, 2, 40, 170)
    trace(c, lambda u: -np.sin(2 * np.pi * (u * 2 - ph)), 300, 16, ORANGE, a, 2, 300, 440)


def frame(t, k):
    c = Canvas(METAL)
    panel(c)
    g1, g2 = levels(t)
    inv = t >= s(1) - 0.3
    i = max([j for j in range(len(T)) if t >= s(j) - 0.3] or [0])
    ph = (t * 0.7) % 1
    vu(c, 85, 510, g1 * (0.72 + 0.05 * math.sin(t * 13)), "VU")
    vu(c, 215, 510, g2 * (0.72 + 0.05 * math.sin(t * 11)), "VU")
    button(c, 60, 610, "ON", g1 > 0.05, (120, 220, 120))
    button(c, 240, 610, "Ø", inv, ORANGE)
    fader(c, 85, g1)
    fader(c, 215, g2)
    yc1, yc2 = 200, 340
    if i <= 3:
        # opening: the scope beam sweeps across in the first 0.7 s with a large preview wave, then settles
        sweep = eout(t, 0.0, 0.7)
        pre = 0.75 * (1 - ss(t, 0.9, e(0)))
        trace(c, lambda u: hum_wave(u * 1.6 + ph), yc1, 44 * max(g1, 0.18, pre), BLUE,
              a=1.0 if t < e(0) else max(g1, 0.35), upto=sweep)
        if t < 0.75:
            c.circle(SC[0] + 6 + (SC[2] - SC[0] - 12) * sweep, yc1, 10, fill=BLUE, a=0.5 * (1 - ss(t, 0.6, 0.75)))
        if inv:
            trace(c, lambda u: -hum_wave(u * 1.6 + ph), yc1, 44 * max(g2, 0.18), ORANGE,
                  a=ss(t, s(1) - 0.2, s(1) + 0.4) * max(g2, 0.45))
        sm = g1 - g2
        trace(c, lambda u: hum_wave(u * 1.6 + ph) * sm, yc2, 44, WHITE, a=0.9)
        c.text(40, 140, "CH 1", 12, "inter-b", BLUE, anchor="lm")
        c.text(40, 158, "CH 2 flipped", 12, "inter-b", ORANGE, a=1.0 if inv else 0.0, anchor="lm")
        c.text(40, 300, "SUM", 12, "inter-b", WHITE, anchor="lm")
    elif i == 4:
        headphone(c, t, ss(t, s(4) - 0.3, s(4) + 0.3))
    else:
        a = ss(t, s(5) - 0.3, s(5) + 0.3)
        trace(c, lambda u: np.sin(2 * np.pi * (u * 1.5 + ph)), yc1, 40, BLUE, a)
        trace(c, lambda u: -np.sin(2 * np.pi * (u * 1.5 + ph)), yc1, 40, ORANGE, a * 0.6, 2)
        hb = ss(t, s(5) + 2.2, s(5) + 2.8)
        trace(c, lambda u: np.sin(2 * np.pi * (u * 16 + ph * 9)), yc2, 32, BLUE, hb, 1.6)
        trace(c, lambda u: -np.sin(2 * np.pi * (u * 16 + ph * 9) + 0.9), yc2, 32, ORANGE, hb * 0.6, 1.6)
        c.text(40, 140, "LOW: cancelled", 14, "inter-b", PHOS, a=a, anchor="lm")
        c.text(40, 284, "HIGH: blocked by the cushion", 14, "inter-b", PHOS, a=hb, anchor="lm")
    # master: SILENT lamp and meter
    lamp = ss(t, e(2) + 1.8, e(2) + 2.2) * (1 - ss(t, s(4) + 0.2, s(4) + 0.6))
    c.circle(340, 520, 13, fill=(255, 60, 50) if lamp > 0.5 else (90, 30, 30))
    if lamp > 0.5:
        c.circle(340, 520, 22, fill=(255, 60, 50), a=0.3)
    c.text(340, 546, "SILENT", 11, "inter-b", (220, 220, 224))
    vu(c, 340, 620, max(0, g1 - g2) * (0.72 + 0.05 * math.sin(t * 9)), "MASTER")
    labels = ["1 · THE HUM", "2 · FLIPPED", "3 · BOTH", "destructive interference", "mic > flip > speaker",
              "best on steady, low sounds", "headphones on"]
    dymo(c, 240, 82, labels[i], ss(t, s(i) - 0.3, s(i) + 0.1) if i else 1.0, 17)
    if i <= 2 and e(i) - 0.1 < t < s(i + 1):
        c.text(240, 404, "listen", 15, "inter-sb", (255, 210, 120), a=0.6 + 0.4 * math.sin(t * 6))
    end = ss(t, D[0] - 1.2, D[0] - 0.8)
    if end > 0:
        c.rect(0, 0, 480, 854, fill=(12, 16, 24), a=0.88 * end)
        brand.stamp(c, 240, 380, 84 * (0.9 + 0.1 * end), a=end)
        c.text(240, 450, "UMBRIQ", 26, "disp-b", (246, 240, 226), a=end)
    return c.out()


def score(sc, T_, dur):
    import nk.music as M_
    SR = M_.SR
    # quiet music only after the demos, so nothing masks the hum or the silence
    M_.progression(sc, ["Em7", "Cmaj7", "G", "D"], 80, T_[4][0] - 0.3, dur, style="ambient", octave=3, seed=69)
    sc.fade(0.0, 1.2)
    t = np.arange(int(dur * SR)) / SR
    hum = sum(a * np.sin(2 * np.pi * HUM_F * n * t) for n, a in HARM) / 1.6
    g = np.array([levels(x) for x in np.arange(0, dur, 0.005)])
    g1 = np.interp(t, np.arange(len(g)) * 0.005, g[:, 0])
    g2 = np.interp(t, np.arange(len(g)) * 0.005, g[:, 1])
    with sc.on("proof"):                 # the demonstration itself: never ducked, never filtered
        sc.add(0.0, (hum * g1 - hum * g2).astype(np.float32), gain=0.35)


if __name__ == "__main__":
    from nk.build import run
    run(sys.modules[__name__])
