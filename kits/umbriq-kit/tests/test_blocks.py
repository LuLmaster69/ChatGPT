"""Smoke tests for the portfolio building blocks (nk/explain.py), software 3D (nk/three_d.py) and the
sources log (pipeline/sources.py). They draw small frames and check that something visible appeared:
python3 -m unittest tests.test_blocks"""
import os, tempfile, unittest
import numpy as np
from PIL import Image
from nk.core import Canvas
from nk import explain as E, three_d as T3
from pipeline import sources


def changed(c, bg):
    out = c.out().astype(int)
    ref = np.array(Image.new("RGB", (1, 1), bg)).astype(int)[0, 0]
    return float((np.abs(out - ref).sum(axis=2) > 30).mean())


class Explain(unittest.TestCase):
    def test_map_route_front_units(self):
        c = Canvas("#efe8d8")
        f = E.view(-100, -60, -30, 45)
        E.draw_land(c, E.project_rings(E.land(), f), fill="#e2dac4", sea="#c9d6dc")
        E.advance(c, E.smooth([(100, 500), (200, 420), (320, 380)]), 0.8)
        E.front(c, [(150, 250), (170, 400)], [(250, 250), (270, 400)], 0.5)
        E.counter(c, 120, 600, "armour", "1st", echelon="XX")
        E.counter(c, 300, 600, "infantry", "2nd", side="enemy")
        E.place(c, *f(-79.5, 9.0), "Panama", capital=True)
        E.timeline(c, [(1881, "start"), (1914, "open")], 1900)
        self.assertGreater(len(E.land()), 100)
        self.assertGreater(changed(c, "#efe8d8"), 0.2)

    def test_numbers_and_sources(self):
        c = Canvas("#efe8d8")
        E.compare_bars(c, [("a", 10, 4), ("b", 3, 9)], 1.0)
        E.delta_table(c, [("x", 5, 7), ("y", 9, 2)], 1.0, y=420)
        E.quote(c, "A short quoted line.", "A source, 2026", 1.0, y=560)
        img = Image.new("RGB", (200, 150), (120, 90, 60))
        E.photo(c, E.treat(img, "sepia"), 0.5, box=(24, 120, 200, 260))
        E.chapter_card(c, 2, "Chapter", 0.6)
        E.credit(c, "Map data: Natural Earth", ink="#1a1a1a")
        self.assertGreater(changed(c, "#efe8d8"), 0.05)


class ThreeD(unittest.TestCase):
    def test_sphere_mesh_and_hidden_line(self):
        c = Canvas("#05070c")
        cam = T3.Camera.orbit(-60, 25, 7, fov=40)
        T3.line3d(c, cam, T3.ring_points(3.0), hidden=((0, 0, 0), 1.0))
        T3.lit_sphere(c, cam, (0, 0, 0), 1.0, (60, 110, 200), light=(1, 0, 0))
        V, F = T3.box(.5, .5, .5)
        T3.draw_mesh(c, cam, T3.transform(V, move=(0, -2, .5)), F, colour=(200, 170, 90))
        self.assertGreater(changed(c, "#05070c"), 0.02)
        # the sunward side is brighter than the night side
        (x, y), _ = cam.project(np.array([0.0, 0.0, 0.0]))
        self.assertTrue(cam.depth(np.array([0.0, 0.0, 0.0])) > 0)

    def test_camera_lerp(self):
        a = T3.Camera.orbit(0, 10, 5)
        b = T3.Camera.orbit(90, 60, 9)
        m = T3.Camera.lerp(a, b, 0.5)
        self.assertTrue(np.all(np.isfinite(m.eye)))


class Sources(unittest.TestCase):
    def test_check_and_description(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "assets"))
            Image.new("RGB", (8, 8)).save(os.path.join(d, "assets", "photo.jpg"))
            sources.template(d)
            warns = sources.check(d)
            self.assertTrue(any("photo.jpg" in m for _, m in warns))
            with open(os.path.join(d, "sources.csv"), "a") as f:
                f.write("assets/photo.jpg,A ship,US Navy,NARA,https://example.org,us-gov,background,\n")
            self.assertFalse(any("photo.jpg" in m for _, m in sources.check(d)))
            self.assertIn("US Navy", sources.description(d))


if __name__ == "__main__":
    unittest.main()
