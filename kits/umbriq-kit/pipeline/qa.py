"""Automatic checks before a film is exported. Writes qa.json, qa.md and qa-sheet.jpg next to the video.

    python -m pipeline.qa film.mp4 [--text film.text.json] [--timings voice.timings.json] [--srt captions.srt]
                                   [--mix mix-report.json] [--layout vertical|landscape]

What it checks
  format     size, 9:16 for Shorts, frame rate, audio and caption tracks present
  picture    frozen stretches (grain-proof: compared on blurred thumbnails), black frames, letterbox bars,
             motion in the first second, no static title card in the first three seconds
  opening    the voice starts within the first second (a fail for a vertical Short, a warning for 16:9)
  text       (nk films: every on-screen string is logged while rendering)
             cut off at the frame edge, outside the mobile-safe zone or under the Shorts buttons,
             two strings overlapping, low contrast without a backing pill, words inside a QA_CLEAR zone
             (the area where a visual test runs)
  proofread  "1 layers", doubled words, stray spaces, a/an, words a spellchecker doesn't know (info)
  sync       a number said aloud while a different but close number is on screen ("1970" said, "1907" shown)
  captions   reading speed, line length, minimum time on screen
  sound      measured mix levels against the channel rules and loudness

Levels: fail blocks export (unless --force), warn is shown in the report, info is for a person to glance at.
A film can declare QA_STILL = [(t0, t1), ...] where stillness is the point (a stare test), QA_CLEAR =
[(t0, t1, (x0, y0, x1, y1)), ...] where nothing may be written, and QA_WORDS = [...] for spellings it means.
"""
import json, os, re, subprocess, sys
from collections import defaultdict
import numpy as np

from . import speech

FAIL, WARN, INFO = "fail", "warn", "info"
PLURAL_OK = set("""bus gas lens news series species means plus physics mathematics his its this was is has does yes
always perhaps thus us chaos canvas atlas iris bonus focus virus campus status census radius minus bias kudos
corps glass class grass mass pass less loss boss moss cross dress process access success""".split())


# ------------------------------------------------------------------ helpers
class Report:
    def __init__(self):
        self.items = []
        self.facts = {}

    def add(self, level, check, msg, t=None, box=None, key=None):
        k = key or (check, msg)
        for it in self.items:
            if it["_k"] == k:
                it["count"] += 1
                return
        self.items.append({"level": level, "check": check, "msg": msg, "t": None if t is None else round(t, 2),
                           "box": box, "count": 1, "_k": k})

    @property
    def status(self):
        lv = {i["level"] for i in self.items}
        return FAIL if FAIL in lv else WARN if WARN in lv else "pass"

    def dump(self):
        return {"status": self.status, "facts": self.facts,
                "items": [{k: v for k, v in i.items() if k != "_k"} for i in self.items]}


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def thumbs(path, fps=10, w=96):
    """Grey thumbnails at `fps`, blurred so film grain doesn't count as motion. -> (N, h, w) float32 0..255"""
    info = probe(path)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    W, H = int(v["width"]), int(v["height"])
    h = int(round(w * H / W / 2)) * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h}:flags=area,gblur=sigma=1",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)


def spans(mask, fps):
    """Runs of True -> [(t0, t1)]"""
    out, start = [], None
    for i, m in enumerate(list(mask) + [False]):
        if m and start is None:
            start = i
        elif not m and start is not None:
            out.append((start / fps, i / fps))
            start = None
    return out


def inside(t, wins):
    return any(a - 0.05 <= t <= b + 0.05 for a, b in wins)


def overlap(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return max(0, w) * max(0, h)


def area(b):
    return max(0, b[2] - b[0]) * max(0, b[3] - b[1])


def read_srt(path):
    cues = []
    for block in re.split(r"\n\s*\n", open(path, encoding="utf-8").read().strip()):
        ls = block.strip().splitlines()
        if len(ls) < 3:
            continue
        m = re.match(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", ls[1])
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        a = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        b = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        cues.append((a, b, "\n".join(ls[2:])))
    return cues


NUM = re.compile(r"(?<![\w.])[-−]?\d[\d,]*(?:\.\d+)?")


def numbers(s):
    out = []
    for m in NUM.findall(s or ""):
        try:
            out.append(float(m.replace(",", "").replace("−", "-")))
        except ValueError:
            pass
    return out


# ------------------------------------------------------------------ checks
def check_format(rep, path, layout):
    info = probe(path)
    vs = [s for s in info["streams"] if s["codec_type"] == "video"]
    if not vs:
        rep.add(FAIL, "format", "no video stream")
        return None
    v = vs[0]
    W, H = int(v["width"]), int(v["height"])
    num, den = (int(x) for x in v.get("r_frame_rate", "30/1").split("/"))
    fps = num / max(den, 1)
    dur = float(info["format"].get("duration", 0))
    rep.facts.update(size=f"{W}x{H}", fps=round(fps, 2), duration=round(dur, 2),
                     audio=any(s["codec_type"] == "audio" for s in info["streams"]),
                     captions=any(s["codec_type"] == "subtitle" for s in info["streams"]))
    if layout == "vertical":
        if H <= W:
            rep.add(FAIL, "format", f"Shorts should be vertical 9:16, this is {W}x{H}")
        elif abs(W / H - 9 / 16) > 0.01:
            rep.add(WARN, "format", f"not 9:16 ({W}x{H})")
    if not rep.facts["audio"]:
        rep.add(FAIL, "format", "no audio track")
    if not rep.facts["captions"]:
        rep.add(INFO, "format", "no caption track in the file (upload the .srt alongside)")
    if fps < 23.9:
        rep.add(WARN, "format", f"frame rate {fps:.1f} is low")
    return W, H, fps, dur


def check_picture(rep, path, still, opening_voice, short=True):
    fps = 10
    th = thumbs(path, fps)
    if len(th) < 2:
        rep.add(FAIL, "picture", "video too short to check")
        return
    # motion = share of the picture (in %) that changed by more than 4 grey levels; grain is blurred away,
    # so a thin line or a needle moving still counts, and a frozen frame reads 0
    diff = (np.abs(np.diff(th, axis=0)) > 4).mean(axis=(1, 2)) * 100
    luma = th.mean(axis=(1, 2))
    rep.facts["motion_mean_pct"] = round(float(diff.mean()), 2)
    # frozen: under 0.05% of the picture changing for 2 s or more, outside declared still windows
    for a, b in spans(diff < 0.05, fps):
        if b - a >= 2.0 and not (inside(a, still) and inside(b, still)):
            lvl = FAIL if b - a >= 4.0 else WARN
            rep.add(lvl, "picture", f"picture frozen for {b - a:.1f} s ({a:.1f}-{b:.1f} s)", t=(a + b) / 2)
    for a, b in spans(luma < 10, fps):
        if b - a >= 0.4 and a > 0.2 and b < len(luma) / fps - 0.3:
            rep.add(FAIL, "picture", f"black frames {a:.1f}-{b:.1f} s", t=a)
    # letterbox / pillarbox: border rows or columns that never change and stay dark
    var_r = th.std(axis=0).mean(axis=1)
    mean_r = th.mean(axis=(0, 2))
    var_c = th.std(axis=0).mean(axis=0)
    mean_c = th.mean(axis=(0, 1))
    def edge(var, mean):
        n = 0
        for v_, m_ in zip(var, mean):
            if v_ < 0.6 and m_ < 18:
                n += 1
            else:
                break
        return n
    h, w = th.shape[1:]
    bars = {"top": edge(var_r, mean_r) / h, "bottom": edge(var_r[::-1], mean_r[::-1]) / h,
            "left": edge(var_c, mean_c) / w, "right": edge(var_c[::-1], mean_c[::-1]) / w}
    for side, f in bars.items():
        if f > 0.04:
            rep.add(WARN, "picture", f"a still dark bar along the {side} edge ({f * 100:.0f}% of the frame): crop or letterbox?")
    # opening: motion by 1 s, and no static title card in the first 3 s
    k1 = min(len(th) - 1, fps)
    moved = max((np.abs(th[k1] - th[0]) > 4).mean() * 100, diff[:k1].max() if k1 else 0)
    rep.facts["motion_first_second_pct"] = round(float(moved), 2)
    if moved < 1.0 and not inside(0.5, still):
        rep.add(FAIL, "opening", f"almost nothing moves in the first second ({moved:.1f}% of the picture)")
    k3 = min(len(diff), 3 * fps)
    if k3 and (diff[:k3] < 0.05).mean() > 0.8 and not inside(1.5, still):
        rep.add(FAIL, "opening", "the first three seconds are almost still (a static title card?)")
    if opening_voice is not None:
        rep.facts["voice_starts"] = round(opening_voice, 2)
        if opening_voice > 1.5:
            # a Short must speak at once; a 16:9 film may open on picture, so there it is only a warning
            rep.add(FAIL if short else WARN, "opening", f"the voice starts at {opening_voice:.1f} s; start it within the first second")
        elif opening_voice > 1.0:
            rep.add(WARN, "opening", f"the voice starts at {opening_voice:.1f} s")


def check_text(rep, tj, clear):
    D = tj["design"]
    SAFE, BTN = tj["safe"], tj["buttons"]
    strings = set()
    for fr in tj["frames"]:
        t = fr["t"]
        items = [x for x in fr["text"] if x["a"] >= 0.25]
        for x in items:
            b, s = x["box"], x["s"].replace("\n", " ")
            strings.add(x["s"])
            if b[0] < -1 or b[1] < -1 or b[2] > D[0] + 1 or b[3] > D[1] + 1:
                rep.add(FAIL, "text", f"\"{s}\" is cut off at the frame edge", t, b, ("clip", s))
            elif b[0] < SAFE[0] or b[1] < SAFE[1] or b[2] > SAFE[2] or b[3] > SAFE[3]:
                rep.add(WARN, "text", f"\"{s}\" is outside the mobile-safe zone", t, b, ("safe", s))
            if overlap(b, BTN) > 0.15 * area(b):
                rep.add(WARN, "text", f"\"{s}\" sits under the Shorts buttons on the right", t, b, ("btn", s))
            con, pill = x.get("contrast"), x.get("pill", 0)
            if con is not None and pill < 0.5 and x["a"] >= 0.9:
                if con < 2.0:
                    rep.add(FAIL, "text", f"\"{s}\" has very low contrast ({con:.1f}:1)", t, b, ("con", s))
                elif con < 3.0 and x["size"] < 30:
                    rep.add(WARN, "text", f"\"{s}\" has low contrast ({con:.1f}:1)", t, b, ("con", s))
            for a0, a1, zb in clear:
                if a0 <= t <= a1 and overlap(b, zb) > 0:
                    rep.add(FAIL, "text", f"\"{s}\" is drawn over the area of the visual test", t, b, ("clear", s))
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                p, q = items[i], items[j]
                if p["s"] == q["s"]:
                    continue
                o = overlap(p["box"], q["box"])
                small = min(area(p["box"]), area(q["box"])) or 1
                if o > 0.2 * small:
                    lvl = FAIL if o > 0.5 * small and p["a"] > 0.9 and q["a"] > 0.9 else WARN
                    s1, s2 = p["s"].replace("\n", " "), q["s"].replace("\n", " ")
                    rep.add(lvl, "text", f"\"{s1}\" overlaps \"{s2}\"", t, p["box"], ("ovl", s1, s2))
    rep.facts["on_screen_strings"] = len(strings)
    return strings


NUMBER_WORDS = set("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
                   "seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred "
                   "thousand had that".split())


def proofread(rep, texts, extra_words=()):
    lex = {w.lower() for k in speech.load_lexicon() for w in re.findall(r"[A-Za-z']+", k)}
    ok = lex | {w.lower() for w in extra_words}
    unknown = set()
    try:
        from spellchecker import SpellChecker
        sp = SpellChecker()
    except ImportError:
        sp = None
    for src, s in texts:
        s1 = s.replace("\n", " ")
        for m in re.finditer(r"(?<![\d.,])\b1\s+([A-Za-z]+)", s1):
            w = m.group(1)
            if w.lower().endswith("s") and w.lower() not in PLURAL_OK and not w.lower().endswith(("ss", "us", "is")):
                rep.add(FAIL, "proofread", f"\"{m.group(0)}\" in {src}: singular after 1", key=("one", m.group(0)))
        for m in re.finditer(r"\b(\w+)\s+\1\b", s1, re.I):
            if not m.group(1).isdigit() and m.group(1).lower() not in NUMBER_WORDS:   # "nineteen nineteen" is a year
                rep.add(WARN, "proofread", f"doubled word \"{m.group(0)}\" in {src}", key=("dbl", m.group(0)))
        if re.search(r"\S  +\S", s1) or re.search(r"\s[,.;:!?](?!\d)", s1):
            rep.add(WARN, "proofread", f"stray space in {src}: \"{s1[:60]}\"", key=("sp", re.sub(r"\d+", "#", s1)))
        for m in re.finditer(r"\b([Aa])\s+([aeiouAEIOU]\w*)", s1):
            w = m.group(2).lower()
            if not w.startswith(("uni", "use", "usu", "uti", "eu", "one", "once", "ur")):
                rep.add(WARN, "proofread", f"\"{m.group(0)}\" in {src}: an?", key=("a", m.group(0)))
        for m in re.finditer(r"\b([Aa]n)\s+([b-df-hj-np-tv-zB-DF-HJ-NP-TV-Z]\w*)", s1):
            w = m.group(2)
            if not (w.lower().startswith(("hour", "honest", "heir", "honou")) or (w.isupper() and w[0] in "FHLMNRSX")):
                rep.add(WARN, "proofread", f"\"{m.group(0)}\" in {src}: a?", key=("an", m.group(0)))
        if sp:
            words = [w for w in re.findall(r"[A-Za-z][a-z']+", s1) if len(w) > 3]
            for w in sp.unknown([w.lower().strip("'") for w in words]):
                if w not in ok and not w.endswith("'s"):
                    unknown.add(w)
    if unknown:
        rep.add(INFO, "proofread", "spellchecker doesn't know: " + ", ".join(sorted(unknown)[:30]))


def check_sync(rep, tj, lines, timings):
    """A number said aloud while a different but close number is on screen."""
    if not tj or not lines:
        return
    frames = tj["frames"]
    for line, (a, b) in zip(lines, timings):
        said = numbers(speech.caption_text(line))
        if not said:
            continue
        shown = set()
        for fr in frames:
            if a - 0.5 <= fr["t"] <= b + 2.0:
                for x in fr["text"]:
                    if x["a"] >= 0.5:
                        shown.update(numbers(x["s"]))
        for n in said:
            if n in shown or not shown:
                continue
            near = [v for v in shown if v and n and 0.75 < v / n < 1.33 and v != n]
            if near:
                rep.add(WARN, "sync", f"said {n:g} while the screen shows {near[0]:g} (line: \"{line[:50]}\")", a)


def check_captions(rep, srt):
    cues = read_srt(srt)
    for a, b, s in cues:
        d = b - a
        n = len(s.replace("\n", ""))
        if d < 0.8:
            rep.add(WARN, "captions", f"caption on screen only {d:.2f} s: \"{s[:40]}\"", a)
        if any(len(l) > 42 for l in s.splitlines()):
            rep.add(WARN, "captions", f"caption line over 42 characters: \"{s[:40]}\"", a)
        if d > 0 and n / d > 20:
            rep.add(WARN, "captions", f"caption reads at {n / d:.0f} characters a second: \"{s[:40]}\"", a)
    for (a, b, _), (c, d, s) in zip(cues, cues[1:]):
        if c < b - 0.01:
            rep.add(WARN, "captions", f"captions overlap at {c:.1f} s", c)
    rep.facts["caption_cues"] = len(cues)


def check_sound(rep, path, mix):
    from .mix import measure_loudness
    L = measure_loudness(path)
    rep.facts["loudness"] = L
    if L.get("lufs") is not None and not -15.5 <= L["lufs"] <= -12.5:
        rep.add(WARN, "sound", f"loudness {L['lufs']} LUFS (aim for -14)")
    if L.get("true_peak") is not None and L["true_peak"] > -0.5:
        rep.add(WARN, "sound", f"true peak {L['true_peak']} dBTP is too hot")
    if mix:
        rep.facts["mix"] = mix.get("buses")
        for note in mix.get("listening", []):
            rep.add(WARN, "sound", note)
        mu = mix["buses"].get("music", {}).get("under_voice_speech_db")
        if not mix.get("music_ok", True):
            rep.add(WARN, "sound", f"music relative to speech is {mu} dB, outside the configured mix range")
        if not mix.get("amb_ok", True):
            am = mix["buses"].get("amb", {}).get("under_voice_speech_db")
            rep.add(WARN, "sound", f"ambience is only {am} dB under the voice")


# ------------------------------------------------------------------ outputs
def sheet(rep, path, tj, out_jpg, size):
    from PIL import Image, ImageDraw
    flagged = [i for i in rep.items if i["t"] is not None and i["level"] in (FAIL, WARN)][:12]
    if not flagged:
        return None
    W, H = size
    tw = 240
    th = int(tw * H / W)
    cols = 4
    rows = (len(flagged) + cols - 1) // cols
    S = Image.new("RGB", (cols * tw, rows * (th + 30)), (16, 16, 16))
    k = (tw / tj["design"][0]) if tj else tw / W
    for j, it in enumerate(flagged):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{it['t']:.2f}", "-i", path, "-frames:v", "1",
                              "-vf", f"scale={tw}:{th}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True).stdout
        if len(raw) != tw * th * 3:
            continue
        im = Image.frombytes("RGB", (tw, th), raw)
        d = ImageDraw.Draw(im)
        col = (255, 60, 60) if it["level"] == FAIL else (255, 200, 40)
        if it["box"]:
            b = it["box"]
            d.rectangle([b[0] * k, b[1] * k, b[2] * k, b[3] * k], outline=col, width=2)
        if tj:
            sf = tj["safe"]
            d.rectangle([sf[0] * k, sf[1] * k, sf[2] * k, sf[3] * k], outline=(80, 160, 255))
        x, y = (j % cols) * tw, (j // cols) * (th + 30)
        S.paste(im, (x, y))
        ImageDraw.Draw(S).text((x + 4, y + th + 2), f"{it['t']:.1f}s {it['check']}", fill=col)
        ImageDraw.Draw(S).text((x + 4, y + th + 15), it["msg"][:38], fill=(220, 220, 220))
    S.save(out_jpg, quality=85)
    return out_jpg


def markdown(d, title):
    lines = [f"# QA: {title}", "", f"**Status: {d['status'].upper()}**", ""]
    f = d["facts"]
    lines.append(f"- {f.get('size')} at {f.get('fps')} fps, {f.get('duration')} s; voice starts at {f.get('voice_starts')} s")
    if f.get("loudness"):
        lines.append(f"- loudness {f['loudness'].get('lufs')} LUFS, true peak {f['loudness'].get('true_peak')} dBTP")
    if f.get("mix"):
        lines.append("- mix: " + "; ".join(f"{b} {json.dumps(v)}" for b, v in f["mix"].items()))
    lines.append("")
    for lvl in (FAIL, WARN, INFO):
        its = [i for i in d["items"] if i["level"] == lvl]
        if its:
            lines.append(f"## {lvl} ({len(its)})")
            for i in its:
                t = f" at {i['t']} s" if i["t"] is not None else ""
                c = f" (x{i['count']})" if i["count"] > 1 else ""
                lines.append(f"- {i['check']}{t}: {i['msg']}{c}")
            lines.append("")
    lines.append("Not checked by machine: whether the narration says every word, name and number as written, how the "
                 "voice and music actually sound to a person, whether the joke lands, and facts in the script. Listen "
                 "once before posting; Gemini Neon High can also watch and listen to the film (team jobs narration-check, watch).")
    return "\n".join(lines) + "\n"


def run(video, text=None, timings=None, lines=None, srt=None, mix=None, layout="vertical",
        still=(), clear=(), words=(), out_dir=None, title=None):
    rep = Report()
    fmt = check_format(rep, video, layout)
    T = timings or []
    check_picture(rep, video, list(still), T[0][0] if T else None, short=layout == "vertical")
    tj = json.load(open(text)) if isinstance(text, str) and os.path.exists(text) else text
    strings = check_text(rep, tj, list(clear)) if tj else set()
    texts = [("on-screen text", s) for s in strings] + [(f"line {i + 1}", speech.caption_text(l))
                                                        for i, l in enumerate(lines or [])]
    if srt and os.path.exists(srt):
        texts += [("captions", c[2]) for c in read_srt(srt)]
        check_captions(rep, srt)
    proofread(rep, texts, words)
    check_sync(rep, tj, lines, T)
    check_sound(rep, video, mix)
    d = rep.dump()
    out_dir = out_dir or os.path.dirname(os.path.abspath(video))
    json.dump(d, open(os.path.join(out_dir, "qa.json"), "w"), indent=1)
    if fmt:
        sheet(rep, video, tj, os.path.join(out_dir, "qa-sheet.jpg"), fmt[:2])
    open(os.path.join(out_dir, "qa.md"), "w").write(markdown(d, title or os.path.basename(video)))
    return d


def short_summary(d):
    n = defaultdict(int)
    for i in d["items"]:
        n[i["level"]] += 1
    return f"QA {d['status'].upper()}: {n[FAIL]} fail, {n[WARN]} warn, {n[INFO]} info"


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--text")
    ap.add_argument("--timings")
    ap.add_argument("--srt")
    ap.add_argument("--mix")
    ap.add_argument("--layout", default="vertical")
    a = ap.parse_args()
    tm = json.load(open(a.timings)) if a.timings else {}
    d = run(a.video, a.text, tm.get("timings"), tm.get("lines"), a.srt,
            json.load(open(a.mix)) if a.mix else None, a.layout)
    print(short_summary(d))
    sys.exit(1 if d["status"] == FAIL else 0)
