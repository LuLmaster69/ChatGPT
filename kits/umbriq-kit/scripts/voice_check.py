#!/usr/bin/env python3
"""Narration quality check: does a take sound like a storyteller?

Reads a take (any FFmpeg-readable audio), its word timings (JSON with a
"words" list of {text, start, end} in seconds from the start of the take) and
the approved script. Writes a JSON report and prints PASS or FAIL with the
reasons and a direction for the next take.

What it measures, and why:
  coverage      every scripted word is spoken, nothing extra (alignment)
  pace          words per minute over the speech, and how much the rate
                varies between sentences (a flat rate sounds read, not told)
  pauses        breath between sentences and longer air between paragraphs
  pitch range   10th to 90th percentile of the voice's pitch in semitones;
                a narrow range is the "robotic" monotone
  sentence ends share of sentences that end on a rising pitch; frequent
                lifts sound like selling or reading a list
  emphasis      spread of word loudness; real emphasis moves it
  script lint   uniform sentence length in the text itself

Usage:
  python3 scripts/voice_check.py --audio take.mp3 --words take.words.json \
      --script narration.txt [--out report.json] [--delay 0]
  python3 scripts/voice_check.py --audio take.mp3      liveliness only, no word timings needed:
      marks stretches of 30 s or more where pitch and loudness barely move, and pauses that
      are all the same length
Exit code 0 on PASS, 2 on FAIL.
"""

import argparse, difflib, json, math, re, subprocess, sys
from pathlib import Path

SR = 16000
LIMITS = {
    "coverage": 0.97,          # share of script words found in order
    "wpm": (125, 172),         # overall speaking rate
    "rate_cv": 0.07,           # variation of per-sentence syllable rate
    "pause_sentence": 0.28,    # mean gap between sentences, seconds
    "pause_paragraph": 0.55,   # mean gap between paragraphs, seconds
    "pause_max": 2.2,          # longest gap inside the take
    "pause_paragraph_min": 0.45,  # every paragraph break, seconds
    "para_wpm": (112, 188),    # each paragraph on its own; catches a rushed end
    "pitch_range": 4.0,        # semitones, p10 to p90 of voiced frames
    "rising_ends": 0.35,       # share of sentence ends that rise
    "loud_std": 2.0,           # dB spread of word loudness
}


def load_audio(path):
    import numpy as np

    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        check=True, stdout=subprocess.PIPE,
    ).stdout
    return np.frombuffer(raw, dtype="<f4").astype(float)


def pitch_track(x, hop=0.01, win=0.04, fmin=65, fmax=420):
    """Autocorrelation pitch per frame. Returns times, f0 (0 when unvoiced), rms."""
    import numpy as np

    n, h = int(win * SR), int(hop * SR)
    lo, hi = int(SR / fmax), int(SR / fmin)
    times, f0, rms = [], [], []
    w = np.hanning(n)
    gate = 10 ** (-42 / 20) * max(1e-6, float(np.percentile(np.abs(x), 99.5)))
    for i in range(0, len(x) - n, h):
        fr = x[i : i + n] * w
        r = math.sqrt(float(np.mean(fr * fr)))
        times.append((i + n / 2) / SR)
        rms.append(r)
        if r < gate:
            f0.append(0.0)
            continue
        spec = np.fft.rfft(fr, 2 * n)
        ac = np.fft.irfft(spec * np.conj(spec))[:n]
        ac /= ac[0] + 1e-12
        seg = ac[lo:hi]
        k = int(np.argmax(seg))
        if seg[k] < 0.45:
            f0.append(0.0)
            continue
        # parabolic refinement
        j = k + lo
        if 1 <= j < len(ac) - 1:
            a, b, c = ac[j - 1], ac[j], ac[j + 1]
            d = 0.5 * (a - c) / (a - 2 * b + c + 1e-12)
        else:
            d = 0
        f0.append(SR / (j + d))
    return np.array(times), np.array(f0), np.array(rms)


def tokens(text):
    text = text.lower().replace("’", "'")
    return re.findall(r"[a-z0-9]+(?:[-'][a-z0-9]+)*", text)


def syllables(word):
    w = word.lower()
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups) - (1 if w.endswith("e") and not w.endswith("le") and len(groups) > 1 else 0)
    return max(1, n)


def script_units(script):
    """Sentences with their paragraph index and token lists."""
    out = []
    for pi, para in enumerate(p for p in re.split(r"\n\s*\n", script.strip()) if p.strip()):
        for s in re.split(r"(?<=[.!?])\s+", para.strip()):
            t = tokens(s)
            if t:
                out.append({"text": s.strip(), "para": pi, "tokens": t})
    return out


def lint(script, units):
    notes = []
    lens = [len(u["tokens"]) for u in units]
    if len(lens) >= 4:
        mean = sum(lens) / len(lens)
        sd = math.sqrt(sum((l - mean) ** 2 for l in lens) / len(lens))
        if sd / mean < 0.3:
            notes.append("sentence lengths are too uniform")
    return notes


def check(audio, words, script, delay=0.0):
    import numpy as np

    W = [w for w in words if tokens(w["text"])]
    units = script_units(script)
    stoks = [t for u in units for t in u["tokens"]]
    # flatten spoken tokens with their timings
    spoken = []
    for w in W:
        for t in tokens(w["text"]):
            spoken.append((t, w["start"] + delay, w["end"] + delay))
    sm = difflib.SequenceMatcher(a=stoks, b=[s[0] for s in spoken], autojunk=False)
    matched = sum(b.size for b in sm.get_matching_blocks())
    coverage = matched / max(1, len(stoks))
    diffs = []
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op != "equal":
            diffs.append({"op": op, "script": " ".join(stoks[a0:a1]), "spoken": " ".join(s[0] for s in spoken[b0:b1])})
    # map each script token to a spoken token index
    amap = {}
    for b in sm.get_matching_blocks():
        for k in range(b.size):
            amap[b.a + k] = b.b + k
    # sentence spans
    k = 0
    for u in units:
        idx = [amap[i] for i in range(k, k + len(u["tokens"])) if i in amap]
        k += len(u["tokens"])
        if idx:
            u["start"], u["end"] = spoken[min(idx)][1], spoken[max(idx)][2]
            u["syll"] = sum(syllables(t) for t in u["tokens"])
    units = [u for u in units if "start" in u]
    x = load_audio(audio)
    total = len(x) / SR
    speech = sum(u["end"] - u["start"] for u in units)
    wpm = 60 * len(stoks) / max(1e-6, speech)
    rates = [u["syll"] / max(0.2, u["end"] - u["start"]) for u in units if len(u["tokens"]) >= 3]
    rate_cv = float(np.std(rates) / np.mean(rates)) if len(rates) > 1 else 0.0
    gaps_s, gaps_p = [], []
    for a, b in zip(units, units[1:]):
        g = b["start"] - a["end"]
        (gaps_p if b["para"] != a["para"] else gaps_s).append(g)
    inner = [b[1] - a[2] for a, b in zip(spoken, spoken[1:])]
    paras = {}
    for u in units:
        q = paras.setdefault(u["para"], {"start": u["start"], "end": u["end"], "words": 0})
        q["end"] = u["end"]
        q["words"] += len(u["tokens"])
    para_rows = []
    keys = sorted(paras)
    for i, kk in enumerate(keys):
        q = paras[kk]
        gap = paras[keys[i + 1]]["start"] - q["end"] if i + 1 < len(keys) else None
        para_rows.append({"para": kk + 1, "start": round(q["start"], 2), "end": round(q["end"], 2),
                          "wpm": round(60 * q["words"] / max(0.3, q["end"] - q["start"]), 1),
                          "gap_after": round(gap, 2) if gap is not None else None})
    times, f0, rms = pitch_track(x)
    voiced = f0[f0 > 0]
    semis = 12 * np.log2(voiced / np.median(voiced)) if len(voiced) else np.zeros(1)
    pitch_range = float(np.percentile(semis, 90) - np.percentile(semis, 10))
    med = float(np.median(voiced)) if len(voiced) else 0.0
    # Sentence ends: only the last word's own voiced frames, with octave
    # errors and breath noise (more than 7 semitones off the sentence's own
    # median) thrown out. A rise needs both a positive slope and a last third
    # that sits clearly above the first third of that word.
    ends = []
    k = 0
    for u in units:
        idx = [amap[i] for i in range(k, k + len(u["tokens"])) if i in amap]
        k += len(u["tokens"])
        if not idx:
            continue
        ls, le = spoken[max(idx)][1], spoken[max(idx)][2]
        ssel = (times >= u["start"]) & (times <= u["end"]) & (f0 > 0)
        if ssel.sum() < 8 or le - ls < 0.12:
            continue
        smed = float(np.median(f0[ssel]))
        sel = (times >= ls) & (times <= le) & (f0 > 0)
        tt, ff = times[sel], 12 * np.log2(f0[sel] / smed) if sel.any() else np.zeros(0)
        keep = np.abs(ff) < 7
        tt, ff = tt[keep], ff[keep]
        if len(ff) < 5:
            continue
        slope = float(np.polyfit(tt - tt[0], ff, 1)[0])
        third = max(1, len(ff) // 3)
        lift = float(np.median(ff[-third:]) - np.median(ff[:third]))
        ends.append({"sentence": u["text"][:60], "slope_st_per_s": round(slope, 2), "lift_st": round(lift, 2), "end_vs_sentence_st": round(float(np.median(ff[-third:])), 2)})
    # A small upturn on a last word that still sits well below the sentence's own
    # pitch is a natural fall-then-lift, not a lifted, selling ending.
    rising = sum(1 for e in ends if e["slope_st_per_s"] > 6 and e["lift_st"] > 1.0 and e["end_vs_sentence_st"] > -1.5)
    rising_share = rising / max(1, len(ends))
    loud = []
    for w in W:
        sel = (times >= w["start"] + delay) & (times <= w["end"] + delay)
        if sel.sum() >= 3:
            loud.append(20 * math.log10(float(np.sqrt(np.mean(rms[sel] ** 2))) + 1e-9))
    loud_std = float(np.std(loud)) if loud else 0.0
    m = {
        "duration_s": round(total, 3),
        "speech_s": round(speech, 2),
        "coverage": round(coverage, 3),
        "wpm": round(wpm, 1),
        "rate_cv": round(rate_cv, 3),
        "pause_sentence_mean": round(float(np.mean(gaps_s)), 3) if gaps_s else None,
        "pause_paragraph_mean": round(float(np.mean(gaps_p)), 3) if gaps_p else None,
        "pause_max": round(max(inner + [0]), 3),
        "pitch_median_hz": round(med, 1),
        "pitch_range_st": round(pitch_range, 2),
        "rising_end_share": round(rising_share, 2),
        "loud_std_db": round(loud_std, 2),
    }
    fails, advice = [], []
    L = LIMITS
    if coverage < L["coverage"]:
        fails.append(f"script coverage {coverage:.0%}")
        advice.append("read the script exactly; words were dropped or changed")
    if not L["wpm"][0] <= wpm <= L["wpm"][1]:
        fails.append(f"pace {wpm:.0f} wpm")
        advice.append("slow down, about 150 words a minute" if wpm > L["wpm"][1] else "pick up the pace slightly")
    if rate_cv < L["rate_cv"]:
        fails.append(f"even pacing (rate variation {rate_cv:.2f})")
        advice.append("vary the pace: slower on numbers and dates, quicker through lists")
    if gaps_s and m["pause_sentence_mean"] < L["pause_sentence"]:
        fails.append(f"short sentence pauses ({m['pause_sentence_mean']:.2f} s)")
        advice.append("take a breath between sentences")
    if gaps_p and m["pause_paragraph_mean"] < L["pause_paragraph"]:
        fails.append(f"short paragraph pauses ({m['pause_paragraph_mean']:.2f} s)")
        advice.append("leave close to a second between paragraphs")
    if m["pause_max"] > L["pause_max"]:
        fails.append(f"a {m['pause_max']:.1f} s silence inside the take")
        advice.append("remove the long dead air")
    if pitch_range < L["pitch_range"]:
        fails.append(f"monotone pitch (range {pitch_range:.1f} semitones)")
        advice.append("tell it with more natural melody; warmer, more curious")
    if rising_share > L["rising_ends"]:
        fails.append(f"{rising_share:.0%} of sentences end on a rise")
        advice.append("let sentence ends fall; no selling lift at line ends")
    if loud_std < L["loud_std"]:
        fails.append(f"flat emphasis (word loudness spread {loud_std:.1f} dB)")
        advice.append("lean lightly on key words and numbers")
    for r in para_rows:
        if q_ok := (L["para_wpm"][0] <= r["wpm"] <= L["para_wpm"][1]):
            pass
        else:
            fails.append(f"paragraph {r['para']} at {r['wpm']:.0f} wpm")
            advice.append(f"paragraph {r['para']}: " + ("slow down, it sounds rushed" if r["wpm"] > L["para_wpm"][1] else "pick it up a little"))
        if r["gap_after"] is not None and r["gap_after"] < L["pause_paragraph_min"]:
            fails.append(f"only {r['gap_after']:.2f} s between paragraphs {r['para']} and {r['para'] + 1}")
            advice.append(f"leave a full breath after paragraph {r['para']}")
    text_notes = lint(script, script_units(script))
    report = {
        "verdict": "PASS" if not fails else "FAIL",
        "fails": fails,
        "advice": advice,
        "script_notes": text_notes,
        "metrics": m,
        "limits": LIMITS,
        "paragraphs": para_rows,
        "differences": diffs[:20],
        "sentence_ends": ends,
    }
    return report


def phrases(x):
    """Spoken phrases: voiced runs of 0.3 s or more separated by 0.2 s of quiet.
    Returns (start, end, median pitch Hz, level dB, seconds) per phrase."""
    import numpy as np

    times, f0, rms = pitch_track(x)
    gate = 10 ** (-42 / 20) * max(1e-6, float(np.percentile(np.abs(x), 99.5)))
    on = list(rms > gate) + [False] * 30
    out, start, off = [], None, 0
    for i, o in enumerate(on):
        if o:
            start = i if start is None else start
            off = 0
        elif start is not None:
            off += 1
            if off >= 20:
                end = min(i - off, len(times) - 1)
                sel = slice(start, end + 1)
                v = f0[sel][f0[sel] > 0]
                if end - start >= 30 and len(v) >= 15:
                    out.append((float(times[start]), float(times[end]), float(np.median(v)),
                                20 * math.log10(float(np.sqrt(np.mean(rms[sel] ** 2))) + 1e-9), (end - start) * 0.01))
                start = None
    return out


def liveliness(audio, window=30.0, step=5.0, min_pitch=1.1, min_level=0.8, min_run=30.0):
    """Word-free check for a droning take. Compares neighbouring phrases: in lively narration
    one phrase sits higher or lower and louder or softer than the next. A stretch of
    min_run seconds where phrase pitch varies less than min_pitch semitones (std) and phrase
    level less than min_level dB is reported, as are pauses that are all the same length.
    Calibrated on the kit's own narrations (all pass, lowest 1.4 st and 0.6 dB); it can miss
    a monotone that still moves in pitch, so it doesn't replace listening."""
    import numpy as np

    x = load_audio(audio)
    total = len(x) / SR
    P = phrases(x)
    flags, t = [], 0.0
    while t + window <= total + 1e-6:
        w = [p for p in P if p[0] >= t and p[1] <= t + window]
        if len(w) >= 5:
            m = float(np.median([p[2] for p in w]))
            ps = float(np.std([12 * math.log2(p[2] / m) for p in w]))
            ls = float(np.std([p[3] for p in w]))
            flags.append((t, round(ps, 2), round(ls, 2), ps < min_pitch and ls < min_level))
        t += step
    runs, start = [], None
    for k, (t0, _a, _b, bad) in enumerate(flags + [(total, 0, 0, False)]):
        if bad and start is None:
            start = t0
        if not bad and start is not None:
            end = min(flags[k - 1][0] + window, total)
            if end - start >= min_run:
                runs.append((round(start, 1), round(end, 1)))
            start = None
    gaps = [b[0] - a[1] for a, b in zip(P, P[1:]) if b[0] - a[1] >= 0.25]
    same_pauses = len(gaps) >= 10 and float(np.std(gaps)) < 0.12 * float(np.mean(gaps))
    notes = [f"{a // 60:.0f}:{a % 60:04.1f}–{b // 60:.0f}:{b % 60:04.1f} sounds flat: phrase after phrase at the same "
             "pitch and level. Re-voice those lines with a bracketed direction (what to lean on, where to slow down) "
             "or rewrite them so the sentences differ in length and shape." for a, b in runs]
    if same_pauses:
        notes.append(f"Every pause is about {float(np.mean(gaps)):.2f} s. Give section breaks a longer pause "
                     "(a blank line or [pause 1.5] in narration.txt) and let quick connecting lines follow closer.")
    return {"duration_s": round(total, 1), "phrases": len(P), "flat_stretches": runs, "same_pauses": same_pauses,
            "windows": [{"t": a, "phrase_pitch_std_st": b, "phrase_level_std_db": c} for a, b, c, _ in flags],
            "notes": notes, "verdict": "PASS" if not notes else "LISTEN"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--audio", required=True)
    ap.add_argument("--words", help="word timings; without them only the liveliness check runs")
    ap.add_argument("--script")
    ap.add_argument("--delay", type=float, default=0.0, help="seconds to add to word times")
    ap.add_argument("--out")
    a = ap.parse_args()
    if not a.words:
        rep = liveliness(a.audio)
        if a.out:
            Path(a.out).write_text(json.dumps(rep, indent=2) + "\n", encoding="utf-8")
        print(rep["verdict"])
        for n in rep["notes"]:
            print("  LISTEN ·", n)
        sys.exit(0)
    if not a.script:
        ap.error("--script is required with --words")
    words = json.loads(Path(a.words).read_text(encoding="utf-8"))
    words = words["words"] if isinstance(words, dict) else words
    script = Path(a.script).read_text(encoding="utf-8-sig")
    rep = check(a.audio, words, script, a.delay)
    if a.out:
        Path(a.out).write_text(json.dumps(rep, indent=2) + "\n", encoding="utf-8")
    print(rep["verdict"])
    for k, v in rep["metrics"].items():
        print(f"  {k:22} {v}")
    for f in rep["fails"]:
        print("  FAIL:", f)
    for n in rep["script_notes"]:
        print("  SCRIPT:", n)
    for r in rep["paragraphs"]:
        print(f"  para {r['para']:>2}  {r['start']:6.2f}-{r['end']:6.2f}  {r['wpm']:5.0f} wpm  gap after {r['gap_after']}")
    if rep["advice"]:
        print("  Next take:", "; ".join(dict.fromkeys(rep["advice"])))
    sys.exit(0 if rep["verdict"] == "PASS" else 2)


if __name__ == "__main__":
    main()
