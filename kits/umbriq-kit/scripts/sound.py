"""48 kHz stereo procedural score, exact sample placement and two-pass loudness."""

import json, math, re, subprocess, wave, os
from pathlib import Path

SR = 48000
TYPES = "boom click ping step bell paper wind rumble water cloth wash room sand roll".split()
ACCENTS = {"ping", "click", "bell"}
TARGET = "loudnorm=I=-15:TP=-1.8:LRA=9"


def ff(args, **kwargs):
    return subprocess.run(
        ["ffmpeg", "-nostdin", "-y", "-hide_banner", *args], check=True, **kwargs
    )


def analyze(path):
    res = ff(
        ["-i", path, "-vn", "-af", TARGET + ":print_format=json", "-f", "null", "-"],
        stderr=subprocess.PIPE,
        text=True,
    )
    report = json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}', res.stderr)[-1])
    if not all(
        math.isfinite(float(n)) for k, n in report.items() if k.startswith("input_")
    ):
        raise ValueError("Silent or unmeasurable mix")
    return report


def enabled(cue, score):
    return (
        cue["type"] not in {"bell", "ping", "rumble", "boom", "roll", "room", "wash", "wind", "water"}
        and cue.get("gain", 1) > 0
        and score.get("effects", 1) > 0
        and (cue["type"] not in ACCENTS or score.get("accents", False))
    )


def lower_under_voice(buf, voice, start, db):
    """A small centred speech envelope with quiet tails. Avoid word-by-word pumping."""
    if not db:
        return
    import numpy as np

    stride = SR // 100
    x = np.pad(voice, (0, (-len(voice)) % stride)).reshape(-1, stride)
    mask = (np.mean(x * x, axis=1) > 0.00009).astype(float)
    active = np.convolve(np.pad(mask, (16, 10)), np.ones(27), mode="valid").clip(0, 1)
    level = np.convolve(np.pad(active, 15), np.hanning(31) / 15, mode="valid")
    # End points return to unity, even with an abrupt cut-in.
    times = np.r_[-12, np.arange(len(level)), len(level) + 24] * stride + start
    values = np.r_[0, level, 0]
    for lo in range(0, len(buf), SR * 5):
        hi = min(len(buf), lo + SR * 5)
        buf[lo:hi] *= np.power(
            10.0, (-db / 20) * np.interp(np.arange(lo, hi), times, values)
        )[:, None]


def mix(film, src, out):
    import numpy as np

    n = round(SR * film["duration"])
    score = film.get("score", {})
    rng = np.random.default_rng(1963)
    buf = np.zeros((n, 2), dtype="f4")

    def clock(length):
        return np.arange(round(length * SR), dtype=float) / SR

    def osc(f, t):
        return np.sin(2 * np.pi * f * t)

    def add(t, s, pan=0):
        i = round(t * SR)
        k = min(n - i, len(s))
        if k > 0:
            buf[i : i + k, 0] += s[:k] * np.sqrt(1 - pan)
            buf[i : i + k, 1] += s[:k] * np.sqrt(1 + pan)

    def noise(t, lo, hi):
        # Smooth bands of noise for cloth, stone and weather.
        f = np.fft.rfftfreq(len(t), 1 / SR)
        z = np.fft.rfft(rng.normal(size=len(t)))
        x = np.fft.irfft(
            z * np.exp(-((f / hi) ** 4)) * (1 - np.exp(-((f / lo) ** 4))), n=len(t)
        )
        return x / max(x.std(), 1e-9)

    def env(t, a, d):
        return np.minimum(1, t / a) * np.clip((t[-1] - t) / d, 0, 1)

    music = score.get("music", 0.26)
    if score.get("bed"):
        from pipeline.bed import load
        path = (src / score["bed"]).resolve()
        if (src/"assets").resolve() not in path.parents:
            raise ValueError("Use a soundtrack from the project's assets folder")
        if not music:
            raise ValueError("Set a positive score.music gain for the selected cue")
        signal = load(path, n, SR)
        if len(signal) < n:
            raise ValueError("Music bed ends early. Supply a full track or crossfade timed sections.")
        from pipeline import soundplan
        signal = signal.copy()
        soundplan.shape_bed(src, signal)
        buf[:len(signal)] += signal * music
    for item in film.get("cues", []):
        typ = item["type"]
        if not enabled(item, score):
            continue
        d = item.get(
            "duration",
            dict(
                cloth=0.85,
                room=6,
                wash=6,
                roll=5,
                sand=0.77,
                bell=6,
                water=3,
                wind=4,
                rumble=3,
                step=0.28,
                boom=1.65,
                click=0.045,
                ping=0.54,
                paper=0.25,
            )[typ],
        )
        u = clock(d)
        f = item.get("freq", 880)
        if typ == "boom":
            x = 0.14 * osc(39, u + 0.16 * (1 - np.exp(-11 * u))) * np.exp(-2.75 * u)
        elif typ == "ping":
            x = 0.016 * osc(f, u) * np.exp(-6.5 * u)
        elif typ == "click":
            x = 0.025 * (noise(u, 270, 2100) + 0.18 * osc(810, u)) * np.exp(-122 * u)
        elif typ == "paper":
            x = 0.016 * noise(u, 320, 2400) * np.exp(-12 * u) + 0.02 * osc(
                133, u
            ) * np.exp(-31 * u)
        elif typ == "step":
            x = (
                0.085 * noise(u, 58, 135)
                + 0.028 * noise(u, 230, 780)
                + 0.008 * noise(u, 2000, 5800)
            ) * np.exp(-22 * u)
        elif typ == "room":
            x = 0.0048 * noise(u, 63, 610) + 0.0012 * noise(u, 320, 1510)
        elif typ == "wash":
            x = (0.013 * noise(u, 80, 534) + 0.0039 * noise(u, 605, 2900)) * (
                0.69 + 0.26 * osc(0.26, u) + 0.05 * osc(0.94, u)
            )
        elif typ == "roll":
            x = 0.015 * noise(u, 55, 177) * (
                0.77 + 0.11 * osc(1.28, u) + 0.08 * osc(2.01, u)
            ) + 0.003 * noise(u, 143, 422)
        elif typ == "sand":
            x = (
                0.006
                * noise(u, 370, 2280)
                * (0.68 + 0.21 * osc(4.1, u) + 0.11 * osc(7, u))
            )
        elif typ == "cloth":
            x = 0.008 * noise(u, 117, 893) + 0.002 * noise(u, 405, 1552)
        elif typ == "water":
            x = (
                0.024 * noise(u, 73, 474)
                + 0.009 * noise(u, 550, 1750)
                + 0.007 * noise(u, 2400, 8500)
            )
        elif typ == "wind":
            x = 0.009 * noise(u, 65, 660)
        elif typ == "rumble":
            x = 0.04 * noise(u, 29, 91) + 0.012 * noise(u, 110, 230)
        else:
            raise ValueError(typ)
        slow = typ in (
            "water",
            "wind",
            "rumble",
            "cloth",
            "wash",
            "room",
            "roll",
            "sand",
        )
        add(
            item["t"],
            x
            * env(u, d * 0.36 if slow else 0.005, d * 0.31)
            * item.get("gain", 1)
            * score.get("effects", 1),
            item.get("pan", 0),
        )
    from pipeline import soundplan
    notes = soundplan.apply(src, background=buf, settings=score)
    (out / "sound-check.json").write_text(json.dumps({"listening":notes}, indent=2), encoding="utf-8")
    # Timed sections have a composed exit. Only de-click the final few milliseconds there.
    timed, _ = soundplan.read(src, n)
    fade = .005 if any(c[2]=="music" for c in timed) else score.get("fade", 1.0)
    m = min(n, max(1, round(fade * SR)))
    buf[-m:] *= np.linspace(1, 0, m)[:, None]
    if film.get("voice"):
        params = "highpass=f=76,equalizer=f=265:width_type=q:w=1.1:g=-1.4,equalizer=f=3200:width_type=q:w=1:g=1.3,acompressor=threshold=0.112:ratio=2.2:attack=12:release=120:makeup=1.39"
        raw = ff(
            [
                "-v",
                "error",
                "-i",
                src / film["voice"],
                "-af",
                params,
                "-ar",
                str(SR),
                "-ac",
                "1",
                "-f",
                "f32le",
                "-",
            ],
            stdout=subprocess.PIPE,
        ).stdout
        voice = np.frombuffer(raw, dtype="<f4")
        start = film.get("delayMs", 0) * SR // 1000
        if start + len(voice) > n:
            raise ValueError(
                f"Voice would be cut. Extend duration to at least {(start+len(voice))/SR:.4f} s, rounded UP to a frame."
            )
        if np.max(np.abs(voice)) < 0.001:
            raise ValueError("Voice is silent")
        lower_under_voice(buf, voice, start, score.get("duckDb", 4))
        add(start / SR, voice * score.get("voice", 1.08))
    if not np.any(buf):
        raise ValueError("Silent mix. Supply narration, a timed sound cue or a finished master.")
    # Write floating point to preserve peaks for the second pass.
    pre = out / "premix.wav"
    ff(
        [
            "-v",
            "error",
            "-f",
            "f32le",
            "-ar",
            str(SR),
            "-ac",
            "2",
            "-i",
            "-",
            "-c:a",
            "pcm_f32le",
            pre,
        ],
        input=buf.astype("<f4").tobytes(),
    )
    stats = analyze(pre)
    opts = TARGET + (
        ":measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true".format(
            **stats
        )
    )
    ff(
        [
            "-v",
            "error",
            "-i",
            pre,
            "-af",
            opts + f",aresample={SR},apad=whole_len={n},atrim=end_sample={n}",
            "-ac",
            "2",
            "-c:a",
            "pcm_s24le",
            out / "mix.wav",
        ]
    )
    print("Mix", out / "mix.wav")
