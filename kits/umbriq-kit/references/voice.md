# The spoken edit

**When the title connects fiction and reality, build the entire episode around the comparison.** Follow [Cinema and history](cinema.md) before outlining. Open inside a choice the audience remembers. Let the real story answer it, then return to the film with a new interpretation at each major turn. Review the full [visual portfolio](visual-portfolio.md#plan-and-build-the-action) before choosing shots. Use press images for specific commentary and develop original characters, settings and actions for ideas beyond the frame. Stage a visible action on the decisive word in each sequence. The owner handles attribution after delivery. This direction takes priority over older chronological examples and source-heavy templates for crossover films.

Original fiction, fantasy, speculative scenarios and alternate history are welcome in both formats. Respect the brief and the internal rules of the story. Use broad strokes and develop the central interpretation.

Plan the narrator and score together. Give positive turns a natural lift, give losses more depth, let dry jokes land level and use subtext for mixed feelings. Commission continuous, story-specific music through Flow Music. Develop a motif across shots, crossfade related sections and lower music under important words. Reject corporate stock cues, synthetic hum, pings, shrill accents and filler effects. Follow the [worked example](story-score.md).

Imagine a listener who is interested, intelligent and busy. Speak to that person. Decide how close the speaker is to the event. A reader of a letter, an investigator making sense of evidence and a storyteller sharing a peculiar incident need different sentences.

## A useful rewrite test

Read the passage to someone without showing the pictures. When the listener stops following, mark the last thing they understood. Common causes are an unintroduced name, a pronoun with two possible owners, a place that means nothing yet, an unexplained change of year or three numbers in one breath. Fix the line before asking the performer for more energy.

| First draft | Speakable alternative | What changes in performance |
| --- | --- | --- |
| The railway experienced an unprecedented level of passenger demand. | Another train pulls in. Nobody on the platform can get on. | Start at a conversational level. Give “nobody” weight and let the contradiction sit. |
| A substance was utilised to collect a sample of the bottom. | The weight comes back with sand stuck to it. | Let “sand” be a small discovery. Leave the technical name for when it helps. |
| It is important to remember that the report is inconclusive about smoke. | The reporter was sure about the steam. Smoke? He couldn’t tell. | Separate the observation from the uncertainty. Keep the last phrase matter-of-fact. |
| What happened next would change history forever. | Delete the line. Let the next real action begin. | A breath may do more work here. |

These are original editorial examples. The first is a dramatized moment in the railway story. Other facts come from the source logs for London and Soundings. None is a quotation.

## Listen to the shapes of lines

A sentence can work because it **accumulates**. Give each item a distinct thought, keep the pitch from falling too early and land once. It can work because it **interrupts**. Give the preceding action enough time to create an expectation. Say the interruption plainly. It can also work because the narrator **withdraws**. Allow an unaccompanied piece of evidence or a human voice the last word.

For an intimate story try an even, close voice with a slight smile only where a person might feel one. For an explanation, sound as though the listener could arrive at the answer just before you. For a loss, use a steady voice, specific language and restraint. Avoid ominous delivery over neutral dates. Vary intensity over the whole performance, including moments with no voice.

A name can arrive after the listener has a reason to remember it. Give the person’s role first when that helps. Introduce a quantity with its unit, then let the listener hear why it matters. If the picture can communicate the comparison, the voice can spend that time on the consequence.

## One observation in three spoken languages

These lines are three original readings of the London premise. They illustrate colloquial rhythm. They carry no fixed timestamps.

**English**

> He’s one stop from work. So why has he just bought a ticket to the other end of the line?

A little emphasis on “one”. Leave a gap after “work”. Give the longer line room to run.

**Русский**

> До работы — одна остановка. А он берёт билет до конечной. И едет в другую сторону.

Первую фразу скажите буднично. Перед последней дайте слушателю представить маршрут. Удивление слышно в словах, повышать голос не нужно.

**Қазақша**

> Жұмысына дейін бір-ақ аялдама қалды. Ал ол пойызға отырып, кері бағытқа кетіп барады. Неге?

«Бір-ақ» деген сөзге екпін түсіріңіз. Соңғы сұрақтың алдында сәл кідіріңіз. Әңгімеңізді бір адамға айтып отырғандай сөйлеңіз.

A dub gets its own voice. The channel's default narrator is English, so for any other language describe a new narrator for that language in the Fish Audio app's instructions box (`scripts/voice.py --design`, see [production](production.md#3--record-and-time)) and listen to its sample before recording the dub.

Adapt delivery to the rhythm of each language. A transcript can help detect missing material.

## Keep a long narration alive

A ten-minute narration read in one even tone tires the listener within a couple of minutes, however good the words are. Listeners hear the same pitch, the same speed, the same sentence shape and the same pause, again and again. Work against that on three levels.

**In the writing.** Mix sentence lengths: a short line after a long one, a question, a list that builds. Split any line over about 70 words. Give each paragraph one turn or discovery. `scripts/voice.py` warns about over-long lines and runs of same-length sentences before sending anything.

**In the direction.** The channel's delivery line asks for engaged storytelling that moves with the meaning. On top of it, any line in `narration.txt` can carry its own direction in square brackets at the start. The voice gets it for that line only, and it is never spoken or captioned:

```text
[curious, a little faster] By noon the harbour was full of ships.
[slower, let the number land] Six kilometres, over dry land.
Why would anyone drag a ship?

[after a breath, quietly] Nobody wrote it down.
[pause 1.6]
Two hundred years later, the road was still there.
```

Direct where the story changes: a discovery, a number, a turn, a quiet consequence. Don't direct every line. A blank line gives a section pause of about 1.1 seconds, a line ending in a question gets a little more air, and `[pause 1.6]` on its own line sets the pause exactly. Pauses that are all the same length make a take sound read out.

**In the take.** Send the take to Gemini's `narration-check` in 90-second parts and ask it to mark tiring stretches, then run `python3 scripts/voice_check.py --audio projects/<slug>/voice.mp3`. Without word timings it compares neighbouring phrases and marks any stretch of 30 seconds or more where phrase after phrase sits at the same pitch and level, and pauses that are all the same length. Re-voice the flagged lines with a direction, or rewrite them. The measurement was tuned on the kit's own narrations, which all pass; it can miss a take that moves in pitch but still bores, so the listening decides.

## A performance sheet is private

Keep short performance notes alongside the script. One example for the station scene follows.

| Words | Intention | What the listener expects | Sound |
| --- | --- | --- | --- |
| Вот из тоннеля выходит поезд. | Relief | The wait is over. | Let the train approach audibly. |
| Pause | Give the listener a moment to believe it. | The carriage doors will open. | Lower the movement before the voice returns. |
| Мест нет. | A flat, familiar refusal | The clerk needs a new plan. | No punch sound. |

Only spoken words and any supported, tested directions belong in `narration.txt`. Keep performance tags sparse. For Fish Audio try an English cue such as `[storytelling]` for a genuine change of intention, and listen for spoken tags or a sudden change of voice. Punctuation, word choice and real pauses usually offer more control. Never paste timing annotations, stage directions or markdown emphasis into a production take.

## Review the whole arc

Have Gemini listen to the dry take once and mark where it starts waiting for a sentence to end. Try removing its first clause or giving the verb to a person. Then have it hear the passage with the intended picture and mix (`watch` on a draft excerpt). If both tracks deliver identical information, keep the stronger version unless repetition helps reading, accessibility or comprehension. Correct any awkward phrasing before committing expensive frames.

