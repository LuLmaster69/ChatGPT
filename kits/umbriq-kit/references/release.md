# 4.7 · Cinema and history

[Comparison planner and performance guide](cinema.md) · [Example](examples/cinema.json)

- Film-led essays return to the fictional choice at every major turn. The director’s board includes scene searches, spoken cues and physical actions.
- Added split reveals, independent pivoted cutouts, shadows and five Fish delivery directions. Continuous scoring is retained.
- Removed the research job, historical verification workflow, asset credit requirements, automatic credit overlays and metadata checks. The owner handles attribution after delivery. Earlier release notes describe past behavior.

# 4.6 · Continuous scoring and expressive narration

[Direction and worked example](story-score.md) · [Mix settings](sound.md)

- Fiction, fantasy, speculative worlds and alternate history are first-class choices.
- Continuous music now supports equal-power section crossfades, volume rides and checks for gaps, hum and sharp tones. Legacy synthetic accents and beds are muted by default. The 4.5 six-second gap allowance is retired.
- Both narration routes accept ten expressive directions. A changed direction invalidates the Shorts take cache. The distribution omits private speaker settings and the narrator reference. Use local settings for generated narration.

## Earlier editions

# 4.5 · Channel update · 19 December 2026

- **Engine chosen per video.** Shorts are no longer tied to the Python engine, nor long films to the Three.js studio. Both engines stay in the kit. The agent chooses one, or another tool, for each video from what it needs to show ([Choose the engine](../SKILL.md#choose-the-engine-for-each-video)). QA now treats a late first word as a warning, not a failure, in 16:9 films, so a long film made with the Python engine is not held to the Shorts opening rule.
- **Fish Audio only.** The Kokoro draft voice and the Whisper speech check (sherpa-onnx, faster-whisper) are removed from the code, requirements, doctor, QA and guides. `pipeline/stt.py` and `scripts/align.py` are gone. Narration comes from the channel's Fish Audio web app or a recording; the voice settings and `voice-design` are unchanged. `shorts.py lexicon` now makes a listening file instead of a transcript. Word-list `ipa` entries stay as a reference for listening. Nothing checks the spoken words automatically any more: listen to the take.
- **Gemini Neon High watches and listens.** Two new Gemini jobs, `narration-check` (listen to a take against its script) and `watch` (watch the encoded MP4 with sound), join `art-check` and `sound-check`. Use them when a check needs real eyes or ears. Designed voice samples are now refused as attachments, like the narrator reference.
- **Second-choice assembly.** MLT (`melt`) and Blender's Video Sequencer are documented as alternatives to the kit's own FFmpeg assembly, with when to pick each ([tools](tools.md#second-choice-assembly-mlt-or-blender)). Neither is bundled or required.
- **Production tools.** Use and install tools as needed for the film.
- **Review and render budget.** Review notes are fixed in batches, fixes are checked on the changed shots or a draft, the whole film goes to Gemini for review at most once across drafts and final delivery, and the kit's QA always runs on the final file ([budget](quality-review.md#review-and-render-budget)). This stops a review, re-render, review loop.
- **Music doesn't drop out.** Once a film's music starts it runs to the end; gaps over 6 s stop the mix. To give the voice room, an `under` interval lowers the music gradually to a faint level (default 0.2, about −14 dB) and brings it back. `quiet` now lowers music and ambience to about −18 dB instead of silence. Music cues fade out over at least 2 s or hand over to the next cue. Default music fades are 1.5 s in, 3 s out ([sound](sound.md#music-continuity)).
- **Who listens.** Gemini Neon High (High thinking only) does the listening during production, to save the lead agent's tokens. The lead agent listens itself only in the final review of the finished film, and only if it can hear natively. Audio goes to Gemini in small 90-second MP3 parts; the kit's measurements back the ears up, and the report says who listened.
- **Livelier narration.** The default delivery line asks for engaged storytelling with varied pitch and pace instead of an even, neutral read. A line in `narration.txt` can carry its own direction in brackets, a blank line gives a section pause and `[pause 1.6]` sets one exactly. `voice.py` warns about over-long lines and runs of same-length sentences, and `voice_check.py --audio take.mp3` marks flat stretches and same-length pauses with no word timings needed ([voice](voice.md#keep-a-long-narration-alive)).
- **Flow video and local animation.** Choose clip count, duration, effects and techniques by story need. Each motion job takes one still. See [visual planning](visual-portfolio.md#plan-and-build-the-action).
- **Dubs as audio tracks in one film.** `studio.py tracks MAIN --add DUBS...` writes `out/MAIN/MAIN-all-languages.mp4`: the main language first and default, each dub as a tagged audio track, dub captions as optional caption tracks. YouTube uses only the first track.
- **A new voice for every non-English dub.** The default narrator is for English. A dub in any other language gets a voice described for that language in the Fish Audio app's instructions box (`--design`). `studio.py voice` stops a non-English film that has no voice of its own.
- **Flow Music.** Learn the screen before generating (hide the library panel); if it can't give a good result, switch to other tools ([sound](sound.md#getting-results-from-google-music-flow-music)).
- `SHA256SUMS` was regenerated to match the kit as it now stands.

# 4.5 · Working cross-sections · 19 December 2026

- A twelfth Shorts style, [`cutaway`](cutaway.md), explains how one specific object works. It has an [editable template](../templates/shorts/cutaway/film.py), a [research dossier](../templates/shorts/cutaway/dossier.md), a [narrated example](cutaway-demo.mp4) and a [smaller engine example](examples/cutaway-engine.py).
- `nk/cutaway.py` draws in metres with Pillow and NumPy, so there is nothing new to install. It adds cut-face hatching, zoom levels, rigid pieces, a camera route, linkage helpers, a mechanism check, working figures, scale bars and labels that pass through the existing text QA.
- [Portfolio section G](visual-portfolio.md#g-opening-a-real-object-nkcutawaypy) says when to choose it. Unbuilt ideas move to section H.
- `scripts/history_reel.py` previews it on request with `--style cutaway`. The default reel still shows the four history studies at 6 seconds each. `scripts/review.py preflight` and the picture-approval step also work with the new style.
- The example's figures were looked up in named sources. Its demo was narrated with a draft voice that the kit no longer includes.
- Voice, mix, QA rules and existing projects are unchanged.

# 4.4 · Picture and sound direction · 19 December 2026

- The 11 Shorts templates and studio mixer create no automatic music. Older style and tempo calls stay quiet. The explicit 4.3 synthesis helpers and an explicit `style="drone"` call remain available to existing authored projects. Detuning, preset rhythmic patterns and bells remain off. Rebuilding an old automatic score may leave only speech and effects. Existing files and finished masters are unchanged.
- Both pipelines accept [timed recordings and quiet passages](sound.md#timed-cues). The Shorts mixer raises music less in gaps. Local checks flag recurring files and possible periodic changes in level. [Listen to the example](coast-sound-study.mp3) or compare the two mixes with `python3 scripts/coast_study.py`.
- [Direction for original stills](image-direction.md) adds structured Flow briefs, named references, a targeted edit and a first-reading test. Media generators receive only creative instructions. The separate `reply-format.json` holds the return format. Older text briefs still work.
- Gemini gains `art-direction`, `art-check` and `sound-plan` jobs. Google Music receives a specific passage only when requested. Codex directs the work and reviews the result.
- The prior guard and portfolio examples remain intact. New plans and audio assets are tracked for approval. Rebuild and renew the viewing decision after editing them.

# 4.3 · Previous audio revision · 19 December 2026

That version replaced the repeating composer with one sustained harmony. It removed detuned pads, rhythmic presets and bells. Its [audio preview](umbriq-drone-preview.mp3) remains available for comparison. Edition 4.4 supersedes the automatic accompaniment.


# 4.2 · Delegation and picture review

- [Team workflow](team-workflow.md) and routing preferences apply to Shorts and long films. Focused jobs carry identifiers, selected attachments, compact returns and cache checks. A trusted local bridge is optional. Connectors or an authorized signed-in browser work through the receiving agent.
- [Picture checks](quality-review.md) cover asset inspection, deterministic jumps, action-specific crops, anatomical side, the actual master and a recorded final decision. The archived guard is the negative test. Its original image, film module and reel remain unchanged.
- The four history templates are gated. Their build produces a reviewable MP4 and holds export for Codex approval. The stock cutout fails before narration. New studio episodes check approval at `studio.py check`. Other templates and older projects can opt in with `review.json`.
- `pipeline/bed.py` and studio `score.bed` let a selected external instrumental track enter the existing mix. Fish Audio, the voice settings and the earlier music defaults remain available.
- Keep existing projects separately. The kit provides no service credentials or vendor-specific API implementation.

---

# History portfolio edition 4.1 · 18 December 2026

- Four new [editable studies](history-scenes.md) join the seven existing Shorts styles. Both the Shorts path and the standalone preview use the same drawing functions.
- [Portfolio section F](visual-portfolio.md#f-staging-history-with-still-images) includes the comparison reel, a still sheet, observations and shot choices. Earlier unbuilt ideas move to section G.
- `nk/cutouts.py` adds local pivots, attached pieces, registered masks, independent sway and source-detail highlighting. `scripts/history_reel.py` renders a silent comparison or a single insert. It uses the existing Python graphics dependencies and FFmpeg.
- The Python renderer now uses exact 1080 × 1920 and 1920 × 1080 delivery heights. Previously, rounding the design aspect could add or lose two pixels. Draft scaling and the studio renderer are unchanged.
- Existing projects, example Shorts, voice settings and services remain in place. See the [README](../README.md) for the 4.0 features.

---

# Edition 3.1 · 17 December 2026

The ZIP keeps its previous filename so that links and the next agent’s handoff continue to work. The editorial scope now covers any suitable visual approach. The stock compass is a separate project. The default timeline has no shots, runtime or sound cues, and the default music level is zero.

## Delivery in 3.1

Each requested film or language has one Full HD master. Use `build` to create it and `check` to verify it again. The separate lower-resolution export command has been removed. Small-screen review uses the master itself. Portrait remains available for briefs that call for vertical composition.

## Changes that affect existing projects

- Three.js scenes still work. Legacy manifests without `canvasOnly` use WebGL. New projects default to a blank 2D canvas. Set `canvasOnly` to false for a project that needs WebGL, or create it with `--webgl`.
- A finished `masterMix` takes precedence over the interactive mixer in every mix and export command. Supported formats are stereo WAV, FLAC and M4A at 48 kHz. A compressed file can have encoder delay. Verify the start after decoding.
- Legacy metallic accents are now opt-in. Set `score.accents` to true to audition them. A 4 dB speech adjustment is applied to the generated accompaniment by default. For an earlier balance use `score.duckDb` of zero. These changes affect rebuilt examples with generated audio.
- Code changes invalidate previous frame caches. Preserve an older edit separately. Keep a copy of working projects and externally licensed media. Never overlay the archive onto an active production folder.
- `board`, `strip`, `draft` and `listen` are independent review aids. Every part of the editorial process can be used outside the supplied studio.

## Coverage of the release check

The test suite exercises the empty starter, a one-shot timeline, declared reading windows, effect warnings, audio safeguards, caption rules, clock calculations and free route checks with simulated responses. It uses no account. It cannot measure interest, verify rights or assess a performance on a real audience.

A local reference run used Python 3.12, Node 24, FFmpeg 7.1 and Linux x64 software rendering. The illustrated study was encoded at 24 fps with 960 frames. Its Full HD master was decoded and checked. A separate four-second continuous clip was imported and rendered. The release check verifies that the build produces a single Full HD MP4 with the original picture’s timing. The London example was checked with a sampled visual pass and the supplied revised soundtrack. Its 150-second source film had already been delivered. The ZIP includes editable scene code and audio, with no full-size London export or cached frames.

For visual comparisons see [the illustrated film](soundings.mp4), [portrait layouts](soundings-portrait.jpg) and [the London sheet](london.jpg). Short-shot warnings in the legacy vault and Vajont test scenes are expected. Their cuts are deliberately retained to test previous techniques. Listen to the current cut of your own film before release.

