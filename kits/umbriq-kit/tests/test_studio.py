"""Run from the kit root with python3 -m unittest discover -s tests."""

import copy, json, os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from scripts import voice, fetch_sat_map, sound
import studio


class DubVoiceTests(unittest.TestCase):
    def test_dub_needs_its_own_voice(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "film"
            src.mkdir()
            self.assertIsNone(studio.dub_voice_problem({"language": "eng"}, src))
            self.assertIn("English only", studio.dub_voice_problem({"language": "rus"}, src))
            (src / "voice").mkdir()
            (src / "voice" / "speaker.json").write_text(json.dumps({"style": "a native Russian narrator"}))
            self.assertIsNone(studio.dub_voice_problem({"language": "rus"}, src))


class TrackTests(unittest.TestCase):
    def test_dubs_become_extra_audio_tracks(self):
        import subprocess
        f = {"language": "eng", "duration": 4.0}
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            src = d / "film"
            src.mkdir()
            main = d / "film.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=size=320x180:rate=24:duration=4",
                            "-f", "lavfi", "-i", "sine=duration=4:sample_rate=48000", "-ac", "2",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(main)], check=True)
            def tone(name, secs):
                subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                                f"sine=frequency=500:duration={secs}:sample_rate=48000", "-ac", "2", str(d / name)], check=True)
                return str(d / name)
            kk, ru, long = tone("kk.wav", 3.8), tone("ru.wav", 4), tone("long.wav", 5)
            studio.tracks("film", f, src, main, [kk + "=kaz", ru + "=rus"])
            meta = studio.probe(d / "film-all-languages.mp4")
            audio = [s for s in meta["streams"] if s["codec_type"] == "audio"]
            self.assertEqual([a["tags"]["language"] for a in audio], ["eng", "kaz", "rus"])
            self.assertEqual([a["disposition"]["default"] for a in audio], [1, 0, 0])
            self.assertRaises(ValueError, studio.tracks, "film", f, src, main, [long + "=rus"])
            self.assertRaises(ValueError, studio.tracks, "film", f, src, main, [ru + "=eng"])


class FilmTests(unittest.TestCase):
    def setUp(self):
        self.src = studio.PROJECTS / "vajont"
        self.f = json.loads(studio.read(self.src / "film.json"))

    def test_projects(self):
        for p in [
            self.src,
            studio.PROJECTS / "vault",
            studio.PROJECTS / "compass",
            studio.PROJECTS / "london",
            studio.PROJECTS / "soundings",
        ]:
            f = json.loads(studio.read(p / "film.json"))
            studio.validate(f)
            self.assertGreaterEqual(len(studio.samples(f)), len(f["shots"]))
            for file in f.get("images", {}).values():
                self.assertTrue((p / "assets" / file).is_file())

    def test_bad_cuts(self):
        self.f["shots"][1]["at"] = 0
        self.assertRaises(ValueError, studio.validate, self.f)

    def test_captions(self):
        txt = studio.read(self.src / "captions.srt")
        self.assertEqual(studio.subtitles(txt, 9), 3)
        self.assertRaises(ValueError, studio.subtitles, txt, 8)
        self.assertRaises(
            ValueError, studio.subtitles, txt.replace("02,140", "01,140"), 9
        )

    def test_clock(self):
        self.assertEqual(studio.frame_count(self.f), 270)
        self.assertIn(269, studio.samples(self.f, True))
        self.f["duration"] = 9.003
        self.assertRaises(ValueError, studio.validate, self.f)

    def test_full_hd_master(self):
        self.assertEqual(studio.dimensions(self.f), (1920, 1080))        # default output: full HD
        self.assertEqual(studio.dimensions(dict(self.f, output=480)), (854, 480))
        self.f["layout"] = "vertical"
        self.assertEqual(studio.dimensions(self.f), (1080, 1920))
        self.assertEqual(studio.dimensions(dict(self.f, output=480)), (480, 854))

    def test_reuse(self):
        before = studio.fingerprint(self.src, self.f)
        self.f["score"]["music"] = 0
        self.assertEqual(studio.fingerprint(self.src, self.f), before)
        self.f["shots"][0]["title"] = "Different"
        self.assertNotEqual(studio.fingerprint(self.src, self.f), before)

    def test_map(self):
        self.assertEqual(fetch_sat_map.pixel(0, 0, 3), (1024, 1024))
        self.assertLess(fetch_sat_map.pixel(40, 20, 3)[1], 1024)

    def test_no_clipping(self):
        with tempfile.TemporaryDirectory() as folder:
            self.f.update(duration=2, cues=[], score={"music": 0})
            self.assertRaises(ValueError, sound.mix, self.f, self.src, Path(folder))

    def test_redact(self):
        self.assertNotIn("dummy", voice.sanitized("Bearer dummy", "dummy"))

    def test_speaker_settings(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "voice").mkdir()
            (Path(d) / "voice" / "speaker.json").write_text(json.dumps({"voice_id": "abc", "reference_clip": "me.wav", "web_app_url": "https://voice.example.org"}))
            p, sp = voice.find_speaker(d)
            self.assertEqual(sp["voice_id"], "abc")
            self.assertTrue(sp["reference_clip"].endswith("me.wav") and Path(sp["reference_clip"]).is_absolute())
            self.assertIn("never flat", sp["style"])
            self.assertEqual(sp["web_app_url"], "https://voice.example.org")

    def test_request(self):
        # The web app is never contacted: synth_lines is replaced by a fake that records the text it was given.
        seen = {}

        def fake(lines, out_dir, project_dir=None, notes=None):
            seen["lines"] = lines
            seen["notes"] = notes
            raise RuntimeError("stop before any audio")

        with tempfile.TemporaryDirectory() as d, patch.object(voice, "synth_lines", side_effect=fake):
            src = Path(d) / "narration.txt"
            src.write_text("In 1919 the tank burst.\nIt held 2.3 million gallons.\n")
            out = Path(d) / "take.mp3"
            self.assertRaises(RuntimeError, voice.generate, src, out)
            self.assertEqual(len(seen["lines"]), 2)
            self.assertIn("nineteen nineteen", seen["lines"][0])
            self.assertNotRegex(" ".join(seen["lines"]), r"\d")
            self.assertFalse(out.exists())
            src.write_text("[slower, let the number land] It held 2.3 million gallons.\n\n"
                           "Why did nobody move?\n[pause 1.8]\nThen the rivets went.\n")
            self.assertRaises(RuntimeError, voice.generate, src, out)
            self.assertEqual(seen["notes"], ["slower, let the number land", "", ""])
            self.assertNotIn("slower", " ".join(seen["lines"]))
            plan = voice.script_plan(src.read_text())
            self.assertEqual([round(g, 2) for _n, _t, g in plan], [1.1, 1.8, 0.45])

    def test_flat_take_is_flagged(self):
        import numpy as np, soundfile as sf
        from scripts import voice_check
        rng = np.random.default_rng(1)
        def take(lively):
            out = []
            for _ in range(24):
                f = 140 * (2 ** (rng.normal(0, 2.5) / 12) if lively else 1)
                g = .5 * 10 ** (rng.normal(0, 3) / 20) if lively else .5
                d = rng.uniform(1.2, 3.5) if lively else 2.2
                t = np.arange(int(d * 16000)) / 16000
                out += [g * .3 * sum(np.sin(j * 2 * np.pi * f * t) / j for j in range(1, 6)),
                        np.zeros(int(rng.uniform(.3, 1.4) * 16000 if lively else 9600))]
            return np.concatenate(out)
        with tempfile.TemporaryDirectory() as d:
            sf.write(f"{d}/flat.wav", take(False), 16000)
            sf.write(f"{d}/lively.wav", take(True), 16000)
            flat, lively = voice_check.liveliness(f"{d}/flat.wav"), voice_check.liveliness(f"{d}/lively.wav")
            self.assertTrue(flat["flat_stretches"] and flat["same_pauses"])
            self.assertEqual(lively["verdict"], "PASS")

    def test_tiring_script_is_flagged(self):
        flat = ["The ships came up the ramp on a long wooden cradle pulled by men. " * 8]
        self.assertTrue(any("words long" in w for w in voice.script_warnings(flat)))
        long = [" ".join(["word"] * 80) + "."]
        self.assertTrue(any("Split it" in w for w in voice.script_warnings(long)))
        self.assertFalse(voice.script_warnings(["Short.", "A longer sentence that builds and builds toward its end.", "Why?"]))

if __name__ == "__main__":
    unittest.main()
