"""Early inspection, encoded frame review, and approval with no new render."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from pipeline import review as R


def preflight(name,project=False,portrait=False):
    os.environ.update(NK_W='720' if portrait else '1280',NK_PORTRAIT='1' if portrait else '0')
    from scripts.history_reel import read_module
    from nk import core as C
    from PIL import Image
    m=read_module(name,project)
    src=m.HERE
    layout='vertical' if portrait else 'wide'
    out=(src/'out' if project else ROOT/'out'/'templates'/name)/'preflight'/layout
    out.mkdir(parents=True,exist_ok=True)
    cfg=R.get(src/'review.json') if (src/'review.json').exists() else {}
    duration=6
    m.setup([],duration)
    marks=R.times(cfg,duration,m.study)
    errors=[]
    try:
        R.contract(src)
    except (ValueError, KeyError, OSError, TypeError) as issue:
        errors.append(str(issue))
    def render(t):
        u=t/duration
        im=m.draw((C.W,C.H),u,t)
        if getattr(m,'overlay',None):
            c=C.Canvas((0,0,0,0))
            m.overlay(c,u)
            ink=c.im.resize(im.size,Image.Resampling.LANCZOS)
            im.paste(ink,(0,0),ink)
        return im
    try:
        R.seek_check(render,marks)
    except ValueError as issue:
        errors.append(str(issue))
    R.sheet((render(x) for x in marks),[f'{x:.2f} s' for x in marks],cfg,
            out/'details.jpg',f'Pose study    /    {layout}    /    6 s preview')
    spread=[(i+.5)*duration/9 for i in range(9)]
    R.sheet((render(x) for x in spread),[f'{x:.2f} s' for x in spread],{},
            out/'context.jpg','Continuity    /    preview timing')
    docs=['details.jpg','context.jpg']
    assets=sorted(p for p in (src/'assets').rglob('*') if p.suffix.lower() in ('.jpg','.jpeg','.png','.webp'))
    if hasattr(m,'PRINT'):
        assets.append(m.PRINT)
    if assets:
        def thumbs():
            for p in assets[:12]:
                with Image.open(p) as im:
                    layer=im.convert('RGBA')
                    back=Image.new('RGB',layer.size,'#b8b4ae')
                    back.paste(layer,(0,0),layer)
                    yield back
        R.sheet(thumbs(),[p.name[:34] for p in assets[:12]],{},out/'assets.jpg','Source artwork    /    inspect at full size when unclear')
        docs.append('assets.jpg')
    import json
    key=hashlib.sha256((json.dumps(cfg,sort_keys=True)+''.join(R.digest(out/n) for n in docs)).encode()).hexdigest()[:16]
    R.prompt(out,key,cfg.get('focus','Inspect the visible action.'),docs)
    R.put(out/'preflight.json',{'id':key,'errors':errors,'layout':layout,'samples':marks})
    print('Preflight',key,out)
    if errors:
        raise ValueError(' | '.join(errors))
    print('Local checks passed. Inspect the images before rendering.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='cmd',required=True)
    p=sub.add_parser('preflight')
    p.add_argument('name')
    p.add_argument('--project',action='store_true')
    p.add_argument('--portrait',action='store_true')
    p=sub.add_parser('packet')
    p.add_argument('video',type=Path)
    p.add_argument('--config',type=Path)
    p=sub.add_parser('approve')
    p.add_argument('video',type=Path)
    p.add_argument('--id',required=True)
    p.add_argument('--note',required=True)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--report',type=Path)
    group.add_argument('--local')
    p.add_argument('--resolve',default='')
    p.add_argument('--project',type=Path,help='Short or studio project folder for a gated build')
    p.add_argument('--export',action='store_true',help='Release a reviewed Short without rerendering')
    a=parser.parse_args()
    if a.cmd=='preflight':
        preflight(a.name,a.project,a.portrait)
    elif a.cmd=='packet':
        if (R.packet_dir(a.video)/'packet.json').exists() and R.get(R.packet_dir(a.video)/'packet.json')['kind']!='standalone':
            raise ValueError('use the project build to refresh this review')
        R.prepare(a.video,R.get(a.config) if a.config else {})
    else:
        R.approve(a.video,a.id,a.note,R.get(a.report) if a.report else None,a.local,a.resolve,a.project)
        print('Recorded Codex viewing decision',a.id)
        if a.export:
            if not a.project:
                raise ValueError('use --project shorts/slug when exporting')
            R.release(a.video,a.project)


if __name__=='__main__':
    try:
        main()
    except (KeyError,ValueError,TypeError,OSError,subprocess.CalledProcessError) as err:
        sys.exit('REVIEW HOLD · '+str(err))
