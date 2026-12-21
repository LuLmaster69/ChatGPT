# Four ways to film a still image

[Play the silent comparison](umbriq-history-reel.mp4) · [Choose a technique](visual-portfolio.md#f-staging-history-with-still-images) · [Source credits](credits.md#added-in-41)

The four exercises share a London railway setting so the change in technique is easy to see. Try watching the reel once for the moving subject and once for a fixed point beside it. If a hat moves relative to an elbow, that is local movement. If both keep their relationship as the view changes, follow the camera.

![Four frames from the new railway studies](history-scenes.jpg)

## What to catch in the first study

The preserved guard in the reel fails the [4.2 anatomy check](quality-review.md). The right hand belongs to an arm placed on the left shoulder. Its original pivot and layering illustrate why a convincing movement can still be anatomically wrong. Treat that assembly as an error to recognize. Build new scenes with the character's actual hand, shoulder and layer order in agreement. All four history templates now require final picture review.

## Where to look in the supplied videos

Times below refer to the uploaded files. These are observations from sampled frames across each film and closer comparisons within selected passages. A cut or a change in position can be seen directly. The original project files, masks and software settings are unknown. The angles and timing below are working choices for the railway exercises. The description of the Egypt stills as AI-generated comes from the supplied brief.

### 1 · Why Firearms Took the Place of Bow and Arrow - The Rise of the Musketeer in Europe

| In the reference | What to compare | How to use it |
|---|---|---|
| 01:58–02:03 | The horse at left moves against a stone courtyard. Targets set back by the wall, nearer archers of different sizes and dark marks underfoot establish the ground. | Lay out the floor first. Place a distant figure higher and smaller. Check each shadow with the figure temporarily hidden. |
| 02:52–02:58 | A board and easel, armour at left, a table and helmet in front, and a smith beside a glowing forge at right. The fire changes on a mostly stationary set. | Reserve a clear silhouette for the action. Let a foreground object cut across the lower frame. Animate one light or tool while the remaining objects stay put. |
| 02:59–03:04 | Riders enter from the left and overlap ranks that shift across the field. Smoke moves at right. The castle and ridge give a stable horizon. | Draw the ranks before the riders. Use a crossing or partial occlusion to show distance. A short entrance can end in a held pose. |

**Reel 00:00–00:06 · [cutout/film.py](../templates/shorts/cutout/film.py)**

The station painting supplies the light and perspective. The [transparent sheet](../templates/shorts/cutout/assets/actors.png) supplies the guard, passenger, trunk and signal arm. The glove and flag share one cutout. The shoulder is hidden underneath the coat. The nearer trunk covers a little of the distant skirt. Reduce the window to phone size and check whether the red signal still clears the railway roof and the passenger.

To stage another scene, start with a painted background free of people in the action area. Match the direction of light and the drawing style across the pieces. Set aside a few percent beyond the crop for tracking. Put the ground contact under a boot, wheel or trunk before adjusting the scale. The layers below run from far to near.

1. Far architecture and horizon, then floor and distant objects.
2. Contact shadows, back row, then the arm that passes behind the coat.
3. Main body, near hand or accessory, then any object between the viewer and actor.

In `parts()`, replace the four source rectangles or load separate transparent files. In `draw()`, change the anchor points, the two layouts and the angle curve. The study raises the arm, allows six degrees of settling, waits and lowers it. A short action usually needs only a preparation, a clear pose and a return. To move a group, put the group transform above its members and stagger just the leading silhouettes. If feet are visible, use a planted gesture, a short stride cycle or a passing foreground obstruction.

### 2 · First Englishman Describes Adventures in Shogunate Japan

| In the reference | What to compare | How to use it |
|---|---|---|
| 02:43–02:50 | A group on a gold ground, maple leaves and panel seams. The framing changes subtly. | Introduce enough of the work for its style and spatial relationships to register. Use the seams to judge camera movement. |
| Around 02:50.5–02:51 | A cut isolates a figure whose arm is already raised. | Enter on a readable pose. Much of the action can happen in the cut. |
| 02:51–02:53.5 | The pointing hand settles slightly downward relative to the tree and torso. A transition follows around 02:54. | Hide the joint at a cuff or fold. Keep the background lines fixed while a small detail finishes the gesture. |

**Reel 00:06–00:12 · [artwork/film.py](../templates/shorts/artwork/film.py)**

The example applies the painting technique to an existing British Library engraving. Look above the carriage at the raised hat near the middle of the close view. The wrist, hand and hat move together. The rail and other passengers give the eye a fixed reference. The gesture and the exposed hatching are editorial additions.

For a painting, work from a high-resolution reproduction that permits alterations. Keep an untouched master. Trace the moving piece against its actual pigment edge, with a little overlap into the sleeve at the pivot. Repair the newly exposed area on a duplicate using adjacent texture at the same scale and grain direction. Extend only what is needed behind the silhouette. Keep panel seams and unrelated brush marks fixed. At the greatest angle, inspect for a second outline and a torn cuff. If the repair would invent a face, lettering or a meaningful hidden detail, use a cut to a closer crop instead.

The demo's `ARM` points have an offset of (150, 300) from the scan origin. `ELBOW` is in the full scan. Replace the mask, repair area, pivot **and** camera windows as a set. The large −15°, +8°, 0° positions make the exercise visible. For a painted pointing hand try a few degrees over about half a second, then settle. Label the result as an animated detail. Keep a static reproduction available for any claim about what the artist depicted.

### 3 · How Ancient Egypt Became a Civilization - The Most Ancient Origins

| In the reference | What to compare | How to use it |
|---|---|---|
| 06:24–06:32 | At a pottery stall, the foreground man in white changes position against the potter and architecture. The clustered pots give a stable reference. | Separate the nearer silhouette. Keep the architecture and repeated small objects fixed. |
| 08:01–08:08 | A lateral reveal brings a seated figure into view, then the shot opens out. The offering stays aligned with the hands. | Use one view transform over the scene. Attach anything held to the same moving piece as the hands. |
| 16:00–16:04 | On a decorated brown field, the NYNETJER plaque enlarges. A tall cartouche, ornaments and bust build above it. A date plate reading 2700 BCE appears below. | Treat the name, emblem and date as separate reveals. The wording here describes the screen. Have Gemini verify a date before reusing it. |
| 16:09–16:15 | One worker’s forearm rises while a man with a mallet makes a smaller lateral movement against the architecture. | Give the action to one person. Make the other movement smaller and offset its timing. |

**Reel 00:12–00:18 · [living-still/film.py](../templates/shorts/living-still/film.py)**

The passenger illustration and a matching empty carriage are still images. The renderer traces the two people from the populated version with polygon masks, then composites the cutouts on the empty carriage. All movement comes from transforms and timed drawing in Python. A one-piece reader mask keeps the newspaper, hands and face together. The window never sways.

| Element | Pivot or position | Initial setting |
|---|---|---|
| Left passenger | Seat at (201, 893) | ±0.87°, 4.7 seconds per cycle, phase 0.04 |
| Reader | Seat at (1450, 890) | ±0.73°, 3.9 seconds per cycle, phase 0.41 |
| Location graphic | Clear window area in landscape, above the faces on a phone | Plaque opens at 27% of the shot, letters at 37%, wheel at 42%, date at 51%. The group closes at 84–96%. |

For a new image, pick two silhouettes with room to move. Make a registered background plate showing what would be behind them. If only a narrow strip will show, repair just that strip on a working copy. Trace masks in the original pixel dimensions. Use a soft edge of about one source pixel as a starting point. Change `LEFT`, `RIGHT`, seats, face anchors and layout scaling together. Inspect the widest swing against a bright and a dark background. Keep the window straight and adjust the shoulders as a unit. A face that stretches or a hand that leaves its prop breaks the effect.

The separate `overlay()` can show a name, seal and date without baking text into the illustration. Use clear space, hold long enough for a cold read, then clear the graphic. For strict preservation of the original scene, use the same camera for plate and figures and repair only the uncovered areas. The exercise deliberately recomposes the two passengers for portrait.

### 4 · The Kaska: The Hittite Nemesis from the North

| In the reference | What to compare | How to use it |
|---|---|---|
| 11:12–11:16 | A tablet at left and a translation with a source identifier at right. Yellow directs attention to selected words. | Pair an object with its identified translation. Label the translator or edition and keep a locator in sight. |
| 11:18–11:26 | Page images appear, followed by a closer view of a highlighted paragraph around 11:22. The passage stays readable before the cut. | Introduce the spread, locate the paragraph, then stop moving and give the viewer time to read. |
| Around 19:51 and 28:14–28:26 | Another yellow passage, then later a relatively stationary green book cover and bibliographic information for Einar von Schuler. | A still cover can identify a publication. Use the relevant page when the claim depends on precise wording. |

**Reel 00:18–00:24 · [evidence/film.py](../templates/shorts/evidence/film.py)**

The exercise reloads the [original scan](../projects/london/assets/trial2.jpg). Find the caption beneath the wheels. The highlight covers the printed **TRIAL-TRIP**. The claim can be as precise as “The caption calls this a trial trip.” See [London records L2 and L4](../projects/london/sources.csv) for the distinction between a trial, a public opening and a later illustration.

For a screenshot, capture the actual page at a useful resolution. Keep its heading, institution, catalogue or page number and surrounding qualification. Record the stable URL, access date, edition, locator, translation and alterations in the register or its notes. Exclude private account details. Keep the original capture separate. If the text remains too small, add a clearly labelled exact transcription or translation beside it. Show omissions honestly. A reconstructed quotation card should identify itself as such.

Choose a destination `window` in frame pixels. In original pixels choose a `detail` rectangle and a smaller `MARK` inside it. Use left, top, right, bottom coordinates. The code fits the whole image, travels to the detail, then tints the paper under the words while preserving black ink. In the six-second study the view settles by 2.88 s and the highlight ends at 3.60 s, leaving 2.40 s for a two-word reading. For a paragraph, read it aloud at a comfortable pace and lengthen the shot as needed. A legible page may need only a still hold. Keep a citation visible even on a tight crop.

## Edit and preview a study

Run from the kit root. For silent previews, use Python with NumPy and Pillow, plus FFmpeg with libx264. A new output name protects earlier renders.

```bash
python3 shorts.py styles
python3 shorts.py new passengers --style living-still
python3 scripts/history_reel.py passengers-wide.mp4 --project passengers --size 480
python3 scripts/history_reel.py passengers-phone.mp4 --project passengers --size 480 --portrait
python3 shorts.py speak passengers
```

1. Pick `cutout`, `artwork`, `living-still` or `evidence`. Edit the copy in `shorts/<slug>/`. The originals stay ready for another project. Replace the demonstration narration with the story.
2. Put new artwork in that copy’s `assets/`. Replace the file paths, geometry and `LABEL` together. Both engraving templates use the kit’s shared `PRINT` path. For a replacement, set `PRINT = HERE / 'assets' / 'scan.png'` after the imports in the copy. Keep the shared scan intact.
3. Use `--style evidence` for a stock study or `--project passengers` for an edited one. Without either switch the preview runs all four in order. The preview defaults to 1080 on the short edge, 24 fps and six seconds per study. Adjust `--seconds`, `--fps` and `--size` as needed. `--clean` omits the study footer while retaining any designed graphic.
4. For an actual Short, use the [voice, captions and QA workflow](shorts.md) followed by [picture approval and export](quality-review.md#final-approval). Run `python3 shorts.py build passengers` when the script and voice are ready. The preview is silent and uses even timing. The Short responds to the recorded lines and adds the channel close.

### Timing and editable controls

[The motion helpers](../nk/cutouts.py) use source and frame pixels. A pose maps a local point into its parent. Positive degrees are clockwise. `parent @ child` applies the child first. Keep every source intact and render each frame from the same original pixels.

```python
from nk.cutouts import ease, pin, sway, lift

# Independent transparent layers. The artist supplies each named point.
body = pin(boot, ground, scale=person_scale)
arm = body @ pin(arm_root, shoulder, -18 * ease(t, .15, .65))
prop = arm @ pin(handle, glove)
arm.draw(frame, sleeve)
prop.draw(frame, flag)
body.draw(frame, coat)
```

```python
# Prepare once. A mask may be a polygon or a matching grayscale image.
back, patch, origin = lift(still, mask, clean, feather=1)
# For every frame, use the same framing for the repaired back and moving detail.
camera.draw(frame, back)
actor = sway(t, seat, degrees=.7, period=4.5, phase=.2)
(camera @ actor @ pin((0, 0), origin)).draw(frame, patch)
```

In each template `draw(size, u, t)` produces the picture. `u` runs from zero to one across the planned action. `t` measures real seconds so a slower dub leaves the sway rate unchanged. `overlay(canvas, u)` uses the kit’s design units. [Study.setup](../nk/history.py) maps the first picture, the next three line starts and the end to 0, .25, .5, .75 and 1. To change line count, supply one increasing key per line plus the end key. For three lines, replace the setup binding with this function.

```python
def setup(timings, duration):
    study.setup(timings, duration, keys=(0, .35, .68, 1))
```

For `evidence`, also revise the template’s `QA_STILL` interval to match the actual reading hold. Preserve the existing `frame` and `SHEET` bindings. Review the final dub because the cue positions follow speech. A preview cannot verify final duration.

## Use one shot in a long film

The studio accepts these scenes as picture-only inserts. For a new 30 fps project, the following example creates a six-second sequence. For an existing project, use its slug and frame rate and skip the first command. Use `--project` instead of `--style` to select your own edited study.

```bash
python3 studio.py new harbour
python3 scripts/history_reel.py insert.mp4 --style artwork --clean --seconds 6 --fps 30
python3 scripts/plates.py harbour print insert.mp4 --start 0 --seconds 6
```

For a standalone six-second example, set `duration` to 6 and use this `shots` array in `projects/harbour/film.json`.

```json
[{"at":0,"kind":"footage","plate":"print","frame":{"mode":"contain"}}]
```

Watch the insert in context at full speed.

## Final viewing checks

- **Motion.** Step through the widest pose. Look for a sliding foot, a doubled outline, a moving wall, a floating prop or a revealed blank edge.
- **Framing.** Recompose wide and tall versions separately. Check silhouettes, full movement paths, title with phone controls in mind.
- **Honesty.** Distinguish a reconstruction, a modified work and the actual record.
- **Pacing.** Try the shot muted, then with the narration. Hold a source long enough for someone seeing it for the first time. Let a convincing still remain still.
