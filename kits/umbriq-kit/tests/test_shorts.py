import sys
"""Tests for the Shorts pipeline: speech normalisation, the word list, QA proofreading and caption checks, the mix
rules. They need no voice or speech models:  python3 -m unittest tests.test_shorts"""
import json, os, tempfile, unittest
import numpy as np
from pipeline import speech, qa, mix


def say(s):
    return speech.prepare(s, {})[0]


class Normalise(unittest.TestCase):
    def test_years(self):
        self.assertIn("nineteen seventy", say("In 1970 the plan changed."))
        self.assertIn("two thousand and eight", say("In 2008 it closed.").replace("two thousand eight", "two thousand and eight"))
        self.assertIn("nineteen oh five", say("In 1905 he wrote it."))
        self.assertNotIn("one thousand", say("By 1983 the radar was new."))

    def test_decades_and_ranges(self):
        self.assertIn("nineteen sixties", say("the 1960s"))
        self.assertIn("eighties", say("the '80s"))
        self.assertNotRegex(say("from 1914 to 1918"), r"\d")

    def test_plain_numbers_and_units(self):
        out = say("It weighs 12 kg and runs at 35 km/h.")
        self.assertNotRegex(out, r"\d")
        self.assertIn("kilograms", out)
        self.assertIn("kilometres per hour", out)

    def test_letters(self):
        self.assertNotIn(" uh", " " + say("Play the note A on the piano."))

    def test_written_spoken_pairs(self):
        line = "Named {Przewalski's|sheh-VAL-skee's} horse."
        self.assertEqual(speech.caption_text(line), "Named Przewalski's horse.")
        self.assertIn("sheh-VAL-skee", speech.prepare(line, {})[0])

    def test_no_digits_left(self):
        for l in ["On 26 September 1983 at 00:15", "About 2.3 million gallons", "1/3 of the 100 m track",
                  "WWII ended in 1945", "Apollo 11 landed in July 1969"]:
            self.assertNotRegex(say(l), r"\d", l)


class Lexicon(unittest.TestCase):
    def test_review_words_present(self):
        lex = speech.load_lexicon()
        low = {k.lower() for k in lex}
        for w in ["tenge", "shanyrak", "kerege", "przewalski's", "dzhanibekov", "ariane", "bouba", "kiki", "qwerty",
                  "dvorak", "champollion", "cartouche", "mauna kea", "syene", "diomede"]:
            self.assertIn(w, low, w)

    def test_entries_are_used(self):
        lex = speech.load_lexicon()
        spoken, segs, _ = speech.prepare("Champollion read the cartouche.", lex)
        say = {k.lower(): e["say"] for k, e in lex.items()}
        self.assertIn(say["champollion"], spoken)
        self.assertNotIn("Champollion", spoken)
        self.assertTrue(all(k == "text" for k, _ in segs))


class VoiceRoute(unittest.TestCase):
    """Only the channel's Fish Audio web app and recordings make narration; no local voice or speech-check model."""

    def test_engines(self):
        from pipeline import tts
        self.assertEqual(tts.ENGINES, ("fish-web", "file"))
        self.assertEqual(tts.CHANNEL["engine"], "fish-web")
        with self.assertRaises(SystemExit):
            tts.narrate(["A line."], os.path.join(tempfile.mkdtemp(), "v.wav"), engine="kokoro")

    def test_no_model_dependencies(self):
        from pathlib import Path
        root = Path(__file__).resolve().parent.parent
        self.assertFalse((root / "pipeline" / "stt.py").exists())
        req = (root / "requirements.txt").read_text().lower()
        for name in ("kokoro", "sherpa", "whisper"):
            self.assertNotIn(name, req)
        for p in list((root / "pipeline").glob("*.py")) + list((root / "nk").glob("*.py")) + [root / "shorts.py"]:
            code = p.read_text(encoding="utf-8").lower()
            for name in ("kokoro_onnx", "sherpa_onnx", "faster_whisper"):
                self.assertNotIn(name, code, p.name)


class Proofread(unittest.TestCase):
    def items(self, texts):
        r = qa.Report()
        qa.proofread(r, [("on-screen text", t) for t in texts])
        return [i["msg"] for i in r.items if i["level"] in (qa.FAIL, qa.WARN)]

    def test_one_plural(self):
        self.assertTrue(any("singular" in m for m in self.items(["1 layers"])))
        self.assertTrue(any("singular" in m for m in self.items(["after 1 folds"])))
        self.assertFalse(self.items(["1 layer", "2 layers", "1.5 litres", "1 class"]))

    def test_doubled_and_spaces(self):
        self.assertTrue(self.items(["the the end"]))
        self.assertTrue(self.items(["two  spaces"]))
        self.assertFalse(self.items(["nineteen nineteen", "had had"]))

    def test_counter_groups(self):
        r = qa.Report()
        qa.proofread(r, [("on-screen text", f"clock  {x}.0 s") for x in range(20)])
        self.assertEqual(sum(1 for i in r.items if "stray space" in i["msg"]), 1)


class Captions(unittest.TestCase):
    def test_fast_caption_flagged(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "c.srt")
        open(p, "w").write("1\n00:00:00,000 --> 00:00:00,500\nThis caption is far too fast to read\n\n")
        r = qa.Report()
        qa.check_captions(r, p)
        self.assertTrue(r.items)


class Mix(unittest.TestCase):
    def test_rules_match_review(self):
        R = mix.RULES
        self.assertEqual(R["music_under_speech"], -30.0)
        self.assertEqual(R["music_under_gap"], -28.0)
        self.assertEqual(R["check_music_range"], [-34.0, -27.0])
        self.assertLessEqual(R["amb_lowpass"], 5000)
        self.assertLessEqual(R["amb_under"], -20)

    def test_music_ducked(self):
        sr = 48000
        t = np.arange(sr * 4) / sr
        d = tempfile.mkdtemp()
        import soundfile as sf
        voice = (0.3 * np.sin(2 * np.pi * 200 * t) * (t < 2)).astype(np.float32)
        music = (0.3 * np.sin(2 * np.pi * 330 * t)).astype(np.float32)
        sf.write(os.path.join(d, "v.wav"), voice, sr)
        sf.write(os.path.join(d, "m.wav"), np.stack([music, music], 1), sr)
        rep = mix.mix(os.path.join(d, "v.wav"), {"music": os.path.join(d, "m.wav")}, [(0.0, 2.0)],
                      os.path.join(d, "out.wav"), dur=4.0)
        self.assertTrue(rep["music_ok"], rep)
        self.assertAlmostEqual(rep["buses"]["music"]["under_voice_speech_db"], -30, delta=1.0)


class VoiceDesignTest(unittest.TestCase):
    def test_design_writes_project_voice(self):
        import subprocess, tempfile
        from pathlib import Path
        from unittest.mock import patch
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
        import voice
        with tempfile.TemporaryDirectory() as d:
            mp3 = Path(d) / "s.mp3"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=220:d=12", "-c:a", "libmp3lame", str(mp3)], check=True)
            seen = {}
            def fake(url, payload, timeout=180):
                seen.update(payload)
                return 200, "audio/mpeg", mp3.read_bytes()
            with patch.object(voice, "_post", side_effect=fake):
                clip, sp, sec = voice.design_voice("young man, bright and quick", Path(d) / "film")
                self.assertEqual(seen["instructions"], "young man, bright and quick")
                self.assertEqual((seen["voice"], seen["refAudioData"]), ("", None))
                path, settings = voice.find_speaker(Path(d) / "film")
                self.assertEqual(path, sp)
                self.assertTrue(Path(settings["reference_clip"]).exists())
                with self.assertRaises(ValueError):
                    voice.design_voice("another voice entirely", Path(d) / "film")


if __name__ == "__main__":
    unittest.main()
