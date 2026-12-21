"""Build steps shared by every film:  python film.py [speak|script|voice|sheet|film|qa] [--force]

A film module defines:
  SLUG, TITLE, LINES (list of str or (str, gap_after)), setup(T, dur), frame(t, k), score(sc, T, dur)
optional:
  LEAD, GAP, TAIL        seconds before the first line (0.3: speak within the first second), between, after
  DURATION               for films with no narration
  SHEET                  times for the contact sheet
  UI_SOUNDS              True lets up to 6 decorative clicks through (default: muted)
  QA_STILL, QA_CLEAR, QA_WORDS   see pipeline/qa.py
Lines may hold {written|spoken} pairs: captions and QA use the written half, the voice the spoken half.

The flow (film):
  speech normalisation -> voice (listen to out/voice.wav, or send it to Gemini Neon High: team job narration-check)
  -> frames (text logged for QA) -> score on buses -> channel mix -> mux with captions -> QA
  -> export/<slug>-1080p-vertical.mp4 (or -480p- with NK_W=480) only when QA has no fail (or --force).
With review.json or rig.json, export waits for visual approval even with --force.
Environment: NK_VOICE_ENGINE=fish-web|file (default from pipeline/channel.json), NK_VOICE_DIR (file takes, default <film>/voice), NK_W output width (default 1080; 480 for drafts).
"""
import json, os, shutil, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from pipeline import speech, tts, mix as MIX, qa as QA                  # noqa: E402
from . import voice as V, render as R, music as M                       # noqa: E402
from .core import FPS, W, H, PORTRAIT                                    # noqa: E402


def _lines(film):
    return [l if isinstance(l, str) else l[0] for l in (getattr(film, "LINES", None) or [])]


def run(film, argv=None):
    argv = list(argv if argv is not None else sys.argv[1:])
    force = "--force" in argv
    argv = [a for a in argv if not a.startswith("--")]
    mode = argv[0] if argv else "film"
    here = os.path.dirname(os.path.abspath(film.__file__))
    out = os.path.join(here, "out")
    os.makedirs(out, exist_ok=True)
    from pipeline import review
    gated = review.enabled(here)
    if gated and mode in ("film", "qa"):
        try:
            review.contract(here)
        except (ValueError, KeyError, TypeError, OSError) as err:
            raise SystemExit(f"REVIEW HOLD · {err}. Check review.json and the actual artwork before narration. "
                             "The original cutout is a deliberate failure test. Use scripts/review.py preflight cutout to inspect it.")
    t0 = time.time()
    lines = getattr(film, "LINES", None)
    texts = _lines(film)
    lex = speech.load_lexicon(os.path.join(here, "lexicon.json"))
    engine = os.environ.get("NK_VOICE_ENGINE") or tts.CHANNEL.get("engine", "fish-web")

    if mode == "speak":                       # what the voice will be given, and what normalisation noticed
        for i, l in enumerate(texts):
            spoken, _, notes = speech.prepare(l, lex)
            print(f"{i + 1:02d} {spoken}")
            for n in notes:
                print("    ", n)
        return
    if mode == "script":                      # lines for a human or the PC narrator to read
        vd = os.environ.get("NK_VOICE_DIR", os.path.join(here, "voice"))
        os.makedirs(vd, exist_ok=True)
        open(os.path.join(vd, "script.txt"), "w", encoding="utf-8").write(tts.script_for_reader(lines, lex))
        print("wrote", os.path.join(vd, "script.txt"))
        return

    for name, lo, hi in (("GAP", 0.0, 3.0), ("LEAD", 0.0, 1.0), ("TAIL", 0.0, 4.0)):
        v = getattr(film, name, None)
        if v is not None and not (isinstance(v, (int, float)) and lo <= v <= hi):
            raise SystemExit(f"{name} = {v!r} in the film: build reads {name} as seconds of silence ({lo} to {hi}). "
                             f"Rename your own constant.")
    if lines:
        T, dur, vrep = tts.narrate(lines, f"{out}/voice.wav", engine=engine, gap=getattr(film, "GAP", 0.45),
                                   lead=getattr(film, "LEAD", 0.3), tail=getattr(film, "TAIL", 1.5), lexicon=lex,
                                   voice_dir=os.environ.get("NK_VOICE_DIR", os.path.join(here, "voice")))
        V.srt([speech.caption_text(l) for l in texts], T, f"{here}/captions.srt")
        if mode in ("voice", "film"):
            print(f"No automatic speech check. Listen to {out}/voice.wav against the script; if needed, have Gemini "
                  f"Neon High listen too: python3 scripts/team.py make narration-check BRIEF.md --attach {out}/voice.wav",
                  flush=True)
    else:
        T, dur = [], film.DURATION
    dur = getattr(film, "DURATION", None) or dur
    film.setup(T, dur)
    print(f"voice {time.time() - t0:.1f}s, duration {dur:.1f}s, {len(T)} lines", flush=True)
    if mode == "voice":
        for i, (l, t) in enumerate(zip(texts, T)):
            print(i, [round(x, 2) for x in t], l[:70])
        return
    if mode == "sheet":
        times = getattr(film, "SHEET", None) or [dur * (j + 0.5) / 16 for j in range(16)]
        R.sheet(film.frame, times, f"{out}/sheet.jpg")
        print("sheet", f"{out}/sheet.jpg", f"{time.time() - t0:.1f}s")
        return

    name = f"{film.SLUG}-{min(W, H)}p" + ("-vertical" if H > W else "")
    video = f"{out}/video.mp4"
    final = f"{out}/{name}.mp4"
    if mode == "film":
        sc = M.Score(dur, seed=len(film.SLUG), ui=getattr(film, "UI_SOUNDS", False))
        from pipeline import soundplan
        film.score(sc, T, dur)
        listening = soundplan.apply(here, score=sc)
        stems = sc.write(f"{out}/music.wav")
        if not lines and not stems:
            raise ValueError("Supply narration, demonstration audio or a sound cue for this film.")
        vt = R.video(film.frame, dur, video, f"{out}/tmp", workers=os.cpu_count() or 4, chunks=16)
        mrep = MIX.mix(f"{out}/voice.wav" if lines else None, stems, T, f"{out}/mix.wav", dur=dur,
                       report_path=f"{out}/mix-report.json")
        if listening:
            mrep["listening"] = listening
            with open(f"{out}/mix-report.json","w") as report:
                json.dump(mrep, report, indent=1)
        print(MIX.summary(mrep), flush=True)
        R.mux(video, f"{out}/mix.wav", final, f"{here}/captions.srt" if lines else None, dur)
        stats = {"frames_s": round(vt, 1), "duration_s": round(dur, 2), "size": f"{W}x{H}@{FPS}",
                 "cpu": os.cpu_count(), "mb": round(os.path.getsize(final) / 1e6, 2)}
    elif mode == "qa":
        if gated:
            review.before_recheck(final, here)
        if not os.path.exists(final):
            raise SystemExit("No built film yet; run: python film.py film")
        stats = json.load(open(f"{here}/render-stats.json")) if os.path.exists(f"{here}/render-stats.json") else {}
    else:
        raise SystemExit(f"unknown step {mode}; use speak, script, voice, sheet, film or qa")

    mrep = json.load(open(f"{out}/mix-report.json")) if os.path.exists(f"{out}/mix-report.json") else None
    tq = time.time()
    q = QA.run(final, text=f"{out}/video.text.json", timings=T, lines=texts,
               srt=f"{here}/captions.srt" if lines else None, mix=mrep,
               layout="vertical" if PORTRAIT else "landscape", still=getattr(film, "QA_STILL", ()),
               clear=getattr(film, "QA_CLEAR", ()), words=getattr(film, "QA_WORDS", ()), out_dir=out,
               title=getattr(film, "TITLE", film.SLUG))
    print(QA.short_summary(q), "->", f"{out}/qa.md", flush=True)
    for it in q["items"]:
        if it["level"] != "info":
            print(f"  {it['level']:4} {it['check']}: {it['msg']}" + (f" at {it['t']}s" if it["t"] is not None else ""))
    stats.update(qa=q["status"], qa_s=round(time.time() - tq, 1), total_s=round(time.time() - t0, 1),
                 loudness=q["facts"].get("loudness"))
    json.dump(stats, open(f"{here}/render-stats.json", "w"), indent=1)
    exp = os.path.join(here, "export")
    if gated:
        if q["status"] == "fail":
            raise SystemExit("REVIEW HOLD · technical QA failed. See out/qa.md.")
        review.prepare(final, study=getattr(film, "study", None), project=here, kind="short")
        print("Pending picture review. Use scripts/review.py approve with --project and --export. "
              "Earlier exports belong to earlier edits.")
        return
    if q["status"] != "fail" or force:
        os.makedirs(exp, exist_ok=True)
        shutil.copy(final, os.path.join(exp, f"{name}.mp4"))
        if lines:
            shutil.copy(f"{here}/captions.srt", os.path.join(exp, f"{name}.srt"))
        shutil.copy(f"{out}/qa.md", os.path.join(exp, "qa.md"))
        print("exported", os.path.join(exp, f"{name}.mp4") + ("  (forced past QA)" if q["status"] == "fail" else ""))
    else:
        print("NOT exported: QA found problems that block release (see out/qa.md and out/qa-sheet.jpg). "
              "Fix them and run again, or add --force.")
    print(json.dumps(stats), flush=True)
