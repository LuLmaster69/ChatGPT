"""A side-view paper puppet. Sides always belong to the character."""
from dataclasses import dataclass
from pathlib import Path
import json
import math
from PIL import Image
from .cutouts import pin

SIDES = {'left', 'right'}


def validate(d):
    """Check declarations before drawing. A visual review must verify the labels."""
    near, slots = d['near'], d['shoulders']
    if near not in SIDES or set(slots) != SIDES:
        raise ValueError('declare the camera-facing side and both shoulders')
    used = set()
    for a in d['arms']:
        side, socket = a['hand'], a['socket']
        if side not in SIDES or socket not in SIDES or type(a['mirror_x']) != bool:
            raise ValueError('name anatomical sides and explicitly set mirror_x')
        if a['mirror_x']:
            side = 'left' if side == 'right' else 'right'
        if side != socket:
            raise ValueError(f'{a["id"]}: {side} hand on {socket} shoulder')
        if socket in used or slots[socket] in ('painted', 'hidden'):
            raise ValueError(f'{socket} arm duplicated or shoulder unavailable')
        if a['layer'] != ('front' if socket == near else 'back'):
            raise ValueError(f'{socket} sleeve on the wrong side of the coat')
        if not (math.isfinite(a['scale']) and a['scale'] > 0 and
                -360 <= a['limits'][0] < a['limits'][1] <= 360):
            raise ValueError('invalid arm scale or limits')
        used.add(socket)
    if len({a['id'] for a in d['arms']}) != len(d['arms']):
        raise ValueError('arm identifiers must be unique')
    if any(side not in used and slot not in ('painted','hidden') for side,slot in slots.items()):
        raise ValueError('unfilled shoulder, declare painted or hidden if intentional')


def _piece(folder, spec):
    path = (folder/spec['file']).resolve()
    if folder.resolve() not in path.parents:
        raise ValueError('use project-local pieces')
    with Image.open(path) as src:
        im = src.convert('RGBA')
    if 'crop' in spec:
        l,t,r,b = spec['crop']
        if not (0 <= l < r <= im.width and 0 <= t < b <= im.height):
            raise ValueError('piece crop exceeds the source')
        im = im.crop(spec['crop'])
    return im


def _solid(image, point, name):
    x,y = point
    if not (0 <= x < image.width and 0 <= y < image.height and
            image.getpixel((int(x), int(y)))[3] >= 128):
        raise ValueError(f'{name} must lie on visible artwork')


@dataclass
class Rig:
    spec: dict
    body: Image.Image
    pieces: dict

    @classmethod
    def load(cls, path):
        path = Path(path)
        d = json.loads(path.read_text(encoding='utf8'))
        validate(d)
        base, pieces = _piece(path.parent, d['body']), {}
        for a in d['arms']:
            src = _piece(path.parent, a)
            if a['mirror_x']:
                src = src.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            _solid(base, d['shoulders'][a['socket']], 'shoulder')
            _solid(src, a['pivot'], 'pivot')
            _solid(src, a['grip'], 'grip')
            pieces[a['id']] = src
        return cls(d, base, pieces)

    def transforms(self, body, angles):
        if set(angles) != set(self.pieces):
            raise ValueError('supply one angle for each arm')
        poses = {}
        for a in self.spec['arms']:
            name = a['id']
            if not a['limits'][0] <= angles[name] <= a['limits'][1]:
                raise ValueError(f'{name} angle outside its approved range')
            joint = self.spec['shoulders'][a['socket']]
            pose = body @ pin(a['pivot'], joint, angles[name], a['scale'])
            if math.dist(pose(*a['pivot']), body(*joint)) > .01:
                raise ValueError(f'{name} lost contact with its shoulder')
            poses[name] = pose
        return poses

    def draw(self, frame, body, angles):
        poses = self.transforms(body, angles)
        for plane in ('back', 'front'):
            if plane == 'front':
                body.draw(frame, self.body)
            for a in self.spec['arms']:
                if a['layer'] == plane:
                    poses[a['id']].draw(frame, self.pieces[a['id']])
        return poses
