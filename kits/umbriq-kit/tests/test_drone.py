"""Render short deterministic fragments and measure the actual background signal."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from nk import music as M
from scripts import editor, sound


def legacy_score(*args, **kwargs):
    sc = M.Score(*args, **kwargs)
    sc.legacy_tones = True
    return sc


class DroneTests(unittest.TestCase):
    def test_single_oscillator(self):
        sc = legacy_score(4)
        # A four-second, 440 Hz tone should have just the fundamental when dark.
        with mock.patch.object(M, "hz", wraps=M.hz) as pitches:
            sc.pad([69, 69], 0, 3.8, a=.2, r=.2, bright=0)
        pitches.assert_called_once_with(69)
        wave = sc.buf[M.SR:3*M.SR, 0]
        spectrum = np.abs(np.fft.rfft(wave))
        self.assertEqual(int(spectrum.argmax()), 880)
        level = spectrum[880]
        spectrum[880] = 0
        self.assertLess(spectrum.max(), level * .00001)
        np.testing.assert_array_equal(sc.buf[:, 0], sc.buf[:, 1])

    def test_chord_tempo_bells_and_legacy_styles(self):
        with mock.patch.object(M.Score, 'bell', side_effect=AssertionError('bell')):
            for method in ('pluck', 'bass', 'piano', 'kick', 'snare', 'square', 'hat', 'tri'):
                patcher = mock.patch.object(M.Score, method, side_effect=AssertionError(method))
                patcher.start()
                self.addCleanup(patcher.stop)
            ref = legacy_score(3)
            M.drone(ref, 'Dm', 0, 3, seed=81)
            self.assertGreater(np.max(np.abs(ref.buf)), .01)
            for style in ['piano','arp','lofi','chip','ambient','pad','drone']:
                with self.subTest(style=style):
                    sc = legacy_score(3)
                    M.progression(sc, ['Dm', 'unused-chord'], 240, 0, 3, style=style, seed=81, bells=True)
                    np.testing.assert_array_equal(sc.buf, ref.buf if style=="drone" else np.zeros_like(ref.buf))
                    self.assertFalse(sc.events)
                    self.assertFalse(any(np.any(b) for k,b in sc.buses.items() if k!='music'))

    def test_legacy_bell_calls_stay_silent(self):
        sc = legacy_score(.5)
        sc.bell(69, 0)
        self.assertFalse(np.any(sc.buf))
        self.assertFalse(sound.enabled({'type':'bell'}, {'accents':True}))

    def test_irregular_windows(self):
        n = 240 * M.SR
        windows = list(M._swells(n, np.random.default_rng(25)))
        spans = np.array([(end-start) / M.SR for start,end in windows])
        self.assertGreater(len(windows), 8)
        self.assertTrue(np.all((spans >= 6) & (spans <= 20)))
        self.assertGreater(np.ptp(spans), 3)
        self.assertTrue(all(b < c for (a,b),(c,d) in zip(windows,windows[1:])))
        self.assertEqual(len(set(np.diff([a for a,b in windows]))), len(windows)-1)

    def test_boundaries_and_gain(self):
        sc = legacy_score(1)
        M.progression(sc, [], 0, 0, 1)
        M.progression(sc, ['C'], 0, 0, 1, gain=0)
        M.progression(sc, 'C', None, 1, .2)
        self.assertFalse(np.any(sc.buf))
        M.drone(sc, 'C', .1, .55, seed=4)
        self.assertTrue(np.all(np.isfinite(sc.buf)))
        self.assertFalse(np.any(sc.buf[:4801]))
        self.assertFalse(np.any(sc.buf[26399:]))
        self.assertGreater(np.max(np.abs(sc.buf)), .01)
        other = legacy_score(1)
        M.drone(other, 'C', .1, .55, seed=4, gain=.5)
        np.testing.assert_allclose(other.buf, .5*sc.buf)
        M.drone(other, 'Dm', -.3, 12)
        self.assertTrue(np.all(other.buf[[0,-1]]==0))

    def test_short_preview_and_stem_path(self):
        sc = legacy_score(.25)
        M.drone(sc, 'Cm', 0, .25)
        sc.fade(.3, 1.1)
        self.assertTrue(np.any(sc.buf))
        self.assertTrue(np.all(sc.buf[[0,-1]]==0))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'music.wav'
            self.assertEqual(sc.write(path)['music'], str(path))
            self.assertTrue((path.parent/'music-stems.json').exists())

    def test_no_periodic_amplitude_pulse(self):
        # At 150 Hz, each 100 ms window contains exactly 15 cycles.
        n = M.SR*12
        out = np.zeros((n,2),dtype=np.float32)
        midi = 69 + 12*np.log2(150/440)
        M.drone_into(out,[midi],seed=23)
        segment = out[3*M.SR:-3*M.SR, 0]
        power = np.mean(segment.reshape(-1,4800)**2,axis=1)
        self.assertLess(np.ptp(power)/power.mean(), .00001)
        self.assertLess(np.max(np.abs(np.diff(segment))), .002)

    def test_independent_of_bar_grid_and_reproducible(self):
        out = np.zeros((M.SR*16,2),np.float32)
        notes = M.chord('Dm',3)
        M.drone_into(out, notes, seed=27)
        again = np.zeros_like(out)
        M.drone_into(again, notes, seed=27)
        np.testing.assert_array_equal(out, again)
        again.fill(0)
        M.drone_into(again, notes, seed=6)
        self.assertGreater(float(np.mean(np.abs(out-again))), .001)
        self.assertFalse(np.array_equal(out[3*M.SR:6*M.SR], out[6*M.SR:9*M.SR]))
        # Test modulation of the actual mix, after removing the overall fades.
        env = np.sqrt(np.mean(out.reshape(-1,4800,2)**2,axis=(1,2)))[30:-30]
        spectrum = np.abs(np.fft.rfft((env/env.mean()-1)*np.hanning(len(env))))
        band = np.fft.rfftfreq(len(env),d=.1)
        self.assertLess(np.max(spectrum[(band>=.5)&(band<=2)])/len(env), .01)

    def test_studio_has_no_automatic_bed_with_legacy_pulse_and_bell(self):
        f={'duration':3.,'score':{'music':.65, 'pulse':True, 'accents':True,
             'semitones':2, 'seed':7, 'fade':.25},'cues':[{'type':'bell','t':.5},{'type':'cloth','t':2.8,'duration':.1}]}
        self.assertEqual(editor.cue_notes(f), [])
        written = []
        def capture(args, **kwargs):
            if 'input' in kwargs:
                written.append(np.frombuffer(kwargs['input'],dtype='<f4').reshape(-1,2))
        fields = dict(input_i=-25, input_lra=2, input_tp=-10, input_thresh=-36, target_offset=0)
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(sound,'ff',side_effect=capture), \
             mock.patch.object(sound,'analyze',return_value=fields):
            sound.mix(f,Path(tmp),Path(tmp))
        expected = np.zeros_like(written[0])
        np.testing.assert_array_equal(written[0][:-12000],expected[:-12000])
        self.assertFalse(np.any(written[0][-1]))


if __name__=='__main__':
    unittest.main()
