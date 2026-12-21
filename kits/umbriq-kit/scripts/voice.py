"""Narration through the channel's Fish Audio S3 Pro web app (the creator's own free route), or a recording you drop in.

    python3 scripts/voice.py --script narration.txt --out voice.mp3     one take for a long film
    python3 scripts/voice.py --check                                     can the web app be reached?
    python3 scripts/voice.py --design "older woman, low and dry" --project projects/voyage   a new voice from a description

The text is normalised first (years, numbers, abbreviations and the word list, see pipeline/speech.py), then each
line is posted to the web app's own endpoint (<web_app_url>/speak, JSON: text, instructions, voice, refAudioData,
refText), which answers with an MP3. Plain Python, no browser needed. The narrator settings come from voice/speaker.json (see SPEAKER_DEFAULT). Lines are joined with short pauses
into one MP3. To use a recording instead, put it in the project as voice.mp3 and skip this step.
"""

import argparse, base64, json, math, os, re, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB_APP = os.environ.get("UMBRIQ_VOICE_URL", "").rstrip("/")
# Project settings inherit the local app address without inheriting a private voice.
_local = ROOT / "voice" / "speaker.json"
if not WEB_APP and _local.is_file():
    WEB_APP = json.loads(_local.read_text(encoding="utf-8")).get("web_app_url", "").rstrip("/")
SPEAKER_DEFAULT = {
    "web_app_url": WEB_APP,
    "style": "Draw one listener into a secret. Let the first thought hang, gather speed as choices narrow, then drop into a quieter register on the cost. Stress one surprising word and carry the next thought across the cut. Allow warmth and real delight when hope appears. Keep the speaker intimate and the accent consistent. Stay expressive, never flat. Avoid trailer shouting and repeated sentence endings.",
    "voice_id": "",
    "reference_clip": "",
    "reference_text": "",
    "allow_reference_upload": True,
}


def sanitized(msg, secret=""):
    """Error text safe to print: no secret, no bearer token, one line."""
    if secret:
        msg = msg.replace(secret, "[redacted]")
    msg = re.sub(r'(?i)bearer\s+[^\s",}]+|sk-[a-zA-Z0-9_-]{12,}', "[redacted]", msg)
    return " ".join(msg.split())[:750]


def find_speaker(project_dir=None):
    """voice/speaker.json next to the project, then the kit's voice/speaker.json. Returns (path or None, settings)."""
    cands = []
    if project_dir:
        p = Path(project_dir)
        cands += [p / "voice" / "speaker.json", p / "speaker.json"]
    cands += [ROOT / "voice" / "speaker.json"]
    for c in cands:
        if c.exists():
            s = dict(SPEAKER_DEFAULT)
            s.update(json.loads(c.read_text(encoding="utf-8")))
            if s.get("reference_clip") and not Path(s["reference_clip"]).is_absolute():
                s["reference_clip"] = str((c.parent / s["reference_clip"]).resolve())
            return c, s
    return None, dict(SPEAKER_DEFAULT)


HEADERS = {"Content-Type": "application/json", "Accept": "audio/mpeg", "User-Agent": "umbriq-kit/4.0"}


def _post(url, payload, timeout=180):
    if url == "/speak":
        raise ValueError("Set UMBRIQ_VOICE_URL or web_app_url in your local speaker.json.")
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=HEADERS, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.headers.get("content-type", ""), r.read()


def is_mp3(data):
    return len(data) >= 2000 and (data[:3] == b"ID3" or (data[0] == 0xFF and (data[1] & 0xE0) == 0xE0))


def ready(project_dir=None):
    """Problems that stop the web-app voice (empty list when it answers)."""
    _, sp = find_speaker(project_dir)
    if not sp.get("web_app_url"):
        return ["Set UMBRIQ_VOICE_URL or configure web_app_url in local speaker.json"]
    try:
        req = urllib.request.Request(sp["web_app_url"], headers={"User-Agent": HEADERS["User-Agent"]})
        with urllib.request.urlopen(req, timeout=20) as r:
            return [] if r.status == 200 else [f"web app answered HTTP {r.status}"]
    except Exception as e:  # network blocked, DNS, proxy
        return ["web app not reachable: " + sanitized(str(e))]


def reference_payload(sp):
    """refAudioData (data URL) and refText for a reference clip, or (None, "")."""
    clip = sp.get("reference_clip")
    if not clip or not sp.get("allow_reference_upload", True):
        return None, ""
    p = Path(clip)
    if not p.exists():
        raise RuntimeError(f"reference clip not found: {p}")
    if p.stat().st_size > 8 * 1024 * 1024:
        raise RuntimeError("reference clip is over 8 MB; use a 10-30 s MP3")
    mime = "audio/wav" if p.suffix.lower() == ".wav" else "audio/mpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii"), sp.get("reference_text", "")


DELIVERY = {

    "confide": "Come close, as if trusting one person. Let the last phrase hang.",
    "surge": "Build momentum through the clauses in one breath. Strike the last verb, then stop.",
    "turn": "Begin in agreement. Catch briefly at the pivot and drop the pitch as the meaning reverses.",
    "reckoning": "Narrow the pitch and slow down. Give one concrete consequence the weight of the sentence.",
    "release": "Let the breath out. Recover a little warmth and leave the final image open.",
    "hope": "Lift the pitch slightly and let the words move forward with a hint of a smile.",
    "relief": "Release the tension, soften the attack and let the final words breathe.",
    "loss": "Settle lower, soften and slow the last phrase. Keep the grief contained.",
    "danger": "A deeper, focused register. Shorten the lead-in and give the consequence weight.",
    "wonder": "Open the vowels with a gentle upward arc, then linger on the new image.",
    "dry": "Keep the setup conversational. Delay the last word a fraction and land it level.",
    "doubt": "Hesitate at the turn, ease the volume and leave the question lightly suspended.",
    "resolve": "Steady the rhythm, deepen the resonance and land the decisive verb firmly.",
    "tender": "Close, warm and unhurried, with clear consonants.",
    "urgency": "Quicken the links between thoughts. Keep key words clear and the volume controlled."
}


def performance(style, note):
    key, _, detail = note.partition(",")
    direction = DELIVERY.get(key.strip().lower())
    if direction:
        note = direction + " " + detail.strip()
    return (style + " Keep the same speaker and accent. Follow the emotional turn naturally." +
            (" For this passage: " + note.strip() if note else ""))


def synth_lines(lines, out_dir, project_dir=None, tries=3, pause=1.0, notes=None):
    """Spoken (already normalised) lines -> out_dir/01.mp3, 02.mp3 ... via the web app. Existing files are kept,
    so a rebuild only asks for lines that changed. Every request is logged (without the clip) to requests.json."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sp_path, sp = find_speaker(project_dir)
    url = sp["web_app_url"].rstrip("/") + "/speak"
    ref, ref_text = reference_payload(sp)
    log_path = out_dir / "requests.json"
    log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else []
    files = []
    for i, text in enumerate(lines):
        f = out_dir / f"{i + 1:02d}.mp3"
        files.append(f)
        if f.exists() and is_mp3(f.read_bytes()):
            continue
        note = notes[i] if notes else ""
        style = performance(sp.get("style", ""), note)
        payload = {"text": text, "instructions": style, "voice": sp.get("voice_id", ""),
                   "refAudioData": ref, "refText": ref_text}
        err = None
        for k in range(tries):
            t0 = time.time()
            try:
                status, ctype, data = _post(url, payload)
                log.append({"line": i + 1, "status": status, "type": ctype, "bytes": len(data), "s": round(time.time() - t0, 2)})
                if not is_mp3(data):
                    raise RuntimeError(f"line {i + 1}: answer is not MP3 ({ctype}, {len(data)} bytes)")
                tmp = f.with_suffix(".part")
                tmp.write_bytes(data)
                tmp.replace(f)
                err = None
                break
            except ValueError:
                raise
            except urllib.error.HTTPError as e:
                body = e.read()[:300].decode("utf-8", "replace")
                err = f"line {i + 1}: HTTP {e.code} {body}"
                log.append({"line": i + 1, "status": e.code, "error": sanitized(body), "s": round(time.time() - t0, 2)})
                if e.code in (400, 401, 403, 413):
                    break
            except Exception as e:
                err = f"line {i + 1}: {e}"
                log.append({"line": i + 1, "error": sanitized(str(e))})
            time.sleep(10 * (k + 1))
        if err:
            log_path.write_text(json.dumps(log, indent=1), encoding="utf-8")
            raise RuntimeError(sanitized(err) + ". Try again later, or use a recording (NK_VOICE_ENGINE=file).")
        time.sleep(pause)
    log_path.write_text(json.dumps(log, indent=1), encoding="utf-8")
    return files, sp_path


def script_plan(text, gap=0.45):
    """narration.txt -> [(note, line, pause after)]. Pauses vary with the script's shape:
    a plain line break gives `gap`, a line ending in a question or colon a little more,
    a blank line (a new section) 1.1 s, and a line '[pause 1.6]' sets the pause exactly."""
    sys.path.insert(0, str(ROOT))
    from pipeline import speech
    plan = []
    for line in text.splitlines():
        m = speech.PAUSE.match(line) if line.strip() else None
        if not line.strip() or m:
            if plan:
                n, t, g = plan[-1]
                plan[-1] = (n, t, max(g, min(4.0, float(m.group(1))) if m else 1.1))
            continue
        note, t = speech.split_note(line)
        if t:
            beat = note.partition(",")[0].lower().strip()
            scale = {"confide": 1.2, "surge": .38, "turn": 1.35, "reckoning": 1.6, "release": 1.1}
            pause = gap * scale[beat] if beat in scale else gap + (0.25 if t.rstrip().endswith(("?", ":", "…")) else 0)
            plan.append((note, t, pause))
    return plan


def script_warnings(lines):
    """Things in the text itself that make a long narration tiring to listen to."""
    out = []
    for i, l in enumerate(lines, 1):
        w = len(l.split())
        if w > 70:
            out.append(f"line {i} has {w} words in one breath of delivery. Split it into two or three lines.")
    sents = [len(x.split()) for l in lines for x in re.split(r"(?<=[.!?…])\s+", l) if x.strip()]
    for k in range(0, max(0, len(sents) - 7)):
        run = sents[k:k + 8]
        mean = sum(run) / 8
        sd = (sum((x - mean) ** 2 for x in run) / 8) ** .5
        if mean >= 9 and sd < .22 * mean:
            out.append(f"sentences {k + 1}-{k + 8} are all about {mean:.0f} words long. Mix in a short one, "
                       "or a longer one that builds, so the rhythm doesn't drone.")
            break
    return out


def generate(src, dest, check=False, gap=0.45):
    """narration.txt (one line per paragraph) -> one validated MP3 take."""
    if check:
        problems = ready(Path(src).parent)
        print("Web-app voice:", "ready" if not problems else "; ".join(problems))
        print("Speaker settings:", find_speaker(Path(src).parent)[0] or "defaults (no voice/speaker.json)")
        return
    src, dest = Path(src), Path(dest)
    if dest.exists():
        raise ValueError("Output already exists. Choose another take filename or preserve the old one first.")
    sys.path.insert(0, str(ROOT))
    from pipeline import speech
    lex = speech.load_lexicon(src.parent / "lexicon.json")
    plan = script_plan(src.read_text(encoding="utf-8"), gap)
    raw = [t for _n, t, _g in plan]
    if not raw or any("REPLACE_ME" in l for l in raw):
        raise ValueError("Check the narration script before sending it.")
    for warning in script_warnings(raw):
        print("LISTEN ·", warning)
    spoken = [speech.prepare(l, lex)[0] for l in raw]
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        files, _ = synth_lines(spoken, Path(tmp) / "lines", src.parent, notes=[n for n, _t, _g in plan])
        lst = Path(tmp) / "concat.txt"
        body = ""
        for k, (f, (_n, _t, g)) in enumerate(zip(files, plan)):
            sil = Path(tmp) / f"gap{k}.mp3"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{g:.2f}",
                            "-c:a", "libmp3lame", "-q:a", "2", str(sil)], check=True)
            body += f"file '{f.as_posix()}'\nfile '{sil.as_posix()}'\n"
        lst.write_text(body)
        take = Path(tmp) / "take.mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-ac", "1", "-ar", "44100",
                        "-c:a", "libmp3lame", "-q:a", "2", str(take)], check=True)
        info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                                   "format=duration:stream=codec_name", "-of", "json", str(take)]))
        sec = float(info["format"]["duration"])
        if not math.isfinite(sec) or sec <= 0 or info["streams"][0]["codec_name"] != "mp3":
            raise ValueError("Invalid MP3.")
        with dest.open("xb") as fp:
            fp.write(take.read_bytes())
    print("Validated", dest, round(sec, 3), "s. Review the take, then retime the episode.")


SAMPLE_TEXT = ("Every map begins as a guess. Someone walks the coast, counts the steps, and writes down what they see. "
               "Years later, a stranger trusts that line enough to sail by it. That is the quiet deal behind most "
               "of what we know: one careful person, and many others who never meet them, but rely on their work.")


def design_voice(description, project_dir, sample_text=SAMPLE_TEXT, force=False, keep_style=True):
    """Make a new narrator from a written description and lock it in for one project.

    The web app gets only the description (no voice id, no reference clip), reads a 20 to 30 s sample, and the sample
    is saved as <project>/voice/designed-voice.mp3 with its transcript in <project>/voice/speaker.json. Every later
    line of that project is then cloned from the sample, so the voice no longer drifts from line to line. The kit's
    own voice/speaker.json (the channel narrator) is untouched and stays the default for every other project."""
    project_dir = Path(project_dir)
    vdir = project_dir / "voice"
    sp_file, clip = vdir / "speaker.json", vdir / "designed-voice.mp3"
    if not force and (sp_file.exists() or clip.exists()):
        raise ValueError(f"{sp_file} already exists. Use --force to replace this project's voice.")
    description = " ".join(str(description).split())
    if len(description) < 8:
        raise ValueError("Describe the voice in a few words, e.g. 'older woman, low and dry, slow, British accent'.")
    _, base = find_speaker(None)
    url = base["web_app_url"].rstrip("/") + "/speak"
    status, ctype, data = _post(url, {"text": sample_text, "instructions": description, "voice": "",
                                      "refAudioData": None, "refText": ""})
    if not is_mp3(data):
        raise RuntimeError(f"the web app returned no MP3 ({status}, {ctype}, {len(data)} bytes)")
    vdir.mkdir(parents=True, exist_ok=True)
    tmp = clip.with_suffix(".part")
    tmp.write_bytes(data)
    sec = float(json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                                    "-of", "json", str(tmp)]))["format"]["duration"])
    if not 8 <= sec <= 40:
        tmp.unlink()
        raise RuntimeError(f"the sample is {sec:.1f} s; a reference clip needs about 10 to 30 s. Try a longer --sample-text.")
    tmp.replace(clip)
    settings = {
        "about": "This project's own narrator, made from a description by `shorts.py voice-design`. Delete this "
                 "voice/ folder to go back to the channel narrator.",
        "web_app_url": base["web_app_url"],
        "description": description,
        "style": description if keep_style else base["style"],
        "voice_id": "",
        "reference_clip": clip.name,
        "reference_text": sample_text,
        "allow_reference_upload": True,
    }
    sp_file.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return clip, sp_file, sec


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--script", type=Path, default=Path("narration.txt"))
    ap.add_argument("--out", type=Path, default=Path("voice.mp3"))
    ap.add_argument("--design", metavar="DESCRIPTION", help="make a new voice for --project from a description")
    ap.add_argument("--project", type=Path, help="project folder for --design")
    ap.add_argument("--force", action="store_true", help="replace the project's existing voice with --design")
    a = ap.parse_args()
    try:
        if a.design:
            if not a.project:
                raise ValueError("--design needs --project <folder>")
            clip, sp, sec = design_voice(a.design, a.project, force=a.force)
            print(f"New voice: {clip} ({sec:.1f} s), settings {sp}. Listen to the sample before building.")
        else:
            generate(a.script, a.out, a.check)
    except Exception as e:
        raise SystemExit(sanitized(str(e)))
