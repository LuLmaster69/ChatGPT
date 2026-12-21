"""The channel mix: one clear voice on top, everything else placed under it by measurement.

Rules (from the 2026-12-18 review of the overnight films; change them in pipeline/channel.json "mix"):
  music    sits about 30 dB under the voice while it speaks (target range 27-34), rising to about 28 dB under
           in the gaps between lines; a gentle low-pass at 15 kHz takes the fizz off synth and chiptune beds.
  amb      wind, rain, waves, room: low-passed at 4.5 kHz so its hiss never fights the voice, and kept about
           28 dB under the voice (another 4 dB lower while the voice speaks).
  hit      one meaningful physical hit at a time, peaking 10 dB under the voice peaks.
  ui       decorative clicks; if a film switches them on at all, 24 dB under the voice.
  proof    the sound that is the demonstration; never ducked or filtered, 4 dB under the voice.
The finished mix is brought to -14 LUFS integrated, true peak -1.5 dBTP (YouTube / Shorts normal level).

Every level is measured, so the stems can be written at any gain. mix() returns a report the QA step reads.

    python -m pipeline.mix voice.wav out.wav --stems music.wav [--timings voice.timings.json]
"""
import json, os, subprocess, sys, tempfile
import numpy as np

SR = 48000
RULES = {
    "music_under_speech": -30.0, "music_under_gap": -28.0, "music_lowpass": 15000,
    "amb_under": -28.0, "amb_speech_extra": -4.0, "amb_lowpass": 4500,
    "hit_peak_under": -10.0, "ui_under": -24.0, "proof_under": -4.0,
    "attack": 0.15, "release": 1.0, "gap_min": 1.4,
    "lufs": -14.0, "true_peak": -1.5,
    "check_music_range": [-34.0, -27.0],
}


def rules():
    r = dict(RULES)
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "channel.json")
    try:
        r.update(json.load(open(p)).get("mix", {}))
    except (OSError, ValueError):
        pass
    return r


# ------------------------------------------------------------------ audio io
def load(path, sr=SR, filt=None):
    """Any audio file -> float32 stereo at sr, through ffmpeg (optionally with a filter chain)."""
    cmd = ["ffmpeg", "-v", "error", "-i", path]
    if filt:
        cmd += ["-af", filt]
    cmd += ["-f", "f32le", "-ac", "2", "-ar", str(sr), "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def save(path, x, sr=SR):
    import soundfile as sf
    sf.write(path, x, sr, subtype="FLOAT")


def db(x):
    return 20 * np.log10(max(float(x), 1e-9))


def frame_rms(x, hop=0.05):
    m = x.mean(axis=1) if x.ndim == 2 else x
    h = int(hop * SR)
    n = len(m) // h
    if n == 0:
        return np.zeros(0)
    return np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(axis=1) + 1e-12)


def active_db(x, mask=None, floor=40.0):
    """Mean level of the parts that actually sound (frames within `floor` dB of the loudest)."""
    r = frame_rms(x)
    if mask is not None:
        r = r[mask[:len(r)]] if len(r) else r
    if len(r) == 0 or r.max() < 1e-6:
        return None
    keep = r[20 * np.log10(r) > 20 * np.log10(r.max()) - floor]
    return db(np.sqrt((keep ** 2).mean()))


def peak_db(x):
    return db(np.abs(x).max()) if len(x) else None


# ------------------------------------------------------------------ automation
def speech_mask(timings, n, hop=0.05):
    """Per-frame True while a line is being spoken (padded slightly so the dip leads the word)."""
    m = np.zeros(int(np.ceil(n / (hop * SR))) + 1, bool)
    for a, b in timings:
        m[max(0, int((a - 0.08) / hop)):int((b + 0.05) / hop) + 1] = True
    return m


def gap_fill(mask, gap_min, hop=0.05):
    """Treat short pauses between lines as speech, so music doesn't pump up and down inside a sentence."""
    m = mask.copy()
    k = int(gap_min / hop)
    idx = np.flatnonzero(m)
    for a, b in zip(idx[:-1], idx[1:]):
        if 1 < b - a <= k:
            m[a:b] = True
    return m


def envelope(target_db, attack, release, hop=0.05):
    """Smooth a per-frame dB target: falls fast (attack) and rises slowly (release)."""
    out = np.empty_like(target_db)
    g = target_db[0]
    ka, kr = 1 - np.exp(-hop / attack), 1 - np.exp(-hop / release)
    # look ahead by the attack time so the dip is complete when the word starts
    look = min(len(target_db)-1, int(attack / hop))
    tgt = np.minimum.reduce([np.pad(target_db[j:], (0, j), mode="edge") for j in range(look + 1)]) if look else target_db
    for i, t in enumerate(tgt):
        g += (t - g) * (ka if t < g else kr)
        out[i] = g
    return out


def to_samples(env_db, n, hop=0.05):
    t = (np.arange(len(env_db)) + 0.5) * hop * SR
    return (10 ** (np.interp(np.arange(n), t, env_db) / 20)).astype(np.float32)[:, None]


# ------------------------------------------------------------------ the mix
def mix(voice_wav, stems, timings, out_wav, dur=None, report_path=None, r=None):
    """voice_wav: narration (or None). stems: {bus: path}. timings: [(start, end)] of spoken lines."""
    r = r or rules()
    v = load(voice_wav) if voice_wav else None
    S = {}
    for bus, path in (stems or {}).items():
        filt = {"music": f"highpass=f=35,lowpass=f={r['music_lowpass']}",
                "amb": f"highpass=f=85,lowpass=f={r['amb_lowpass']},lowpass=f={r['amb_lowpass']}"}.get(bus)
        S[bus] = load(path, filt=filt)
    n = int(round((dur or 0) * SR)) or max([len(x) for x in S.values()] + ([len(v)] if v is not None else [1]))

    def fit(x):
        return x[:n] if len(x) >= n else np.pad(x, ((0, n - len(x)), (0, 0)))

    v = fit(v) if v is not None else np.zeros((n, 2), np.float32)
    S = {k: fit(x) for k, x in S.items()}
    sm = speech_mask(timings or [], n)
    smf = gap_fill(sm, r["gap_min"])
    vdb = active_db(v, sm) if timings else None
    ref = vdb if vdb is not None else -20.0            # no narration: place everything against -20 dBFS
    vpk = peak_db(v) if timings else ref + 10
    out = v.copy()
    rep = {"voice_db": None if vdb is None else round(vdb, 1), "buses": {}}

    if "music" in S and np.any(S["music"]):
        m = S["music"]
        mdb = active_db(m)
        tgt = np.where(smf, ref + r["music_under_speech"], ref + r["music_under_gap"]) - mdb
        g = to_samples(envelope(tgt, r["attack"], r["release"]), n)
        S["music"] = m * g
    if "amb" in S and np.any(S["amb"]):
        a = S["amb"]
        adb = active_db(a)
        tgt = np.where(smf, ref + r["amb_under"] + r["amb_speech_extra"], ref + r["amb_under"]) - adb
        S["amb"] = a * to_samples(envelope(tgt, r["attack"] * 2, r["release"] * 2), n)
    if "hit" in S and np.any(S["hit"]):
        S["hit"] = S["hit"] * 10 ** ((vpk + r["hit_peak_under"] - peak_db(S["hit"])) / 20)
    if "ui" in S and np.any(S["ui"]):
        S["ui"] = S["ui"] * 10 ** ((ref + r["ui_under"] - active_db(S["ui"])) / 20)
    if "proof" in S and np.any(S["proof"]):
        S["proof"] = S["proof"] * 10 ** ((ref + r["proof_under"] - active_db(S["proof"])) / 20)
    for bus, x in S.items():
        out += x

    # measure what the listener gets, relative to the voice (linear loudness gain doesn't change these)
    spk = smf[:len(frame_rms(out))] if len(smf) else smf
    for bus, x in S.items():
        if not np.any(x):
            continue
        e = {}
        if timings and bus in ("music", "amb"):
            during = active_db(x, sm, floor=60)
            between = active_db(x, ~spk, floor=60) if (~spk).any() else None
            e["under_voice_speech_db"] = None if during is None else round(during - ref, 1)
            e["under_voice_gap_db"] = None if between is None else round(between - ref, 1)
        else:
            lv = active_db(x)
            e["level_vs_voice_db"] = None if lv is None else round(lv - ref, 1)
        rep["buses"][bus] = e
    lo, hi = r["check_music_range"]
    mu = rep["buses"].get("music", {}).get("under_voice_speech_db")
    rep["music_ok"] = bool(mu is None or lo - 0.5 <= mu <= hi + 0.5)
    am = rep["buses"].get("amb", {}).get("under_voice_speech_db")
    rep["amb_ok"] = bool(am is None or am <= -24.0)

    # loudness: two-pass loudnorm in linear mode, so the balance above is kept exactly
    with tempfile.TemporaryDirectory() as td:
        raw = os.path.join(td, "raw.wav")
        save(raw, out)
        ln = f"loudnorm=I={r['lufs']}:TP={r['true_peak']}:LRA=11"
        m = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", ln + ":print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        js = json.loads(m[m.rfind("{"):m.rfind("}") + 1])
        ln2 = (ln + f":measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
               f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", ln2, "-ar", str(SR), "-ac", "2",
                        "-c:a", "pcm_s24le", out_wav], check=True)
    rep["loudness"] = measure_loudness(out_wav)
    if report_path:
        json.dump(rep, open(report_path, "w"), indent=1)
    return rep


def measure_loudness(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    tail = e[e.rfind("Summary:"):]
    out = {}
    for line in tail.splitlines():
        line = line.strip()
        for key, name in (("I:", "lufs"), ("Peak:", "true_peak"), ("LRA:", "lra")):
            if line.startswith(key):
                try:
                    out[name] = float(line.split()[1])
                except (IndexError, ValueError):
                    pass
    return out


def summary(rep):
    s = []
    for bus, e in rep["buses"].items():
        if "under_voice_speech_db" in e:
            s.append(f"{bus} {e['under_voice_speech_db']} dB under voice while speaking, {e['under_voice_gap_db']} in gaps")
        else:
            s.append(f"{bus} {e.get('level_vs_voice_db')} dB vs voice")
    L = rep.get("loudness", {})
    s.append(f"loudness {L.get('lufs')} LUFS, peak {L.get('true_peak')} dBTP")
    return "; ".join(s)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("voice")
    ap.add_argument("out")
    ap.add_argument("--stems", nargs="*", default=[], help="bus=path or path (taken as music)")
    ap.add_argument("--timings")
    a = ap.parse_args()
    st = dict((s.split("=", 1) if "=" in s else ("music", s)) for s in a.stems)
    T = json.load(open(a.timings))["timings"] if a.timings else []
    print(summary(mix(a.voice, st, T, a.out)))
