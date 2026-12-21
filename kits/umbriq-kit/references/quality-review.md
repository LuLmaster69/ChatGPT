# Picture review and release

**The 4.1 guard is the test case.** The original sheet, animation, MP4 and source credits are preserved. In the raised pose the guard faces screen right. His visible right sleeve already runs behind his back. Another right hand holds the flag, coming from behind his coat at the left shoulder. A smooth pivot can still depict a physically impossible pose.

![The unmodified guard through six moments of the signal](guard-check.jpg)

The six panels follow the same crop. Compare the resting sleeve in panel 1 with the active glove and shoulder in panels 3–4. The example's [review record](../templates/shorts/cutout/review.json) describes that real assembly. The local check rejects it before synthesis. The original study remains available via the offline reel. A copy for a new film needs its own correctly staged artwork and matching record. Never change an anatomical label solely to clear an error.

## Before spending a full render

Check the [visual plan](visual-portfolio.md#plan-and-build-the-action) against the muted draft. Identify where a still or camera move substitutes for a decision or consequence. Test a stronger alternative at the weakest turn. Check that the action lands on the cue and characters retain their identity. Use the existing draft review.

For a generated frame, follow [the independent reading and edit test](image-direction.md#judge-a-frame-and-fix-one-thing). Confirm what reads first, then inspect the physical contact, material and light before reviewing the movement. A clean file or attractive finish cannot answer these questions.

```bash
python3 scripts/review.py preflight cutout
python3 scripts/review.py preflight cutout --portrait
python3 shorts.py new passengers --style living-still
python3 scripts/review.py preflight passengers --project --portrait
python3 scripts/team.py audit shorts/passengers/out/preflight/vertical
```

The first two commands deliberately exit nonzero after writing inspection sheets to `out/templates/cutout/preflight/`. Expect **right hand on left shoulder** in both. The other two production commands create a fresh project and inspect its own assets. The last command prepares the Gemini request. Follow [the dispatch steps](team-workflow.md#make-dispatch-and-reuse-a-job) to actually run it.

1. Inspect artwork at full resolution for visual continuity, sharpness and orientation. A preview shows up to 12 source images. Check any others separately. Look at the prepared joint before it is hidden by clothing. Determine side from the person's viewpoint using torso, thumb, palm, cuff and existing sleeve. Screen direction alone cannot establish handedness. Mark ambiguous pieces for inspection or redraw.
2. The four history templates support a six-second silent preflight. It revisits selected poses in reverse order and compares the actual rendered pixels. A difference can expose mutable state or unseeded randomness. A nine-frame overview gives context. The second sheet concentrates on momentary risks. Look through both in the intended aspect. Inspect a second layout when that layout will be delivered. A preview's timing is illustrative.
3. For other Shorts, use `shorts.py sheet` and review an encoded draft. For a studio film, use `python3 studio.py audit SLUG --edges` and specify important times in the film's `audit` list. Revisit the same instant after a distant cut. Look for leftover visibility, camera tilt, lighting, overlays and particles. For inserts, compare each outgoing and incoming frame at the cut.
4. Rehearse the selected pose before commissioning the rest of the scene. At the greatest reach, trace a continuous chain from the correct shoulder to elbow, wrist, hand and contact point. Check for a second arm, floating prop, duplicated shadows, piercing sleeves, skating feet, cropped edges, mask fringes and changes of identity. When motion remains unconvincing, consider a closer detail, reaction, partial view or stationary source.

## Declare what matters

The four history templates and newly created studio episodes carry `review.json`. To enable the same final review in an existing project or another Short, add this file beside `film.py` or `film.json`. Use the actual times for that production.

```json
{
  "clock": "seconds",
  "samples": [0.12, 0.65, 1.10, 1.45, 1.90, 2.60],
  "wide": [0.15, 0.08, 0.72, 0.87],
  "vertical": [0.07, 0.12, 0.91, 0.75],
  "focus": "Follow both hands and the satchel strap across the turn."
}
```

Times are seconds on the finished soundtrack, or use `fraction` for fractions of the whole duration. The history templates use `study`, which maps normalized motion keys back to the measured spoken line starts in the final build. After a dub, inspect the new timing. Put cues immediately before contact, on contact, at maximum rotation and at release. Choose 2–18 increasing samples. Without a sample list, six extra views favor the opening and ending. A separate overview always samples nine evenly spaced frames. The optional areas are normalized left, top, right, bottom coordinates. Separate files for individual high-risk sequences can be checked with `python3 scripts/review.py packet excerpt.mp4 --config shot.json`. Use an independent copy or excerpt for a standalone check. Its approval cannot promote a project.

### Articulated figures

For an existing compositor, describe the actual assembly in the `anatomy` entry of `review.json` as in the guard example. For a new side-view puppet, let [Rig](../nk/rig.py) drive the actual transforms. Put one `rig.json` in the project, remove the old example's descriptive `anatomy` entry when replacing that assembly, and keep the sampling settings in `review.json`. The coordinates below illustrate an artist's layer export. Measure them on your own files.

```json
{
  "near": "right",
  "body": {"file": "assets/body.png"},
  "shoulders": {"right": [108, 72], "left": "painted"},
  "arms": [{
    "id": "carry", "file": "assets/carry.png",
    "hand": "right", "socket": "right", "mirror_x": false, "layer": "front",
    "pivot": [20, 28], "grip": [148, 38], "scale": 1.0, "limits": [-18, 35]
  }]
}
```

```python
from nk.rig import Rig
from nk.cutouts import pin
# Load once after defining HERE.
actor = Rig.load(HERE / "rig.json")
# In draw(), use the real heel, target, angle and output image.
poses = actor.draw(frame, pin(heel, ground, scale=person_scale), {"carry": angle})
```

A shoulder can be `painted`, `hidden` or an open socket in body pixels. The asset's `hand` is anatomical side before an optional horizontal reflection. The reflection changes the effective side. Recheck light, text, costume and the grip after a mirror. Measure pivot and grip after any crop and reflection. The near sleeve draws in front of the body in this side-view model. Crossed arms, changing viewpoints and rotated torsos need their own layering and explicit review.

The validator catches declared side conflicts, occupied sockets, duplicate arms and contradictory depth. The live rig also checks opacity at the joint and grip, angle limits and pivot alignment. The software cannot infer which hand was painted or prove anatomical plausibility from pixels. A wrong label can pass. Review the enlarged source and the assembled frames independently.

## Review and render budget

A full render of a long film can take ten minutes or more, so a loop of "review, fix one note, render everything, review again" can eat an hour and change little. Reviews are cheap; full renders are not. Work to this budget for Shorts and long films alike.

1. **Fix in batches.** Collect every note from one review pass (your own viewing, the kit's QA, Gemini Neon High's reply) into one list before changing anything. Fix them all together. Never start a render for a single note.
2. **Check fixes without a full render.** Use the cheapest check that shows the change: a contact sheet (`python3 studio.py strip SLUG` or `audit`, `python3 shorts.py sheet SLUG`), only the changed shots (`python3 studio.py frames SLUG --span START:STOP`, then look at those frames), a short excerpt, or a 480 draft (`OTM_OUT=480`, `NK_W=480`). In the studio, a captions-only or sound-only fix needs `python3 studio.py finish SLUG`, which reuses the rendered frames and only mixes and encodes again. Only edits to scene code, artwork, shots or layout make the studio render frames again.
3. **At most one whole-film Gemini review per film.** Count drafts and final exports together. Prefer the finished MP4. If a complete draft was reviewed, check subsequent changes locally or send only affected shots or short excerpts. This limit applies even after major fixes. Record the changes in the report.
4. **One full final render.** Render the delivery size once, at the end, after the batched fixes.
5. **Always run the kit's own QA on that final file** (`studio.py build` and `shorts.py build` run it; for a file assembled elsewhere use `python3 -m pipeline.qa FILE.mp4`), then watch and listen to it at normal speed. If QA fails, fix and re-encode, and run QA again. The picture approval below refers to this final file.
6. **Report the budget.** Say how many full renders and whole-film review rounds you used, and list the notes you fixed without a further review.

## Final approval

Technical QA and visual approval are separate. A reviewed Short's `build` writes the MP4 to `out/` and prints a review ID and packet path. The new studio workflow runs the same picture check after encoding. The approval refers to the exact video, review images, tracked project inputs and technical reports. Existing older exports may still be on disk. Use only the current reviewed version.

Keep to the [review and render budget](#review-and-render-budget) throughout these steps.

1. Send the actual packet for independent review with `python3 scripts/team.py audit PACKETDIR` and dispatch it. The packet includes a neutral prompt, timing labels and two image sheets. Give the reviewer a short motion excerpt too when stills cannot show the defect. Gemini Neon High can watch the encoded MP4 itself with sound (`python3 scripts/team.py make watch BRIEF.md --attach VIDEO.mp4`) if the single whole-film review is unused. Ask for precise timestamps. A stale response ID is rejected.
2. Codex inspects the high-risk frames and small-screen readability of the actual candidate. In this final review, the lead agent listens itself if it can hear natively, otherwise Gemini Neon High does; it checks speaker clarity, audio transitions, music entrances and exits, and the last beat (`watch` for the film, `narration-check` or `sound-check` for 90-second parts). Check real phrase boundaries after any offset. Silence alone cannot locate a particular word. Keep the existing loudness and peak checks. If the agent can't hear and Gemini can't be reached, state the limitation and leave the listening check pending. Say in the report who listened.
3. The following decisions apply to picture review only. A reported `fix` holds release. Repair and recheck the affected action. An `uncertain` finding needs direct inspection and `--resolve` with a specific viewing observation. A `pass` still requires Codex's own note. An unavailable or unsuitable independent service permits a local review using `--local` with the reason in place of `--report`. Never relabel an adverse finding as an unavailable service.
4. Use the actual printed ID, paths and your own viewing note. The uppercase tokens below stand for those values. For a Short, `--export` copies the exact reviewed bytes, captions when present, QA and decision record. This step makes no new voice request or render.

```bash
python3 scripts/review.py approve VIDEO.mp4 --project shorts/SLUG --id REVIEW_ID --report JOBDIR/result.json --note "SPECIFIC OBSERVATIONS FROM THE FINAL VIEWING" --export
python3 scripts/review.py approve out/SLUG/SLUG.mp4 --project projects/SLUG --id REVIEW_ID --report JOBDIR/result.json --note "SPECIFIC OBSERVATIONS FROM THE FINAL VIEWING"
python3 studio.py check SLUG
```

The two approval commands show separate workflows. Use only the one matching the project. Rebuilding a changed master requires a new approval. The record is an editorial decision log. It cannot authenticate a person's identity, prove that someone watched the film or detect every modification in an external dependency.

## What the second kit contributed

The supplied Finn/Fern kit uses a small early contact sheet, source-image inspection, deliberate scene resets for random access, narration timing and final audio checks. Here the overview is paired with motion-specific crops, a repeatability test and a separate review of the encoded result. UMBRIQ retains its own renderer, music balance, voice route and freedom of direction. The other project's implementation, creative assets and prescribed sequence are excluded.
