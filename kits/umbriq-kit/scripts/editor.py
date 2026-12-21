"""Editorial aids. They describe declared timings and sound events, never audience retention."""

from pathlib import Path
from collections import defaultdict
import csv, io, json, math, re, subprocess
from . import sound


def check_audio(f):
    score = f.get("score", {})
    if not all(
        isinstance(score.get(key, 1), (int, float)) and 0 <= score.get(key, 1) <= 10
        for key in ["music", "effects", "voice"]
    ):
        raise ValueError("Keep music, effects and voice gains between zero and ten.")
    if not 0 <= score.get("duckDb", 4) <= 18 or not isinstance(
        score.get("accents", False), bool
    ):
        raise ValueError("duckDb must be 0–18. Use a boolean for accents.")
    if f.get("masterMix") and score.get("bed"):
        raise ValueError("A finished master already includes the score. Select one mix path.")
    if f.get("masterMix") and not re.fullmatch(
        r"[\w-]+\.(?:m4a|flac|wav)", f["masterMix"]
    ):
        raise ValueError("Use a project-local WAV, FLAC or M4A for masterMix.")


def cue_notes(f):
    """Only assess declared, active events. A custom master requires listening."""
    if f.get("masterMix"):
        return [
            "External master. Check its own tracks for repeated hits and speech masking."
        ]
    issues = []
    score = f.get("score", {})
    groups = defaultdict(list)
    hard = []
    for c in sorted(f.get("cues", []), key=lambda a: a["t"]):
        key = c["type"]
        if not sound.enabled(c, score):
            continue
        if key in sound.ACCENTS | {"boom", "paper"}:
            groups[key].append(c["t"])
            hard.append(c["t"])
    for name, times in groups.items():
        if len(times) >= 3:
            issues.append(
                f"Repeated {name} at "
                + ", ".join(f"{t:g}s" for t in times[:10])
                + ". Try keeping only the one the viewer needs."
            )
    if any(b - a < 2.5 for a, b in zip(hard, hard[2:])):
        issues.append(
            "Three sharp cues in 2.5 seconds. Try the scene with only its atmosphere."
        )
    return issues


def board(f, src, out, rows):
    from pipeline import soundplan
    notes = cue_notes(f)
    timed, quiet = ([], []) if f.get("masterMix") else soundplan.read(src, round(f["duration"]*sound.SR))
    if not (f.get("voice") or f.get("masterMix")):
        notes.append(
            "No recorded narration. Treat timings as provisional for a spoken edit."
        )
    cols = [
        "From",
        "Until",
        "Seconds",
        "Shot",
        "Story job",
        "Look here",
        "Speech / subtitle reference",
        "Fully readable after",
        "Cues",
    ]
    table = []
    reveal = [r for r in rows if r["kind"] not in ["subtitle", "short shot"]]
    for j, s in enumerate(f["shots"]):
        a = s["at"]
        b = f["shots"][j + 1]["at"] if j + 1 < len(f["shots"]) else f["duration"]
        speech = " ".join(
            r["text"] for r in rows if r["kind"] == "subtitle" and a <= r["at"] < b
        )
        windows = [r for r in reveal if a <= r["at"] < b]
        active = [
            u["type"]
            for u in f.get("cues", [])
            if a <= u["t"] < b and sound.enabled(u, f.get("score", {}))
        ]
        active.extend(f"{bus} {path.name}" for start, end, bus, path, *_ in timed
                      if start < b*sound.SR and end > a*sound.SR)
        active.extend(f"quiet {start/sound.SR:g}–{end/sound.SR:g}s" for start,end in quiet
                      if start < b*sound.SR and end > a*sound.SR)
        table.append(
            [
                a,
                b,
                round(b - a, 3),
                s["kind"],
                s.get("beat", ""),
                s.get("look", ""),
                s.get("line", speech),
                " / ".join(
                    f"{x['at']:g}s ({x['available']:g}s) {x['text']}" for x in windows
                ),
                "external mix" if f.get("masterMix") else ", ".join(active),
            ]
        )
        if not windows and (s.get("title") or s.get("label")):
            notes.append(f"{a:g}s • Check the unmarked reading time for {s['kind']}.")
    notes.extend(
        f"{r['at']:g}s • Allow {r['suggested']}s for {r['text']} ({r['available']}s now)."
        for r in rows
        if r["review"]
    )

    with (out / "board.csv").open("w", newline="", encoding="utf-8-sig") as fp:
        wr = csv.writer(fp)
        wr.writerow(cols)
        for r in table:
            wr.writerow(
                [
                    (
                        "'" + v
                        if isinstance(v, str)
                        and v.lstrip().startswith(("=", "+", "-", "@"))
                        else v
                    )
                    for v in r
                ]
            )

    def esc(x):
        return str(x).replace("\n", " ").replace("|", "\\|")

    report = [
        "# " + f["title"],
        "",
        f"{f['duration']} seconds · {f['fps']} fps · {f['layout']} · {f['language']}",
        "",
        "## Playback notes",
        "",
    ]
    if f.get("direction"):
        report[2:2] = [f["direction"], ""]
    report += ["- " + esc(n) for n in notes] or [
        "No automatic notes. Listen to the cut and inspect it at phone size."
    ]
    report += [
        "",
        "## Cut",
        "",
        "| " + " | ".join(cols) + " |",
        "|" + "---|" * len(cols),
    ]
    report += ["| " + " | ".join(map(esc, r)) + " |" for r in table]
    (out / "board.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("Edit sheet", out / "board.md", "and board.csv")
    return notes


def prepare_mix(f, src, out):
    check_audio(f)
    if not f.get("masterMix"):
        sound.mix(f, src, out)
        return
    if (src / "sound-plan.json").exists():
        print("LISTEN · masterMix supplies all audio. The timed sound plan is inactive.")
    path = src / f["masterMix"]
    if not path.is_file() or path.resolve().parent != src.resolve():
        raise ValueError("Missing project-local masterMix.")
    meta = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "a:0",
                "-show_streams",
                "-of",
                "json",
                path,
            ]
        )
    )
    a = meta["streams"][0] if meta["streams"] else {}
    if a.get("channels") != 2 or a.get("sample_rate") != "48000":
        raise ValueError("Supply a stereo 48 kHz master mix.")
    if abs(float(a.get("duration", 0)) - f["duration"]) > 0.005:
        raise ValueError("Check final mix duration.")
    count = round(sound.SR * f["duration"])
    sound.ff(
        [
            "-v",
            "error",
            "-i",
            path,
            "-map",
            "0:a:0",
            "-af",
            f"apad=whole_len={count},atrim=end_sample={count}",
            "-c:a",
            "pcm_s24le",
            out / "mix.wav",
        ]
    )
    print("External soundtrack", path.name, "includes all speech and effects.")


def listen(f, src, out):
    prepare_mix(f, src, out)
    # Audition aid only. The band limit is a stress test, not a device model.
    sound.ff(
        [
            "-v",
            "error",
            "-i",
            out / "mix.wav",
            "-af",
            "pan=mono|c0=0.5*c0+0.5*c1,highpass=f=230,lowpass=f=5500",
            "-ar",
            "24000",
            "-c:a",
            "pcm_s16le",
            out / "phone.wav",
        ]
    )
    stats = sound.analyze(out / "mix.wav")
    from pipeline import soundplan
    notes = cue_notes(f)
    timed, quiet = ([], []) if f.get("masterMix") else soundplan.read(src, round(f["duration"]*sound.SR))
    print("Integrated", stats["input_i"], "LUFS. Peak", stats["input_tp"], "dBTP.")
    print("Compare mix.wav and phone.wav, including every pause and the last sentence.")
    for n in notes:
        print("Listen:", n)
    (out / "listening.json").write_text(
        json.dumps(dict(stats=stats, notes=notes), indent=2)
    )


def draft(f, src, out, slug, render):
    """Fast sparse picture pass with the full, unaltered audio clock."""
    from PIL import Image, ImageDraw

    folder = out / "draft"
    folder.mkdir(exist_ok=True)
    rate = 2
    count = math.ceil(rate * f["duration"])
    ids = [
        min(round(f["duration"] * f["fps"]) - 1, round(i * f["fps"] / rate))
        for i in range(count)
    ]
    render(
        [
            "node",
            "scripts/render.mjs",
            slug,
            "audit",
            folder,
            json.dumps(ids, separators=(",", ":")),
        ]
    )
    for i, idx in enumerate(ids):
        with Image.open(folder / f"{idx:06d}.jpg") as im:
            im.thumbnail((960, 960), Image.Resampling.LANCZOS)
            pen = ImageDraw.Draw(im)
            pen.rectangle((0, 0, 152, 24), fill="#0c1822")
            pen.text((8, 5), f"ROUGH   {i/rate:06.1f}s    2 fps", fill="white")
            im.save(folder / f"d{i:06d}.jpg", quality=90)
    prepare_mix(f, src, out)
    args = [
        "-v",
        "error",
        "-framerate",
        str(rate),
        "-i",
        folder / "d%06d.jpg",
        "-i",
        out / "mix.wav",
    ]
    subs = src / "captions.srt"
    if subs.exists():
        args += [
            "-i",
            subs,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map",
            "2:s:0",
            "-c:s",
            "mov_text",
            "-metadata:s:s:0",
            "language=" + f["language"],
        ]
    args += [
        "-t",
        str(f["duration"]),
        "-vf",
        "fps=" + str(f["fps"]) + ",format=yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "21",
        "-c:a",
        "aac",
        "-b:a",
        "144k",
        "-movflags",
        "+faststart",
        out / "rough.mp4",
    ]
    sound.ff(args)
    print(
        "Rough timing pass",
        out / "rough.mp4",
        "• evaluate shot lengths and voice. Use full-rate frames for motion.",
    )
