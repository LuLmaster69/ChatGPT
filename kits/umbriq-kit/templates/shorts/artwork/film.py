"""Animate one raised hat inside a British Library engraving. Preserve the scan."""
from functools import lru_cache
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFilter
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(next(d for d in HERE.parents if (d/'nk/core.py').exists())))
from nk.cutouts import fit, pin, lift, ease
from nk.history import Study, PRINT, load, score

SLUG, TITLE = "template-artwork", "The raised hat"
LINES = [
    "Look at the hats above the carriage.",
    "In the original print, the passengers already have their arms in the air.",
    "Here, one elbow turns and the hat tips with it.",
    "That little wave is our addition. The artist left us a single moment.",
]
LABEL = "Animating a print"
CREDIT = "British Library / Animated detail"
# Trace a single forearm, hand and hat. The coordinates below are relative to
# the corner (150, 300) of the full print. Keep a round overlap at the elbow.
ARM = [(376,294),(379,276),(387,258),(392,244),(401,231),(407,229),
       (408,204),(411,191),(387,167),(390,160),(409,142),(417,140),
       (443,167),(444,172),(428,193),(426,208),(425,225),(421,242),
       (418,264),(419,290),(413,301),(396,307),(383,304)]
ELBOW = (549, 589)


@lru_cache(maxsize=1)
def engraving():
    original = load(PRINT)
    clean = original.copy()
    # Only the area under the mask needs repair. Borrow blank hatch texture
    # directly above the hat. This working plate never enters the evidence shot.
    clean.paste(original.crop((520, 235, 605, 424)), (520, 429))
    mask = Image.new('L', original.size)
    ImageDraw.Draw(mask).polygon([(150+a,300+b) for a,b in ARM], fill=255)
    back, patch, (x, y) = lift(original, mask, clean, feather=.65)
    # Remove residual dark fringe just outside the cut, on the working plate only.
    edge = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    back.paste(clean, mask=edge)
    return back, patch, (ELBOW[0]-x, ELBOW[1]-y)


def draw(size, u, t):
    back, patch, local = engraving()
    w, h = size
    # Move into the crowd, then let a single gesture do the work.
    a = ease(u, 0, .42) - .54*ease(u, .79, .99)
    span = (590 - 130*a) if h > w else (1400 - 520*a)
    cx, cy = (574, 736-92*a) if h > w else (866 - 262*a, 692 - 89*a)
    crop = (cx-span/2, cy-span*h/w/2, cx+span/2, cy+span*h/w/2)
    camera = fit(crop, (0, 0, w, h), cover=True)
    im = Image.new('RGB', size, '#ece4cd')
    camera.draw(im, back)
    angle = -15*ease(u,.34,.49) + 23*ease(u,.5,.61) - 8*ease(u,.62,.76)
    (camera @ pin(local, ELBOW, angle)).draw(im, patch)
    return im


study = Study(draw, CREDIT)
setup, frame, SHEET = study.setup, study.frame, study.sheet
if __name__ == '__main__':
    from nk.build import run
    run(sys.modules[__name__])
