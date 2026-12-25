# Review: lock-and-door

Two rounds of the ten base critics (`standard`, its cap), 2026-12-24. Every critic in each round was a fresh agent on
Gemini Hydrogen; the video was built by Claude Opus 5.6, so the judges are from another vendor. They judged drafts: the
3D shots at half resolution and half the frame rate.

| Critic | R1 | R2 |
|---|---|---|
| accuracy | pass | pass |
| clarity | fail (blocking) | pass |
| pacing | fail | fail |
| sync | pass | pass |
| visuals | pass | pass |
| consistency | fail | pass |
| engagement | fail (blocking) | fail |
| novelty | fail | fail |
| outsider | fail | pass |
| grounding | fail | pass |

## What the critics changed

- **Round 1.** The video opened on a lock and did not say why a developer should care until 27 seconds in. It now opens on
  the problem: a customer signs in, then opens another company's invoice. The check scene follows one request (company 7
  asks for invoice 1043) before and after the fix, and says the limit: every route needs the check. The code shown is cut
  to the lines the voice walks through, and both blocks name their file. "Lock" now means one thing throughout.
- **Round 2.** Shorter silences between scenes, a breath before the fix and before the last point, a longer hold at the
  end, and entrances that differ by what arrives (a door's label pops, a good result comes from the right).

These last fixes came after the cap, so no fresh critic has judged them; the builder checked them on the packet and frames.

## Accepted

- **Pacing: three scenes speak under the target rate.** They are short sentences with full stops, read over a moving
  picture. More words a minute would mean longer sentences.
- **Pacing: the code stays up for less than its full reading time.** The voice says what each marked part does as it is
  marked; nobody has to read every token.
- **Outsider (minor): "route" is never defined.** The viewer writes APIs.

## Declined

- **Engagement: no meme or moving GIF.** This example is here to show 3D scenes beside page scenes, and it uses only
  pictures made in this repo.
