# UMBRIQ + Ordinary Time Machine production kit

**When the title connects fiction and reality, build the entire episode around the comparison.** Follow [Cinema and history](references/cinema.md) before outlining. Open inside a choice the audience remembers. Let the real story answer it, then return to the film with a new interpretation at each major turn. Review the full [visual portfolio](references/visual-portfolio.md#plan-and-build-the-action) before choosing shots. Use press images for specific commentary and develop original characters, settings and actions for ideas beyond the frame. Stage a visible action on the decisive word in each sequence. The owner handles attribution after delivery. This direction takes priority over older chronological examples and source-heavy templates for crossover films.
## Edition 4.7 · Cinema and history

[Try the comparison planner](references/cinema.md) · [Layered motion](nk/cinema.py) · [Example outline](references/examples/cinema.json)

### From edition 4.6

Original fiction, fantasy, speculative scenarios and alternate history are welcome in both formats. Respect the brief and the internal rules of the story. Use broad strokes and develop the central interpretation.

Plan the narrator and score together. Give positive turns a natural lift, give losses more depth, let dry jokes land level and use subtext for mixed feelings. Commission continuous, story-specific music through Flow Music. Develop a motif across shots, crossfade related sections and lower music under important words. Reject corporate stock cues, synthetic hum, pings, shrill accents and filler effects. Follow the [worked example](references/story-score.md).

[Sound plan and mix controls](references/sound.md) · [Voice direction](references/voice.md) · [Changes](references/release.md)

The archive includes the production tools and the prior kit examples. Supply new music for each film. The private voice sample and service address are excluded from the GitHub copy. Set UMBRIQ_VOICE_URL to your Fish app base URL or use a local voice/speaker.json with web_app_url. The owner’s existing local app configuration can be reused. Recorded takes work offline.

### From edition 4.5

**[Watch a pump work, 27 metres under the handle](references/cutaway-demo.mp4)** · [How to open an object](references/cutaway.md) · [Release notes](references/release.md)

![A hand pump from the handle to the valve 27 metres below, in one drawing](references/cutaway-pump.jpg)

**For films about how one thing works.** Start with `python3 shorts.py new my-object --style cutaway`. Fill in the dossier, replace the dimensions and let one number move every part.

### From edition 4.4

[Hear the 22-second lighthouse study](references/coast-sound-study.mp3) · [Plan sound](references/sound.md) · [Direct a still](references/image-direction.md) · [Release notes](references/release.md)

**Begin with the scene.** The two production pipelines start without automatic music. Spot the moments that need sound against the actual narration. Use a local recording, an action, music, a quiet interval or a combination. The lighthouse example changes the apparent distance of the surf while keeping the spoken figures clear. Run `python3 scripts/coast_study.py` to compare the same take with and without the design.

**Give the image a specific job.** Compare a [two-ink print](references/examples/coast-print.json) and a [tabletop cutaway](references/examples/coast-model.json) for one story beat. Prepare either with `python3 scripts/team.py make art references/examples/coast-print.json` or the model filename. The examples are editable briefs. The receiving agent uses Flow to make the chosen still and Gemini to check what reads first.

### Production workflow

**[Start with the operating agreement](AGENTS.md)** · [Delegate production tasks](references/team-workflow.md) · [Run picture checks](references/quality-review.md) · [Release notes](references/release.md)

Gemini Neon High can watch videos, look at images and listen to audio natively when a production needs a second pair of eyes or ears (`watch`, `narration-check`, `art-check`, `sound-check`). Codex uses Gemini’s findings for creative direction, production and final audiovisual review. Codex sends focused work to the owner's connected Gemini Neon High, Google Flow and Google Music services when available. The kit builds reusable requests and checks replies. It supports signed-in tools and optional local bridges. Account access stays with the receiving instance.

| Step | What changes |
|---|---|
| Before production | Inspect real assets, compare both ends of a gesture, revisit frames and validate anatomical sides. |
| Before rendering | Give Gemini a compact contact sheet for an independent reading. Codex checks the decisive poses. |
| After encoding | Check the actual MP4. History Shorts wait in `out/` for review and export. New studio episodes need approval before `studio.py check`. |
| After a change | Updated video, tracked inputs or review images invalidate earlier approval. Unchanged delegated work can be reused. |

### Try the known failure

```bash
python3 scripts/review.py preflight cutout
```

This test intentionally stops with **right hand on left shoulder**. It still produces the [six-pose comparison](references/guard-check.jpg). The old sample uses a right-hand flag piece on the far left shoulder and already shows the right sleeve behind the guard’s back. Its previous technical QA pass missed that. The check uses declared anatomy. Independent inspection is needed to catch an inaccurate declaration.

### History portfolio from 4.1

The original reel below remains unchanged for comparison. Its first study is the known failure above.

**[Watch the four studies](references/umbriq-history-reel.mp4)** · [Browse the portfolio](references/visual-portfolio.md#f-staging-history-with-still-images) · [Edit a scene](references/history-scenes.md)

![Four studies of a London railway scene](references/history-scenes.jpg)

The 24-second silent reel uses one setting to compare four ways to tell a story. Each six-second study has an editable template, assets, shot notes and a source register. The other styles remain available.

| Start at | Style | What to watch |
|---|---|---|
| 00:00 | `cutout` | The flag follows the guard’s arm. Static luggage creates depth. |
| 00:06 | `artwork` | One raised hat moves inside a British Library engraving. |
| 00:12 | `living-still` | Two passengers rock independently as a location graphic appears. |
| 00:18 | `evidence` | The original print comes back. Its own caption identifies the journey. |

Try an editable scene offline from the kit root with Python, NumPy, Pillow and FFmpeg with libx264. Choose a fresh output name for each preview.

```bash
python3 shorts.py new passengers --style living-still
python3 scripts/review.py preflight passengers --project --portrait
python3 scripts/history_reel.py passengers.mp4 --project passengers --size 480 --portrait
```

Edit `shorts/passengers/film.py` and its assets. To preview all four landscape studies, run `python3 scripts/history_reel.py review.mp4 --size 480`. These previews skip narration. For a narrated Short, follow the normal build below. For a long film, [render a picture insert](references/history-scenes.md#use-one-shot-in-a-long-film).

### Workflows

Two formats and two engines in one folder. The format and the engine are separate choices:

- **UMBRIQ Shorts:** 9:16 vertical explainers, 15 to 60 s. Start with [references/shorts.md](references/shorts.md).
- **Ordinary Time Machine long films:** 16:9 documentaries and compilations. Start with [SKILL.md](SKILL.md) and [references/production.md](references/production.md).
- **The Python engine** (`shorts.py`, `nk/`, `pipeline/`): drawing in Python on a CPU, vertical by default, 16:9 with `NK_PORTRAIT=0`.
- **The Three.js studio** (`studio.py`, `system/`): a browser-based Canvas 2D or WebGL stage, wide by default, portrait with `--vertical`.

No format is tied to an engine. The agent decides which engine (or another tool) to use for each video from what that video needs to show. The kit's own FFmpeg assembly is the first choice for putting a film together; MLT and Blender's Video Sequencer are documented as [second-choice alternatives](references/tools.md#second-choice-assembly-mlt-or-blender). See [Choose the engine](SKILL.md#choose-the-engine-for-each-video). Both share automatic text formatting before the voice is made, the channel mix rules and automatic QA before export.

Output is 1080p by default (1080 x 1920 vertical, 1920 x 1080 landscape). For a quick small draft set `NK_W=480` (Shorts) or `OTM_OUT=480` / film.json `"output": 480` (studio).

### Quick start for a Short

```bash
python3 -m pip install -r requirements.txt     # numpy, Pillow, soundfile, pyspellchecker
python3 shorts.py doctor                       # checks ffmpeg and whether the Fish Audio web app answers
python3 shorts.py styles                       # twelve editable templates
python3 shorts.py new my-slug --style participation
python3 shorts.py speak my-slug                # what the voice will say, with years and names spelled out
python3 shorts.py build my-slug                # export appears only if QA passes; read shorts/my-slug/out/qa.md
```

No voice or speech-recognition models are needed. On Windows `shorts.cmd build my-slug` runs the same steps. Narration comes only from the channel's Fish Audio web app, called directly, or from a recording you drop in. Set the voice in `voice/speaker.json`, or give one film its own narrator from a description with `python3 shorts.py voice-design <slug> "<description>"`. See "Voice" in references/shorts.md. There is no automatic speech check: listen to the take, and when useful have Gemini Neon High listen to it with the `narration-check` job.

### Features carried over from 4.0

| Area | Change |
|---|---|
| Voice formatting | Automatic number expansion and optional lexicon overrides. No pronunciation review required. |
| Speech check | Removed on 19 December 2026 with its Whisper model. Listen to the take; Gemini Neon High can listen natively (`narration-check`) |
| Sound | buses with fixed levels under the voice: music 30 dB below speech, ambience -28 dB low-passed at 4.5 kHz, decorative clicks muted, one hit per 8 s, master -14 LUFS |
| Voice | the channel's Fish Audio S3 Pro web app is the voice step (`voice/speaker.json`); recordings drop in; no breathy or whispering voice |
| Format | 9:16 Shorts by default, mobile safe zones, voice and motion in the first second |
| QA | `pipeline/qa.py`: freezes, black frames, crop, slow openings, clipped or overlapping text, low contrast (auto backing pills), "1 layers", spoken vs on-screen numbers, captions, loudness |
| Templates | `templates/shorts/`: diegetic, simulation, participation, tactile, print, explainer, three-d, cutaway |
| Portfolio | `references/visual-portfolio.md` with building blocks in `nk/explain.py` (maps, fronts, unit markers, bars, timelines, photo moves, quotes) and `nk/three_d.py` (software 3D for Shorts) |
| Studio | 1080p output by default (480 for drafts), `studio.py speak` and `qa`, QA after every build, normalised text sent to the voice service |
| Engine choice | no fixed engine per format since 19 December 2026; chosen per video (see SKILL.md) |

[What changed and why](references/lessons-overnight.md) · [Shorts manual](references/shorts.md) · [Test Shorts](shorts/)

---

## Ordinary Time Machine (long films)

### Give the next agent this brief

> Use the attached kit to make an original Ordinary Time Machine film about **[subject or source]** in **[language]**. Read SKILL.md. Identify what makes this subject compelling and choose a coherent visual direction that fits it. You have complete freedom to use other methods. No recurring shot list or style is required. Let the story set the running time. Give viewers time to look, anticipate and read. Write for the ear, use the channel's Fish Audio web app (scripts/voice.py) or an approved recording for speech, and avoid repetitive sound effects. Tell me up front about any real limitation. Review the film with sound, then deliver an accurate, engaging title and one verified MP4 per requested language (1080p unless asked otherwise).

### Where to start

| Need | Open |
| --- | --- |
| Make a Short | [Shorts manual](references/shorts.md) |
| Make the film | [Director’s brief](SKILL.md) |
| Choose a visual approach | [Directing notes](references/direction.md) |
| Choose how to show an idea | [Visual portfolio: maps, numbers, sources, structure, 3D, cross-sections](references/visual-portfolio.md) |
| Explain how an object works | [Working cross-sections](references/cutaway.md) |
| Learn from three channels | [Specific episodes, timing and listening notes](references/channel-study.md) |
| Make narration sound human | [Spoken editing in English, Russian and Kazakh](references/voice.md) |
| Fix rushed sequences or intrusive effects | [Pacing](references/pacing.md) · [Sound](references/sound.md) |
| Use the renderer or import local footage | [Production manual](references/production.md) · [Optional tools](references/tools.md) |
| Find a lead to research | [History](blueprints/20-history-films.md) · [Investigations](blueprints/investigations.md) |
| Check provenance, software and test scope | [Credits](references/credits.md) · [Release notes](references/release.md) |

### Optional examples

The [40-second illustrated film](references/soundings.mp4) uses sound design and a consistent drawing style to tell a story without narration. [Portrait comparison](references/soundings-portrait.jpg) · [Source](projects/soundings/scene.js).

The [London project](projects/london/episode.md) contains the 150-second Russian timeline, selected archival images, the original voice take, captions, timed pauses, the revised soundtrack without the clanking and editable scenes. [Frames](references/london.jpg) · [Listen](projects/london/final.m4a).

Older, independent technical studies cover [a compass](projects/compass/scene.js), [the Vajont opening](references/vajont.md) and [the vault](projects/vault/scene.html). Their timing and visual devices are local to those examples. Skip all studies if you already have an approach.

### If using the included production software

Extract the archive. From the folder containing `studio.py`, use Python 3.10+, Node 20.11+, npm, FFmpeg with libx264, AAC and loudnorm, and ffprobe. Dependency installation needs internet access or local caches. No API key is included. The examples work without speech generation.

```bash
python3 -m pip install -r requirements.txt
npm ci --no-audit --no-fund
python3 -m unittest discover -s tests
python3 studio.py doctor --canvas
python3 studio.py strip soundings
```

For a WebGL project use `python3 studio.py doctor`. On Linux x64 the optional software renderer can be selected with `OTM_BROWSER=software`. To create a fresh project, run `python3 studio.py new voyage`. Set the title, timeline, real duration, intended picture and audio before building. Select `--vertical` for portrait, `--webgl` to initialize WebGL, or both.

Check integrity with `sha256sum -c SHA256SUMS` before editing. Working files stay in `projects/` and disposable renders go to `out/`.

