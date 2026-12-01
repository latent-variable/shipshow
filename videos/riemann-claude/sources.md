# Sources: riemann-claude, cut 2

Cut 2 explains the mathematics: what the Riemann hypothesis (RH) and its generalized version (GRH, for Dirichlet L-functions)
say, what they unlock, and how the Alpöge–Claude proof works, for a viewer who studied maths at college and has seen the
headlines. Experts appear briefly, to say why a step is remarkable. Every claim spoken, shown or captioned traces to a row
below. Round 1 (after nine critics) rewrote the script; the rows below follow the round-1 script, and rows only retired scenes used
are under *Left out, and why*. All retrievals are dated 2026-11-30 unless a row says otherwise.

How each source was read: **read** means the page or PDF text was fetched and read; **summary** means it came back only through
a summarising model and is never quoted; **second-hand** means the words were read only where another source quotes them, and
the row says whose quote it is. **[gloss]** marks the builder's own wording or picture, built from the rows it cites, never a
claim of any source. **[ran]** marks arithmetic the builder computed (*Computed*).

**Cut 1's error, corrected.** Cut 1 said the squeeze is "repeated about the square root of x times". In the shortened proof
there is **one** Gram determinant, formed after each vector passes a chain of about √x theta lifts (RO p. 33: "The lifts are
applied to each vector before the determinant is formed, so there is still one Gram determinant."). Cut 2 says so in 07f and
shows it.

## Sources of record

| Key | Source | Read |
|---|---|---|
| A | Levent Alpöge, four-page note, https://alpo.ge/remark.pdf (PDF page numbers) | read, whole text |
| RO | Michael Rubinstein, "An outline of the shortened proof of the Riemann Hypothesis", **v1.5.7, 29 Nov 2026, 49 pages**, https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/rh-outline.pdf (PDF page numbers). Follows Sernau's shortened proof. Written mostly by AI models from the Lean code: "they did most of the writing for this document, though I reshaped it" (p. 6). Not refereed | read, whole text |
| ZG | "The Alpöge–Claude proof ... explained for the Riemann zeta function", v2, 22 Nov 2026, 265 pages, https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/zeta-paper_v2.pdf. Follows Alpöge's original proof; AI-written ("Claude Fable 5.2, Codex Astra 6.2, and Gemini Carbon at the behest of Michael O. Rubinstein"); "a work in progress" | read by text search |
| RU | Rubinstein's page for the proof, https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/ | read |
| RV | Rubinstein's check of the original Lean proof, https://mrubinst.github.io/grh-lean-verification/ (checks run with Claude Code) | read |
| SU1, SU2 | Andrew Sutherland (MIT), verification files, https://math.mit.edu/~drew/grh/ and https://math.mit.edu/~drew/shortgrh/ (checks run with Claude Code) | read, summary tables |
| LB | Lean FRO and Mathlib Initiative, "Lean verification of the Riemann Hypothesis", 2026-11-21, https://leanprover-community.github.io/blog/posts/riemann-hypothesis/ | read |
| SE | Luke Sernau, https://github.com/lsernau/grh-lean (one commit, 2026-11-25) | read, README |
| NP | James Maynard on Numberphile, "No-one was close to solving The Riemann Hypothesis", published 2026-11-27, https://www.youtube.com/watch?v=FMJrEzK1wz4 | read: the auto-captions, names mangled by the captioner and decoded in [brackets] |
| TA | Terence Tao, blog, 2026-11-20, https://terrytao.wordpress.com/2026/11/20/unforced-euler-singularity-unforced-navier-stokes-singularity-and-the-generalized-riemann-hypothesis/ | read |
| TP | Sahay, Sawin, Silberman, "G.R.H. Polymath", guest post on Tao's blog, 2026-11-24, https://terrytao.wordpress.com/2026/11/24/g-r-h-polymath/ | read |
| TS | Terence Tao, "Algebraic combinatorial geometry", §4, pp. 19–24, https://arxiv.org/pdf/1310.6482 (Stepanov's method for y² = f(x)) | read |
| SC | René Schoof, "Four primality testing algorithms", Thm 1.2, p. 4, https://arxiv.org/pdf/0801.3840 | read |
| MO | Pieter Moree, "Artin's primitive root conjecture: a survey", p. 10, https://arxiv.org/pdf/math/0412262 | read |
| AJ | Al Jazeera, 2026-11-21, https://www.aljazeera.com/news/2026/11/21/riemann-hypothesis-has-the-worlds-most-famous-maths-problem-been-cracked (Saha, Buzzard) | read |
| AP | Associated Press, 2026-11-21, via WMUR, https://www.wmur.com/article/anthropic-claude-riemann-hypothesis-proof/74497243 (Kontorovich) | read |
| SAM | Clara Moskowitz, Scientific American, "The AI Riemann hypothesis proof is true, independent mathematicians confirm", read in Yahoo's copy, https://www.yahoo.com/news/science/articles/ai-riemann-hypothesis-proof-almost-210000837.html (Sutherland) | read |
| NA | Davide Castelvecchi, Nature, 2026-11-20 (updated 11-23), https://www.nature.com/articles/d41586-026-03812-7 (Granville, Maynard) | read |
| CA | Frank Calegari, "Initial thoughts on RH", 2026-11-23, https://galoisrepresentations.org/2026/11/23/initial-thoughts-on-rh/ (his own words, and Conrad's as the New York Times printed them) | read |
| QU | Konstantin Kakaes, "Transformation", Quanta Magazine, https://www.quantamagazine.org/updates/transformation/ | read, Nov 20 to Nov 24 entries |
| CL | Clay Mathematics Institute: the problem page https://www.claymath.org/millennium/riemann-hypothesis/, the prize page https://www.claymath.org/millennium-problems/, the rules https://www.claymath.org/millennium-problems/rules/ | read |
| WK-x | Wikipedia, read as wikitext through the MediaWiki API on 2026-11-30: Riemann_hypothesis, Generalized_Riemann_hypothesis, Prime_number_theorem, Prime_gap, Divisor_function, Weil_conjectures, Hasse's_theorem_on_elliptic_curves, Miller–Rabin_primality_test, Artin's_conjecture_on_primitive_roots. Tertiary: used for long-settled history and statements, with the original paper named where Wikipedia names it | read |
| AN | Anthropic, "Claude has improved on a longstanding lower bound ...", 2026-08-10, https://www.anthropic.com/news/riemann-zeta (only for Alpöge being one of "Anthropic's own mathematicians") | read |
| BV | John Baez, "Masullo on the Riemann Hypothesis", 2026-11-22, https://johncarlosbaez.wordpress.com/2026/11/22/masullo-on-the-riemann-hypothesis/ (only under *Left out*) | read |
| OX | University of Oxford news, 2022-07-05, https://www.ox.ac.uk/news/2022-07-05-oxford-mathematician-james-maynard-awarded-fields-medal-2022 (Maynard's Fields Medal) | read, headline |
| PT | Dave Platt and Tim Trudgian, "The Riemann hypothesis is true up to 3·10^12", https://arxiv.org/abs/2004.09765 | read, abstract |

## Terms

| Say | Means | Not |
|---|---|---|
| the Riemann hypothesis | every nontrivial zero of the zeta function has real part ½ (CL; WK-Riemann_hypothesis) | |
| the generalized hypothesis, the generalized version | GRH for Dirichlet L-functions only: RO Step 15; theorem p. 41 | never "the grand" or "the extended" for what is proved; "the bigger family for every number field" is the extended one, which is not proved (08c) |
| the smooth curve, the average | li(x), the prime number theorem's count | not "the prediction line" |
| the wobble | how far the real count strays from the smooth curve; over a finite field, how far the count of solutions strays from q | not "the error" for the primes in act 1 (act 5 says "the error" for the proof's quantities, as RO does) |
| a zero, the line, the map | a zero of zeta; real part ½; the complex plane as a map (cut 1's terms, unchanged) | |
| multiplicity, a root of order m | a polynomial vanishing to order m at a point: "like a double root, or a triple root" (TS §4; ZG p. 32) | |
| inert primes | primes that stay prime in the chosen number system ℚ(√−d) (RO §2; ZG p. 8) | |
| Chebyshev's principle | "A positive integer that is divisible by many primes but is not too large bounds a sum over those primes from above" (RO Step 5) | "the cap" is the one-sided result (07b, 07c); "the squeeze" is the principle itself, named in 07c ("divisibility pushes the number up, its size holds it down") and used for the shortened proof's use of it, always one squeeze (consistency-r2-1) |
| the ceiling, the floor | only the box's bounds in 07e: the upper bound from size (Hadamard) and the lower bound from divisibility (the product formula) (RO §8) | Landau's bound is "a one-sided cap" (07b), Chebyshev's "the cap" (07c), so ceiling and floor mean one thing (clarity-2); "floor" is never the rounding-down function |
| the volume, the box, a Gram determinant | H = det(⟨vᵢ, vⱼ⟩), the squared volume of the box the vectors span (RO p. 22) | not Alpöge's original object, which compared lattice slopes (RO p. 5); said "in the shortened proof" |
| theta lifts, the chain | a chain of m theta lifts applied to each vector before the one determinant is formed (RO p. 33) | never "repeated squeezes" |
| the weighted prime count | ψ(x), shown on screen (07c) | |
| complex multiplication | an extra symmetry; for the lemniscate sine, sl(iz) = i·sl(z) (ZG p. 8; RO §6) | |
| Alpöge | spelled Alpöge; `say` "Alpurgeh" | |
| Names said by the voice | Erdős "Airdish", Stepanov "Stepahnov", Deligne "Deleen", Weil "Vay", Kontorovich "Kontorovitch", Calegari "Calegahri", Granville "Granvil", Saha "Sahha", Hooley "Hooly", Cramér "Crahmair", von Koch "Kock", Hecke "Hecka", Dirichlet "Deereeshlay", Lean "Leen", Mathlib "Math lib", Numberphile "Numberfile" (`video.json` `say`) | |

## Claims, by scene

### 01-hook (round 1: opens on the problem)

| # | Claim | Source |
|---|---|---|
| H0 | Count the primes up to a million: 78,498; the smooth curve that predicts them is off by only 130. Why so little? (a question, no claim). On screen the 130 is a bar drawn to scale against a dashed box for the room the hypothesis allows, about √x = 1,000 (visuals-r2-4) | C1, C3 ([ran] li(10^6) = 78,627.5); A13 for the 1,000 |
| H00 | RH says the primes never stray much further than that: about the square root of how far you've counted | A13 |
| H000 | For 167 years nobody could prove it | C11 (1859 to 2026, arithmetic); CL "Active" |
| H6 | A place where the same square root was proved long ago: curves over finite fields | M2 (Weil, 1940s) |
| H7 | It was later proved again with a simple trick: force a polynomial to vanish many times over | T1, T2 (Stepanov 1969, after Weil); "simple" is TS's "elementary" in the voice's word |
| H8 | Over the whole numbers that trick had no obvious meaning; Alpöge says it's "something like differentiating whole numbers" | A p. 1: "multiplicity is hard to find over the integers, corresponding to something like differentiating whole numbers" |
| H9 | This month Alpöge, working with Claude, posted a proof that finds a meaning for it, and proof checkers have accepted it | H1 (20 November 2026; the video is dated 30 November); A p. 1: "This argument is a descendant of Stepanov's"; ZG p. 19 (the chain of lifts as the analogue of vanishing to order m). "Finds a meaning for it" is [gloss] for those two lines. Checkers: 4.2, 4.3 |
| H1 | Anthropic: Alpöge is one of "Anthropic's own mathematicians" | AN; RU for the date and Claude |
| H2 | 17,374,215 lines in 175,187 files (on screen in 05a) | RU: "175,187 files, about 17 million lines"; SE: 17,374,215 |
| H7a | On screen: the points of y² = x³ + 1 mod 31, a polynomial with double roots, the primes to 60 | [ran] by the scene script; [gloss] as pictures of "points on a curve", "vanish many times" and "the whole numbers" |

### 02-primes, 02a-average, 02b-wobble (round 1: shorter, same claims)

| # | Claim | Source |
|---|---|---|
| C4 | Eleven and thirteen sit side by side; after 113 nothing until 127: thirteen numbers in a row, not one prime | [ran] `art/numbers.json` `largest_gap_below_200` [14, 113, 127]; `art/cut2.json` `gap_113_127`: 114 to 126, 13 composites |
| C2 | Up to a thousand about one in six is prime; up to a million, one in thirteen | [ran] 1000/168 = 5.95; 1,000,000/78,498 = 12.7 |
| V9 | The prime number theorem was proved in 1896 | WK-Prime_number_theorem: "proved independently by Jacques Hadamard and Charles Jean de la Vallée Poussin in 1896" |
| C3 | The curve expects about 78,628 primes up to a million; the real count is 130 fewer (the hook says it; 02b's voice says the 1,000 and the 130 again, over its funnel) | [ran] li(10^6) = 78,627.5; 129.5 |
| A13 | RH: the wobble stays on the scale of the square root, about a thousand at a million; the slowly growing log factor is left out of the voice on purpose | WK-Riemann_hypothesis: π(x) − li(x) = O(x^β log x), RH is β = ½; CL: "The Riemann hypothesis tells us about the deviation from the average." |

### 03-riemann to 03d-checked (unchanged from cut 1)

| # | Claim | Source |
|---|---|---|
| 6.4 | Riemann's 1859 paper; his exact formula for the prime count adds a term for every zero; he wrote that it is very probable they all lie on the line ("es ist sehr wahrscheinlich") | WK-Riemann_hypothesis |
| 6.1, W1, W2 | Zeta adds 1/n^s; the sum works only far enough east (real part above 1) and is extended to the whole map; Euler's product over the primes | CL; WK-Riemann_hypothesis |
| C7, C18 | Riemann's formula with 3, 10, 30 and 100 pairs of zeros climbs the staircase to 60 | [ran] `art/numbers.json` `wave_curves` |
| V8, C6 | The obvious zeros at −2, −4, −6; the strip; the first zeros at heights 14.1, 21.0, 25.0, 30.4, 32.9 | WK-Riemann_hypothesis; [ran] mpmath zetazero |
| C10 | A zero's wave grows like x to the power of its real part: on the line like √x; further east, faster (the drawn envelopes are labelled "illustration") | WK-Riemann_hypothesis (6.3); RO p. 7: a zero with β > ½ "makes ψ(x) − x oscillate with amplitude about x^β" |
| V5, C9 | More than ten trillion zeros checked, all on the line | CL: "the first 10,000,000,000,000 solutions"; PT abstract; [ran] about 1.24 × 10^13 zeros below 3·10^12 |
| V7 | Infinitely many zeros | WK-Riemann_hypothesis: Hardy (1914) and Hardy and Littlewood (1921) |

### 04-stakes

| # | Claim | Source |
|---|---|---|
| 6.6 | Hilbert's list, 1900; a Millennium Prize Problem, 2000; a million dollars | CL: "$1 million allocated to the solution of each problem"; announced "May 24, 2000"; Hilbert's address "August 9, 1900"; WK: part of Hilbert's eighth problem |
| S1 | Mathematicians assumed it and built on top; Saha, at Queen Mary, puts the count at hundreds of results | AJ: "hundreds of other mathematical results have been proved assuming this hypothesis is true", Abhishek Saha, "Queen Mary University of London, told Al Jazeera." No firmer count found (math brief, *Not found* 2) |
| S2 | On screen: the tower of results resting on "the Riemann hypothesis and its generalized version: assumed, not proved" (acc-3); its blocks are the results of 04a and 04b | [gloss] |

### 04a-unlocked and 04b-lanes

Each item needs only RH, or GRH for Dirichlet L-functions, so each is unconditional only if the proof stands (RO Step 15, theorem p. 41).

| # | Claim | Source |
|---|---|---|
| U1 | The prime count stays within about √x times a log of the smooth curve, forever: von Koch, 1901. On screen, Schoenfeld's explicit form, \|π(x) − li(x)\| < √x log x / 8π for x ≥ 2657, labelled "Schoenfeld's explicit form" (acc-r2-6), and "the same √x as the hypothesis" (clarity-8: the bound is the hypothesis restated for the count) | WK-Riemann_hypothesis: von Koch "proved that the Riemann hypothesis implies the 'best possible' bound for the error of the prime number theorem" (cited "von Koch 1901"); the explicit bound "for all x ≥ 2657 (Schoenfeld 1976)"; A13 for the same √x |
| U2 | Gaps between consecutive primes are at most about √p times a log: Cramér. On screen, Cramér's form: the gap after p is O(√p · log p) (acc-r3-2) | WK-Riemann_hypothesis: "Cramér proved that, assuming the Riemann hypothesis, every gap is O(√p log p)"; WK-Prime_gap: Dudek, "also assuming Riemann hypothesis ... for all n ≥ 2, g_n < (4/π)√p_n log p_n". No year is said |
| U3 | 04b: the proof also covers GRH for Dirichlet L-functions, which sort the primes into lanes (last digits 1, 3, 7, 9); every lane gets its fair share with a square-root error | RO Step 15; WK-Generalized_Riemann_hypothesis: π(x, a, d) = Li(x)/φ(d) + O(x^(1/2+ε)) for coprime a, d; RO §3, p. 10. Lanes: [gloss] for residue classes mod 10 |
| C5 | Primes up to a million by last digit: 19,617; 19,665; 19,621; 19,593 | [ran] `art/numbers.json` |
| U4 | Gary Miller's primality test becomes proven: check the bases up to a small multiple of the square of the number's log. On screen: odd n, bases up to 2 (ln n)², "the constant 2 is Bach's (1990)" | SC Thm 1.2: under "the Generalized Riemann Hypothesis (GRH) for quadratic Dirichlet characters", a composite odd n fails the strong-probable-prime check for some base up to 2 (log n)²; the constant is Bach's, Math. Comp. 55 (1990), read only via SC and WK; WK-Miller–Rabin_primality_test: Miller 1976 (on screen). The Legendre symbol is a Dirichlet character, so the case is covered |
| U5 | On screen: a 100-digit number, every base up to about 106,000 | [ran] `art/cut2.json` `miller_bases_100_digits` = 106,038 |
| U6 | The sum of the divisors of every whole number above 5040 stays below e^γ n ln ln n; Robin, 1984: true exactly when RH is | WK-Divisor_function: "In 1984, Guy Robin proved that the inequality is true for all n > 5040 if and only if the Riemann hypothesis is true"; 5040 the largest known violation |
| U7 | On screen: σ(5040) = 19,344, over the bound 19,237 | [ran] `art/cut2.json` `robin` |
| U8 | Faces: von Koch, Cramér, Miller (photos, each arriving as the voice names the person); Robin (a name card) | *Portraits* |

### 05a-six-weeks (round 1: the news in one scene; 05b retired)

| # | Claim | Source |
|---|---|---|
| H1 | Alpöge works at Anthropic | AN: "Levent Alpöge and Ralph Furman, two of Anthropic's own mathematicians" |
| 1.2 | On November 20th he posted a four-page note that says "I believe I have, working with Claude, discovered a proof of the Riemann Hypothesis." (acc-r2-3: the sentence is on p. 1, not its opening) | A p. 1; QU: "uploaded a plaintive four-page paper to his personal website"; RU for the date |
| 1.7 | His note's timeline runs about six weeks, from its first entry to the generalized hypothesis (acc-8). On screen: "6 October: the first entry", "16 November: the generalized hypothesis" (consistency-4, -6: the note's own labels "Stepanov determinant" and "GRH" are not shown) | A pp. 3–4: the dated list "Claude provided after a thorough search" runs from 10/6/26 to "11/16/26: GRH"; 41 days |
| 2.3 | He writes that Claude far outpaced him near the finish line | A p. 1: "this time Claude far outpaced me near the finish line" (quoted on screen) |
| 1.10 | Instead of a paper, he posted the proof as code for a proof checker called Lean: about seventeen million lines | A pp. 1–2 ("I decided to only present Lean"); 1.3 (the Lean archive in 14 parts); H2 |

### 06-lean (round 1: 06b merged in)

| # | Claim | Source |
|---|---|---|
| 4.2 | Lean checks every step down to three basic axioms and lists any extra assumption; this proof needed none | RV: "The five theorems depend only on Lean's three standard axioms" (`propext`, `Classical.choice`, `Quot.sound`); "sorryAx ... is not among the 1,478,198 declarations". "Down to" is [gloss] for a kernel check |
| 1.5 | The statement is RH exactly as Mathlib writes it | LB: "both confirming that the theorem proved in Alpöge's library is exactly Mathlib's statement of the Riemann Hypothesis"; the excerpt shown is *Shown on screen* |
| 4.1 | Andrew Sutherland at MIT got it through first, before noon that day | QU: "Andrew Sutherland at the Massachusetts Institute of Technology was the first; he finished shortly before noon."; SU1 |
| 4.3 | Two independent checkers accepted it (nanoda, con-leche) | SU1: "two independently written kernels (nanoda, con-leche) accept the full export" |
| 5.1 | Within days, Luke Sernau at Anthropic and collaborators cut it to about 300,000 lines (acc-9) | RO p. 6: "Five days later L. Sernau and collaborators released a much shorter formal proof"; SE (2026-11-25): "produced in collaboration with my colleagues at Anthropic, and Claude", "Copyright 2026 Anthropic, PBC"; RU: "300,000 lines (readable edition)" |
| R0 | Michael Rubinstein at Waterloo wrote a 49-page outline of how it works; it is the guide from here | RO title page: v1.5.7, 29 Nov 2026, 49 pages; RU is hosted at uwaterloo.ca. On screen: "written with AI models, reshaped by Rubinstein; not refereed" (RO p. 6) |

### 07-model

| # | Claim | Source |
|---|---|---|
| M1 | Counting solutions of an equation like y² = x³ + 1 modulo a prime q: about q of them, wobbling around q | WK-Hasse: \|N − (q + 1)\| ≤ 2√q for an elliptic curve. The equation is the builder's choice of example: [gloss]. The counts on screen are [ran] for every prime q from 5 to 400 (`art/cut2.json` `curve_y2_x3_plus_1`; the scene script recomputes them), and all lie inside ±2√q |
| M2 | In the 1940s Weil proved the wobble is about √q; Weil saw this as RH for curves | WK-Riemann_hypothesis: the RH for curves over finite fields "was proved by André Weil around 1940"; WK-Hasse: "the analogue of the Riemann hypothesis for the function field"; WK-Weil_conjectures: Weil 1949, parts "consciously modelled on the Riemann zeta function" |
| M3 | The same square root the primes are supposed to have | [gloss]: error √q over a finite field against √x for the primes (math brief §3) |
| M4 | In 1974 Pierre Deligne proved it for smooth projective varieties of any dimension (acc-5) | WK-Weil_conjectures: the conjectures concern "a non-singular n-dimensional projective algebraic variety over the field F_q"; "the analogue of the Riemann hypothesis by Pierre Deligne (1974)" |
| M5 | On screen: mod 13, 12 + 1 wraps to 0, and y² = x³ + 1 has 11 solutions with x, y from 0 to 12 | [ran] `art/cut2.json`: q = 13, N − (q + 1) = −2, so 11 affine solutions |

### 07a-stepanov

| # | Claim | Source |
|---|---|---|
| T1 | In 1969 Sergei Stepanov found an elementary way to get the square root | Stepanov, Izv. Akad. Nauk SSSR 33 (1969) 1171–1181 (cited in ZG's references; not read); TS §4. The first name: WK-Riemann_hypothesis links "[[Sergei Stepanov (mathematician)\|Sergei Stepanov]]" (acc-11; Bombieri's title gives only "S. A. Stepanov") |
| T2 | The tool is a polynomial vanishing to order m at every solution, like a double or triple root | TS §4, steps 2–3: P vanishes to order m along the diagonal, so P(x, y, x^q, y^q) vanishes to order m at every 𝔽_q-point |
| T3 | A polynomial can't have more roots than its degree, counted with multiplicity | ZG p. 32: "If P has distinct roots α1, ..., αs, each of multiplicity at least m ≥ 1, then ... Comparing degrees gives ms ≤ D." |
| T3a | Stepanov's polynomial, with the clock arithmetic plugged in, has degree a bit more than m·q; each solution uses m roots, so there are at most about q solutions plus an overshoot that shrinks like q/m | **[gloss]**, arithmetic from TS Prop. 4.5 (p. 24): P(x, y, x^q, y^q) has weighted degree at most dq + q, so the count is at most (dq + q)/m + 3; with d = m + K that is q + q(K + 1)/m + 3. The row of cells on screen is a schematic, labelled "schematic": no worked q or m, its cell count matches no instance (acc-r2-1 removed cut 2's q = 7, m = 3) |
| T4 | Forcing every root that deep takes conditions that grow like m², and the polynomial needs enough coefficients to meet them; that extra room adds about m | TS Lemma 4.7, p. 22: P exists when (q − 10m)(d − 10) > m(q + 10d + 20m). **[gloss]**: so K must be about 10 + 40m²/q, and the overshoot q(K + 1)/m picks up a term of about 40m (math brief §3, step 5). The bars on screen are a schematic of growth like m² |
| T5 | So the error looks like q/m + m; m up to √q balances it and gives the square root | TS p. 24: "One can optimise this bound by setting m := C^(−1) sqrt(q)". The form q/m + m is **[gloss]** (T3a, T4). The live plot is the function 100/m + m, [ran], least at m = 10 (`art/cut2.json` `balance_q_over_m_plus_m`), labelled "illustration: 100 / m + m, the shape only" (no q is named, since q is prime); its minimum is called "on the scale of √q", never Weil's 2√q (acc-r2-2: 100 is no prime and stands for the shape only); the legend ties the sum to the error the voice names and to 07-model's wobble (consistency-r2-2) |
| T5a | 07c: 50 and 48 held alone on screen, "smooth: 100/3 + 100/9 + …" against "rounded: 33 + 11 + 3 + 1" (novelty-r2-1) | K5 |

### 07b-integers

| # | Claim | Source |
|---|---|---|
| I1 | Over the whole numbers there is no polynomial with the primes as roots and no obvious meaning for a root of order m | [gloss]; A p. 1 |
| I2 | "That's Alpöge's line from the start: something like differentiating whole numbers" (the meme carries it: "not sure if a root of order m / or differentiating whole numbers") | A p. 1: "multiplicity is hard to find over the integers, corresponding to something like differentiating whole numbers" |
| I3 | An old fact and a choice make the target smaller (acc-6). Landau, 1905: only a one-sided cap is needed; a zero off the line would push the error up and down, so capping the upward swings is enough | RO Step 1: "One-sided bound (Landau, 1905). The error in counting primes only needs to be bounded from above, because a zero off the critical line would force it to be large in both directions." The wave and cap on screen are an illustration |
| I4 | The proof counts only the primes that stay prime in a well-chosen number system | RO §2: a sum over "the primes that stay prime in a well-chosen imaginary quadratic field" |
| I5 | In the Gaussian integers 5 splits as (2 + i)(2 − i); 3, 7 and every prime 4k + 3 stay prime; they're called inert | ZG p. 8: "for Q(i): p ≡ 3 mod 4 stays prime, 5 = (2+i)(2−i) splits"; [ran] (2 + i)(2 − i) = 4 + 1 = 5, and the other factorisations on screen are a² + b² |
| I6 | The proof uses a cousin built from √−d, for a prime d it chooses | RO §2: K = ℚ(√−d), d a prime ≡ 9239 mod Q, Q = 18480 |
| I7 | Inert primes are where it can force divisibility | RO §6: "the forced divisibility by inert primes of derivatives of functions with complex multiplication" |
| I8 | Counting only inert primes loses nothing that matters: a zero of zeta off the line still shows up in the inert-prime sum and makes it swing. The one catch: each choice of d brings its own L-functions, whose zeros show up there too | RO §2–3, pp. 7–9 (math brief §4, steps 2 and 3): the sum S_d weighs n by Λ(n)(1 − χ_d(n)), and "zeros of ζ and of the twists L(s, ψχ_d) enter with opposite signs"; RO p. 9: "So one might fear that bounding R needs the Riemann hypothesis for the twists" |

### 07c-chebyshev

| # | Claim | Source |
|---|---|---|
| K1 | Chebyshev's principle, 1850: a number divisible by many primes can't be small | RO Step 5: "A positive integer that is divisible by many primes but is not too large bounds a sum over those primes from above."; RO p. 42: "Chebyshev's principle (Step 5) is from 1850." |
| K2 | Erdős's version: 20 choose 10 = 184,756; every prime between 10 and 20 divides it; 11 × 13 × 17 × 19 = 46,189; it is at most 4^10, about a million | RO §5: "Chebyshev's argument, in Erdős's version, rests on a simple observation about the binomial coefficient C(2n,n): every prime n < p ≤ 2n divides it, and it is at most 4^n". n = 10 is the builder's example: [ran] 184,756 = 2² · 11 · 13 · 17 · 19 = 4 × 46,189; 4^10 = 1,048,576 |
| K3 | Too many big primes and their product would burst through; a squeeze: divisibility pushes the number up, its size holds it down, and the primes are capped from above | [ran]: seven primes above 10 multiply to more than 10^7 > 1,048,576; RO §5 "bounds a weighted sum over primes from above"; math brief §4 step 5: "A number cannot be divisible by many big primes and also be small, so the primes are bounded above". The word "squeeze" is ours (Terms) |
| K4 | How many times a prime divides a factorial is rounded down, once for every power of every prime; each rounding loses a sliver; the slivers add up to as much as the effect being measured | RO p. 13: the floors "cost up to 1 per prime power, as much as the main term"; Legendre's formula ⌊a/p⌋ + ⌊a/p²⌋ + … |
| K5 | Voice and screen: to count how often 3 divides 100!, add 100/3 rounded down, 100/9 rounded down, and so on: 33 + 11 + 3 + 1 = 48, against the smooth 100/3 + 100/9 + … = 100/2 = 50 (clarity-3) | [ran] `art/cut2.json` `legendre_100_3` (exponent 48, smooth 50; the example is the math brief's) |
| K6 | Chebyshev's method traps the weighted prime count between two constant multiples of x, and no closer | ZG p. 8: "All information about ψ(n) − n is hidden in the fractional parts ... This is why Chebyshev's method yields c1 n ≤ ψ(n) ≤ c2 n and no more." |

### 07d-lemniscate

| # | Claim | Source |
|---|---|---|
| L1 | The fix: functions with an extra symmetry, complex multiplication | RO abstract: "the forced divisibility by inert primes of derivatives of functions with complex multiplication"; ZG p. 8: "The curve y² = 1 − x⁴ has an extra symmetry x ↦ ix. One says it has complex multiplication by Z[i]." |
| L2 | Rubinstein's illustration is the lemniscate sine; its derivatives at zero are 1, −12, 3024, −4,390,848 | RO p. 15 ("an illustration only"), p. 16: "1, −12, 3024, −4390848, ..."; [ran] from sl″ = −2 sl³, `art/cut2.json` |
| L3 | The seventeenth derivative is an eleven-digit number, 21,224,560,896 = 2⁸ · 3⁶ · 7² · 11 · 211 | ZG p. 8; [ran] |
| L4 | A theorem guarantees each prime p = 4k + 3 divides it at least ⌊17p/(p² − 1)⌋ times: 3 six times, 7 twice, 11 once; factoring shows exactly that | RO p. 16: for every prime p ≡ 3 mod 4, p^⌊ap/(p²−1)⌋ divides A_a; [ran] predictions 6, 2, 1 and actual exponents 6, 2, 1 |
| L5 | 5 and 13, which split in the Gaussian integers, don't divide it at all | [ran] exponents 0; ZG p. 8 on splitting. On screen: the prediction is a minimum, and a split prime can divide another A (157 divides A₁₀₁: RO p. 17; math brief traps table) |
| L6 | The rounding happens once per prime, not once per prime power | RO p. 16: "The exponent is rounded once per prime, not once per prime power as in Legendre's formula, and ap/(p²−1) = a(1/p + 1/p³ + 1/p⁵ + ···) contains exactly the odd powers of p" |

### 07e-volume

| # | Claim | Source |
|---|---|---|
| G1 | One number still isn't enough | RO p. 13: "No single integer that we know does the job." |
| G2 | In the shortened proof the squeeze runs on a volume: many vectors built from these functions, the squared volume of their box, a Gram determinant | RO p. 22: H = det(⟨vᵢ, vⱼ⟩) "is the squared volume of the box they span"; RO p. 5: the Gram determinant's product formula "replaces the earlier comparison of lattice slopes" (the original proof's object) |
| G3 | The box gets a ceiling and a floor. The guaranteed divisibility is divided out of every vector, so the vectors come out shorter; the ceiling, no bigger than the product of the side lengths, drops with them. The floor is the bare higher-dimensional "a nonzero whole number is at least one". On screen the ceiling line moves down and the floor stays put (acc-r2-4, acc-r2-5: the surplus comes off the ceiling, never the floor) | RO §8 (Hadamard, H ≤ ∏‖vᵢ‖²; the product formula, "the higher-dimensional version of 'a nonzero integer is at least 1'"); RO §9 p. 33: each lifted vector has squared length at most e^(h − m·rem + E), so log H ≤ n(h − m·rem + E); RO §12: "the lifts are shorter than h by m·rem" |
| G4 | Both are measured against the same enormous quantity, which cancels without being computed | RO §9: "relative to the same enormous main term h, so h cancels without being evaluated"; p. 33. The two rows on screen are a schematic of p. 33's (A, B) and (C), labelled so |
| G6 | What's left is thin: the ceiling can't drop below the floor, so the surplus of divisibility divided out can't exceed a few small terms; that surplus measures the error in the sum over inert primes | RO p. 33, (M): m·rem ≤ f·a·(log b)^5, from n·m·rem ≤ (n − D)h + (3D + n)E + 2δ with the h term dropped; rem is the surplus of guaranteed divisibility; RO p. 31: rem measures R(x) through a two-scale identity; RO p. 34 (Lemma 10.1): R(x) ≤ φ(Q)(log b)^6/m + negligible terms. The dashed allowance and the gold sliver on screen are a schematic; "exactly" is gone from the voice (acc-r2-5) |
| G5 | The drawn box, its three vectors and the gauge are an illustration of a three-vector Gram box | [gloss] |

### 07f-chain

| # | Claim | Source |
|---|---|---|
| F1 | Before the box is formed, each vector passes a chain of m theta lifts; each lift adds the guaranteed divisibility once more; that is the integers' version of a root of order m | RO p. 33: "The lifts are applied to each vector before the determinant is formed, so there is still one Gram determinant. Each lift contributes the inert-prime divisibility once more, which is why the left side of (M) is m·rem"; ZG p. 19 |
| F1a | So m times the surplus is at most a few small terms; divide by m, and the longer the chain the smaller the error has to be: the gain, growing like m (clarity-1) | RO p. 33 (M): m·rem ≤ f·a·(log b)^5; RO p. 34, Lemma 10.1: R(x) ≤ φ(Q)(log b)^6/m + negligible terms; RO Step 10: "a gain linear in m". The stacked slivers on screen are a schematic: m copies share a fixed allowance, so each is at most 1/m of it |
| F2 | Each lift also brings error terms the divisibility doesn't pay for; across the chain they grow like m², inside a budget of about x. On screen: "unpaid error terms: grow like m²" | RO Step 10: "the bounds for the accumulated costs are quadratic in m; taking m ~ sqrt(x) keeps these within the error budget"; RO p. 33: costs O(f m² b …) against allowances of size f·x·b times log powers; math brief §4 step 9: the E terms beside m·rem |
| F3 | In counting terms the error looks like x/m + m, the same shape as Stepanov's, balanced at m = √x: real part ½ | ZG p. 5: "With m lifts there is an error x/m, made once at the two ends of the chain, and an error m, accumulated over the steps. They balance at m ≈ sqrt(x). This is where the exponent ½ comes from."; RO p. 34 |
| F4 | Side by side with Stepanov's q/m + m, both in gold | [gloss]: the pairing is the builder's; each half is sourced (T5, F3); both plots draw the same function 100/m + m, [ran] |
| F5 | Still one squeeze on one box; the chain is what goes into it | RO p. 33 (F1). This corrects cut 1 |
| F6 | Alpöge: the length of the chain, √x, was Claude's suggestion: "And yet, what else could it be?" | A p. 1 |
| F7 | The gain, cost and budget plot is an illustration | [gloss] |

### 07g-zeros

| # | Claim | Source |
|---|---|---|
| Z1 | The inert-prime sum also feels the zeros of the L-functions that come with d; bounding it does not need the hypothesis for them | RO p. 9: "So one might fear that bounding R needs the Riemann hypothesis for the twists. It does not." |
| Z2 | The bound is built first for every choice of d; only then, given a supposed zero off the line, is d picked so its L-functions have no zeros nearby; zeros that far from the line are rare, so almost every d works | RO p. 10: "The bound (goal) is proved for every d in the class by a construction that uses no information about zeros. Only afterwards ... are the box and then d chosen"; RO Step 4: "zeros a fixed distance to its right are rare, so most primes d have none in the box". The map is an illustration; on screen "no" arrives with "built" (sync-6) |
| Z2a | The choice of d drawn as a row of candidates: every d gets the bound first; a supposed zero arrives; a few d are spoiled (coral) and one with no zeros nearby is picked. The tokens and which are spoiled are an illustration of the order, not a computation (novelty-r2-1) | **[gloss]** of Z2 |
| Z3 | Swap in a modulus, nothing else changes: GRH for every Dirichlet L-function | RO Step 15; p. 42: "Nothing else changes" |
| Z4 | What's left is three theorems: the vectors are short, there are enough of them, the floor holds; Rubinstein calls the floor the hard part; it uses the deepest tools in the proof (acc-7) | RO §12–14 (Theorems A, B, C); RO p. 33: "Theorem C ... is the hard part"; p. 41: "The inputs of this step are the deepest in the proof" |
| Z5 | In the shortened proof, those three theorems are where the length of the code lies | RO p. 6: A, B and C are stated "without proving them; they are where the length of the Lean development lies" (the shortened development) |

### 07h-remarkable

| # | Claim | Source |
|---|---|---|
| N1 | The analytic half is classical: Landau, Chebyshev's principle from 1850; what's new is the global object and its floor | RO p. 42: "What is new is the global object and its lower bound: Gram determinants of algebraic modular forms on unitary groups, built from iterated theta lifts, and Theorem C." |
| N2 | Maynard, a Fields medallist, on Numberphile: he'd always believed a proof would need deep analysis and deep algebra, and that is what this looks like. On screen the captioner's name is decoded in brackets, "the [Riemann] hypothesis" (acc-r2-7) | NP (quoted on screen); Fields Medal 2022 (OX) |
| N3 | Inside it, he says, is a remarkably simple new proof of Deligne's theorem, something mathematicians had tried hard to find | NP: "there's a actually remarkably simple proof of [Deligne]'s work"; "various mathematicians had tried quite hard to uh produce ... no one had been successful in that". Said as Maynard's |
| N4 | Alpöge's note mentions it too, but nobody has written it up yet | A p. 2: "the qN = M^k + R sign-only proof of Weil and Deligne"; no write-up found as of 2026-11-30 |
| N5 | Maynard's verdict: "no one was really close to this", though he adds that it builds on ideas from other recent breakthroughs (acc-2) | NP: "So my feeling is that no one was really close to this or thinking along the same lines. Um although you can certainly see that it feels like it's building on some of the ideas of some of the other recent breakthroughs." Both halves are on screen |

### 08a-field

| # | Claim | Source |
|---|---|---|
| F-S | Sutherland, who ran the checks: "the chance that anything is fishy here is approximately zero." | SAM: "Honestly the chance that anything is fishy here is approximately zero." |
| F-T | Terence Tao expects the digestion "will take some time." | TA: "I imagine the digestion process will take some time" |
| F-G | Granville (Université de Montréal) told Nature what was released is "garbled" | NA: "Andrew Granville, a number theorist at the University of Montreal in Canada"; "“What he released is garbled,” Granville says of Alpöge's document." |
| F-C | Conrad (Stanford) called releasing a proof its author doesn't fully understand "frankly completely outrageous" | CA, quoting the New York Times: "Dr. Conrad also said that it was "frankly completely outrageous" of Dr. Alpöge to release a proof that he did not fully understand." The NYT page was not read; the screen says "as quoted by Frank Calegari". Stanford: reactions research (proof-and-people.md; Mathematics Genealogy names Conrad as a Stanford advisor) |
| F-Cr | Credit is wide open (acc-10) | CA: "An AI-assisted proof is a new kind of intellectual achievement; how we assign credit will evolve organically"; NP: "we don't have a well definfined and set up structures for really disentangling these two" |
| F-Ca | Calegari (University of Chicago): "Levent found a book containing a proof and took it off the shelf. Now that we have the book, we can all try to read it." | CA; his affiliation from the reactions research (Chicago) |

### 08b-claude, 08c-limits, 08d-close

| # | Claim | Source |
|---|---|---|
| D1 | Alpöge works at Anthropic; the narrator is Claude, made by Anthropic (the screen names Opus 5.5, the model that built the video, `video.json` `builtBy`) | H1 |
| D2 | The checks can be rerun by anyone; some were run with Claude Code | RV, SU1 ("checks run with Claude Code"); LB's checks ran "on an inert export of the proof" |
| D3 | The proof covers Dirichlet L-functions, not the bigger family for every number field | RO theorem p. 41: "Let χ be a Dirichlet character modulo q_χ ≥ 1. Then L(s,χ) has no zeros in Re s > ½"; RV: "It is not GRH for Dedekind zeta functions or for automorphic L-functions in general." |
| D4 | Christopher Hooley's proof of Artin's conjecture on primitive roots still needs that bigger case | MO p. 10: "Hooley proved in 1967 that if the Riemann Hypothesis holds for the number fields Q(ζ_k, g^(1/k)) with k squarefree, then ..."; WK-Artin: "certain cases of the extended Riemann hypothesis". RH for those fields is RH for their Dedekind zeta functions, outside RO Step 15 |
| D5 | Alpöge expects that case too, with more time | A p. 1: "and I expect, with more time, the Extended Riemann Hypothesis too" |
| D6 | Clay's prize waits at least two years after publication; Clay lists the problem as active | CL rules: "(ii) at least two years must have passed since publication"; the problem page shows "Active" (read 2026-11-30) |
| D7 | The close: the primes wobble by about √x; Stepanov's trick (force vanishing, balance gain against cost); the chain plays multiplicity; the balance lands on ½ | A13; T2–T5; F1–F3 |
| D8 | Mathematicians have started a group effort, on Tao's blog, to write a proof people can read | TP: goals include "Obtaining a human-readable and understandable proof of RH and GRH" |
| D9 | Maynard expects to understand it within a year or two | NP: "I am going to understand a proof of the [Riemann] hypothesis you know maybe in a year's time maybe it will take me two years" |

## Computed (the builder's own runs)

`art/numbers.py` (cut 1, unchanged): `python3 -I videos/riemann-claude/art/numbers.py > videos/riemann-claude/art/numbers.json`, system
python3 with mpmath 1.3.0. It supplies C1 to C10 and the 02a, 02b, 03a and 03b charts (`art/fill.py` writes the paths).

`art/cut2.py` (cut 2, standard library only), run 2026-11-30 from the repo root:
`python3 -I videos/riemann-claude/art/cut2.py > videos/riemann-claude/art/cut2.json`, exit 0. It recomputes:

| Key in `cut2.json` | Value |
|---|---|
| `binom_20_10`, `binom_factors`, `product_10_to_20`, `four_to_ten` | 184,756 = 2² · 11 · 13 · 17 · 19; 11 · 13 · 17 · 19 = 46,189; 184,756 / 46,189 = 4; 4^10 = 1,048,576 |
| `legendre_100_3` | 33 + 11 + 3 + 1 = 48 against 100/2 = 50; slivers 0.33, 0.11, 0.70, 0.23 |
| `lemniscate_derivatives_at_0` | 1, −12, 3024, −4,390,848, 21,224,560,896 at orders 1, 5, 9, 13, 17 (exact fractions, from sl″ = −2 sl³) |
| `A17`, `A17_factors`, `A17_predictions` | 2⁸ · 3⁶ · 7² · 11 · 211; predicted ⌊17p/(p²−1)⌋ = 6, 2, 1 for 3, 7, 11 (6.375, 2.479, 1.558), actual 6, 2, 1; 5, 13, 17: exponent 0 |
| `p_over_p2_minus_1_equals_odd_powers` | p/(p²−1) = 1/p + 1/p³ + … for 3, 7, 11 |
| `balance_q_over_m_plus_m` | Q/m + m is least at m = √Q, value 2√Q (Q = 100, 10⁴, 10⁶) |
| `robin` | σ(5040) = 19,344 > e^γ · 5040 · ln ln 5040 = 19,237.06 |
| `miller_bases_100_digits` | 2 (ln 10^100)² = 106,038 |
| `gap_113_127` | 114 to 126: 13 numbers, all composite |
| `curve_y2_x3_plus_1` | N − (q + 1) for every prime q from 5 to 400, all within ±2√q; q = 13: N = 12, 11 affine solutions |

The scene script draws 01's curve mod 31, 07-model's grid mod 13 and wobble chart, and the 07a and 07f curves from the same
formulas at render time; the chart's dots are the same numbers as `curve_y2_x3_plus_1`.

## Shown on screen: code excerpt

| Excerpt | File and lines | Pin |
|---|---|---|
| Mathlib's statement of the hypothesis (06-lean) | `Mathlib/NumberTheory/LSeries/RiemannZeta.lean` lines 185–186 | leanprover-community/mathlib4 at `56a005855ea17e0b0958f73ec801ae140b0a1679`, the Mathlib revision in `grh-compact/lake-manifest.json` of lsernau/grh-lean at `72fead102f663d5c7a407964a13dc0cf9d977207` |

## Screenshots (captures)

None since round 1: 06b, which showed the Lean FRO statement, is retired.

## Portraits

Each file page's licence was read through the Commons API on 2026-11-30, and the build's licence gate checks it again. The review
packet's *Portraits* and `review/credits.txt` carry the credit lines for the description. Small originals are shown no larger than
they are: Alpöge (400 × 267) at 260 px high, Maynard (265 × 241) at 230, von Koch (247 × 353) at 250, Tao (400 × 266) at 190.

| Person | File page | Author | Licence |
|---|---|---|---|
| Bernhard Riemann | https://commons.wikimedia.org/wiki/File:Georg_Friedrich_Bernhard_Riemann.jpeg | no author given | public domain |
| David Hilbert | https://commons.wikimedia.org/wiki/File:Hilbert.jpg | unknown | public domain |
| Helge von Koch | https://commons.wikimedia.org/wiki/File:Helge_von_Koch.jpg | Olof Edlund, bookseller | public domain |
| Harald Cramér | https://commons.wikimedia.org/wiki/File:Harald_Cram%C3%A9r.jpeg | Konrad Jacobs, Erlangen (MFO) | CC BY-SA 2.0 de |
| Gary Miller | https://commons.wikimedia.org/wiki/File:Gary_Miller_May_2004.jpg ("Gary Miller, Carnegie Mellon University, May 2004") | Andrej Bauer | CC BY-SA 2.5 si |
| Levent Alpöge | https://commons.wikimedia.org/wiki/File:Levent_Alp%C3%B6ge_2024_MFO.jpg | Marlene Ruf (MFO) | CC BY-SA 2.0 de |
| Andrew Sutherland | https://commons.wikimedia.org/wiki/File:Andrew_Sutherland_at_MIT_in_2016.jpg | Ken Richardson | CC BY-SA 4.0 |
| André Weil | https://commons.wikimedia.org/wiki/File:Weil.jpg | Konrad Jacobs (MFO) | CC BY-SA 2.0 de |
| Pierre Deligne | https://commons.wikimedia.org/wiki/File:Deligne.jpg | User:Eecc ("private photo, March 2005, IAS") | public domain |
| Edmund Landau | https://commons.wikimedia.org/wiki/File:Edmund_Landau.jpg | unknown | public domain |
| Pafnuty Chebyshev | https://commons.wikimedia.org/wiki/File:Pafnuty_Lvovich_Chebyshev.jpg | unknown | public domain |
| Paul Erdős | https://commons.wikimedia.org/wiki/File:Paul_Erd%C5%91s.jpg (Budapest, fall 1992) | Kmhkmh | CC BY 3.0 |
| James Maynard | https://commons.wikimedia.org/wiki/File:James_Maynard_MFO_2013.jpg | Petra Lein (MFO) | CC BY-SA 2.0 de |
| Terence Tao | https://commons.wikimedia.org/wiki/File:Terence_C._Tao_Oberwolfach_2012.jpg (a portrait; the 2026 IPAM still has other people in frame) | Ivonne Vetter | CC BY-SA 2.0 de |
| Frank Calegari | https://commons.wikimedia.org/wiki/File:Calegari_frank.jpg ("Frank Calegari, Oberwolfach 2007") | Renate Schmid | CC BY-SA 2.0 de |

**Name cards, no usable photo** (Commons searched on 2026-11-30 by name, and by name with "mathematician" or "Oberwolfach"):
Abhishek Saha, Guy Robin, Luke Sernau, Michael Rubinstein, Sergei Stepanov, Andrew Granville, Brian Conrad, Christopher Hooley.
Each search found only other people of the same name or nothing; no photo was borrowed from elsewhere.

## Memes

Templates from memegen (github.com/jacebrowning/memegen, MIT), fetched at build, never committed; the review packet lists each with
its source. Round 1 kept only memes that carry a point and sit on no sincere line or new idea (novelty-4, engagement-5).

| Scene | Template | Lines | The point it lands |
|---|---|---|---|
| 03d | `dwight` | "ten trillion zeros checked. so it's proved." / "false. infinity is bigger." | V5, V7 |
| 07b | `fry` (moving) | "not sure if a root of order m" / "or differentiating whole numbers" | I2: the obstacle, in Alpöge's words |
| 07f | `interesting` | "I don't always pick a chain length" / "but when I do, it's √x" | F6; lands on the quote's last word (sync-3) |

## Generated pictures

Illustrations, never evidence, made on the GPU box with MOSS-Image SFT (`moss-t2i`); cutouts by Qwen-Image 2.1's background
removal. Prompts in `art/<name>.txt`, made by `art/gen.sh`; the pictures sit in `assets/art/` (never committed). No words in any.

| Picture | Where | Seed |
|---|---|---|
| `art/loupe.txt`, a magnifying glass | 01, over the wall of lines | 808069415062, cutout 673121421083 |
| `art/book.txt`, a closed book tied shut | 08a (Calegari's book); round 2 took it out of 08d (visuals-r2-6) | 405378643276, cutout 641701283396 |

The wall of lines in 01 and 05a is CSS stripes, an illustration of the archive's size, never its text.

## Voice and music

`fable-styled`: Kokoro-82M's voice bm_fable (Apache 2.0) as the reference clip, cloned and performed by Fish Audio Drama 3 (Fish
Audio Community License); a synthetic voice with no person behind it. Credit: "Narration: Kokoro-82M voice bm_fable (Apache 2.0),
performed by Fish Audio Drama 3 (built with Fish Audio)." The narration says it is Claude (08b). Music: the cut-1 beds, one per act,
made with ACE-Step 1.5 and levelled; checked for singing with faster-whisper (no words heard).

## Left out, and why

- **Round 1 retired these** (05b-the-archive, 06b-confidence, and lines cut from 05a, 07g, 08a): the 250,000-pages joke and the
  paper-stack picture (1.9, A9, C12); the Lean FRO's "We have full confidence" (4.4, LB, still a source of 1.5); "Claude flew, and
  danced, and sparkled" (2.3); the note's timeline labels "Stepanov determinant" and "GRH", replaced by plain words
  (consistency-4, -6); Kontorovich's and Buzzard's quotes (clarity-7: 08a keeps two reactions and the two critics); the names
  Hecke L-values and Euler systems (clarity-6: said as "the deepest tools"); the AKS caveat the voice never said (sync-1); the
  "a few bases" wording (acc-1). Their rows are in git history (commit 39bd016).
- **The rows only cut 1's retired scenes used** (05-august, 06a-statement, 07-chebyshev, 07-squeeze, 07a-the-squeeze,
  07b-the-chain, 07c-honest, 07d-step-back, 08-why, 08a-trust): Anthropic's August 41.6% → 67.2% result, Radziwiłł's "why?"
  quote, Maynard's IBM Think quotes, the anonymous Quanta expert, the timing of the IPO and the "cynical view", Masullo's
  940-page draft, the chess-board and flag pictures, the vise. Cut 1's `sources.md` (git history, commit 174563b) keeps them.
- **Sarnak**: his reaction is from Xinhua through a summary, and the summary says it does not mention Alpöge or Claude; the tie
  to this proof is weak. Not named.
- **The "gap at the prime 2" in Masullo's draft**: from an AI-assisted review (Naslund), not a settled finding (BV). Not said.
- **Conrad's words at the New York Times itself**: not read; quoted only as Calegari prints them, and the screen says so.
- **Hooley's year (1967)**: in MO, but not said; the voice needs only that it is still conditional.
- **Cramér's year**: Wikipedia cites a 1936 paper; no year is said.
- **The finite-field "sign-only" proof of Weil and Deligne in detail**: no write-up exists (N4).
- **Mertens's function, Lagarias, Chebyshev's bias, the least quadratic non-residue, the least prime in a progression**: true
  consequences (math brief §2), cut for length; 04a keeps five.
- **Weinberger, Artin via Hooley as "unlocked"**: they need RH for Dedekind zeta functions, outside RO Step 15 (D3, D4).
- **Cryptography**: no reliable source says RH or GRH affects encryption. Not mentioned.
- **Which Claude model found the proof**: no source names it; the video says "Claude".
