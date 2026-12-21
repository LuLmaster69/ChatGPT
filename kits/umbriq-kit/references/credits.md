# Contents and attribution

The 4.4 coast study reuses the first lines of the kit's lighthouse narration. Its distant shoreline, sand movement and near breaker are newly synthesized illustrative effects, created locally from shaped noise. No location recording or music service was used. The image briefs are original hypothetical treatments. See [prompting research](image-direction.md#what-the-research-supports) for the reading list.

The 4.2 guard comparison contains frames rendered from the existing kit’s 4.1 cutout study. The supplied Finn/Fern archive was reviewed for process ideas. This release adds independently written production checks and delegation tools. No assets or scripts from the second archive were added.

This kit adapts production methods and the architectural scene from the creator-supplied archive for use by Ordinary Time Machine. The studio, independent examples and production notes are prepared for this handoff. Rights to supplied material remain with its respective owners. Third-party components keep their own terms.

| Material | Origin and scope |
| --- | --- |
| `system/three.min.js` | Three.js r128, MIT. See `system/LICENSE-three.txt`. |
| Display and book faces | Unmodified Noto Sans Bold and Noto Serif Regular. See `system/LICENSE-Noto.txt`. |
| Monospaced face | Unmodified DejaVu Sans Mono. See `system/LICENSE-DejaVu.txt`. |
| Vajont scene and textures | Three.js model from the channel's prior production. Procedural concrete, rock, grain, water and foam textures. The geometry is interpretive. |
| `projects/vajont/voice.flac` | Excerpt of the existing generated voice for this channel, produced via Fish Audio S3 Pro on OpenRouter. Included for timing and review. No speaker model, credentials or voice-cloning materials are provided. |
| `references/visual-check.jpg` | Reference frames from the nine-second demonstration. |
| Vault scene | Adapted from the supplied HTML. Its diagram, props, person card and hypothetical combination count are technique demonstrations. |
| London | Russian voice and revised custom soundtrack from the channel’s own work. Three public-domain illustrations with individual credits, sources and alterations in [the London register](../projects/london/sources.csv). The same credits apply to london.jpg. |
| Soundings | Original code, illustration, score, effects, portrait frames and preview. [Research register](../projects/soundings/sources.csv). |
| Channel study | Editorial analysis and links only. No review media, franchise assets or reference scripts are included. |
| Score and effects | Synthesized locally from oscillators, envelopes and filtered noise. No external music bed. |

The npm lockfile pins browser tooling. Node packages, browser binaries, Python wheels, additional production media, map tiles and speech-recognition model weights are not included. Installation and external media services have separate terms and availability. Verify reuse and monetization permissions for the actual production, especially the chosen voice route, maps and archival assets. Keep an attribution record with every episode. The free-only speech setting concerns route price. It makes no promise about future availability or usage rights.

## Added in 4.0 (Shorts pipeline)

| Material | Origin and scope |
| --- | --- |
| `nk/` | Python renderer written for the overnight film lab (Dec 2026). Inter and Caladea fonts bundled in `nk/fonts` under the SIL Open Font License. |
| `pipeline/` | Speech normalisation, word list, channel mix and QA written for this edition. The 4.0 speech check was removed on 19 December 2026. |
| Earlier draft voice | The cutaway demo's narration was made with kokoro-onnx (MIT) running the Kokoro-82M model (Apache-2.0). The kit no longer includes or uses it. |
| Spellcheck | pyspellchecker (MIT). |
| UMBRIQ mark | `brand/umbriq-mark.png`, the channel's own logo. |
| `shorts/` | Three test Shorts remade from overnight films 113, 069 and 106: original code, narration and synthesized score. |
| `nk/explain.py`, `nk/three_d.py`, `pipeline/sources.py` | Building blocks written for this edition: maps, fronts, unit markers, comparisons, timelines, photo moves, quote cards; software 3D; a sources log. |
| `assets/geo/ne_110m_land.geojson` | Natural Earth 1:110m land, public domain. See `assets/geo/SOURCE.md`. |
| Moon phases Short, explainer and three-d templates | Original code, narration text and drawing. Map data from Natural Earth. |
| Visual portfolio | Editorial analysis of techniques from publicly listed videos, written in general terms. No frames, graphics, branding or footage from either channel are included. |

## Added in 4.1

The [history notes](history-scenes.md) describe sampled visual passages in the four supplied videos. The kit contains no footage, audio or frame captures from those references.

| Material | Origin and alterations |
|---|---|
| Station backdrop, character sheet, carriage and empty carriage | New AI-generated still illustrations for the exercises. The masks, choreography and title graphic are authored in Python. See the [platform](../templates/shorts/cutout/sources.csv) and [carriage](../templates/shorts/living-still/sources.csv) registers. |
| *Old and New London*, trial-trip engraving | British Library via Wikimedia Commons, public domain per [London record L4](../projects/london/sources.csv). The [artwork](../templates/shorts/artwork/sources.csv) exercise repairs hatching and rotates a raised arm on a copy. The [evidence](../templates/shorts/evidence/sources.csv) exercise presents the original with an editorial highlight. |
| `umbriq-history-reel.mp4`, `history-scenes.jpg` | Rendered from those four studies, with bundled Inter and Caladea. The reel is silent. The date in the carriage graphic is editorial context for an imagined composition. |

## Added in 4.5

| Material | Origin and alterations |
|---|---|
| `nk/cutaway.py`, the pump template, the engine example, `cutaway-pump.jpg` | Original code and drawings for this edition. The method was studied in *Living Cutaways*, an interactive gallery the channel owner opened as a Claude artifact. No code, scene, text or palette from it is included. |
| Pump dimensions | Published figures listed with their sources in [the dossier](../templates/shorts/cutaway/dossier.md). Housing, valve shapes, ground and people are invented. |
| `cutaway-demo.mp4` | Rendered from the template. Narration by the Kokoro draft voice (Kokoro-82M, Apache-2.0). |
| Camera path | Implements the smooth zoom-and-pan path described by J. J. van Wijk and W. A. A. Nuij, "Smooth and efficient zooming and panning", IEEE InfoVis 2003. |
