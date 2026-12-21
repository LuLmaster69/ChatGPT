#!/usr/bin/env python3
"""Ordinary Time Machine • create, audition, render and verify an episode."""

from pathlib import Path
import argparse, hashlib, json, math, os, re, shutil, subprocess, sys
from scripts import sound, voice, pace, editor

ROOT = Path(__file__).resolve().parent
PROJECTS = ROOT / "projects"
ACTIONS = "doctor new voice speak measure pace board listen draft strip audit frames mix finish build check qa tracks".split()


def dub_voice_problem(f, src):
    """A film in a language other than English must not use the channel's default narrator, which is English.
    Returns a message when it would, else None."""
    lang = f.get("language", "eng")
    if lang == "eng":
        return None
    path, _ = voice.find_speaker(src)
    if path is None or Path(path).resolve() == (ROOT / "voice" / "speaker.json").resolve():
        return (f"This film's language is {lang}, and the default narrator is for English only. Describe a new voice "
                f"for this language in the Fish Audio app's instructions first: python3 scripts/voice.py --design "
                f"\"<a native speaker of the language: age, pitch, accent, pace>\" --project {src}")
    return None


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def read(path):
    return path.read_text(encoding="utf-8-sig")


def write(path, obj):
    path.write_text(
        json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def run(cmd):
    subprocess.run(cmd, check=True)


def probe(path):
    return json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                path,
            ]
        )
    )


def dimensions(f):
    """Size of the finished file. Frames are always drawn at 1920x1080 (or 1080x1920); the encode scales them to
    the output size: film.json "output" or the OTM_OUT env var, as 480, 720 or 1080 (the short side). Default 1080."""
    short = int(os.environ.get("OTM_OUT") or f.get("output") or 1080)
    w, h = round(short * 16 / 9 / 2) * 2, short
    return (h, w) if f["layout"] == "vertical" else (w, h)


def run_qa(path, f, src, out):
    """The same QA as the 2D Shorts: format, freezes, black frames, opening, captions, proofread, loudness."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from pipeline import qa
    from pipeline import speech
    lines = speech.spoken_lines(read(src / "narration.txt")) if (src / "narration.txt").exists() else None
    d = qa.run(str(path), lines=lines, srt=str(src / "captions.srt") if (src / "captions.srt").exists() else None,
               layout=f["layout"], still=[tuple(x) for x in f.get("qaStill", [])], out_dir=str(out), title=f["title"])
    print(qa.short_summary(d), "->", out / "qa.md")
    for i in d["items"]:
        if i["level"] in ("fail", "warn"):
            print(f"  {i['level']} {i['check']}: {i['msg']}")
    from pipeline import review
    if review.enabled(src):
        need(d["status"] != "fail", "REVIEW HOLD · fix technical QA before approval")
        review.prepare(path,project=src,kind="studio")
    return d


def frame_count(f):
    return round(f["duration"] * f["fps"])


def validate(f):
    editor.check_audio(f)
    d = f["duration"]
    need(
        isinstance(d, (float, int)) and math.isfinite(d) and d > 0,
        "Set duration from the edit and author at least one shot. The blank starter has no runtime.",
    )
    need(f["layout"] in ("wide", "vertical"), "Use wide or vertical")
    need(not f.get("html") or f["layout"] == "wide", "DOM study uses wide layout")
    need(
        f["fps"] in (24, 25, 30, 50, 60)
        and d >= 1
        and abs(frame_count(f) - d * f["fps"]) < 1e-6,
        "Duration must end on a frame at 24, 25, 30, 50 or 60 fps",
    )
    need(re.fullmatch("[a-z]{3}", f["language"]), "Set a three-letter language code")
    need(
        type(f.get("delayMs", 0)) == int and f.get("delayMs", 0) >= 0,
        "delayMs must be a nonnegative integer",
    )
    if f.get("voice"):
        need(
            re.fullmatch(r"[\w-]+\.(wav|flac|mp3|m4a|ogg)", f["voice"]),
            "Use a local audio filename",
        )
    need(f["shots"] and f["shots"][0]["at"] == 0, "First shot must start at 0")
    prev = -1
    for i, s in enumerate(f["shots"]):
        start = s["at"]
        end = f["shots"][i + 1]["at"] if i + 1 < len(f["shots"]) else d
        tick = math.ceil(start * f["fps"] - 1e-7)
        need(
            prev < tick < frame_count(f) and start < end,
            "Check shot order and duration",
        )
        prev = tick
        if s.get("kind") == "still":
            need(
                s.get("image") in f.get("images", {})
                and s.get("fit", "contain") in ("contain", "cover"),
                "Specify a local image and contain or cover.",
            )
        if s.get("kind") == "footage":
            need(
                re.fullmatch(r"[a-z0-9][a-z0-9-]*", s.get("plate", "")),
                "Footage requires a clip name.",
            )
        if s.get("kind") == "counter":
            need(
                type(s["value"]) == int
                and start < s["land"]
                and s["land"] + 1 / f["fps"] <= end,
                "Counter needs an integer value and an in-shot landing time",
            )
        if s.get("kind") in ("map", "relief", "photo"):
            need(
                s.get("image") in f.get("images", {}),
                "Check shot image",
            )
        if s.get("kind") == "relief":
            need(not s.get("route"), "Use a flat map to draw a route")
        if s.get("kind") in ("map", "relief"):
            need(
                (not s.get("route") or len(s["route"]) >= 2),
                "Check map route",
            )
    for c in f.get("cues", []):
        need(
            c["type"] in sound.TYPES
            and 0 <= c["t"] < d
            and 0.01 <= c.get("duration", 1) <= 60
            and abs(c.get("pan", 0)) <= 1
            and 0 <= c.get("gain", 1) <= 10,
            "Bad sound cue " + str(c),
        )
    need(all(0 <= t < d for t in f.get("audit", [])), "Invalid audit timestamp")
    need(
        not re.search(r"sk-[a-zA-Z0-9_-]{18,}", json.dumps(f)),
        "Check film.json for a credential",
    )


def subtitles(text, d):
    prev = 0
    count = 0

    def sec(t):
        h, m, s, ms = map(int, re.split("[:,]", t))
        need(m < 60 and s < 60, "Invalid minutes or seconds")
        return h * 3600 + m * 60 + s + ms / 1000

    for block in re.split(r"\n\s*\n", text.strip().replace("\r", "")):
        lines = block.splitlines()
        need(len(lines) >= 3 and lines[0].isdigit(), "Expected numbered SRT blocks")
        stamp = r"\d{2}:\d{2}:\d{2},\d{3}"
        need(re.fullmatch(stamp + " --> " + stamp, lines[1]), "Invalid SRT timestamp")
        a, b = map(sec, lines[1].split(" --> "))
        need(
            prev <= a < b <= d and any(line.strip() for line in lines[2:]),
            "Overlapping, empty or out-of-range caption " + lines[0],
        )
        prev = b
        count += 1
    return count


def fingerprint(src, film):
    digest = hashlib.sha256()
    # Reusing image frames remains safe across edits to voice, sound, captions and credits.
    visual = {
        k: v
        for k, v in film.items()
        if k
        not in ("voice", "delayMs", "score", "cues", "audit", "credits", "masterMix")
    }
    digest.update(json.dumps(visual, sort_keys=True).encode())
    files = (
        list((ROOT / "system").glob("*"))
        + [p for p in (src / "assets").rglob("*")
           if p.suffix.lower() not in {".wav", ".mp3", ".flac", ".ogg", ".m4a"}]
        + list(src.glob("scene.*"))
        + [ROOT / "scripts/render.mjs"]
    )
    for p in sorted(files):
        if p.is_file():
            digest.update(
                p.relative_to(ROOT).as_posix().encode()
                + b"\0"
                + hashlib.sha256(p.read_bytes()).digest()
            )
    return digest.hexdigest()[:16]


def samples(f, edges=False):
    pts = set()
    for i, s in enumerate(f["shots"]):
        a = s["at"]
        b = f["shots"][i + 1]["at"] if i + 1 < len(f["shots"]) else f["duration"]
        pts.add((a + b) * 0.5)
        if "land" in s:
            pts.add(s["land"] + 0.5 / f["fps"])
        for item in s.get("read", []):
            pts.update(
                [
                    item["ready"] + 0.5 / f["fps"],
                    max(a, item.get("until", b) - 1 / f["fps"]),
                ]
            )
        if edges:
            pts.update(
                [
                    math.ceil(a * f["fps"] - 1e-7) / f["fps"],
                    (math.ceil(b * f["fps"] - 1e-7) - 1) / f["fps"],
                ]
            )
    pts.update(f.get("audit", []))
    return sorted({min(frame_count(f) - 1, round(x * f["fps"])) for x in pts})


def sheet(f, frames, ids, path):
    from PIL import Image, ImageDraw, ImageFont

    w, h = (270, 480) if f["layout"] == "vertical" else (480, 270)
    n = 4 if w < h else 3
    font = ImageFont.truetype(str(ROOT / "system/DejaVuSansMono.ttf"), 16)
    for page in range(0, len(ids), n * 5):
        group = ids[page : page + n * 5]
        canvas = Image.new(
            "RGB",
            (
                (w + 8) * min(len(group), n) + 8,
                (h + 35) * math.ceil(len(group) / n) + 8,
            ),
            "#0b1117",
        )
        draw = ImageDraw.Draw(canvas)
        for j, i in enumerate(group):
            x = (j % n) * (w + 8) + 8
            y = j // n * (h + 35) + 8
            with Image.open(frames / f"{i:06}.jpg") as im:
                canvas.paste(im.resize((w, h), Image.Resampling.LANCZOS), (x, y))
            shot = next(
                s for s in reversed(f["shots"]) if s["at"] <= i / f["fps"] + 1e-8
            )
            draw.text(
                (x, y + h + 4),
                f"{i/f['fps']:6.2f}s   {shot['kind']}",
                font=font,
                fill="#94dccc",
            )
        p = path / ("audit.jpg" if page == 0 else f"audit-{page//(n*5)+1}.jpg")
        canvas.save(p, quality=94)
        print("Inspect", p)


def verify(path, f, subs):
    meta = probe(path)
    v, a = [
        next(s for s in meta["streams"] if s["codec_type"] == kind)
        for kind in ("video", "audio")
    ]
    need(
        (v["width"], v["height"]) == dimensions(f)
        and v["codec_name"] == "h264"
        and v["pix_fmt"] == "yuv420p",
        "Picture format mismatch",
    )
    need(
        a["codec_name"] == "aac"
        and a["channels"] == 2
        and int(a["sample_rate"]) == 48000,
        "Sound format mismatch",
    )
    need(
        all(abs(float(k["duration"]) - f["duration"]) < 0.035 for k in [v, a]),
        "Picture or audio duration mismatch",
    )
    pts = sorted(
        float(x)
        for x in subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "packet=pts_time",
                "-of",
                "csv=p=0",
                path,
            ]
        ).splitlines()
    )
    need(
        len(pts) == frame_count(f)
        and all(abs(t - i / f["fps"]) < 0.00003 for i, t in enumerate(pts)),
        "Missing, duplicated or shifted frames",
    )
    run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            path,
            "-map",
            "0:v",
            "-map",
            "0:a",
            "-f",
            "null",
            "-",
        ]
    )
    count = 0
    if subs.exists():
        count = subtitles(read(subs), f["duration"])
        muxed = subprocess.check_output(
            ["ffmpeg", "-v", "error", "-i", path, "-map", "0:s:0", "-f", "srt", "-"]
        ).decode("utf-8")
        need(subtitles(muxed, f["duration"]) == count, "Subtitle count mismatch")
    report = sound.analyze(path)
    level, peak = float(report["input_i"]), float(report["input_tp"])
    info = {
        "file": path.name,
        "frames": len(pts),
        "duration": f["duration"],
        "captions": count,
        "LUFS": level,
        "dBTP": peak,
        "bytes": path.stat().st_size,
    }
    write(path.with_suffix(".check.json"), info)
    print(info)
    need(
        -17 <= level <= -13 and peak <= -1,
        "Check level and peak in encoded output. Adjust the target and remix.",
    )


LANG_NAMES = {"eng": "English", "rus": "Русский", "kaz": "Қазақша"}


def dub_source(item):
    """A dub is a project slug (its out/SLUG/mix.wav, from `studio.py mix SLUG`) or AUDIO=LANG."""
    if "=" in item:
        audio, lang = item.rsplit("=", 1)
        need(re.fullmatch("[a-z]{3}", lang), f"Give a three-letter language code after = in {item}")
        audio = Path(audio)
        need(audio.is_file(), f"Missing dub audio {audio}")
        return audio, lang, None
    need(re.fullmatch("[a-z0-9][a-z0-9-]*", item), f"{item} is not a project slug or AUDIO=LANG")
    g = json.loads(read(PROJECTS / item / "film.json"))
    audio = ROOT / "out" / item / "mix.wav"
    need(audio.is_file(), f"Run python3 studio.py mix {item} first.")
    subs = PROJECTS / item / "captions.srt"
    return audio, g.get("language", "eng"), subs if subs.exists() else None


def tracks(j, f, src, path, dubs):
    """One film file with the main language first and every dub as its own audio track.

    Players such as VLC or MPC let the viewer pick a track. YouTube plays only the
    first track of an uploaded file, so the main language always comes first."""
    need(path.is_file(), f"Build the main film first: python3 studio.py build {j}")
    need(dubs, "Name the dubs: python3 studio.py tracks MAIN --add DUB-SLUG AUDIO.wav=kaz ...")
    items = [dub_source(d) for d in dubs]
    langs = [f["language"]] + [lang for _, lang, _ in items]
    need(len(set(langs)) == len(langs), "Each language can appear only once: " + ", ".join(langs))
    for audio, lang, _ in items:
        seconds = float(probe(audio)["format"]["duration"])
        need(seconds <= f["duration"] + 0.035,
             f"The {lang} dub runs {seconds:.2f} s, longer than the film's {f['duration']:.2f} s. "
             "Fit the dub to the picture, or cut a separate film for that language.")
    out = path.with_name(j + "-all-languages.mp4")
    main_subs = src / "captions.srt"
    ff = ["-v", "error", "-i", path] + sum((["-i", a] for a, _, _ in items), [])
    extra_subs = [(s, lang) for _, lang, s in items if s]
    for s, _ in extra_subs:
        ff += ["-i", s]
    ff += ["-map", "0:v:0", "-map", "0:a:0"]
    for k in range(len(items)):
        ff += ["-map", f"{k + 1}:a:0"]
    sub_langs = []
    if main_subs.exists():
        ff += ["-map", "0:s:0?"]
        sub_langs.append(f["language"])
    for k, (_, lang) in enumerate(extra_subs):
        ff += ["-map", f"{len(items) + 1 + k}:s:0"]
        sub_langs.append(lang)
    ff += ["-c:v", "copy", "-c:a:0", "copy"]
    for k in range(1, len(langs)):
        ff += [f"-c:a:{k}", "aac", f"-b:a:{k}", "224k", f"-ar:a:{k}", "48000", f"-ac:a:{k}", "2",
               f"-filter:a:{k}", "apad"]
    for k, lang in enumerate(langs):
        ff += [f"-metadata:s:a:{k}", "language=" + lang,
               f"-metadata:s:a:{k}", "title=" + LANG_NAMES.get(lang, lang),
               f"-metadata:s:a:{k}", "handler_name=" + LANG_NAMES.get(lang, lang),
               f"-disposition:a:{k}", "default" if k == 0 else "0"]
    if sub_langs:
        ff += ["-c:s", "mov_text"]
        for k, lang in enumerate(sub_langs):
            ff += [f"-metadata:s:s:{k}", "language=" + lang, f"-disposition:s:{k}", "0"]
    ff += ["-map_metadata", "0", "-t", str(f["duration"]), "-movflags", "+faststart", out]
    sound.ff(ff)
    meta = probe(out)
    audio = [s for s in meta["streams"] if s["codec_type"] == "audio"]
    need([a.get("tags", {}).get("language") for a in audio] == langs, "Audio track languages mismatch")
    need(audio[0].get("disposition", {}).get("default") == 1, "The main language must be the default track")
    need(all(abs(float(a["duration"]) - f["duration"]) < 0.06 for a in audio), "A track's length differs from the film")
    run(["ffmpeg", "-v", "error", "-xerror", "-i", out, "-map", "0:v", "-map", "0:a", "-f", "null", "-"])
    print({"file": out.name, "audio": langs, "captions": sub_langs, "bytes": out.stat().st_size})
    print("YouTube plays only the first track (" + langs[0] + "). Keep this file for players and other sites.")


def encode(src, out, f, frames, path):
    total = frame_count(f)
    missing = next(
        (i for i in range(total) if not (frames / f"{i:06}.jpg").is_file()), None
    )
    need(
        missing is None, f"Frame {missing} missing for this edit. Run frames or build."
    )
    subs = src / "captions.srt"
    if subs.exists():
        subtitles(read(subs), f["duration"])
    editor.prepare_mix(f, src, out)
    ff = [
        "-v",
        "error",
        "-framerate",
        str(f["fps"]),
        "-i",
        frames / "%06d.jpg",
        "-i",
        out / "mix.wav",
    ]
    if subs.exists():
        ff += ["-i", subs]
    ff += ["-map", "0:v:0", "-map", "1:a:0"]
    if subs.exists():
        ff += [
            "-map",
            "2:s:0",
            "-c:s",
            "mov_text",
            "-disposition:s:0",
            "0",
            "-metadata:s:s:0",
            "language=" + f["language"],
        ]
    ow, oh = dimensions(f)
    ff += [
        "-vf",
        f"scale={ow}:{oh}:flags=lanczos:in_range=full:out_range=limited:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_range",
        "tv",
        "-c:v",
        "libx264",
        "-crf",
        "16",
        "-preset",
        "fast",
        "-profile:v",
        "high",
        "-g",
        str(f["fps"] * 2),
        "-c:a",
        "aac",
        "-b:a",
        "224k",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-metadata:s:a:0",
        "language=" + f["language"],
        "-metadata",
        "title=" + f["title"],
        "-metadata",
        "artist=" + f["channel"],
        "-movflags",
        "+faststart",
        "-t",
        str(f["duration"]),
        path,
    ]
    sound.ff(ff)
    verify(path, f, subs)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=ACTIONS)
    ap.add_argument("project", nargs="?")
    ap.add_argument(
        "--webgl", action="store_true", help="new only, enable the optional 3D renderer"
    )
    ap.add_argument(
        "--canvas",
        action="store_true",
        help="doctor only, check 2D rendering without requesting WebGL",
    )
    ap.add_argument("--vertical", action="store_true", help="new only")
    ap.add_argument(
        "--edges",
        action="store_true",
        help="include the first and last frames of every shot in audit",
    )
    ap.add_argument("--span", help="frames only, half-open START:STOP frame range")
    ap.add_argument(
        "--add",
        nargs="+",
        default=[],
        help="tracks only, dub project slugs or AUDIO=LANG files to add as audio tracks",
    )
    args = ap.parse_args()
    act = args.action
    j = args.project
    need(not args.webgl or act == "new", "--webgl applies to new")
    need(not args.canvas or act == "doctor", "--canvas applies to doctor")
    need(not args.add or act == "tracks", "--add applies to tracks")
    os.chdir(ROOT)
    if act == "doctor":
        import numpy, PIL

        print(
            "Python",
            sys.version.split()[0],
            "NumPy",
            numpy.__version__,
            "Pillow",
            PIL.__version__,
        )
        for cmd in ["ffmpeg", "ffprobe", "node"]:
            print(
                subprocess.check_output(
                    [cmd, "--version" if cmd == "node" else "-version"], text=True
                ).splitlines()[0]
            )
        need(
            "libx264"
            in subprocess.check_output(
                ["ffmpeg", "-hide_banner", "-encoders"], text=True
            ),
            "FFmpeg libx264 required",
        )
        run(
            ["node", "scripts/render.mjs", "--doctor"]
            + (["canvas"] if args.canvas else [])
        )
        return
    need(
        j and re.fullmatch("[a-z0-9][a-z0-9-]*", j),
        "Choose a lowercase project slug with letters, digits or hyphens",
    )
    src = PROJECTS / j
    out = ROOT / "out" / j
    if act == "new":
        shutil.copytree(ROOT / "templates/episode", src)
        (src / "assets").mkdir(exist_ok=True)
        f = json.loads(read(src / "film.json"))
        if args.webgl:
            f["canvasOnly"] = False
        if args.vertical:
            f["layout"] = "vertical"
        write(src / "film.json", f)
        print("Edit", src)

        print("Film comparison? Start with references/cinema.md and python3 scripts/cinema.py references/examples/cinema.json")
        return
    need(not args.vertical, "Set layout in film.json for existing projects")
    f = json.loads(read(src / "film.json"))
    out.mkdir(parents=True, exist_ok=True)
    if act == "speak":
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from pipeline import speech
        lex = speech.load_lexicon(src / "lexicon.json")
        for i, l in enumerate(speech.spoken_lines(read(src / "narration.txt"))):
            spoken, _, notes = speech.prepare(l, lex)
            print(f"{i + 1:02d} {spoken}", *[("\n    " + n) for n in notes])
        return
    if act == "voice":
        problem = dub_voice_problem(f, src)
        need(problem is None, problem)
        voice.generate(src / "narration.txt", src / "voice.mp3")
        if f.get("voice") != "voice.mp3":
            print("To use this take, set voice in film.json to voice.mp3")
        return
    if act == "measure":
        filename = f.get("voice")
        need(
            filename and Path(filename).name == filename,
            "Set voice in film.json to a local audio file.",
        )
        p = src / filename
        delay = f.get("delayMs", 0)
        print("Source seconds", probe(p)["format"]["duration"], "delay ms", delay)
        report = sound.ff(
            [
                "-i",
                p,
                "-af",
                f"adelay={delay}:all=1,silencedetect=noise=-35dB:d=0.18",
                "-ar",
                "48000",
                out / "guide.wav",
            ],
            stderr=subprocess.PIPE,
            text=True,
        )
        marks = [
            s.split("] ")[-1] for s in report.stderr.splitlines() if "silence_" in s
        ]
        (out / "pauses.txt").write_text("\n".join(marks) + "\n", encoding="utf-8")
        print(*marks, sep="\n")
        print("Word alignment input", out / "guide.wav")
        return
    validate(f)
    if act == "tracks":
        tracks(j, f, src, out / (j + ".mp4"), args.add)
        return
    if act in ("pace", "board", "draft", "audit", "build", "finish"):
        sub = src / "captions.srt"
        txt = read(sub) if sub.exists() else ""
        if txt:
            subtitles(txt, f["duration"])
        reviews = pace.report(f, txt)
        write(out / "pace.json", reviews)
        pace.summary(reviews)
        if act != "pace":
            notes = editor.board(f, src, out, reviews)
            if act == "board":
                for note in notes:
                    print("Review", note)
        if act in ("pace", "board"):
            return
        if act == "draft":
            editor.draft(f, src, out, j, run)
            return
    if act == "strip":
        shots = f["shots"]
        ids = []
        for j0, shot in enumerate(shots):
            a = shot["at"]
            b = shots[j0 + 1]["at"] if j0 + 1 < len(shots) else f["duration"]
            pick = shot.get("stillAt", (a + b) * 0.5)
            need(a <= pick < b, "stillAt must be an absolute second inside its shot.")
            tick = min(
                math.ceil(b * f["fps"] - 1e-7) - 1,
                max(math.ceil(a * f["fps"] - 1e-7), round(pick * f["fps"])),
            )
            ids.append(tick)
        folder = out / "strip"
        folder.mkdir(exist_ok=True)
        run(["node", "scripts/render.mjs", j, "audit", folder, json.dumps(ids)])
        sheet(f, folder, ids, folder)
        print("Compare the images side by side.", f.get("direction", ""))
        return
    if act == "listen":
        editor.listen(f, src, out)
        return
    if args.span:
        need(
            act == "frames" and re.fullmatch(r"[0-9]+:[0-9]+", args.span),
            "Use frames --span START:STOP",
        )
        first, last = map(int, args.span.split(":"))
        need(0 <= first < last <= frame_count(f), "Invalid frame range")
    path = out / (j + ".mp4")
    if act in ("build", "finish", "frames", "qa"):
        from pipeline import review
        review.contract(src)
    frames = out / "frames" / fingerprint(src, f)
    if act in ("audit", "frames", "build"):
        audit = act == "audit"
        ids = samples(f, args.edges)
        target = out / "review" if audit else frames
        run(
            [
                "node",
                "scripts/render.mjs",
                j,
                "audit" if audit else "frames",
                target,
                json.dumps(ids) if audit else (args.span or "[]"),
            ]
        )
        if audit:
            sheet(f, target, ids, out)
    if act == "mix":
        editor.prepare_mix(f, src, out)
    if act in ("finish", "build"):
        encode(src, out, f, frames, path)
        run_qa(path, f, src, out)
    if act == "check":
        from pipeline import review
        if review.enabled(src):
            review.verify(path,src)
        verify(path, f, src / "captions.srt")
    if act == "qa":
        if review.enabled(src):
            review.before_recheck(path, src)
        run_qa(path, f, src, out)


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        RuntimeError,
        KeyError,
        OSError,
        subprocess.CalledProcessError,
    ) as exc:
        raise SystemExit(
            "Stopped. "
            + voice.sanitized(str(exc))
        )
