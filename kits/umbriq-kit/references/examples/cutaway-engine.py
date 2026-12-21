"""The smallest complete cutaway: a steam engine from one number, turns of the wheel.

    python3 references/examples/cutaway-engine.py engine.png [turns]

Sizes are invented for the exercise. For a real engine, take them from a dossier.
"""
import math
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from nk import cutaway as X

CRANK, ROD, BORE = .15, .62, .22                            # metres
scene = X.Scene("ink")


def motion(turns):
    pin, cross = X.crank_slider(turns * 360, CRANK, ROD, at=(0, 0), axis=180)
    return dict(turns=turns, wheel=(0, 0), pin=pin, cross=cross, piston=cross[0] - .50)


PROBLEMS = X.verify(motion, rods=[("pin", "cross", ROD), ("wheel", "pin", CRANK)], within=[("piston", -1.31, -.95)])


@scene.still()                                              # never moves: inked once, then reused
def frame(p):
    r = BORE / 2
    p.cut([(-1.5, -.62), (.6, -.62), (.6, -.5), (-1.5, -.5)], "castiron")
    p.rect(-1.36, -r, -.94, r, "#e9dcc0", None)
    for s in (-1, 1):
        p.cut([(-1.4, s * r), (-.9, s * r), (-.9, s * (r + .035)), (-1.4, s * (r + .035))], "castiron")
        p.cut([(-.94, s * .02), (-.9, s * .02), (-.9, s * r), (-.94, s * r)], "castiron")
    p.cut([(-1.4, -r), (-1.36, -r), (-1.36, r), (-1.4, r)], "castiron")
    p.cut([(-1.3, -.5), (-1.0, -.5), (-1.05, -r - .035), (-1.25, -r - .035)], "castiron")
    p.cut([(-.09, -.5), (.09, -.5), (.05, 0), (-.05, 0)], "castiron")


@scene.piece("wheel", (-.47, -.47, .47, .47))               # rigid: inked once, then turned
def wheel(p):
    p.circle(0, 0, .45, "#7c8288")
    p.circle(0, 0, .39, "#f1e6cd")
    for k in range(6):
        with p.at(0, 0, k * 60):
            p.rect(0, -.016, .395, .016, "#7c8288", "fine")
    p.circle(0, 0, .07, "#9aa2a5")


@scene.piece("rod", (-.07, -.07, ROD + .07, .07))           # origin at the crank pin
def rod(p):
    p.fill([(0, -.03), (ROD, -.018), (ROD, .018), (0, .03)], "#b9bfc0")
    p.circle(0, 0, .05, "#d3a94c")
    p.circle(ROD, 0, .035, "#d3a94c")


@scene.live                                                 # placement and steam, from the one state
def moving(p, s):
    r, x = BORE / 2, s["piston"]
    p.rect(-1.36, -r, x - .05, r, "#e8b27a" if s["turns"] % 1 >= .5 else "#c9d6d8", None, a=.8)      # steam drives the outward half
    p.place("wheel", 0, 0, s["turns"] * 360)
    p.rect(x, -.012, s["cross"][0], .012, "#c7cccb", "fine")
    p.rect(x - .05, -r, x, r, cut="steel")
    (ax, ay), (bx, by) = s["pin"], s["cross"]
    p.place("rod", ax, ay, math.degrees(math.atan2(by - ay, bx - ax)))


def picture(turns, size=(1280, 720)):
    return scene.draw(size, X.View.box((-1.5, -.65, .6, .6), size), motion(turns))


if __name__ == "__main__":
    if PROBLEMS:
        raise SystemExit(" | ".join(PROBLEMS))
    picture(float(sys.argv[2]) if len(sys.argv) > 2 else .12).save(sys.argv[1])
