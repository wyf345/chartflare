# Diagnose a missed cue

[Three visual studies with frame strips and text alternatives](../reference/CASES.md) · A costumed sphere represents a market participant. The chart tip is the latest visible quote. A beat is a timing cue.

[Home](../README.en.md) · [中文](expressions.md) · [Implementation](render.en.md)

Play the cut where the viewer first lost the thread. What other reading does the shot permit?

- If a decision looks like general tension, follow one proposal between participants. If the dispute concerns timing, show its effective date instead.
- If a transfer runs backward, trace one item from origin to destination. Distinguish goods from payment. Leave unknown destinations open.
- If a map implies a sequence, check the dates. Simultaneous responses may need a shared cue.
- If the outcome has no weight, establish normal conditions first and repeat the framing after the change.

## Optional implementation lookup

| Device | Direction | Implementation and limits |
| --- | --- | --- |
| Everyday reversal | Fill a meter, show money coming back, then ask the viewer. | Use `fill / cash / ask`. Distinguish a hypothetical from real prices. More elaborate settings need custom artwork. |
| Reveal and rewind | Show the result, widen the frame, follow the old path back to a decision. | Use `--opening`. Omit it if the start is already compelling. |
| Recurring object | Keep the old record in shot until the ending pays it off. | [Custom reference line](../reference/render.py). Ensure the same series and basis. |
| Countryball acting | Establish each flag and name, then show narrowed eyes, a blink or surprise. | Use color bands or an icon. Expressions are editorial illustrations. |
| Pass and return | A proposal moves across, then back. Keep the parties on their original sides. | `offer / refuse`. Give the audience time to follow the prop. |
| Mediation | A caller above two recipients, a forked waveform and two routes. | `call` and `fork`. Keep separate calls distinct if chronology changes the story. |
| Agreement | Remove the wave, mark the agreement in place. | `agree`. Show the effective date if it matters. |
| False ending | Pause for relief, then let a blink carry the cut back to the moving chart. | `blink / shock`. A cut alone cannot establish causation. |
| Geography | Light up places, connect, break or fork the link. | `map` shows relationships, not amounts. |
| Rising run | Give the tip room to accelerate. Let the drum lead the fireworks. | `runs` plus a final `burst`. Track the previous high. |
| Falling run | Give the lightning a sharp attack and leave room before the next beat. | `runs` subdivides motion within one observation interval. Never invent new quotes. |
| Fixed zero | Frame the low before crossing, hold the scale, pull back at the end. | `zero` on a linear axis. Check long wicks separately. |
| Comparison | Show the gap on one shared date and scale. | `comparison`. Omit a second line if one is enough. |
| Short labels | Keep one verb, a name, the unit or a date where the eye needs it. | `title / detail / relation`. Preserve the words that carry essential context. |
The [reference film](../reference/README.md) uses one old high. A negotiation could instead use a returning proposal, a three-way call, a check mark and a blink. Write down what moves, what stays fixed and where to look next.