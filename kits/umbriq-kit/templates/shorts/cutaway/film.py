"""TEMPLATE: a working cross-section, to scale (nk/cutaway.py). One drawing in metres holds a person, a pump and
27 metres of borehole. The camera goes from the whole thing to a valve the size of a coin, and one number (how many
strokes she has made) moves the handle, rod, piston, both valves, the water and the counter.

To explain another object: fill in dossier.md first, then replace the geometry, motion(), the artwork, VIEWS and LINES.
Method and checklist: references/cutaway.md
    python film.py [speak|voice|sheet|film|qa]
"""
import math
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(next(d for d in HERE.parents if (d/'nk/core.py').exists())))
from nk import cutaway as X
from nk.core import clamp
from nk.cutouts import ease
from nk.history import score                # noqa: F401  the build reads it: empty until this film needs a sound

SLUG, TITLE = "template-cutaway", "The Pump Is 27 Metres Down"
LINES = [
    "This is only the handle. The pump itself is 27 metres under her feet.",
    "One thin steel rod runs all the way down, inside a pipe that is already full of water.",
    "She pushes the handle down, and the rod pulls the piston up. The water above it has to rise, "
    "and the bottom valve opens to let more in.",
    "She lets the handle up, and the piston sinks. The bottom valve shuts, and water slips up through the piston.",
    "Each stroke moves about 0.4 litres. When water goes in at the bottom, the same amount comes out at the top.",
]
KEYS = (0, .13, .29, .55, .76, 1)          # where each line starts on the film's 0..1 clock
LABEL, CREDIT = "Working cross-section", "Drawn to scale from published pump dimensions"
FULL_FRAME, SECONDS = True, 28             # for silent previews: no footer (labels are tied to the drawing), running time
QA_WORDS = ("borehole",)
LOOK = "ink"                               # or "blueprint", or your own X.Look(...)

# ------------------------------------------------------------- dossier numbers, in metres (see dossier.md)
STROKE, BORE, RISER_ID, RISER_OD, ROD = .125, .0635, .036, .0424, .012
SLAB, PIVOT, QUAD, HANDLE = .14, (.14, 1.30), .14, 1.12      # slab top, fulcrum, quadrant radius, long arm
SEAT = -27.20                              # foot valve seat
LOW = SEAT + .10                           # underside of the piston at the bottom of its stroke
TOP = SEAT + .44                           # top of the cylinder
PAIL = (-.43, .125, .150, .28)             # bucket: centre, half-width at the bottom and top, height (about 17 litres)
HOLE, WATER, BOTTOM = .125, -14.0, -30.6   # borehole diameter, standing water level, bottom of the hole
LITRES = math.pi / 4 * BORE ** 2 * STROKE * 1000
SWING = math.degrees(STROKE / QUAD)        # the chain leaves the quadrant on its axis, so stroke = radius x angle
UP = 17.                                   # handle angle above level at the top of its travel
GRIPS = (HANDLE - .04, HANDLE - .13)


def motion(n):
    """Everything that moves, from one number: strokes made so far. The first half of each stroke lifts."""
    f, whole = n % 1., math.floor(n)
    s = STROKE * (.5 - .5 * math.cos(math.tau * f))
    v = math.sin(math.tau * f)                               # piston speed, positive upwards
    turn = UP - math.degrees(s / QUAD)                       # handle goes down as the rod comes up
    a = math.radians(turn)
    grip = [(PIVOT[0] + g * math.cos(a) - .022 * math.sin(a), PIVOT[1] + g * math.sin(a) + .022 * math.cos(a)) for g in GRIPS]
    lifted = whole + (s / STROKE if f < .5 else 1.)
    return dict(n=n, stroke=s, speed=v, turn=turn, near=grip[0], far=grip[1],
                chain=(PIVOT[0] - QUAD, .98 + s), piston=(0., LOW + s), pivot=PIVOT,
                foot=clamp(v * 5) * .010, plunger=clamp(-v * 5) * .008,
                litres=lifted * LITRES, risen=lifted * LITRES / 1000 / (math.pi / 4 * (RISER_ID ** 2 - ROD ** 2)))


LIMITS = [("stroke", 0, STROKE), ("turn", UP - SWING, UP), ("foot", 0, .010), ("plunger", 0, .008)]
PROBLEMS = X.verify(motion, rods=[("chain", "piston", .98 - LOW), ("pivot", "near", math.dist(PIVOT, motion(0)["near"]))], within=LIMITS)
if PROBLEMS:
    raise SystemExit("mechanism: " + " | ".join(PROBLEMS))

strokes = X.Track((0, 0), (.13, 3), (.27, 5), (.31, 5), (.525, 5.5), (.565, 5.5), (.735, 6), (.77, 6), (1, 12.))
HANDS, HEAD = (-.66, .1, 1.86, 2.0), (-.74, -.3, 2.0, 2.0)
WHOLE = (-5.6, -31.4, 12.4, 3.6)           # off centre: labels need room on the right, clear of the Shorts buttons
PUMP, CLOSER = (-.155, SEAT - .16, .155, TOP + .05), (-.148, SEAT - .13, .148, TOP + .04)
route = X.Route((0, .01, HANDS), (.10, .125, HEAD), (.198, .262, WHOLE), (.325, .33, PUMP), (.77, .775, CLOSER), (.94, 1, HEAD))
scene = X.Scene(LOOK)

BLUE, DEEP, PAINT, IRON = "#7fb4c4", "#5f9db3", "#5f8a7c", "#7c8288"


# ------------------------------------------------------------- still artwork: drawn once, finer as you get closer
@scene.still()
def sky_and_distance(p):
    if not p.sees(-60, 0, 60, 9):
        return
    for x, y, w in ((-7.4, 5.0, 1.0), (3.2, 6.4, 1.25), (11, 5.0, .9), (-14, 6.3, 1.1)):
        for dx, dy, r in ((-1.5, 0, .34), (-.7, .2, .5), (.15, .3, .62), (1., .12, .46), (1.7, -.02, .3), (.1, -.06, .34)):
            p.fill([(x + w * (dx + r * 1.5 * math.cos(a)), y + w * max(dy + r * .8 * math.sin(a), -.2)) for a in [k * math.tau / 24 for k in range(24)]],
                   "#fffdf6", None, pool=False)
    hill = [(x, 1.1 + .55 * math.sin(x * .19 + 1) + .22 * math.sin(x * .53)) for x in range(-40, 41)]
    p.fill([(-40, -.1)] + hill + [(40, -.1)], "#c9d0b4", None)
    tree(p, -5.4, 4.1, 1.5)
    tree(p, 6.9, 3.2, 1.15)
    house(p, 4.1)
    for x, h, c, k, sk in ((-2.5, 1.12, "#d9a53f", "#6d7b54", "#8d5f41"), (-3.3, 1.58, "#5c86a3", "#7a4f4a", "#a9714b"), (-4.0, 1.7, "#8c9b58", "#4b4a55", "#8d5f41")):
        X.person(p, x, 0, h, 1, shirt=c, legs=k, skin=sk, step=.09)      # neighbours waiting their turn, at true height


def tree(p, x, h, r):
    p.fill([(x - .13, -.05), (x - .07, h * .6), (x - .3, h * .78), (x - .2, h * .8), (x, h * .68), (x + .22, h * .84), (x + .3, h * .8),
            (x + .08, h * .58), (x + .15, -.05)], "#8a6a4c", "fine")
    for dx, dy, k in ((-.62, .0, .78), (.6, .06, .8), (0, .42, .95), (-.05, -.12, .8)):
        p.fill([(x + dx * r + k * r * .8 * math.cos(a) * (1 + .09 * math.sin(7 * a + dx)), h * .92 + dy * r + k * r * .6 * math.sin(a) * (1 + .09 * math.cos(6 * a)))
                for a in [q * math.tau / 34 for q in range(34)]], "#8fa66a", "fine")
    for k in range(5):                                      # roots, where the cut passes the trunk
        s = k / 4 - .5
        p.line([(x + s * .2, 0), (x + s * 1.3, -.5 - .2 * (k % 2)), (x + s * 2.6, -.85 - .5 * (k % 3))], "fine", "#7a5c40")


def house(p, x):
    p.rect(x, 0, x + 2.1, 1.95, "#e7d3b0", "fine")
    p.fill([(x - .25, 1.9), (x + 1.05, 2.75), (x + 2.35, 1.9)], "#b8674a", "obj")
    p.rect(x + .3, 0, x + .85, 1.5, "#6f8f94", "fine")
    p.rect(x + 1.25, .8, x + 1.75, 1.35, "#8d8a78", "fine")


LAYERS = [(0, "topsoil"), (-.55, "clay"), (-5.2, "gravel"), (-7.0, "softrock"), (-11.4, "rock"), (-60, None)]


@scene.still()
def ground(p):
    for k, ((y1, kind), (y0, _)) in enumerate(zip(LAYERS, LAYERS[1:])):
        if not p.sees(-60, y0 - .5, 60, y1 + .5):
            continue
        edge = lambda y, i: [(x * .5, y + (0 if i == 0 else .16 * math.sin(x * .21 + i) + .09 * math.sin(x * .63 + i * 2)))
                             for x in range(-120, 121)]
        p.cut(edge(y1, k) + edge(y0, k + 1)[::-1], kind, "fine" if k else "obj")
    # water stands in the cracks of the rock, not in one lake
    for y, slope, x0, x1 in CRACKS:
        pts = [(x, y + slope * x + .12 * math.sin(x * 1.3 + y) + .05 * math.sin(x * 3.1)) for x in [x0 + (x1 - x0) * i / 46 for i in range(47)]]
        w = p.thick(.016, 1.1)
        p.fill([(x, v + w) for x, v in pts] + [(x, v - w) for x, v in pts[::-1]], BLUE if y < WATER else "#84796f", "hair")
    if p.sees(-60, -.2, 60, .5):
        for i in range(-240, 240):                          # grass, denser than it is regular
            x = i * .085 + .05 * math.sin(i * 7.7)
            if abs(x + .1) > 1.12 and p.zoom > 26:
                q = .05 + .05 * abs(math.sin(i * 3.1))
                p.line([(x, 0), (x + .02 * math.sin(i), q)], "hair", "#6f8450")


CRACKS = [(-12.6, .05, .07, 11), (-12.9, -.04, -9, -.07), (-16.6, -.06, -12, -.07), (-19.3, .07, .07, 13), (-22.4, -.05, .07, 9),
          (-23.1, .05, -13, -.07), (-26.2, -.08, -10, -.07), (-27.9, .06, .07, 12), (-29.4, .04, -12, -.07)]


@scene.still(box=(-.4, BOTTOM - .3, .4, .4))
def borehole(p):
    r = p.thick(HOLE / 2, 5.2)
    thin = "hair" if p.zoom < 60 else "obj"
    p.fill([(-r, BOTTOM)] + [(-r * (1 + .05 * math.sin(i * 2.1)), BOTTOM + (SLAB - .02 - BOTTOM) * i / 60) for i in range(61)]
           + [(r * (1 + .05 * math.sin(i * 1.7)), SLAB - .02 + (BOTTOM - SLAB + .02) * i / 60) for i in range(61)], "#efe6d2", thin)
    p.rect(-r, BOTTOM, r, WATER, BLUE, None)
    p.line([(-r, WATER), (r, WATER)], "fine", "#2f6f88")
    case = p.thick(.006, .8)                                # casing holds back the loose ground and stops in hard rock
    for s in (-1, 1):
        p.cut([(s * r, -11.9), (s * (r - case), -11.9), (s * (r - case), SLAB - .02), (s * r, SLAB - .02)], "plastic", "hair" if p.zoom < 60 else "fine")


def riser(p, wide=2.9):
    """Half-widths of the rising main and its bore. From far away they keep a visible minimum."""
    ro = p.thick(RISER_OD / 2, wide)
    return ro, ro * RISER_ID / RISER_OD


@scene.still(box=(-.4, SEAT, .4, .7))
def rising_main(p):
    ro, ri = riser(p)
    if p.zoom < 60:
        p.rect(-ro, TOP, ro, .55, "#d5dadb", "hair")
    p.rect(-ri * (.72 if p.zoom < 60 else 1), TOP, ri * (.72 if p.zoom < 60 else 1), .58, DEEP, None)
    if p.zoom < 60:
        return
    for s in (-1, 1):
        p.cut([(s * ri, TOP), (s * ro, TOP), (s * ro, .55), (s * ri, .55)], "steel", "fine" if p.zoom < 200 else "obj")
    for k in range(1, 9):                                   # a coupling every three metres
        y = .55 - 3 * k
        if p.zoom > 8 and p.sees(-.05, y - .1, .05, y + .1):
            rc = ro * 1.26
            for s in (-1, 1):
                p.cut([(s * ro, y - .035), (s * rc, y - .035), (s * rc, y + .035), (s * ro, y + .035)], "castiron", "fine")


@scene.still(box=(-.2, SEAT - .5, .2, TOP + .2))
def cylinder(p):
    r, wall = BORE / 2, .0065
    R = p.thick(r + wall, 4.4)
    if p.zoom < 60:
        p.rect(-R, SEAT - .12, R, TOP + .05, "#c08a3c", "fine")
        return
    p.rect(-r, SEAT, r, TOP, DEEP, None)
    for s in (-1, 1):
        p.cut([(s * r, SEAT - .01), (s * (r + .002), SEAT - .01), (s * (r + .002), TOP), (s * r, TOP)], "brass", "fine")
        p.cut([(s * (r + .002), SEAT - .01), (s * (r + wall), SEAT - .01), (s * (r + wall), TOP), (s * (r + .002), TOP)], "castiron")
        # top cap narrows the cylinder to the rising main
        ro, ri = RISER_OD / 2, RISER_ID / 2
        p.cut([(s * ri, TOP + .012), (s * ro, TOP + .012), (s * ro, TOP + .05), (s * (ro + .007), TOP + .05), (s * (ro + .007), TOP + .03),
               (s * (r + wall + .006), TOP + .012), (s * (r + wall + .006), TOP - .05), (s * (r + wall), TOP - .05), (s * (r + wall), TOP), (s * ri, TOP)], "castiron")
        # bottom cap carries the valve seat: a ledge with a round opening
        p.cut([(s * .017, SEAT), (s * r, SEAT), (s * (r + wall), SEAT), (s * (r + wall), SEAT + .04), (s * (r + wall + .006), SEAT + .04),
               (s * (r + wall + .006), SEAT - .03), (s * .026, SEAT - .05), (s * .026, SEAT - .09), (s * .0205, SEAT - .09), (s * .0205, SEAT - .018),
               (s * .017, SEAT - .012)], "castiron")
    p.rect(-.0205, SEAT - .26, .0205, SEAT - .012, BLUE, None)
    for s in (-1, 1):                                       # strainer pipe
        p.cut([(s * .0205, SEAT - .26), (s * .0235, SEAT - .26), (s * .0235, SEAT - .09), (s * .0205, SEAT - .09)], "plastic", "fine")
        for k in range(8):
            y = SEAT - .115 - k * .018
            p.line([(s * .0198, y), (s * .0242, y)], 1.6, BLUE)
    if p.zoom > 400:
        for s in (-1, 1):
            for k in range(6):
                y = TOP - .046 + k * .0085
                p.line([(s * (r + wall), y), (s * (r + wall + .0028), y + .004)], "hair")


@scene.still(box=(-.75, -.6, .75, 1.0))
def stand(p):
    """Concrete slab, pedestal, water tank and spout, all opened down the middle."""
    for s in (-1, 1):
        p.cut([(s * .078, -.5), (s * .16, -.5), (s * .16, 0), (s * 1.06, 0), (s * 1.06, SLAB), (s * .078, SLAB)], "concrete")
        p.cut([(s * .07, -.35), (s * .078, -.35), (s * .078, .56), (s * .07, .56)], "steel", "fine")   # pedestal
    p.cut([(-.10, .545), (.10, .545), (.10, .56), (-.10, .56)], "steel", "fine")
    p.cut([(-.0212, .53), (.0212, .53), (.0212, .575), (-.0212, .575)], "castiron", "fine")
    p.fill([(-.09, .617), (-.40, .572), (-.425, .55), (-.412, .60), (-.40, .664), (-.09, .708)], "#efe6d2", None)
    p.fill([(-.09, .625), (-.40, .58), (-.427, .55), (-.418, .60), (-.39, .612), (-.09, .69)], DEEP, None)
    p.rect(-.095, .56, .095, .86, "#efe6d2", None)
    p.rect(-.095, .56, .095, .695, DEEP, None)
    for s in (-1, 1):
        y = .70 if s < 0 else .56                           # the spout leaves on the left
        p.cut([(s * .095, y), (s * .1, y), (s * .1, .86), (s * .095, .86)], "steel", "fine")
    p.cut([(-.095, .56), (-.095, .625), (-.1, .625), (-.1, .56)], "steel", "fine")
    p.cut([(-.1, .625), (-.40, .58), (-.428, .548), (-.438, .553), (-.404, .571), (-.1, .616)], "steel", "fine")      # spout, opened lengthways
    p.cut([(-.1, .70), (-.395, .657), (-.415, .60), (-.424, .603), (-.402, .666), (-.1, .709)], "steel", "fine")
    p.rect(-RISER_ID / 2, .5, RISER_ID / 2, .576, DEEP, None)


@scene.still(box=(-.3, .8, .4, 1.6))
def head_open(p):
    """The head box opened: the quadrant and chain work inside it."""
    p.fill([(-.10, .86), (.2, .86), (.24, 1.0), (.24, 1.46), (-.09, 1.46), (-.10, 1.3)], "#ddd2bb", None)
    for P in ([(-.10, .86), (-.092, .86), (-.082, 1.45), (-.09, 1.46), (-.10, 1.3)], [(-.09, 1.45), (.24, 1.45), (.24, 1.462), (-.09, 1.462)],
              [(-.10, .852), (.2, .852), (.2, .864), (-.10, .864)]):
        p.cut(P, "steel", "fine")


@scene.still(box=(-1.0, 0, -.1, .7))
def bucket_back(p):
    x, lo, hi, h = PAIL
    p.fill([(x - lo, SLAB), (x + lo, SLAB), (x + hi, SLAB + h), (x - hi, SLAB + h)], "#d8dcd8", "fine")


@scene.still(box=(-.3, -.1, .4, 1.6), front=True)
def outside(p):
    """The closed pump, painted. It fades to show the works, so the viewer meets the real object first."""
    p.tube(-.08, SLAB, .08, .56, PAINT)
    p.rect(-.115, .54, .115, .562, PAINT)
    p.tube(-.102, .562, .102, .852, PAINT)
    p.rect(-.125, .85, .215, .87, PAINT)
    p.fill([(-.105, .87), (.2, .87), (.245, 1.0), (.245, 1.19), (-.095, 1.19), (-.105, 1.1)], PAINT)
    p.fill([(-.097, 1.19), (.245, 1.19), (.245, 1.465), (-.092, 1.465)], PAINT)
    p.shade([(.12, .87), (.2, .87), (.245, 1.0), (.245, 1.465), (.15, 1.465)], .16)
    p.fill([(-.09, .615), (-.40, .57), (-.432, .54), (-.425, .618), (-.405, .672), (-.09, .712)], PAINT)
    for x, y in ((-.105, .86), (.2, .86), (-.1, .551), (.1, .551), (0, .551)):
        p.circle(x, y, .009, "#cfd3cf", "hair")
    p.circle(*PIVOT, .022, "#cfd3cf", "fine")


# ------------------------------------------------------------- rigid pieces: inked once, then only moved
@scene.piece("handle", (-.2, -.2, HANDLE + .05, .2))
def handle(p):
    p.fill(X.arc(0, 0, QUAD, 112, 248, 26) + [(-.03, -.035), (.03, -.02), (.03, .03)], "#a9b0b2", "obj")
    p.line(X.arc(0, 0, QUAD - .018, 116, 244, 20), "fine")
    p.fill([(-.05, -.02), (.3, -.019), (HANDLE, -.016), (HANDLE + .012, 0), (HANDLE, .016), (.3, .019), (-.05, .02)], "#9aa2a5", "obj")
    p.shade([(-.05, -.02), (HANDLE, -.016), (HANDLE, -.004), (-.05, -.006)], .22)
    p.circle(0, 0, .034, "#c7cccb", "obj")
    p.circle(0, 0, .014, "#6b7176", "fine")


@scene.piece("piston", (-.036, -.012, .036, .13))
def piston(p):
    """Section through the plunger: two cup seals on a cage with open ports below its own small valve."""
    r = BORE / 2
    for s in (-1, 1):
        p.cut([(s * .013, 0), (s * .0255, 0), (s * .0255, .014), (s * .0175, .022), (s * .0175, .032), (s * .013, .032)], "brass", "obj")
        for y in (.014, .038):                              # rubber cups, lips turned up so water presses them outwards
            p.cut([(s * .0175, y), (s * (r - .0006), y), (s * (r - .0004), y + .021), (s * (r - .0035), y + .021), (s * (r - .0055), y + .0062),
                   (s * .0175, y + .0062)], "rubber", "obj")
        p.cut([(s * .0175, .0202), (s * .0262, .0202), (s * .0262, .038), (s * .0175, .038)], "brass", "fine")
        p.cut([(s * .0175, .0442), (s * .0245, .0442), (s * .0245, .060), (s * .0175, .060)], "brass", "fine")
        p.cut([(s * .006, .100), (s * .0125, .096), (s * .0125, .104), (s * .006, .113)], "brass", "obj")        # yoke on the rod
    for s in (-1, 1):                                       # ribs stand behind the cut, water passes between them
        p.fill([(s * .0185, .060), (s * .0215, .060), (s * .0215, .082), (s * .0125, .104), (s * .0125, .096), (s * .0185, .080)], "#e6cf94", "fine")


def poppet(p):
    p.cut([(-.0165, .0), (.0165, .0), (.0165, .0065), (.005, .0085), (.005, .02), (-.005, .02), (-.005, .0085), (-.0165, .0065)], "brass", "obj")
    p.cut([(-.0155, -.0035), (.0155, -.0035), (.0165, 0), (-.0165, 0)], "rubber", "fine")
    p.cut([(-.0035, -.026), (.0035, -.026), (.0035, -.0035), (-.0035, -.0035)], "brass", "fine")


scene.piece("poppet", (-.02, -.03, .02, .025))(poppet)


@scene.piece("foot", (-.026, -.04, .026, .03))
def foot(p):
    p.cut([(-.0235, .0), (.0235, .0), (.0235, .0075), (.006, .010), (.006, .026), (-.006, .026), (-.006, .010), (-.0235, .0075)], "brass", "obj")
    p.cut([(-.0225, -.004), (.0225, -.004), (.0235, 0), (-.0235, 0)], "rubber", "fine")
    for x in (-.0125, .0125):
        p.cut([(x - .0016, -.032), (x + .0016, -.032), (x + .0016, -.004), (x - .0016, -.004)], "brass", "fine")


# ------------------------------------------------------------- live: one state, no running totals
@scene.live
def water(p, s):
    ro, ri = riser(p)
    risen = s["risen"]
    if p.sees(-.1, TOP, .1, .55):
        wide = p.zoom < 60
        gap = max(.22, 26 / p.zoom)
        for lane in ((0.,) if wide else (-.6 * ri, .62 * ri)):
            p.flow([(lane, TOP + .02), (lane, .52)], risen, gap, .4, "#f3fbfc", "obj" if wide else "fine", .95)
    if p.zoom > 200 and p.sees(-.1, SEAT - .3, .1, TOP):
        y = s["piston"][1]
        up, f = s["stroke"], s["n"] % 1
        lift = s["n"] // 1 * STROKE + (up if f < .5 else STROKE)       # water above the piston only ever rises with it
        for x in (-.025, -.0125, .0125, .025):
            p.flow([(x, y + .125), (x, TOP - .004)], lift, .045, .42, "#f3fbfc", "obj", .9)
        drawn = lift * (BORE / .034) ** 2
        for x in (-.011, 0, .011):
            p.flow([(x, SEAT - .25), (x, SEAT - .045)], drawn, .06, .42, "#f3fbfc", "obj", .9)
        for d in (-1, 1):                                   # in past the foot valve, then round it
            p.flow([(d * .012, SEAT - .04), (d * .0215, SEAT + .002), (d * .0285, SEAT + .012), (d * .026, SEAT + .05), (d * .019, y - .004)],
                   lift * 1.6, .034, .46, "#f3fbfc", "obj", 1. if s["foot"] > .001 else 0)
            down = s["n"] // 1 * STROKE + (STROKE - up if f >= .5 else 0)      # travel of every sinking half so far
            p.flow([(d * .006, y - .03), (d * .0085, y + .03), (d * .0182, y + .0395), (d * .0182, y + .058), (d * .03, y + .092), (d * .022, y + .125)],
                   down * 3, .03, .46, "#f3fbfc", "obj", 1. if s["plunger"] > .001 else 0)


@scene.live
def pump_works(p, s):
    y = s["piston"][1]
    half = p.thick(ROD / 2, .55)
    p.rect(-half, y + .108, half, .92 + s["stroke"], "#aeb6b9", "fine" if p.zoom > 60 else None)
    if p.zoom > 200:
        for k in range(0, 10):                              # rod couplers, offset from the pipe couplings
            yy = y + .62 + 3 * k
            if p.sees(-.02, yy, .02, yy + .05):
                p.rect(-.0105, yy, .0105, yy + .045, "#c6cccc", "fine")
    if p.sees(-.1, SEAT - .1, .1, TOP) and p.zoom > 60:
        p.place("foot", 0, SEAT + .004 + s["foot"])
        p.place("piston", 0, y)
        p.place("poppet", 0, y + .0355 + s["plunger"])
    if p.sees(-.2, .8, .5, 1.6):
        p.line([(0, .92 + s["stroke"]), (0, PIVOT[1])], 1.5, "#4b5257")      # chain, always straight above the rod
        n = int(p.zoom > 90) * 9
        for k in range(n):
            p.circle(0, .94 + s["stroke"] + k * .042, .010, "#b9bfc0", "fine")


@scene.live
def bucket(p, s):
    if not p.sees(-1, 0, 0, 1):
        return
    c, lo, hi, h = PAIL
    full = .05 + s["litres"] / 1000 / (math.pi * ((lo + hi) / 2) ** 2)      # the real rise for the litres really pumped
    flow = .25 + .75 * clamp(s["speed"]) if s["n"] > .1 else clamp(s["n"] * 4)
    w = .014 + .020 * flow
    y0 = SLAB + full
    x = -.44
    t = s["n"]
    drop = [(x - .004 - .075 * q, .545 - (.545 - y0) * q * q) for q in [k / 9 for k in range(10)]]
    p.fill([(a + w * (1 - .25 * k / 9), b) for k, (a, b) in enumerate(drop)] + [(a - w * (1 - .25 * k / 9), b) for k, (a, b) in enumerate(drop)][::-1],
           BLUE, "hair", .96)
    p.flow(drop, t * .9, .12, .5, "#f6fdfd", "fine", .9)
    r = lo + (hi - lo) * full / h
    p.fill([(c - lo, SLAB + .004), (c + lo, SLAB + .004), (c + r, y0), (c - r, y0)], BLUE, None, .93)
    top = [(c + r * (k / 10 - 1), y0 + .006 * flow * math.sin(k * 1.7 + t * 25)) for k in range(21)]
    p.line(top, "fine", "#2f6f88")
    for k in range(4):
        q = (t * 3.1 + k * .27) % 1
        p.circle(-.512 + (k - 1.5) * .02, y0 + .05 * flow * math.sin(q * math.pi), .006, "#f6fdfd", "hair", a=.9)
    p.fill([(c - lo, SLAB), (c + lo, SLAB), (c + hi, SLAB + h), (c - hi, SLAB + h)], "#c5cac6", None, .22, pool=False)
    p.line([(c - hi, SLAB + h), (c - lo, SLAB), (c + lo, SLAB), (c + hi, SLAB + h)], "obj")


@scene.live
def her(p, s):
    if not p.sees(0, 0, 2.4, 2):
        return
    q = s["stroke"] / STROKE
    place_handle = lambda: p.place("handle", *PIVOT, s["turn"])
    X.person(p, 1.58 - .03 * q, 0, 1.64, -1, hands=(s["near"], s["far"]), lean=8 + 22 * q, dip=.014 + .04 * q, step=.17,
             shirt="#b9573f", legs="#4f6784", skin="#9a6444", hair="#2b211e", scarf="#d8a13e", skirt=True, between=place_handle)


# ------------------------------------------------------------- the film
def state(u):
    return motion(strokes(u))


def cover(u):
    return 1 - ease(u, .075, .12)


def draw(size, u, t):
    return scene.draw(size, route.at(u, size), state(u), cover(u))


def overlay(c, u):
    """Lettering only. Every point is taken from the same motion() the picture uses."""
    size = (c.w, c.h)
    v, s = route.at(u, size), state(u)
    show = lambda a, b, d=.018: ease(u, a, a + d) * (1 - ease(u, b - d * .6, b))
    note = lambda at, text, by, a, b, **k: X.label(c, v, at, text, by, show(a, b), LOOK, **k)
    tall = c.h > c.w
    if show(.196, .264):                                    # once the camera has arrived
        a = show(.196, .264)
        X.ruler(c, v, -1.3, 0, -30, 10, LOOK, a)
        note((0, -8.2), "the rod, inside the pipe", (40, 0), .199, .264)
        note((.05, WATER), "water stands at 14 m", (40, 0), .204, .264)
        note((0, SEAT + .2), "the pump, 27 m down", (40, -8), .209, .264, size=18)
    y = s["piston"][1]
    r = BORE / 2
    note((r * .55, y + .03), "piston", (92 if tall else 120, -34), .335, .77, size=21)
    note((-.0225, SEAT + .008 + s["foot"]), "bottom valve", (-74 if tall else -120, 24), .345, .77, size=19)
    note((-.013, y + .040 + s["plunger"]), "valve in\nthe piston", (-84 if tall else -120, 34), .56, .77, size=19)
    if show(.32, .80):
        a = show(.32, .80)
        k = 26 if tall else 52
        words = ("PISTON RISES" if s["speed"] > .02 else "PISTON SINKS" if s["speed"] < -.02
                 else "AT THE TOP" if s["stroke"] > STROKE / 2 else "AT THE BOTTOM")
        c.text(k, 96 if tall else 52, words, 19, "inter-b", scene.look.note, a=a, anchor="lm")
        c.text(k, 119 if tall else 75, "slow motion", 14, "inter-m", scene.look.note, a=a, anchor="lm")
    if show(.94, 1.01):
        a = show(.94, 1.01)
        k = 34 if tall else 52
        c.text(k, 110 if tall else 62, f"{s['litres'] - motion(6)['litres']:.1f} litres", 38, "inter-b", scene.look.note, a=a, anchor="lm")
        c.text(k, 143 if tall else 95, f"{LITRES:.1f} litres a stroke", 16, "inter-m", scene.look.accent, a=a, anchor="lm")
    X.scale_bar(c, v, 34 if tall else 52, 664 if tall else 428, LOOK, a=.95 * (1 - show(.196, .264)))      # the ruler has the job there


study = X.Film(draw, overlay, KEYS, LOOK)
setup, frame, SHEET = study.setup, study.frame, study.sheet
if __name__ == "__main__":
    from nk.build import run
    run(sys.modules[__name__])
