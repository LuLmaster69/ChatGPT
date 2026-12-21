"""Voice engines behind one call. Every engine receives text that already went through pipeline.speech.

    narrate(lines, out_wav, engine="fish-web"|"file", ...) -> (timings, duration, report)

fish-web  The channel narrator: Fish Audio S3 Pro through the creator's own web app, one line at a time, posted to the
        app's /speak endpoint by scripts/voice.py (plain HTTP, no browser). Settings from voice/speaker.json (voice id or reference clip plus
        transcript, and the style line). MP3s are kept in out/voice-fishweb/<hash>/ so a rebuild doesn't regenerate.
file    Your own recording dropped in. Put one WAV/FLAC/MP3 per line in
        <project>/voice/ named 01.wav, 02.wav ... in script order, or a single take voice/take.wav plus
        voice/take.timings.json ({"timings": [[start, end], ...]} in seconds). `shorts.py script <slug>`
        writes voice/script.txt: the respelled, number-normalised lines to read or send to the engine.

The engine is set in pipeline/channel.json (fish-web) or with NK_VOICE_ENGINE. There is no local draft voice and no
automatic speech-to-text check: listen to the take, or have Gemini Neon High listen to it (team job `narration-check`).
"""
import hashlib, json, os, re, subprocess
from pathlib import Path
import numpy as np

from . import speech

HERE = Path(__file__).resolve().parent
SR = 48000
CHANNEL = json.loads((HERE / "channel.json").read_text())
ENGINES = ("fish-web", "file")


def _trim(x, sr, thr=0.012, pad=0.04):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    return x[max(0, idx[0] - int(pad * sr)):min(len(x), idx[-1] + int(pad * 2 * sr))]


def resample(x, src, dst):
    if src == dst:
        return x.astype(np.float32)
    n = int(round(len(x) * dst / src))
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def load_audio(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         check=True, stdout=subprocess.PIPE).stdout
    return np.frombuffer(raw, dtype="<f4").astype(np.float32)


def line_text(item):
    return item if isinstance(item, str) else item[0]


def narrate(lines, out_wav, engine="fish-web", gap=0.45, lead=0.3, tail=1.5, lexicon=None, voice_dir=None):
    """lines: str or (str, gap_after). Writes a 48 kHz mono WAV. Returns (timings, duration, report)."""
    if engine not in ENGINES:
        raise SystemExit(f"Unknown voice engine {engine!r}: use fish-web (the channel's Fish Audio web app) or file "
                         "(a recording). The local draft voice was removed from this kit.")
    import soundfile as sf
    voice = None
    lex = lexicon if lexicon is not None else speech.load_lexicon()
    prepared = [speech.prepare(line_text(it), lex) for it in lines]
    notes = [n for p in prepared for n in p[2]]
    clips = []
    if engine == "fish-web":
        import sys as _sys
        _sys.path.insert(0, str(HERE.parent))
        from scripts import voice as webvoice
        spoken = [p[0] for p in prepared]
        sp_path, sp = webvoice.find_speaker(Path(voice_dir).parent if voice_dir else None)
        direction = [speech.split_note(line_text(it))[0] for it in lines]
        h = hashlib.sha1(json.dumps([spoken, sp, direction, webvoice.DELIVERY], sort_keys=True).encode()).hexdigest()[:12]
        try:
            files, _ = webvoice.synth_lines(spoken, Path(out_wav).parent / "voice-fishweb" / h,
                                            Path(voice_dir).parent if voice_dir else None, notes=direction)
        except (RuntimeError, subprocess.CalledProcessError) as exc:
            raise SystemExit(webvoice.sanitized(str(exc)))
        clips = [_trim(load_audio(f), SR) for f in files]
        voice = f"fish-web ({sp.get('voice_id') or ('reference clip' if sp.get('reference_clip') else 'style line only')})"
    elif engine == "file":
        vd = Path(voice_dir)
        take = next((vd / f"take{e}" for e in (".wav", ".flac", ".mp3") if (vd / f"take{e}").exists()), None)
        if take:
            x = load_audio(take)
            tj = json.loads((vd / "take.timings.json").read_text())["timings"]
            clips = [x[int(a * SR):int(b * SR)] for a, b in tj]
        else:
            for i in range(len(lines)):
                f = next((vd / f"{i + 1:02d}{e}" for e in (".wav", ".flac", ".mp3") if (vd / f"{i + 1:02d}{e}").exists()),
                         None)
                if f is None:
                    raise SystemExit(f"Missing {vd}/{i + 1:02d}.wav (one file per line). See voice/script.txt.")
                clips.append(_trim(load_audio(f), SR))
        if len(clips) != len(lines):
            raise SystemExit(f"{len(clips)} voice clips for {len(lines)} lines")
    buf, timings, t = [np.zeros(int(lead * SR), np.float32)], [], lead
    for it, y in zip(lines, clips):
        g = gap if isinstance(it, str) else it[1]
        d = len(y) / SR
        timings.append((round(t, 3), round(t + d, 3)))
        buf += [y, np.zeros(int(g * SR), np.float32)]
        t += d + g
    buf.append(np.zeros(int(tail * SR), np.float32))
    v = np.concatenate(buf)
    v = v / max(1e-6, np.abs(v).max()) * 0.89
    sf.write(out_wav, v, SR, subtype="PCM_16")
    dur = len(v) / SR
    report = {"engine": engine, "voice": voice if engine != "file" else str(voice_dir),
              "lines": [line_text(l) for l in lines], "spoken": [p[0] for p in prepared],
              "timings": timings, "duration": dur, "notes": notes}
    Path(out_wav).with_suffix(".timings.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    return timings, dur, report


def script_for_reader(lines, lexicon=None):
    """Respelled, number-normalised text for a human narrator or a text-only engine."""
    lex = lexicon if lexicon is not None else speech.load_lexicon()
    return "\n".join(f"{i + 1:02d}  {speech.respell(line_text(l), lex)}" for i, l in enumerate(lines)) + "\n"
