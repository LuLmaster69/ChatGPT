# Lessons from the overnight lab (113 films, 17 to 18 Dec 2026) and its outside review

The 113 test films and their reviews are on branches `overnight-NN-slug` of the repository. These are the lessons that changed the kit.

## What the outside reviewer scored highest (8.8 to 9.5 out of 10)

- Diegetic UI: GPS telemetry HUD (020), FLIR fridge and penguin huddle (057, 092), Petrov and Ariane CRT screens (031, 089), Count the F's on a receipt printer (067), Gagarin on a postage stamp (068).
- Live simulation: ants (106), murmuration (006), phyllotaxis (071), Benford counters (050).
- Participation in the first seconds: Stroop (013), Troxler (097), café wall (113), anti-noise (069).
- Tactile material: origami birthday paradox (045), cross-stitch Game of Life (082), clay Moon (049), wet clay sixty (096), notebook folding (055).
- Era-matched print: illuminated week (054), USGS topo tallest (030), chronophotography cat (025), woodcut molasses (010).

## What dragged good films down, and the kit change that answers it

| Problem in the overnight films | Change |
|---|---|
| About 80% of films with dates read years as "one thousand nine hundred seventy" | `pipeline/speech.py` spells years, decades, ranges, units, money, times and letters before synthesis |
| Names and homographs misread (tenge, Dzhanibekov, bouba/kiki, Champollion, "winds", "note A") | `pipeline/lexicon.json` seeded with every word the review named plus the Kazakh and science names from the night; `{written|spoken}` pairs |
| Nobody heard the mistakes before export | 4.0 added an automatic speech-to-text check. It was removed with its Whisper model on 19 December 2026: listen to the take before rendering, and have Gemini Neon High listen with `narration-check` when a second listener helps |
| Loud, bright, over-triggered sound effects | buses; ticks and whooshes muted by default, one hit per 8 s, ambience 28 dB down and low-passed, music ducked 21 dB under speech |
| 25+ voices, including a slow breathy one (012, 078, 094, 109) | one channel narrator in `voice/speaker.json` (Fish Audio); no breathy or whispering voice |
| Slow openings, 3 to 18 s title cards | QA fails a film whose voice starts after 1.5 s or whose first second is still; templates start moving at frame 0 |
| 45 to 95 s films in 16:9 | Shorts are 9:16 by default with safe zones; 16:9 is for long films (either engine, chosen per video) |
| 018 froze from 0:40 to 1:09 | QA fails a picture frozen 4 s or more |
| Low-contrast captions over textures (004, 018, 072, 087) | `Canvas.text` measures contrast and adds a backing pill; QA fails text under 2:1 |
| "1 layers", "1 folds" on screen | QA proofread fails "1" before a plural |
| Spoken distances and dates that didn't match the graphic | QA sync check compares numbers said with numbers on screen in the same moment |

## What the remakes taught

- The café wall overnight film was still for 13 seconds in the middle; QA caught it. A very slow drift of the whole wall keeps it alive without spoiling the illusion.
- Thin moving lines (an oscilloscope trace) change few pixels; QA measures the share of pixels that change, not the mean difference, so thin motion still counts.
- A counter with a fixed-width format ("clock  4.2 s") reads as a stray space; format numbers plainly.
- A constant named `GAP` in a film collided with the build's own `GAP`; the build now checks those names.
- A share bar drawn under a title made both hard to read. QA knows where text is but not where shapes are, so watch the contact sheet.

## Still true from the night

- Hooks beat styles: a new look changed the feel of a remake, not its strength.
- Compute textures and blurs once; grain redrawn every frame made 20 to 30 MB files and 4 to 8 minute renders.
- Kazakhstan topics are a real edge for a channel based in Almaty.
