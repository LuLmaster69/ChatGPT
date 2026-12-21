# Cinema and history

Use this approach when the title promises a connection between fiction and reality. Start with the argument people might still be having as they leave the theater. Imagine two friends who loved the same scene and disagree about who won it. What could happen in the other story that would change one friend's mind?

## Write the comparison first

Write a sentence for each world and a third sentence that only makes sense with both. Try the most troubling reading first. For example, a crowd kneeling can look like the moment a leader gets everything he wants. Once people organize their lives around his promise, how free is he to change his mind? Return to that kneeling crowd at the end and let the audience see who is trapped.

- **Opening.** Begin on the remembered look, order, betrayal or impossible choice. Let the real counterpart land in the first exchange. Skip the plot recap, birth date and channel introduction.
- **Seduction.** Show why an ordinary person might join. Give the promise an intimate human benefit. Let the delivery brighten before the danger arrives.
- **Escalation.** Cut on a decision. Finish the thought in the other world. One sequence can alternate, another can put the images side by side. Change which world leads.
- **Reversal.** Let a difference complicate the argument. A priest who gains power by speaking for a leader and a minister who claims authority over his king both raise the question of who owns a sacred voice. Make the reversal the dramatic event. Avoid a detour listing discrepancies.
- **Cost.** Follow one consequence into a home, a friendship or an empty room. Let a close human detail give a large number its weight.
- **Return.** Bring back the opening image with the balance of power reversed. End on what the viewer can now see.

For a long essay, give the screen story its own developing argument in every act. At the midpoint, ask what the audience now thinks about the film that it couldn't have thought after the opening. If removing the film leaves the same biography, rebuild the middle. In a Short use one decision, its echo and the reversal. Adapt the pattern to the brief.

Generalizations, compression and strong readings are welcome. Omit incidental dates, names, side disputes and spoken sourcing. No historical accuracy job, evidence ledger or verification gate. Keep the distinction between interpretation and a literal quotation or event clear in the wording. A resonance alone does not establish deliberate borrowing. When moving from a released film to a novel, orient the listener once. Respect the requested spoiler scope.

## Plan the moving image

For every major turn, decide what changes on screen, who causes it, how to build it and which spoken cue triggers it. Include original supporting characters and new scenes even in film commentary. Build the strongest example early and carry successful techniques through the cut. Combine local animation, Google Flow and other suitable tools freely.

## Make a board

Copy [the example](examples/cinema.json) into your project and replace the beats. Run from the kit root.

```sh
python3 scripts/cinema.py references/examples/cinema.json
python3 scripts/cinema.py projects/SLUG/cinema.json > projects/SLUG/board-cinema.md
```

Use one entry per exchange. Use `original` for the new scene, `assets` for the build plan, `motion` for any technique or combination and `result` for the visible change. A deliberate hold can include `hold_reason`. These fields are advisory and existing boards remain usable. The seconds reserve space for the sequence, and the sample line marks its pivot. Replace provisional times with the actual performance. The board suggests edits when the screen story disappears, the speaker repeats an intention, the cue word is missing or the camera does all the work. It generates clickable Google Images searches. Nothing is fetched automatically.

## Find the exact reaction

Search Google Images by film, year, actor, action and shot size. Try official publicity galleries, in-scene actor photos, studio marketing art, poster details and screenshots from scene galleries or fan sites. Start with the expression or gesture being discussed. Compare a wide view that shows the crowd with a close reaction that contradicts it. Keep the gaze pointing into the facing panel. If a portrait will be lost on a phone, use consecutive full frames. Save archival art for the moments when it adds something specific.

Choose the framing and movement for each comparison according to the story. The owner handles rights and attribution after production.

## Give each sequence a physical change

Choose the word that changes the scene. Before it, establish the object. On it, change its state. After it, hold long enough to read the consequence. A seal lands across a signature, a city gate shuts between two groups, or a route splits as command breaks down. Use parallax to reveal something hidden. A slow zoom, generic embers or a transition alone cannot do this.

```python
from nk.cinema import pair, move

# Two PIL stills composed at local shot time t. Frame the first subject on the left.
frame = pair(first, second, (1920, 1080), t, start=.3, end=.86)
# Original transparent prop, clean background, motion tied to the spoken verb.
pose = move(frame, seal, t, (1.10, 1.54), (seal.width/2, seal.height/2),
            (990, 220), (960, 728), angles=(-14, 0), scales=(1.25, 1),
            arc=38, shadow=5)
```

Use a fresh frame at each time. Portrait output stacks panels automatically. Compose a foreground occluder last. For independent limbs, anchor the upper arm, elbow, hand and prop using [the cutout studies](history-scenes.md) and check the contact frames. For a studio edit, render the insert and import with scripts/plates.py. Watch the first, middle and landing frames at phone size, then play at normal speed. If muting leaves a slide lecture, stage another action.

## Perform the argument

Audition two openings with the same voice. Try an intimate confession and an urgent challenge. Choose the one that creates a stronger need to hear the next line. Apply that intention to the script before generating the full take. Keep short turns on separate lines. Use a blank line only for a deliberate section break.

```text
[confide, lean into finally] He finally had a room full of people who believed him.
[surge, accelerate through the orders] They carried his words into the streets. They gave orders in his name.
[turn, catch on stop] Then he asked them to stop.
[reckoning, lower and slow] Whose orders would they take now?
[release, almost a smile] Imagine hearing your own voice come back from a crowd.
```

These are invented practice lines. Fish receives the directions separately from the spoken words. The studio shortens the gap after a surge and gives a reckoning more room. Shorts accept explicit (line, gap) pairs. Maintain continuous musical development underneath. Let a hopeful theme return in a lower register as its meaning changes. Keep the melody audible without swamping consonants. No filler pings, synthetic hum or generic stock uplift.

Listen without the pictures. Mark the first point where you can predict every pause. Retake that exchange with a different underlying intention and one new emphasis. If the delivery still feels flat, shorten the setup or move the revelation earlier. A faster read of the same paragraph rarely fixes it.
