# Case study · The Dam Held. So Why Did a Town Disappear?

**Timing caution.** The original cut felt rushed. Its volume counter held the completed number for barely a second, and even less in the dub. Give the full result time to register. Allow a pause before the slide and longer over the final photograph. Use this example for geometry and testing only.

The original Ordinary Time Machine film ran 59.5 seconds. Its question works because the viewer can see the concrete arch and the town in the same story. The answer depends on a spatial distinction. Water can pass over the crest while the structure stays standing. Show both parts of that explanation.

## What the next editor can reuse

The runnable project in `projects/vajont/` is a nine-second alternative opening. Its narration comes from the first 8.7 seconds of the original Fish Audio performance. A 180 ms lead-in puts the end of the audio file at 8.88 seconds. The final spoken sound ends earlier. The three subtitles are already timed on the film clock. Run `python3 studio.py measure vajont` to inspect the gaps.

| Time | Visual choice | What to inspect |
| --- | --- | --- |
| 0–2.12 s | Eye-level view on the crest, practical lights receding along the rail | Perspective, apparent foot contact at 0.12 s and each 0.567 s thereafter |
| 2.12–3.88 s | Pull back to show the mountain, reservoir and dam in one composition | The slide enters from the bank. Water rises ahead of the falling mass. |
| 3.88–5.89 s | Reverse to the downstream face as the surge reaches the lip | Foam and fine spray come from the crest. Avoid the impression that the wall bursts. |
| 5.89–9 s | Clear view of the standing arch, then the answer | The last words carry the reveal. Leave the text legible before the fade. |

This montage compresses the event and then cuts to a separate explanatory view of the intact structure. The motion illustrates the mechanism. Its timing and height are artistic choices. The model contains invented staging details such as lamps and a camera walk. It does not document a particular eyewitness. Retain the reconstruction label.

### Geometry to study

- `buildValley()` builds a curved arch, irregular valley, deck rails, lamps and a reservoir. Repeated trees and steel parts use instancing. The projected glow is tied to the lamp positions.
- `sideX()` and `damZ()` place details on the same mathematical surfaces as the mesh. That keeps railings on the road and the road on the arch during a push-in.
- `waveUpdate()` calculates the changing water surface, falling sheet and particles from the requested time. `mist()` adds spray in screen space. Reframe that layer when changing the camera.
- `frame3D()` sets light, fog and visible objects for each lens position. Seek from the end back to the beginning to catch state leaks.
- Treat every numeric animation parameter as an artistic choice. A measured quantity belongs in an independently sourced caption. Do not extract wave speed, height or slide duration from a motion study.

## Full film edit, for comparison

The original cut delayed the mechanism to build curiosity. It used more evidence than the compact sample. This is an edit reference. The full episode, photographs, source tiles and complete voice track are outside the kit.

| Film time | Edit logic |
| --- | --- |
| 0–5.8 s | Establish place, then compare Longarone before and after. A matched pair of photographs makes the loss concrete. |
| 5.8–8.97 s | Show the arch and isolate the surprising phrase about the dam. Keep the structure visibly intact. |
| 8.97–16.56 s | Go back three years. Raise the water line, then trace the fracture along the hillside in world space. |
| 16.56–25.23 s | Use a dated image of the earlier slide. A matching reference line makes the change in water level visible. |
| 25.23–31.56 s | Hold the same two variables in two rows. Contrast the earlier slowdown and later acceleration. Avoid turning a correlation into a claim of sole cause. |
| 31.56–38.8 s | Human scale at night, then an equivalent cube to explain an estimated volume. Keep the qualifier and units with the number. |
| 38.8–47.6 s | Slide, displacement, overtopping and the route downstream. Keep the two ends of the gorge identifiable. |
| 47.6–59.5 s | Return to photographs. Let the bell tower in Pirago carry the last line. End quietly with the date and the channel name. |

For independent research start with the Italian Civil Protection Department, Museo Longarone Vajont, the contemporary Italian parliamentary record and the geological analysis by Mantovani and Vita-Finzi. Check definitions and reporting dates before quoting totals. The original script used an approximate loss of life because accounts differ. The photographic trail includes the [U.S. Army view of Longarone](https://commons.wikimedia.org/wiki/File:Longarone_1963.jpg) and [the earlier slide](https://commons.wikimedia.org/wiki/File:Frana_4-11-1960.jpg).

## Transfer the technique

For a voyage, the relation could be between a bearing, a coastline and a log entry. For a royal audience, use the gate, the people waiting and the object they carried. In each case keep one point of reference through the change, identify what is evidence, and let a physical detail resolve the opening.
