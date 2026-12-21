"""Offline studies or picture-only plates, independent of the voice engine.

python3 scripts/history_reel.py review.mp4 --size 480
python3 scripts/history_reel.py pump.mp4 --style cutaway --portrait
python3 scripts/history_reel.py scene.mp4 --project my-short --clean --seconds 8
"""
import argparse
import importlib.util
import os
from pathlib import Path
import re
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
STYLES = ('cutout', 'artwork', 'living-still', 'evidence')
MORE = ('cutaway',)                       # same draw(size, u, t) interface, previewed on request


def read_module(name, project=False):
    if not re.fullmatch('[a-z0-9][a-z0-9-]*', name):
        raise ValueError('use the slug of an existing history Short')
    base = ROOT / ('shorts' if project else 'templates/shorts')
    path = base/name/'film.py'
    spec = importlib.util.spec_from_file_location('study_' + name.replace('-', '_'), path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    if not all(hasattr(m, x) for x in ('draw', 'LABEL')):
        raise ValueError(f'{name} must be based on one of {STYLES + MORE}')
    return m


def strip(width, height, i, m, portrait):
    im = Image.new('RGB', (width, height), '#102028')
    d = ImageDraw.Draw(im)
    def write(x, y, text, font, size, fill, anchor='lm'):
        face = ImageFont.truetype(str(ROOT/'nk/fonts'/font), round(height*size))
        d.text((round(x*width),round(y*height)),text,font=face,fill=fill,anchor=anchor)
    cream, gold = '#fff8e6', '#efbf74'
    inset = .055 if portrait else .045
    title_x = .164 if portrait else .11
    mid = .32 if portrait else .48
    write(inset, mid, f'{i:02}', 'Inter-SemiBold.otf', .17 if portrait else .22, gold)
    d.line([(int(width*(title_x-.025)), int((mid-.16)*height)),
            (int(width*(title_x-.025)), int((mid+.16)*height))], gold, max(1,width//970))
    write(title_x, mid, m.LABEL, 'Caladea-Regular.ttf', .215 if portrait else .355, cream)
    return im


def frames(args, size):
    from nk import core as C
    w,h = size
    for j, key in enumerate([args.project or args.style] if args.project or args.style else STYLES):
        m = read_module(key, bool(args.project))
        n = STYLES.index(key)+1 if key in STYLES else j+1
        # A module whose lettering is tied to the drawing keeps the whole frame.
        band = 0 if args.clean or getattr(m, 'FULL_FRAME', False) else round(h*(.137 if args.portrait else .15))
        count = round((args.seconds or getattr(m, 'SECONDS', 6.))*args.fps)
        footer = strip(w, band, n, m, args.portrait) if band else None
        for k in range(count):
            u = k/max(1,count-1)
            art = m.draw((w,h-band), u, k/args.fps)
            frame = Image.new('RGB', size)
            frame.paste(art)
            if getattr(m, 'overlay', None):
                c = C.Canvas((0,0,0,0))
                m.overlay(c, u)
                # Keep a circular wheel circular even with the sample strip.
                # In landscape the graphic is centred, in portrait its top margin
                # is tied to the page heading.
                layer = c.im.resize(size, Image.Resampling.LANCZOS)
                if band:
                    y0 = 0 if args.portrait else band//2
                    layer = layer.crop((0, y0, w, y0+h-band))
                frame.paste(layer, (0,0), layer)
            if footer:
                frame.paste(footer, (0,h-band))
            yield frame


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path)
    choice = p.add_mutually_exclusive_group()
    choice.add_argument('--style', choices=STYLES+MORE)
    choice.add_argument('--project', help='edited Short created from one of these templates')
    p.add_argument('--portrait', action='store_true')
    p.add_argument('--clean', action='store_true', help='omit the study footer')
    p.add_argument('--size', type=int, choices=(480,720,1080), default=1080, help='short edge in pixels')
    p.add_argument('--fps', type=int, choices=(24,25,30,50,60), default=24)
    p.add_argument('--seconds', type=float, help='duration of each study, 6 unless the study names its own')
    a = p.parse_args()
    if a.seconds is not None and not .25 <= a.seconds <= 600:
        p.error('use 0.25 to 600 seconds per study')
    if a.output.suffix.lower() != '.mp4' or a.output.exists():
        p.error('supply a new .mp4 filename')
    long = round(a.size*16/9/2)*2
    w,h = (a.size,long) if a.portrait else (long,a.size)
    os.environ.update(NK_W=str(w), NK_PORTRAIT='1' if a.portrait else '0')
    a.output.parent.mkdir(parents=True, exist_ok=True)
    cmd = ['ffmpeg','-v','error','-n','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{h}',
           '-framerate',str(a.fps),'-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','16',
           '-preset','fast','-movflags','+faststart',str(a.output.resolve())]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for im in frames(a,(w,h)):
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise SystemExit('FFmpeg failed. Discard the partial output.')
    print(a.output, f'{w} x {h}, {a.fps} fps, picture only')


if __name__ == '__main__':
    main()
