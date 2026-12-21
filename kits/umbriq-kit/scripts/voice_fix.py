#!/usr/bin/env python3
"""Gentle edits to a narration take, with the word timings kept in step.

Use it when voice_check fails only on timing (a rushed paragraph, a missing
breath) and the delivery itself is good. Fix flat or salesy delivery with a
new take, not here.

  --gap AT:SECONDS        add room tone at the quietest point near AT
  --stretch FROM:TO:RATE  play FROM..TO at RATE (0.85 = 15 % slower), pitch kept
                          (rubberband if FFmpeg has it, else atempo)

Times are in the original take. Cuts snap to the quietest 10 ms within
0.2 s, so no word is clipped. Writes a new audio file and words file.

  python3 scripts/voice_fix.py take.mp3 take.words.json out.flac out.words.json \
      --gap 42.9:0.55 --stretch 68.6:end:0.85
"""

import argparse, json, subprocess, tempfile
from pathlib import Path
import numpy as np

SR = 48000


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, stdout=subprocess.PIPE).stdout
    return np.frombuffer(raw, dtype="<f4").astype(np.float32)


def quiet(x, t, span=0.2):
    a, b = int(max(0, t - span) * SR), int(min(len(x) / SR, t + span) * SR)
    hop = SR // 100
    best, bi = 1e9, a
    for i in range(a, max(a + 1, b - hop), hop):
        e = float(np.mean(x[i : i + hop] ** 2))
        if e < best:
            best, bi = e, i
    return (bi + hop // 2) / SR


def has_rubberband():
    out = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    return " rubberband " in out


def stretch(seg, rate):
    with tempfile.TemporaryDirectory() as d:
        a, b = Path(d) / "a.f32", Path(d) / "b.f32"
        a.write_bytes(seg.astype("<f4").tobytes())
        filt = f"rubberband=tempo={rate}:window=standard:smoothing=on" if has_rubberband() else f"atempo={rate}"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(a), "-af", filt, "-f", "f32le", "-ar", str(SR), "-ac", "1", str(b)], check=True)
        return np.frombuffer(b.read_bytes(), dtype="<f4").astype(np.float32)


def room_tone(x, seconds):
    # quietest half second of the take, looped and faded, so the gap isn't dead air
    hop = SR // 2
    best, bi = 1e9, 0
    for i in range(0, len(x) - hop, hop // 4):
        e = float(np.mean(x[i : i + hop] ** 2))
        if e < best:
            best, bi = e, i
    tone = x[bi : bi + hop]
    n = int(seconds * SR)
    out = np.resize(tone, n).copy()
    f = min(n // 4, SR // 50)
    if f:
        out[:f] *= np.linspace(0, 1, f)
        out[-f:] *= np.linspace(1, 0, f)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("words")
    ap.add_argument("out_audio")
    ap.add_argument("out_words")
    ap.add_argument("--gap", action="append", default=[])
    ap.add_argument("--stretch", action="append", default=[])
    a = ap.parse_args()
    x = load(a.audio)
    total = len(x) / SR
    data = json.loads(Path(a.words).read_text(encoding="utf-8"))
    words = data["words"] if isinstance(data, dict) else data
    ops = []
    for g in a.gap:
        t, s = g.split(":")
        p = quiet(x, float(t))
        # Never open a pause inside or right at the start of a word: move it to just before that word.
        for w in words:
            if w["start"] - 0.005 <= p <= max(w["end"], w["start"] + 0.06):
                p = max(0.0, w["start"] - 0.01)
                break
        ops.append(("gap", p, float(s)))
    for st in a.stretch:
        f, t, r = st.split(":")
        t0 = quiet(x, float(f))
        t1 = total if t == "end" else quiet(x, float(t))
        ops.append(("stretch", t0, t1, float(r)))
    # Build a piecewise map from old time to new time while assembling audio.
    cuts = sorted({0.0, total, *[o[1] for o in ops], *[o[2] for o in ops if o[0] == "stretch"]})
    pieces, segs, now = [], [], 0.0
    for i in range(len(cuts) - 1):
        t0, t1 = cuts[i], cuts[i + 1]
        for o in ops:
            if o[0] == "gap" and abs(o[1] - t0) < 1e-6:
                g = room_tone(x, o[2])
                pieces.append(g)
                now += o[2]
        seg = x[int(t0 * SR) : int(t1 * SR)]
        rate = next((o[3] for o in ops if o[0] == "stretch" and o[1] <= t0 + 1e-6 and t1 <= o[2] + 1e-6), 1.0)
        if rate != 1.0 and len(seg) > SR // 10:
            seg = stretch(seg, rate)
        segs.append((t0, t1, now, now + len(seg) / SR))
        pieces.append(seg)
        now += len(seg) / SR
    y = np.concatenate(pieces)

    def remap(t):
        for t0, t1, n0, n1 in segs:
            if t0 - 1e-6 <= t <= t1 + 1e-6:
                return n0 + (t - t0) / max(1e-9, t1 - t0) * (n1 - n0)
        return segs[-1][3]

    out_words = [{**w, "start": round(remap(w["start"]), 3), "end": round(remap(w["end"]), 3)} for w in words]
    with tempfile.TemporaryDirectory() as d:
        raw = Path(d) / "y.f32"
        raw.write_bytes(y.astype("<f4").tobytes())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(raw), str(a.out_audio)], check=True)
    meta = dict(data) if isinstance(data, dict) else {}
    meta["words"] = out_words
    meta["edits"] = [list(o) for o in ops]
    Path(a.out_words).write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    print(f"{total:.2f} s -> {len(y) / SR:.2f} s;", "; ".join(f"{o[0]} at {o[1]:.2f}" for o in ops))


if __name__ == "__main__":
    main()
