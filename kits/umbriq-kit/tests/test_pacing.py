import unittest, numpy as np
from scripts import pace, breathe


class Timing(unittest.TestCase):
    def test_number(self):
        f = dict(
            duration=9, fps=30, shots=[dict(kind="counter", at=0, land=8.6, value=270)]
        )
        self.assertTrue(499 / 1000 > pace.report(f)[0]["available"])
        self.assertTrue(pace.report(f)[0]["review"])
        f["duration"] = 13
        self.assertFalse(pace.report(f)[0]["review"])

    def test_comparison(self):
        f = dict(
            duration=10,
            fps=30,
            shots=[
                dict(
                    kind="table",
                    at=0,
                    read=[dict(type="comparison", ready=6, text="A and B")],
                )
            ],
        )
        self.assertTrue(pace.report(f)[0]["review"])

    def test_pauses(self):
        x = np.zeros(48000)
        x[36000] = 1
        y, _ = breathe.insert(x, [[0.2, 0.5], [0.6, 0.5]], 48000)
        self.assertEqual(y.argmax(), 84000)
        self.assertRaises(
            ValueError, breathe.insert, np.ones_like(x), [[0.2, 0.5]], 48000
        )

    def test_caption(self):
        row = pace.report(
            dict(shots=[], fps=30),
            "1\n00:00:01,500 --> 00:00:02,000\nToo little time for this.",
        )[-1]
        self.assertTrue(row["review"])
