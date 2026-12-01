# Sources: riemann-claude, cut 2

Cut 2 explains the mathematics: what the Riemann hypothesis (RH) and its generalized version (GRH, for Dirichlet L-functions)
say, what they unlock, and how the Alpöge–Claude proof works, for a viewer who studied maths at college and has seen the
headlines. Experts appear briefly, to say why a step is remarkable. Every claim spoken, shown or captioned traces to a row
below. All retrievals are dated 2026-11-30 unless a row says otherwise.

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
| Chebyshev's principle | "A positive integer that is divisible by many primes but is not too large bounds a sum over those primes from above" (RO Step 5) | "the squeeze" is used for the principle and for the shortened proof's use of it, always one squeeze |
| the ceiling, the floor | the upper bound from size (Hadamard) and the lower bound from divisibility (the product formula) (RO §8) | "floor" is never used for the rounding-down function: 07c says "rounded down" |
| the volume, the box, a Gram determinant | H = det(⟨vᵢ, vⱼ⟩), the squared volume of the box the vectors span (RO p. 22) | not Alpöge's original object, which compared lattice slopes (RO p. 5); said "in the shortened proof" |
| theta lifts, the chain | a chain of m theta lifts applied to each vector before the one determinant is formed (RO p. 33) | never "repeated squeezes" |
| the weighted prime count | ψ(x), shown on screen (07c) | |
| complex multiplication | an extra symmetry; for the lemniscate sine, sl(iz) = i·sl(z) (ZG p. 8; RO §6) | |
| Alpöge | spelled Alpöge; `say` "Alpurgeh" | |
| Names said by the voice | Erdős "Airdish", Stepanov "Stepahnov", Deligne "Deleen", Weil "Vay", Kontorovich "Kontorovitch", Calegari "Calegahri", Granville "Granvil", Saha "Sahha", Hooley "Hooly", Cramér "Crahmair", von Koch "Kock", Hecke "Hecka", Dirichlet "Deereeshlay", Lean "Leen", Mathlib "Math lib", Numberphile "Numberfile" (`video.json` `say`) | |

## Claims, by scene

### 01-hook

| # | Claim | Source |
|---|---|---|
| H1 | On 20 November 2026 a mathematician at Anthropic posted a proof of RH found working with Claude | RU: "On 20 November 2026 Levent Alpöge announced a proof, found with Anthropic's Claude, of the Riemann Hypothesis and of the Generalized Riemann Hypothesis for Dirichlet L-functions." Anthropic: AN (2026-08-10), "Levent Alpöge and Ralph Furman, two of Anthropic's own mathematicians" |
| H2 | Seventeen million lines of code, 175,187 files; on screen 17,374,215 lines | RU: "175,187 files, about 17 million lines"; SE "Two editions": the original's 17,374,215 lines |
| H3 | Machines have checked every one | RV: "All 175,187 modules compile ... A replay of every module through Lean's kernel accepted all 175,187."; SU1 summary |
| H4 | "the most famous open problem about the prime numbers" | [gloss], the narrator's framing; CL calls RH one of seven Millennium problems; AJ's headline: "the world's most famous maths problem" |
| H5 | Mathematicians have been taking it apart to see what's inside | RO and ZG (expositions from the code); TP (a Polymath to write a readable proof); RU's list of others' checks |
| H6 | What they found is an old trick from counting points on curves, carried to the whole numbers, where nobody had made it work | A p. 1: "In Stepanov's argument resolving Riemann over function fields one uses a divisor involving multiplicity. This argument is a descendant of Stepanov's, but multiplicity is hard to find over the integers"; ZG p. 19: "the analogue of a function vanishing to order m in Stepanov's proof of the Riemann hypothesis for curves over finite fields"; NP: "there's always been this dream that maybe you could prove the [Riemann] hypothesis by taking [Deligne]'s work and transporting it into the setting of the real [Riemann] hypothesis. And in some sense this new proof seems to be enacting that dream"; "my feeling is that no one was really close to this". "Nobody had made it work" is [gloss] from these |
| H7 | On screen: the points of y² = x³ + 1 mod 31, and the primes to 60 | [ran] drawn by the scene script from the equation; [gloss] as a picture of "points on a curve" and "the whole numbers" |

### 02-primes, 02a-average, 02b-wobble (02a and 02b unchanged from cut 1)

| # | Claim | Source |
|---|---|---|
| C4 | Eleven and thirteen sit side by side; after 113 nothing until 127: thirteen numbers in a row, not one prime | [ran] cut 1's `art/numbers.json` `largest_gap_below_200` [14, 113, 127]; `art/cut2.json` `gap_113_127`: 114 to 126, 13 composites |
| C1 | 25, 168 and 78,498 primes up to 100, 1,000 and 1,000,000 | [ran] `art/numbers.json` |
| C2 | Up to a thousand about one in six is prime; up to a million, one in thirteen | [ran] 1000/168 = 5.95; 1,000,000/78,498 = 12.7 |
| V9 | The prime number theorem was proved in 1896 | WK-Prime_number_theorem: "proved independently by Jacques Hadamard and Charles Jean de la Vallée Poussin in 1896" |
| C3 | The curve expects about 78,628 primes up to a million; the real count is about 130 fewer | [ran] li(10^6) = 78,627.5; 129.5 |
| A13 | RH: the wobble is on the scale of the square root, about a thousand at a million; the slowly growing log factor is left out of the voice on purpose | WK-Riemann_hypothesis: π(x) − li(x) = O(x^β log x), RH is β = ½; CL: "The Riemann hypothesis tells us about the deviation from the average." |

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
| S2 | On screen: the tower of results resting on the assumption; its blocks are the results of 04a | [gloss] |

### 04a-unlocked

Each item needs only RH, or GRH for Dirichlet L-functions, so each is unconditional only if the proof stands (RO Step 15, theorem p. 41).

| # | Claim | Source |
|---|---|---|
| U1 | The prime count stays within about √x times a log of the smooth curve, forever: von Koch, 1901. On screen, Schoenfeld's explicit form, \|π(x) − li(x)\| < √x log x / 8π for x ≥ 2657 | WK-Riemann_hypothesis: von Koch "proved that the Riemann hypothesis implies the 'best possible' bound for the error of the prime number theorem" (cited "von Koch 1901"); the explicit bound "for all x ≥ 2657 (Schoenfeld 1976)" |
| U2 | Gaps between consecutive primes are at most about √p times a log: Cramér. On screen, Dudek's explicit form g_n < (4/π)√p_n log p_n for n ≥ 2 | WK-Riemann_hypothesis: "Cramér proved that, assuming the Riemann hypothesis, every gap is O(√p log p)"; WK-Prime_gap: Dudek, "also assuming Riemann hypothesis ... for all n ≥ 2, g_n < (4/π)√p_n log p_n". No year is said (math brief, *Not found* 6) |
| U3 | The proof also covers GRH for Dirichlet L-functions, which sort the primes into lanes (last digits 1, 3, 7, 9); every lane gets its fair share with a square-root error | RO Step 15: "The same argument, with Q replaced by Q times the modulus, proves the generalized Riemann hypothesis for every Dirichlet L-function"; WK-Generalized_Riemann_hypothesis: π(x, a, d) = Li(x)/φ(d) + O(x^(1/2+ε)) for coprime a, d; RO §3, p. 10: the characters pick out residue classes. Lanes: [gloss] for residue classes mod 10 |
| C5 | Primes up to a million by last digit: 19,617; 19,665; 19,621; 19,593 | [ran] `art/numbers.json` |
| U4 | Gary Miller's primality test, 1976, becomes proven: try the bases up to 2 (ln n)², a count growing like the square of the digits | SC Thm 1.2: under "the Generalized Riemann Hypothesis (GRH) for quadratic Dirichlet characters", a composite odd n fails the strong-probable-prime check for some base up to 2 (log n)² (constant due to Bach, read only via SC and WK); WK-Miller–Rabin_primality_test: Miller 1976. The Legendre symbol is a Dirichlet character, so the case is covered. "A few bases" is the voice's word for that count |
| U5 | On screen: a 100-digit number needs about 106,000 bases; an unconditional polynomial-time test already exists (AKS, 2002) | [ran] `art/cut2.json` `miller_bases_100_digits`; WK-Generalized_Riemann_hypothesis: AKS, 2002 |
| U6 | The sum of the divisors of every whole number above 5040 stays below e^γ n ln ln n; Robin, 1984: true exactly when RH is | WK-Divisor_function: "In 1984, Guy Robin proved that the inequality is true for all n > 5040 if and only if the Riemann hypothesis is true"; 5040 the largest known violation |
| U7 | On screen: σ(5040) = 19,344, over the bound 19,237 | [ran] `art/cut2.json` `robin` |
| U8 | Faces: von Koch, Cramér, Miller (photos); Robin (a name card) | *Portraits* |

### 05a-six-weeks, 05b-the-archive (05b unchanged)

| # | Claim | Source |
|---|---|---|
| 1.2 | "I believe I have, working with Claude, discovered a proof of the Riemann Hypothesis." | A p. 1 |
| 1.3 | A four-page note | QU: "uploaded a plaintive four-page paper to his personal website"; A is four pages |
| 1.7 | About six weeks by his note's timeline: "10/6/26: Stepanov determinant" to "11/16/26: GRH" (on screen) | A pp. 3–4, "a rough timeline Claude provided after a thorough search" |
| 2.3 | He steered them to the right setting; Claude far outpaced him near the finish line; "Claude flew, and danced, and sparkled." | A p. 1: "I guided us to the right situation analogous to that toy setting, and then Claude began to leave me in awe." "this time Claude far outpaced me near the finish line. No, Claude flew, and danced, and sparkled near that finish line." |
| 1.9, A9 | 05b: he posted the Lean files, wrote that he "amused himself and hit 250,000+ pages", and later said it was a joke: "I find big number extremely hilarious." | A p. 2, fn 2; QU (Nov 24 update) |
| C12 | 05b's paper stack is a generated illustration | *Generated pictures* |

### 06-lean, 06b-confidence

| # | Claim | Source |
|---|---|---|
| 4.2 | Every step follows from steps already checked, down to three axioms; the check lists any extra assumption; this proof needed none | RV: "The five theorems depend only on Lean's three standard axioms" (`propext`, `Classical.choice`, `Quot.sound`); "sorryAx ... is not among the 1,478,198 declarations". "All the way down" is [gloss] for a kernel check |
| 1.5 | The statement was matched to RH exactly as Mathlib writes it | LB: "both confirming that the theorem proved in Alpöge's library is exactly Mathlib's statement of the Riemann Hypothesis"; the excerpt shown is *Shown on screen* |
| 4.1 | Andrew Sutherland at MIT got it through first, before noon on 20 November | QU: "Andrew Sutherland at the Massachusetts Institute of Technology was the first; he finished shortly before noon."; SU1 |
| 4.3 | Two independent checking programs accepted it (nanoda, con-leche) | SU1: "two independently written kernels (nanoda, con-leche) accept the full export" |
| 4.4 | The next day: "We have full confidence that Alpöge's proof of the Riemann Hypothesis is correct." | LB, 2026-11-21 |
| 5.1 | Within days, Luke Sernau at Anthropic cut it to about 300,000 lines | SE (2026-11-25); RU: "about 76,000 lines (compact edition) or 300,000 lines (readable edition)" |
| R0 | Michael Rubinstein at Waterloo wrote a 49-page outline of how it works | RO title page: v1.5.7, 29 Nov 2026, 49 pages. On screen: "written with AI models, reshaped by Rubinstein; not refereed" (RO p. 6) |

### 07-model

| # | Claim | Source |
|---|---|---|
| M1 | Counting solutions of an equation like y² = x³ + 1 modulo a prime q: about q of them, wobbling around q | WK-Hasse: \|N − (q + 1)\| ≤ 2√q for an elliptic curve. The equation is the builder's choice of example: [gloss]. The counts on screen are [ran] for every prime q from 5 to 400 (`art/cut2.json` `curve_y2_x3_plus_1`; the scene script recomputes them), and all lie inside ±2√q |
| M2 | In the 1940s Weil proved the wobble is about √q; Weil saw this as RH for curves | WK-Riemann_hypothesis: the RH for curves over finite fields "was proved by André Weil around 1940"; WK-Hasse: "the analogue of the Riemann hypothesis for the function field"; WK-Weil_conjectures: Weil 1949, parts "consciously modelled on the Riemann zeta function" |
| M3 | The same square root the primes are supposed to have | [gloss]: error √q over a finite field against √x for the primes (math brief §3) |
| M4 | In 1974 Pierre Deligne proved it for every variety over a finite field | WK-Weil_conjectures: "the analogue of the Riemann hypothesis by Pierre Deligne (1974)" |
| M5 | On screen: mod 13, 12 + 1 wraps to 0, and y² = x³ + 1 has 11 solutions with x, y from 0 to 12 | [ran] `art/cut2.json`: q = 13, N − (q + 1) = −2, so 11 affine solutions |

### 07a-stepanov

| # | Claim | Source |
|---|---|---|
| T1 | In 1969 Sergei Stepanov found an elementary way to get the square root | Stepanov, Izv. Akad. Nauk SSSR 33 (1969) 1171–1181 (cited in ZG's references; not read); Bombieri, "Counting points on curves over finite fields (d'après S. A. Stepanov)", Séminaire Bourbaki (title read); TS §4. The first name is from Bombieri's title |
| T2 | The tool is a polynomial vanishing to order m at every solution | TS §4, steps 2–3: P vanishes to order m along the diagonal, so P(x, y, x^q, y^q) vanishes to order m at every 𝔽_q-point |
| T3 | Degree D allows at most D roots counted with multiplicity; each solution uses m; the count is at most D/m | ZG p. 32: "If P has distinct roots α1, ..., αs, each of multiplicity at least m ≥ 1, then ... Comparing degrees gives ms ≤ D." The 24, 3 and 8 on screen are an illustration |
| T4 | The conditions for that depth grow like m², and the polynomial has only so many coefficients | TS Lemma 4.7, p. 22: P exists when (q − 10m)(d − 10) > m(q + 10d + 20m); the m(...) side counts conditions and holds the 20m² term. The bars on screen are a schematic |
| T5 | So the error looks like q/m + m; m up to √q balances it and gives the square root | TS p. 24: "One can optimise this bound by setting m := C^(−1) sqrt(q)". The form q/m + m is the math brief's arithmetic from Lemma 4.7 (overcount O(q/m), cost O(m)), not a quote: **[gloss]**. The plot is the function 100/m + m, [ran], least at m = 10 (`art/cut2.json` `balance_q_over_m_plus_m`) |

### 07b-integers

| # | Claim | Source |
|---|---|---|
| I1 | Over the whole numbers there is no polynomial with the primes as roots and no obvious meaning for a root of order m | [gloss]; A p. 1 |
| I2 | "multiplicity is hard to find over the integers, corresponding to something like differentiating whole numbers" | A p. 1, verbatim on screen; the voice says "It's something like differentiating whole numbers" |
| I3 | Landau, 1905: only a ceiling is needed; a zero off the line would push the error up and down, so capping the upward swings is enough | RO Step 1: "One-sided bound (Landau, 1905). The error in counting primes only needs to be bounded from above, because a zero off the critical line would force it to be large in both directions." The wave and ceiling on screen are labelled "illustration" (a wave growing like x^¾ against √x) |
| I4 | The proof counts the primes that stay prime in a well-chosen number system built from the square root of a negative number: inert primes | RO §2: a sum over "the primes that stay prime in a well-chosen imaginary quadratic field", K = ℚ(√−d), d a prime ≡ 9239 mod Q, Q = 18480 |
| I5 | On screen: in ℤ[i], primes 4k + 3 stay prime, 5 = (2+i)(2−i) splits | ZG p. 8; the other factorisations are [ran] (each is a² + b²). Labelled an illustration; the proof's field is ℚ(√−d) |

### 07c-chebyshev

| # | Claim | Source |
|---|---|---|
| K1 | Chebyshev's principle, 1850: a number divisible by many primes can't be small | RO Step 5: "A positive integer that is divisible by many primes but is not too large bounds a sum over those primes from above."; RO p. 42: "Chebyshev's principle (Step 5) is from 1850." |
| K2 | Erdős's version: 20 choose 10 = 184,756; every prime between 10 and 20 divides it; 11 × 13 × 17 × 19 = 46,189; it is at most 4^10, about a million | RO §5: "Chebyshev's argument, in Erdős's version, rests on a simple observation about the binomial coefficient C(2n,n): every prime n < p ≤ 2n divides it, and it is at most 4^n". n = 10 is the builder's example: [ran] 184,756 = 2² · 11 · 13 · 17 · 19 = 4 × 46,189; 4^10 = 1,048,576 |
| K3 | Too many big primes and their product would burst the ceiling; so the primes are capped from above | [ran]: seven primes above 10 multiply to more than 10^7 > 1,048,576; RO §5 "bounds a weighted sum over primes from above" |
| K4 | How many times a prime divides a factorial is rounded down once per prime power; each rounding shaves a sliver; the slivers add up to as much as the signal | RO p. 13: the floors "cost up to 1 per prime power, as much as the main term"; Legendre's formula ⌊a/p⌋ + ⌊a/p²⌋ + … |
| K5 | On screen: 3 divides 100! 48 times (33 + 11 + 3 + 1) against the smooth 50 | [ran] `art/cut2.json` `legendre_100_3` (the example is the math brief's) |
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
| G3 | Ceiling: a box is no bigger than the product of its side lengths; floor: the higher-dimensional "a nonzero whole number is at least one", fed by the divisibility | RO §8 (Hadamard, H ≤ ∏‖vᵢ‖²; the product formula, "the higher-dimensional version of 'a nonzero integer is at least 1'"); RO p. 22: they play the roles of "Chebyshev's upper bound C(2n,n) ≤ 4^n" and "'a nonzero integer is at least 1'" |
| G4 | Both bounds are measured against the same enormous quantity, which cancels without being computed | RO §9: "Theorems A and B give an upper bound and Theorem C a lower bound relative to the same enormous main term h, so h cancels without being evaluated"; p. 33: "the cancellation of the main term h, whose value was never needed". The two rows on screen are a schematic of p. 33's (A, B) and (C), labelled so |
| G5 | The drawn box, its three vectors and the gauge are an illustration of a three-vector Gram box | [gloss] |

### 07f-chain

| # | Claim | Source |
|---|---|---|
| F1 | Before the volume is formed, each vector passes a chain of m theta lifts; each lift adds the guaranteed divisibility once more; that is the integers' version of a root of order m | RO p. 33: "The lifts are applied to each vector before the determinant is formed, so there is still one Gram determinant. Each lift contributes the inert-prime divisibility once more, which is why the left side of (M) is m·rem"; ZG p. 19: "Composing m lifts multiplies the matrices, so the exponents add: this is the analogue of a function vanishing to order m in Stepanov's proof" |
| F2 | The gain grows like m; the costs like m², inside a budget of about x | RO Step 10: "a gain linear in m, while the bounds for the accumulated costs are quadratic in m; taking m ~ sqrt(x) keeps these within the error budget"; RO p. 33: three costs O(f m² b …) against allowances of size f·x·b times log powers |
| F3 | The error looks like x/m + m, balanced at m = √x, giving √x: real part ½ | ZG p. 5: "With m lifts there is an error x/m, made once at the two ends of the chain, and an error m, accumulated over the steps. They balance at m ≈ sqrt(x). This is where the exponent ½ comes from."; RO p. 34: "The exponent ½ is an optimization at the very end: it is where the linear gain in m meets the quadratic cost" |
| F4 | Side by side with Stepanov's q/m + m: the same shape | [gloss]: the pairing is the builder's; each half is sourced (T5, F3); both plots draw the same function 100/m + m, [ran] |
| F5 | Still one squeeze on one volume; the chain is what goes into it | RO p. 33 (F1). This corrects cut 1 |
| F6 | Alpöge: the length of the chain, √x, was Claude's suggestion: "And yet, what else could it be?" | A p. 1: "for the von Mangoldt sum of length X, Claude's suggested length of chain of theta lifts, in view of each mimicking multiplicity, was √X. (And yet, what else could it be?)" |
| F7 | The gain, cost and budget plot is an illustration | [gloss] |

### 07g-zeros

| # | Claim | Source |
|---|---|---|
| Z1 | The inert-prime sum also feels zeros of related functions (the twists); bounding it does not need the hypothesis for them | RO p. 9: "So one might fear that bounding R needs the Riemann hypothesis for the twists. It does not." |
| Z2 | The bound is built first for every choice; only then, given a supposed zero off the line, is the number system picked so its twists have no zeros nearby; most choices work | RO p. 10: "The bound (goal) is proved for every d in the class by a construction that uses no information about zeros. Only afterwards ... are the box and then d chosen"; RO Step 4: "zeros a fixed distance to its right are rare, so most primes d have none in the box". The map on screen is labelled an illustration |
| Z3 | Swap in a modulus, nothing else changes: GRH for every Dirichlet L-function | RO Step 15; p. 42: "Nothing else changes" |
| Z4 | The hard part is three theorems: the vectors are short, there are enough of them, the floor holds; the last is the deepest, with Hecke L-values and Euler systems | RO §12–14: Theorem A (short forms), B (enough forms), C (integral forms are long: the product formula, Hecke L-values, Euler systems); p. 41: "The inputs of this step are the deepest in the proof" |
| Z5 | In the shortened proof that is where the length of the code lies | RO p. 6: A, B and C are stated "without proving them; they are where the length of the Lean development lies" (the shortened development; no source splits the original: math brief traps table) |

### 07h-remarkable

| # | Claim | Source |
|---|---|---|
| N1 | The analytic half is classical: Landau, Chebyshev's principle from 1850; what's new is the global object and its floor | RO p. 42: "The analytic reduction ... is classical in its tools ... Chebyshev's principle (Step 5) is from 1850. What is new is the global object and its lower bound: Gram determinants of algebraic modular forms on unitary groups, built from iterated theta lifts, and Theorem C." |
| N2 | Maynard, a Fields medallist, on Numberphile: he'd always believed a proof would need deep analysis and deep algebra, and that is what this looks like | NP: "I always believed that the [Riemann] hypothesis kind of required deep analysis and deep algebra and you needed insights from both sides. And so I always assumed that a proof would involve these two ingredients in a fairly substantial way. And I think that's exactly what the current proof looks like." Fields Medal 2022 (OX) |
| N3 | Inside it, he says, is a remarkably simple new proof of Deligne's theorem, something mathematicians had tried hard to find | NP: "within this proof of the [Riemann] hypothesis, there's a actually remarkably simple proof of [Deligne]'s work using completely uh different and new ideas"; "various mathematicians had tried quite hard to uh produce ... no one had been successful in that". Said as Maynard's |
| N4 | Alpöge's note mentions it too, but nobody has written it up yet | A p. 2: "the qN = M^k + R sign-only proof of Weil and Deligne"; fn 3, p. 3. No write-up found as of 2026-11-30; RO and ZG never mention Deligne (an absence in what was read) |
| N5 | "No one was really close." | NP: "So my feeling is that no one was really close to this or thinking along the same lines." The screen shows "… no one was really close to this" |

### 08a-field

| # | Claim | Source |
|---|---|---|
| F-S | Sutherland: "the chance that anything is fishy here is approximately zero." | SAM: "Honestly the chance that anything is fishy here is approximately zero." |
| F-K | Kontorovich, Rutgers: the computer is "way pickier than I am", but he still has to do the work to understand it | AP: "Does that mean I understand it? Not yet. But the computer is extraordinarily picky, way pickier than I am and so if you can satisfy the computer, there's a very, very good chance you're going to satisfy me too ... But I have to do the work." |
| F-T | Tao expects the digestion "will take some time." | TA: "I imagine the digestion process will take some time, though in this case at least we have a human author to communicate with" |
| F-B | Buzzard calls the code, for now, "gobbledygook", and the theorem the foot of a mountain | AJ: "At the minute, the proof is just millions of lines of gobbledygook written in a strange programming language"; "The Riemann hypothesis is just, in some sense, at the foot of a mountain ... We're beginning our trek up the mountain with this theorem." Kevin Buzzard, Imperial College London. "The foot of a mountain" is said as a paraphrase, not a quote |
| F-G | Granville told Nature what was released is "garbled" | NA: "“What he released is garbled,” Granville says of Alpöge's document." (Université de Montréal) |
| F-C | Conrad called releasing a proof its author doesn't fully understand "frankly completely outrageous" | CA, quoting the New York Times: "Dr. Conrad also said that it was "frankly completely outrageous" of Dr. Alpöge to release a proof that he did not fully understand." The NYT page was not read; the screen says "as quoted by Frank Calegari" |
| F-Ca | Calegari: "Levent found a book containing a proof and took it off the shelf. Now that we have the book, we can all try to read it." | CA |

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

| Page | Marked words | Claim |
|---|---|---|
| https://leanprover-community.github.io/blog/posts/riemann-hypothesis/ | "We have full confidence" | 4.4 |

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
| Alex Kontorovich | https://commons.wikimedia.org/wiki/File:Kontorovich_2011.jpg ("Alex Kontorovich, Oberwolfach 2011") | Katrin Schmid | CC BY-SA 2.0 de |
| Terence Tao | https://commons.wikimedia.org/wiki/File:Terence_C._Tao_Oberwolfach_2012.jpg (a portrait; the 2026 IPAM still has other people in frame) | Ivonne Vetter | CC BY-SA 2.0 de |
| Kevin Buzzard | https://commons.wikimedia.org/wiki/File:Kevin_buzzard_in_2007.jpg | Paula Buzzard | CC BY-SA 3.0 |
| Frank Calegari | https://commons.wikimedia.org/wiki/File:Calegari_frank.jpg ("Frank Calegari, Oberwolfach 2007") | Renate Schmid | CC BY-SA 2.0 de |

**Name cards, no usable photo** (Commons searched on 2026-11-30 by name, and by name with "mathematician" or "Oberwolfach"):
Abhishek Saha, Guy Robin, Luke Sernau, Michael Rubinstein, Sergei Stepanov, Andrew Granville, Brian Conrad, Christopher Hooley.
Each search found only other people of the same name or nothing; no photo was borrowed from elsewhere.

## Memes

Templates from memegen (github.com/jacebrowning/memegen, MIT), fetched at build, never committed; the review packet lists each with its source.

| Scene | Template | Lines | The point it lands |
|---|---|---|---|
| 02b | `nice` | "the wobble at a million: 130" / "so I got that goin' for me" | C3 |
| 03d | `dwight` | "ten trillion zeros checked. so it's proved." / "false. infinity is bigger." | V5, V7 |
| 05a | `happening` (moving) | "a proof of the Riemann hypothesis?" / "it's happening" | 1.2: a claim, so the question mark |
| 05b | `seagull` | "250,000" / "pages!" | 1.9 |
| 07c | `jd` | "a trick from 1850" / "still squeezing primes" | K1 |
| 07e | `box` | "the enormous quantity, never computed" / "what's in the box?!" | G4 |
| 07f | `interesting` | "I don't always pick a chain length" / "but when I do, it's √x" | F6 |
| 08b | `keanu` | "what if the narrator" / "is a Claude too" | D1 |
| 08d | `sohappy` | "a proof people can read" / "I would be so happy" | D8 |

## Generated pictures

Illustrations, never evidence, made on the GPU box with MOSS-Image SFT (`moss-t2i`); cutouts by Qwen-Image 2.1's background
removal. Prompts in `art/<name>.txt`, made by `art/gen.sh`; the pictures sit in `assets/art/` (never committed). No words in any.

| Picture | Where | Seed |
|---|---|---|
| `art/stack.txt`, a column of copy paper | 05b, the "250,000 pages" joke | 65992655344 |
| `art/loupe.txt`, a magnifying glass | 01, over the wall of lines | 808069415062, cutout 673121421083 |
| `art/book.txt`, a closed book tied shut | 08a (Calegari's book) and 08d | 405378643276, cutout 641701283396 |

The wall of lines in 01 and 05b is CSS stripes, an illustration of the archive's size, never its text.

## Voice and music

`fable-styled`: Kokoro-82M's voice bm_fable (Apache 2.0) as the reference clip, cloned and performed by Fish Audio Drama 3 (Fish
Audio Community License); a synthetic voice with no person behind it. Credit: "Narration: Kokoro-82M voice bm_fable (Apache 2.0),
performed by Fish Audio Drama 3 (built with Fish Audio)." The narration says it is Claude (08b). Music: the cut-1 beds, one per act,
made with ACE-Step 1.5 and levelled; checked for singing with faster-whisper (no words heard).

## Left out, and why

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
