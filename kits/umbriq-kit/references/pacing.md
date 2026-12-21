# Plan the reveal before choosing the runtime

**When the title connects fiction and reality, build the entire episode around the comparison.** Follow [Cinema and history](cinema.md) before outlining. Open inside a choice the audience remembers. Let the real story answer it, then return to the film with a new interpretation at each major turn. Review the full [visual portfolio](visual-portfolio.md#plan-and-build-the-action) before choosing shots. Use press images for specific commentary and develop original characters, settings and actions for ideas beyond the frame. Stage a visible action on the decisive word in each sequence. The owner handles attribution after delivery. This direction takes priority over older chronological examples and source-heavy templates for crossover films.

Original fiction, fantasy, speculative scenarios and alternate history are welcome in both formats. Respect the brief and the internal rules of the story. Use broad strokes and develop the central interpretation.

Plan the narrator and score together. Give positive turns a natural lift, give losses more depth, let dry jokes land level and use subtext for mixed feelings. Commission continuous, story-specific music through Flow Music. Develop a motif across shots, crossfade related sections and lower music under important words. Reject corporate stock cues, synthetic hum, pings, shrill accents and filler effects. Follow the [worked example](story-score.md).

Use the story and the language of this cut to set its running time. New projects have no target length. If a platform limit is explicitly requested, prune a secondary idea first.

1. Identify the moments that need space. A discovery may benefit from quiet before and after it. A continuous performance may need no cuts at all. Carry the pause with lowered continuous music.
2. When using narration, record a natural dry take. Have Gemini listen to it once (`narration-check`) and use its times to mark the exact words a camera or illustration must meet. If a sentence has no room to land, rephrase it, re-record or extend a real pause.
3. Sketch the opening, settled state and ending of each shot at phone size. Give each move a destination. If there is a move, budget time after it settles. Keep motion out of the reading area. A reader following a route needs time to locate both endpoints and trace the path.
4. Cut around the measured voice and these holds. Start with 3–5 clear seconds for a simple figure with a unit, 6 or more for a comparison. Count from the end of the reveal, wipe, count-up or camera move to the start of the next obstruction. Give unfamiliar names, large values and sources extra room. Avoid competing changes in the voice, camera and labels.
5. Review the complete cut at 1× with sound. At 360 pixels wide, can you read each name and number aloud once, look back at the action, then anticipate the next event? Watch the muted version too. A passing report only measures the times you declared.

## Add room to a take

Run these in the kit root with a project named voyage. Inspect the raw waveform or run FFmpeg with silencedetect. For this example the two quiet points are at 4.61 and 17.29 seconds on the original take, before any lead-in.

```sh
printf '[[4.61,1.3],[17.29,2.0]]\n' > projects/voyage/gaps.json
python3 scripts/breathe.py projects/voyage/voice.mp3 projects/voyage/gaps.json projects/voyage/spaced.wav
```

Each pair is the raw timestamp and the amount to add in seconds. Keep points in ascending order. The tool checks a short window around each point for quiet audio, tapers into silence, and prints the shifted boundaries. Listen for clipped consonants and stray breaths. Set the project's voice to spaced.wav and run measure again. Add environmental sound across the new gaps in the mix.

## Record readable intervals

For a shot starting at 12 s and cutting at 22 s, the following optional shot fields describe a wait and a comparison. Times are absolute seconds in the edited film. Use a short description for a silent hold.

```json
{
  "at": 12,
  "kind": "route",
  "read": [
    {"ready":12.1, "until":14.4, "type":"anticipation", "text":"Wait for the whistle"},
    {"ready":15.2, "until":21.8, "type":"comparison", "text":"Two fares side by side"}
  ]
}
```

Each entry defaults to the shot end. Use text, number, comparison, reveal or anticipation as the type. The suggested floor in seconds is 2.5, 3.5, 6, 3 or 2 respectively, increased to 0.8 plus one second per 13 characters if longer. An explicit minimum replaces this estimate. Use it for a considered exception or extra reading time. Counters are also checked automatically from land. Shots under three seconds are flagged unless marked with "accent" set to true. Caption checks suggest at least 1.25 s and at most 16 characters per second. Make a note of any intentional exception.

```sh
python3 studio.py pace voyage
python3 studio.py audit voyage --edges
```

Inspect out/voyage/pace.json and the audit sheets. Include every important custom graphic in read. The report cannot infer legibility from the pixels. Repeat after timing changes, translation or format changes.

## Render and audio options

To divide a long render between workers, use disjoint half-open frame ranges on the same unchanged project, for example `python3 studio.py frames voyage --span 0:240` and `python3 studio.py frames voyage --span 240:480`. Run frames without a range to fill missing frames. Budget CPU and RAM for each browser. Then use finish and check.

For externally mixed sound, set the optional top-level `masterMix` to the filename of a project-local stereo WAV, FLAC or M4A at 48 kHz exactly matching the film length. A WAV is preferred for editing. Include all audio, including any voice lead-in. The mix, listen, draft and finish steps use this file in full and skip the internal mixer. Remove the field to switch back. Verify final loudness and listen to the export.
