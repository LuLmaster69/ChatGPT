---
name: umbriq-otm-kit
description: Make UMBRIQ vertical Shorts (default) and Ordinary Time Machine long films. Two engines are included, the nk Python renderer and the Three.js studio; the agent picks the engine for each video from its context. Both share pronunciation normalisation, the channel's Fish Audio voice, a channel mix and automatic QA before export. Gemini Neon High can watch, look and listen natively when a check needs it.
---

# How to run either production

**When the title connects fiction and reality, build the entire episode around the comparison.** Follow [Cinema and history](references/cinema.md) before outlining. Open inside a choice the audience remembers. Let the real story answer it, then return to the film with a new interpretation at each major turn. Review the full [visual portfolio](references/visual-portfolio.md#plan-and-build-the-action) before choosing shots. Use press images for specific commentary and develop original characters, settings and actions for ideas beyond the frame. Stage a visible action on the decisive word in each sequence. The owner handles attribution after delivery. This direction takes priority over older chronological examples and source-heavy templates for crossover films.

Original fiction, fantasy, speculative scenarios and alternate history are welcome in both formats. Respect the brief and the internal rules of the story. Use broad strokes and develop the central interpretation.

Plan the narrator and score together. Give positive turns a natural lift, give losses more depth, let dry jokes land level and use subtext for mixed feelings. Commission continuous, story-specific music through Flow Music. Develop a motif across shots, crossfade related sections and lower music under important words. Reject corporate stock cues, synthetic hum, pings, shrill accents and filler effects. Follow the [worked example](references/story-score.md).

Use the owner's connected services for routine work. Follow [the short operating agreement](AGENTS.md) and [the team workflow](references/team-workflow.md). Delegate drafts, language work, shot plans and a fresh visual critique to Gemini too. Use Google Flow for selected still images and Google Music for the original score when available. For a film, fictional universe or concept with a distinctive soundtrack, use Google Flow Music to create an original score reminiscent of that music. Prefer the adaptation named in the brief. Otherwise use the latest relevant film as the reference. Match the atmosphere, instrumentation, rhythm and scale with a fresh motif. Keep the existing voice route. Use scoped service inputs and cached results. Codex sets the direction, reviews the hardest shots, resolves production issues and signs off on the finished picture and sound. Prefer the owner's 6.3 Astra Extra High lead setting when available. Report service limitations honestly.

For every video, including Shorts and standalone historical documentaries, review [the full portfolio](references/visual-portfolio.md#plan-and-build-the-action) before selecting techniques. Build and inspect a representative action in the draft. Use any combination of animation, visual effects and graphics that serves the story.

## Plan the moving image

For every major turn, decide what changes on screen, who causes it, how to build it and which spoken cue triggers it. Include original supporting characters and new scenes even in film commentary. Build the strongest example early and carry successful techniques through the cut. Combine local animation, Google Flow and other suitable tools freely.

## Choose the engine for each video

No format is tied to an engine. Decide per video, from the planned film, which tool makes it best, and say in one line in the project notes why you chose it. Two engines are included:

- **The Python engine** (`shorts.py`, `nk/`): CPU drawing with Pillow and NumPy. Strong for flat graphics, maps, numbers, simulations, print and material looks, cutaways, the history studies and light software 3D (`nk/three_d.py`). Fast, needs no browser or graphics card, and its text log lets QA check every on-screen word. Vertical by default; `NK_PORTRAIT=0` gives 16:9.
- **The Three.js studio** (`studio.py`, `system/`): a browser stage with Canvas 2D or WebGL. Strong for textured 3D, many objects, real lighting and camera moves through a space, long timelines with shots, footage plates and the studio mixer. It needs Chrome or the software renderer (`OTM_BROWSER=software`); heavy WebGL scenes render best on the PC's graphics card with `render.cmd`. Wide by default; `--vertical` gives 9:16.

For putting the film together, the kit's own assembly (`shorts.py build`, `studio.py build`, both on FFmpeg) is the first choice. Two second-choice tools are documented for when it falls short: **MLT** (`melt`, the engine behind Shotcut and Kdenlive) for multi-track edits of many clips, stills and inserts, or when the owner wants to fine-tune the cut by hand, and **Blender's Video Sequencer** when the key material is 3D made in Blender and should share one timeline with the other shots. See [Second-choice assembly](references/tools.md#second-choice-assembly-mlt-or-blender). Neither is bundled.

Choose production tools according to the film’s needs. Check installed versions and install additional tools as needed. See [local tools](references/tools.md#use-tools-already-on-the-owners-pc).

Weigh what the key image needs (flat or deep, drawn or lit), the length and number of shots, where it must render, and which existing template or study is closest. A Short may use the studio and a long film may use the Python engine. Another capable tool is also fine when neither suits the film. Whatever the engine, keep the format's own rules: a Short still speaks in the first second, keeps text in the safe zone and runs 15 to 60 s; a long film still gets the director's brief below.

## Check with eyes and ears

Gemini Neon High is multimodal. When a check needs someone to actually see or hear the material, send it the file itself rather than a description: the encoded MP4 with sound (`watch`), the narration take with its script (`narration-check`), a still or contact sheet (`art-check`, `review`) or a sound excerpt (`sound-check`). Audio goes as one small mono MP3 per message, about 90 seconds at 96 kbps; larger uploads stall ([details](references/team-workflow.md#make-dispatch-and-reuse-a-job)). Use it when it adds something, not as a routine step, and keep to the [review and render budget](references/quality-review.md#review-and-render-budget): batch all notes from a pass, check fixes on the changed shots or a draft, no more than one whole-film Gemini review across drafts and final delivery, one full final render, then always the kit's QA on the final file. For pictures its reading is a second opinion and Codex looks at the frames and decides. For sound, see who listens below.

**Who listens.** Gemini Neon High, with High thinking and no other Gemini mode, does the listening during production, to save the lead agent's tokens. Every listening step in this kit ("listen", "hear", "by ear", "compare at the same volume") goes to it: send it the audio itself (`narration-check` for a take with its script, `sound-check` for a mix, music or effect excerpt, `watch` for the finished MP4 with sound), as small mono MP3 parts of about 90 seconds each, and act on its timestamped notes. If Neon High isn't offered, say so and leave the listening check pending rather than use another mode. The lead agent listens itself only in the final review of the finished film, and only if it can hear audio natively; an agent that can't hear relies on Gemini there too. The kit's measurements (loudness, music continuity, pulse and flatness checks, QA) back the ears up, and the report says who listened. Listening checks on takes and excerpts don't count against the single whole-film review in the review budget.

For either format, direct illustrations with [the image guide](references/image-direction.md) and choose [sound against the cut](references/sound.md). Let Gemini propose distinct treatments and useful cue points. Decide which ones earn production. For generated stills use the structured `art` brief and review the actual result at phone size. Ask Gemini for an independent first reading before committing to a set. If one detail fails, change that detail while preserving the approved arrangement.

Apply [the picture review guide](references/quality-review.md). Before a full render, inspect raw art, action extremes, reversed frame seeks and continuity. Compare the character's own left and right arms with the shoulders and prop grip. Keep the 4.1 guard unchanged as a known failure. The original visual study remains viewable. After technical QA, review the actual encoded film and record the Codex viewing decision. Never treat a provider's pass as final approval.

# UMBRIQ Shorts · the default

A Short is a 9:16 story or explainer of 15 to 60 seconds. [Choose the engine](#choose-the-engine-for-each-video) for it, and read [the Shorts manual](references/shorts.md) before the first one. The steps below use `shorts.py`; with the studio, use the matching `studio.py` commands.

2. **Hook in the first second.** Voice at 0.3 s and motion from frame 0. No title card, no countdown. The viewer should see, hear or do the thing before it is explained.
3. **Write numbers and names as printed.** Keep spoken and on-screen numbers consistent.
4. **Use the channel voice**: the Fish Audio web app with the narrator in `voice/speaker.json`, or a voice designed for this film with `voice-design`. For a Short in another language than English, design a new voice for that language first; the default narrator is English only. A recorded narrator plugs in through `NK_VOICE_ENGINE=file`. Before rendering, send `out/voice.wav` with its script to Gemini Neon High's `narration-check` (in 90-second parts); focus on pace and delivery. Keep a long narration alive: vary sentence length, give lines their own bracketed direction and run `scripts/voice_check.py --audio` for flat stretches ([voice](references/voice.md#keep-a-long-narration-alive)).
5. **Score the story.** Time the recorded voice. Mark emotional changes and commission a full musical arc. Use [sound-plan.json](references/sound.md#timed-cues) with continuous coverage and gentle volume rides. Check the mix on a phone and audition transitions with the narration.
6. **Build and read QA.** `python3 shorts.py build <slug>`. For a project with review settings, inspect the packet in `out/` and run the documented `scripts/review.py approve` command with `--export` after passing technical QA and viewing the film. Fix warnings too unless they are a deliberate choice, and look at `out/qa-sheet.jpg`. QA cannot hear the mix or see text drawn over shapes, so watch the contact sheet and, where possible, the film with sound.
7. **Deliver** `export/<slug>-1080p-vertical.mp4`, `captions.srt`, the code and `out/qa.md`. The UMBRIQ mark (`brand/umbriq-mark.png`, `nk.brand.stamp`) closes the film over the last second while the picture keeps moving.

[Lessons from 113 test films](references/lessons-overnight.md) explain why each rule exists.

# Ordinary Time Machine · long films

## Director’s brief

The viewer should want to stay with this story, understand what is at stake and trust what they see. The channel’s continuity comes from good judgement, human curiosity, visual imagination and a voice worth listening to. Its films can look very different from each other.

## Begin with this subject

For fiction, start with a desire, a constraint and the consequence of a choice. For factual work, read the brief. What detail made you stop reading? Who cared about it at the time? What can an audience see or hear that will make that detail matter? A question is useful for the writer even if nobody ever asks it aloud.

Compress chronology and generalize freely. Explore motive, temptation and consequence. Let a surprising difference sharpen the comparison. Keep imagined dialogue recognizable as dramatization.

## Direct the film

For a historical scene, the [four illustrated studies](references/history-scenes.md) also work as 16:9 inserts. To show how an object works, so does [the working cross-section](references/cutaway.md#in-a-long-film). Choose freely. Distinguish an imagined scene, an animated intervention and an untouched record on screen. Preserve a reading hold wherever the viewer needs to verify a passage.

Choose its visual language before spending the render budget. Use the subject, emotional register, strongest available material and production conditions. Work in any suitable medium. A single uninterrupted composition can carry a whole episode. No fixed opening, ending, list of shots, number of techniques or recurring visual package applies. Nothing in the archive name makes 3D necessary. A brief for one earlier film is not standing direction for the next.

When helpful, try radically different approaches in private. Choose the one that makes the important moment clearest and feels most appropriate. Discard the unused directions. If the last upload used a similar approach, keep it only if this subject independently calls for it. Making a film feel original can mean leaving more out.

Set the look with a representative image from the actual story. Keep materials, framing, typography, motion and sound in tune with it. Try a difficult passage in that same language. If it feels imported from another video, restage it or remove it. Change the scale or intensity when the story changes. Respect the integrity of original evidence, even when it looks different. Introduce a real source honestly and give it space. [Directing notes](references/direction.md) offer optional ways to think this through.

## Write and perform

Choose the storytelling form that belongs to the material. The viewer might follow a calculation, listen to a letter, observe a routine or gradually discover why two accounts disagree. Avoid repeating the same format just because an earlier episode worked. Use engaging, accurate titles that make a specific promise the film delivers. Try wording that sounds natural in the language of publication. Choose one title unless the user wants alternatives.

Write for an individual listener. Prefer a precise verb to an adjective advertising excitement. Vary sentence length and the weight you give words. Leave a beat when something needs to register. Let the picture and lowered score carry pauses in speech. No obligation to ask a rhetorical question or delay an answer. Cut generic openings, artificial cliffhangers and lectures about why the audience should care.

Keep speech natural and unrushed. A translation can require different sentences, a new performance, different holds and a different running time. A dub in any language other than English never uses the channel's default narrator, which is English. Describe a new voice for that language in the Fish Audio app's instructions box (`python3 scripts/voice.py --design "..." --project projects/<slug>`, or `shorts.py voice-design`), listen to the sample, then make the take. `studio.py voice` stops a non-English film that still has the default narrator. The [channel study](references/channel-study.md) separates the performances we listened to from our own writing advice. [Voice direction](references/voice.md) includes original English, Russian and Kazakh examples.

## Produce at the quality the idea needs

- Check the actual environment, available assets, audio access and render capacity for the chosen approach. Explain material limitations up front. Keep working on independent parts. The [technical manual](references/production.md) is for the included tools. Use another capable workflow when it suits the film.
- For a new production use a fresh folder. The optional `python3 studio.py new voyage` command creates an empty timeline. Replace the placeholder name with a unique slug. No demo content is copied. No target runtime applies. Use the approved voice, reading time and emotional rhythm to determine length. Honor explicit user limits by reducing scope before speeding anything up.
- Generated narration comes from the channel's own Fish Audio S3 Pro web app (`scripts/voice.py`, settings in `voice/speaker.json`: Fish voice id, or a reference clip with its transcript, plus the style line). It is a plain HTTP call, no browser. Text is normalised first, so years and names are spoken correctly. An approved recording also works: drop the MP3 beside `film.json`. If the app is unreachable, give the status and keep working on the rest.
- Prefer one natural take when feasible. Align the actual phrases, especially the ends of quantities, with the edited material. Correct timing after any change. [Pacing](references/pacing.md) explains readable holds and silence editing. Keep important numbers stable long enough to understand, including on a phone.
- Carry music from the opening through the final image. Let the arrangement change at major turns. Compare phrases, dynamics and transitions in the [sound review](references/sound.md).

## Before delivery

Look at the actual export's frames yourself, and, if the single whole-film review is unused, send the MP4 itself to Gemini Neon High's `watch` job to hear and watch it with sound, within the [review and render budget](references/quality-review.md#review-and-render-budget): fix all notes from a pass together, re-render only changed shots while fixing, and do the full render once at the end. Check story clarity, cohesion, legibility, language, shot boundaries, captions and the end of the audio. When the voice has to carry a difficult passage, ask Gemini to listen to that stretch on its own (`narration-check`). Compare a few widely separated frames with titles hidden. Do they belong together? Judge the result. A tool can flag timing or decoding problems but cannot decide whether a film works.

Deliver one verified MP4 per requested film or language. When dubs are requested, also run `python3 studio.py tracks SLUG --add DUBS...` for one film file holding every language as its own audio track, main language first ([dubs as tracks](references/production.md#dubs-as-audio-tracks-in-one-film-file)). Frames are drawn at 1920 × 1080 (1080 × 1920 for portrait) and encoded at 1080p by default; set `"output": 480` in film.json or `OTM_OUT=480` for a quick small draft. `studio.py build` runs the same QA as the Shorts and writes `out/<slug>/qa.md`. Check small-screen readability by scaling the player window. Keep drafts, sound checks and review materials internal. Match the requested language, otherwise use English. End where the story earns it. A requested subscription message belongs after the audience has had time to absorb the ending. Treat tragedy with restraint.

For a film request, deliver the checked film. Give the user any important decisions and real limitations. Keep working files for handoff. Avoid sending extra project material unless requested. Do not publish or message others without authorization.

