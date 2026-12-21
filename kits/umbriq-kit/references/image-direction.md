# How to direct a generated still

**When the title connects fiction and reality, build the entire episode around the comparison.** Follow [Cinema and history](cinema.md) before outlining. Open inside a choice the audience remembers. Let the real story answer it, then return to the film with a new interpretation at each major turn. Review the full [visual portfolio](visual-portfolio.md#plan-and-build-the-action) before choosing shots. Use press images for specific commentary and develop original characters, settings and actions for ideas beyond the frame. Stage a visible action on the decisive word in each sequence. The owner handles attribution after delivery. This direction takes priority over older chronological examples and source-heavy templates for crossover films.

Start with **what the viewer should be able to tell without the caption**. If an original painting or a real record already gives that answer, show it. For an illustrated reconstruction, choose the viewpoint and physical process that make the idea visible. Flow supplies a still. The kit handles motion, typography and exact measurements locally.

## One problem, two pictures

Imagine a tower on a beach that keeps getting smaller. A prompt such as *epic cinematic lighthouse, dramatic lighting, ultra-detailed, 8K masterpiece* leaves the central decision open. A beautiful sunset could satisfy it while hiding the lost land.

| Decision | [Print seen from above](examples/coast-print.json) | [Model seen from the water](examples/coast-model.json) |
|---|---|---|
| What reveals erosion? | Footprints end at a torn edge. Three exposed roots hang against blue water. | A print is sliced in half. Sand grains lie on the glass below. |
| Where does the eye go? | The path runs from a pale tower to the darkest edge. | The near bank cuts across the view. The small tower stays legible uphill. |
| How is it made? | Two flat inks and a sliver of bare paper for foam. | Packed sand, a painted wooden tower and frosted glass. |
| What can move? | Hold the tower, move a separate line of foam. | Keep the model still and move the viewpoint slightly if depth was built. |

Both are invented visual explanations. Neither claims to reproduce a particular photograph, path or scale. Choose the print to explain the route in a glance. Choose the cutaway to reveal the missing material. If actual distance is the point, draw it to scale from Gemini's approved figures in the editor.

## Five decisions before generation

1. **Choose a single visible relationship.** Who acts on what, and what changes as a result? A rope sinks into a wet bundle where it bears weight. A cashier's fingers still pin the ticket the passenger is trying to take. Give an empty scene an equally clear physical clue. Delete details that obscure this relationship.
2. **Stand somewhere.** Name the crop, viewing height, near obstruction, subject size and space for the next edit. A view through a hatch can express confinement. A broadside drawing can explain rigging. Request a lens only when it changes what the viewer can see. Set the actual ratio in the UI as well.
3. **Describe how the image is made.** Choose a material, tool or capture method and one consequence for edges, marks, contrast or colour. In a cut-paper scene the overlapping edge casts a short contact shadow. In a line engraving the spacing of cuts can describe curvature. For a photograph give the available light, action and camera position. Do not automatically add grain, amber haze, distressed paper, perfect symmetry, shallow focus, glamour skin or a dramatic sky.
4. **Give constraints a visible form.** Say “the left quarter is uninterrupted wall for the route overlay” or “only the window side of the coat catches light.” Keep essential exclusions short. Compare descriptions of the desired surface with the actual result. Generic praise and lengthy negatives cannot define the picture. A deliberate polished look is fine when the subject calls for it.
5. **Assign a job to each reference.** Use the minimum set. A clean figure can carry identity, another image can supply a sleeve seam and an ink sample can guide line weight. State which properties travel and which stay behind. Avoid conflicting camera positions or light directions. Keep one approved look within a sequence. Change what happens, the crop or the viewer's distance for a new shot. Reconsider the medium for the next film.

For people, specify viewpoint and **their own** left and right. A distinct silhouette or working gesture is more useful than a generalized request for realism. Vary stance, gaze and task across a crowd. Avoid inserting arbitrary grime, facial asymmetry or cultural stereotypes as signals of authenticity.

## Use the production queue

From the kit root, these commands prepare independent examples. Use [the dispatch and return steps](team-workflow.md#make-dispatch-and-reuse-a-job) for a live service. Send only work needed for the current shot.

```bash
python3 scripts/team.py make art-direction references/examples/look.txt
python3 scripts/team.py make art references/examples/coast-print.json
python3 scripts/team.py make art references/examples/coast-model.json
```

Give Gemini the story problem, measured hold, crop and motion constraints. It proposes two short treatments and one structured brief. Codex selects a direction before requesting a set. Save the chosen object from the accepted job's `result` as a JSON file. Adapt it for the actual shot. The supplied examples are ready to compile and demonstrate different decisions. They are not recurring channel presets.

Use **Flow still-image mode**. For a JSON brief, the tool checks the aspect, fields and named attachments. It turns the choices into plain language in `prompt.txt`. The intended reading in `firstRead` stays in the local job record. The media ID and reply format stay outside the image prompt. Plain text briefs still work. Stacks of familiar style tags and long negative lists produce editorial suggestions only. A returned image with an unexpected aspect produces a crop warning. File acceptance records the download. It cannot approve the art.

For a brief containing `"references": {"coat.png": "the coat cut and sleeve seam only.", "line.png": "line weight only."}`, append `--attach work/coat.png work/line.png`. Supply these same files to Flow in the recorded order. Never send an entire archive.

## Judge a frame and fix one thing

```bash
python3 scripts/team.py make art-check references/examples/blind-read.txt --attach work/study.png
python3 scripts/team.py make art references/examples/coast-edit.json --attach work/study.png
```

1. Look at the image with titles hidden at phone size, then at full size. Give Gemini the image and neutral question alone. Compare its first reading to `firstRead`. If viewers notice the distant tower but miss the missing path, move or simplify the point of contact. If the artistic choice works and only a detail fails, keep that choice.
2. Inspect the joins and causes. Follow load-bearing hands to the correct shoulder, contact shadows to objects, repeated faces in crowds and reflections to light sources. Check the matte on light and dark grounds. Compare the key frame with a neighboring shot for scale, edge treatment and continuity. Apply [the motion and anatomy checks](quality-review.md) as well.
3. Make one local change. The [edit example](examples/coast-edit.json) asks for lighter hatching on the tower and names the geometry, colours and crop to keep. Compare at the same size. If the second version changes more than requested, use the first and fix the isolated element locally, change framing or choose a clearer source.
4. Audit the sequence. Hide the titles on three widely separated shots. Can the viewer identify the action and the place? Are all three staged as the same centred portrait? Keep meaningful continuity. Reject repeated staging that flattens different events. Record one useful change with the chosen image so it can be reused across dubs.

### History-specific choices

| Use | What to ask for |
|---|---|
| Cutout | Separate the person, prop and empty stage. Specify the planted foot, occupied shoulder, thumb orientation and clearance through the full arc. Match the existing light. Request a plain backing if alpha is unavailable. |
| Existing artwork | Keep the original intact. Make masks locally. A generated repair behind a moving figure belongs on a separate reconstruction layer. Preserve the original reading hold. |
| Living still | Stage depth and occlusion explicitly. Separate a nearby sleeve from a distant crowd. Give the figure space to move. Use the local motion tools. |
| Source on screen | Use the actual page, map or photograph. Place exact labels in the editor. Never generate a substitute quotation, facsimile or historical record. Gemini handles any provenance or factual question. |

## A still that moves: Flow video from an ingredient (Omni 1.2 Flash)

Google Flow can turn an approved still into a short video clip. In Flow, choose video, select **Omni 1.2 Flash**, add the still as an **ingredient**, and describe one movement. The clip starts from that picture, so it cuts cleanly against the still and its neighbours.

Choose generated motion, local animation or a combination according to the action. Flow can carry a character performance, a crowd crossing a gate, a sandstorm obscuring a route or a succession of related shots. Use as many clips as the story needs, including adjacent shots. Choose duration around the action. The one-still input applies to each individual motion job.

Plan difficult contacts and moving mechanisms early. Use rigs, tracking, compositing or local rendering to correct unstable detail. Keep typography readable. Distinguish reconstructions from evidence. Review changed shots within the [review and render budget](quality-review.md#review-and-render-budget).

**How:**

1. Start from a still that is already accepted (the `art` job) and fits the shot's crop.
2. Prepare the job: `python3 scripts/team.py make motion work/move.md --attach work/still.png`. The brief names one movement, its direction and speed, what must not move (framing, figures' anatomy, buildings), the length in seconds, and no new objects. `team.py` takes exactly one still as the ingredient.
3. In Flow: video, Omni 1.2 Flash, the still as the ingredient, the text of `prompt.txt`. Download the clip into the job's `returns/`, then `team.py accept`.
4. Watch it frame by frame at full size: morphing, extra limbs, sliding feet, melting edges, flicker, things appearing. Trim to the clean stretch. Throw away the clip's own sound; the kit's mix supplies sound.
5. If the result fails, revise the staging or build an original scene locally. Record the route that worked.

## What the research supports

- [Exploring Language Patterns of Prompts and Their Impact on Visual Diversity](https://arxiv.org/abs/2504.14125) reports an association between similar prompt language and similar images in a large Civitai dataset. It is observational. It does not establish a universal set of bad words or predict Flow's output.
- [Characterizing the Aesthetic Defaults of Generative Image Models](https://louvresae.github.io/) examines recognizable default looks across models, even with neutral prompts. That motivates specifying an image-making process and testing a different treatment for the same beat.
- [Google's image prompting guide](https://blog.google/products-and-platforms/products/gemini/prompting-tips-nano-banana-pro/) describes scene, action, composition and lighting controls. [Flow's image help](https://support.google.com/flow/answer/16729550?hl=en) explains how to assign reference roles and use uncluttered subject images.
- [OpenAI's image prompting guide](https://developers.openai.com/api/docs/guides/image-prompting) describes separating edits from properties that must stay fixed. The kit uses that technique as a prompt-writing pattern. The selected service still determines what it can preserve.

The two-treatment comparison, first-reading test and wording warnings are editorial choices in this kit. They do not classify an image's origin or guarantee a particular aesthetic.
