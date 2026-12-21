"""Procedural score and sound effects (48 kHz stereo numpy), kept on separate buses.

Buses (the mixer in pipeline/mix.py sets their levels against the voice, so write them at any level):
  music  - chords, melody, drums. Ducked about 30 dB under the voice, gently low-passed.
  amb    - wind, rain, room tone, rumble. Low-passed at 4.5 kHz and kept far under the voice.
  hit    - a single meaningful physical hit (the manhole CLUNK). Budget: about one per 8 seconds.
  ui     - decorative clicks, ticks, pops, whooshes. Legacy synthetic accents are disabled.
  proof  - the sound IS the demonstration (a live interval, a hum cancelling to silence). Never ducked,
           never filtered, never budget-limited.

Effects pick their own bus (tick/pop/whoosh -> ui, boom -> hit, wind/rumble -> amb). To put any sound on a bus:
    with sc.on("proof"):
        sc.add(t, hum)
"""
import contextlib
import numpy as np

SR = 48000
NOTE = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}


def hz(n):
    """MIDI number -> Hz."""
    return 440.0 * 2 ** ((n - 69) / 12)


def chord(name, octave=4):
    """'Am', 'F', 'C7', 'Gsus4', 'Dm7', 'Emaj7' -> list of midi numbers."""
    root = name[0] + (name[1] if len(name) > 1 and name[1] in "#b" else "")
    q = name[len(root):]
    r = NOTE[root.replace("b", "")] - (1 if "b" in root[1:] else 0) + 12 * (octave + 1)
    iv = {"": [0, 4, 7], "m": [0, 3, 7], "7": [0, 4, 7, 10], "m7": [0, 3, 7, 10], "maj7": [0, 4, 7, 11],
          "sus4": [0, 5, 7], "sus2": [0, 2, 7], "add9": [0, 4, 7, 14], "m9": [0, 3, 7, 10, 14], "dim": [0, 3, 6],
          "5": [0, 7, 12]}[q]
    return [r + i for i in iv]


BUSES = ("music", "amb", "hit", "ui", "proof")
ROLE = {"tick": "ui", "pop": "ui", "whoosh": "ui", "boom": "hit", "wind": "amb", "rumble": "amb"}
HIT_EVERY = 8.0       # seconds per meaningful hit
UI_MAX = 6            # decorative sounds allowed per film even when UI_SOUNDS is on


class Score:
    def __init__(self, dur, seed=1, ui=False):
        self.n = round(dur * SR)
        self.dur = dur
        self.buses = {b: np.zeros((self.n, 2), np.float32) for b in BUSES}
        self.cur = "music"
        self.legacy_tones = False
        self.ui = ui
        self.events = []          # (bus, t, name, kept)
        self.rng = np.random.default_rng(seed)

    @property
    def buf(self):
        return self.buses[self.cur]

    @buf.setter
    def buf(self, v):
        self.buses[self.cur] = v

    @contextlib.contextmanager
    def on(self, bus):
        assert bus in BUSES, bus
        prev, self.cur = self.cur, bus
        try:
            yield self
        finally:
            self.cur = prev

    def _role(self, name, t):
        """Route an effect to its bus and decide whether the budget lets it through."""
        bus = ROLE.get(name, "music") if self.cur == "music" else self.cur
        kept = True
        if bus == "ui":
            used = sum(1 for e in self.events if e[0] == "ui" and e[3])
            kept = self.ui and used < UI_MAX
        elif bus == "hit":
            used = sum(1 for e in self.events if e[0] == "hit" and e[3])
            kept = used < max(1, int(self.dur / HIT_EVERY))
        if bus != "proof" and name in {"wind", "rumble", "boom", "tick", "pop", "whoosh", "hit"}:
            kept = False
        self.events.append((bus, round(t, 2), name, kept))
        return bus, kept

    def add(self, t, s, gain=1.0, pan=0.0):
        i = int(t * SR)
        if i >= self.n or i + len(s) <= 0:
            return
        if i < 0:
            s, i = s[-i:], 0
        k = min(self.n - i, len(s))
        if s.ndim == 1:
            self.buf[i:i + k, 0] += s[:k] * gain * np.sqrt(0.5 * (1 - pan))
            self.buf[i:i + k, 1] += s[:k] * gain * np.sqrt(0.5 * (1 + pan))
        else:
            self.buf[i:i + k] += s[:k] * gain

    # ---------------- voices
    @staticmethod
    def env(n, a=0.01, r=0.3, d=None, sus=1.0):
        t = np.arange(n) / SR
        e = np.minimum(1, t / max(a, 1e-4))
        if d is not None:
            e = e * (sus + (1 - sus) * np.exp(-t / d))
        rel = np.clip((n / SR - t) / max(r, 1e-4), 0, 1)
        return (e * rel).astype(np.float32)

    def pad(self, notes, t, dur, gain=0.08, bright=0.35, a=1.2, r=1.5):
        """One phase-stable voice per distinct pitch. dur precedes the release."""
        if not self.legacy_tones and self.cur != "proof":
            return
        notes = tuple(dict.fromkeys(notes))
        if not notes or dur <= 0 or not gain:
            return
        start = int(t * SR)
        end = start + round((dur + max(0., r)) * SR)
        if start >= self.n or end <= 0:
            return
        target = self.buf[max(0, start):min(self.n, end)]
        for m in notes:
            _tone(target, hz(m), self.rng.uniform(0, 2*np.pi), gain/len(notes),
                  bright, a, r, offset=max(0, -start))

    def pluck(self, m, t, dur=1.2, gain=0.12, pan=0.0, bright=0.5):
        n = int(dur * SR)
        tt = np.arange(n) / SR
        f = hz(m)
        s = np.zeros(n, np.float32)
        for k in range(1, 7):
            s += (bright ** (k - 1)) * np.sin(2 * np.pi * f * k * tt) * np.exp(-tt * (2.5 + 1.8 * k))
        s *= self.env(n, a=0.003, r=0.05)
        self.add(t, s, gain, pan)

    def piano(self, m, t, dur=2.5, gain=0.13, pan=0.0):
        n = int(dur * SR)
        tt = np.arange(n) / SR
        f = hz(m)
        s = np.zeros(n, np.float32)
        for k, amp in zip(range(1, 8), (1, .5, .32, .2, .12, .08, .05)):
            fk = f * k * (1 + 0.0004 * k * k)
            s += amp * np.sin(2 * np.pi * fk * tt) * np.exp(-tt * (0.9 + 0.7 * k))
        s *= self.env(n, a=0.004, r=0.2)
        self.add(t, s, gain, pan)

    def bell(self, m, t, dur=3.0, gain=0.08, pan=0.0):
        """Compatibility for old scores. Bell cues stay silent."""
        return None

    def bass(self, m, t, dur=0.8, gain=0.16):
        n = int(dur * SR)
        tt = np.arange(n) / SR
        f = hz(m)
        s = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt)
        self.add(t, (s * self.env(n, 0.01, 0.12, d=0.6, sus=0.6)).astype(np.float32), gain)

    def square(self, m, t, dur=0.2, gain=0.05, pan=0.0, duty=0.5):
        n = int(dur * SR)
        tt = np.arange(n) / SR
        ph = (hz(m) * tt) % 1.0
        s = np.where(ph < duty, 1.0, -1.0).astype(np.float32)
        self.add(t, s * self.env(n, 0.002, 0.03, d=dur, sus=0.5), gain, pan)

    def tri(self, m, t, dur=0.2, gain=0.08):
        n = int(dur * SR)
        tt = np.arange(n) / SR
        ph = (hz(m) * tt) % 1.0
        s = (4 * np.abs(ph - 0.5) - 1).astype(np.float32)
        self.add(t, s * self.env(n, 0.002, 0.03), gain)

    def noise(self, n):
        return self.rng.normal(0, 1, n).astype(np.float32)

    def kick(self, t, gain=0.35):
        n = int(0.35 * SR)
        tt = np.arange(n) / SR
        f = 45 + 90 * np.exp(-tt * 30)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
        self.add(t, s.astype(np.float32), gain)

    def hat(self, t, gain=0.05, pan=0.2, dec=40):
        n = int(0.08 * SR)
        x = self.noise(n)
        x = x - np.convolve(x, np.ones(4) / 4, "same")
        self.add(t, x * np.exp(-np.arange(n) / SR * dec), gain, pan)

    def snare(self, t, gain=0.12):
        n = int(0.25 * SR)
        tt = np.arange(n) / SR
        s = 0.6 * self.noise(n) * np.exp(-tt * 18) + 0.5 * np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 25)
        self.add(t, s.astype(np.float32), gain)

    # ---------------- effects
    def whoosh(self, t, dur=0.8, gain=0.12, up=True):
        bus, kept = self._role("whoosh", t)
        if not kept:
            return
        with self.on(bus):
            self._whoosh(t, dur, gain, up)

    def _whoosh(self, t, dur=0.8, gain=0.12, up=True):
        n = int(dur * SR)
        x = self.noise(n)
        tt = np.linspace(0, 1, n)
        e = np.sin(np.pi * tt) ** 2
        k = (np.linspace(30, 3, n) if up else np.linspace(3, 30, n)).astype(int)
        y = np.empty(n, np.float32)
        c = np.cumsum(np.insert(x, 0, 0))
        idx = np.arange(n)
        lo = np.clip(idx - k, 0, n)
        y = (c[idx + 1] - c[lo]) / (idx + 1 - lo)
        self.add(t, (y * e * 3).astype(np.float32), gain)

    def pop(self, t, gain=0.15, pitch=900, pan=0.0):
        bus, kept = self._role("pop", t)
        if not kept:
            return
        with self.on(bus):
            self._pop(t, gain, pitch, pan)

    def _pop(self, t, gain=0.15, pitch=900, pan=0.0):
        n = int(0.09 * SR)
        tt = np.arange(n) / SR
        f = pitch * (1 + 1.5 * np.exp(-tt * 60))
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 45)
        self.add(t, s.astype(np.float32), gain, pan)

    def tick(self, t, gain=0.08, pan=0.0):
        bus, kept = self._role("tick", t)
        if not kept:
            return
        with self.on(bus):
            self._tick(t, gain, pan)

    def _tick(self, t, gain=0.08, pan=0.0):
        n = int(0.02 * SR)
        self.add(t, self.noise(n) * np.exp(-np.arange(n) / SR * 300), gain, pan)

    def boom(self, t, gain=0.5, dur=3.0):
        bus, kept = self._role("boom", t)
        if not kept:
            return
        with self.on(bus):
            self._boom(t, gain, dur)

    def _boom(self, t, gain=0.5, dur=3.0):
        n = int(dur * SR)
        tt = np.arange(n) / SR
        x = self.noise(n)
        lp = np.convolve(x, np.ones(220) / 220, "same") * 9
        s = lp * np.exp(-tt * 1.6) + 0.8 * np.sin(2 * np.pi * (38 + 30 * np.exp(-tt * 4)) * tt) * np.exp(-tt * 1.2)
        self.add(t, s.astype(np.float32) * self.env(n, 0.005, 0.5), gain)

    def rumble(self, t, dur, gain=0.12):
        bus, kept = self._role("rumble", t)
        if not kept:
            return
        with self.on(bus):
            self._rumble(t, dur, gain)

    def _rumble(self, t, dur, gain=0.12):
        n = int(dur * SR)
        x = np.convolve(self.noise(n), np.ones(400) / 400, "same") * 14
        self.add(t, x.astype(np.float32) * self.env(n, dur * 0.3, dur * 0.3), gain)

    def wind(self, t, dur, gain=0.06):
        bus, kept = self._role("wind", t)
        if not kept:
            return
        with self.on(bus):
            self._wind(t, dur, gain)

    def _wind(self, t, dur, gain=0.06):
        n = int(dur * SR)
        x = self.noise(n)
        y = np.convolve(x, np.ones(30) / 30, "same") * 4
        mod = 0.6 + 0.4 * np.sin(np.linspace(0, dur * 0.7, n) + 1.3)
        self.add(t, (y * mod).astype(np.float32) * self.env(n, 1.5, 1.5), gain, 0.0)

    def hit(self, t, gain=0.5, pitch=70, ring=0.25):
        """One crisp physical hit (a manhole cover, a door, a stamp). Counts against the hit budget."""
        bus, kept = self._role("hit", t)
        if not kept:
            return
        n = int(1.4 * SR)
        tt = np.arange(n) / SR
        body = np.sin(2 * np.pi * (pitch * (1 + 0.6 * np.exp(-tt * 30))) * tt) * np.exp(-tt * 9)
        click = self.noise(n) * np.exp(-tt * 140) * 0.6
        metal = sum(np.sin(2 * np.pi * pitch * m * tt + m) for m in (3.1, 5.4, 8.2)) * np.exp(-tt * 3.5) * ring / 3
        with self.on(bus):
            self.add(t, (body + click + metal).astype(np.float32), gain)

    def reverb(self, wet=0.25, size=2.2, bus="music"):
        with self.on(bus):
            self._reverb(wet, size)

    def _reverb(self, wet, size):
        n = int(size * SR)
        tt = np.arange(n) / SR
        out = np.empty_like(self.buf)
        L = self.n + n
        nf = 1 << (L - 1).bit_length()
        for ch in range(2):
            ir = self.rng.normal(0, 1, n) * np.exp(-tt * 6.9 / size)
            ir[:int(0.012 * SR)] = 0
            ir /= np.sqrt((ir ** 2).sum())
            y = np.fft.irfft(np.fft.rfft(self.buf[:, ch], nf) * np.fft.rfft(ir, nf), nf)[:self.n]
            out[:, ch] = self.buf[:, ch] + wet * y
        self.buf = out.astype(np.float32)

    def fade(self, a=1.0, b=2.5):
        """Fade music and ambience in and out. a is short by default: the film starts at full motion."""
        e = np.ones(self.n, np.float32)
        ia, ib = (min(self.n, max(0, int(v * SR))) for v in (a, b))
        if ia:
            e[:ia] = np.linspace(0, 1, ia)
        if ib:
            e[-ib:] *= np.linspace(1, 0, ib)
        for b_ in ("music", "amb"):
            self.buses[b_] *= e[:, None]

    def write(self, path):
        """Write stems next to path: music.wav -> music.wav, music-amb.wav, music-hit.wav, music-ui.wav, music-proof.wav.
        Returns {bus: file} for the buses that hold sound."""
        import json, os, soundfile as sf
        path = os.fspath(path)
        base = os.path.splitext(path)[0]
        out = {}
        for b_, buf in self.buses.items():
            if not np.any(buf):
                continue
            f = path if b_ == "music" else f"{base}-{b_}.wav"
            pk = np.abs(buf).max()
            sf.write(f, buf * (0.95 / pk if pk > 0.95 else 1.0), SR, subtype="FLOAT")
            out[b_] = f
        with open(base + "-stems.json", "w", encoding="utf-8") as handle:
            json.dump({"stems": out, "events": self.events}, handle, indent=1)
        return out


def _tone(target, frequency, phase, gain, bright, attack, release, pan=0., offset=0):
    """Add a single oscillator with quiet exact octave partials, one second at a time."""
    n = len(target)
    if n < 3 or gain == 0:
        return
    up, down = max(1, round(attack * SR)), max(1, round(release * SR))
    # Fixed stereo balance. Delayed duplicates can thin the tone in mono.
    left, right = gain * np.sqrt([1 - pan, 1 + pan])
    for i in range(0, n, SR):
        j = min(i + SR, n)
        k = np.arange(i, j, dtype=np.float64)
        angle = (2 * np.pi * frequency / SR) * (k + offset) + phase
        wave = np.sin(angle)
        if bright:
            wave += .5 * bright * np.sin(2 * angle)
            wave += .25 * bright**2 * np.sin(4 * angle)
        # Smoothstep has zero slope at both ends. Keep first and last samples silent.
        a = np.minimum(1., k / up)
        b = np.minimum(1., (n - 1 - k) / down)
        wave *= (a*a * (3 - 2*a)) * (b*b * (3 - 2*b))
        target[i:j, 0] += wave * left
        target[i:j, 1] += wave * right


def _swells(n, rng):
    """Irregular, non-overlapping note windows in sample coordinates."""
    minimum = 6 * SR
    # Leave room for one full swell where possible. Compress only on short cues.
    lead = min(4 * SR, n * .22, n - minimum if n >= minimum else n * .22)
    start = int(rng.uniform(0, lead))
    while start < n:
        length = min(n - start, round(rng.uniform(6, 20) * SR))
        yield start, start + length
        start += length + round(rng.uniform(.45, 3.6) * SR)
        if n - start < minimum:
            return


def drone_into(target, notes, gain=.07, seed=0):
    """Write one sustained harmony directly into a 48 kHz stereo buffer.

    A continuous root supports individually timed upper notes. The same seed
    reconstructs the same cue on re-render without cycling any recorded loop.
    """
    notes = tuple(dict.fromkeys(notes))
    n = len(target)
    if not notes or n < 3 or not gain:
        return
    rng = np.random.default_rng(seed)
    edge = min(2.4, n / SR * .22)
    _tone(target, hz(notes[0]), rng.uniform(0, 2*np.pi), gain*.54, .44, edge, edge)
    level = gain * .52 / np.sqrt(max(1, len(notes) - 1))
    for index, pitch in enumerate(notes[1:]):
        frequency = hz(pitch)
        phase = rng.uniform(0, 2*np.pi)
        pan = (-1 if index % 2 else 1) * rng.uniform(.12, .36)
        for lo, hi in _swells(n, rng):
            seconds = (hi - lo) / SR
            peak = rng.uniform(.34, .61)
            _tone(target[lo:hi], frequency, phase, level*rng.uniform(.67, 1.),
                  .23, peak*seconds, (1-peak)*seconds, pan, offset=lo)


def drone(sc, harmony, t0, t1, octave=3, seed=0, gain=1.0):
    """Sustain one named chord within [t0, t1), including both fades."""
    if not sc.legacy_tones and sc.cur != "proof":
        return
    lo = max(0, round(t0 * SR))
    hi = min(sc.n, round(t1 * SR))
    if hi <= lo or gain == 0:
        return
    drone_into(sc.buf[lo:hi], chord(harmony, octave), gain=.07 * gain, seed=seed)


def progression(sc, chords, bpm, t0, t1, style=None, octave=3, seed=0, gain=1.0, bells=False):
    """Keep old calls safe. Only an explicit request for the 4.3 sound plays it."""
    if style != "drone":
        return
    first = chords if isinstance(chords, str) else next(iter(chords), None)
    if first:
        drone(sc, first, t0, t1, octave=octave, seed=seed, gain=gain)
