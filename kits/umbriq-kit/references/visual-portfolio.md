# Visual portfolio: ways to show an idea

**When the title connects fiction and reality, build the entire episode around the comparison.** Follow [Cinema and history](cinema.md) before outlining. Open inside a choice the audience remembers. Let the real story answer it, then return to the film with a new interpretation at each major turn. Review the full [visual portfolio](visual-portfolio.md#plan-and-build-the-action) before choosing shots. Use press images for specific commentary and develop original characters, settings and actions for ideas beyond the frame. Stage a visible action on the decisive word in each sequence. The owner handles attribution after delivery. This direction takes priority over older chronological examples and source-heavy templates for crossover films.

## Plan and build the action

For Shorts, long films, adaptations and film essays, scan sections A through H before committing to a style. Consider the whole range of animation, graphics, compositing and effects. Combine or invent techniques as needed. There is no quota, ceiling, fixed style mix or required percentage of generated footage.

1. **Start with the change.** For each major turn, name the subject, starting state, action on a spoken cue and visible consequence. Choose a technique and an asset source. Add these details to the shot board already in use.
2. **Separate the reference from the idea.** A press image can show the exact expression under discussion. An original scene can show what the decision costs a witness, worker, soldier or household. When a particular character or scene is unavailable, keep the theme and invent the person, silhouette, costume, props, setting, blocking and outcome. Avoid lookalikes, signature designs and recreating a film shot. Distinguish imagined scenes from evidence.
3. **Make the art.** For missing material, commission the most useful original frame in Google Flow when available. For articulated work, request an unobstructed figure with readable joints, a clean background, independent props and foreground cover as needed. Use separate art jobs for separate assets. Check Flow status first. If disconnected, check the authorized signed-in browser and try the creation interface. Respect applicable credit approvals. A prepared prompt alone is not a generated asset. If generation is unavailable, draw or model the scene locally and keep the action.
4. **Animate the consequence.** Consider a rig for contact, a moving map for geography, a cutaway for hidden mechanics, simulation for changing conditions and generated performance for natural motion. Anchor feet, track grip points, check overlap and restore the background behind moving parts. See [Flow video](image-direction.md#a-still-that-moves-flow-video-from-an-ingredient-omni-12-flash).
5. **Test before scaling up.** Render the hardest passage at draft size and watch it muted. Can a viewer tell what changed and why? If a sequence relies on camera drift, dissolves or captions to imply action, stage the action itself. Deliberate stillness can hold a face, allow reading or give a loss time to land. Revisit repeated compositions across the board. Report what was actually generated, animated and used.

### From desert fiction to a historical siege

For an essay about Dune, show how an order affects an ordinary desert community. Start with a [new desert courier](examples/desert-courier.json). On “order” she stops pouring, ties off a clay water vessel and passes it to a departing column. The bowl below stays empty. Cut on its circular rim to an illustrated farmer’s grain basket. On “spring” the last seed passes through the farmer’s fingers. Reveal an empty terrace from above. These are invented illustrations of scarcity.

To stage a struggle over authority, build a palace from a clean background, separate doors, two original historical figures and a movable seal. On “obey” a clerk moves the seal from one decree to the other. Match the seal to a map marker as an army changes direction. Wind, banners and dust can show the direction of travel. Hold on the abandoned decree.

Prepare the first example with `python scripts/team.py make art references/examples/desert-courier.json`. Dispatch it using [the team workflow](team-workflow.md), inspect the returned art and prepare the other layers.

How to use it:
- For each line of narration, ask "what would the viewer need to *see* to believe this?" The answer picks the approach.
- Prefer the approach where the picture *is* the argument (a route that is visibly longer, a percentage that visibly shrinks) over one where the picture decorates the words.
- Keep screen geography and recurring visual cues legible as techniques change.
- Use `nk/explain.py` for maps, comparisons and source cards, `nk/three_d.py` for spatial explanations and `nk/cutouts.py` for layered artwork and source details. [The Shorts guide](shorts.md) lists all twelve editable styles, including the five earlier approaches that scored highest in review.

Sections A–E draw on the kit’s earlier films and on titles, chapters, descriptions and transcripts from Military History Visualized and Cappy Army. The earlier review had no playable frames. Section F draws on timestamped frame comparisons from four uploaded films. The studies use new illustrations and a library engraving. The reference films remain outside the kit. Section G comes from building a working cross-section for this edition.

**[F. Staging history with still images](#f-staging-history-with-still-images)** · [24-second reel](umbriq-history-reel.mp4) · [Shot notes, timecodes and editing guide](history-scenes.md)

![Railway studies showing a guard with a flag, an animated engraving, two passengers and a highlighted caption](history-scenes.jpg)

---

## A. Maps that move

**A1. Route or advance arrow** (`E.advance`, `E.smooth`)
A thick arrow that grows along a path while the narrator describes the movement. It tapers at the tail and points with a clear head.
- Helps: journeys, campaigns, supply lines, migrations, trade routes, anything where "longer / shorter / around / through" is the point.
- Not when: the order of events matters more than the geography (use a timeline), or there are more than three moving arrows at once.
- Tricks: grow the arrow at speaking pace, so it arrives when the narrator says where it arrives. Use colour for side, not for decoration. Smooth hand-placed points rather than following coastlines exactly.

**A2. Front line that moves** (`E.front`)
A line with small teeth showing which way each side faces, morphing from one position to the next.
- Helps: battles, territorial change, wildfire or flood extent, the edge of anything that spreads.
- Tricks: keep the earlier front as a faint ghost so the change is visible after the move.

**A3. Unit markers** (`E.counter`)
Simple framed symbols (crossed lines for infantry, an oval for armour, a dot for artillery) with a size mark above, following the public map-symbol convention.
- Helps: who was where, how much was facing what, order of battle.
- Not when: the audience needs pictures of the equipment more than its position.
- Tricks: say on screen what one marker stands for the first time. Use the enemy diamond frame and a different fill for the other side. Count markers rather than writing numbers when the count is small.

**A4. Nested zoom** (`E.lerp_view`, `E.zoom_frame`)
Start at the whole region, then push in to the sector, then the position, each time drawing the box that shows where the closer view came from.
- Helps: long explanations that move from strategy to tactics ("the front was 500 km wide; this corps held 25 km; this regiment held 4"), giving scale.
- Tricks: name the scale at each level in a small label. Come back out at the end of the chapter so the viewer re-anchors.

**A5. Places and labels** (`E.place`)
Dots with names, a square for capitals, labels kept to the right unless the edge is near.
- Tricks: label only what the narration names. Spell place names as the period's sources do, and put modern names in brackets once when they differ.

Map data: `assets/geo/ne_110m_land.geojson` (Natural Earth, public domain) is in the kit. For close-ups, add a finer Natural Earth file or a public-domain historical map to the film's `assets/` and log it.

---

## B. Numbers that compare

**B1. Then vs now bars with the change** (`E.compare_bars`)
Paired bars per item, growing in, then the percentage change.
- Helps: reorganisations, budgets, before/after, "the factory makes 14 a year but lost 43".
- Tricks: each row on its own scale when the items differ in kind (men vs guns), shared scale when they are the same kind. Round the way the source does and say "about".

**B2. Delta table** (`E.delta_table`)
A small table that fills row by row, with the change in its own column.
- Helps: three to six items where the exact numbers matter. More rows than that belongs in the description.

**B3. Countable icons** (`E.tally`)
One icon per thing, appearing, then the lost ones turning a different colour.
- Helps: numbers under about 200 that the viewer should *feel* (43 of 140 aircraft lost).
- Not when: the numbers are in thousands; use bars.

**B4. Counters read from the thing itself**
A number that ticks as a route grows or a simulation runs, read from the same value that drives the picture (the explainer template's kilometre counter, the ants share bar). Never a number typed in to match.

---

## C. Sources on screen

**C1. Archival photo with a slow move** (`E.treat`, `E.photo`)
A still that pushes in and drifts toward what the narration names, under one consistent treatment (greyscale, sepia or a duotone) so photos from different archives read as one story.
- Tricks: move toward the detail being described; stop before about 1.35x unless the source is much larger than the frame.

**C2. Callout on a picture** (`E.callout`)
A ring round the detail, a leader line that draws itself, a label of a few words.
- Helps: satellite photos, aircraft on a runway, a part of a machine, a face in a crowd photo.
- Tricks: one callout at a time, timed to the noun in the narration.

**C3. Quoted source card** (`E.quote`)
The exact words, who wrote them and where, appearing at the narrator's reading pace.
- Helps: when the argument rests on what a document or expert says. Long narrated videos lean on this heavily: the narrator reads a study's sentence, then explains it.
- Tricks: quote exactly; mark cuts with … and additions with [brackets].

**C4. Document highlight** (`E.highlight`)
A marker sweep over the line being read on a scanned page, report or table.

- Tricks: keep clips short (2 to 6 s) under narration; the clip illustrates, the narration carries the claim. Don't loop the same clip within a chapter.


---

## D. Structure for long narration

**D1. Chapters** (`E.chapter_card`)
Long videos in this genre are built as 6 to 14 chapters of 1 to 3 minutes, each with a plain title, and the chapter list goes in the description. In picture, a small slide-in marker, never a full-screen title card.

**D2. The question hook and the pivot**
Open on a surprising fact or contradiction in the first 15 to 20 seconds ("Russia builds more jets than before the war, yet is losing them faster than ever. What changed?"). Return to the question with a spoken pivot ("So why did they attack anyway?") at chapter ends to pull the viewer into the next chapter.

**D3. The expert's frame**
Introduce the people who study the subject, read their finding, then explain it in plain words with the visual. It moves authority from the narrator to the sources and makes the description's source list part of the film.

**D4. Timeline strip** (`E.timeline`)
Dated events along a line with a marker that travels.
- Helps: when "first this, then that" is the explanation; at the end of a chapter to recap.

**D5. Hedge on screen as well as aloud**
When a number is one side's claim ("their own number, so take it with a grain of salt"), say so in the label too ("claimed by …").

---

## E. 3D, when depth is the point (`nk/three_d.py`)

Use 3D when a change of viewpoint or real depth *is* the explanation, not to make a flat idea look expensive.
- Helps: orbits and lighting (Moon phases, seasons, eclipses), the hidden side of an object, line of sight and terrain, how parts fit together.
- Not when: a top-down map or a side diagram says it more clearly; most history and data stories are 2D.
- Software 3D (`lit_sphere`, `draw_mesh`, `line3d`, `Camera.orbit`, `Camera.lerp`) renders on a CPU with the rest of the Short. The `three-d` template shows one scene from two cameras at once. For heavy scenes (many objects, textures, soft shadows) the Three.js path in `studio.py new <slug> --webgl --vertical` may suit better; choose per video.
- Say "not to scale" on screen when it isn't.

---

## F. Staging history with still images

**4.2 viewing note.** The original flag shot is now a [known failure exercise](quality-review.md). Watch where the guard's sleeve begins and compare it to the hand. Codex inspects the assembled extremes and the final encoded frames on all four styles.

What does the audience need from the shot? Follow one action, notice a gesture, feel a room in motion, or check the words for themselves. The same engraving can serve two of those purposes. The wave at 00:06 in [the reel](umbriq-history-reel.mp4) is an interpretation. At 00:18, viewers get to read the original caption.

| Aim | Starting material | Move | Keep still | Template |
|---|---|---|---|---|
| Show who acts and where | Painted set and transparent pieces | A joint, its prop or one group crossing another | Horizon, contact points and resting props | [cutout](../templates/shorts/cutout/film.py) |
| Direct attention inside a painting | Intact reproduction and working copy | One small, plausible gesture | Brushwork, other faces, frame and seams | [artwork](../templates/shorts/artwork/film.py) |
| Give an illustrated scene duration | Still, masks and matching empty background | Two figures at different rates, then a timed graphic | Architecture, faces within each mask, straight edges | [living-still](../templates/shorts/living-still/film.py) |
| Let the viewer check a claim | Scan, catalogue entry or screenshot | Full item to relevant detail, then one mark | Original pixels, locator and final reading position | [evidence](../templates/shorts/evidence/film.py) |

### F1. Stage a cutout scene

In *The Rise of the Musketeer*, a rider crossing a rank explains depth with a single overlap. In a workshop, a table and helmet frame the action while the forge flickers. Start with a level floor and a quiet area of sky or wall behind the moving silhouette. Build far to near. Scale the distant people down and place their feet higher. A small shadow belongs to its owner. Put a crate or table partly over a hem to seat the figure in the scene.

Try the guard in the first six seconds of the reel. Follow the planted boots, then the glove. The arm turns behind the coat and carries the flag. Remove the camera move during a rehearsal. If the intention disappears, strengthen the pose or change the overlap.

### F2. Animate a detail inside a historical work

The Japan film cuts from a painted group to a closer figure already pointing. The small settling motion is enough. Show the work in context, cut in on an existing pose, then rotate a traced hand or sleeve around a joint. Let the grain, folds and contours rotate with the piece. Repair only the exposed sliver on a working copy. Keep a separate untouched original.

The railway print demonstrates this with a raised hat. Label the intervention. If the claim depends on whether someone pointed or waved, use the original as evidence and identify any reconstruction separately.

### F3. Give still figures and graphics separate timing

In the Egypt reference, a foreground body moves relative to a fixed stall. Another sequence builds a name, an emblem and a date in steps. Use a seat or hip as a pivot. Keep a held object and its hands together. Let one person reach the turn while the other is mid-sway. Run the graphic on the relevant spoken names and dates. It can clear the picture while the room continues to breathe.

For the carriage study, cover the title with your hand and compare the heads against the window. Then watch the plaque, wheel and date. Each should remain readable without pulling either passenger out of position.

### F4. Put the source in the viewer’s hands

The Kaska film moves between an object, a translation and actual pages. A cover and bibliography can stay almost still while the narrator identifies a scholar. Choose the source that lets the audience check this particular sentence. Start wide enough to establish the item. Reframe once, stop, and mark only the relevant words. Leave the qualifier and enough neighbouring text to preserve meaning.

In the fourth study the caption calls this a trial trip. The engraving by itself cannot establish exactly when the journey took place. Keep a citation in view. Mark a transcription or translation explicitly. If the line is already large and legible, skip the move.

[Use the four templates](history-scenes.md) for detailed timecodes, source preparation, two aspect ratios, motion controls, reading holds and studio integration. The earlier [source tools](#c-sources-on-screen) remain useful for simpler photo moves and quote cards.

---

## G. Opening a real object (`nk/cutaway.py`)

**When a film explains how one specific object works, look here first.** [35-second example](cutaway-demo.mp4) · [Guide](cutaway.md) · [Template](../templates/shorts/cutaway/film.py)

![A hand pump from the handle to the valve 27 metres below, in one drawing](cutaway-pump.jpg)

| Aim | Move | Keep true | Use |
|---|---|---|---|
| Connect the part people touch to the part that works | One drawing in metres. Pull back, travel, push in | Lengths and positions at every zoom | `Scene`, `Route` |
| Show cause and effect | One number drives every part | Rods keep their length, the right valve opens | `motion()`, `verify()` |
| Show what is inside | Meet the closed object, then fade its cover | The cut plane and the material of each cut face | `still(front=True)`, `p.cut()` |
| Make an amount visible | Level, flow and counter from the same value | Volume ÷ area | `p.flow()` |
| Give scale | A person at work and a scale bar that follows the zoom | Real heights | `person()`, `scale_bar()` |

- Helps: pumps, locks, clocks, engines, lifts, bridges, ships, wells, instruments, buildings with machinery.
- Not when: the subject is an event or an argument, nothing inside moves, or a photo of the opened object already explains it.
- Tricks: research the dimensions first. Let one part move per spoken line. Say "slow motion" on screen when it is. Keep labels clear of the Shorts buttons on the right.
- Looks: pen and wash, blueprint, or your own palette from the same drawing. Change it between films.

---

## H. Ideas to try (not yet built)

- A "paper map on a desk" look: Natural Earth land printed on paper texture (`nk/paper.py`) with pencil arrows.
- Satellite-photo-style views built from public Landsat or Sentinel imagery, with callouts.
- Silhouette comparisons to scale (aircraft, ships, buildings) on a shared ground line.
- Animated order-of-battle tree that folds and unfolds.
- Split screen: map on top, the same moment as a photo or chart below (fits 9:16 well).

---

## Finding the image

For film commentary seek studio publicity stills, posters, frame captures and actor photographs through Google Images and press galleries. Fan galleries can help locate a moment. Choose the shot that changes how the viewer reads the scene.
