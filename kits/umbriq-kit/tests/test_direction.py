import json
from pathlib import Path
import tempfile
import unittest
import csv
from unittest.mock import patch
import numpy as np
import studio
from scripts import editor, sound, plates, pace


class DirectionTests(unittest.TestCase):
    def setUp(self):
        self.blank = json.loads(
            (studio.ROOT / "templates/episode/film.json").read_text()
        )
        self.one = dict(
            self.blank, duration=120, shots=[dict(kind="performance", at=0)]
        )

    def test_blank(self):
        self.assertEqual(self.blank["shots"], [])
        self.assertEqual(self.blank["cues"], [])
        self.assertEqual(self.blank["score"]["music"], 0.26)
        self.assertIsNone(self.blank["duration"])
        self.assertTrue(self.blank["canvasOnly"])
        self.assertRaisesRegex(ValueError, "duration", studio.validate, self.blank)

    def test_one_continuous_view(self):
        studio.validate(self.one)
        self.assertEqual(pace.report(self.one), [])
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            self.one["voice"] = "approved.wav"
            self.assertEqual(editor.board(self.one, p, p, []), [])
            with open(p / "board.csv", encoding="utf-8-sig") as f:
                self.assertEqual(len(list(csv.reader(f))), 2)

    def test_no_sharp_default(self):
        for accents in (False, True):
            self.assertFalse(sound.enabled(dict(type="bell"), dict(accents=accents)))
        for cue in ["click"]:
            self.assertFalse(sound.enabled(dict(type=cue), {}))
            self.assertTrue(sound.enabled(dict(type=cue), dict(accents=True)))
        for cue in ("ping","wash","roll","boom","room","wind","rumble","water"):
            self.assertFalse(sound.enabled(dict(type=cue), {"accents": True}))

    def test_repetition(self):
        f = dict(
            score={"accents": True}, cues=[dict(type="click", t=i) for i in range(5)]
        )
        self.assertEqual(len(editor.cue_notes(f)), 2)
        f["score"]["accents"] = False
        self.assertEqual(editor.cue_notes(f), [])

    def test_bed(self):
        n = 2 * sound.SR
        x = np.ones((n, 2), dtype="f")
        sound.lower_under_voice(x, 0.1 * np.ones(sound.SR), sound.SR // 2, 6)
        self.assertAlmostEqual(x[sound.SR, 0], 10 ** (-6 / 20), places=4)
        self.assertEqual(float(x[-1, 0]), 1.0)
        self.assertTrue(np.allclose(x[:, 0], x[:, 1]))

    def test_assets_without_attribution(self):
        for kind in ("map","relief","photo","footage"):
            film=dict(self.one, images={"pic":"still.jpg"}, shots=[dict(at=0, kind=kind, image="pic", plate="shot")])
            studio.validate(film)
            if kind != "footage":
                film["images"] = {}
                self.assertRaises(ValueError, studio.validate, film)

    def test_plate_guard(self):
        for s in ["../../x", "a/b", ".", "-test"]:
            self.assertRaises(
                ValueError, plates.prepare, "voyage", s, Path("bad"), 0, 1, "credit"
            )
        f = dict(
            self.one, shots=[dict(at=0, kind="footage", plate="../x", credit="Credit")]
        )
        self.assertRaises(ValueError, studio.validate, f)

    def test_master_path(self):
        for path in ["../../voice.wav", "a.mp4", "/a.wav", "foo/mix.wav"]:
            self.assertRaises(ValueError, editor.check_audio, dict(masterMix=path))

    def test_new_beds(self):
        f = dict(
            self.one,
            cues=[
                dict(type=t, t=j)
                for j, t in enumerate(("roll", "sand", "cloth", "wash", "room"))
            ],
        )
        studio.validate(f)
        f["score"] = dict(duckDb=45)
        self.assertRaises(ValueError, studio.validate, f)

    def test_examples(self):
        for slug in ("soundings", "london"):
            src = studio.ROOT / "projects" / slug
            f = json.loads((src / "film.json").read_text())
            s = src / "captions.srt"
            rows = pace.report(f, s.read_text() if s.exists() else "")
            self.assertFalse([r for r in rows if r["review"]])
            self.assertTrue(f.get("direction"))
            self.assertTrue((src / "sources.csv").is_file())
