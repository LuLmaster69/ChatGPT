"""Check the history studies without voice models or network access."""
import os
import subprocess
import sys
import unittest
from PIL import Image, ImageChops, ImageDraw
from nk.cutouts import Pose, ease, evidence, fit, lift, pin, sway
from nk.history import ROOT, Study
from pipeline import sources
from scripts.history_reel import STYLES, read_module


class LocalMotion(unittest.TestCase):
    def same_point(self, a, b):
        for x, y in zip(a, b):
            self.assertAlmostEqual(x, y, places=7)

    def test_joint_and_prop_stay_attached_in_camera(self):
        camera = fit((100, 75, 450, 800), (0, 0, 480, 854), cover=True)
        body = pin((40, 110), (330, 415), scale=1.2)
        for angle in (-40, 0, 50):
            arm = camera @ body @ pin((7, 8), (45, 40), angle, .94)
            prop = arm @ pin((2, 22), (55, 5), -12)
            self.same_point(arm(7, 8), (camera @ body)(45, 40))
            self.same_point(prop(2, 22), arm(55, 5))

    def test_sway_and_settle(self):
        for t in (0, .3, 1.2, 4):
            self.same_point(sway(t, (10, 30), phase=.5)(10, 30), (10, 30))
        self.same_point(sway(0, (10, 30), period=4)(10, 5),
                        sway(4, (10, 30), period=4)(10, 5))
        self.assertEqual([ease(t, 1, 3) for t in (0, 2, 9)], [0, .5, 1])
        with self.assertRaises(ValueError):
            sway(0, (0, 0), period=0)

    def test_lift_preserves_original_and_registers_patch(self):
        clean = Image.new('RGB', (16, 12), 'ivory')
        still = clean.copy()
        pts = [(5, 4), (10, 5), (9, 11)]
        ImageDraw.Draw(still).polygon(pts, fill='brown')
        before = still.tobytes()
        back, patch, origin = lift(still, pts, clean)
        self.assertEqual(back.tobytes(), clean.tobytes())
        self.assertEqual(origin, (5, 4))
        Pose(x=origin[0], y=origin[1]).draw(back, patch)
        self.assertEqual(back.tobytes(), before)
        self.assertEqual(still.tobytes(), before)
        with self.assertRaises(ValueError):
            lift(still, pts, clean.resize((12, 12)))
        with self.assertRaises(ValueError):
            lift(still, Image.new('L', still.size), clean)

    def test_offscreen_clipping_and_opacity(self):
        base = Image.new('RGB', (6, 8), 'white')
        patch = Image.new('RGBA', (4, 4), 'black')
        Pose(x=-2, y=6).draw(base, patch, .5)
        self.assertEqual(base.getpixel((1, 6)), (127, 127, 127))
        self.assertEqual(base.getpixel((2, 6)), (255, 255, 255))
        before = base.tobytes()
        Pose(y=100).draw(base, patch)
        self.assertEqual(before, base.tobytes())


class SourcesAndStudies(unittest.TestCase):
    def test_highlight_preserves_ink_and_window(self):
        scan = Image.new('RGB', (20, 10), 'white')
        scan.putpixel((8, 4), (0, 0, 0))
        original = scan.tobytes()
        frame = Image.new('RGB', (30, 20), 'red')
        pose = evidence(frame, scan, (5, 5, 25, 15), (0, 0, 20, 10), 1,
                        (6, 2, 15, 8), 1)
        self.assertEqual(pose(8, 4), (13, 9))
        self.assertEqual(frame.getpixel((13, 9)), (0, 0, 0))
        self.assertLess(frame.getpixel((14, 9))[2], 255)
        self.assertEqual(frame.getpixel((0, 0)), (255, 0, 0))
        self.assertEqual(scan.tobytes(), original)
        with self.assertRaises(ValueError):
            evidence(frame, scan, (0, 0, 20, 10), (3, 3, 20, 10), 1, (2, 3, 12, 9), 1)

    def test_both_aspects_and_credits(self):
        for name in STYLES:
            m = read_module(name)
            self.assertEqual(sources.check(m.HERE), [])
            for row in sources.read(m.HERE):
                self.assertTrue(any((d / row['file']).is_file() for d in (m.HERE, ROOT)))
            for size in ((160, 284), (284, 160)):
                with self.subTest(name=name, size=size):
                    start, later = m.draw(size, 0., 0.), m.draw(size, .53, 3.18)
                    self.assertEqual(start.size, size)
                    self.assertEqual(later.mode, 'RGB')
                    self.assertIsNotNone(ImageChops.difference(start, later).getbbox())
                    if name == 'evidence':
                        self.assertEqual(m.draw(size, .64, 4.).tobytes(),
                                         m.draw(size, .95, 5.7).tobytes())

    def test_narration_keys(self):
        study = Study(None, '')
        study.setup([(.3, 2), (3, 4)], 6, (0, .6, 1))
        self.assertEqual(study.times, [0, 3, 6])
        self.assertEqual(study.keys, [0, .6, 1])
        with self.assertRaises(ValueError):
            study.setup([(.2, 2)], 4)

    def test_exact_default_output(self):
        for vertical, expected in [('0', '1920 1080'), ('1', '1080 1920')]:
            env = dict(os.environ, NK_PORTRAIT=vertical, NK_W='')
            result = subprocess.check_output([sys.executable, '-c',
                'from nk.core import Canvas; print(*Canvas().out().shape[:2][::-1])'],
                cwd=ROOT, env=env, text=True)
            self.assertEqual(result.strip(), expected)


if __name__ == '__main__':
    unittest.main()
