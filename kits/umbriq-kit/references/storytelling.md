# Storytelling and narration

**When the title connects fiction and reality, build the entire episode around the comparison.** Follow [Cinema and history](cinema.md) before outlining. Open inside a choice the audience remembers. Let the real story answer it, then return to the film with a new interpretation at each major turn. Review the full [visual portfolio](visual-portfolio.md#plan-and-build-the-action) before choosing shots. Use press images for specific commentary and develop original characters, settings and actions for ideas beyond the frame. Stage a visible action on the decisive word in each sequence. The owner handles attribution after delivery. This direction takes priority over older chronological examples and source-heavy templates for crossover films.

The narrator is a storyteller sitting across the table, not a presenter selling a product. This guide applies to every script before it is recorded, and to every take before it is cut into the film.

## What the reference channels do

These notes come from published descriptions, interviews and transcripts of four channels the producer named. They describe habits, not wording to copy.

- **Kurzgesagt.** Warm, curious, slightly amused. Big ideas arrive through one concrete picture or comparison ("if the Earth were an apple"). The narration never describes what the animation already shows; the picture carries one half of the idea and the voice the other. Sentences are short, the vocabulary is everyday, and the voice slows for the one number that matters.
- **Fern.** Calm, unhurried, investigative. Background comes before the event, so the viewer understands the stakes before anything happens. Claims are attributed ("according to the inquiry"). There is no hype; the facts are left to be strange on their own. Silences are allowed to sit after a hard fact.
- **Kings and Generals.** Steady, even narration over maps. Movement is drawn as arrows in consistent faction colors, and the voice names places in the order the eye meets them. Dates and unit counts are spoken plainly, never dramatised. The structure is strictly chronological.
- **Sand Rhoman History.** Scholarly and conversational at once: "we don't really know", "the sources disagree here". The narrator thinks aloud, which makes the viewer feel included rather than lectured. Asides and qualifications are kept short.

## Defaults for chronological explainers

1. Tell it in the order a curious friend would: place and situation, the problem, what people tried, the surprising turn, what is left now.
2. Use concrete nouns and real measurements. "Fifteen hundred feet of sand" beats "a significant distance".
3. Vary sentence length. Two or three short sentences, then a longer one that carries the explanation.
4. Let one sentence react like a person would ("That's a long walk.", "It sounded almost absurd.").
5. Do not describe the picture. If the screen shows the tower sliding, the voice says how far or how long, not "the tower slides".
6. Speak a qualification only when it changes the listener’s interpretation.
7. Pay off the opening choice. A changed reading of the first image makes a strong ending.

Choose dramatic expressions, exclamations, rhetorical patterns and closing lines to suit the narrator and scene.

## Humanizer pass (required)

Every script goes through the humanizer skill (`humanizer:humanizer`, from github.com/blader/humanizer) before it is recorded. Run it on the plain narration text, keep every fact, number and name unchanged, and compare the result with the draft line by line. Accept edits that make the text sound spoken; reject any edit that changes a claim. Record in `episode.md` that the pass was done and which version was recorded.

If the skill is not available in the session, do the same pass by hand against the Wikipedia "Signs of AI writing" patterns, and say so in the notes.

## Delivery direction for the narrator

Send this with every script:

- Pace about 150–165 words per minute overall, slower on numbers and names, a little quicker on lists.
- Warm, conversational, curious, as if telling a friend something remarkable you just learned. No announcer voice and no sales energy.
- Run across a cut when the thought continues. Leave space under music when a choice lands.
- Vary the landing. Let doubt hang, rush into a reversal and settle on a consequence.

## Narration check (required)

Have Gemini Neon High listen to every take against `narration.txt` before it is cut into the film (`narration-check`, in 90-second parts), checking for: every word spoken, pace about 150–165 words per minute (slower on numbers and names), a breath between sentences and longer air between paragraphs, enough pitch movement that it doesn't sound read, varied sentence endings, and real emphasis. It listens to the audio itself and returns timestamped notes. Re-voice or edit what it flags; the kit's measurements (`voice_check.py`) back it up.

The kit no longer includes a speech-recognition model, so it cannot make word timings by itself. When a take already has a word-timings file (`{"words": [{"text", "start", "end"}]}` in seconds), `python3 scripts/voice_check.py --audio take.mp3 --words take.words.json --script narration.txt` measures the same points and lints the script. It writes a report and exits non-zero on failure.

- **Timing-only problems** (one paragraph rushed, one gap too short): repair in the edit. With a word-timings file, `python3 scripts/voice_fix.py` inserts room tone at the quietest point (`--gap AT:SECONDS`) and gently time-stretches a span (`--stretch FROM:TO:RATE`, or `end`), and rewrites the timings so captions and cues stay in sync. Keep stretch rates between 0.82 and 1.12. Without one, make the same edit in an audio editor or with the [pause tool](pacing.md). Listen again to the edited take.
- **Delivery problems** (flat pitch, rising endings, uniform speed, salesy text): request a new take with the specific fix.
- At most three takes. If none passes, use the best one, fix what the edit can, and report what still falls short.
