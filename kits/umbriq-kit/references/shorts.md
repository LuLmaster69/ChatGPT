# UMBRIQ Shorts and the Python engine

**When the title connects fiction and reality, build the entire episode around the comparison.** Follow [Cinema and history](cinema.md) before outlining. Open inside a choice the audience remembers. Let the real story answer it, then return to the film with a new interpretation at each major turn. Review the full [visual portfolio](visual-portfolio.md#plan-and-build-the-action) before choosing shots. Use press images for specific commentary and develop original characters, settings and actions for ideas beyond the frame. Stage a visible action on the decisive word in each sequence. The owner handles attribution after delivery. This direction takes priority over older chronological examples and source-heavy templates for crossover films.

For every video, including Shorts and standalone historical documentaries, review [the full portfolio](visual-portfolio.md#plan-and-build-the-action) before selecting techniques. Build and inspect a representative action in the draft. Use any combination of animation, visual effects and graphics that serves the story.

Original fiction, fantasy, speculative scenarios and alternate history are welcome in both formats. Respect the brief and the internal rules of the story. Use broad strokes and develop the central interpretation.

Plan the narrator and score together. Give positive turns a natural lift, give losses more depth, let dry jokes land level and use subtext for mixed feelings. Commission continuous, story-specific music through Flow Music. Develop a motif across shots, crossfade related sections and lower music under important words. Reject corporate stock cues, synthetic hum, pings, shrill accents and filler effects. Follow the [worked example](story-score.md).

The default product of this kit is a 9:16 Short, 15 to 60 seconds long, checked by `pipeline/` before it is exported. This manual covers the Python engine (`shorts.py`, `nk/`). A Short can also be made in the Three.js studio (`python3 studio.py new <slug> --vertical`), and the Python engine can make a 16:9 film (`NK_PORTRAIT=0`). Choose the engine for each video from what it needs to show; see [Choose the engine](../SKILL.md#choose-the-engine-for-each-video).

## Reviews and delegation in 4.2

Use [the team workflow](team-workflow.md) for drafting, illustration, music and a second visual opinion. Codex reviews story clarity and signs off on production quality. For the four history styles and `cutaway`, first run `python3 scripts/review.py preflight SLUG --project --portrait`. The preserved guard demonstrates a failed assembly. Use new correctly staged artwork for production.

Projects carrying `review.json` or `rig.json` have a separate [picture review and release step](quality-review.md#final-approval). A build prepares the exact MP4 in `out/` and prints its review ID. Approved exports go to `export/`. The ungated example below uses the original participation template.

## Five-minute start

```
python3 shorts.py doctor                              # what is installed, whether the Fish Audio web app answers
python3 shorts.py new my-slug --style participation   # or diegetic, simulation, tactile, print, cutaway
python3 shorts.py speak my-slug                       # read what the voice will actually say
python3 shorts.py sheet my-slug                       # key frames in one image, about 10 s
python3 shorts.py build my-slug                       # voice, frames, mix, captions, QA, export
```

The finished file is `shorts/<slug>/export/<slug>-1080p-vertical.mp4` with `captions.srt` beside the film. It is only written when QA has no failure. Read `shorts/<slug>/out/qa.md` and look at `out/qa-sheet.jpg` (the flagged frames with boxes) after every build. On Windows, `shorts.cmd build my-slug` does the same.

## The film module

A Short is one `film.py`. Start from a template so the path set-up and the end card are already there.

| Name | Meaning |
|---|---|
| `SLUG`, `TITLE` | file name and title |
| `LINES` | the narration, one string per line, or `(line, seconds_of_pause_after)` |
| `setup(T, dur)` | called once with the line timings `[(start, end), ...]` and the duration |
| `frame(t, k)` | returns one frame (use `Canvas`, return `c.out()`) |
| `score(sc, T, dur)` | music and sound on buses (see Sound) |
| `SHEET` | times for the contact sheet |
| `LEAD`, `GAP`, `TAIL` | seconds of silence before the first line (0 to 1), between lines (0 to 3), after the last (0 to 4) |
| `UI_SOUNDS` | `True` lets up to 6 decorative clicks through. Default off |
| `QA_STILL` | `[(t0, t1)]` where a still picture is intended (for example a "pause and test it" hold) |
| `QA_CLEAR` | `[(t0, t1, (x0, y0, x1, y1))]` areas no text may cover, such as the illusion itself |
| `QA_WORDS` | extra words the spellchecker should accept |

`GAP`, `LEAD` and `TAIL` are read by the build. Never use those names for your own constants (the participation template once named its grid spacing `GAP` and got 14-second pauses; the build now stops with a message instead).

Design units are 480 x 854. The canvas is drawn at twice that and scaled down, and the export is 1080 x 1920 by default. `NK_W=480` gives a quick 480 x 854 draft from the same code.

## Words: write numbers and names as you would print them

- Write `1973`, `the 1960s`, `35 km/h`, `2.3 million`. `pipeline/speech.py` turns them into spoken words before the voice sees them ("nineteen seventy-three"), and the captions keep the written form.
- Optional voice overrides go in `pipeline/lexicon.json` (channel-wide) or `shorts/<slug>/lexicon.json` (this film only). Each entry has `say` (the respelling the voice receives) and may have `ipa` (optional metadata). `python3 shorts.py add-word Syene "sigh-EE-nee"` adds one; `python3 shorts.py lexicon` lists the entries and makes `out/lexicon/lexicon.wav` with each word in the channel voice, so you can listen to them.
- When a word must be printed one way and said another, write `{Przewalski's|sheh-VAL-skee's}`. Captions and QA use the left half, the voice the right.
- `speak` shows exactly what will be said.

## Voice

- Narration comes only from the channel's Fish Audio web app or from a recording. There is no local draft voice.
- Engines (`NK_VOICE_ENGINE`, default `fish-web` from `pipeline/channel.json`):
  - `fish-web` (default): the channel's Fish Audio S3 Pro web app, called directly at its `/speak` endpoint by `scripts/voice.py` (no browser, about 1 s per line). Settings in `voice/speaker.json`: voice id, or reference clip plus transcript (use a locally authorized sample), and the style line. Each line's MP3 is cached in `out/voice-fishweb/`, so rebuilding the pictures doesn't call the app again.
  - A new voice for one Short: `python3 shorts.py voice-design <slug> "older woman, low and dry, gentle Scottish accent, slow and amused"`. The app makes a voice from the description alone and reads a 20 to 30 s sample. The kit saves it as `shorts/<slug>/voice/designed-voice.mp3` with its transcript in `shorts/<slug>/voice/speaker.json`, and every line of that Short is then cloned from the sample, so the voice stays the same from line to line. Listen to the sample first; run it again with `--force` for another try. Other Shorts keep the channel narrator. Delete that `voice/` folder to go back. For a long film: `python3 scripts/voice.py --design "..." --project projects/<slug>`.
  - `file`: recorded takes. Run `shorts.py script <slug>` to write `voice/script.txt` (respelled, one line per take), record `voice/01.wav`, `02.wav`... or one `take.wav` with `take.timings.json`, then build with `NK_VOICE_ENGINE=file`. This is how the PC narrator plugs in: point `NK_VOICE_DIR` at its output folder.
- Choosing the voice, in short: the channel narrator in `voice/speaker.json` is the default for every English film. For a Short or dub in any other language, don't use it: run `voice-design` with a description of a native narrator for that language (name the language and accent, age, pitch and pace). The description goes into the app's instructions box and stays with that Short. A designed voice belongs to one film only. Listen to its sample before building. The `style` line sets the emotional delivery.
- Use narration excerpts for pacing, expression and intelligibility checks.

## Sound

Every sound goes to a bus, and `pipeline/mix.py` sets each bus against the voice:

| Bus | Under the voice | Notes |
|---|---|---|
| `music` | -30 dB while speaking, up to -28 dB in longer gaps | ducked from the line timings, low-pass 15 kHz |
| `amb` (wind, rain, waves, rumble) | -28 dB, a further -4 dB under speech | low-pass 4.5 kHz twice, so no hiss fights the voice |
| `hit` | peak 10 dB under the voice peak | one crisp physical hit per 8 s at most (use a recording) |
| `ui` | Built-in ticks, pops and whooshes disabled | Skip decorative effects |
| `proof` | -4 dB | the sound that *is* the demonstration (a tone, a phase-cancelling hum) |

The master is normalised to -14 LUFS with a -1.5 dBTP ceiling. Override any rule with a `"mix"` block in `pipeline/channel.json`. `out/mix-report.json` gives the measured level of each bus against the voice.

The templates contain no placeholder soundtrack. Commission a complete track or related sections and place them with the [sound plan](sound.md#timed-cues).

## Hooks and layout

- Voice starts at 0.3 s and something moves in the first second. QA fails a film whose voice starts after 1.5 s or whose first second is still.
- No title cards or countdowns. The title is in the upload, not in the film.
- Keep text inside the safe zone: 24 px from the sides, 64 px from the top, 170 px from the bottom (captions and the Shorts buttons live there), and out of the right-hand button column in the lower half (`nk.core.SAFE`, `BUTTONS`).
- `Canvas.text` measures contrast as it draws. Over busy texture or weak contrast it adds a soft backing pill automatically (`pill=False` to refuse, `pill=True` to force).
- During a visual test, set `QA_CLEAR` over the test area so no caption or label lands on it.
- Text that changes every frame (counters, clocks) should not hold double spaces; QA reports one warning for the whole counter.

## The five approaches that scored highest

Each has a runnable template in `templates/shorts/` (`python3 shorts.py styles`).

1. **Diegetic UI and real artifacts** (`diegetic`): the container is a device the story would really use: radar, FLIR camera, receipt printer, telemetry HUD, stamp. Every label is one that device would show.
2. **Live simulation** (`simulation`): the rules run on screen and every number is read from the run (boids, ants, phyllotaxis, Benford counters).
3. **First-3-second participation** (`participation`): the viewer sees or hears the effect before any explanation (illusions, audible tests).
4. **Tactile material** (`tactile`): paper, clay, thread, ink, on twos, with real shadows.
5. **Era-matched print** (`print`): engraving, woodcut, topo atlas, manuscript, chronophotography.

Avoid slide decks, walls of kinetic text and low-contrast overlays.

## More ways to show an idea: a portfolio, not a checklist

The five above scored highest, but they are a starting set. [The visual portfolio](visual-portfolio.md) collects further techniques for narrated explainers (moving maps and fronts, unit markers, nested zooms, then-and-now bars, delta tables, archival photo moves, callouts, quote cards, timelines, chapter cards, hedging on screen) and says when each one earns its place. Pick what fits this story, combine freely, or invent something new. Nothing there is required.

Seven additional templates extend that set.

6. **Narrated explainer** (`explainer`): a map with routes drawn as they are spoken, a counter read from the animation, then-and-now bars and a timeline. Built from `nk/explain.py`.
7. **3D** (`three-d`): software 3D in the same Python renderer (`nk/three_d.py`: lit spheres with a true terminator, simple meshes, orbits hidden behind a planet, a moving camera). Use it only when depth or viewpoint is the explanation, as in the Moon phases test Short. A map, a chart or a cutaway usually reads better flat.
8. **Stage a gesture** (`cutout`). Pin the arm to the shoulder and the signal to the glove. Place props at more than one depth.
9. **Animate a historical artwork** (`artwork`). Trace one existing gesture and preserve the drawing’s texture on a working copy.
10. **Move parts of a still** (`living-still`). Give each person a fixed pivot, then cue the title, emblem and date separately.
11. **Show the evidence** (`evidence`). Introduce the actual scan or screenshot, find the relevant words and let them hold.
12. **Open a real object** (`cutaway`). Use it when the film explains how one specific thing works. One drawing in metres, a camera that goes from the whole object to a single valve, and one number that moves every part. [Watch the pump](cutaway-demo.mp4) or read [the guide](cutaway.md).

[Watch the four history studies](umbriq-history-reel.mp4) (8 to 11) or use [the editing guide](history-scenes.md) to swap the material, set timing and preview an edited Short without voice generation.

When a Short needs heavier 3D (textured models, many objects, real lighting), the studio's Three.js path works in a vertical frame: `python3 studio.py new <slug> --webgl --vertical`. It uses the same voice route and QA. It needs Chrome or the software renderer, and heavy WebGL scenes render best on the PC's graphics card.

### Film stills and footage

Use scene-specific pictures in assets/. See [Cinema and history](cinema.md).


## What QA checks (`pipeline/qa.py`)

- **Format:** 9:16 (or 16:9 for long cuts), audio present, fps.
- **Picture:** frozen picture (2 s warns, 4 s fails, outside `QA_STILL`), black frames, letterbox bars or crop, still first second, voice start.
- **Text** (from the render's own text log): clipped at the frame edge, outside the safe zone, under the buttons, overlapping other text, contrast under 3:1 without a pill, text over a `QA_CLEAR` area.
- **Proofread:** "1 layers", doubled words, stray spaces, a/an, unknown words (listed for a look).
- **Sync:** a number said aloud while a nearby but different number is on screen.
- **Captions:** too short, too long a line, faster than 20 characters a second, overlaps.
- **Sound:** loudness and peak, bus levels against the voice.

What QA cannot do: hear whether the voice said every word, name and number as written, judge how a voice or mix sounds to a person, notice text drawn over a shape (it only knows where text is), re-measure contrast for overlays drawn after the text, or judge whether the film is good. Look at the export's frames, and, if the one whole-film review remains available, have Gemini Neon High watch and listen to the MP4 with sound before it goes anywhere (`watch` job, see [the team workflow](team-workflow.md)).

## Speed

On 4 CPU cores with no GPU, a 25 to 36 second Short took 17 to 26 s from script to checked export at 480 x 854 (frames 5 to 10 s). The 1080 x 1920 default has about five times as many pixels, so expect frames to take several times longer; use `NK_W=480` while drafting and render 1080 for the final. Grain or blur redrawn every frame is what makes films slow and large: compute textures once in `setup()`.
