"""Exercise the actual audio files, including the no-score path and fatigue checks."""
from contextlib import redirect_stdout
from pathlib import Path
import io
import json
import tempfile
import unittest

import numpy as np
import soundfile as sf

from nk import history, music
from pipeline import review, soundplan as plan
from scripts import editor, sound

SR = plan.SR
EXAMPLES = Path(__file__).resolve().parents[1] / "references/examples"


class SoundPlanTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "assets").mkdir()
        self.asset = self.root / "assets/cue.wav"
        t = np.arange(2*SR) / SR
        x = .15*np.sin(t * (2*np.pi*350))
        x[SR:] *= .2
        sf.write(self.asset, np.column_stack([x, x]), SR, subtype="FLOAT")
        self.cue = dict(start=.25, end=.75, kind="music", file="assets/cue.wav",
                        reason="Bridge the cut.", fadeIn=.05, fadeOut=.1)

    def save(self, *items, quiet=None):
        obj = {"cues": items, "quiet": quiet or []}
        (self.root / "sound-plan.json").write_text(json.dumps(obj))

    def test_empty_default_and_manual_score(self):
        sc = music.Score(2)
        history.score(sc, [], 2)
        music.progression(sc, ["Cm"], 90, 0, 2)
        self.assertFalse(np.any(sc.buf))
        sc.buses["proof"][:] = .123
        plan.apply(self.root, score=sc)
        self.assertTrue(np.all(sc.buses["proof"] == .123))
        self.assertEqual(set(sc.write(self.root / "music.wav")), {"proof"})

    def test_stem_selection_offsets_and_edges(self):
        self.save(dict(self.cue, offset=1), dict(self.cue, file="assets/cue.wav", kind="ambience"),
                  dict(self.cue, kind="effect", gain=.5))
        sc = music.Score(1)
        with redirect_stdout(io.StringIO()):
            notes = plan.apply(self.root, score=sc)
        self.assertIn("Repeated file", notes[0])
        for bus, peak in [("music", .03), ("amb", .15), ("hit", .075)]:
            x = sc.buses[bus]
            self.assertFalse(np.any(x[:SR//4+1]))
            self.assertFalse(np.any(x[3*SR//4-1:]))
            self.assertAlmostEqual(np.max(x), peak, places=4)
        self.assertEqual(sc.events[0][0], "hit")

    def test_protected_interval_and_approval_hash(self):
        before = review.watch(self.root)
        self.save(self.cue, quiet=[dict(start=.4, end=.6, reason="Let the name stand alone.")])
        self.assertNotEqual(before, review.watch(self.root))
        sc = music.Score(1)
        sc.buses["proof"][:] = .1
        sc.buses["amb"][:] = .1
        plan.apply(self.root, score=sc)
        inside = sc.buses["amb"][19200:28800]
        self.assertTrue(np.all(inside > 0), "quiet lowers the ambience, never to silence")
        self.assertAlmostEqual(float(inside.max()), .1 * plan.QUIET_FLOOR, places=5)
        self.assertGreater(np.max(sc.buses["music"]), .01)
        self.assertTrue(np.all(sc.buses["proof"] == .1))

    def test_studio_audio_before_narration(self):
        self.save(self.cue)
        x = np.zeros((SR, 2), dtype="f")
        plan.apply(self.root, background=x, settings={"music": .3})
        self.assertAlmostEqual(x.max(), .045, places=5)
        for cfg in ({"bed": "assets/cue.wav"}, {"music": 0}):
            with self.assertRaises(ValueError):
                plan.apply(self.root, background=x, settings=cfg)

    def test_no_loop_and_no_invalid_edit(self):
        for bad in [dict(offset=1.6), dict(file="../cue.wav"), dict(end=.24),
                    dict(start=-1), dict(gain=float("nan")), dict(start=True),
                    dict(fadeIn=.45), dict(loop=True), dict(end=2), dict(kind="bell"),
                    dict(reason=""), dict(fadeOut=-.01)]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.save(dict(self.cue, **bad))
                plan.apply(self.root, score=music.Score(1))

    def test_no_doubled_track(self):
        self.save(self.cue, dict(self.cue, start=.35))
        with self.assertRaisesRegex(ValueError, "overlapping music"):
            plan.apply(self.root, score=music.Score(1))
        self.save(self.cue)
        sc = music.Score(1)
        sc.buf[:] = .1
        with self.assertRaisesRegex(ValueError, "existing score"):
            plan.apply(self.root, score=sc)

    def test_regular_pulse_and_unmodulated_carrier(self):
        t = np.arange(12*SR) / SR
        x = np.column_stack([np.sin(2*np.pi*t*220)]*2)
        self.assertFalse(plan.pulse_notes(x))
        self.assertFalse(plan.pulse_notes(x * np.sin(np.pi*t[:,None]/12)))
        for hz in (.5, 1, 1.5, 2.5):
            notes = plan.pulse_notes(x * (1+.3*np.sin(2*np.pi*hz*t[:,None])))
            self.assertIn(f"{hz:.2f} Hz", notes[0])

    def test_coast_example_and_quiet(self):
        x = np.zeros((round(21.9*SR), 2), dtype="f")
        self.assertEqual(plan.apply(EXAMPLES, background=x), [])
        self.assertFalse(np.any(x[round(10.7*SR):round(13.12*SR)]))
        self.assertGreater(x[16*SR:18*SR].std(), x[SR:6*SR].std())

    def test_board_lists_timed_sounds(self):
        self.save(self.cue, quiet=[dict(start=.8, end=.9, reason="Rest")])
        f = dict(duration=1, fps=30, language="en", layout="wide", shots=[dict(at=0, kind="test")], title="test")
        with redirect_stdout(io.StringIO()):
            editor.board(f, self.root, self.root, [])
        text = (self.root / "board.md").read_text()
        self.assertIn("music cue.wav", text)
        self.assertIn("quiet 0.8", text)

    def test_music_continuity(self):
        P = plan.SR
        def m(a, b, down=3.0):
            return (round(a*P), round(b*P), "music", Path("cue.wav"), 0, 1, (P, round(down*P)))
        n = round(400*P)
        # The Diolkos plan left music out for 28 s at a time.
        diolkos = [m(0, 226.1, 2.2), m(232.6, 271.2), m(299.6, 311.6, 2.5), m(311.6, 400)]
        with self.assertRaisesRegex(ValueError, "No music from 271.2s until 299.6s"):
            plan.music_continuity(diolkos, n)
        plan.music_continuity([m(0, 100), m(100, 200), m(200, 400)], n)
        with self.assertRaisesRegex(ValueError, "stops at 100.0s"):
            plan.music_continuity([m(0, 100, .3), m(102, 400)], n)
        with self.assertRaisesRegex(ValueError, "to the end of the film"):
            plan.music_continuity([m(0, 300)], n)

    def test_under_lowers_music_without_silence(self):
        t = np.arange(12*SR) / SR
        x = .2*np.sin(t*(2*np.pi*220))
        sf.write(self.root / "assets/long.wav", np.column_stack([x, x]), SR, subtype="FLOAT")
        obj = {"cues": [dict(kind="music", file="assets/long.wav", start=0, end=12, fadeIn=.1, fadeOut=.1,
                             reason="Under the whole scene.")],
               "under": [dict(start=3, end=9, level=.2, reason="Let the numbers carry.")]}
        (self.root / "sound-plan.json").write_text(json.dumps(obj))
        buf = np.zeros((12*SR, 2), dtype="f")
        plan.apply(self.root, background=buf, settings={"music": 1})
        peak = lambda a, b: float(np.abs(buf[int(a*SR):int(b*SR)]).max())
        self.assertAlmostEqual(peak(1, 2), .2, places=2)
        self.assertAlmostEqual(peak(5.5, 6.5), .04, places=2)
        self.assertGreater(peak(5.5, 6.5), .03)
        self.assertGreater(peak(3.5, 4), peak(5.5, 6.5))
        self.assertAlmostEqual(peak(10, 11), .2, places=2)
        for bad in ({"level": 0}, {"end": 4}):
            obj["under"] = [{**dict(start=3, end=9, level=.2, reason="r"), **bad}]
            (self.root / "sound-plan.json").write_text(json.dumps(obj))
            with self.assertRaises(ValueError):
                plan.apply(self.root, background=np.zeros((12*SR, 2), dtype="f"), settings={"music": 1})

    def test_old_music_gain_alone_cannot_invent_audio(self):
        with self.assertRaisesRegex(ValueError, "Silent mix"):
            sound.mix(dict(duration=1, score=dict(music=1, pulse=True)), self.root, self.root)


if __name__ == "__main__":
    unittest.main()
