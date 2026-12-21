# Open a real object and show it working

[Hear and watch the 35-second example](cutaway-demo.mp4) · [Template](../templates/shorts/cutaway/film.py) · [Its dossier](../templates/shorts/cutaway/dossier.md) · [Smallest example](examples/cutaway-engine.py)

![A hand pump from the handle to the valve 27 metres below, in one drawing](cutaway-pump.jpg)

One drawing holds the whole object at its true size in metres. A camera moves from the outside to the smallest part that matters, and one number drives everything that moves. The viewer can see that the valve belongs to the pump, that the pump belongs to the well, and that a hand on the handle causes all of it.

The demo was narrated with a draft voice that the kit no longer includes. A finished film uses the channel's Fish Audio voice.

## Use it when

- The film answers "how does this thing work?" about **one specific object**: a pump, lock, clock, engine, lighthouse lens, lift, loom, toilet, vault, bridge, ship.
- The important part is hidden: behind a wall, under the ground, inside a casing.
- Size is part of the surprise: something huge depends on something tiny, or the working part is far from the part people touch.

Choose something else when the subject is an event, a person or an argument, when nothing inside moves or flows, or when a photo of the open object already explains it. If turning the object is the explanation, see [3D](visual-portfolio.md#e-3d-when-depth-is-the-point-nkthree_dpy). If you only need one labelled picture, draw a still and skip the camera.

## Start

```bash
python3 shorts.py new harbour-crane --style cutaway
python3 scripts/review.py preflight harbour-crane --project --portrait
python3 scripts/history_reel.py crane.mp4 --project harbour-crane --portrait --size 480   # silent draft, about a minute
python3 shorts.py build harbour-crane
```

## Method

1. **Write the one sentence the viewer should leave with.** "The pump isn't the part you touch." Everything that does not serve it stays out.
2. **Fill in `dossier.md` before drawing.** Dimensions in metres, the order of events in one cycle, what is uncertain, what you invented. The geometry, motion, labels and narration all come from here, so an error costs minutes now and a re-render later.
3. **Fix the geometry as named numbers** at the top of `film.py`, with the dossier section beside them. `y` points up, `1.0` is one metre. Put the origin somewhere the machine cares about: the shaft, the rail, the ground.
4. **Choose the one number that drives the machine**: strokes made, turns of the wheel, water level, key depth. Write `motion(n)` so that every position, angle, valve and litre comes from it. Never add to a running total between frames. Frames are drawn in any order.
5. **Run `verify()` on the mechanism** before drawing it. It names a rod that changes length, a joint that opens or a stroke that overshoots. `person()` refuses to draw a hand that can't reach its grip.
6. **Draw in three layers.**

| Layer | Holds | Cost |
|---|---|---|
| `@scene.still()` | Ground, walls, casings, distant scenery. `front=True` makes a cover that can fade off | Once per zoom level |
| `@scene.piece(name, box)` | A rigid part in its own metres: wheel, piston, valve, handle | Once, then moved with `p.place(name, x, y, turn)` |
| `@scene.live` | Water, ropes, long rods, people, placement | Every frame |

7. **Add detail by distance.** `p.zoom` is design units per metre. Draw threads and bolts only when `p.zoom` is in the hundreds. `p.thick(metres, units)` keeps a thin pipe visible from far away.
8. **Plan the camera as stops.** Closed object, whole system, working part, back to where the result shows. `Route` pulls back, travels and pushes in by itself, so the viewer never loses the connection.
9. **Match each stroke to a spoken line.** `KEYS` says where each line starts. `Track` holds still between equal values, so the piston rises while the narrator says it rises, in every dub.
10. **Look at the extremes**, then at the encoded film. The review cues in `review.json` are set to the moments where assemblies usually break.

## Choosing the driver

| Object | One number | Helpers |
|---|---|---|
| Pump, engine, sewing machine | Turns or strokes | `crank_slider`, `two_bone` |
| Clock, gearbox, winch | Turns of the slowest wheel. Others follow by tooth count | `gear` |
| Lock, catch, ballpoint pen | Depth of the key or button | `spring`, `Track` |
| Canal lock, cistern, siphon, dry dock | Volume of water moved | `p.flow`, level = volume ÷ area |
| Lift, crane, drawbridge | Height or angle. The counterweight is computed from it | `two_bone`, `arc` |

Show speed honestly. If the close view is slower than life, say so on screen. If two parts need different speeds to be readable, say that too.

## Look

`LOOK = "ink"` is pen and wash on cream paper. `LOOK = "blueprint"` is light ink on dark blue. Both come from the same drawing. Define another with `X.Look(paper=..., ink=..., accent=...)` to match the film's subject and period. Two cutaway films in a row should not look alike.

Cut faces follow drafting habit: the slice itself gets the heaviest line and a hatch for its material (`castiron`, `steel`, `brass`, `timber`, `concrete`, `rock` and others in `CUTS`). Whatever stands behind the slice is drawn flat and lighter. If water passes between two ribs, draw the ribs behind the cut, or the picture says the way is blocked.

## Honesty

- Numbers on screen are read from `motion()`, not typed in to match.
- A drawing to scale makes a claim. Mark in the dossier what was widened for visibility, simplified or invented, and say so in the description.
- Name a maker and model only when the dossier has that model's dimensions.
- People, place and weather around the object are a composition. Say so if the film names a real place and date.

## Faults found while building the example

| What went wrong | How to catch it |
|---|---|
| The far hand stopped 5 cm short of the handle at the top of the stroke | `person()` raises an error. Solve the stance over the whole stroke |
| Solid walls drawn where water has to pass through the piston | Follow one drop from entry to exit with a finger |
| The bucket filled faster than the litre counter | Compute the level from the same litres |
| Labels hid under the Shorts buttons on the right | Put the object left of centre, or the labels on its left. QA reports it |
| A two-second hold read as a frozen film | Let the camera creep during a hold |
| A pipe turned into a black line at full view | `p.thick()` and a hairline outline when `p.zoom` is low |

## In a long film

Landscape works from the same file. Render a picture-only insert and import it:

```bash
python3 scripts/history_reel.py pump.mp4 --project harbour-crane --clean --seconds 24 --fps 30
python3 scripts/plates.py voyage pump pump.mp4 --start 0 --seconds 24
```

The insert runs evenly through the film's 0 to 1 clock. Adjust the camera stops and `Track` to the long film's narration before rendering.

## Time and size

The 35-second example took about 3 minutes from script to checked export at 1080 × 1920 on 2 CPU cores, with no GPU. A 480-wide draft took 80 seconds. Holds are cheap. Long camera flights cost the most, because each zoom level is inked the first time it appears.

## Where the idea comes from

The method was worked out by studying *Living Cutaways*, an interactive gallery of cross-sections opened by the channel owner as a Claude artifact. The kit's code, pump scene, figures, text and palettes were written for this edition. Nothing was copied from that gallery.
