# What belongs in the soundtrack?

Begin with [the story, music and performance guide](story-score.md). Choose a distinctive musical idea before commissioning a track. Keep music audible through the whole film, lowering its level or thinning the arrangement where the narrator needs space. Use the following earlier study for distance only.

## Hear distance change

[Play the lighthouse excerpt](coast-sound-study.mp3). The study uses the kit's existing narrator and three newly synthesized effects. The sea is distant under the first figure. A shoe shifts once in the sand. The turning sentence at 10.7–13.1 seconds gets the voice alone. The water returns closer as the distance shrinks, then recedes under the last figure. All three sounds are illustrative effects synthesized for the example.

```bash
python3 scripts/coast_study.py
```

Compare `out/coast-study/speech/premix.wav` with `out/coast-study/shore/premix.wav`. The voice has identical gain. Each folder also has its own mastered `mix.wav`. Listen to both from the beginning and again from second 10. Change the example's [cue file](examples/sound-plan.json) in a working copy to try a different edit. Existing episodes are untouched.

## Spot the sound against the narration

| What the cut needs | Try | Listen for |
|---|---|---|
| A name, quotation or figure to register | A gentle dip in the score | Consonants and the pause afterward |
| A change of location | Bring in the new space just before the cut, or let the old one trail across it | Does the listener know which side of the door they are on? |
| A physical consequence | One contact timed to the action, with its natural tail | Does it explain weight, resistance or scale? |
| A feeling that the picture and voice leave open | One original musical passage with a reason to enter, develop and finish | Does the moment change when the cue is muted? |
| A comparison or sound demonstration | Preserve the demonstration and clear its competing layers | Can the listener hear the difference at low volume? |

Ask Gemini Neon High for a compact `sound-plan` using [a timed brief](examples/spotting.txt). Send timing and story information first. Codex selects useful moments. Use Google Music's generation surface (Flow Music) with the cue's duration, narrative change, speech gaps and exit. [Learn the tool first](#getting-results-from-google-music-flow-music), and switch to other tools if it can't give a good result. The [traveller example](examples/music.txt) shows one way to shape a phrase. Request instrumental audio free of recurring loops, bells, chimes and mechanical pulses. Reject a cue that gets irritating on a second listen, even if it follows the prompt. A natural rhythm in an action is a separate editorial decision.

Keep selected audio in the project assets folder.

For a film, fictional universe or concept with a distinctive soundtrack, use Google Flow Music to create an original score reminiscent of that music. Prefer the adaptation named in the brief. Otherwise use the latest relevant film as the reference. Match the atmosphere, instrumentation, rhythm and scale with a fresh motif. See the [Dune example](story-score.md#scoring-a-familiar-world).

### Getting results from Google Music (Flow Music)

Learn the tool before judging it. On the owner's PC an agent once got poor results because Flow Music's library panel was open and it could not find how to hide it. So before generating:

1. Open the generation view and close or hide the library panel if it covers the controls. Look for the control on the screen itself, or in the service's own help, rather than guessing.
2. Check that the prompt box, the duration and the instrumental setting are the ones you are filling in, then generate one cue for the passage.
3. Send each result to Gemini's `sound-check` (one small MP3 each, with the passage's narration excerpt) and choose from its notes on fit, repetition and anything irritating. Download it into the job's `returns/` folder.

If two versions still feel generic, revise the specific musical gesture or select an authorized performance. Do not substitute synthesized filler. A dry edit is a work in progress.

## Timed cues

Place an optional `sound-plan.json` beside `film.py` or `film.json`. Store the selected WAV, FLAC, MP3, OGG or M4A files under the same project's `assets/`. Both pipelines read the file on a fresh mix. This example uses two of the [included clips](examples/assets/) on a film at least 13.12 seconds long.

See the [48-second worked plan](story-score.md) for a valid two-section edit.

- Use film seconds for start and end. Offset skips seconds in the source. A cue must fit both clocks. Audio never loops. Store approved local files in assets/.
- Choose music for the continuous score, ambience for recorded spaces and effect for a meaningful contact. Gain is a positive multiplier up to 10. Shorts normalize buses, so gain sets the balance between sections. Studio applies score.music and score.effects.
- Use under for a music-only dip. Set start, end, reason and an optional level from 0.15 to 0.85. The default 0.45 lowers the track by about 7 dB. Allow at least two seconds for the one-second rise and fall. Avoid overlapping rides. This works on timed sections or a full approved bed.
- Quiet lowers supporting layers to 0.35 with half-second ramps. It preserves the narration and Shorts proof bus. A finished masterMix bypasses the plan.
- Outer music fades default to 1.5 seconds in and 3 seconds out, shortened for very short clips. Set fadeIn and fadeOut explicitly for a composed opening or ending. Avoid doubling a recorded fade.

- For a Short run `python3 shorts.py build SLUG`. Use `python3 studio.py listen SLUG` to compare the studio mix on a small speaker, then `python3 studio.py finish SLUG` when the frames are current. Review the new encoded export.

## Music continuity

Cover the timeline from first frame to last. The timed music validator permits a quarter-second tolerance only at the outer edges. Internal gaps fail. For related performances set crossfade on the incoming music section to the exact overlap in seconds, at least 0.1. The outgoing and incoming gains follow cosine and sine curves. This replaces the adjoining fades. Check in mono for cancellation or level jumps. Exactly adjacent cuts require the same file and gain with consecutive source offsets. A full bed must reach the end. Check recordings for silence inside the files.

A silent or stationary file can defeat simple timeline checks. Half a second of digital silence in aligned music blocks stops the mix. Dominant pitches lasting three seconds and isolated piercing tones in effects are listening flags. Judge musical phrasing by ear. The pulse check covers nonmusical backgrounds so a real rhythmic passage can move freely.

## Check for fatigue

The plan reports repeated audio files. The mixer looks for regular changes in stereo energy around 0.33–3 Hz over 8–12 second windows, with at least four cycles. It reports the first strong candidate per checked background or stem. The studio analyzes the background before speech. Shorts analyze the selected stems before final ducking. Inspect the console and the Shorts `out/mix-report.json` or studio `out/SLUG/sound-check.json`. A pulse warning is a listening cue. The check can miss brief, uneven or melodic repetition and can flag deliberate movement. It does not inspect the content of an imported finished master.

Send Gemini excerpts of the quietest line, the first transition, the loudest change and the ending for a timestamped `sound-check`, then, if the single full review is unused, the complete encoded film (`watch`). Keep the excerpt small: one mono 96 kbps MP3 of about 90 seconds per message ([why](team-workflow.md#make-dispatch-and-reuse-a-job)). An agent that can't hear acts on Gemini's notes and the measurements. Ask Gemini about bells in every imported file. The local bell controls stay muted.

## A failure worth remembering

The first London mix used the same metal impact 28 times. It was especially intrusive in the pauses and even appeared during ticket purchases. The revision removed that cue and the regular hard wheel pattern at their source. A low, irregular rolling texture retained the feeling of travel. The revised track is in [the London project](../projects/london/final.m4a).

Compare about 0:13–0:18, 0:53–1:01 and 1:06–1:15. Listen for how much attention each sound demands in the gap. The repeated cue is absent. The latter interval runs from the ticket decision into the carriage. A viewer should be able to register the change of place without a bright impact.

## Mix decisions

- Give the voice its own space. Compare a voice-only pass with the full mix at the same listening volume. If you miss consonants, first thin the competing layer. Avoid compressing every breath into the foreground.
- Let an effect enter with a cause and decay naturally. Check the entrance and tail of each sound. Change the listener’s distance when the location changes, if the sound perspective warrants it.
- In pauses, check whether a rhythm becomes annoying or suddenly sounds twice as loud. A swell of music at every gap can be as tiring as a repeated hit.
- For a user complaint, locate an example, mute its source, then search the entire timeline for related copies. Compare at matched loudness. Remove the offending layer if possible. Lowering the entire master also lowers speech.
- Retain separate voice, music and effects where the production allows. A custom master contains a finished mix. Changing the kit’s cue list cannot remove a sound already printed into it.

## Channel mix rules (Shorts, `pipeline/mix.py`)

The outside review of the overnight films found effects too loud, too bright and too frequent. Every Short now mixes on buses with fixed levels relative to the voice:

- **Music** sits 30 dB below speech and rises to 28 dB below in longer gaps. Its 35 Hz to 15 kHz filtering keeps the body and upper detail.
- **Ambience** sits 28 dB under the voice, a further 4 dB down during speech. Use recorded perspective with 85 Hz and 4.5 kHz filtering.
- **Contacts** peak 10 dB below voice peak, with at most one per eight seconds. Built-in decorative ticks, pops, whooshes and default pads are off.

- **Proof:** the sound that *is* the demonstration (a tone, phase cancellation) sits 4 dB under the voice.
- **Master:** -14 LUFS integrated, -1.5 dBTP.

`out/mix-report.json` lists the measured level of each bus, and QA warns when music or ambience falls outside these ranges. Measurements cannot tell whether the mix is pleasant. Listen on a phone speaker before release.

## Voice clarity for all narrated exports

Keep narration prominent in Shorts, long films, dubs and custom Flow Music mixes. Aim for music about 30 dB below the voice during speech and 28 dB below the voice reference in longer pauses. Measure both stems over the same spoken intervals before combining them. Keep the music low through short breaths. Listen to the quietest sentence against the strongest musical swell and reduce the music locally if needed. Preserve speech level and check the encoded audio.

Studio gain is a starting point. A custom masterMix or external FFmpeg mix bypasses the automatic balance. Retain separate stems and apply the targets before exporting. If the score already meets the target, avoid applying a second reduction. Integrated loudness alone cannot measure the balance.

## Studio mix

Studio starts with a music gain of 0.26 and no automatic track. Use a full-length score.bed or a timed plan. Match the recording to the voice by ear, as this gain is linear. Speech lowers the background by 4 dB by default through score.duckDb. Older projects with music set to zero need a positive gain. Legacy bell, ping, boom, room, wind, water, wash, roll and rumble synthesis is muted. Recorded assets still work. Older dry examples are for study.

`python3 studio.py listen voyage` builds the selected mix and a band-limited mono check in `out/voyage/phone.wav`. Compare it with `mix.wav`. This approximates a constrained speaker. It cannot emulate an actual phone or identify every irritating sound.

The editor warns when at least three active sharp cues share a name or three fall inside 2.5 seconds. It checks the declared cue list. For an imported master or any recorded source, send it to Gemini's `sound-check` and inspect the waveform. Inspect the encoded MP4 too. The delivered mix should be intelligible and comfortable in full, including the ending.


## Further reading

The International Documentary Association's [post-production audio guide](https://www.documentary.org/feature/mix-practical-guide-navigating-post-production-audio-process) discusses working from the cut and the story's sound needs. [Aural Fixations](https://www.documentary.org/feature/aural-fixations-creating-sound-and-music-docs) includes documentary mixers' experience of making room for speech. The levels and repetition checks above are local implementation choices.
