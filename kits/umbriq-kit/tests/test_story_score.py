from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

from nk import music
from pipeline import speech, soundplan as plan, tts
from scripts import voice

SR = plan.SR


class StoryScore(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "assets").mkdir()
        self.file = self.root / "sound-plan.json"

    def sections(self):
        for name, channel in (("a",0), ("b",1)):
            x = np.zeros((SR*4,2), dtype="f")
            x[:,channel] = .15
            sf.write(self.root / f"assets/{name}.wav",x,SR,subtype="FLOAT")
        return {"cues":[dict(kind="music",file="assets/a.wav",start=0,end=4,reason="Setup"),
                        dict(kind="music",file="assets/b.wav",start=3,end=7,crossfade=1,reason="Turn")]}

    def test_equal_power_and_lowering_across_both_engines(self):
        obj = self.sections()
        for level in (1,.45):
            if level<1:
                obj["under"] = [dict(start=1,end=6,reason="Confession")]
            self.file.write_text(json.dumps(obj))
            sc = music.Score(7)
            plan.apply(self.root,score=sc)
            buf = np.zeros_like(sc.buf)
            plan.apply(self.root,background=buf,settings={"music":1})
            np.testing.assert_allclose(sc.buf,buf)
            np.testing.assert_allclose(np.linalg.norm(buf[3*SR:4*SR],axis=1),.15*level,atol=1e-6)

    def test_invalid_join_or_gap(self):
        for start in (2.8,4.1):
            obj=self.sections()
            obj["cues"][1]["start"]=start
            if start>4:
                del obj["cues"][1]["crossfade"]
            self.file.write_text(json.dumps(obj))
            with self.assertRaises(ValueError):
                plan.read(self.root,7*SR)

    def test_dark_or_shrill_tones_and_internal_silence(self):
        for hz, label in [(60,"hum"),(1600,"ping")]:
            wave = np.sin(np.arange(4*SR)*2*np.pi*hz/SR)
            self.assertIn(label,plan.tone_notes(np.column_stack([wave,-wave]),"amb")[0])
        with self.assertRaisesRegex(ValueError,"silent"):
            plan.check_silence(np.zeros((SR,2)), "Track")

    def test_no_stock_tones(self):
        sc=music.Score(3,ui=True)
        sc.hit(0)
        sc.tick(0)
        sc.pop(0)
        sc.rumble(0,2)
        sc.pad([60],0,2)
        music.drone(sc,"C",0,2)
        self.assertFalse(any(np.any(x) for x in sc.buses.values()))

    def test_notes_never_spoken_and_cache_changes(self):
        keys=[]
        def capture(lines, folder, project, notes):
            keys.append(folder)
            self.assertEqual(lines,["The door opened."])
            self.assertIn(notes[0],voice.DELIVERY)
            raise RuntimeError("offline")
        with patch.object(voice,"synth_lines",side_effect=capture):
            for mood in ("hope","loss"):
                raw=f"[{mood}] The door opened."
                self.assertEqual(speech.caption_text(raw),"The door opened.")
                with self.assertRaisesRegex(SystemExit,"offline"):
                    tts.narrate([raw],self.root/"voice.wav")
                self.assertIn(voice.DELIVERY[mood],voice.performance("Warm",mood))
        self.assertNotEqual(*keys)
