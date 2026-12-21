# Directing a story through music and voice

## Scoring a familiar world

For a film, fictional universe or concept with a distinctive soundtrack, use Google Flow Music to create an original score reminiscent of that music. Prefer the adaptation named in the brief. Otherwise use the latest relevant film as the reference. Match the atmosphere, instrumentation, rhythm and scale with a fresh motif.

For a Dune universe video, evoke the latest Dune film. Give Flow Music a concrete cue such as the following.

> Open with a low bowed texture and a distant, wind-like reed. As the desert comes into view, bring in widely spaced drum strikes. Let a new three-note motif rise in the low strings, then answer it with rough brass when the procession crosses the ridge. Thin the arrangement under the narration and leave the last note hanging as the sand settles.

## Choose the story on its own terms

Both engines support original fiction, fantasy, speculative scenarios, alternate history, adaptations and factual storytelling. Write the intended form at the top of the brief. No historical basis is required for an invented story. Keep a short record of what each character wants, what the world permits, what it costs and what changes. Pay off the rule you introduced. For alternate history, establish the departure point. For a retelling, decide which continuity matters.

## What to listen for

The reference supplied for this edition was *The ENTIRE History Of DOCTOR DOOM*. These observations are editorial examples. Compose original music for every new story and use the selected narrator's own voice.

| Approximate time | What happens | How to direct a new film |
|---|---|---|
| 0:00–0:40 | A soft, rounded figure moves under the opening inventory. The scale grows, then the voice narrows to a personal question. | Carry a musical idea across many cuts. Change the stress and length of a sentence to change the listener's focus. |
| 5:10–5:27 | A weighty introduction slides into a matter-of-fact joke about a name and title. | Keep the same music playing. Let the narrator place a small delay before the dry observation. |
| 9:16–9:35 | The aside gives way to loss and a more exposed piano-like line. | Turn the harmony and lower the voice as the listener understands the cost. Leave some music under the transition. |
| 13:35–13:57 | The rhythmic movement continues into a list of tedious duties. Paper and everyday movement give the scene texture. | Let contrast carry the comedy. Choose one tactile sound with distance and a tail. Skip comedy stings. |
| 16:20–16:36 | A victory turns painful as the cost becomes clear. | Direct the meaning beneath the words. A victory can call for a smaller, lower voice. |
| 19:00–19:35 and 20:43–21:10 | Percussive movement and strings support rising scale. The later question and admission have much less musical weight. | Broaden orchestration for scale, then pull back to one moving line and a warmer register for intimacy. |
| 23:08–23:55 | The recap gathers earlier details in measured phrases. The last lines have room for a quieter answer. | Bring back an earlier musical idea with changed harmony. Let it resolve under the final image. |

Follow the owner's preference even where the example contains bright effects or very exposed speech. Keep music audible through turns, avoid high electronic cues and trust the voice to land a joke.

## From the script to Flow Music

1. Mark the sentence that changes what the audience believes. Record the delivery first. Mark the actual time of the decisive word and the listener's reaction. Let a thought extend across several shots. Cut on a decision, a consequence or a change in viewpoint.
2. Give each film a musical identity. Choose a small memorable phrase, a physical playing gesture, a rhythmic character and a harmonic question specific to its setting. Explain how each changes when the story turns. For a Short commission one complete arc. For a long film commission related sections with enough extra music on both sides to overlap. Preserve the musical idea across scenes. A new location alone rarely needs new music.
3. Use Flow Music first. Request an instrumental performance with development, human phrasing and space in the narrator's register. Give exact duration, timing of turns, playing technique, intensity and ending. Audition alternatives against identical narration at matched volume. If the piece could equally advertise a bank or introduce an unrelated product, reject it and rewrite the musical idea. Replace static chords, mechanical loops, shiny plucks, broad motivational swells, hum, hiss, chimes and piercing accents at the source. Turning them down leaves the same problem.
4. Choose a recording or another original performance if generation fails. Never fill a release with procedural placeholders. A dry cut is useful for editing. If the intended music is unavailable, identify the missing score in the draft.
5. Listen across joins and in mono, especially between sentences. The melody should stay traceable at low volume. Ease the level down around important words, then restore it over a phrase. Avoid a swell on each breath. Use perspective-specific recordings where a real gesture, material or space matters. Skip effects on captions, cuts and reveals. If a sensation is already in the performance, leave it there.

## Worked example · The lighthouse that remembers

Original fantasy, 48 seconds. Each turn of the lens brings back a lost ship and erases one memory from its keeper. The final image repeats the opening gesture with a different meaning.

| Time | Picture and performance | Music and perspective |
|---|---|---|
| 0–12 | A keeper counts lights on the horizon. [wonder] One light was coming closer. | A bowed viola climbs three uneven steps. A quiet guitar answers just behind the beat. Keep a sense of salt air with distant real surf. |
| 12–24 | A hand turns the lens. [hope] Then she saw her brother at the bow. | The guitar completes the rising phrase. Widen the harmony. One worn leather grip shifts against wood. |
| 24–33 | The hand stops at a portrait. [doubt] Why was his name on the back? | Let the incoming cello take the last viola pitch, then fall. Thin the guitar and ride the score down through the question. |
| 33–48 | He reaches shore. [loss] She held out her hand and introduced herself. | Leave the third step unfinished. The guitar answers in a lower register as the hand returns. Let the final note resolve at the end of the shot. |

Use these as an example of specificity. Choose fresh instrumentation and tempo for the next film. Prepare each Flow Music request with the same motif description and a precise handoff. If two generated sections disagree on key or pulse, use a longer single performance or regenerate the continuation. Crossfading alone cannot reconcile clashing phrases.

Copy the following plan beside film.py or film.json. Supply two local recordings of at least 26 seconds each. The four-second overlap is counted once. The first file runs to second 26 and the second begins at second 22. The level moves through the transition without a break.

```json
{
  "cues": [
    {"kind":"music","file":"assets/homecoming.wav","start":0,"end":26,"fadeIn":0.25,"reason":"Count the lights and lift as the boat appears."},
    {"kind":"music","file":"assets/portrait.wav","start":22,"end":48,"crossfade":4,"fadeOut":2,"reason":"Carry the shared pitch through the recognition and let it fall."}
  ],
  "under":[{"start":23,"end":30,"level":0.55,"reason":"Give the keeper's question room while keeping the answer in the strings."}]
}
```

## Direct the narrator

Both Shorts LINES and studio narration.txt accept a bracket at the start of a line. Supply a natural-language direction or a tag followed by an optional detail, for example `[dry, leave the last word level] She had been expecting a parade.` Keep the same speaker and accent. Directions affect synthesis, stay out of generated captions and require a new performance for existing recordings. When drawing custom labels use speech.caption_text(line).

| Direction | Register, texture and timing |
|---|---|
| hope | Slightly higher, brighter, moving forward |
| relief | Release pressure, ease into the end |
| loss | Lower and softer, slower final phrase |
| danger | Deeper, focused, compressed lead-in |
| wonder | Gentle upward arc, linger on the discovery |
| dry | Conversational setup, delayed level ending |
| doubt | Ease the volume, leave the question suspended |
| resolve | Steady, grounded, stress the decisive verb |
| tender | Close and clear, unhurried |
| urgency | Quicker connections, distinct key words |

Use a few directed turns and natural connecting lines. Avoid changing pitch mechanically at every positive or negative word. A hopeful line over a darkening score can tell the audience something the speaker has yet to learn. Check the actual generated performance for overacting, identical line openings and changes in voice identity. Rephrase or retake the weak line before adjusting the whole mix.
