"""Optional, single-play audio edits shared by Shorts and studio films."""
from collections import defaultdict
import json
import math
from pathlib import Path

import numpy as np

from . import bed

SR = 48000
BUS = {"ambience": "amb", "effect": "hit", "music": "music"}
EDGE_ALLOWANCE = .25  # tolerance at the two outer edit points only
FAINT = .45
QUIET_FLOOR = .35
UNDER_RAMP = 1.0
LONG_CUE = 8.0
MIN_FADE_OUT = 2.0
HANDOFF = 0.5


def join_sections(cues, overlaps):
    """Validate once and replace the two ordinary fades at each musical seam."""
    music = [c for c in cues if c[2] == "music"]
    for i, (lo, hi, _, path, _, _, fades) in enumerate(music):
        n = overlaps.get(lo, 0)
        if n:
            if not i or n < SR//10 or music[i-1][1] - lo != n:
                raise ValueError("crossfade must match the overlap in seconds with the preceding music section")
            prev = music[i-1][-1]
            if n >= hi-lo or n + prev[0] > music[i-1][1]-music[i-1][0]:
                raise ValueError("Crossfade exceeds available section handles")
            prev[1] = fades[0] = n
        elif i:
            gap = lo - music[i-1][1]
            if gap < 0:
                raise ValueError("Resolve overlapping music cues with an explicit crossfade")
            if gap == 0:
                # Require handles for unrelated recordings. Split takes can be sample-contiguous.
                a, b, _, previous, offset, _, _ = music[i-1]
                if previous != path or music[i][4] != offset + b-a or music[i][5] != music[i-1][5]:
                    raise ValueError("Use crossfade between different music recordings or edits")

                music[i-1][-1][1] = fades[0] = 0
    if any(sum(c[-1]) > c[1]-c[0] for c in music):
        raise ValueError("Crossfade and outer fade exceed the section duration")


def tone_notes(signal, label):
    """Flag a dominant stationary pitch or an isolated shrill tone. No pitch correction."""
    hop = SR//10
    win = np.hanning(hop)
    count = 0
    last = -1
    for i in range(0, len(signal)-hop+1, hop):
        block = signal[i:i+hop]
        if np.max(np.abs(block)) < 1e-5:
            count = 0
            continue
        power = (abs(np.fft.rfft(block*win[:, None], axis=0))**2).sum(axis=1)
        k = int(power.argmax())
        ratio = power[max(0,k-1):k+2].sum()/max(1e-18,power.sum())
        if k >= 85 and ratio > .85 and label != "music":
            return [f"{label} at {i/SR:.1f}s: isolated high tone near {k*10} Hz. Check for a ping."]
        count = (count+1 if abs(k-last)<=1 else 1) if 3<=k and ratio>.5 else 0
        last = k
        if count >= 30:
            return [f"{label} at {(i-29*hop)/SR:.1f}s: sustained tone near {k*10} Hz. Check for hum."]
    return []


def music_continuity(cues, length):
    """Stop the mix when music drops out or ends abruptly. To give the narration more room,
    lower the music with an "under" interval instead of stopping it."""
    music = [(lo, hi, down, path) for lo, hi, bus, path, _o, _g, (_up, down) in cues if bus == "music"]
    problems = []
    if music and music[0][0] > EDGE_ALLOWANCE*SR:
        problems.append("Start the music with the film and lower its opening level under speech.")
    for k, (lo, hi, down, path) in enumerate(music):
        nxt = music[k + 1][0] if k + 1 < len(music) else length
        if (hi - lo) / SR > LONG_CUE and down / SR < MIN_FADE_OUT and nxt - hi > HANDOFF * SR and hi < length:
            problems.append(f"{path.name} stops at {hi/SR:.1f}s with a {down/SR:.2f}s fade. Fade music out over "
                            f"at least {MIN_FADE_OUT:g}s, or hand straight over to the next cue.")
        if nxt-hi > (EDGE_ALLOWANCE*SR if nxt == length else 0):
            where = "to the end of the film" if nxt >= length else f"until {nxt/SR:.1f}s"
            problems.append(f"No music from {hi/SR:.1f}s {where} ({(nxt-hi)/SR:.3f}s). Carry music under the "
                            "passage (extend or add a cue). To give the narration room, lower it with an "
                            "\"under\" interval instead of stopping it.")
    if problems:
        raise ValueError("Music continuity · " + " · ".join(problems))


def pulse_notes(signal, label="background"):
    """Flag strong, repeating level changes. Audition the flagged range before editing."""
    hop = SR // 20
    n = len(signal) // hop
    if n < 160:
        return []
    # Stereo energy avoids cancellation on a mono fold-down. Limit peak working memory.
    def energy(block):
        return np.sqrt(np.mean(np.square(block.reshape(-1, hop, 2)), axis=(1, 2)))

    levels = np.concatenate([energy(signal[i*hop:min(i+1200, n)*hop])
                             for i in range(0, n, 1200)])
    for start in range(0, n - 159, 100):
        x = levels[start:start+240].astype(float)
        if x.max() < 1e-5 or x.std() < .08 * x.mean():
            continue
        # Ignore slow fades. Require four cycles, a pronounced peak and repeat agreement.
        y = x - np.convolve(np.pad(x, 20, mode="edge"), np.ones(41)/41, mode="valid")
        power = abs(np.fft.rfft(y * np.hanning(len(y))))**2
        idx = int(np.argmax(power[4:1+int(3*len(x)/20)])) + 4
        lag = round(len(x)/idx)
        a, b = y[lag:], y[:-lag]
        if (power[idx] > .22 * power.sum()
                and np.dot(a, b) > .64 * np.linalg.norm(a) * np.linalg.norm(b)):
            return [f"{label} at {start/20:g}–{(start+len(x))/20:g}s has a possible "
                    f"{idx*20/len(x):.2f} Hz level pulse. Listen in the pauses."]
    return []


def number(value, field):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError(f"sound-plan.json needs a nonnegative {field}")
    return value


def samples(value, field):
    return round(number(value, field)*SR)


def _read(folder, length):
    """Validate editorial choices before decoding. All edit points are film seconds."""
    root = Path(folder).resolve()
    file = root / "sound-plan.json"
    if not file.exists():
        return [], [], []
    data = json.loads(file.read_text(encoding="utf-8"))
    if (not isinstance(data, dict) or set(data) - {"cues", "quiet", "under"}
            or not all(isinstance(data.get(k, []), list) for k in ("cues", "quiet", "under"))):
        raise ValueError("sound-plan.json accepts cues, quiet and under lists")
    cues, quiet, under = [], [], []
    overlaps = {}
    for group in ("cues", "quiet", "under"):
        for item in data.get(group, []):
            base = {"start", "end", "reason"}
            allowed = (base | {"kind", "file", "offset", "gain", "fadeIn", "fadeOut", "crossfade"} if group == "cues"
                       else base | {"level"} if group == "under" else base)
            if not isinstance(item, dict) or set(item)-allowed or not base <= set(item):
                raise ValueError(f"Check {group} fields, including start, end and reason")
            start, end = (samples(item[k], k) for k in ("start", "end"))
            if not start < end <= length or not isinstance(item["reason"], str) or not item["reason"].strip():
                raise ValueError(f"Choose a valid {group} interval inside the film and give its reason")
            if group == "quiet":
                quiet.append((start, end))
                continue
            if group == "under":
                level = number(item.get("level", FAINT), "level")
                if not .15 <= level <= .85:
                    raise ValueError("Set an under level from 0.15 to 0.85; music never goes silent")
                if end - start < 2 * UNDER_RAMP * SR:
                    raise ValueError(f"Make an under interval at least {2*UNDER_RAMP:g}s long so the music can glide")
                under.append((start, end, level))
                continue
            if not isinstance(item.get("file"), str) or not isinstance(item.get("kind"), str) or item["kind"] not in BUS:
                raise ValueError("Use a local file with kind ambience, effect or music")
            path = (root / item["file"]).resolve()
            if (root / "assets") not in path.parents or not path.is_file():
                raise ValueError("Store sound files in this project's assets folder")
            if "crossfade" in item:
                if item["kind"] != "music" or "fadeIn" in item:
                    raise ValueError("Use crossfade only on incoming music in place of fadeIn")
                overlaps[start] = samples(item["crossfade"], "crossfade")
                if not overlaps[start]:
                    raise ValueError("Use a positive crossfade")
            count = end - start
            offset = samples(item.get("offset", 0), "offset")
            gain = number(item.get("gain", 1), "gain")
            edges = {"effect": (.005, .005), "ambience": (.25, .25), "music": (1.5, 3.0)}[item["kind"]]
            fades = [samples(item[k], k) if k in item else min(count//3, round(e*SR))
                     for k, e in zip(("fadeIn", "fadeOut"), edges)]
            if (item["kind"] != "music" and sum(fades) > count) or count < 3 or not 0 < gain <= 10:
                raise ValueError("Fit both fades inside a cue and set a positive gain up to 10")
            cues.append((start, end, BUS[item["kind"]], path, offset, gain, fades))
    cues.sort()
    join_sections(cues, overlaps)
    music_continuity(cues, length)
    under.sort()
    if any(a[1] > b[0] for a,b in zip(under,under[1:])):
        raise ValueError("Combine overlapping under intervals")
    return cues, quiet, under


def read(folder, length):
    return _read(folder, length)[:2]


def soften(buf, lo, hi, floor=QUIET_FLOOR):
    """Ease supporting layers down to a faint floor around a line, never to silence.
    Narration and demonstration audio are on other buses and stay untouched."""
    ramp = SR // 2
    a = max(0, lo - ramp)
    b = min(len(buf), hi + ramp)
    buf[a:lo] *= np.linspace(1, floor, lo-a)[:, None]
    buf[lo:hi] *= floor
    buf[hi:b] *= np.linspace(floor, 1, b-hi)[:, None]


def envelope(n, level, ramp=UNDER_RAMP):
    """Gain for an under interval of n samples: glide from 1 down to level, hold, glide back to 1."""
    r = min(round(ramp*SR), n//2)
    g = np.full(n, level, dtype="f8")
    g[:r] = np.linspace(1, level, r)
    g[n-r:] = np.linspace(level, 1, r)
    return g


def check_silence(clip, label):
    hop = SR//10
    blocks = clip[:len(clip)//hop*hop].reshape(-1, hop, 2)
    silent = np.max(np.abs(blocks),axis=(1,2)) < 1e-6
    if len(silent)>=5 and np.any(np.convolve(silent.astype(int), np.ones(5), "valid")>=5):
        raise ValueError(f"{label} has a silent passage. Trim it or supply continuous music.")


def shape_bed(folder, signal):
    """Apply music-only rides before studio effects are added."""
    _, _, under = _read(folder, len(signal))
    check_silence(signal, "Music bed")
    for a, b, level in under:
        signal[a:b] *= envelope(b-a, level)[:, None]


def apply(folder, *, score=None, background=None, settings=None):
    """Apply to a Shorts Score or the studio pre-voice stereo buffer. Never tile a clip."""
    if (score is None) == (background is None):
        raise ValueError("Choose one sound destination")
    settings = settings or {}
    buses = (score.buses if score is not None else {key:background for key in BUS.values()})
    length = len(buses["music"])
    cues, quiet, under = _read(folder, length)
    uses = defaultdict(list)
    notes = []
    existing_music = settings.get("bed") or (score is not None and np.any(buses["music"]))
    if not existing_music and not any(c[2] == "music" for c in cues):
        print("DRAFT · No music selected. Supply a continuous original or licensed score for release.")
    if existing_music and score is not None:
        shape_bed(folder, buses["music"])
    for lo, hi, bus, path, offset, gain, (up, down) in cues:
        if bus == "music":
            if existing_music:
                raise ValueError("Choose either timed music or an existing score for this project")

        if bus != "music" and any(a <= lo and hi <= b for a,b in quiet):
            raise ValueError(f"{path.name} falls entirely inside a quiet interval")
        if score is None:
            gain *= settings.get("music", .26) if bus=="music" else settings.get("effects", 1)
            if not gain:
                raise ValueError(f"Raise the studio {'music' if bus=='music' else 'effects'} gain or remove {path.name}")
        elif bus == "hit":
            with score.on(bus):
                if not score._role(path.name, lo/SR)[1]:
                    raise ValueError("Too many Shorts effects. Keep the meaningful contact.")
        clip = bed.load(path, hi-lo, SR, offset=offset).copy()
        if len(clip) < hi-lo:
            raise ValueError(f"{path.name} ends too early. Shorten the cue or supply a longer take.")
        if up:
            clip[:up] *= np.sin(np.linspace(0, np.pi/2, up))[:, None]
        if down:
            clip[-down:] *= np.cos(np.linspace(0, np.pi/2, down))[:, None]
            clip[-1] = 0
        if score is None and bus != "music":
            notes.extend(tone_notes(clip, path.name))
        if bus == "music":
            check_silence(clip, path.name)
            for a, b, level in under:
                a2, b2 = max(a, lo), min(b, hi)
                if a2 < b2:
                    clip[a2-lo:b2-lo] *= envelope(b-a, level)[a2-a:b2-a, None]
        buses[bus][lo:hi] += gain * clip
        uses[path].append(lo/SR)
    for path, times in uses.items():
        if len(times) >= 2:
            notes.append(f"Repeated file {path.name} at {', '.join(f'{t:g}' for t in times)}s. Check for a recurring cue.")
    targets = ([(k,b) for k,b in buses.items() if k!="proof"] if score is not None
               else [("background", background)])
    for name, buf in targets:
        for a,b in quiet:
            soften(buf, a, b)
        if name != "ui":
            if np.any(buf):
                notes.extend(tone_notes(buf, name))
                if name != "music" and not (name == "background" and (existing_music or any(c[2]=="music" for c in cues))):
                    notes.extend(pulse_notes(buf, name))
    for note in notes:
        print("LISTEN ·", note)
    return notes
