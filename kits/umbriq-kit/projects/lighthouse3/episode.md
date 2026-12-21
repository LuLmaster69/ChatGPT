# The Lighthouse That Had to Move (version 3)

Cape Hatteras Lighthouse, North Carolina. Film 85 s, 1920x1080, 30 fps, palette "coast", full quality (soft shadows, dense grass, full textures). Prepared in the cloud studio; rendered on the producer's PC graphics card (see RENDER.md at the kit root).

Narration: the producer's default narrator voice, take tagged 2026-12-17_18-28-04_cape-hatteras-lighthouse-v3 (76.6 s, 199 words). Script v3 fixes three words against the sources: "steel groins" (was concrete), "artificial seagrass" (was seaweed), "The stones" (granite unconfirmed, removed).

Narration check (`vcheck`): the raw take failed on timing only (paragraph 2 at 191 wpm, 0.24 s between paragraphs 4 and 5, last paragraph at 215 wpm). Repaired in the edit with `scripts/voice_fix.py voice.mp3 voice.words.json voice-edit.flac voice-edit.words.json --stretch 10.5:20.4:0.95 --gap 41.95:0.75 --stretch 68.0:end:0.86`; the edited take (79.3 s) passes. Reports: voice-check-take1.json, voice-check-edit.json. Lead-in 400 ms.

Timing was moved from version 2 onto this take with `scripts/retime.py` (each cut, hit and sound cue follows its nearest spoken word).

Shots (film clock): 0 open, 1870 · 7.5 walk over the sand · 10.6 storms to 1970 · 21.6 defences · 34.1 1988 proposal · 43.3 weight and age · 53.5 lift · 59.7 push · 64.3 the 23-day move · 69.3 the stones today · 79.9 end.

Fact notes: the 1988 National Academy of Sciences report lists sandbags (1982), artificial seagrass (1981), steel sheet-pile groins (1930s) and beach nourishment. The keepers' names are engraved on the old foundation stones (NPS, AP). The move ran 17 June to 9 July 1999, 23 days counted inclusively; 2,900 ft; about 1,600 ft from the sea at the new site.

Reconstruction: shoreline, dunes, vegetation and stone layout are schematic. Erosion and the push are time-compressed.
