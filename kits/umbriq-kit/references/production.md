# Production guide

**When the title connects fiction and reality, build the entire episode around the comparison.** Follow [Cinema and history](cinema.md) before outlining. Open inside a choice the audience remembers. Let the real story answer it, then return to the film with a new interpretation at each major turn. Review the full [visual portfolio](visual-portfolio.md#plan-and-build-the-action) before choosing shots. Use press images for specific commentary and develop original characters, settings and actions for ideas beyond the frame. Stage a visible action on the decisive word in each sequence. The owner handles attribution after delivery. This direction takes priority over older chronological examples and source-heavy templates for crossover films.

This guide covers the Three.js studio (`studio.py`). It is one of two included engines; a long film can also be made with the Python engine (`NK_PORTRAIT=0 python3 shorts.py ...`, see [the Shorts manual](shorts.md)) or another tool. Choose per film, as [SKILL.md](../SKILL.md#choose-the-engine-for-each-video) describes.

Run every command from the extracted kit root. The example slug is `voyage`. Use a new slug for each production or dub. Example files are available locally.

Before production, [route the work](team-workflow.md) and review the hardest shot. Studio episodes created in 4.2 carry `review.json`. Set review times at difficult cues. After `build`, inspect the encoded film and [record approval](quality-review.md#final-approval) before `check`. Older episodes can opt in by adding their own review file.

## 1 · Set up once

```bash
python3 -m pip install -r requirements.txt
npm ci --no-audit --no-fund
python3 studio.py doctor
python3 -m unittest discover -s tests
```

For a 2D project use `python3 studio.py doctor --canvas` to skip the WebGL check. The standard environment check launches the browser and requests a WebGL context. The renderer uses Puppeteer Core and Three.js r128. It attempts a working Chrome installation first. `CHROME_PATH` can point to another executable. On Linux x64, `OTM_BROWSER=software python3 studio.py doctor` forces the compatible headless shell and SwiftShader. Use that environment setting for renders too if necessary. Use only trusted project scripts, especially on an isolated host using the serverless browser. No remote scripts are needed in a scene.

Inspect [the expected demo frames](visual-check.jpg). Run `python3 studio.py audit vajont` if uncertain about fonts or graphics. On the reference CPU render the nine seconds took a few minutes. Benchmark the actual host. Plan for several hundred MB of temporary JPEGs per minute at 1080p. Allow space for multiple edits and the mix.

## 2 · Author the project

```bash
python3 studio.py new voyage
```

The new timeline is empty. See [Optional tools](tools.md) for a continuous footage example, stills and custom drawing. Add `--vertical` for portrait. Use `--webgl` when 3D helps. The options can be combined. Creating a project refuses an existing name. Keep the folder names simple with lowercase letters, digits and hyphens.

| File in projects/voyage | Purpose |
| --- | --- |
| `episode.md` | Notes for this film, its direction, delivery and handoff |
| `narration.txt` | Final words and sparse performance tags only. Remove the sample marker. |
| `voice.mp3` | Your generated take, or use another local filename in the settings |
| `film.json` | Runtime, voice, image keys, ordered shots, score, effects and extra inspection times |
| `scene.js` | The chosen visuals for this film |
| `assets/` | Project-local images, fonts and terrain. Metadata stays beside each source. |
| `captions.srt` | Optional, hand-corrected UTF-8 captions on the film clock |

Keep one authoritative film clock in seconds. `shots` starts at 0, in increasing order. Each shot runs until the next start, or the end of the film. Pick a film duration for which `duration × fps` is a whole number. Round UP after allowing the lead-in, narration tail and last image. `fps` defaults to 30 in the template. Other supported values are 24, 25, 50 and 60.

Set `layout` to `wide` or `vertical`. The output sizes are 1920×1080 and 1080×1920. The MP4 container stores the title and channel. Verify these fields on every episode. Use `language` values `eng`, `rus` or `kaz` for MP4 and `locale` values `en-US`, `ru-RU` or `kk-KZ` for number formatting.

## 3 · Record and time

If an approved recording already exists, put it beside `film.json`, set `voice` to its basename and skip generation. Supported extensions include MP3, WAV, FLAC, OGG and M4A in lowercase. A null voice is for an intentional music-only study. It must not pass for a requested narration.

Generated speech comes from the channel's Fish Audio S3 Pro web app (set UMBRIQ_VOICE_URL or web_app_url locally). `scripts/voice.py` normalises the script with `pipeline/speech.py`, then posts each line to the app's own endpoint (`/wowfreeaudio/speak`, JSON with text, instructions, voice, refAudioData and refText) and joins the MP3s it returns with short pauses. Plain Python, no browser. A line takes about 1 to 1.5 s. Each request (status, size, time, never the clip) is logged to `requests.json`.

Settings live in `voice/speaker.json` (the project's copy wins over the kit's):

| Field | Use |
| --- | --- |
| `voice_id` | A Fish Audio voice id. Leave empty to use a reference clip or the app's default. |
| `reference_clip`, `reference_text` | A 10 to 30 second clip of the narrator (under 8 MB) and its exact transcript. Keeps every line in the same voice. Supply a local authorized recording if desired. Sent only when `allow_reference_upload` is true. |
| `style` | Delivery line sent with every request. The default asks for engaged storytelling that moves with the meaning, varied pitch and pace, warm and curious, responsive to the scene. A line in `narration.txt` can add its own direction in brackets, see [keep a long narration alive](voice.md#keep-a-long-narration-alive). |

To give one film its own narrator, describe it: `python3 scripts/voice.py --design "older woman, low and dry, gentle Scottish accent" --project projects/voyage`. The app makes the voice from the description, the kit keeps a 20 to 30 s sample and its transcript in `projects/voyage/voice/`, and every line of that film is cloned from it. The channel narrator stays the default everywhere else, for English films only. **A dub in any other language never uses the default narrator.** Make the dub in its own project, describe a new voice for its language in the app's instructions box with `--design` (name the language and accent, age, pitch and pace), listen to the sample, then run `studio.py voice`. That command stops when a film's `language` is not `eng` and the project has no voice of its own.

```bash
python3 scripts/voice.py --check        # can the app be reached, which speaker settings
python3 studio.py voice voyage
```

It retries each line three times with a 10 and 20 second wait (not on 400, 401, 403 or 413), and never overwrites an existing take. If the app is down, keep working on the edit and try later, or drop in an approved recording. For a replacement use `python3 scripts/voice.py --script projects/voyage/narration.txt --out projects/voyage/take2.mp3`. Keep the winning take's name in `film.json`.

After generating, change `"voice": null` to `"voice": "voice.mp3"`. Set `delayMs` once. The demo uses 180 ms. Re-run the following after every edit to the take.

```bash
python3 studio.py measure voyage
```

The command writes `out/voyage/guide.wav` with the lead-in applied and `pauses.txt`. Measure words against this guide. Keep the original dry take as the mixer input so that the delay is applied exactly once. For more room, use the [pause tool](pacing.md) at verified gaps and measure the new take. Never speed up a performance to fit a guessed duration.

The kit no longer includes a speech-recognition model for word alignment. Write `projects/voyage/captions.srt` from `narration.txt`, timing each cue against `guide.wav` and `pauses.txt`. When it saves time, Gemini Neon High can listen to `guide.wav` natively with the script (`narration-check` job) and return the times of phrases; check its times against `pauses.txt` before using them. Use one or two readable lines per cue, natural breaks and a final frame before the movie ends. The draft is never muxed automatically. English example with a deliberate line break follows.

```srt
1
00:00:00,180 --> 00:00:02,060
One night in northern Italy,

2
00:00:02,140 --> 00:00:05,800
a wave swept away
almost an entire town.
```

## 4 · Build and source the pictures

The [history studies](history-scenes.md#use-one-shot-in-a-long-film) can supply 16:9 picture inserts. They cover staged cutouts, animated historical artwork, independently moving figures in a still and an intact source with a marked detail. A clean render omits the study footer.

### Images and geographic evidence

Modern aerial imagery can explain a site today. Do not pass it off as period photography.

```bash
python3 scripts/fetch_archival.py --query "Longarone 1963"
python3 scripts/fetch_archival.py --title "Longarone 1963.jpg" --out projects/voyage/assets/town.jpg
python3 scripts/fetch_sat_map.py --lat 46.26722 --lon 12.32889 --zoom 13 --terrain --out projects/voyage/assets
```

Search lists candidates. Title mode records creator, license, URL, dimensions, image hash and edits when available, in a `.source.json` file. If the search service is overloaded, try the exact title. Last resort for a known canonical Commons filename is `--direct Longarone_1963.jpg` in place of `--title`. Do not guess a file's subject or quietly substitute another place.

The map utility writes `map.jpg` and `map.json`. The optional `--terrain` adds `map.bin`, a co-registered north-up elevation grid. Change `--name` for another location. Failed tile downloads abort instead of filling a gap with a dark square. Check for clouds, seams, outdated geography and placeholder tiles. A schematic based on verified geometry is a useful alternative. Latitude/longitude pairs always put latitude first.

Only for the optional map test, work in a separate project and use the handler from `projects/compass/scene.js` as its scene.js. Set `canvasOnly` to false. Replace that project's `images` and `shots` with the corresponding fields below. These examples use a ten-second asset check. Set duration to 10 and clear the sample audit and cue lists for that check only.

```json
{
  "images": {"town":"town.jpg","site":"map.jpg"},
  "shots": [
    {"at":0,"kind":"map","image":"site","meta":"map.json","title":"Vajont Dam","label":"ITALY  /  MODERN MAP"},
    {"at":3,"kind":"relief","image":"site","meta":"map.json","title":"The gorge","label":"MODERN RELIEF","exaggeration":1},
    {"at":6,"kind":"photo","image":"town","tape":"LONGARONE  /  1963"},
    {"at":8,"kind":"end","title":"Vajont","note":"9 October 1963"}
  ]
}
```

Set `lat` and `lon` to move the reticle within the map. The flat map also accepts `route` as a list of at least two [latitude, longitude] pairs. A route should have intermediate points along a verified path. Use an explicit approximation label for uncertain segments. The relief layer supports a marked point and a camera dive. Inspect it for terrain occlusion. A photo card uses a centered crop. Adjust the framing code for off-center evidence or show the complete image.

### Scene API

The renderer serves trusted visual files on a temporary loopback URL. Avoid file URLs, remote fonts, wall-clock time, random calls during playback and persistent animation loops. Load images by key in `film.json`. Optional `fonts` entries map font family names to TTF or WOFF2 filenames under assets. Test all glyphs including Ә, Ғ, Қ, Ң, Ө, Ұ, Ү, Һ and І. Default families are `Display`, `Book` and `Mono`.

- `prepare()` builds geometry, materials and expensive offscreen canvases once, after assets load. It may be asynchronous.
- `draw(shot, p, t, local)` receives normalized progress, absolute seconds and elapsed seconds in the shot. The renderer can seek to any frame. Compute all changing positions, rotations, visibilities, lighting and lens values from these inputs. The last rendered frame normally has progress just under 1.
- `cam(position, target, fov, roll)`, `paint()` and `worldToScreen(V(x,y,z))` set the camera, composite WebGL and project annotations. Update matrices before projecting. Use `grid`, `mesh`, `box`, `tex`, `canv` and the seeded `rnd()` for procedural details. In WebGL 1, repeated or mipmapped textures need power-of-two dimensions. For other sizes use clamp-to-edge, disable mipmaps and use a linear minification filter.
- `stamp`, `caption`, `textFit`, `leader`, `reticle`, `card`, `photoLayer`, `counter` and `closing` draw supporting graphics. Use `vertical`, `W` and `H` to reframe. Inspect readability after scaling the whole image down to phone size.
- To add a scene, create a named kind in the manifest, build its world in `prepare`, and implement the matching `draw` branch. For independent 3D sets, group objects and set each group's visibility on every draw, or build a separate Three.js scene and pass it to `paint`. Restore canvas state around rotations.
- In the optional compass example the counter takes an integer `value`, a `unit`, and a `land` time in absolute seconds before the next cut. Hold the final value and units for 3–5 seconds or longer for a comparison. Use a separate design for dates, ranges or decimals. Do not roll casualty numbers for spectacle.
- The vault study uses an alternative full HTML stage with two canvases and CSS. It is fixed to landscape and has internal absolute shot times. If modifying it, change its internal cut thresholds and manifest together. Its schematic pictures are illustrative placeholders. The ordinary template uses a single final canvas and a manifest-driven edit.

## 5 · Score, export and review

```bash
python3 studio.py audit voyage --edges
python3 studio.py mix voyage
python3 studio.py build voyage
```

The audit sheet shows each shot's midpoint and specified `audit` times. The edges flag adds the first and last frames of every shot. Read all current sheets reported by the command. A still sheet cannot expose jitter, pops, lip sync or abrupt motion. Inspect the exported sequence in real time too.

- `score` controls linear gains for music, effects and voice. A positive gain by itself creates no music. Use [timed cues](sound.md#timed-cues) in `sound-plan.json` beside `film.json`, or select a local file with `score.bed`. The `fade` setting softens the ending of the background in seconds. The voice stays independent. Use [image direction](image-direction.md) for generated stills.
- Use the [sound plan](sound.md) for music and locally recorded effects. Cue timing is absolute. Align any physical contacts with the corresponding movement. Legacy pings, bells and synthesized beds stay muted.
- With `masterMix` the finished 48 kHz stereo track supplies all audio. Without it, `mix` writes the premix and a 48 kHz stereo WAV. It uses EQ, compression and two-pass normalization aiming at −15 LUFS and −1.8 dBTP ahead of AAC. Listen at low volume and on a phone speaker. Try a mono fold-down for phase issues.
- If the edit needs more than the studio timeline gives (many tracks of clips and inserts, hand fine-tuning, or Blender 3D scenes on the same timeline), assemble in MLT or Blender as a second choice and run the kit's QA on the result. See [Second-choice assembly](tools.md#second-choice-assembly-mlt-or-blender).
- Keep to the [review and render budget](quality-review.md#review-and-render-budget). Fix a review pass's notes together. After a captions-only or sound-only fix, run `finish`, not `build`; it reuses the frames. Check changed shots with `frames --span START:STOP` before any full render.
- `build` renders missing frames, remixes, encodes and verifies. For separate stages use `frames` followed by `finish`. After a sound-only or captions edit, `finish` reuses the visual frames. Editing scene code, artwork, shots or layout changes the cache key. Resume an interrupted job with `build`. If changing browser or suspecting damaged cache files, move the affected cache aside first.
- A new 4.2 project requires [picture approval](quality-review.md#final-approval) after encoding.
- `check` verifies an existing master. The checks cover geometry, frame count and timestamps, full decode, H.264, AAC stereo, duration, embedded caption count when SRT exists, integrated loudness and true peak. The target window is −17 to −13 LUFS with peaks at or below −1 dBTP. Read the `.check.json`. This is an internal production target.
- Deliver one verified Full HD MP4. For this example the file is `out/voyage/voyage.mp4`. Check it in a small player window to judge text, contrast and framing. Drafts and listening files stay in the working folder.

Review the exact file to deliver. In the final review, listen to the finished MP4 against the script if you can hear natively; otherwise have Gemini Neon High do it (`watch` job, or `narration-check` parts for the voice alone); act on its notes. Confirm opening legibility, cut placement, correct units, pause length, absence of debug text and the final sound tail. Say in the report who listened.

### Dubs as audio tracks in one film file

When the brief asks for dubs, also deliver one film file that holds every language: the main language first and set as the default, then each dub as its own audio track, each tagged with its language. Viewers choose the track in players such as VLC, MPC or a TV's media player.

1. Build and `check` the main film as usual, for example `projects/diolkos` in English.
2. Make each dub's sound fit the same picture: same running time or shorter (the end is padded with silence), with its own voice as the dub rules say. A dub kept as a project gets its mix with `python3 studio.py mix diolkos-kk`. A finished dub mix can also be named directly as `AUDIO=LANG`.
3. Run `python3 studio.py tracks diolkos --add diolkos-kk diolkos-ru` or `python3 studio.py tracks diolkos --add kk/mix.wav=kaz ru/mix.wav=rus`. It writes `out/diolkos/diolkos-all-languages.mp4`, copies the picture and main sound unchanged, adds each dub as AAC stereo 48 kHz and adds each dub project's `captions.srt` as an optional caption track.
4. It stops when a dub runs longer than the film or a language appears twice, and after writing it checks the track languages, default track, lengths and a full decode. Listen to the start and end of every track in a player that lets you switch tracks.

On-screen text stays in the main language, since the picture is shared. A dub that needs its own picture, titles or running time is a separate film instead.

YouTube plays only the first audio track of an uploaded file, so the main language always comes first. For now the kit makes only this combined file. Adding dubs on YouTube itself is done in YouTube Studio with separate audio files, and the owner hasn't asked for those yet.
