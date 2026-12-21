# Use only the tools the production needs

The editorial guides can be used in a video editor, design program, compositor, animation package or a custom pipeline. None depends on the JavaScript stage. The following commands are for the supplied studio.

## A blank project

`python3 studio.py new voyage` creates an empty `film.json` with no shots and a null duration. The layout and FPS are editable. The blank stage draws a local still or imported sequence. Draw any other material in its own language in `scene.js`. A single timeline entry starting at zero is valid for an entire film.

The included film renderer uses a browser internally. With `canvasOnly` true it needs only Canvas 2D and skips WebGL initialization. With it false, `paint()` and the Three.js helpers can be used. Other tools can still be used upstream. A Blender render, custom animation, film clip or performance recording can all come in through the same local frame importer. It does not generate missing footage.

## Import a performance or a finished sequence

For a local file, import a selected interval into a project. The example names and times here are syntax demonstrations. The film can be any duration.

```bash
python3 scripts/plates.py voyage reading /path/to/reading.mp4 --start 2 --seconds 12
```

The importer creates numbered, full-resolution JPEGs at the project frame rate under `assets/reading`, with a `plate.json` describing start, count and origin. It takes picture only, never changes the source, refuses an existing name and rejects a short import. Set the project FPS first. For very long films a conventional editor or direct FFmpeg cut is more efficient. For transparent layers, grading, HDR or lossless imagery work upstream and composite before this JPEG stage.

For this example set `duration` to 12, set a real title and include only the following array under `shots`.

```json
[{"at":0,"kind":"footage","plate":"reading","frame":{"mode":"contain"}}]
```

Set `voice` to the approved matching narration or `masterMix` to an aligned full soundtrack. For a complete stereo recording from this example, extract the matching interval and check the result.

```bash
ffmpeg -i /path/to/reading.mp4 -ss 2 -t 12 -vn -ac 2 -ar 48000 -c:a pcm_s24le projects/voyage/recording.wav
```

Use `"masterMix":"recording.wav"`. The blank scene adds no automatic overlays.

For a still, supply `"images":{"sheet":"original.jpg"}` and one timeline entry `{"at":0,"kind":"still","image":"sheet","fit":"contain"}`. The original belongs in the project's `assets/` folder. The image holds until the end or the following entry. Check the appearance of unused margins. A deliberate custom composition may suit it better.

## Second-choice assembly: MLT or Blender

The first choice for putting a film together is the kit's own assembly: `shorts.py build` for the Python engine, `studio.py build` or `finish` for the studio. Both call FFmpeg directly, mix sound with the channel rules and run QA. Reach for one of the two tools below only when the film needs something that assembly does not do well. Neither is bundled.

| | MLT (`melt`) | Blender (Video Sequencer) |
| --- | --- | --- |
| What it is | The open-source editing engine behind Shotcut and Kdenlive, driven from the command line with an MLT XML project | Blender's built-in sequencer, scripted with Python (`bpy`) and rendered without a screen (`blender -b`) |
| Pick it when | The film is an edit of many clips, stills, footage plates and inserts: several tracks, dissolves and wipes, picture in picture, keyframed moves, titles over picture, or the owner wants to fine-tune the cut by hand | The film's key material is 3D made in Blender (modelling, real lighting, physics), and the 3D scenes should sit on the same timeline as the other shots |
| Strengths | Light, fast on a CPU, scriptable; the same project opens in Shotcut for hand editing | Scene strips put live 3D scenes on the timeline next to clips and images; compositing and text in one place |
| Watch out for | Effects and titles are plainer than a motion-graphics tool; check fonts on the machine that renders | Heavy; 3D renders belong on the PC's graphics card. Its audio tools are limited, so mix sound in the kit and bring it in as one finished track |

How to use either one without losing the kit's checks:

1. Make the pieces in the kit as usual: narration from Fish Audio (`studio.py voice` or `shorts.py voice`), pictures from either engine (`history_reel.py` for picture-only inserts, `studio.py frames`), and the sound mix (`studio.py mix`, or `out/mix.wav` from a Shorts build).
2. Assemble in MLT or Blender. Keep one film clock in seconds and the delivery size (1920 x 1080 or 1080 x 1920). Keep the voice and the finished mix as single tracks so their timing stays exact.
3. Export H.264 video with AAC stereo audio. Save the project file (`.mlt` or `.blend`) and the script that built it beside the film so the edit can be repeated.
4. Run the kit's QA on the exported file, for example `python3 -m pipeline.qa out/voyage/voyage.mp4 --layout landscape --srt projects/voyage/captions.srt` (`--layout vertical` for a Short). Then watch and listen to it yourself, with Gemini Neon High's `watch` job if the one whole-film review is still available. Picture review, captions and delivery rules stay the same.

Record in `episode.md` which tool assembled the film and why.

## Use tools already on the owner's PC

Choose local tools when they improve the result or save time.

- **Look before you plan.** Check what is really installed and which version (for example `blender --version`, `melt --version`, or the program's own About box). Don't assume a tool or a feature is there.
- Install additional tools as needed. Preserve existing program settings.
- **Stay inside the production.** Work in the production's own folder. Don't open, move or change the owner's other files.
- **The channel's rules still hold.** Narration still comes only from the channel's Fish Audio web app or an approved recording, even if other voice software is installed.
- **Finish through the kit's checks.** Export H.264 with AAC stereo at the delivery size, run `python3 -m pipeline.qa` on it, look at its frames, use the single Gemini viewing if still available (`watch`), and follow the normal review and delivery steps. Record in `episode.md` which tools you used and why.


## Optional studio helpers

| Need | Method |
| --- | --- |
| Compose custom illustrations | Use the native Canvas context `c`, size `W` × `H`. `Workshop.local(x,y,scale,radians,fn)` restores the transform after drawing. |
| Work with a local image | `Workshop.fit(image,x,y,w,h,"cover",focusX,focusY)`. Focal positions range from 0 to 1. Use `"contain"` to avoid cropping. |
| Play imported plates in a custom scene | In asynchronous `draw` use `await Workshop.plate("reading",local,{mode:"contain"})`. End time is exclusive. Set `hold:true` only for an intentional freeze. |
| Design type | `Workshop.paragraph(text,{x,y,maxWidth,size,floorSize,font,color,align})` uses authored line breaks and rejects type below the declared floor. Set values after testing your composition. |
| Time a hold | `Workshop.reveal(t,start,arrival,holdEnd,end)` returns a smooth opacity. In `read` use arrival and holdEnd. |
| Make repeatable details | `Workshop.random(index,seed)` is deterministic during seeks. `Workshop.gradient` and `Workshop.shape` are optional painting helpers. |
| Work with a custom renderer | Follow the interface in [production](production.md), supply a local scene, or finish the film entirely outside this software. |

## Make review inexpensive

```bash
python3 studio.py board voyage
python3 studio.py strip voyage
python3 studio.py draft voyage
python3 studio.py listen voyage
```

Use the commands independently. The board exports `board.md` and `board.csv` with cut timings, declared reading windows, optional shot notes and subtitle starts when present. `direction` is an optional top-level note. `beat`, `line` and `look` are optional shot notes in your own words. There is no required narrative formula.

The strip places one image from each shot beside the others under `out/voyage/strip/`. Set `stillAt` to pick a representative absolute second. For one continuous shot inspect exact additional times in the `audit` list with `python3 studio.py audit voyage`.

The draft samples two pictures per second and plays the full-speed soundtrack with optional SRT captions. It is visibly marked ROUGH. Test whether the edit feels comprehensible and whether text overstays or disappears. Shorter actions can escape this sparse preview. Judge motion, sharpness and transitions on a native-rate render.

The listening pass outputs the chosen master and a band-limited mono file. For external audio it uses the finished file and reports its level without adjusting it. For synthesized audio, listen to the actual output after normalization. Finish with the [export checks](production.md#5--score-export-and-review).

