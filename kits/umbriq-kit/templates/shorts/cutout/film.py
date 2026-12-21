"""A guard, a signal arm, a passenger and stacked luggage on a painted stage."""
from functools import lru_cache
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFilter
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(next(d for d in HERE.parents if (d/'nk/core.py').exists())))
from nk.cutouts import pin, ease, fit
from nk.history import Study, load, score

SLUG, TITLE = "template-cutout", "One move on the platform"
LINES = [
    "Watch the guard on the platform. His boots stay planted.",
    "The signal rises because a single cutout turns at his shoulder.",
    "Even the flag and the glove travel together.",
    "The passenger stands behind him. The trunk in front hides the edge of her skirt.",
]
LABEL = "Character cutouts"
CREDIT = "AI illustration / Articulated arm and props"


@lru_cache(maxsize=1)
def parts():
    sheet = load(HERE/'assets/actors.png', 'RGBA')
    # Source-pixel boxes on the supplied transparent sheet. Keep their padding.
    boxes = [(0, 0, 336, 1024), (336, 0, 922, 1024),
             (922, 0, 1536, 486), (922, 486, 1536, 1024)]
    guard, passenger, trunk, signal = [sheet.crop(box) for box in boxes]
    shadow = Image.new('RGBA', (500, 110))
    ImageDraw.Draw(shadow).ellipse((36, 28, 464, 82), fill=(28, 15, 13, 169))
    return guard, passenger, trunk, signal, shadow.filter(ImageFilter.GaussianBlur(12))


@lru_cache(maxsize=2)
def stage(size):
    w, h = size
    bg = load(HERE/'assets/platform.png')
    # The portrait crop takes the train chimney and a stretch of level pavement.
    rect = (129, 178, 558, 941) if h > w else (0, 0, *bg.size)
    out = Image.new('RGB', (w+2*round(.026*w), h))
    fit(rect, (0, 0, out.width, h), cover=True).draw(out, bg)
    return out


def draw(size, u, t):
    w, h = size
    tall = h > w
    guard, passenger, trunk, signal, shadow = parts()
    # A restrained track across the set. Foreground shifts more than the far plane.
    pan = ease(u, 0, .95) - .5
    # Track the stage under the near feet. A small overscan hides both edges.
    offset = round((pan+.5)*.048*w)
    im = stage(size).crop((offset,0,offset+w,h))
    gx, gy = (.22 if tall else .35)*w - pan*.048*w, (.698 if tall else .86)*h
    px, py = (.80 if tall else .74)*w - pan*.039*w, (.68 if tall else .79)*h
    unit = h/1024
    g, p = unit*(.40 if tall else .72), unit*(.30 if tall else .57)
    for x, y, s in [(px, py, 1.06*p), (gx, gy, .89*g)]:
        pin((250,55), (x,y), scale=s).draw(im, shadow)
    pin((257, 1007), (px,py), scale=p).draw(im, passenger)
    body = pin((175, 1000), (gx,gy), scale=g)
    # The far arm emerges from behind the torso. Pin a separate prop here
    # with (arm @ pin(prop_grip, glove_in_arm_px)).draw(im, prop).
    angle = 54 - 78*ease(u, .025, .30) + 6*ease(u, .30, .38) + 59*ease(u, .68, .945)
    arm = body @ pin((60, 288), (210, 204), angle, .94)
    arm.draw(im, signal)
    body.draw(im, guard)
    # Foreground luggage overlaps the hem. Its contact shadow travels with it.
    bx, by = w*(.708 if tall else .69) - pan*w*.050, h*(.716 if tall else .865)
    s = unit*(.225 if tall else .38)
    pin((250,55), (bx, by-10*s), scale=1.55*s).draw(im, shadow)
    pin((307, 461), (bx,by), scale=s).draw(im, trunk)
    return im


study = Study(draw, CREDIT)
setup, frame, SHEET = study.setup, study.frame, study.sheet
if __name__ == '__main__':
    from nk.build import run
    run(sys.modules[__name__])
