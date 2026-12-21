"""The working cross-section: geometry, mechanism and repeatable frames. No voice models or network access."""
import math
import unittest
import numpy as np
from PIL import Image, ImageChops
from nk import cutaway as X
from nk.history import ROOT
from pipeline import review, sources
from scripts.history_reel import MORE, read_module


class Mechanism(unittest.TestCase):
    def test_links_keep_their_length(self):
        elbow = X.two_bone((0, 0), (1.2, .5), .8, .9)
        self.assertAlmostEqual(math.dist((0, 0), elbow), .8)
        self.assertAlmostEqual(math.dist((1.2, .5), elbow), .9)
        other = X.two_bone((0, 0), (1.2, .5), .8, .9, -1)
        self.assertGreater(math.dist(elbow, other), .1)
        with self.assertRaises(ValueError):
            X.two_bone((0, 0), (3, 0), 1, 1)

    def test_crank_slider_on_a_tilted_axis(self):
        ends = []
        for angle in range(38, 399, 15):
            pin, head = X.crank_slider(angle, .2, .7, at=(1, 2), axis=38)
            self.assertAlmostEqual(math.dist(pin, head), .7)
            self.assertAlmostEqual(math.dist((1, 2), pin), .2)
            ends.append(math.dist((1, 2), head))
        self.assertAlmostEqual(max(ends) - min(ends), .4)          # travel is twice the crank

    def test_verify_names_the_fault(self):
        good = lambda p: dict(a=(0, 0), b=(math.cos(p), math.sin(p)), lift=p)
        self.assertEqual(X.verify(good, rods=[("a", "b", 1)], within=[("lift", 0, 1)]), [])
        bad = X.verify(good, rods=[("a", "b", 1.1)], joints=[("a", "b")], within=[("lift", 0, .5)])
        self.assertEqual(len(bad), 3)
        self.assertIn("a to b should stay 1.1 m", bad[0])
        unreachable = X.verify(lambda p: dict(e=X.two_bone((0, 0), (2 + p, 0), 1, 1)))
        self.assertEqual(len(unreachable), 1)

    def test_track_holds_and_never_overshoots(self):
        t = X.Track((0, 0), (1, 5), (2, 5), (3, 5.5), (4, 9))
        v = [t(k / 50) for k in range(201)]
        self.assertTrue(all(b >= a - 1e-9 for a, b in zip(v, v[1:])))
        self.assertTrue(all(abs(t(1 + k / 10) - 5) < 1e-9 for k in range(11)))
        with self.assertRaises(ValueError):
            X.Track((0, 0), (0, 1))

    def test_gear_and_spring(self):
        self.assertEqual(len(X.gear(12, 1.)), 48)
        coil = X.spring((0, 0), (0, 2), .1, 6)
        self.assertAlmostEqual(math.dist(coil[0], (0, 0)), 0)
        self.assertAlmostEqual(math.dist(coil[-1], (0, 2)), 0)


class Camera(unittest.TestCase):
    def test_box_fits_inside_the_free_area(self):
        for size in ((480, 854), (1080, 1920), (1920, 1080)):
            v = X.View.box((-1, -2, 3, 1), size)
            (x0, y1), (x1, y0) = v.du(-1, -2), v.du(3, 1)
            l, t, r, b = (24, 64, 456, 684) if size[1] > size[0] else (40, 28, 814, 440)
            self.assertTrue(l - .5 <= x0 < x1 <= r + .5 and t - .5 <= y0 < y1 <= b + .5, (size, x0, y0, x1, y1))

    def test_flight_pulls_back_and_lands_exactly(self):
        size = (480, 854)
        a, b = X.View(0, 0, 3, size), X.View(0, -27, .4, size)
        self.assertEqual((X.fly(a, b, 0), X.fly(a, b, 1)), (a, b))
        near = X.fly(a, b, .999999)
        self.assertAlmostEqual(near.w, b.w, places=3)
        self.assertAlmostEqual(near.y, b.y, places=3)
        self.assertGreater(max(X.fly(a, b, k / 20).w for k in range(21)), 10)

    def test_route_needs_time_to_travel(self):
        with self.assertRaises(ValueError):
            X.Route((0, .5, (0, 0, 1, 1)), (.5, 1, (2, 2, 3, 3)))


class Drawing(unittest.TestCase):
    def test_pieces_stay_on_their_pivot(self):
        scene = X.Scene(X.Look(grain=0, wobble=0))

        @scene.piece("arm", (-.1, -.1, 1.1, .1))
        def arm(p):
            p.rect(0, -.05, 1, .05, "#000000", None)
        scene.live(lambda p, turn: p.place("arm", 0, 0, turn))
        v = X.View(0, 0, 3, (300, 300))
        for turn, inside, outside in ((0, (.8, 0), (0, .8)), (90, (0, .8), (.8, 0)), (-90, (0, -.8), (0, .8))):
            im = scene.draw((300, 300), v, turn)
            self.assertLess(sum(im.getpixel(tuple(map(int, v(*inside))))), 300, turn)
            self.assertGreater(sum(im.getpixel(tuple(map(int, v(*outside))))), 600, turn)

    def test_no_seam_where_tiles_meet(self):
        scene = X.Scene(X.Look(grain=.08))
        scene.still()(lambda p: p.rect(-9, -9, 9, 9, "#8899aa", None))
        a = np.asarray(scene.draw((480, 480), X.View(0, 0, 4, (480, 480))), float).mean(2)
        step = abs(a[:, 232:239].mean() - a[:, 241:248].mean())          # tiles meet at x = 0
        usual = np.abs(np.diff(a.reshape(480, 60, 8).mean((0, 2)))).max()
        self.assertLessEqual(step, max(1.5, usual * 1.2))

    def test_hand_that_cannot_reach_is_an_error(self):
        im = Image.new("RGB", (200, 200))
        pen = X.Pen(im, -1, 2, 60, 1, X.LOOKS["ink"], live=True)
        with self.assertRaises(ValueError):
            X.person(pen, 0, 0, 1.7, hands=((-1.5, 1), (-1.5, 1)))


class PumpTemplate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = read_module("cutaway")

    def test_one_valve_at_a_time_and_the_right_one(self):
        m = self.m
        self.assertEqual(m.PROBLEMS, [])
        for k in range(400):
            n = 3 + k / 200
            s, later = m.motion(n), m.motion(n + 1e-4)
            self.assertEqual(min(s["foot"], s["plunger"]), 0)
            rising = later["stroke"] - s["stroke"]
            if s["foot"] > 1e-6:
                self.assertGreater(rising, 0)
            if s["plunger"] > 1e-6:
                self.assertLess(rising, 0)
                self.assertAlmostEqual(later["litres"], s["litres"])      # nothing leaves while the piston sinks
        self.assertAlmostEqual(m.motion(5)["litres"], 5 * m.LITRES)
        self.assertAlmostEqual(m.LITRES, .396, places=3)

    def test_hands_reach_through_the_whole_stroke(self):
        m = self.m
        v = X.View.box(m.HEAD, (200, 356))
        pen = X.Pen(Image.new("RGB", (200, 356)), v.left, v.top, v.px, 200 / 480, m.scene.look, None, None, m.scene, True)
        for k in range(21):
            m.her(pen, m.motion(k / 20))

    def test_same_frame_whatever_came_before(self):
        size = (160, 284)
        first = [self.m.draw(size, u, u * 28).tobytes() for u in (.05, .3, .6, .97)]
        again = [self.m.draw(size, u, u * 28).tobytes() for u in (.97, .6, .3, .05)]
        self.assertEqual(first, again[::-1])

    def test_both_shapes_move(self):
        for size in ((160, 284), (284, 160)):
            a, b = self.m.draw(size, .40, 11.2), self.m.draw(size, .44, 12.3)
            self.assertEqual((a.size, a.mode), (size, "RGB"))
            self.assertIsNotNone(ImageChops.difference(a, b).getbbox())

    def test_kit_wiring(self):
        import shorts
        self.assertIn("cutaway", shorts.STYLES)
        self.assertIn("cutaway", MORE)
        self.assertTrue(review.enabled(self.m.HERE))
        self.assertEqual(sources.check(self.m.HERE), [])
        self.assertEqual(len(self.m.KEYS), len(self.m.LINES) + 1)
        self.assertTrue((self.m.HERE / "dossier.md").is_file())


class EngineExample(unittest.TestCase):
    def test_small_example_runs(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("engine", ROOT / "references/examples/cutaway-engine.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        self.assertEqual(m.PROBLEMS, [])
        a, b = m.picture(.12, (320, 180)), m.picture(.62, (320, 180))
        self.assertIsNotNone(ImageChops.difference(a, b).getbbox())


if __name__ == "__main__":
    unittest.main()
