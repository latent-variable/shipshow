# Review: outside-the-hull (2026-12-01)

## What this is

The owner pointed at Jared Lichtman's post, that OpenAI's tensor paper "may be the first instance of AI theory-building outside
math's 'convex hull'", and asked for what is being said, the criticism, and why it is interesting, for the channel's viewer: an
engineer, never a specialist. The video explains where the convex hull picture comes from (two guest posts on Terence Tao's
blog), what the paper builds (from arrays to its main theorem), what was built on it the same day, and the case for and against
"outside". Script by Fable 5.2; scenes by an Opus builder; narration Drama 3, `fable-styled`, speed 1.0.

Plan: `thorough` (importance high), nine critics, at most three rounds, until no blocking or objective major is left. Spend said
before round 1: about 1.7M critic tokens a round.

## Round 1: 2 blocking, 51 major; nine critics (accuracy and outsider Opus, the rest Sonnet)

| Critic | Verdict | Blocking / major / minor |
|---|---|---|
| accuracy | fail | 2 / 10 / 6 |
| clarity | fail | 0 / 6 / 5 |
| consistency | fail | 0 / 3 / 5 |
| engagement | fail | 0 / 7 / 2 |
| novelty | fail | 0 / 4 / 3 |
| outsider | fail | 0 / 10 / 2 |
| pacing | fail | 0 / 6 / 2 |
| sync | fail | 0 / 2 / 4 |
| visuals | fail | 0 / 3 / 6 |

Fixed, the ones that mattered:
- **Accuracy (blocking)**: "thirty-two of forty references by people" was wrong: reference [12] is "Claude (Anthropic)". It is
  31 with people's names, 8 OpenAI, 1 Claude, and the narrator's disclosure now points back at it. The close said people were
  "reading 86 pages line by line", which no source supports; it now says the community page shows "No notes yet" as of 1 December.
- **Accuracy (major)**: the Fourier claim keeps its "about"; the integer multiplication lower bound is said to rest on an unproved
  assumption; what Lean covers is said as OpenAI's statement; "the paper proves" became "the paper says" or "argues"; mean width
  gets its scaling; the hook no longer says an AI "can find anything inside".
- **Outsider and clarity**: flattening across a cut is shown; the number and its logarithm (the price) are held apart; rule three
  is worked by hand before it is used; the three-site bit is flattened to show it costs one bit per cut; "flat patch" is defined;
  the proof sketch is cut to what can be said truthfully; an algorithm becomes a shared label through the eight schoolbook
  products; the flat value 3 sits beside the tripod's 8/3.
- **Structure**: the roadmap, the three numbered questions, the "part" cards and the numbered cautions are gone; the six-paper
  scene is split and all six are named.
- **Sync**: the live tally read 2 against 8 while the voice said "twice as often"; the reveal now passes a thousand lines first.

Declined: memes or GIFs on a schedule (the owner dropped them from the last explainer; `critics.md` says when one is allowed);
the narrator's speed (the owner's fixed 1.0); moving the Claude disclosure earlier (it pays off reference [12]).

## Round 2: 1 blocking, 17 major; nine critics (accuracy, outsider and clarity Opus, the rest Sonnet)

| Critic | Verdict | Blocking / major / minor |
|---|---|---|
| accuracy | fail | 0 / 3 / 7 |
| clarity | fail | 0 / 1 / 7 |
| consistency | fail | 0 / 1 / 6 |
| engagement | fail | 0 / 1 / 5 |
| novelty | fail | 0 / 3 / 3 |
| outsider | fail | 0 / 2 / 5 |
| pacing | fail | 0 / 4 / 4 |
| sync | pass | 0 / 0 / 4 |
| visuals | fail | 1 / 2 / 2 |

The outsider could restate all five acts. Fixed:
- **Visuals (blocking)**: in 07b-label a chip covered "the answer" and two lines printed through it; the overlap check does not
  see drawn labels.
- **Accuracy**: "Guillen's test for outside" was not his: in his Euler example the outside part is a new method that came with a
  new question, and 08c now says that. The matrix multiplication status now carries that OpenAI says a narrower version is
  formalized. "None of this makes your code faster" was cut: the Fourier paper does claim fewer operations than the FFT; the
  caution now says these are counts of idealized operations, not running times on real hardware.
- **Outsider and clarity**: the convention "a label with r values gets the number r" clashed with the per-bit price in 07c and was
  cut; the bound is said to hold for any legal number before the tripod; the Fourier and integer claims name what they count.
- **Consistency**: one quantity had four names; "cost" is now defined as the price, once, in 04aa.
- **Novelty and pacing**: seven scene-opening questions became statements; 05a and 07d were split; stills and short cards.

Declined, in addition: a late verdict act and a closing callback (the subject chooses them).

## Round 3 (the cap): 2 blocking, 5 major; eight critics (pacing and consistency Sonnet, the rest Opus)

| Critic | Verdict | Blocking / major / minor |
|---|---|---|
| accuracy | fail | 1 / 0 / 1 |
| clarity | fail | 0 / 1 / 2 |
| consistency | pass | 0 / 0 / 4 |
| engagement | fail | 0 / 1 / 5 |
| novelty | pass | 0 / 0 / 4 |
| outsider | pass | 0 / 0 / 3 |
| pacing | fail | 0 / 1 / 9 |
| visuals | fail | 1 / 3 / 2 |

The outsider, a civil engineer who works in NumPy, restated all five acts "from what the video put on screen". Clarity: "the
video teaches cleanly from start to finish" bar one line.

| Finding | Severity | Outcome |
|---|---|---|
| accuracy-27: 07da called a lower bound from the same unrefereed paper "a known limit" (a round 2 edit of mine brought it in) | blocking | fixed: "a lower bound the same paper argues for separately", voice, screen and `sources.md` |
| visuals-r3-1: the chart's key said dashed means schematic, but the draw-on animation made that segment solid and left the reproduced 9/4 bound as the only dashed line | blocking | fixed: the segment is revealed without losing its dashes |
| clarity-20, outsider-22: "Lean" used in 07da before it is introduced; "without division" unexplained | major | fixed: "a narrower version is checked by machine, in the proof assistant Lean: one that only counts algorithms that add, subtract and multiply" |
| pacing-2, engagement-11: Lichtman's card still for about 23 s, half of it never voiced | major | fixed: two cards, clauses underlined as read, the second cued at "You can't weigh" |
| visuals-r3-2: the cut runs through a label in 04a | major | fixed |
| visuals-r3-3: two chips sliced at the bottom in 05b | major | fixed |
| visuals-r3-4, engagement-15: a lone chip for 9.5 s in 08c; "who asked" shown only as text | major | fixed: the Euler picture and 02b's "build a theory" card return |
| accuracy-28: "These papers count operations" covered the sunflower paper | minor | fixed: "Five of these papers" |
| consistency-r3-1: "legal number" never defined in a sentence | minor | fixed: one clause in 04aa |
| consistency-r3-2: tips and sites | minor | fixed: "Put the three sites at the three tips" |
| consistency-r3-3: two price bars in hull blue | minor | fixed |
| outsider-20, pacing-10: the length-6 wire unlabelled; two cards cut short | minor | fixed |
| outsider-21: why a faster algorithm rules the tripod out | minor | fixed: "since the tripod's ratio, nine fourths, would then sit above omega" |
| novelty-10: the contradiction bars return without a callback | minor | fixed: "the same move as with the flat patches" |
| novelty-11: signpost openers | minor | partly fixed (07a opens on the action) |
| novelty-12: the family tour repeats one move | minor | partly fixed (the minus sign flips for the permanent) |
| novelty-2: entrance variety | minor | accepted. The builder's "54%" counted hidden timing markers; of what a viewer sees, up, fade and pop are 72% of entrances (about 76% with scripted fade-ins). The critic passed it because every moment that carries the point has its own motion |
| clarity-16: the factor between the shadow's 5.04 and the scaled 7.92 is not shown | minor | accepted: the voice says "scaled so that a single wire comes out at its own length" |
| clarity-21: a long sentence on the related work | minor | fixed: split, with "legal number" |
| engagement-10: Lichtman's claim told in the hook and read in 02c | minor, taste | accepted: the hook paraphrases, 02c quotes |
| engagement-12, pacing-8: the six-paper tour and the proof-status scene are dense | minor, taste | accepted: the owner asked for what was built on the paper and for the criticism |
| engagement-13, engagement-14 | minor, taste | accepted |
| pacing-1: 27 of 35 scenes above the density line | minor | declined: the narrator's own rate at the owner's fixed speed |
| pacing-4, pacing-5, pacing-7, pacing-11 | minor | accepted |
| consistency-8, visuals-r2-4, visuals-r3-5: label placement, top-heavy layouts, polish | minor, taste | partly fixed; the rest accepted |

## At the cap

Passed: sync (round 2), consistency, novelty and outsider (round 3). Failed at the cap on small, objective findings, all fixed
after the round: accuracy (one line), visuals, clarity (one line), pacing and engagement (the same card). The floor cannot ship
open, so accuracy was re-run past the cap on the changed scenes, and visuals with it because its blocking finding was a picture
that mislabelled a result (below).

Every decline rests on one of these: the owner fixed the narrator's speed at 1.0; the owner dropped memes from the last
explainer; the owner asked for what was built on the paper and for the criticism; the subject chooses the verdict act and the
closing band.

## Re-checks past the cap

**Accuracy: pass, 0 blocking, 0 major, 2 minor (Opus, the changed scenes only).** accuracy-27 and accuracy-28 are fixed; both
Lichtman cards match the source word for word. The two new minors are fixed: six check marks on the papers in 08c could read
as six verified results and now say "claimed" (accuracy-29); a `sources.md` row still said "a known limit" (accuracy-30).

**Visuals: pass, 0 blocking, 0 major, 3 minor (Sonnet, the changed scenes only).** visuals-r3-1 to r3-4 are fixed. Accepted, all
minor: two beats that are a chip on a quiet frame (the date in 02c, the Lean line in 07da), a grid label crossing the shadow
line during the rotation in 05b, and top-heavy layouts. The critic did not open 02c, 04aa or 07f; the builder (Fable) looked at
02c's two cards and 08c's six tiles in the frames, which is a builder's glance and not a critic's verdict.

Clarity, pacing and engagement each failed round 3 on one major (the Lean line; the Lichtman card), fixed after the round and
not re-run: the cap was reached and neither is on the floor. They are recorded as fixed, not as passed.

Narration: 35 scenes, 361 sentences, 1,770 s (29:30). Hear-back flags one take at 97% (02b, the Euler sentence); the second
listen flags only the letters x and y in 03c, which are site names. Nobody has listened by ear.

Critic spend: about 1.6M tokens in round 1, 1.7M in round 2, 1.6M in round 3 and 0.3M for the two re-checks.

## The upload package: pass with fixes

A fresh package critic (Sonnet) failed the first package on 0 blocking, 4 major, 6 minor; facts, chapters, the quote and the
credits held. Fixed: the titles repeated the thumbnails' words (the lead title now names the tensor paper and the 9/4 claim);
thumbnail A's band was not the hull of its dots and its speed lines stated "outside" as fact; thumbnail C did not show the
topic; the description announced itself. Also fixed: "in the plane" on half the band, "I could not find a published check",
the voice named as synthetic in the credits, Euler's picture credited as a painting. Not re-judged after the fixes.

Final render: `out/outside-the-hull.mp4`, 1,770 s (29:30), -14.61 LUFS integrated. `npm run check` passes and `npm run overlaps`
finds none.
