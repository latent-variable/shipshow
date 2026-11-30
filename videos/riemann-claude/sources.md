# Sources: Claude and the Riemann hypothesis

A YouTube explainer for a general audience (a smart high-schooler): what the Riemann hypothesis (RH) is and why it matters, what Levent Alpöge claimed on 2026-11-20 (a proof, found with Anthropic's Claude, of RH and of the Generalized Riemann Hypothesis, GRH, for Dirichlet L-functions), how Claude was used, what the Lean formal check does and does not establish, what named mathematicians have said, and how far to trust it today (2026-11-30). This file is the research record: every claim the video makes must trace to a key below. All retrievals are dated 2026-11-30. A claim only a reporter or a summary page makes is marked **reporter**; a claim I could not read verbatim is marked **second-hand**.

How each source was read: "read" means I fetched the page or PDF myself with curl and read the text. "summary" means the page came back only through a WebFetch summarising model, so the wording is a paraphrase, not a verbatim quote, and must be re-read before the video quotes it.

## Sources of record

| Key | Source | Read |
|---|---|---|
| A | Levent Alpöge, four-page announcement, https://alpo.ge/remark.pdf (PDF, 4 pages, retrieved 2026-11-30; the page numbers below are the PDF's) | read, whole text |
| RU | Michael Rubinstein (Waterloo), "Alpöge/Claude proof of the Generalized Riemann Hypothesis", https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/ (retrieved 2026-11-30). Links: outline of the shortened proof (45 pages, v1.5, 27 Nov 2026), guide to the zeta-function case (265 pages, v2, 22 Nov 2026), his own checks, and others' checks | read, whole page. The two papers were not opened |
| RV | Rubinstein's check of the original Lean proof, https://mrubinst.github.io/grh-lean-verification/ (all checks complete 2026-11-21; checks run with Claude Code) | read, statements and checklist |
| SU1 | Andrew Sutherland (MIT), "RH Lean proof: verification files", https://math.mit.edu/~drew/grh/ (page last updated 2026-11-27 17:27 UTC) | read, summary table |
| SU2 | Andrew Sutherland, "Shorter Lean proof ... verification files", https://math.mit.edu/~drew/shortgrh/ (last updated 2026-11-27 17:27 UTC) | read, summary table |
| LB | Lean FRO and Mathlib Initiative, "Lean verification of the Riemann Hypothesis", joint statement, Lean community blog, 2026-11-21 13:55, https://leanprover-community.github.io/blog/posts/riemann-hypothesis/ | read, whole post |
| SE | Luke Sernau, github.com/lsernau/grh-lean (created 2026-11-25T20:42:55Z; single commit `72fead102` at 2026-11-25T20:38:07Z, "Lean proof of GRH"), README via `gh api` | read, README |
| NR | Naskręcki et al., "riemann-rev", https://nasqret.github.io/riemann-rev/ and github.com/nasqret/riemann-rev README (status record as of 2026-11-20 23:51 UTC, write-up edition 34 of 2026-11-28). Written by AI agents, not a mathematician's referee report, and says so | read, README and site |
| TA | Terence Tao, "Unforced Euler singularity, unforced Navier-Stokes singularity, and the Generalized Riemann Hypothesis", blog, 2026-11-20, https://terrytao.wordpress.com/2026/11/20/unforced-euler-singularity-unforced-navier-stokes-singularity-and-the-generalized-riemann-hypothesis/ | read, the post body |
| TP | Anurag Sahay, Will Sawin, Lior Silberman, guest post "G.R.H. Polymath", on Tao's blog, 2026-11-24, https://terrytao.wordpress.com/2026/11/24/g-r-h-polymath/ | read |
| QU | Konstantin Kakaes, "Transformation" (Quanta Magazine weekly dispatch, math and AI, with dated updates), https://www.quantamagazine.org/updates/transformation/ | read, Nov 20 to Nov 24 entries |
| NA | Davide Castelvecchi, "Mathematicians astounded by AI and human-written proofs of iconic Riemann hypothesis", Nature news, 2026-11-20, updated 2026-11-23, https://www.nature.com/articles/d41586-026-03812-7 | Paywalled after the first paragraph. Read: headline, standfirst, first paragraph, the update note. Everything else from Nature comes **second-hand** through SD below |
| SD | SteamDB AI desk, "Riemann proof with Claude: 'a historic milestone' if it checks out, 'garbled' as released", https://steamdb.com/en/ai/riemann-proof-mathematicians-split | summary. Aggregator that reports Nature, the New York Times and others. Use only to locate quotes, then verify at the original |
| WK | Wikipedia, "Alpöge's proof of the Riemann hypothesis", plain text via the MediaWiki API, retrieved 2026-11-30; also "Riemann hypothesis" and "Generalized Riemann hypothesis" the same way | read. A tertiary, fast-changing page: use it to find primary sources, never to cite a number alone |
| AN | Anthropic, "Claude has improved on a longstanding lower bound for the fraction of zeros of the Riemann zeta function that satisfy the Riemann hypothesis", Published Aug 10, 2026 (changelog: updated Aug 13, 2026), https://www.anthropic.com/news/riemann-zeta | read |
| SA | Joseph Howlett, Scientific American, 2026-08-12, https://scientificamerican.com/article/no-ai-didnt-just-solve-the-thorniest-problem-in-math (headline from the URL) | summary |
| CL | Clay Mathematics Institute: "Riemann Hypothesis" problem page https://www.claymath.org/millennium/riemann-hypothesis/ ; "The Millennium Prize Problems" https://www.claymath.org/millennium-problems/ ; "Rules for the Millennium Prize Problems" https://www.claymath.org/millennium-problems/rules/ ; news index https://www.claymath.org/news/ | read |
| BV | John Baez, "Masullo on the Riemann Hypothesis", Azimuth, 2026-11-22, https://johncarlosbaez.wordpress.com/2026/11/22/masullo-on-the-riemann-hypothesis/ | read, the first part |
| IB | Sascha Brodsky, IBM Think, published 2026-11-20, updated 2026-11-23, https://www.ibm.com/think/news/anthropic-claude-riemann-hypothesis-math-proof | read (curl, 2026-11-30) for the Maynard and Lamzouri quotes (V1, V4); summary otherwise |
| SI | SiliconANGLE, 2026-11-20, https://siliconangle.com/2026/11/20/anthropic-researcher-claims-to-have-proven-riemann-hypothesis-using-claude/ | summary. Its figures ("more than 250,000 pages", "millions of lines") are Alpöge's own early numbers; see claim 2.9 |
| PH | AFP via Phys.org, 2026-11-20, https://phys.org/news/2026-11-anthropic-claude-math-greatest-riddle.html (author line: Alex Pigman, Thomas Urbain) | summary |
| YA | Dallas Express, via Yahoo News, 2026-11-21, https://www.yahoo.com/news/science/articles/anthropic-mathematician-claims-claude-helped-190054374.html | summary. Low weight, a rewrite of other reports |
| MC | "The Riemann Hypothesis Claim" account, https://mean.ceo/tpost/riemann-hypothesis (dated 21 Nov, updates through 29 Nov) | summary. A secondary aggregator that mixes up Brian Conrey and Brian Conrad. Used only as a pointer to the Vakil and Baez posts, never as a source |
| S | Searches run 2026-11-30 | See Gaps |

## Terms

| Say | Means | Not |
|---|---|---|
| the Riemann hypothesis | the claim that the nontrivial zeros of the Riemann zeta function all have real part 1/2 (WK; CL: "all the 'non-obvious' zeros of the zeta function are complex numbers with real part 1/2") | |
| the generalized Riemann hypothesis, GRH, for Dirichlet L-functions | the same claim for L(s, χ) for every Dirichlet character χ; RV: "RH is the case N = 1". The case the claim covers | not GRH for Dedekind zeta functions or automorphic L-functions (RV, below); A mentions only an "expect, with more time" for the Extended RH |
| Lean, Mathlib, a kernel | Lean is a proof checker for mathematics; Mathlib its shared library; the kernel the small program that rechecks every step (LB, SU1) | |
| the claimed proof | the Lean archive and its five theorems (RV), not the four-page note, which experts call confusing (QU) | |
| a prime | a whole number above one you can't get by multiplying two smaller whole numbers (CL 6.1) | |
| the smooth curve | the prime number theorem's average count, drawn as Gauss's li(x) (WK 6.3); on screen "the average" | not "the prediction line", "the trend" |
| the wobble | how far the real prime count strays from the smooth curve, π(x) − li(x) (CL 6.3: "the deviation from the average") | not "the error", "the noise" |
| the zeta function | ζ(s) = 1 + 1/2^s + 1/3^s + … (CL 6.1) | not "Riemann's function", "the formula" |
| a zero | a point where the zeta function equals zero (CL 6.2) | not "a root", "a solution" (Riemann's own "Wurzeln" is shown only in his quote) |
| the obvious zeros | the trivial zeros −2, −4, −6 … (CL: "non-obvious"; WK: "trivial zeros") | not "trivial" in speech |
| the line | the critical line, real part 1/2: "half a step east" on the map (CL 6.2, WK) | not "the critical line" in speech; "the critical line" small on screen |
| the map | the complex plane: a point is so far east, so far north (the video's own picture; WK: complex numbers ½ + it) | not "the plane" |
| the generalized hypothesis | GRH for Dirichlet L-functions (RV 1.6), said as "the generalized Riemann hypothesis" or "the generalized version" | never "the grand", "the extended" |
| a lane | the primes with one last digit (my example of an arithmetic progression, 6.11) | |
| Lean, a checker | Lean is the proof checker (LB); "checker" means Lean only | |
| the Lean files | the archive Alpöge posted (1.1, 1.3) | not "the Lean", "the archive", "the code" after 01 |
| a kernel | Lean's small core checking program; the independent programs that accepted it (LB, SU1) | not "a checker", "a verifier", "a validator" |
| Alpöge's role | "a mathematician at Anthropic", everywhere | not "one of Anthropic's mathematicians" |
| Mathlib | Lean's shared maths library, "Lean's shared library, Mathlib" on first use (LB) | |
| the squeeze | Chebyshev's principle as Rubinstein's outline states it (RO): a number forced to be divisible by many primes but not too large bounds them | not "the trick" after 07 except "Chebyshev's trick" once |
| theta lifts | Alpöge's and RO's term, said once with "a chain of steps called theta lifts" | |
| Alpöge | spelled Alpöge; `say` respells it as one word, "Alpurgeh" (a hyphen would split it, D55); check the voice step's LISTEN lines | |
| Radziwiłł | spelled Radziwiłł; `say` "Radjivill" | |

## Claims

### 1. What is claimed, by whom, when, where

| # | Claim | Source and quote or location |
|---|---|---|
| 1.1 | On 20 November 2026 Levent Alpöge announced a proof, found with Anthropic's Claude, of RH and of GRH for Dirichlet L-functions; it was released as a Lean formal proof of 175,187 files, about 17 million lines | RU: "On 20 November 2026 Levent Alpöge announced a proof, found with Anthropic's Claude, of the Riemann Hypothesis and of the Generalized Riemann Hypothesis for Dirichlet L-functions. The proof was released as a formal proof in the Lean proof assistant: 175,187 files, about 17 million lines." |
| 1.2 | His own words: a belief, not a certainty; the method "easily extends" to GRH and he "expect[s], with more time, the Extended Riemann Hypothesis too" | A p. 1: "I believe I have, working with Claude, discovered a proof of the Riemann Hypothesis. In fact, the method easily extends much further, resolving the so-called Generalized Riemann Hypothesis, and I expect, with more time, the Extended Riemann Hypothesis too. Claude and I have also formalized the arguments without assumptions." |
| 1.3 | Posted on his personal website as a four-page note plus the Lean archive in 14 parts (`lean.tar.gz.part01` to `part14`), not on arXiv or in a journal | A p. 1 footnote 1: "https://alpo.ge/lean.tar.gz.part01, ..., https://alpo.ge/lean.tar.gz.part14"; QU: "uploaded a plaintive four-page paper to his personal website". The assembled archive is 239,275,554 bytes (RV) |
| 1.4 | The Lean statements: five theorems with no hypotheses: `riemannHypothesis`, `riemannZeta_eq_zero_re`, `LFunction_ne_zero_of_half_lt_re`, `LFunction_eq_zero_re`, `LFunction_eq_zero_re_of_isPrimitive` | RV, "What exactly is claimed": "Main.lean proves five theorems with no hypotheses" |
| 1.5 | RH is stated using Mathlib's own definition: every zero of ζ other than the trivial zeros -2, -4, ... has real part 1/2 | RV: "RiemannHypothesis is Mathlib's definition ... This says that every zero of ζ other than the trivial zeros −2, −4, … has real part ½." LB: "This statement is part of Mathlib: RiemannHypothesis and has been carefully vetted by experts in Lean and number theory." |
| 1.6 | The GRH covered is for Dirichlet L-functions only: every modulus N, every Dirichlet character χ mod N, Re s > 1/2 | RV: "That is the Generalized Riemann Hypothesis for Dirichlet L-functions. It is not GRH for Dedekind zeta functions or for automorphic L-functions in general. RH is the case N = 1." |
| 1.7 | Timeline from Alpöge's own note: work began 6 Oct 2026, GRH reached 16 Nov 2026. His timeline was supplied by Claude: "a rough timeline Claude provided after a thorough search". Items run from "10/6/26: Stepanov determinant" to "11/16/26: GRH" | A p. 3 to 4, timeline items 1 and 20 (the note also dates many pieces 10/6 to 11/15) |
| 1.8 | He found the result "late Sunday night" and messaged Dario [Amodei]; "the precise timing is horrible"; he denies a cynical reading | A p. 2: "This all happened for me late Sunday night, and I messaged Dario, 'Hypothetically, if I were to have . . . ', eventually asking about my ability to announce." "The precise timing is horrible." "There is an obvious cynical view, to do with the timing, but it is false". QU: Alpöge "says he had obtained the result on Monday November 16, and delayed sharing it for several days" (Quanta's gloss on the dates) |
| 1.9 | He first said a prose version hit 250,000+ pages; on 23 Nov he said that was a joke | A p. 2, footnote 2: "I of course amused myself, and hit 250,000+ pages." QU (update, Nov 24): "Alpöge now says that he was joking, and that 'I find big number extremely hilarious.'" Several early reports (SI, YA, MC) repeat the 250,000 figure as fact: **reporter**, wrong |
| 1.10 | Why only Lean: "It being obviously inappropriate to attempt to post some massive unreadable travesty of 'slop', I decided to only present Lean." The argument is "incredibly long at the moment" and no readable paper exists | A p. 1 to 2 ("The argument is incredibly long at the moment, and while its formalization is finished and it is routine to produce a huge, unreadable document containing sufficient detail, in my view of my path I have just taken a step."), p. 2 |
| 1.11 | He admits he does not yet command the neighbourhood of the mathematics | A p. 2: "I am presenting the world with a complete argument before having mastered a massive neighbourhood around its mathematics." A p. 3: "I personally have little mastery of automorphic forms on higher rank groups". A p. 3 fn 4: "The parts in which Claude is the expert and not me I am sort of paraphrasing a 'slop' summary, which might make zero sense, and I apologize, though the Lean should suffice to clarify everything." |
| 1.12 | The Clay Institute rule for a prize: publication in a Qualifying Outlet, two years after, general acceptance | CL rules: "Before CMI will consider a proposed solution, all three of the following conditions must be satisfied: (i) the proposed solution must be published in a Qualifying Outlet (see §6), and (ii) at least two years must have passed since publication, and (iii) the proposed solution must have received general acceptance in the global mathematics community" |
| 1.13 | Clay still lists RH as an active problem; no Clay news item on the claim as of 2026-11-30. (Clay's news index shows its 2026 items about Fields Medals and prizes; I found nothing about RH or Alpöge.) | CL problem page shows "Active" under the title; CL news index read 2026-11-30. An absence in a page I read, not a statement by Clay |

### 2. How Claude was used

What Alpöge says (A, first person) is separated from what reporters say.

| # | Claim | Source and quote or location |
|---|---|---|
| 2.1 | Which Claude: "an internal version of Claude", no model name or version published. Tao: "using an internal AI model". The August result used "an unreleased research version of Claude" (not necessarily the same model; no source says it is) | WK, Development ("He used an internal version of Claude."); TA ("Levent Alpöge, using an internal AI model, has generated an (enormous) Lean-only proof of the Generalized Riemann Hypothesis."); A names only "Claude" |
| 2.2 | Duration: about six weeks, 6 Oct to 16 Nov 2026, "in recent months" of working with Claude | A p. 3 to 4 timeline; A p. 1: "Claude and I have had a great time together with such breadth in recent months" |
| 2.3 | Human role in his words: he set the strategy and the setting; Claude then took over | A p. 1: "I had us on the line of combining two quite different ideas present in a toy setting, one of which was already new and shocking ... I guided us to the right situation analogous to that toy setting, and then Claude began to leave me in awe." And: "this time Claude far outpaced me near the finish line. No, Claude flew, and danced, and sparkled near that finish line." |
| 2.4 | He had prepared for decades | A p. 1: "It was my secret in my student days that my plans were for this problem in decades, which meant then that I tried to become familiar with all tools that I could possibly recognize in the problem when it was time." |
| 2.5 | "Tens" of moments where Claude contributed ideas; he gives one: Claude's suggested length of the chain of theta lifts for a sum of length X was the square root of X | A p. 1: "Tens of such occurred, but I will give one line ... for the von Mangoldt sum of length X, Claude's suggested length of chain of theta lifts, in view of each mimicking multiplicity, was √X. (And yet, what else could it be?)" |
| 2.6 | Claude produced the formalization with him: "Claude and I have also formalized the arguments without assumptions." Nothing in A gives numbers of attempts, hours, tokens, cost, agents or how many Claude instances ran | A p. 1; no workflow details are in A (the whole PDF was read) |
| 2.7 | A qualified remark that the experience was iterative with a human steering: Quanta contrasts it with OpenAI's October release | QU (Kakaes): "Instead, Alpöge's mathematical expertise played a major role in repeated, iterative attempts with Claude to move closer to the result." Also QU: the result "unlike other recent AI-powered results seems to have required the expertise of the human guiding it". Quanta's reading; **reporter** |
| 2.8 | WSJ reported Claude did not work autonomously | WK: "The Wall Street Journal wrote that Claude did not work autonomously and that Alpöge guided the model." Second-hand: I did not read the WSJ |
| 2.9 | The Lean archive is large because it is machine-written and uncleaned: Alpöge's own words | Alpöge on X, as quoted in WK: "the Lean is full of garbage obviously, but compiles ... Mea culpa..." (WK, "On the mathematical content"; I did not open his X post, so **second-hand**) |
| 2.10 | The earlier August result, for contrast: sessions, tokens, subagents, human role | AN: "found the new lower bound over two sessions in Claude Code, using a total of 31 million output tokens"; "Initially, Claude generated and tried 650 ideas, none of which worked"; "it spent a day and a half coordinating about 60 Claude subagents"; Jarred Sumner (non-mathematician) "prompted Claude to 'take a real stab' at the hypothesis itself" and his input "was mostly limited to sending Claude messages of encouragement". Alpöge appears there only as one of two reviewers: "Levent Alpöge and Ralph Furman, two of Anthropic's own mathematicians, examined Claude's work". This is the August project, not the November proof |
| 2.11 | Anthropic's position on the November claim: no official Anthropic statement or post found; Anthropic did not respond to Nature or AFP at first | NA via SD: "Anthropic did not respond to Nature's request for comment right away" (**second-hand**); PH (summary): "Anthropic did not immediately respond to AFP's request for comment." QU says Alpöge's announcement is "his own". The Sernau repository is by an Anthropic employee, Apache 2.0 licensed, "Copyright 2026 Anthropic, PBC" (SE) |
| 2.12 | Alpöge's own words on how he sees the work | A p. 1: "this time Claude far outpaced me" and "what I saw during the course of progress so amazed me that I believe it is one dawn across science of something far greater" |

### 3. The core idea of the proof, as far as sources explain it

A has one honest statement of the idea; RU, NR and WK give a reduction. No source offers a short plain-language reason. Never say more than this.

| # | Claim | Source and quote or location |
|---|---|---|
| 3.1 | Alpöge's own: the argument is "a descendant" of Stepanov's method for the function-field case of RH; "multiplicity" is the hard thing to find over the integers (he compares it to "differentiating whole numbers"); the tool he reached for is chains of theta lifts, whose length does the job of multiplicity | A p. 1: "In Stepanov's argument resolving Riemann over function fields one uses a divisor involving multiplicity. This argument is a descendant of Stepanov's, but multiplicity is hard to find over the integers, corresponding to something like differentiating whole numbers. The simple, new, Fourier-analytic ideas in the toy setting led us to examine chaining theta lifts if we were to have the same tricks recur but work in a natively automorphic manner." |
| 3.2 | The earlier setting is RH over function fields (curves over finite fields), already proved by Weil, with a Stepanov-style proof as a simpler route | WK: "The name is also used for some closely related analogues such as the Riemann hypothesis for curves over finite fields, which was proved by André Weil around 1940." A p. 2 refers to "the qN = M k + R sign-only proof of Weil and Deligne" (his words; not explained for a lay reader) |
| 3.3 | RU's reduction: RH reduces to a one-sided bound for a sum over primes that are inert in an imaginary quadratic field; the first three reduction steps are proved in his paper; the fourth, a zero-density estimate, is outlined | RU (outline paragraph): "Steps 1–4 reduce the Riemann hypothesis to a one-sided bound for a sum over the primes inert in an imaginary quadratic field; the first three are proved in the paper, and the fourth, a zero-density estimate, is outlined. Steps 5–10 explain the mechanism and deduce that bound from three theorems, A, B and C, of the Lean development." The three theorems "rest on the formal proof": not proved in the paper |
| 3.4 | NR's one-line map: GRH follows from a one-sided bound for primes; the bound comes from a "main inequality" with about √x theta lifts ("the saving x^(-1/2) is 1/m"); the main inequality comes from one covolume bounded from both sides; the main term "appears in both bounds and cancels" | NR README, "How the argument goes, in five lines" and "The main amount appears in both bounds and cancels." Written by AI agents, not refereed |
| 3.5 | The same two ideas appear in WK's proof-strategy section: a smoothed prime-counting error is bounded; "Each transfer increases the divisibility of periods of automorphic forms"; one error grows like m, the other shrinks like x/m, choose m of order √x for square-root cancellation | WK, "Proof strategy" (tertiary, built by Wikipedia editors from RU and AI summaries). Do not quote numbers from it |
| 3.6 | Early expert descriptions of its breadth | TA: "(which, from very initial analysis, appears to use the full power of modern developments on the Langlands program and arithmetic geometry)". QU quoting Filippo Nuccio (Jean Monnet University) on the Lean Zulip: "WOW, this is gorgeous: it basically contains all number theory produced in the last 50 years, in all branches of the discipline." And Alpöge: "An astounding amount of mathematics is present in the argument, far more than I had imagined would be necessary as a student. My intuition insists it will be massively simplified, likely immediately." (A p. 1) |
| 3.7 | What the proof reuses: of the 300,000-line readable edition, 177,492 lines are a library of known results and 122,410 are the new argument | WK (Development), from the repository documentation; NR table gives 177,489 and 122,391 "lines of code" for the readable edition. Different counts of the same thing; if used, use NR and name it |
| 3.8 | **No source gives a plain-language explanation of why the method works.** Alpöge writes that he does not yet command it (claim 1.11); Radziwiłł says it "doesn't answer" the question "why?" (claim 4.8) | See Gaps |

### 4. Verification: what is checked and what is not, and who said what

| # | Claim | Source and quote or location |
|---|---|---|
| 4.1 | First to compile the Lean archive: Andrew Sutherland (MIT), finishing "shortly before noon" on 20 Nov; Simon DeDeo (CMU) later that day. Sutherland ran his checks with Claude Code | QU: "Andrew Sutherland at the Massachusetts Institute of Technology was the first; he finished shortly before noon. A few hours later, Simon DeDeo at Carnegie Mellon University also succeeded". SU1: "Andrew Sutherland (MIT), checks run with Claude Code."; his table: compile "zero errors; finished 16:43:21 UTC on 20 November" |
| 4.2 | What the original check found: all 175,187 modules compile; the five theorems depend only on Lean's three standard axioms (`propext`, `Classical.choice`, `Quot.sound`); every module replayed through the kernel and accepted; an independent second kernel (nanoda) accepted 1,484,729 declarations | RV result: "All 175,187 modules compile. The five theorems depend only on Lean's three standard axioms. A replay of every module through Lean's kernel accepted all 175,187. The independent kernel nanoda checked the 1,484,729 declarations that the theorems depend on, with no typechecker errors." RV also: "sorryAx ... is not among the 1,478,198 declarations". Checks run by Claude Code (RV footer) |
| 4.3 | Sutherland's fuller summary: two independently written kernels (nanoda, con-leche) accept the full export; lean4lean accepts every module; the comparators confirm all five theorems against the challenge; "Comparator v4.33.0 reports 'Your solution is okay!'" | SU1, Summary |
| 4.4 | The Lean FRO and Mathlib Initiative statement: "We have full confidence that Alpöge's proof of the Riemann Hypothesis is correct, and we congratulate him on this achievement." It lists four criteria, all satisfied, and says the checks "ran on an inert export of the proof, out of reach of hypothetical malicious code in the Lean proof sources" | LB (2026-11-21): "We hereby certify that both the statement and the proof of the Riemann Hypothesis are correct." Statement matching "was compared against the theorem proved by Alpöge using two independent tools (comparator and con-leche –compare), both confirming that the theorem proved in Alpöge's library is exactly Mathlib's statement of the Riemann Hypothesis." LB speaks of RH; it does not name GRH. RV and SU1 cover the GRH statements |
| 4.5 | The "MIT mathematician" is Andrew Sutherland. What he ran: a sandboxed `lake build`, `#print axioms`, a kernel replay of every module, exports checked by nanoda, con-leche, con-ron and lean4lean, and Lean's `lake comparator` (statement match plus all checkers) | SU1 and SU2 tables. Note the page is by Sutherland with Claude Code running the commands; "checks run with Claude Code" is on the page |
| 4.6 | What a Lean check does not establish: whether the formal statement means what we intend (it is checked against Mathlib's own definition, but one still relies on Mathlib's definitions of ζ and L-functions), whether the checkers have bugs (hence several independent ones), and above all why the theorem is true | RV: "This assumes only that the Lean kernel (checked twice, by independent implementations) is sound and that Mathlib's definitions of ζ and of Dirichlet L-functions mean what they are supposed to." NR: "A kernel certifies that the theorem follows from the axioms. It does not explain why, and it is no substitute for mathematicians reading the argument." NR table: a kernel check does not establish "*why* the theorem is true, or that mathematicians understand the argument." |
| 4.7 | The Sernau README says plainly: "The proof has passed machine checks only ... No mathematician has read it through, and no paper comes with it." | SE, "Status" (README at commit `72fead102`, 2026-11-25) |
| 4.8 | Skeptic, on understanding: Maksym Radziwiłł (NYU) | QU, quoting an email: "If the symbols are right and follow the rules, then the symbols are a valid proof." But that is "not really the goal"; the four-page writeup contains "nonsensical statements"; "The object of mathematics as the rest of science is really the question 'why?' and this doesn't answer it at all." |
| 4.9 | Anonymous expert, in Quanta: the note is hard to take seriously except that the Lean exists | QU: "The broad-stroke arguments that Alpöge described in the note on his website don't make sense to experts in the field. As one wrote to me: 'It reads like it was written by an insane person. The only reason to take this seriously is the Lean formalization.'" Unnamed, so use sparingly |
| 4.10 | Andrew Granville (Université de Montréal), per Nature, on the four-page note: "What he released is garbled"; a clearer write-up should have come first. Also linked the timing to Anthropic's share price (Alpöge's note denies a cynical reading, claim 1.8) | NA via SD (**second-hand**; the Nature page past the first paragraph is paywalled and I did not read the quote there; SD is a summary). Re-verify the exact wording before the video quotes it |
| 4.11 | James Maynard (Oxford, Fields medallist), per Nature: "If this fully checks out, it is clearly a historic milestone in mathematics." and "I suspect that the proof will turn out to be correct." (IBM and SD both attribute the first sentence to him) | NA via SD (**second-hand**); IB (summary): Maynard "said that if the proof holds up, it would be 'a historic milestone in mathematics.' He suspects it will prove correct but said checking the Lean verification will take time." The two sources paraphrase differently: re-verify |
| 4.12 | Tao: "an (enormous) Lean-only proof"; "appears to use the full power of modern developments on the Langlands program and arithmetic geometry"; "I imagine the digestion process will take some time, though in this case at least we have a human author to communicate with to assist with this task." | TA, 2026-11-20, whole paragraph read |
| 4.13 | Tao's blog hosts a call for a "G.R.H. Polymath": goals include "Obtaining a human-readable and understandable proof of RH and GRH"; "Last Friday Levent Alpöge announced a Lean certicate containing a proof of the Generalized Riemann hypothesis." | TP (2026-11-24; guest post by Sahay, Sawin, Silberman; Tao notes it is a guest post). Public forum rh-polymath.zulipchat.com |
| 4.14 | Martin Bridson, president of the Clay Institute, called it "an announcement of historic significance" and said understanding would take time | WK (tertiary; no source for the exact venue). **Second-hand, not verified**. Do not quote without finding the original |
| 4.15 | Brian Conrey (AIM), per AFP: "a monumental moment in human history", but he had not seen a manuscript, and "there will be simpler ways to do it" | PH (summary, 2026-11-20). The summary page has quotation marks around those phrases; re-verify. Early (day-one) comment; he had seen only the note |
| 4.16 | Youness Lamzouri (Lorraine), IBM: "just in awe"; cautions that mathematicians may need months or years to understand the proof | IB (summary). Day-one reaction |
| 4.17 | Brian Conrad (Stanford) reportedly told the New York Times that releasing a proof Alpöge does not fully understand was "frankly completely outrageous" | SD, via The Next Web reprinting the NYT: **second-hand twice**; NA does not carry it. Do not use as a quote unless verified at the NYT |
| 4.18 | Peter Sarnak, a mathematician Alpöge consulted, called it a human-AI victory but stressed human understanding and worried about companies monopolising theorems | WK ("On the role of the AI"), tertiary. **Second-hand, not verified** |
| 4.19 | Nestor Guillen (NYU), per AFP, praised Alpöge for being candid that he did not fully understand it, and said it showed AI as a tool rather than a "machine god" | PH (summary). Verify |
| 4.20 | Others who have checked or reproduced: Michael Rubinstein (Waterloo), Elliot Arledge, Bartosz Naskręcki's "riemann-rev"; Simon DeDeo's full kernel replay (175,187 of 175,187) | RU "Verifications by others"; NR dashboard: "4 parties outside the reading project report accepting runs of their own, from their own builds" |
| 4.21 | No mathematician has refereed or confirmed the mathematics as of 2026-11-30; the status is "announced, machine-checked, not yet refereed" | NR badge/README: "status: announced, machine-checked, not yet refereed"; SE: "No mathematician has read it through"; RU describes its own expository papers as "a work in progress". NR is AI-written (says so) |
| 4.22 | A comparison point on how Lean checks can still go wrong: a verified proof is only as good as the statement | TA is silent on this; but see RV above, which reads the statements by hand and compares them with an independent challenge file. Tao also has an Oct 9 2026 post on Lean reliability: "What mathematicians should know about the Lean Theorem Prover: questions of reliability and AI" (title seen in the sidebar of TA; **not read**) |

### 5. Sernau's shorter proof, the August partial result, and the separate human proof

| # | Claim | Source and quote or location |
|---|---|---|
| 5.1 | Luke Sernau (with colleagues at Anthropic and Claude) published a much shorter Lean proof of the same five theorems on 2026-11-25; the GitHub repository `lsernau/grh-lean` was created 2026-11-25T20:42:55Z with one commit at 20:38:07Z | SE (via `gh api`): "The proof is based on Levent Alpöge's, with Claude ... This repository is a shorter version, produced in collaboration with my colleagues at Anthropic, and Claude." "Research artifact. Not maintained and not accepting contributions." Apache 2.0, Copyright 2026 Anthropic, PBC |
| 5.2 | Two editions: a readable one of about 300,000 lines (`grh/`) and a compact one of about 76,000 (`grh-compact/`); the original is 175,187 files and 17,374,215 lines. The five theorems are the same ("theorem statements are identical to those of the original") | SE, "Two editions"; RU: "a rewriting of the Alpöge–Claude development in about 76,000 lines (compact edition) or 300,000 lines (readable edition). Its theorem statements are identical to those of the original." Counts of lines vs lines of code differ: SU2 table, readable 803 files, 477,124 lines, 299,902 lines of code; compact 794 files, 112,827 lines, 76,149 lines of code |
| 5.3 | Only 24,850 lines of the compact edition's code are the new argument (1,571 theorems); the rest is a background library | NR README table. AI-assisted reading project: label as such |
| 5.4 | Checks of the shorter proof: all 794 modules compile; same three axioms; kernel replay accepts 794; `lake comparator --paranoid` confirmed the statements and "was accepted by all six kernels", reporting "Your solution is okay!", after five hours; Sutherland's sandboxed runs reached the same verdict, and `--paranoid` passed on two machines for the compact edition | RU, "The shortened proof (25 November 2026)", result dated 26 November 2026; SU2 |
| 5.5 | Sutherland also checked an explicit consequence: Schoenfeld's bound |ψ(x) − x| < √x log²x / (8π) for x ≥ 73.2, equivalent to RH, as a Lean theorem derived from the compact edition | SU2 summary: "has also been checked as a Lean theorem derived from the compact edition". A concrete statement of what RH gives about primes |
| 5.6 | August 2026 partial result: Anthropic (post of Aug 10, updated Aug 13) said an unreleased research version of Claude raised the proven lower bound on the fraction of zeta zeros on the critical line from 41.6% to 67.2%, and did not prove RH. "We don't expect that the techniques Claude used will lead to proving the Riemann hypothesis." Later the November proof used different tools and by Alpöge's note came from his own six-week project | AN: "it has increased this bound from 41.6% to 67.2%." and "We don't expect that the techniques Claude used will lead to proving the Riemann hypothesis." Reviewers: Alpöge and Furman (Anthropic); outside experts Brian Conrey and Dan Goldston "generously examined the paper on short notice" (AN does not say they endorsed it). Lean: "passes the standard validation tool comparator", repo `github.com/anthropics/zeta-23-lean` |
| 5.7 | Maynard on the August result: "It seems that the AI has made a genuinely interesting mathematical contribution." And the post was "remarkably restrained in avoiding overhyping" | SA (summary, 2026-08-12), attributing to Maynard. Re-verify wording |
| 5.8 | The separate human-written proof: Alessandro Maria Masullo, a draft of a proof of GRH (including Hecke L-functions), titled "The Music of the Primes", about 940 pages, posted by Ravi Vakil (Stanford, AMS president) on his Math 216 blog on 20 Nov 2026 | BV, 2026-11-22: "On November 20, 2026, two attempts to prove the Riemann Hypothesis appeared. One, by Levent Alpöge working with Claude, exists mainly as 17 million lines of Lean code. The other, by Alessandro Masullo, is a 940-page human-written manuscript that Ravi Vakil posted on his blog". BV links: Vakil, "Hurried announcement: Alessandro Masullo GRH", https://math216.wordpress.com/2026/11/20/hurried-announcement-alessandro-masullo-grh/ ; Masullo, "The Music of the Primes", https://sites.google.com/view/tmotp/home. NA's headline and update note: "Update 23 November 2026: This article has been updated with information about the Riemann proof proposed by Alessandro Maria Masullo." I did not open Vakil's post |
| 5.9 | Status of Masullo's draft: Vakil called it "all human, with no AI" (his characterisation); about eight hours later Vakil added that several people reported problems found with AI help; by 22 Nov Baez's post lists concrete gaps (a gap at the prime 2; the chapter meant to deduce GRH holds placeholders); Conrad told Scientific American the paper is being majorly revised. | MC (summary, **aggregator, second-hand**) and a search summary of BV; BV itself says "along with some problems people have noted". The strength of each point is **not verified**. Say only: a draft was posted the same day and, by 22 Nov, problems with it had been reported (BV) |
| 5.10 | OpenAI context: on 2026-10-06 OpenAI released hundreds of manuscripts, including two proofs of the "quasi-Riemann hypothesis" (a weaker statement: no zeros with real part above some bound below 1; bounds 7/8 and 11/12) | QU (377 results; "two different proofs of a weaker result called the quasi-Riemann hypothesis"); WK RH article (bounds 7/8, 11/12; in Lean, "not independently verified as of October 2026"). Alpöge praises OpenAI's "good taste" in A p. 2 |
| 5.11 | The same-day pairing is why Nature's headline names both ("AI and human-written proofs") | NA: "Mathematicians astounded by AI and human-written proofs of iconic Riemann hypothesis"; standfirst: "Scholars say that the rival claims to have derived a proof for a landmark problem in mathematics will need rigorous checking." |

### 6. Background for the explainer

| # | Claim | Source and quote or location |
|---|---|---|
| 6.1 | A prime is a number not a product of two smaller ones; their distribution "does not follow any regular pattern"; Riemann observed that their frequency "is very closely related to the behavior of an elaborate function" | CL: "Some numbers have the special property that they cannot be expressed as the product of two smaller numbers, e.g., 2, 3, 5, 7, etc. ... The distribution of such prime numbers among all natural numbers does not follow any regular pattern. However, the German mathematician G.F.B. Riemann (1826 – 1866) observed that the frequency of prime numbers is very closely related to the behavior of an elaborate function ζ(s) = 1 + 1/2^s + 1/3^s + 1/4^s + … called the Riemann Zeta function." |
| 6.2 | The hypothesis: "all interesting solutions of the equation ζ(s) = 0 lie on a certain vertical straight line" | CL (Riemann hypothesis page, same paragraph); CL tagline: "Formulated in Riemann's 1859 paper, it asserts that all the 'non-obvious' zeros of the zeta function are complex numbers with real part 1/2." |
| 6.3 | The role in primes: the prime number theorem gives the average; RH is about the deviation from it | CL: "The prime number theorem determines the average distribution of the primes. The Riemann hypothesis tells us about the deviation from the average." WK: "the error term in the prime number theorem is closely related to the position of the zeros ... π(x) − li(x) = O(x^β log x). The Riemann hypothesis is the assertion that β = 1/2." |
| 6.4 | Riemann's 1859 paper "On the Number of Primes Less Than a Given Magnitude" gave an exact formula for the number of primes with a sum over the zeros; he checked a few zeros and said the rest are "very probable" | WK (RH): "Riemann's original motivation for studying the zeta function and its zeros was their occurrence in his explicit formula for the number of primes π(x) ... published in his 1859 paper"; Riemann: "es ist sehr wahrscheinlich, dass alle Wurzeln reell sind" ("it is very probable that all roots are real"). Plain image: "the zeros of the Riemann zeta function control the oscillations of primes around their 'expected' positions" (WK). Same picture in Anthropic's August post: "each place that the function takes the value of zero contributes successively finer detail to the sequence of primes." (AN) |
| 6.5 | How much has been checked: "the first 10,000,000,000,000 solutions" (Clay); the most extensive search verified RH for heights up to 3.0001753328×10^12 (Platt and Trudgian; WK). Clay's count and Wikipedia's height are consistent as order of magnitude (my arithmetic, not a source, puts about 10^13 zeros under height 3×10^12) | CL: "This has been checked for the first 10,000,000,000,000 solutions." WK (RH, Zero-free regions): "The most extensive computer search by Platt and Trudgian ... has verified it for |t| ≤ 3.0001753328×10^12." Verify the count before using the exact Clay number as "ten trillion" |
| 6.6 | Prize: $1 million per problem, $7 million fund, set up 2000 | CL Millennium page: "the Board of Directors of CMI designated a $7 million prize fund for the solutions to these problems, with $1 million allocated to the solution of each problem." Announced "at a meeting in Paris, held on May 24, 2000". RH is also in Hilbert's 1900 list: "also appears in the list of twenty-three problems discussed in the address given in Paris by David Hilbert on August 9, 1900." |
| 6.7 | Why it matters (what Anthropic and Clay say): "many results assume it in order to provide a form of randomness in the primes"; "would shed light on many of the mysteries surrounding the distribution of prime numbers" | AN: "This has become one of the most consequential conjectures in mathematics: many results assume it in order to provide a form of randomness in the primes." CL: "A proof that it is true for every interesting solution would shed light on many of the mysteries surrounding the distribution of prime numbers." |
| 6.8 | Examples of results that depend on it (RH or GRH): the tightest possible bound on the error in counting primes (Von Koch); GRH gives a stronger Dirichlet theorem on primes in arithmetic progressions (error O(x^(1/2+ε)); that primes 3 mod 4 are more common than 1 mod 4 in some sense (Hardy and Littlewood, 1917); the weak Goldbach conjecture was shown to follow from GRH before it was proved unconditionally (Vinogradov, 1937; Helfgott, 2013) | WK (RH): "Helge von Koch proved that the Riemann hypothesis implies the 'best possible' bound for the error of the prime number theorem." "In 1917, Hardy and Littlewood showed that the generalized Riemann hypothesis implies a conjecture of Chebyshev ... which says that primes 3 mod 4 are more common than primes 1 mod 4 in some sense." WK (GRH), "Consequences of GRH". Wikipedia; read the cited originals before relying on dates |
| 6.9 | A fact about computation: the Miller-Rabin primality test is guaranteed fast if GRH is true (Miller, 1976); a fast unconditional test was proved in 2002 (AKS) | WK (GRH): "In 1976, G. Miller showed that the Miller-Rabin test is guaranteed to run in polynomial time. In 2002, Manindra Agrawal, Neeraj Kayal and Nitin Saxena proved unconditionally that the AKS primality test is guaranteed to run in polynomial time." |
| 6.10 | Cryptography: **no reliable source I read says RH or GRH breaks or secures encryption.** Only one low-weight aggregator says "the claim does not break RSA or TLS"; Nature ran a separate story on 26 Nov titled "Has AI just cracked Internet encryption? Rumoured 'bombshell' stuns scientists" (a different story, seen only as a headline in NA's sidebar; I did not read it) | MC (**not reliable**); NA sidebar headline. Avoid any crypto claim in the video unless a mathematician is found who says it |
| 6.11 | What GRH adds: the same statement for L-functions L(s, χ) built from a Dirichlet character χ (a periodic pattern of roots of unity on whole numbers); ordinary RH is the trivial-character case. It governs primes in arithmetic progressions (primes of the form a + n·d) | WK (GRH): "The generalized Riemann hypothesis (GRH) is an extension of the Riemann hypothesis formulated for Dirichlet L-functions." "Taking the trivial character χ(n)=1 yields the ordinary Riemann hypothesis." BV: "One version of the generalized Riemann Hypothesis says: every zero of L(s,χ) with 0 < Re s < 1 lies on the line Re s = 1/2 ... This implies many results about primes in arithmetic progressions." Wikipedia notes GRH for the trivial character is RH and the "primitive" caveat for χ |
| 6.12 | The extended and grand RH (Dedekind zeta functions; all automorphic L-functions) remain unproven | WK (RH): "Other extensions of the problem, like the extended Riemann hypothesis or the grand Riemann hypothesis, remain unproven." |
| 6.13 | RH for curves over finite fields was proved (Weil, about 1940, later Deligne for general varieties), which is why Alpöge starts from that setting | WK (RH), as above. 3.2 |
| 6.14 | Zeros in numbers: the proven proportion of zeros on the line before August was about two fifths (Conrey, 1989), then 41.6% (2020, Pratt, Robles, Zaharescu, Zeindler); Anthropic's August paper says 67.2% | WK (RH, "Hardy–Littlewood"/density section: "Levinson (1974) improved this to one-third of the zeros ...; Conrey (1989) improved this further to two-fifths. In 2020 ... five-twelfths (i.e., 41.6%)"); AN for 67.2% |

### 7. What contradicts or complicates the headline

| # | Point | Source |
|---|---|---|
| 7.1 | "Proved" is not the same as "understood." The only complete form of the proof is Lean: no human-readable paper exists, no mathematician has read it through, and Alpöge himself says he has not mastered the mathematics | SE ("No mathematician has read it through, and no paper comes with it."); A p. 2; NR: "not yet refereed" |
| 7.2 | The four-page note is itself disputed: one expert in Quanta says its broad-stroke arguments "don't make sense to experts in the field"; Radziwiłł says it contains "nonsensical statements"; Alpöge concedes some parts are an AI-written "slop" summary he is paraphrasing | QU; A p. 3 fn 4 |
| 7.3 | Claimed "250,000 pages" was a joke, repeated by several early reports | 1.9 |
| 7.4 | The GRH is only for Dirichlet L-functions, not the whole family called GRH by some mathematicians; Alpöge expects the Extended RH "with more time" (not claimed) | RV; A p. 1 |
| 7.5 | Clay's rule: no prize until published in a qualifying outlet, two years later, with general acceptance. At the earliest two years after a publication that has not happened; Clay lists the problem as active | CL |
| 7.6 | The timing: announced the day after Anthropic's IPO; Granville (per Nature) sees a connection; Alpöge denies. Reports differ on whether Amodei asked him to wait (WK: "advised him to hold the announcement until after Anthropic's IPO on November 19"; Alpöge's note says "there was a constraint to respect") | A p. 2; WK; NA via SD. WK is tertiary. IPO price/date details (IPO 18 Nov, trading from 19 Nov per SD) are from a summary page: **second-hand** |
| 7.7 | The Lean statement is checked against Mathlib's definition, but one still trusts that Mathlib's definitions of ζ and L-functions are right, and that the Lean kernels are bug-free (several independent ones agree) | RV, "What a successful check will and won't mean" |
| 7.8 | The human-written Masullo draft appeared the same day and, per a reader's post, had gaps reported by 22 Nov. So "the proof of RH" did not have one claimant | 5.8, 5.9 |
| 7.9 | The reports that the checkers are Claude-driven: Sutherland's and Rubinstein's checks were "run with Claude Code" (the checker is itself AI-operated, though the output is a Lean kernel's verdict, reproducible by anyone) | SU1; RV footer: "The checks are run by Claude Code (an AI agent) on the account owner's university compute allocation; every result here comes from our own runs." Fair, but say it |
| 7.10 | NR's write-up of the proof is itself produced by AI agents and not refereed; so are parts of Rubinstein's 265-page guide ("written with Claude, Codex and Gemini") | NR; RU ("written with Claude, Codex and Gemini as an aid to studying it"). The reader should know that the available explanations are AI-assisted and "work in progress" |
| 7.11 | Dissent on how credit and trust should be handled (AI companies, readability, "monopolization"): Radziwiłł, Sarnak (WK, unverified), Gary Marcus and Yann LeCun on the need for human guidance (WK, unverified) | QU; WK. Mark as opinion |

## Gaps

- **Which Claude.** No source names a model or version for the November proof. "An internal version of Claude" (WK), "an internal AI model" (TA). The Anthropic August post says "an unreleased research version of Claude", about a different project.
- **Numbers on the effort.** No hours, token count, cost, number of attempts, number of agents or subagents, or whether an agent swarm was used for the November proof. A has none; I found no Anthropic post, no Alpöge thread or talk with these. Not found: any Anthropic statement on the November claim. (Searched Anthropic's site through search results; the research list I could see on the August post showed a 17 Nov item on black holes, nothing on RH.)
- **Alpöge's X thread and his "slop" and "joke" posts.** I could not open X. The "garbage" and "I find big number extremely hilarious" quotes come through WK and QU respectively; the second is in QU's text verbatim, the first only in WK.
- **The core idea in plain words.** No source explains it for a general reader. A (Stepanov method, multiplicity, theta lifts) is the only first-person statement; RU, NR and WK give technical reductions; Baez's post sketches Masullo's strategy, not Alpöge's (BV links to Rubinstein's and Jimmie Adriazola's reconstruction, https://github.com/jimjamzola/RH-Alpoge-Reconstruction, and a "guide to guides" at riemannhypothesissolved.com; **none read**). I did not open the 45-page outline or the 265-page guide.
- **Nature's full text.** Paywalled beyond the first paragraph: Granville's "garbled" and Maynard's "historic milestone" quotes are second-hand (SD, WK, IB). Nature's page says its standfirst: "Scholars say that the rival claims ... will need rigorous checking."
- **The New York Times, Wall Street Journal, Scientific American (November), AFP originals.** Not read. Conrad's "frankly completely outrageous", Sarnak's remarks, the Amodei-and-IPO detail and Conrad's SciAm comment are second-hand.
- **Clay's own statement.** No Clay news item, press statement or Bridson quote found on clay.org; Bridson's "an announcement of historic significance" comes from WK only. The two-year rule is read from Clay's own rules page.
- **Vakil's blog post and Masullo's draft.** Not opened; only Baez's post (BV, first part) and aggregator summaries. The "all human, with no AI" and "problems found with AI help" points are second-hand.
- **Xena project / Kevin Buzzard.** LB cites "the four criteria in https://xenaproject.wordpress.com/2026/11/12/and-the-proof-is-checked-in-lean/"; I did not open it. A statement attributed to Buzzard (awaiting a comparator run) is in MC only.
- **Quanta article on the Alpöge claim as a feature.** Only the weekly dispatch "Transformation" (QU) is found; no standalone Quanta explainer on this claim. Quanta's older explainer video (Alex Kontorovich, "The Riemann Hypothesis, Explained", https://www.quantamagazine.org/videos/the-riemann-hypothesis-explained/) exists but I read only its page blurb, not the video.
- **Background counts and dates.** Settled by the builder, 2026-11-30 (*Verified by the builder*, V5): the video says "more than ten trillion", which both Clay's count and Platt and Trudgian's height support. The 1859 paper's title and the Hilbert and Clay dates are read from CL and WK.
- **Cryptography.** No reliable source on what, if anything, RH or GRH means for encryption. Avoid a crypto claim.
- **Whether other named mathematicians have found an error.** None found as of 2026-11-30 in any source I read. Absence in my searches is not proof there is none.

## Verified by the builder (2026-11-30)

Opus 5.5, building the video, read these at the source. Each settles or closes a gap above.

| # | What | Source, and what it says |
|---|---|---|
| V1 | **Maynard's quotes, verified verbatim at a primary source.** He said them to IBM Think in an interview, so the IB row is no longer a summary for these sentences | IB, read with curl 2026-11-30 (the page's own text): "“If this fully checks out, it is clearly a historic milestone in mathematics, establishing one of the great mysteries of the subject,” James Maynard, the Regius Professor of Mathematics at the University of Oxford and a 2022 Fields Medal winner, told IBM Think in an interview." "“I suspect that the proof will turn out to be correct, although even checking the Lean verification will take some time,” Maynard said." "“So somewhat frustratingly, it looks like it will require quite a lot of work to really gain this understanding,” Maynard said." The video quotes the first sentence to "mathematics" and the third from "it will require" |
| V2 | **Granville: dropped.** "Garbled" is found only in SD (a summary) and behind Nature's paywall (the page redirects to a login); a web search for Granville, Alpöge and "garbled" found nothing. The video does not quote or name him | S, 2026-11-30 |
| V3 | **Conrey, Bridson, Sarnak, Conrad, Guillen: dropped.** Phys.org's page returned no article text to a fetch; Bridson, Sarnak and Conrad have no primary source in this file. None is quoted or named | S, 2026-11-30 |
| V4 | Lamzouri, verified verbatim at IB (not used in the video): "Mathematics is mainly about understanding why something is true," | IB, read with curl |
| V5 | **The zeros checked.** Platt and Trudgian, "The Riemann hypothesis is true up to 3·10^12", arXiv:2004.09765 (abstract read 2026-11-30): "all zeroes β + iγ of the Riemann zeta-function with 0 < γ ≤ 3·10^12 have β = 1/2." By the Riemann–von Mangoldt count, about 1.24 × 10^13 zeros lie below that height (C9). Clay says "the first 10,000,000,000,000". The video says "more than ten trillion" and shows "10,000,000,000,000+" with both sources | arXiv abstract; CL; C9 |
| V6 | Riemann "checked that a few of the zeros lay on the critical line with real part 1/2 and suggested that they all do" | WK (RH), plain text via the API, 2026-11-30 |
| V7 | There are infinitely many zeros on the line: "Hardy (1914) and Hardy & Littlewood (1921) showed there are infinitely many zeros on the critical line" | WK (RH) |
| V8 | The obvious zeros and the strip: "It has zeros at the negative even integers, called trivial zeros, and all other zeros are nontrivial zeros." "all nontrivial zeros lie in the critical strip where s has real part between 0 and 1" | WK (RH) |
| V9 | The prime number theorem was proved in 1896: "proved independently by Jacques Hadamard and Charles Jean de la Vallée Poussin in 1896" | WK (Prime number theorem) |
| V10 | RH is Hilbert's eighth problem (part of it) and a Millennium Prize Problem | WK (RH): "The Riemann hypothesis makes up part of Hilbert's eighth problem and is one of the Millennium Prize Problems" |
| V11 | Von Koch: RH "implies the 'best possible' bound for the error of the prime number theorem" | WK (RH) |
| V12 | **Anthropic's shares began trading on 19 November 2026**, on the Nasdaq, the day before the announcement | Al Jazeera, "Anthropic starts trading in the US after blockbuster IPO", 19 Nov 2026, https://www.aljazeera.com/economy/2026/11/19/anthropic-starts-trading-in-the-us-after-blockbuster-ipo : "The stock began trading on the ticker ANT midday on Thursday." "Anthropic, the maker of the Claude AI assistant, is now trading on the Nasdaq." (read through a fetch summary that quoted these sentences) |
| V13 | Alpöge is one of Anthropic's mathematicians | AN: "Levent Alpöge and Ralph Furman, two of Anthropic's own mathematicians" |

### RO: Rubinstein's outline, read for the idea

| Key | Source | Read |
|---|---|---|
| RO | Michael Rubinstein, "An outline of the shortened proof of the Riemann Hypothesis", version 1.5.7, 29 November 2026, LaTeX source https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/rh-outline.tex (linked from RU as the 45-page outline) | read: the abstract, section 0 (the outline, the argument in brief, background and status), section 5 (Chebyshev's principle), the opening of section 10 (iteration and the square root), and "What is classical and what is new" |

What the video uses from RO, and nothing more:

| # | Claim | RO's words |
|---|---|---|
| R1 | Chebyshev's principle, from 1850: a whole number divisible by many primes but not too large bounds those primes from above | Step 5: "A positive integer that is divisible by many primes but is not too large bounds a sum over those primes from above." "Chebyshev's principle (Step 5) is from 1850." |
| R2 | The worked example is the middle binomial coefficient: every prime between n and 2n divides it, and it is at most 4^n. (RO calls this "Chebyshev's argument, in Erdős's version"; the screen says so) | §5: "every prime n < p ≤ 2n divides it, and it is at most 4^n". The numbers for n = 10 are C8 |
| R3 | The proof's central idea: build quantities, from derivatives of theta functions, with large prescribed divisibility by primes, and compare divisibility with size | Background and status: "The shortened proof retains Alpöge's central idea: use derivatives of theta functions to construct algebraic quantities with large, prescribed prime-power divisibility, then compare their divisibility with their size." |
| R4 | A ceiling and a floor; the floor is a stronger version of "a nonzero integer is at least 1"; one enormous main term is in both bounds and cancels without being evaluated | Step 8: "the higher-dimensional version of 'a nonzero integer is at least 1'". Step 9: "Theorems A and B give an upper bound and Theorem C a lower bound relative to the same enormous main term h, so h cancels without being evaluated". "What is new": Theorem C "replaces 'a nonzero integer is at least 1' by a lower bound" |
| R5 | A chain of m theta lifts: each adds the divisibility once more, a gain that grows like m; the costs' bounds grow like m squared; m about √x balances them, and the exponent 1/2 follows | Step 10: "Each of m theta lifts adds the inert-prime divisibility once more, a gain linear in m, while the bounds for the accumulated costs are quadratic in m; taking m ≍ √x keeps these within the error budget, and dividing by m gives the exponent 1/2 and with it the Riemann hypothesis." |
| R6 | The outline was written mostly by AI models, reshaped by Rubinstein, and is a work in progress | "The outline was extracted from the formal proof with the help of the AI models Claude Fable 5.2 and Claude Opus 5.5, Codex Astra 6.2 and Codex Sol 6.1, and Gemini Carbon, and they did most of the writing for this document, though I reshaped it ... This is ongoing" |
| R7 | It states three theorems, A, B and C, without proving them; their proofs are in the Lean | "Theorems A, B and C we state precisely, and we outline their proofs ... without proving them; they are where the length of the Lean development lies." |
| R8 | Whether the proof can be simplified is open | "What is classical and what is new": "Whether the proof can be simplified ... is open." |

Plain-language wording the video adds, marked [inferred] from R1 to R5: "the derivatives, the slopes, of special functions" (a derivative is a slope; "theta functions" is on screen), "pins it from both sides", "the costs grow faster", "the balance point".

## Added for round 2 (2026-11-30)

| # | Claim | Source and quote |
|---|---|---|
| W1 | The zeta function's sum only works for inputs with real part greater than 1 ("far enough east"); it is extended to the whole map | WK (RH), plain text, 2026-11-30: "The Riemann zeta function is defined for complex s with real part greater than 1 by the absolutely convergent infinite series" ... "To make sense of the hypothesis, it is necessary to analytically continue the function to obtain a form that is valid for all complex s." |
| W2 | Euler showed the same sum is a product over all the primes | WK (RH): "Leonhard Euler considered this series in the 1730s ... He also proved that it equals the Euler product ... where the infinite product extends over all prime numbers p." The screen shows the first three factors |
| W3 | Assume RH: von Koch showed the prime count stays as close to the smooth curve as it possibly could | V11 (WK: RH "implies the 'best possible' bound for the error of the prime number theorem"). No year is said |
| W4 | Assume GRH: Miller showed in 1976 that a simple test for primes is guaranteed to be fast | 6.9 (WK GRH: "In 1976, G. Miller showed that the Miller-Rabin test is guaranteed to run in polynomial time"); WK RH: "Miller showed that the generalized Riemann hypothesis implies that one can test if a number is prime in polynomial time via the Miller test." "Fast" is said for "polynomial time"; the first name is not said |
| R9 | A one-sided cap on the prime-count error is enough (Landau, 1905), if it is tight enough: about the square root | RO, step 1: "One-sided bound (Landau, 1905). The error in counting primes only needs to be bounded from above, because a zero off the critical line would force it to be large in both directions." With R5 (the exponent 1/2) |
| R10 | In the new proof the floor works differently from Chebyshev's: it is a stronger, higher-dimensional form of "a nonzero whole number is at least 1" (the outline: "the higher-dimensional version", ingredients "in a stronger form"; round 3 dropped "far", which no source says); the ceiling comes from size | RO R4 (Step 8: "bounded above by Hadamard's inequality and below through the product formula, the higher-dimensional version of 'a nonzero integer is at least 1'") |
| C13 | [inferred] Six weeks against 167 years, drawn to scale: about 42 days against about 61,000 days, so about 1/1,450 | arithmetic from 1.7 and C11 |
| C14 | [read] "Checked by machines on the day they were posted": Sutherland's compile finished 16:43 UTC on 20 November, the day of the announcement | 4.1 (SU1) |
| A2 | Accuracy round 1: "Skip a step, and the check shows an extra axiom the proof leans on. Here, there was none." | RV: the five theorems "depend only on Lean's three standard axioms"; "sorryAx ... is not among the 1,478,198 declarations" (4.2). The earlier "it refuses" is gone |
| A3 | "He steered them to the situation that matched a simpler toy setting, where two very different ideas had already come together." | A p. 1: "I had us on the line of combining two quite different ideas present in a toy setting ... I guided us to the right situation analogous to that toy setting, and then Claude began to leave me in awe." |
| A5 | "Not yet: a mathematician reading it through, or a version people can read" | SE (4.7): "No mathematician has read it through, and no paper comes with it."; A p. 1 to 2 (1.10) |
| A9 | "He wrote that he amused himself and hit 250,000 pages" | A p. 2, footnote 2 (1.9): "I of course amused myself, and hit 250,000+ pages." |

Words the voice no longer says, after round 1: "theta lifts", "slopes of special functions", "differentiating whole numbers", "Stepanov", the Tao quote, "the obvious zeros" aside, the 940-page aside (now a clause), "refuses".

## Portraits (read at each Commons file page through the API, 2026-11-30)

| File page | Author or credit, as the page gives it | Date | Licence |
|---|---|---|---|
| https://commons.wikimedia.org/wiki/File:Georg_Friedrich_Bernhard_Riemann.jpeg | no author; credit "http://www.sil.si.edu/digitalcollections/hst/scientific-identity/explore.htm according to the German Wikipedia" | 1863 | public domain |
| https://commons.wikimedia.org/wiki/File:Hilbert.jpg | unknown author; credit "Possibly Reid, Constance (1970) Hilbert, ... Springer, p. 230" | before 1912 | public domain |
| https://commons.wikimedia.org/wiki/File:Pafnuty_Lvovich_Chebyshev.jpg | unknown author; credit "История Академии наук СССР. — М.−Л.: Наука, 1964. — Т. 2. — С. 296-297." | late 1880s to early 1890s | public domain |

The captions on screen give each photo's date from these pages.

## Memes

Templates from memegen (github.com/jacebrowning/memegen, MIT), fetched at build, never committed; the review packet lists each with its source.

| Scene | Template | Lines | The point it lands |
|---|---|---|---|
| 02b | `nice` (So I Got That Goin' For Me, Which is Nice) | "the wobble at a million: 130" / "so I got that goin' for me" | C3 |
| 03d | `dwight` (Schrute Facts) | "ten trillion zeros checked. so it's proved." / "false. infinity is bigger." | V5, V7 |
| 05b | `seagull` (Inhaling Seagull) | "250,000" / "pages!" | 1.9, his "big number" joke |
| 07b | `interesting` (The Most Interesting Man in the World) | "I don't always pick a chain length" / "but when I do, it's √x" | 2.5 |
| 07d | `ive` (Jony Ive Redesigns Things) | "17 million lines" / "113 thousand lines" | 5.2, SU2: both sides count lines in all (the original 17,374,215; the compact edition 112,827, of which 76,149 are lines of code, as the voice and chips say) |
| 04 | `aint-got-time` (Sweet Brown) | "167 years?" / "ain't nobody got time for that" | C11, 1.7, C13 |
| 05a | `happening` (It's Happening, moving) | "a proof of the Riemann hypothesis?" / "it's happening" | 1.1, 1.2: a claim, so the question mark |
| 06 | `bongo` (Bongo Cat, moving) | "the kernels" / "checking 17 million lines" | 4.2, 4.3 |
| 07-chebyshev | `jd` (Joseph Ducreux) | "a trick from 1850" / "still squeezing primes" | R1 |
| 07a | `box` (What's in the box!?) | "the enormous quantity" / "what's in the box?!" | 3.8, R3, R12: what the quantity is, undescribed |
| 08d | `sohappy` (I Would Be So Happy) | "a readable proof" / "I would be so happy" | 4.13 (the Polymath call's goal) |

## Round 3 additions (2026-11-30)

| # | Claim | Source |
|---|---|---|
| C15 | [ran] 18 November 2026 is a Wednesday, so the 08c calendar reads Wed 18, Thu 19, Fri 20 … Tue 24 | `cal 11 2026` on the builder's Mac |
| R11 | [inferred] "It builds on a squeeze, a trick that goes back to Pafnuty Chebyshev, in 1850": Chebyshev's principle is step 5 of the outline's proof | RO R1 (step 5) |
| R12 | "I couldn't find a plain account of how the whole proof works" and "I couldn't find a plain description of what that quantity is": the limit of the builder's search, said as such | 3.8 |
| A10 | "He set the direction": Alpöge's own account | A p. 1: "I had us on the line of combining two quite different ideas ... I guided us to the right situation" |
| A11 | "Seventeen million lines, compiled by machines on the day they were posted": Sutherland's compile finished 16:43 UTC on 20 November (4.1); the kernel checks came after | 4.1, 4.2 |
| A12 | "Five days later, a rewrite by Luke Sernau at Anthropic came in two editions: a readable one of about 300,000 lines of code, and a compact one of about 76,000" (final round; it said "came to about 76,000 lines" before) | SE 5.1, 5.2; SU2 for lines of code (299,902 and 76,149) and lines in all (477,124 and 112,827) |
| A13 | "On the scale of the square root ... up to a million, that's about a thousand": the bound is O(√x log x) (6.3); the slowly growing log factor is left out of the voice on purpose and said here | 6.3, C3 |
| A14 | The narrator says it is "Claude, made by Anthropic"; the screen says "Opus 5.5": the model that built the video, as `video.json` `builtBy` records | video.json |
| A15 | "Maynard adds that it looks like it will take quite a lot of work to really gain that understanding": a paraphrase of his words, not a quote | V1: "So somewhat frustratingly, it looks like it will require quite a lot of work to really gain this understanding" |
| A16 | Radziwiłł's words "as quoted by Quanta Magazine" | 4.8 (QU, quoting an email) |

## Final-round additions (2026-11-30, after round 3)

| # | Claim | Source |
|---|---|---|
| C16 | [ran] The squeeze in 07-squeeze, performed: 184,756 is exactly four times 46,189 (C8). The ceiling: choosing any number of things out of 20 can be done 2^20 = 1,048,576 ways, and choosing exactly ten is one kind of choice, so 184,756 ≤ 1,048,576 ("about a million"). The count: the floor is the product of the primes between 10 and 20; each is more than 10, so seven of them would make the floor more than 10^7 = 10,000,000, past 1,048,576; so there are at most six (there are four: 11, 13, 17, 19). Six primes give more than 10^6 = 1,000,000, still under the ceiling, which is why the bar stops just short of it | arithmetic; the bound C(2n, n) ≤ 4^n is RO R2 (§5), and 4^10 = 2^20 |
| C17 | [inferred] "The floor is made of the primes, and the ceiling isn't": the floor is their product (C8); the ceiling is a count of choices that does not depend on which numbers are prime | RO R1, R2; C16 |
| C18 | 03a's "zeros used" counts each zero north of the axis with its mirror image south of it: the drawing adds the pairs (C7). The chip says "each with its mirror image"; the voice's "first three zeros" are the first three north of the axis | C7 |
| A17 | 08b: "One name keeps turning up in this story": Alpöge works at Anthropic (1.1), the proof was found with Claude (1.2), some of the best known checks were run with Claude Code (7.9); "the one explaining all this to you is Claude, made by Anthropic" (A14) | 1.1, 1.2, 7.9, A14 |
| A18 | 08b: "the mathematicians checking it": Sutherland and Rubinstein, who run the checks and the outline (4.1 to 4.5, RU), and the Polymath call to write a readable proof (4.13) | 4.1, 4.5, RU, 4.13 |
| A19 | 08d: "Not yet: a mathematician reading it through, or a full proof people can read": the outline (R6) is a work in progress and states its three biggest theorems without proof (07c), so no full readable proof exists yet | R6, 07c, 4.13 |

Portrait credits: the review's `credits.txt` is written by `bin/portrait.mjs`, which now drops Commons' hidden duplicate text and cuts a long credit at a word (DESIGN D57, later). The description's portrait credit is also written by hand in `video.json` `youtube.credits` from the Portraits table above.
| 08b | `keanu` (Conspiracy Keanu) | "what if the narrator" / "is a Claude too" | 1.2 (Alpöge worked "with Claude"), A14 (the narrator is Claude); no source names the model Alpöge used, so the meme says only "a Claude" |

## The narration's own pictures and glosses (not claims of any source)

- [inferred] "A program that checks proofs, the way a strict referee checks a chess game ... every move follows the rules": the
  video's analogy for a kernel check (LB, RV 4.2: every module replayed through the kernel; the theorems depend only on three
  axioms, named on screen as RV names them: `propext`, `Classical.choice`, `Quot.sound`).
- [inferred] "Skip one step, and it refuses": a skipped step in Lean is `sorry`, which leaves `sorryAx` among a theorem's axioms;
  RV checked that `sorryAx` "is not among the 1,478,198 declarations" (4.2).
- [inferred] "A flat map: so far east, and so far north" for the complex plane; "half a step east" for real part 1/2.
- [inferred] "Each zero adds a wave, and each wave adds a finer layer of detail": AN's picture (6.4) in plainer words.
- [inferred] "Zero percent of infinity": ten trillion checked out of infinitely many zeros (V5, V7).
- [inferred] "Prove the hypothesis, and every one of those results stands on solid ground": a result proved assuming RH becomes
  unconditional once RH is proved (6.7: "many results assume it").
- [inferred] "For a very long time, a proof was also an explanation": the narrator's framing of 4.8 and 7.1, said as framing.
- [inferred] "Rubinstein wrote mostly with AI models": R6.

## Computed (the builder's own runs)

`art/numbers.py`, run 2026-11-30 with the system python3 and mpmath 1.3.0: `python3 -I videos/riemann-claude/art/numbers.py > videos/riemann-claude/art/numbers.json`, exit 0. A sieve to a million, mpmath's li and zetazero. Every number below is in `art/numbers.json`. Background arithmetic only, never a claim about the new proof.

| # | Claim | Value |
|---|---|---|
| C1 | [ran] Primes up to 100, 1,000 and 1,000,000 | 25, 168, 78,498 |
| C2 | [ran] Up to a thousand, about one number in six is prime; up to a million, about one in thirteen | 1000/168 = 5.95; 1,000,000/78,498 = 12.7 |
| C3 | [ran] The smooth curve li(x) at a million, and the wobble | li(10^6) = 78,627.5, so 78,628 predicted; 129.5 more than the real count, said "about a hundred and thirty"; √10^6 = 1,000 |
| C4 | [ran] Eleven and thirteen are two apart; after 113 the next prime is 127, a gap of fourteen, the largest below 200 | `largest_gap_below_200` [14, 113, 127] |
| C5 | [ran] Primes up to a million by last digit 1, 3, 7, 9 | 19,617; 19,665; 19,621; 19,593: "about nineteen and a half thousand each" |
| C6 | [ran] Heights of the first zeros on the line | 14.135, 21.022, 25.011, 30.425, 32.935 (mpmath zetazero), said "about fourteen, twenty one, twenty five, thirty, thirty three" |
| C7 | [ran] Riemann's formula for the prime count, π(x) ≈ R(x) − Σ R(x^ρ) − 1/log x + arctan(π/log x)/π with R(y) = Σ μ(n)/n li(y^(1/n)) (n ≤ 10), drawn with 0, 3, 10, 30 and 100 pairs of zeros for x from 2 to 60 against the real staircase. The picture of 03a: more zeros, closer to the steps. The formula's form is the standard one WK describes (6.4); the drawing is ours | `wave_curves` |
| C8 | [ran] Chebyshev's example for n = 10 | C(20,10) = 184,756 = 2² × 11 × 13 × 17 × 19; 11 × 13 × 17 × 19 = 46,189, exactly a quarter of 184,756; 4^10 = 1,048,576 |
| C9 | [ran] Zeros below Platt and Trudgian's height | (T/2π) log(T/2πe) + 7/8 at T = 3.0001753328 × 10^12: about 1.24 × 10^13 |
| C10 | [inferred] Each zero's wave grows like x to the power of the zero's real part ("how far east"), so a zero on the line gives a wave growing like √x and one further east grows faster | from WK (6.3: π(x) − li(x) = O(x^β log x), RH is β = 1/2) and the explicit formula's x^ρ terms (C7). The drawn envelopes √x and x^0.75 are illustrations, labelled so |
| C11 | [inferred] "A hundred and sixty seven years": 1859 to 2026 | arithmetic |
| C12 | [inferred] 250,000 sheets of ordinary copy paper (about 0.1 mm each) stand about 25 metres tall: the scale of the generated stack. Not said aloud; the screen says "250,000 pages (a joke)" | arithmetic, not a source |

## Shown on screen: code excerpts

Copied with `gh api`, never retyped. Pins:

| Excerpt | File and lines | Pin |
|---|---|---|
| Mathlib's statement of the hypothesis (06a, since round 3: the two lines the voice points at) | `Mathlib/NumberTheory/LSeries/RiemannZeta.lean` lines 185–186 | leanprover-community/mathlib4 at `56a005855ea17e0b0958f73ec801ae140b0a1679`, the Mathlib revision in `grh-compact/lake-manifest.json` of lsernau/grh-lean at `72fead102f663d5c7a407964a13dc0cf9d977207` |

The docstring above it (lines 182–183) is quoted in a chip, cut with an ellipsis to the words the voice says: "… worth a million dollars" (the full line: "constructing a term of this type is worth a million dollars"), labelled "Mathlib, RiemannZeta.lean, line 182". The Main.lean excerpt from round 1 is no longer shown.

## Screenshots (captures)

Each captured by `bin/shot.mjs` at build time, the marked words in quotes; the review packet lists their dates.

| Page | Marked words | Claim |
|---|---|---|
| https://leanprover-community.github.io/blog/posts/riemann-hypothesis/ | "We have full confidence" (the line shown carries the whole sentence the narration quotes) | 4.4 |
| https://www.ibm.com/think/news/anthropic-claude-riemann-hypothesis-math-proof | "clearly a historic milestone in mathematics" | V1 |
| https://www.claymath.org/millennium/riemann-hypothesis/ | "The distribution of such prime numbers among all natural numbers does not follow any regular pattern" (02, the one capture shown; "Active" in 08c is a chip, not a capture) | 6.1 |

Quanta's "Transformation" page could not be captured (the capture measured the block holding the words at a negative height,
2026-11-30), so 08's Radziwiłł quote is a card with its source, word for word as QU quotes it (4.8).

## Generated pictures

Illustrations, never evidence: made for this video on the GPU box with MOSS-Image SFT (`moss-t2i`, Apache-2.0), 30 steps, CFG 5; cutouts by Qwen-Image 2.1's background removal (`qwen-remove-bg`; outputs usable by the owner's decision, 2026-10-27). Each prompt is committed in `art/<name>.txt` and `art/gen.sh` makes them; the pictures sit in `assets/art/` (never committed). No words in any; every label is drawn on top.

| Picture | Where | Size, seed | Cutout seed |
|---|---|---|---|
| `art/stack.txt`: a column of copy paper rising out of an office | 05b, the "250,000 pages" joke | 1024x1792, 65992655344 | |
| `art/vise.txt`: a bench vise, cut out; drawn as two clipped copies so the right jaw can move | 07 and 07a, the squeeze: the number held between a floor and a ceiling | 1792x1024, 552160543252 | 697499453045 |
| `art/loupe.txt`: a magnifying glass, cut out | 01, passing over the wall of lines as they turn green; the thumbnail | 1456x1456, 808069415062 | 673121421083 |
| `art/flag.txt`: a referee's red penalty flag, cut out | 06, "skip a step" | 1456x1456, 1019136903643 | 302728509172 |
| `art/book.txt`: a closed book tied shut with string, cut out | 08a, "why it's true: not yet read" | 1456x1456, 405378643276 | 641701283396 |

The wall of lines in 01, 05b and the thumbnail is CSS stripes, an illustration of the archive's size, never its text.

## Voice

`fable-styled`: Kokoro-82M's voice bm_fable (Apache 2.0) as the reference clip, cloned and performed by Fish Audio Drama 3 (Fish
Audio Community License). A synthetic voice with no person behind it; the owner's choice for every video he publishes
(local/preferences.md, 2026-11-30). Credit: "Narration: Kokoro-82M voice bm_fable (Apache 2.0), performed by Fish Audio Drama 3
(built with Fish Audio)." The narration says it is Claude (08a).

## Music

Seven calm beds, one per act, made for this video with ACE-Step 1.5 (`localaudio song --instrumental`, MIT), then levelled
(dynaudnorm and loudnorm to -14 LUFS). The prompts and seeds are in the owner's `local/music/riemann/make.sh` (never committed:
a generated track's licence is its maker's). Under the voice at volume 0.06 with `duck: 1` (local/preferences.md). Checked for
singing on 2026-11-30: faster-whisper small.en heard no words in any of the seven levelled beds.

## Left out, and why

- **Cryptography**: no reliable source (6.10). Not mentioned.
- **Granville, Conrey, Bridson, Sarnak, Conrad, Guillen, Lamzouri**: unverified or not needed (V2, V3, V4).
- **The anonymous expert's "insane person" line (4.9)**: unnamed, and Radziwiłł's named words make the same point.
- **The WSJ, Gary Marcus, Yann LeCun (2.8, 7.11)**: second-hand.
- **OpenAI's quasi-Riemann results (5.10)**: a weaker statement; it would need its own explanation.
- **Masullo's draft in detail (5.8, 5.9)**: only what BV says: a 940-page human-written attempt posted the same day, with problems people had noted by 22 November.
- **Miller's primality test, Hardy and Littlewood's prime race, Goldbach (6.8, 6.9)**: the video keeps one stake (results that assume it) and one picture (the lanes) to stay simple.
- **The amount of compute, tokens or agents behind the November proof**: no source gives them (Gaps).
- **NR's counts of "new" lines (5.3)**: an AI-written reading project; the video says only RO's and SE's figures.
- **Which Claude model**: unknown (2.1); the video says "Claude" and, for August, "an unreleased version".
