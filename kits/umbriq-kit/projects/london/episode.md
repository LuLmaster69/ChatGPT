# London · 10 January 1863

**Одна остановка. Зачем ехать в другую сторону?**

This 150-second Russian project preserves an earlier production as a worked example. The choice of a clerk, a ticket and the railway setting belongs to this episode. Its sequence is not a starter.

## The human question

The ticket makes little sense until the viewer knows which platforms were crowded. Opening-day reporting says passengers bought tickets the other way to secure seats for the return. Our clerk is fictional. A period illustration shows an earlier trial. The public coaches were enclosed. The reporter distinguished the certainty of steam from the possibility of smoke. See [source records](sources.csv). The schedule, print, clothes and props are interpretive. Generic station backgrounds include art depicting Baker Street. When adapting the film, keep real locations distinct from scenic backdrops.

## Listen before changing the timing

The [uncut performance](voice.mp3) and [pause list](gaps.json) show how the voice was given room. The narration uses the free Fish Audio route. The [approved mix](final.m4a) contains the voice, lead-in, score and revised atmosphere. It removes the repeated metallic accent. The packaged master is an AAC listening copy, not isolated effects or a lossless multitrack session. The exact score and effects remain combined.

From the kit root, `python3 studio.py listen london` checks that mix. For the dry performance with planned pauses run the following once.

```bash
python3 scripts/breathe.py projects/london/voice.mp3 projects/london/gaps.json projects/london/spaced.wav
```

For an alternate mix, work in a copy. Remove `masterMix`, choose `"voice":"spaced.wav"` and set `delayMs` to 1280. Now `measure` produces the guide clock, and the internal mixer can use a new score. When using `final.m4a` keep the delay at zero. Do not overlay the voice again.

## Three moments worth reviewing

| Film clock | What to listen or look for |
| --- | --- |
| 0:53–1:01 | A few seconds of waiting make the refusal comprehensible. |
| 1:18–1:33 | A readable line and a change in lighting let the audience experience a reported inconvenience. The illustrated newspaper is a translated prop. |
| 2:08–2:23 | The return to the departure point now means something different. Listen to the pause before the final line. |

The voice and subtitle times are retained. For portability the station image is a smaller Commons rendition, its source crop is adjusted and the label on the engraving was refined for reading time. The archive rebuild is an editable study and can differ slightly from the published-size export.

