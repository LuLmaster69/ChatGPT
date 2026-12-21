"""Extend reviewed silence gaps without time-stretching speech. Input seconds use the raw take clock."""

import argparse, json, subprocess
from pathlib import Path
import numpy as np


def insert(x, gaps, sr):
    cursor = 0
    offset = 0
    parts = []
    log = []
    for point, seconds in gaps:
        i = round(point * sr)
        n = round(seconds * sr)
        w = round(0.022 * sr)
        if i - w < cursor or i + w > len(x) or n <= 0:
            raise ValueError("Supply ordered nonoverlapping pauses within the take.")
        rms = np.sqrt(np.mean(x[i - w : i + w] ** 2))
        if rms > 0.014:
            raise ValueError(
                f"Check {point}s. Audio is too loud to insert a pause here."
            )
        a = x[cursor:i].copy()
        a[-w:] *= np.linspace(1, 0, w)
        parts.extend(
            [a, np.zeros(n, dtype=x.dtype), x[i : i + w] * np.linspace(0, 1, w)]
        )
        log.append(dict(raw=point, begin=(i + offset) / sr, end=(i + offset + n) / sr))
        offset += n
        cursor = i + w
    parts.append(x[cursor:])
    return np.concatenate(parts).astype("<f4"), log


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ("take", "gaps", "out"):
        parser.add_argument(k, type=Path)
    a = parser.parse_args()
    if a.out.suffix != ".wav" or a.out.exists():
        parser.error("Choose a new WAV path.")
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            a.take,
            "-ac",
            "1",
            "-ar",
            "48000",
            "-f",
            "f32le",
            "-",
        ]
    )
    result, log = insert(
        np.frombuffer(raw, dtype="<f4"), json.loads(a.gaps.read_text()), 48000
    )
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-n",
            "-ar",
            "48000",
            "-ac",
            "1",
            "-f",
            "f32le",
            "-i",
            "-",
            "-c:a",
            "pcm_s24le",
            a.out,
        ],
        input=result.tobytes(),
        check=True,
    )
    print(json.dumps(log, indent=2))
    print("New dry take", len(result) / 48000, "seconds")
