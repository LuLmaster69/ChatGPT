"""Show the untouched source first. Then locate the actual words in the scan."""
from functools import lru_cache
from pathlib import Path
import sys
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(next(d for d in HERE.parents if (d/'nk/core.py').exists())))
from nk.cutouts import evidence, ease
from nk.history import Study, PRINT, load, score, NIGHT, PAPER, GOLD

SLUG, TITLE = "template-evidence", "Read the caption"
LINES = [
    "A train full of men waving their hats. Is this an ordinary journey?",
    "Look just below the rear carriage.",
    "The first two words of the caption tell us this was a trial trip.",
    "That is how the print describes it. The picture alone leaves the question open.",
]
LABEL = "Reading the source"
CREDIT = "British Library / Old and New London"
MARK = (486, 1406, 664, 1443)


@lru_cache(maxsize=1)
def original():
    return load(PRINT)


def draw(size, u, t):
    w, h = size
    tall = h > w
    # In portrait, put the actual words above the platform's button column.
    window = (.045*w, .195*h, .91*w, .69*h) if tall else (.025*w, .025*h, .975*w, .975*h)
    detail = (455, 1090, 795, 1530) if tall else (440, 1020, 1570, 1520)
    im = Image.new('RGB', size, NIGHT)
    # Keep the opening context legible, finish the move, then highlight and hold.
    travel = .04*ease(u, 0, .21) + .96*ease(u, .22, .48)
    evidence(im, original(), window, detail, travel, MARK, ease(u, .51, .60), strength=.70)
    return im


def overlay(c, u):
    from nk.core import PORTRAIT
    if PORTRAIT:
        c.text(226, 95, 'Old and New London', 30, 'serif-b', PAPER)
        c.text(226, 123, 'Detail from the printed caption', 14, 'inter-m', GOLD)


study = Study(draw, CREDIT, overlay)
frame, SHEET, QA_STILL = study.frame, study.sheet, study.holds


def setup(timings, duration):
    study.setup(timings, duration)
    # From the highlight until the closing mark, the page holds for reading.
    QA_STILL[:] = [(study.times[2] + .38*(study.times[3]-study.times[2]), duration-1)] if timings else [
        (duration*.59, duration-1)]


if __name__ == '__main__':
    from nk.build import run
    run(sys.modules[__name__])
