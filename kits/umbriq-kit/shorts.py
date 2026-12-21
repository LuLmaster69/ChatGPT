#!/usr/bin/env python3
"""The nk Python film tool: one command for the Python drawing engine (nk + pipeline/).

Vertical by default; NK_PORTRAIT=0 makes a 16:9 film. Whether a video is made here or in the Three.js studio
(studio.py) is decided per video, from what it needs to show (see SKILL.md, "Choose the engine").

    python3 shorts.py doctor                         what is installed and whether the Fish Audio web app answers
    python3 shorts.py styles                         the visual approaches with templates (including four history styles)
    python3 shorts.py new <slug> --style <style>     start a Short from a template in templates/shorts/<style>
    python3 shorts.py speak  <slug>                  print exactly what the voice will be given (years spelled out, word list applied)
    python3 shorts.py script <slug>                  write voice/script.txt for a human or the PC narrator to read
    python3 shorts.py voice  <slug>                  make the narration (then listen to out/voice.wav)
    python3 shorts.py sheet  <slug>                  contact sheet of key frames (fast look before a full render)
    python3 shorts.py build  <slug> [--force]        full film: voice, frames, mix, captions, QA, export
    python3 shorts.py qa     <slug>                  re-run QA on the last build
    python3 shorts.py lexicon [word ...]             list word list entries and make a listening file of them with the channel voice
    python3 shorts.py add-word <word> <say> [ipa]    add or change a word list entry (ipa is a reference for listening)
    python3 shorts.py voice-design <slug> "<description>"   a new narrator for one Short, made from a description (see Voice)

A Short lives in shorts/<slug>/ (film.py, lexicon.json for its own words, captions.srt, out/, export/).
Environment: NK_VOICE_ENGINE=fish-web|file, NK_VOICE_DIR (recorded takes, see references/shorts.md),
NK_PORTRAIT=0 (16:9), NK_W (output width, default 1080; 480 for quick drafts).
"""
import json, os, shutil, subprocess, sys, time

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

STYLES = {
    "cutout": "stage characters and props in a painted setting, with a pinned arm and signal flag",
    "artwork": "animate one gesture inside a historical print or painting while retaining the original texture",
    "living-still": "rock two masked figures independently on a clean plate and assemble a location graphic",
    "cutaway": "open one real object and show how it works, to scale, from the whole thing down to a single valve",
    "evidence": "show a source scan or screenshot, find the passage and hold the actual words for reading",
    "diegetic": "the container is a real device or artifact: radar, thermal camera, receipt printer, telemetry HUD, stamp",
    "simulation": "live procedural simulation: the rules run on screen and every number is read from the run",
    "participation": "the viewer experiences the effect in the first 3 seconds: illusions, audible tests",
    "tactile": "a physical material with real shadows on twos: paper, clay, thread, origami, ink",
    "print": "era-matched print craft: engraving, woodcut, topo atlas, manuscript, chronophotography",
    "explainer": "map and numbers: routes and fronts on a real coastline, zoom boxes, then-vs-now bars, timeline",
    "three-d": "software 3D when depth or a change of viewpoint is the point: an orbit from above and from the ground",
}


def film_dir(slug):
    for base in ("shorts", os.path.join("templates", "shorts")):
        d = os.path.join(ROOT, base, slug)
        if os.path.isfile(os.path.join(d, "film.py")):
            return d
    raise SystemExit(f"no film at shorts/{slug}/film.py (try: python3 shorts.py new {slug} --style participation)")


def run_film(slug, args):
    d = film_dir(slug)
    t0 = time.time()
    r = subprocess.call([sys.executable, "film.py"] + args, cwd=d)
    print(f"[{slug}] {args[0]} finished in {time.time() - t0:.1f} s", flush=True)
    return r


def doctor():
    ok = True
    print("python", sys.version.split()[0])
    print("ffmpeg", "found" if shutil.which("ffmpeg") else "MISSING (needed for every render)")
    for mod, why in (("numpy", "frames"), ("PIL", "frames"), ("soundfile", "audio"),
                     ("spellchecker", "on-screen proofread"), ("cv2", "picture checks (optional)")):
        try:
            __import__(mod)
            print(f"  {mod:16s} ok ({why})")
        except ImportError:
            print(f"  {mod:16s} not installed ({why})")
            ok = ok and mod in ("cv2", "spellchecker")
    ch = json.load(open(os.path.join(ROOT, "pipeline", "channel.json"), encoding="utf-8"))
    print("channel engine", ch.get("engine", "fish-web"), "| format", ch.get("format"))
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import voice as webvoice
    bad = webvoice.ready()
    print("  fish-web voice   " + ("app reachable" if not bad else "not ready: " + "; ".join(bad)))
    sp_path, sp = webvoice.find_speaker(None)
    print(f"  speaker settings {sp_path} (voice id {'set' if sp.get('voice_id') else 'none'}, "
          f"reference clip {'set' if sp.get('reference_clip') else 'none'})")
    return 0 if ok else 1


def new(slug, style):
    if style not in STYLES:
        raise SystemExit("style must be one of: " + ", ".join(STYLES))
    dst = os.path.join(ROOT, "shorts", slug)
    if os.path.exists(dst):
        raise SystemExit(f"shorts/{slug} already exists")
    src = os.path.join(ROOT, "templates", "shorts", style)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("out", "export", "__pycache__", "captions.srt", "voice", "sources.csv"))
    p = os.path.join(dst, "film.py")
    s = open(p, encoding="utf-8").read().replace(f'"template-{style}"', f'"{slug}"', 1)
    open(p, "w", encoding="utf-8").write(s)

    print("Film comparison? Start with references/cinema.md and python3 scripts/cinema.py references/examples/cinema.json")
    if style == "cutaway":
        print(f"made shorts/{slug}/film.py from cutaway. Fill in shorts/{slug}/dossier.md first, then edit the numbers, motion(), "
              "the artwork, the camera stops and LINES. Guide: references/cutaway.md")
        print(f"  python3 scripts/review.py preflight {slug} --project --portrait")
        print(f"  python3 scripts/history_reel.py {slug}.mp4 --project {slug} --portrait --size 480")
    elif style in ("cutout", "artwork", "living-still", "evidence"):
        print(f"made shorts/{slug}/film.py from {style}. Edit LINES, draw() and any overlay().")
        print(f"  python3 scripts/review.py preflight {slug} --project --portrait")
        if style == "cutout":
            print("Known failed assembly from 4.1. Replace the art and update the anatomical record before production.")
        print(f"  python3 scripts/history_reel.py {slug}.mp4 --project {slug} --portrait --size 480")
    else:
        print(f"made shorts/{slug}/film.py from the {style} template. Edit LINES and frame(), then:")
    print(f"  python3 shorts.py speak {slug}    python3 shorts.py sheet {slug}    python3 shorts.py build {slug}")


def lexicon(words):
    """List the word list entries and make one listening file: "The word is X." for each, in the channel voice.
    There is no automatic check; listen to it, or send it to Gemini Neon High with the team job narration-check."""
    from pipeline import speech, tts
    lex = speech.load_lexicon()
    low = {k.lower(): k for k in lex}
    keys = [low.get(w.lower(), w) for w in words] or sorted(lex)
    missing = [k for k in keys if k not in lex]
    if missing:
        raise SystemExit("not in the word list: " + ", ".join(missing))
    for k in keys:
        print(f"{k:22s} say: {lex[k]['say']}" + (f"   ipa: {lex[k]['ipa']}" if lex[k].get("ipa") else ""))
    out = os.path.join(ROOT, "out", "lexicon")
    os.makedirs(out, exist_ok=True)
    lines = [f"The word is {k}." for k in keys]
    engine = os.environ.get("NK_VOICE_ENGINE") or tts.CHANNEL.get("engine", "fish-web")
    if engine != "fish-web":
        print("Listening file skipped: it needs the channel voice (NK_VOICE_ENGINE=fish-web).")
        return 0
    wav = os.path.join(out, "lexicon.wav")
    T, dur, _ = tts.narrate(lines, wav, lexicon=lex, lead=0.2, tail=0.3, gap=0.6)
    for k, (a, b) in zip(keys, T):
        print(f"  {a:7.2f}-{b:7.2f} s  {k}")
    print(f"{len(keys)} words in {wav} ({dur:.1f} s). Listen to each one; timings are in lexicon.timings.json.")
    return 0


def add_word(word, say, ipa=None):
    p = os.path.join(ROOT, "pipeline", "lexicon.json")
    data = json.load(open(p, encoding="utf-8"))
    e = data["words"].get(word, {})
    e["say"] = say
    if ipa:
        e["ipa"] = ipa
    e.setdefault("src", "added with shorts.py add-word " + time.strftime("%Y-%m-%d"))
    data["words"][word] = e
    json.dump(data, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{word}: {e}")


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "doctor":
        return doctor()
    if cmd == "styles":
        for k, v in STYLES.items():
            print(f"{k:14s} {v}\n{'':14s} templates/shorts/{k}/film.py")
        return 0
    if cmd == "new":
        if len(rest) < 3 or rest[1] != "--style":
            raise SystemExit("usage: python3 shorts.py new <slug> --style <style>")
        return new(rest[0], rest[2])
    if cmd in ("speak", "script", "voice", "sheet", "qa"):
        return run_film(rest[0], [cmd] + rest[1:])
    if cmd == "build":
        return run_film(rest[0], ["film"] + rest[1:])
    if cmd == "voice-design":
        if len(rest) < 2:
            raise SystemExit('usage: python3 shorts.py voice-design <slug> "<description>" [--force]')
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import voice as webvoice
        try:
            clip, sp, sec = webvoice.design_voice(rest[1], film_dir(rest[0]), force="--force" in rest[2:])
        except (ValueError, RuntimeError, OSError) as exc:
            raise SystemExit(webvoice.sanitized(str(exc)))
        print(f"new voice for {rest[0]}: {clip} ({sec:.1f} s)\nsettings: {sp}\n"
              "Listen to the sample, then build. Delete that voice/ folder to go back to the channel narrator.")
        return 0
    if cmd == "lexicon":
        return lexicon(rest)
    if cmd == "add-word":
        return add_word(*rest[:3])
    raise SystemExit(f"unknown command {cmd!r}\n" + __doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) or 0)
