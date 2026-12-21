"""Two masked people in one still. The location graphic has its own clock."""
from functools import lru_cache
from pathlib import Path
import sys
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(next(d for d in HERE.parents if (d/'nk/core.py').exists())))
from nk.cutouts import fit, pin, lift, sway, ease
from nk.history import Study, load, score, PAPER, GOLD
from nk.core import PORTRAIT, DW

SLUG, TITLE = "template-living-still", "The passengers in the window"
LINES = [
    "Watch the two passengers against the window frame.",
    "Each rocks a little in the seat, at a slightly different pace.",
    "The lettering gives the setting its own cue. London, 1863.",
    "Everything in this carriage began as a single illustration.",
]
LABEL = "A still in motion"
CREDIT = "AI illustration / Two passenger masks"
# Coordinates on the 1672 x 941 still. Keep the reader, hands and paper as a unit.
LEFT = [(0,938),(0,683),(37,630),(86,524),(125,486),(127,409),(87,395),
        (51,356),(55,313),(35,243),(77,189),(84,156),(151,139),(189,127),
        (93,116),(73,125),(106,73),(174,43),(245,26),(300,47),(331,106),
        (300,150),(336,172),(339,207),(358,229),(339,260),(359,274),
        (347,291),(355,318),(351,330),(364,348),(354,364),(301,383),
        (296,411),(336,434),(355,491),(332,515),(389,555),(404,637),
        (396,741),(505,832),(552,830),(601,890),(688,901),(740,941),(0,941)]
RIGHT = [(941,941),(965,876),(1009,844),(1104,845),(1134,818),(1225,816),
         (1192,786),(1196,720),(1156,681),(1160,646),(1145,622),(1158,609),
         (1047,471),(1087,440),(1099,454),(1183,425),(1241,569),(1276,594),
         (1342,620),(1386,516),(1445,460),(1438,428),(1473,407),(1447,398),
         (1444,383),(1423,361),(1416,355),(1397,355),(1394,317),(1384,304),
         (1353,310),(1342,271),(1316,281),(1313,266),(1351,231),(1309,105),
         (1359,65),(1444,29),(1524,19),(1540,31),(1568,157),(1619,169),
         (1639,192),(1612,223),(1627,278),(1611,320),(1672,396),(1672,941)]


@lru_cache(maxsize=1)
def cast():
    still, plate = [load(HERE/'assets'/name) for name in ('carriage.png', 'empty.png')]
    people = []
    for outline, pivot in [(LEFT, (201,893)), (RIGHT, (1450,890))]:
        _, patch, origin = lift(still, outline, plate, feather=1.3)
        people.append((patch, origin, pivot))
    return plate, people


@lru_cache(maxsize=2)
def background(size):
    im = Image.new('RGB', size)
    plate = cast()[0]
    fit((0,0,*plate.size), (0,0,*size), cover=True).draw(im, plate)
    return im


def draw(size, u, t):
    # The frame and skyline stay completely locked. Idle motion uses seconds,
    # independent of the length of the narration and the graphic cues below.
    w, h = size
    im = background(size).copy()
    for i, (patch, (x,y), seat) in enumerate(cast()[1]):
        if h > w:
            # Recompose the pair for a phone. A centre crop would erase both faces.
            face = [(356,276), (1399,339)][i]
            camera = pin(face, ((.36,.72)[i]*w, (.49,.51)[i]*h), scale=h*.000846)
        else:
            scale = max(w/1620, h/900)
            camera = pin((836, min(448, h/(2*scale)+10)), (w/2,h/2), scale=scale)
        motion = sway(t, seat, (.87,.73)[i], (4.7,3.9)[i], (.04,.41)[i])
        (camera @ motion @ pin((0,0),(x,y))).draw(im, patch)
    return im


def overlay(c, u):
    # An editorial locator, never baked into the painting or offered as a ticket.
    x, y = DW/2, 151 if PORTRAIT else 196
    field, brass = '#143839', '#ffd488'
    open_ = ease(u, .27, .42)
    type_in, date = ease(u, .37, .47), ease(u, .51, .61)
    badge = ease(u, .42, .53)
    close = 1 - ease(u, .84, .96)
    if not open_ or not close:
        return
    a = open_*close
    reach = 27+81*open_
    c.rect(x-reach, y-25, x+reach, y+25, fill=field, outline=brass, width=1.7, r=5, a=a)
    c.rect(x-reach+5, y-20, x+reach-5, y+20, outline=brass, width=.6, r=2, a=a)
    c.text(x, y, 'L O N D O N', 24, 'serif-b', PAPER, a=type_in*close, pill=False)
    # Build the wheel, then seat the date against the lower rule.
    if badge:
        import math
        yy = y-26-14*badge
        c.circle(x, yy, 20, field, brass, 1.4, a=badge*close)
        for n in range(8):
            b = math.pi*(n/4 + .35*(1-badge))
            c.line([(x,yy), (x+13*math.cos(b), yy+13*math.sin(b))], brass, 1.2, a=badge*close)
        c.circle(x, yy, 13, outline=brass, width=1.3, a=badge*close)
        c.circle(x, yy, 3.4, brass, a=badge*close)
    if date:
        yy = y+28+14*date
        c.rect(x-43, y+25, x+43, yy+15, fill=field, outline=brass, width=1.4, r=2, a=date*close)
        c.text(x, yy, '1863', 21, 'serif-b', PAPER, a=date*close, pill=False)


study = Study(draw, CREDIT, overlay)
setup, frame, SHEET = study.setup, study.frame, study.sheet
if __name__ == '__main__':
    from nk.build import run
    run(sys.modules[__name__])
