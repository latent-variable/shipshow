# Sources: riemann-claude, cut 3

Cut 3 explains the mathematics from the ground up: what the Riemann hypothesis (RH) and its generalized version (GRH, for
Dirichlet L-functions) say, what they unlock, and how the Alpöge–Claude proof works, for a viewer who studied maths at college
and has seen the headlines. Experts appear briefly, to say why a step is remarkable. Every claim spoken, shown or captioned
traces to a row below. The rows follow the cut-3 script (46 scene files); rows only retired scenes used are under *Left out, and
why*. All retrievals are dated 2026-11-30 unless a row says otherwise.

How each source was read: **read** means the page or PDF text was fetched and read; **summary** means it came back only through
a summarising model and is never quoted; **second-hand** means the words were read only where another source quotes them, and
the row says whose quote it is. **[gloss]** marks the builder's own wording or picture, built from the rows it cites, never a
claim of any source. **[ran]** marks arithmetic the builder computed (*Computed*).

**Cut 1's error, corrected.** Cut 1 said the squeeze is "repeated about the square root of x times". In the shortened proof
there is **one** Gram determinant, formed after each vector passes a chain of about √x theta lifts (RO p. 33: "The lifts are
applied to each vector before the determinant is formed, so there is still one Gram determinant."). Cut 3 says so in 07r and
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
| WK-x, WP | Wikipedia, read as wikitext through the MediaWiki API on 2026-11-30: Riemann_hypothesis, Generalized_Riemann_hypothesis, Prime_number_theorem, Prime_gap, Divisor_function, Weil_conjectures, Hasse's_theorem_on_elliptic_curves, Miller–Rabin_primality_test, Artin's_conjecture_on_primitive_roots. **Cut 3's additions (WP), read as plain-text extracts through the same API on 2026-11-30**, URL https://en.wikipedia.org/wiki/<Page>: Carl_Friedrich_Gauss, Prime-counting_function, Logarithmic_integral_function, Basel_problem, Euler_product, Riemann_zeta_function, Analytic_continuation, Explicit_formula_(L-function), Binomial_distribution, Binomial_theorem, Finite_field, Quadratic_residue, Elliptic_curve, Fermat's_little_theorem, Polynomial, Multiplicity_(mathematics), Fermat's_theorem_on_sums_of_two_squares, Gaussian_integer, Legendre's_formula, Lemniscate_elliptic_functions, Hadamard's_inequality (Function_field_analogy returned only a glossary, unused). Tertiary: used for long-settled history and statements, with the original paper named where Wikipedia names it | read |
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
| Chebyshev's principle | "A positive integer that is divisible by many primes but is not too large bounds a sum over those primes from above" (RO Step 5) | "the cap" is the one-sided result (07i, 07l); "the squeeze" is the principle itself, named in 07l ("divisibility pushes the number up, its size holds it down") and used for the shortened proof's use of it, always one squeeze (consistency-r2-1) |
| the ceiling, the floor | only the box's bounds in 07p and 07q: the upper bound from size (Hadamard) and the lower bound from divisibility (the product formula) (RO §8) | Landau's bound is "a one-sided cap" (07i), Chebyshev's "the cap" (07l), so ceiling and floor mean one thing (clarity-2); "floor" is never the rounding-down function |
| the volume, the box, a Gram determinant | H = det(⟨vᵢ, vⱼ⟩), the squared volume of the box the vectors span (RO p. 22) | not Alpöge's original object, which compared lattice slopes (RO p. 5); said "in the shortened proof" |
| theta lifts, the chain | a chain of m theta lifts applied to each vector before the one determinant is formed (RO p. 33) | never "repeated squeezes" |
| the weighted prime count | ψ(x), shown on screen (07m) | |
| complex multiplication | an extra symmetry; for the lemniscate sine, sl(iz) = i·sl(z) (ZG p. 8; RO §6) | |
| Alpöge | spelled Alpöge; `say` "Alpurgeh" | |
| Names said by the voice | Erdős "Airdish", Stepanov "Stepahnov", Deligne "Deleen", Weil "Vay", Kontorovich "Kontorovitch", Calegari "Calegahri", Granville "Granvil", Saha "Sahha", Hooley "Hooly", Cramér "Crahmair", von Koch "Kock", Hecke "Hecka", Dirichlet "Deereeshlay", Lean "Leen", Mathlib "Math lib", Numberphile "Numberfile" (`video.json` `say`) | |

## Claims, by scene

Cut 3 keys the rows to the cut-3 scene ids (the `script/` file names). New cut-3 claims carry ids **X1 to X23**, each read from the
page named in its row on 2026-11-30 (Wikipedia pages read as plain-text extracts through the MediaWiki API, tag **WP**: *Page*
means https://en.wikipedia.org/wiki/Page). The curve in 07 is now **y² = x³ − x + 1** (the old y² = x³ + 1 and its rows are gone).

### 01-hook

| # | Claim | Source |
|---|---|---|
| H0 | Count the primes up to a million: 78,498; the smooth curve that predicts them is off by only 130. Why so little? (a question, no claim). On screen the 130 is a bar drawn to scale against a dashed box for the room the hypothesis allows, about √x = 1,000 (visuals-r2-4) | C1, C3 ([ran] li(10^6) = 78,627.5); A13 for the 1,000 |
| H00 | RH says the primes never stray much further than that: about the square root of how far you've counted | A13 |
| H000 | For 167 years nobody could prove it | C11 (1859 to 2026, arithmetic); CL "Active" |
| H6 | A place where the same square root was proved long ago: curves over finite fields | M2 (Weil, 1940s) |
| H7 | It was later proved again with a simple trick: force a polynomial to vanish many times over | T1, T2 (Stepanov 1969, after Weil); "simple" is TS's "elementary" in the voice's word |
| H8 | Over the whole numbers that trick had no obvious meaning; Alpöge says it's "something like differentiating whole numbers" | A p. 1: "multiplicity is hard to find over the integers, corresponding to something like differentiating whole numbers" |
| H9 | In November, Alpöge, working with Claude, posted a proof that finds a meaning for it, and proof checkers have accepted it | H1 (20 November 2026; the video is dated 30 November); A p. 1: "This argument is a descendant of Stepanov's"; ZG p. 19 (the chain of lifts as the analogue of vanishing to order m); WP *Riemann hypothesis*: "an early milestone in the proof is a 'descendant' of Sergei Stepanov's argument that led to a simplified proof of the Riemann hypothesis for curves over finite fields". "Finds a meaning for it" is [gloss] for those lines. Checkers: 4.2, 4.3 |
| H7a | 01's second frame: the solutions of y² = x³ − x + 1 mod 31 as dots on a 31 × 31 grid ("curves over finite fields"), a polynomial (x − 1)²(x − 2.5)²(x − 4)² touching zero three times ("force a polynomial to vanish many times"), and the primes up to 60 as ticks ("the whole numbers") | [ran] the dots are computed at render time in `scenes.html` from the same curve as 07 (`art/cut3.py` `mod7` is its q = 7 case); the polynomial is [gloss], an illustration of vanishing to order 2; the ticks are the primes ≤ 60 |

### 02-primes, 02a-average, 02b-wobble, 02c-coins

| # | Claim | Source |
|---|---|---|
| C4 | (02-primes) Eleven and thirteen sit side by side; after 113 nothing until 127: thirteen numbers in a row, not one prime | [ran] `art/numbers.json` `largest_gap_below_200` [14, 113, 127]; `art/cut2.json` `gap_113_127`: 114 to 126, 13 composites |
| X1 | (02a) As a teenager Gauss spotted the rule: near n, about one number in ln n is prime. The smooth curve is the integral of those chances, li(x) = ∫ dt / ln t | WP *Prime number theorem*: "Carl Friedrich Gauss considered the same question at age 15 or 16 'in the year 1792 or 1793', according to his own recollection in 1849"; the same page: "the probability that a random integer not greater than N is prime is very close to 1 / log(N)"; WP *Carl Friedrich Gauss*: "One of Gauss's first results was the empirically found conjecture of 1792 – the later called prime number theorem – giving an estimation of the number of prime numbers by using the integral logarithm"; WP *Logarithmic integral function*: li(x) = ∫₀ˣ dt / ln t. **Caveats:** the age rests on Gauss's own recollection fifty-odd years later; WP *Prime number theorem* credits the li form to Dirichlet (1838), "which he communicated to Gauss", so "the integral" is the standard curve, not necessarily Gauss's first wording; "spotted the rule" is [gloss] for "considered the same question" |
| C2' | (02a) Near a thousand about one number in seven is prime, near a million one in fourteen | [ran] 1/ln 1000 = 0.1448 (1 in 6.9); 1/ln 10^6 = 0.0724 (1 in 13.8). This replaces cut 2's "one in six / one in thirteen" (counts up to x, not near x) |
| V9 | (02a) The prime number theorem was proved in 1896 | WP *Prime number theorem*: "proved independently by Jacques Hadamard and Charles Jean de la Vallée Poussin in 1896" |
| C3 | (02b) The wobble is about a thousand at a million on the hypothesis's scale; the real wobble is 130 (the curve expects about 78,628, the real count is 129.5 fewer) | [ran] li(10^6) = 78,627.5; 129.5 |
| A13 | (02b) RH: the wobble stays on the scale of the square root, about a thousand at a million; the slowly growing log factor is left out of the voice on purpose | WP *Riemann hypothesis*: π(x) − li(x) = O(x^β log x), RH is β = ½; CL: "The Riemann hypothesis tells us about the deviation from the average." |
| X2 | (02c) A million fair coin flips: you expect half a million heads; the standard deviation of the number of heads is ½√n = 500. "The typical miss is five hundred: half the square root of a million" | [ran] ½ · √(10^6) = 500 (`art/cut3-data.py`; recomputed 2026-11-30); WP *Binomial distribution*: "Var(X) = npq = np(1−p)", so n = 10^6, p = ½ gives variance 250,000 and SD 500. **Imprecision to know:** 500 is the *standard deviation*; the *average size* of the miss is √(2/π)·500 ≈ 399, so "a few hundred" and "five hundred" both read true, but "the typical miss is five hundred" is the SD, not the mean absolute miss |
| X20a | (02c) "A square-root error is the fingerprint of things with no pattern"; "the primes are no wilder than coin flips" beyond the average | **[gloss]**: the builder's analogy. It is the heuristic reading of RH (random-model reading), not a theorem; CL says only "the deviation from the average" |

### 03-riemann, 03a-product, 03b-arrows

| # | Claim | Source |
|---|---|---|
| 6.1, W1 | (03) In 1859 Riemann wrote a paper about counting primes; zeta adds 1/n^s | WP *Riemann zeta function*: "Bernhard Riemann's seminal 1859 article 'On the Number of Primes Less Than a Given Magnitude' extended Euler's definition to a complex variable"; CL |
| X3 | (03) ζ(2) = 1 + ¼ + 1/9 + 1/16 + … ≈ 1.645 = π²/6, shown by Euler | WP *Basel problem*: "The sum of the series is approximately equal to 1.644934"; "Euler found the exact sum to be π²/6 and announced this discovery in 1735"; [ran] ζ(2) = 1.6449340668 = π²/6 |
| W2, X4 | (03a) Euler's product: the same total is a product with one factor per prime; each factor is a geometric series; multiplying out gives one over every product of prime powers, and each whole number is such a product in exactly one way | WP *Riemann zeta function*: "In 1737, the connection between the zeta function and prime numbers was discovered by Euler, who proved the identity ∑ 1/n^s = ∏_p 1/(1 − p^(−s))"; "The proof of Euler's identity uses only the formula for the geometric series and the fundamental theorem of arithmetic."; WP *Euler product*: the Euler product for ζ(s) "also using the sum of the geometric series". (Valid for Re(s) > 1: "Both sides of the Euler product formula converge for Re(s) > 1") |
| X20b | (03a) "That's how zeta knows about primes" | **[gloss]** of the Euler product |
| 6.1' | (03b) Riemann's move: let s be complex; n^s is "an arrow", the real part of s sets its length, the imaginary part its angle; zeta adds arrows tip to tail | n^(−s) = n^(−σ) · e^(−it ln n): modulus n^(−σ), angle −t ln n ([ran] identity, standard). The picture and "phasors" are **[gloss]** |
| X5 | (03b) The sum settles only when the real part of s exceeds 1; there is one way to extend it to the rest of the plane, and that extension is zeta; a zero is an input where the extended function is zero | WP *Riemann zeta function*: the series "converges absolutely to an analytic function for s such that σ > 1 and diverges for all other values of s. Riemann showed that the function defined by the series on the half-plane of convergence can be continued analytically to all complex values s ≠ 1"; "meromorphic function on the whole complex plane, which is holomorphic everywhere except for a simple pole at s = 1 with residue 1"; uniqueness: WP *Analytic continuation*: "Analytic continuations are unique in the following sense: if V is the connected domain of two analytic functions F1 and F2 such that U is contained in V and for all z in U [they agree], then ... they agree on all of V". The script now says "keep it differentiable" (screen: "the one differentiable way"), meaning complex-differentiable, which is what uniqueness needs, and "everywhere except the single point s equals one", where zeta has a simple pole |

### 03c-nulls, 03d-onewave, 03e-waves, 03f-the-map, 03g-why-the-line, 03h-checked

| # | Claim | Source |
|---|---|---|
| X6 | (03c) Walking up the line of real part ½, the size of zeta touches zero at heights 14.13, 21.02, 25.01 | WP *Riemann zeta function*: "the zero with smallest non-negative imaginary part is 1/2 + 14.13472514... i"; [ran] mpmath `zetazero` 1, 2, 3 = 14.134725, 21.022040, 25.010858 (`art/numbers.json` `wave_curves`, and recomputed 2026-11-30). "A frequency response with notches" is a **[gloss]** picture |
| 6.4 | (03d, 03h) Riemann's 1859 paper; his exact formula for the prime count adds a term for every zero; he wrote that it is very probable they all lie on the line ("es ist sehr wahrscheinlich") | WP *Riemann hypothesis*; WP *Explicit formula (L-function)*: "explicit formulae ... relations between sums over the complex number zeroes of an L-function and sums over prime powers, introduced by Riemann (1859)"; "f(x) = li(x) − ∑_ρ li(x^ρ) − log 2 + ∫ ..." |
| X7 | (03d) Each zero ρ = β + iγ gives a wave x^ρ = x^β · e^(iγ ln x): a size x^β times an oscillation cos(γ ln x); the height γ sets the pitch, the real part β sets how fast it grows | WP *Explicit formula (L-function)*: von Mangoldt: "ψ₀(x) = x − ∑_ρ x^ρ/ρ − log(2π) − ½ log(1 − x^(−2))"; |x^ρ| = x^β ([ran] identity, standard); RO p. 7: a zero with β > ½ "makes ψ(x) − x oscillate with amplitude about x^β". **Imprecisions to know:** the true terms are x^ρ/ρ (for ψ) or li(x^ρ) (for π, Riemann's own form), so each wave is x^ρ divided by ρ (or log x), and the oscillation is in ln x, so "frequency γ" means frequency in ln x, not in x; the script's "its wave is x raised to that complex power" drops the 1/ρ |
| X7a | (03d) "It works like a Fourier series for the primes, and the zeros are the frequencies" | **[gloss]**: the builder's analogy, cited from X7 (a sum of oscillations, one per zero, with frequencies the γ's); not a statement of any source. WP *Explicit formula (L-function)*: "the zeros of the Riemann zeta function control the oscillations of primes around their 'expected' positions" |
| C7, C18 | (03e) Riemann's formula with 3, 10, 30 and 100 pairs of zeros climbs the staircase to 60 | [ran] `art/numbers.json` `wave_curves` |
| V8, C6 | (03f) The obvious zeros at every negative even number, −2, −4, −6 and on forever (on screen: "every negative even number", "…"); the strip; every zero ever found is on the line of real part ½ | WP *Riemann zeta function*: "the functional equation implies that ζ(s) has a simple zero at each even negative integer s = −2n, known as the trivial zeros"; WP *Riemann hypothesis* |
| X22 | (03f, 07s) The zeros come in mirror pairs across the line: if ρ is a zero, so is 1 − ρ | WP *Riemann zeta function*: "Combining this symmetry [about the real axis] with the functional equation, furthermore, one sees that the non-trivial zeros are symmetric about the critical line Re(s) = 1/2." |
| C10 | (03g) A zero's wave grows like x to the power of its real part: on the line like √x; further east, faster | X7; RO p. 7 |
| X8 | (03g) At a million, x^0.8 is "over sixty thousand" and the square root is a thousand | [ran] (10^6)^0.8 = 63,096 (63,095.73); √(10^6) = 1,000 |
| V5, C9 | (03h) More than ten trillion zeros checked, all on the line | CL: "the first 10,000,000,000,000 solutions"; PT abstract; [ran] about 1.24 × 10^13 zeros below 3·10^12 |
| V7 | (03h) Infinitely many zeros | WP *Riemann hypothesis*: Hardy (1914) and Hardy and Littlewood (1921) |

### 04-stakes, 04a-unlocked, 04b-lanes

Each item in 04a and 04b needs only RH, or GRH for Dirichlet L-functions, so each is unconditional only if the proof stands (RO Step 15, theorem p. 41).

| # | Claim | Source |
|---|---|---|
| 6.6 | (04) Hilbert's list, 1900; a Millennium Prize Problem, 2000; a million dollars | CL: "$1 million allocated to the solution of each problem"; announced "May 24, 2000"; Hilbert's address "August 9, 1900"; WK: part of Hilbert's eighth problem |
| S1 | (04) Mathematicians assumed it and built on top; Saha, at Queen Mary, puts the count at hundreds of results | AJ: "hundreds of other mathematical results have been proved assuming this hypothesis is true", Abhishek Saha, "Queen Mary University of London, told Al Jazeera." No firmer count found (math brief, *Not found* 2) |
| S2 | (04) On screen: the tower of results resting on "the Riemann hypothesis and its generalized version: assumed, not proved" (acc-3); its blocks are the results of 04a and 04b | [gloss] |
| U1 | (04a) The prime count stays within about √x times a log of the smooth curve, forever: von Koch, 1901. On screen, Schoenfeld's explicit form, \|π(x) − li(x)\| < √x log x / 8π for x ≥ 2657, labelled "Schoenfeld's explicit form" (acc-r2-6) | WP *Riemann hypothesis*: von Koch "proved that the Riemann hypothesis implies the 'best possible' bound for the error of the prime number theorem" (cited "von Koch 1901"); the explicit bound "for all x ≥ 2657 (Schoenfeld 1976)"; A13 for the same √x |
| U2 | (04a) Gaps between consecutive primes are at most about √p times a log: Cramér. On screen, the gap after p is O(√p · log p) (acc-r3-2) | WP *Riemann hypothesis*: "Cramér proved that, assuming the Riemann hypothesis, every gap is O(√p log p)"; WP *Prime gap*: Dudek, "g_n < (4/π)√p_n log p_n". No year is said |
| U8 | (04a, 04b) Faces: von Koch, Cramér, Miller (photos, each arriving as the voice names the person); Robin (a name card) | *Portraits* |
| U3 | (04b) The proof also covers GRH for Dirichlet L-functions, which sort the primes into lanes (last digits 1, 3, 7, 9); every lane gets its fair share with a square-root error | RO Step 15; WP *Generalized Riemann hypothesis*: π(x, a, d) = Li(x)/φ(d) + O(x^(1/2+ε)) for coprime a, d; RO §3, p. 10. Lanes: [gloss] for residue classes mod 10 |
| C5 | (04b, on screen) Primes up to a million by last digit: 19,617; 19,665; 19,621; 19,593 | [ran] `art/numbers.json` |
| U4 | (04b) Gary Miller's primality test becomes proven: check the bases up to a small multiple of the square of the number's log. On screen: odd n, bases up to 2 (ln n)², "the constant 2 is Bach's (1990)" | SC Thm 1.2: under "the Generalized Riemann Hypothesis (GRH) for quadratic Dirichlet characters", a composite odd n fails the strong-probable-prime check for some base up to 2 (log n)²; the constant is Bach's, Math. Comp. 55 (1990), read only via SC and WK; WP *Miller–Rabin primality test*: Miller 1976 |
| U5 | (04b, on screen if kept) A 100-digit number, every base up to about 106,000 | [ran] `art/cut2.json` `miller_bases_100_digits` = 106,038 |
| U6 | (04b) The sum of the divisors of every whole number above 5040 stays below a simple bound; Robin, 1984: true exactly when RH is | WP *Divisor function*: "In 1984, Guy Robin proved that the inequality is true for all n > 5040 if and only if the Riemann hypothesis is true"; 5040 the largest known violation |
| U7 | (04b, on screen if kept) σ(5040) = 19,344, over the bound e^γ n ln ln n = 19,237 | [ran] `art/cut2.json` `robin` |

### 05a-six-weeks

| # | Claim | Source |
|---|---|---|
| H1 | Alpöge works at Anthropic | AN: "Levent Alpöge and Ralph Furman, two of Anthropic's own mathematicians" |
| 1.2 | On November 20th he posted a four-page note that says "I believe I have, working with Claude, discovered a proof of the Riemann Hypothesis." (acc-r2-3: the sentence is on p. 1, not its opening) | A p. 1 (re-read 2026-11-30: "I believe I have, working with Claude, discovered a proof of the Riemann Hypothesis."); QU: "uploaded a plaintive four-page paper to his personal website"; RU for the date |
| 1.7 | His note's timeline runs about six weeks, from its first entry to the generalized hypothesis (acc-8) | A pp. 3–4: the dated list "Claude provided after a thorough search" runs from 10/6/26 to "11/16/26: GRH"; 41 days |
| 2.3 | He writes that Claude far outpaced him near the finish line | A p. 1: "this time Claude far outpaced me near the finish line" |
| 1.10 | Instead of a paper, he posted the proof as code for a proof checker called Lean: about seventeen million lines | A pp. 1–2 ("I decided to only present Lean"); 1.3 (the Lean archive in 14 parts); H2 |
| H2 | 17,374,215 lines in 175,187 files (on screen) | RU: "175,187 files, about 17 million lines"; SE: 17,374,215 |

### 06-lean

| # | Claim | Source |
|---|---|---|
| X20c | "Think of Lean as a compiler for proofs" | **[gloss]**: the builder's analogy for a kernel that checks each step; cited from 4.2 (the checked axioms). LB and RV call Lean a proof assistant / kernel; no source says "compiler" |
| 4.2 | Lean checks every step down to three basic axioms and lists any extra assumption; this proof needed none | RV: "The five theorems depend only on Lean's three standard axioms" (`propext`, `Classical.choice`, `Quot.sound`); "sorryAx ... is not among the 1,478,198 declarations". "Down to" is [gloss] for a kernel check |
| 1.5 | The statement is RH exactly as Mathlib writes it | LB: "both confirming that the theorem proved in Alpöge's library is exactly Mathlib's statement of the Riemann Hypothesis"; the excerpt shown is *Shown on screen* |
| 4.1 | Andrew Sutherland at MIT got it through first, before noon that day | QU: "Andrew Sutherland at the Massachusetts Institute of Technology was the first; he finished shortly before noon."; SU1 |
| 4.3 | Two independent checkers accepted it (nanoda, con-leche) | SU1: "two independently written kernels (nanoda, con-leche) accept the full export" |
| 5.1 | Within days, Luke Sernau at Anthropic and collaborators cut it to about 300,000 lines (acc-9); on screen "Anthropic · 25 Nov" | RO p. 6: "Five days later L. Sernau and collaborators released a much shorter formal proof"; SE (2026-11-25), README (fetched 2026-12-01): "This repository is a shorter version, produced in collaboration with my colleagues at Anthropic, and Claude."; RU: "300,000 lines (readable edition)" |
| R0 | Michael Rubinstein at Waterloo wrote a 49-page outline of how it works; it is the guide from here | RO title page: v1.5.7, 29 Nov 2026, 49 pages; RU is hosted at uwaterloo.ca. On screen: "written with AI models, reshaped by Rubinstein; not refereed" (RO p. 6) |

### 07-model (the five steps, the curve)

| # | Claim | Source |
|---|---|---|
| X20d | The roadmap: five steps (smaller world, the trick, whole numbers, the squeeze, the chain) | **[gloss]**: the builder's outline of RO's Steps 1–10 and the Stepanov analogy (A p. 1; ZG p. 19) |
| X10a | The equation y² = x³ − x + 1; over the reals its solutions trace a smooth curve with infinitely many points, so there is nothing to count | WP *Elliptic curve*: the Weierstrass form y² = x³ + ax + b with a = −1, b = 1; non-singular iff the discriminant Δ = −16(4a³ + 27b²) ≠ 0; [ran] Δ = −16(−4 + 27) = −16 · 23 = −368, nonzero, so it is an elliptic curve (WP gives −368 as the discriminant of one of its own pictured curves). The example is the builder's choice: [gloss] |

### 07a-clock, 07b-grid, 07c-count

| # | Claim | Source |
|---|---|---|
| X9 | (07a) Arithmetic modulo 7 (a clock of seven hours): 5 + 4 = 9 wraps to 2; 3 × 5 = 15 wraps to 1; when the size is prime you can divide, so it is a finite field | [ran] 9 mod 7 = 2; 15 mod 7 = 1; WP *Finite field*: "The simplest examples of finite fields are the fields of prime order: for each prime number p, the prime field of order p may be constructed as the integers modulo p, ℤ/pℤ."; "The multiplicative inverse of an element may be computed by using the extended Euclidean algorithm" |
| X10b | (07b) The 7 × 7 grid: 49 candidate points; x = 3, y = 2: left side 2² = 4, right side 27 − 3 + 1 = 25, and 25 mod 7 = 4; 11 of the 49 satisfy y² = x³ − x + 1 | [ran] `art/cut3-data.py` (the builder's script, being added; cited, not read by this pass) and recomputed independently 2026-11-30 by brute force: N_aff(7) = 11; the x-values and their right sides mod 7: 0→1, 1→1, 2→0, 3→4, 4→5, 5→2, 6→1 |
| X11 | (07c) For each x the right side is a number on the clock; about half the nonzero numbers are squares, and each nonzero square gives two values of y, so about q solutions | WP *Quadratic residue*: "Modulo an odd prime number p there are (p + 1)/2 residues (including 0) and (p − 1)/2 nonresidues"; "modulo an odd prime there is an equal number of residues and nonresidues" (nonzero classes); [ran] 7: 3 nonzero squares of 6; 101: 50 of 100. (A zero right side gives one y, not two; the script's "about half" covers it) |
| X10c | (07c) With seven, eleven solutions; with a clock of 101, 99. The counts wobble around q, prime after prime | [ran] `art/cut3-data.py` and independent recomputation: N_aff(7) = 11 (q + 4), N_aff(101) = 99 (q − 2); every prime q from 5 to 400 satisfies \|N_aff − q\| ≤ 2√q (worst ratio 0.94 of the bound) |
| X10d | (07c) The curve's bad prime is 23: discriminant −16 · 23 = −368 | [ran] Δ = −16(4(−1)³ + 27 · 1²) = −368 = −16 · 23; WP *Elliptic curve* (Δ definition). At 23 the curve is singular, so Hasse's bound need not hold there (the count happens to be 22 = q − 1, inside it). The script's counts (7 and 101) avoid 23 |
| X12 | (07c) The wobble never exceeds 2√q (Hasse, 1930s); Weil extended it to every curve in the 1940s; Deligne 1974: smooth projective varieties of any dimension | WP *Hasse's theorem on elliptic curves*: "if N is the number of points on the elliptic curve E over a finite field with q elements, then \|N − (q+1)\| ≤ 2√q"; "It was proven by Helmut Hasse in 1933, with the proof published in a series of papers in 1936"; "The Hasse–Weil bound ... \|#C(𝔽_q) − (q+1)\| ≤ 2g√q"; "proposed by André Weil in 1949 and proved by André Weil in the case of curves"; WP *Riemann hypothesis*: "the Riemann hypothesis for curves over finite fields, which was proved by André Weil around 1940"; M4 (Deligne 1974). **Notes:** (1) the script counts affine solutions, N_aff = N − 1 (N counts the point at infinity), and N − (q+1) = N_aff − q, so \|N_aff − q\| ≤ 2√q is the same inequality; (2) 2√q is the genus-1 case; for a curve of genus g the bound is 2g√q, so "Weil extended it to every curve" means that wider form, not the same constant |
| M2, M3 | (07c) In this smaller world the Riemann hypothesis is a theorem; the wobble is √q-sized, the same square root the primes are supposed to have | WP *Riemann hypothesis*; WP *Hasse's theorem on elliptic curves*: "the analogue of the Riemann hypothesis for the function field associated with the elliptic curve"; WP *Weil conjectures*: parts "consciously modelled on the Riemann zeta function". M3 is [gloss] |
| M4 | (07c) In 1974 Pierre Deligne proved it for smooth projective varieties of any dimension (acc-5) | WP *Weil conjectures*: the conjectures concern "a non-singular n-dimensional projective algebraic variety over the field F_q"; "the analogue of the Riemann hypothesis by Pierre Deligne (1974)" |

### 07d-roots, 07e-fermat, 07f-stepanov, 07g-balance

| # | Claim | Source |
|---|---|---|
| T1 | (07d) In 1969 Sergei Stepanov found an elementary way to get the square root | Stepanov, Izv. Akad. Nauk SSSR 33 (1969) 1171–1181 (cited in ZG's references; not read); TS §4. The first name: WP *Riemann hypothesis* links "Sergei Stepanov" (acc-11) |
| X14 | (07d) A nonzero polynomial of degree n has at most n roots counted with multiplicity; a root of order m is one where the value and the first m − 1 derivatives vanish, and it uses up m of the degree; so if every root has order m, there are at most degree/m of them | WP *Polynomial*: "The number of roots of a nonzero polynomial P, counted with their respective multiplicities, cannot exceed the degree of P"; WP *Multiplicity (mathematics)*: for a holomorphic f, "let n be the least positive integer such that the nth derivative of f evaluated at z₀ differs from zero ... f is said to have a root of multiplicity (or 'order') n" (so the value and first n − 1 derivatives vanish); ZG p. 32: "If P has distinct roots α1, ..., αs, each of multiplicity at least m ≥ 1, then ... Comparing degrees gives ms ≤ D." **Caveat:** over a finite field, ordinary derivatives misbehave once m reaches the characteristic (WP *Multiplicity*: "unless the characteristic of the underlying field is a divisor of k"); the proof uses Hasse derivatives (TS §4). The script's examples run over the reals, as intended |
| T2 | (07d, 07e) The tool is a polynomial vanishing to order m at every solution, like a double or triple root | TS §4, steps 2–3: P vanishes to order m along the diagonal, so P(x, y, x^q, y^q) vanishes to order m at every 𝔽_q-point |
| X13 | (07e) Fermat's little theorem, stated by Fermat in 1640: on a clock of prime size q, a^q ≡ a; 2⁷ = 128 = 18 · 7 + 2; 3⁷ = 2187 = 312 · 7 + 3; so x^q − x is zero at every number on the clock | WP *Fermat's little theorem*: "if p is a prime number, then for any integer a, the number a^p − a is an integer multiple of p"; "The theorem is named after Pierre de Fermat, who stated it in 1640"; "first stated the theorem in a letter dated October 18, 1640, to his friend and confidant Frénicle de Bessy"; [ran] 2⁷ = 128 = 126 + 2 = 18 · 7 + 2; 3⁷ = 2187 = 2184 + 3 = 312 · 7 + 3. The step from "x^q − x vanishes on the clock" to Stepanov's polynomial is T2 and TS §4 |
| T3a | (07f) Stepanov's polynomial, with the clock arithmetic plugged in, has degree a bit more than m·q; each solution uses m roots, so there are at most about q solutions plus an overshoot that shrinks like q/m | **[gloss]**, arithmetic from TS Prop. 4.5 (p. 24): P(x, y, x^q, y^q) has weighted degree at most dq + q, so the count is at most (dq + q)/m + 3; with d = m + K that is q + q(K + 1)/m + 3 (acc-r2-1: no worked q or m) |
| T4 | (07f) Forcing every root that deep takes conditions that grow like m², and the polynomial needs enough coefficients to meet them (more unknowns than equations); that extra room adds about m | TS Lemma 4.7, p. 22: P exists when (q − 10m)(d − 10) > m(q + 10d + 20m). **[gloss]**: so K must be about 10 + 40m²/q, and the overshoot q(K + 1)/m picks up a term of about 40m (math brief §3, step 5). On screen (07f) the 16 coral cells for m = 4 and "+1 solution" per block of m are an illustration of the two counts, not numbers from the proof |
| T5 | (07d, 07f) Fact one needs a nonzero polynomial (screen: "nonzero, degree 3: at most 3 roots"); the video skips why P stays nonzero once x^q and y^q are plugged in (screen: "skipped: why P is still nonzero once x^q, y^q go in (Tao, §4)") | TS §4: P is built to vanish to order m along the diagonal and also not to vanish identically after the substitution [as read by the accuracy critic, round 2 (acc-c3r2-5); the builder did not re-read TS for this row] |
| T6 | (07e) Stepanov only looks at P along the curve; the points of the curve with coordinates on the clock are exactly the 11 solutions. Screen: the 7 by 7 grid with the 38 other points greyed, "not on the curve, not looked at", and P = 0 marked at each of the eleven (schematic) | TS §4 (P is evaluated on the curve C, so only its F_q-points count) [as read by the outsider and accuracy critics, round 2; the 11 points: Computed, `art/cut3.py`] |
| T5 | (07g) The error looks like q/m + m; m up to √q balances it and gives the square root; the minimum is at m = √q | TS p. 24: "One can optimise this bound by setting m := C^(−1) sqrt(q)". The form q/m + m is **[gloss]** (T3a, T4). Calculus: d/dm (q/m + m) = 1 − q/m² = 0 at m = √q ([ran] standard) |
| T5b | (07g) "Plug in a hundred for q": m = 1 gives 101; m = 5 gives 25; m = 10 gives 20 (the two parts equal); m = 20 gives 25 | [ran] 100/m + m at m = 1, 5, 10, 20 = 101, 25, 20, 25 (`art/cut2.json` `balance_q_over_m_plus_m`, recomputed). 100 is not prime, so the script's "for q" is a shape-only illustration (acc-r2-2), labelled so on screen |

### 07h-dictionary, 07i-landau, 07j-gaussian, 07k-inert

| # | Claim | Source |
|---|---|---|
| X20e | (07h) "The dictionary": a polynomial is built from its roots, a whole number from its primes; a double root is a prime squared; a polynomial's degree matches a whole number's size | **[gloss]**: the builder's wording of the function-field / number-field analogy. Pointers: WP *Weil conjectures* ("consciously modelled on the Riemann zeta function"); WP *Hasse's theorem on elliptic curves* ("the analogue of the Riemann hypothesis for the function field"); WP *Riemann hypothesis* (the Stepanov argument imitated over the integers); A p. 1 and ZG p. 19 (chain of lifts as the analogue of multiplicity). No source read this pass states the four-line table itself; WP *Function field analogy* returned a glossary page, not an explanation |
| T3' | (07h) Translating fact one: a whole number cannot be divisible by more primes than its size allows; if 11, 13, 17 and 19 all divide a number, it is at least their product | [ran] 11 · 13 · 17 · 19 = 46,189; elementary (a number divisible by pairwise coprime numbers is divisible by their product, so it is at least that large if positive) |
| I1, I2 | (07h) No derivative on whole numbers, so no obvious way to make a prime divide to order m; "something like differentiating whole numbers" (the meme carries it: "not sure if a root of order m / or differentiating whole numbers") | [gloss]; A p. 1: "multiplicity is hard to find over the integers, corresponding to something like differentiating whole numbers" |
| I3 | (07i) Landau, 1905: only a one-sided cap is needed; a zero off the line would push the error up and down, so capping the upward swings is enough | RO Step 1: "One-sided bound (Landau, 1905). The error in counting primes only needs to be bounded from above, because a zero off the critical line would force it to be large in both directions." The wave and cap on screen are an illustration |
| I4 | (07ma, 07mb) The proof counts only the primes that stay prime in a well-chosen number system | RO §2: a sum over "the primes that stay prime in a well-chosen imaginary quadratic field" |
| I4a | (07mb) Change the grid, and a different set of primes stays prime: about half of them, picked out by a similar rule. On screen the second row is schematic and names no primes | WP *Quadratic field*, "Prime factorization into ideals": "For example, if p is an odd prime not dividing D, then p splits if and only if D is congruent to a square modulo p."; "The first two cases are, in a certain sense, equally likely to occur as p runs through the primes"; WP *Chebotarev density theorem*, on Q(i): "the frequency of a prime splitting completely approaches 50%, and likewise for the primes that remain primes in ℤ[i]". "A similar rule" is [gloss] for the square-residue test |
| X15 | (07j) The Gaussian integers (both parts whole): 5 = (2 + i)(2 − i) = 4 + 1; 13 = (3 + 2i)(3 − 2i) = 9 + 4; an odd prime splits exactly when it is a sum of two squares, i.e. 1 mod 4; 3, 7, 11 are not and stay prime (inert), the primes 3 mod 4 | WP *Fermat's theorem on sums of two squares*: "an odd prime p can be expressed as p = x² + y², with x and y integers, if and only if p ≡ 1 (mod 4)"; WP *Gaussian integer*: "If p is congruent to 3 modulo 4, then it is a Gaussian prime; in the language of algebraic number theory, p is said to be inert in the Gaussian integers. If p is congruent to 1 modulo 4, then it is the product of a Gaussian prime by its conjugate ... For example, 5 = (2 + i)(2 − i) and 13 = (3 + 2i)(3 − 2i)."; ZG p. 8; [ran] (2 + i)(2 − i) = 5; (3 + 2i)(3 − 2i) = 13 |
| I6 | (07k) The proof uses a cousin built from √−d, for a prime d it chooses | RO §2: K = ℚ(√−d), d a prime ≡ 9239 mod Q, Q = 18480 |
| I7 | (07k) Inert primes are where it can force divisibility | RO §6: "the forced divisibility by inert primes of derivatives of functions with complex multiplication" |
| I8 | (07k) Counting only inert primes loses nothing that matters: a zero of zeta off the line still shows up in the inert-prime sum and makes it swing. The one catch: each choice of d brings its own L-functions, whose zeros show up there too; the target is now an upper bound on a sum over inert primes | RO §2–3, pp. 7–9: the sum S_d weighs n by Λ(n)(1 − χ_d(n)), and "zeros of ζ and of the twists L(s, ψχ_d) enter with opposite signs"; RO p. 9: "So one might fear that bounding R needs the Riemann hypothesis for the twists" |

### 07l-squeeze, 07m-rounding

| # | Claim | Source |
|---|---|---|
| K1 | (07l) Chebyshev's principle, 1850: a number divisible by many primes can't be small | RO Step 5: "A positive integer that is divisible by many primes but is not too large bounds a sum over those primes from above."; RO p. 42: "Chebyshev's principle (Step 5) is from 1850." |
| K2 | (07l) Erdős's version: 20 choose 10 = 184,756; each prime between 10 and 20 divides 20!/(10!)², since nothing on the bottom can cancel it; 11 × 13 × 17 × 19 = 46,189 | RO §5: "Chebyshev's argument, in Erdős's version, rests on a simple observation about the binomial coefficient C(2n,n): every prime n < p ≤ 2n divides it, and it is at most 4^n". n = 10 is the builder's example: [ran] 184,756 = 2² · 11 · 13 · 17 · 19 = 4 × 46,189 |
| X16 | (07l) C(20,10) is one of the terms of the expansion of (1 + 1)²⁰, so it is less than 2²⁰ = 1,048,576, "about a million" | WP *Binomial theorem*: "after combining like terms, there are n + 1 terms, and their coefficients sum to 2^n"; [ran] C(20,10) = 184,756 < 2²⁰ = 1,048,576 (and C(20,10) = 184,756 is only one of the 21 coefficients, so the bound is far from tight; true, and enough) |
| K3 | (07l) The squeeze: divisibility pushes the number up (at least the product of the primes), its size holds it down, and the primes between n and 2n are capped from above | [ran]: seven primes above 10 multiply to more than 10^7 > 1,048,576; RO §5 "bounds a weighted sum over primes from above"; math brief §4 step 5. The word "squeeze" is ours (Terms) |
| K4 | (07m) How many times a prime divides a factorial is rounded down, once for every power of every prime; each rounding loses a sliver; the slivers add up to "as much as the whole prime count"; the plot's title "the prime count (each prime weighted by its log)" is ψ(x), the count the factorial bookkeeping measures | RO p. 13: the floors "cost up to 1 per prime power, as much as the main term" |
| X17 | (07m) Legendre's formula: the exponent of 3 in 100! is ⌊100/3⌋ + ⌊100/9⌋ + ⌊100/27⌋ + ⌊100/81⌋ = 33 + 11 + 3 + 1 = 48; without rounding the sum is 100/3 + 100/9 + … = 100/2 = 50, so rounding lost two | WP *Legendre's formula*: "Legendre's formula gives an expression for the exponent of the largest power of a prime p that divides the factorial n!"; "ν_p(n!) = ∑ ⌊n/p^i⌋"; [ran] 33 + 11 + 3 + 1 = 48; 100 · (1/3)/(1 − 1/3) = 50 (`art/cut2.json` `legendre_100_3`) |
| K6 | (07m) Chebyshev's method traps the weighted prime count between two constant multiples of x, and no closer | ZG p. 8: "All information about ψ(n) − n is hidden in the fractional parts ... This is why Chebyshev's method yields c1 n ≤ ψ(n) ≤ c2 n and no more." |

### 07n-lemniscate, 07o-seventeen

| # | Claim | Source |
|---|---|---|
| L1 | (07n) The fix: functions with an extra symmetry, complex multiplication | RO abstract: "the forced divisibility by inert primes of derivatives of functions with complex multiplication"; ZG p. 8: "The curve y² = 1 − x⁴ has an extra symmetry x ↦ ix. One says it has complex multiplication by Z[i]." |
| X18 | (07n) The lemniscate sine is to arc length on the lemniscate (the figure-eight) what sine is to arc length on the circle; multiplying the input by i multiplies the output by i, sl(iz) = i·sl(z), complex multiplication, tying it to the Gaussian integers | WP *Lemniscate elliptic functions*: "the lemniscate elliptic functions are elliptic functions related to the arc length of the lemniscate of Bernoulli"; "While the trigonometric sine relates the arc length to the chord length in a unit-diameter circle ..., the lemniscate sine relates the arc length to the chord length of a lemniscate (x²+y²)² = x² − y²"; "sl(iz) = i sl z ... The last formula is a special case of complex multiplication ... the function sl has complex multiplication by ℤ[i]." (The inverse-of-an-integral form is on the same page.) The "ordinary sine flips sign when the input does" contrast is [gloss] (true: sin(−z) = −sin z; sin(iz) = i sinh z is not i sin z) |
| L2 | (07n) Rubinstein's illustration is the lemniscate sine; its derivatives at zero are 1, −12, 3024, −4,390,848 | RO p. 15 ("an illustration only"), p. 16: "1, −12, 3024, −4390848, ..."; [ran] from sl″ = −2 sl³, `art/cut2.json`. (These are the orders 1, 5, 9, 13; the script says "the numbers its Taylor series is built from", true up to the factorials) |
| L3 | (07o) The seventeenth derivative is an eleven-digit number, 21,224,560,896 = 2⁸ · 3⁶ · 7² · 11 · 211 | ZG p. 8; [ran] |
| L4 | (07o) A theorem guarantees each prime p = 4k + 3 divides it at least ⌊17p/(p² − 1)⌋ times: 3 six times, 7 twice, 11 once; factoring shows exactly that | RO p. 16: for every prime p ≡ 3 mod 4, p^⌊ap/(p²−1)⌋ divides A_a; [ran] predictions 6, 2, 1 and actual exponents 6, 2, 1 |
| L5 | (07o) 5 and 13, which split in the Gaussian integers, don't divide it at all | [ran] exponents 0; ZG p. 8 on splitting; X15. The prediction is a minimum, and a split prime can divide another A (157 divides A₁₀₁: RO p. 17) |
| L6 | (07o) The rounding happens once per prime, not once per prime power | RO p. 16: "The exponent is rounded once per prime, not once per prime power as in Legendre's formula, and ap/(p²−1) = a(1/p + 1/p³ + 1/p⁵ + ···) contains exactly the odd powers of p" |

### 07p-box, 07q-volume

| # | Claim | Source |
|---|---|---|
| G1 | (07p) One number still isn't enough: nobody knows a single number with enough forced divisibility (on screen, the quote) | RO p. 13: "No single integer that we know does the job." |
| X19 | (07p) Two vectors a = (6, 3), b = (2, 4) span a parallelogram of area det = 6·4 − 3·2 = 18; Hadamard's ceiling: the area is at most the product of the lengths, √45 · √20 = 30; the floor: a nonzero whole number is at least 1; a = 3·(2, 1), so 3 divides the area; dividing a by 3 gives det 6 and a ceiling √5 · √20 = 10, while the floor has not moved | WP *Hadamard's inequality*: "|det(N)| ≤ ∏ ‖v_i‖"; "it bounds the volume in Euclidean space of n dimensions marked out by n vectors v_i ... in terms of the lengths of these vectors"; [ran] det((6,3),(2,4)) = 18; √45 · √20 = √900 = 30; det((2,1),(2,4)) = 6 and √5 · √20 = 10; 18 = 3 · 6 |
| G2 | (07q) In the shortened proof the squeeze runs on a volume: many vectors built from these functions, the squared volume of their box, a Gram determinant | RO p. 22: H = det(⟨vᵢ, vⱼ⟩) "is the squared volume of the box they span"; RO p. 5: the Gram determinant's product formula "replaces the earlier comparison of lattice slopes" (the original proof's object) |
| G3 | (07p, 07q) The box gets a ceiling and a floor. The guaranteed divisibility is divided out, so the vectors come out shorter; the ceiling drops with them. The floor is the higher-dimensional "a nonzero whole number is at least one" and does not move | RO §8 (Hadamard, H ≤ ∏‖vᵢ‖²; the product formula, "the higher-dimensional version of 'a nonzero integer is at least 1'"); RO §9 p. 33: each lifted vector has squared length at most e^(h − m·rem + E), so log H ≤ n(h − m·rem + E); RO §12: "the lifts are shorter than h by m·rem" |
| G4 | (07q) Both are measured against the same enormous quantity h, which cancels without being computed | RO §9: "relative to the same enormous main term h, so h cancels without being evaluated"; p. 33 |
| G6 | (07qa) What's left: the surplus is at most a couple of error terms, and the surplus is how far the inert primes run above their smooth average | RO p. 33, (M): m·rem ≤ f·a·(log b)^5, from n·m·rem ≤ (n − D)h + (3D + n)E + 2δ with the h term dropped; RO p. 31: rem measures R(x) through a two-scale identity; RO p. 34 (Lemma 10.1): R(x) ≤ φ(Q)(log b)^6/m + negligible terms. Schematics on screen are [gloss] |
| G7 | (07qa) Stand-in numbers, labelled so on screen: h = 1,000,000,000,000, each error term 1,000,000 ("small next to h"); ceiling box ≤ 10¹² − surplus + 10⁶, floor box ≥ 10¹² − 10⁶, so surplus ≤ 2,000,000. The catch: the size wanted is about √x = 1,000 at x = a million (02b), 1/2,000 of that bound; the 1,000 bar is drawn wider than to scale and says so | [ran] arithmetic; [gloss] the numbers are illustrations, not the proof's; that one lift's bound is far too loose without the chain: RO p. 33, (M) with m = 1, and ZG p. 5 ("an error x/m, made once at the two ends of the chain": about x at m = 1) |
| G5 | (07q) The drawn box and its vectors are an illustration of a Gram box | [gloss] |

### 07r-chain, 07s-half

| # | Claim | Source |
|---|---|---|
| X23 | (07r) Each theta lift is a matrix multiplication; a chain of lifts is a product of matrices | RO p. 24: "So a theta lift is a finite block matrix, a chain of lifts is a product of such matrices, and if V is the matrix whose columns are the final vectors, the Gram determinant of Section 8 is H = det(V* BV)" |
| F1 | (07r) Before the box is formed, each vector passes a chain of m theta lifts; each lift adds the guaranteed divisibility once more; that is the integers' version of a root of order m | RO p. 33: "The lifts are applied to each vector before the determinant is formed, so there is still one Gram determinant. Each lift contributes the inert-prime divisibility once more, which is why the left side of (M) is m·rem"; ZG p. 19 |
| F1a | (07r) So m times the surplus is at most a few small terms; divide by m, and the longer the chain the smaller the error has to be: the gain, growing like m | RO p. 33 (M): m·rem ≤ f·a·(log b)^5; RO p. 34, Lemma 10.1; RO Step 10: "a gain linear in m" |
| F5 | (07r) Still one squeeze on one box; the chain is what goes into it | RO p. 33 (F1). This corrects cut 1 |
| F2a | (07s) In simplified form there are two errors: one paid once, at the two ends of the chain, about x; one paid at every lift, piling up like m². So m × surplus ≤ x + m², and dividing by m, surplus ≤ x/m + m (on screen, tagged "simplified") | ZG p. 5, item 7: "Balance. With m lifts there is an error x/m, made once at the two ends of the chain, and an error m, accumulated over the steps. They balance at m ≈ √x. This is where the exponent ½ comes from." **[gloss]**: the script multiplies ZG's x/m + m through by m to state it as m × surplus ≤ x + m²; F2 for the m² |
| F3 | (07sa) With a cost of m² instead of m the balance moves: x/m + m² balances at m = x^(1/3), and the argument stops at two thirds. On screen the two curves for x = 1,000 (illustration), each marked at its lowest point: x/m + m at m ≈ 31.6, x/m + m² at m ≈ 7.9 (its two terms are equal at 10) | ZG p. 21, §I.8: "The terms x/m and m are balanced when m ≈ √x, and both equal √x. That is where the exponent ½ comes from. If the second cost were m² instead of m after normalisation, one would have x/m + m², balanced at m = x^{1/3}, and the same analytic argument would give only that ζ(s) ≠ 0 for Re s > 2/3"; ZG p. 21: "m: errors accumulated over the m steps. The budget of each step ... itself grows in proportion to m, so the total is of order m² before normalisation; the factor m contained in B leaves m." [ran] the minima: d/dm(1000/m + m) = 0 at √1000 ≈ 31.6; d/dm(1000/m + m²) = 0 at (500)^(1/3) ≈ 7.9 |
| F2 | (07s) Each lift also brings error terms the divisibility doesn't pay for; across the chain they grow like m², inside a budget of about x | RO Step 10: "the bounds for the accumulated costs are quadratic in m; taking m ~ sqrt(x) keeps these within the error budget"; RO p. 33: costs O(f m² b …) against allowances of size f·x·b times log powers |
| F3b | (07s) In counting terms the error looks like x/m + m, the same shape as Stepanov's, balanced at m = √x: real part ½ | ZG p. 5: "With m lifts there is an error x/m, made once at the two ends of the chain, and an error m, accumulated over the steps. They balance at m ≈ sqrt(x). This is where the exponent ½ comes from."; RO p. 34 |
| F4 | (07s) Side by side with Stepanov's q/m + m | [gloss]: the pairing is the builder's; each half is sourced (T5, F3) |
| X8b | (07s) For x = a million, a chain of about a thousand lifts and an error on the scale of a thousand | [ran] m = √(10^6) = 1,000; x/m + m = 1,000 + 1,000 = 2,000, "on the scale of a thousand" |
| X22b | (07s) "An error that small leaves no room for a zero to the right of real part one half. The zeros come in mirror pairs across that line, so none can sit to the left either. That's the Riemann hypothesis." | RO Step 1 and Landau (I3) for the one-sided reduction; mirror pairs: X22 (WP *Riemann zeta function*) |
| X21 | (07sa) "If that pile-up had grown one power faster, the same calculus would stop at two thirds, not one half. Alpöge's note says that's where you'd expect to stop." On screen: "one power faster: stops at ⅔" | A p. 4, list item 14 (re-read 2026-11-30 from the PDF's text): "11/15/26: precise computation of the 'cost' of each lift, showing that one would stop at 2/3 a priori, attempt to get a main term and transfer constant to a function field or kill via twisting, need for 'division'." ZG p. 21: "If the second cost were m² instead of m after normalisation, one would have x/m + m², balanced at m = x^(1/3), and the same analytic argument would give only that ζ(s) ≠ 0 for Re s > 2/3, provided the corresponding inequality could be proved with the other errors below x^(2/3+ε)"; ZG p. 57: "A cost of m² would instead give m = x^(1/3) and exponent 2/3, if the corresponding inequality were available with the other errors under control." (The PDF text extraction dropped the superscript formatting; the "m² instead of m" reading is from the raw text of p. 21.) **Imprecision to know:** the note does not say "slightly worse cost"; it says a precise computation of the cost of each lift showed one would stop at 2/3 *a priori* (before the further work its list goes on to name), and ZG, not the note, spells out the hypothetical, a cost of m² in place of m, which is a factor of m worse, not "slightly". ZG's table (its row 14) glosses the note's item as "§I.8: x/m + m² gives 2/3, x/m + m gives 1/2". The script's line is a paraphrase of both sources; "stop at two thirds" is right, "attributed to the note" holds only for the 2/3, and "slightly" is the builder's word |
| F6 | (07s) Alpöge: the length of the chain, √x, was Claude's suggestion: "And yet, what else could it be?" | A p. 1 (re-read 2026-11-30): "for the von Mangoldt sum of length X, Claude's suggested length of chain of theta lifts, in view of each mimicking multiplicity, was √X. (And yet, what else could it be?)" |

### 07t-zeros, 07u-three, 07v-remarkable

| # | Claim | Source |
|---|---|---|
| Z1 | (07t) The inert-prime sum also feels the zeros of the L-functions that come with d; bounding it does not need the hypothesis for them | RO p. 9: "So one might fear that bounding R needs the Riemann hypothesis for the twists. It does not." |
| Z2, Z2a | (07t) The bound is built first for every choice of d; only then, given a supposed zero off the line, is d picked so its L-functions have no zeros nearby; zeros that far from the line are rare, so almost every d works | RO p. 10: "The bound (goal) is proved for every d in the class by a construction that uses no information about zeros. Only afterwards ... are the box and then d chosen"; RO Step 4: "zeros a fixed distance to its right are rare, so most primes d have none in the box". The row of candidates and the map are an illustration (Z2a: **[gloss]**) |
| Z3 | (07t) Swap in a modulus, nothing else changes: GRH for every Dirichlet L-function | RO Step 15; p. 42: "Nothing else changes" |
| Z4 | (07u) What's left is three theorems: the vectors are short, there are enough of them, the floor holds; Rubinstein calls the floor the hard part; it uses the deepest tools in the proof (acc-7) | RO §12–14 (Theorems A, B, C); RO p. 33: "Theorem C ... is the hard part"; p. 41: "The inputs of this step are the deepest in the proof" |
| Z5 | (07u) In the shortened proof, those three theorems are where the length of the code lies | RO p. 6: A, B and C are stated "without proving them; they are where the length of the Lean development lies" |
| N1 | (07v) The analytic half is classical: Landau, Chebyshev's principle from 1850; what's new is the global object and its floor: volumes built from chains of theta lifts | RO p. 42: "What is new is the global object and its lower bound: Gram determinants of algebraic modular forms on unitary groups, built from iterated theta lifts, and Theorem C." |
| N2 | (07v) Maynard, a Fields medallist, on Numberphile: he'd always believed a proof would need deep analysis and deep algebra, with insights from both sides (acc-r2-7); under his face "Fields medallist" | NP (quoted on screen); Fields Medal 2022 (OX) |
| N3 | (07v) Inside it, he says, is a remarkably simple new proof of Deligne's theorem, something mathematicians had tried hard to find | NP: "there's a actually remarkably simple proof of [Deligne]'s work"; "various mathematicians had tried quite hard to uh produce ... no one had been successful in that". Said as Maynard's |
| N4 | (07v) Alpöge's note mentions it too, but nobody has written it up yet | A p. 2: "the qN = M^k + R sign-only proof of Weil and Deligne"; no write-up found as of 2026-11-30 |
| N5 | (07v) Maynard's verdict: "no one was really close to this", though he adds that it builds on ideas from other recent breakthroughs (acc-2) | NP: "So my feeling is that no one was really close to this or thinking along the same lines. Um although you can certainly see that it feels like it's building on some of the ideas of some of the other recent breakthroughs." |

### 08a-field

| # | Claim | Source |
|---|---|---|
| F-S | Sutherland, who ran the checks: "the chance that anything is fishy here is approximately zero." | SAM: "Honestly the chance that anything is fishy here is approximately zero." |
| F-T | Terence Tao expects the digestion "will take some time." | TA: "I imagine the digestion process will take some time" |
| F-G | Granville told Nature what was released is "garbled" | NA: "Andrew Granville, a number theorist at the University of Montreal in Canada"; "“What he released is garbled,” Granville says of Alpöge's document." |
| F-C | Conrad called releasing a proof its author doesn't fully understand "frankly completely outrageous" | CA, quoting the New York Times: "Dr. Conrad also said that it was "frankly completely outrageous" of Dr. Alpöge to release a proof that he did not fully understand." The NYT page was not read; the screen says "as quoted by Frank Calegari". Stanford: reactions research |
| F-Cr, F-Ca | Credit is wide open (acc-10); Calegari: "Levent found a book containing a proof and took it off the shelf. Now that we have the book, we can all try to read it." | CA: "An AI-assisted proof is a new kind of intellectual achievement; how we assign credit will evolve organically"; NP: "we don't have a well definfined and set up structures for really disentangling these two"; CA for Calegari's quote |

### 08b-claude, 08c-limits, 08d-close

| # | Claim | Source |
|---|---|---|
| D1 | Alpöge works at Anthropic; the narrator is Claude, made by Anthropic; the card reads "Fable 5.2, made by Anthropic" | H1; `video.json` `builtBy` (Fable 5.2) |
| D2 | The checks can be rerun by anyone; some were run with Claude Code | RV, SU1 ("checks run with Claude Code"); LB's checks ran "on an inert export of the proof" |
| D3 | The proof covers Dirichlet L-functions, not the bigger family for every number field | RO theorem p. 41: "Let χ be a Dirichlet character modulo q_χ ≥ 1. Then L(s,χ) has no zeros in Re s > ½"; RV: "It is not GRH for Dedekind zeta functions or for automorphic L-functions in general." |
| D4 | Christopher Hooley's proof of Artin's conjecture on primitive roots still needs that bigger case | MO p. 10: "Hooley proved in 1967 that if the Riemann Hypothesis holds for the number fields Q(ζ_k, g^(1/k)) with k squarefree, then ..."; WP *Artin's conjecture on primitive roots*: "certain cases of the extended Riemann hypothesis" |
| D5 | Alpöge expects that case too, with more time | A p. 1: "and I expect, with more time, the Extended Riemann Hypothesis too" |
| D6 | Clay's prize waits at least two years after publication; on screen "at least 2 years after publication, then general acceptance"; Clay lists the problem as active | CL rules (https://www.claymath.org/millennium-problems/rules/, re-read 2026-12-01): "Before CMI will consider a proposed solution, all three of the following conditions must be satisfied" … "(ii) at least two years must have passed since publication" … "(iii) the proposed solution must have received general acceptance in the global mathematics community"; the problem page shows "Active" (read 2026-11-30) |
| D7 | The close: the primes wobble by about √x, like coin flips; every zero is a wave and a zero off the line grows too fast; Stepanov's trick (force vanishing, balance gain against cost); a squeeze on a box; the chain plays multiplicity; the balance lands on ½ | A13, X2, X7; T2–T5; F1–F3 |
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
| `curve_y2_x3_plus_1` | cut 2's curve, **retired in cut 3**: no row cites it any more |

`art/cut3-data.py` (cut 3, standard library): `python3 -I art/cut3-data.py`, run 2026-12-01 from the video folder, exit 0. Every
number below was also **recomputed independently on 2026-11-30** by a brute-force script in this pass's scratch folder (standard library, plus mpmath
for the zeros), so a mismatch with `cut3-data.py` would be the builder's to chase:

| Quantity | Value |
|---|---|
| Solutions of y² = x³ − x + 1 mod q, affine count N_aff | q = 5: 7; 7: **11**; 11: 9; 13: 18; 23: 22; 101: **99**. N = N_aff + 1 counts the point at infinity, and N − (q + 1) = N_aff − q |
| Hasse bound \|N_aff − q\| ≤ 2√q | holds for every prime q from 5 to 400 (worst case 0.94 of the bound; q = 7: 4 against 5.29; q = 101: −2 against 20.1) |
| Discriminant of y² = x³ − x + 1 | −16(4(−1)³ + 27 · 1²) = −368 = −16 · 23; the bad prime is 23 |
| Right side x³ − x + 1 mod 7, for x = 0 to 6 | 1, 1, 0, 4, 5, 2, 1; x = 3: 4 = 2² |
| Nonzero squares mod 7, mod 101 | 3 of 6; 50 of 100 |
| Coins | ½√(10^6) = 500; mean absolute miss √(2/π) · 500 = 399 |
| (10^6)^0.8 | 63,095.73, said as "over sixty thousand" |
| ζ(2); first zeros | 1.6449340668 = π²/6; heights 14.134725, 21.022040, 25.010858 |
| 1/ln n | 1/ln 1000 = 0.1448 (1 in 6.9); 1/ln 10^6 = 0.0724 (1 in 13.8) |
| Hadamard example | a = (6, 3), b = (2, 4): det 18, √45 · √20 = 30; a/3 = (2, 1): det 6, √5 · √20 = 10 |
| Fermat | 2⁷ = 128 = 18 · 7 + 2; 3⁷ = 2187 = 312 · 7 + 3 |
| Legendre | 33 + 11 + 3 + 1 = 48; 100/2 = 50 |
| C(20,10), 2²⁰ | 184,756 < 1,048,576 |
| Balance 100/m + m | m = 1, 5, 10, 20: 101, 25, 20, 25 |

The scene script draws 07's curve, 07b's grid mod 7 and 07c's wobble chart, and the 07d to 07g pictures from the same formulas at
render time; the chart's dots are the same numbers as `art/cut3-data.py`.

`art/cut3.py` (cut 3, the builder; standard library plus mpmath), run 2026-11-30 from the repo root:
`python3 -I videos/riemann-claude/art/cut3.py`, exit 0. It writes `art/cut3.json` and the cut 3 chart paths into `scenes.html`, and
asserts the checks named below. `art/fill.py` writes 03g's illustration with the second wave growing like x^0.8 (cut 3; it was x^0.75).

| Key in `cut3.json` | Value, and where it is on screen |
|---|---|
| `coins` | 02c: five simulated runs of 1,000,000 fair flips (Python `random.Random(seed)`, seeds 1 to 5) end at heads − 500,000 = +137, −122, +1009, +4, −340; the dashed envelope is ±½√n, 500 at a million; label "simulated" |
| `zeta2_partial` | 03-riemann: running totals 1, 1.25, 1.3611, 1.4236, 1.4636, 1.4914; after 400 terms 1.6424; π²/6 = 1.6449 |
| `arrows` | 03b: at s = 1.5 + 6i the arrow 1/2ˢ has length 2^−1.5 = 0.354 and angle −6 ln 2 = 2.124 rad (mod 2π); the first 60 arrows total 0.893 + 0.224i, against ζ(1.5 + 6i) = 0.905 + 0.206i (mpmath), which is why the screen says "the first 60"; s then moves through σ = 1.75 − 0.25 cos(2πu), t = 6 + 4 sin(πu) |
| `zeta_on_line` | 03c: \|ζ(½)\| = 1.4604 (asserted); \|ζ(½ + it)\| for 0 ≤ t ≤ 30, every 0.05, peaks at 2.85 at t = 27.75; at the first three zero heights (mpmath `zetazero`) it is below 10⁻¹² (asserted) |
| `one_wave` | 03d: ρ = ½ + 14.1347i, \|ρ\| = 14.144, arg ρ = 1.5354; the wave 2x^½ cos(14.13 ln x − arg ρ)/\|ρ\| equals 2 Re(x^ρ/ρ) (asserted at x = 17); amplitude 1.095 at x = 60; 7.65 oscillations from x = 2 to 60 |
| `mod7`, `counts_by_q`, `discriminant` | 07b, 07c: the eleven solutions mod 7; right side by column 1, 1, 0, 4, 5, 2, 1; squares 0, 1, 2, 4; counts for every prime 5 ≤ q ≤ 109 except 23, all within 2√q (asserted); the cubic x³ − x + 1 has discriminant −23 (the curve's is −16 · 23, as in the row above), so 23 is left out |
| `div_3_by_5_mod7` | 07a: 3 ÷ 5 = 2 on the clock of 7, because 2 × 5 = 10 → 3 |
| `fermat7` | 07e, the whole table: 0⁷ = 0; 1⁷ = 1; 2⁷ = 128 = 18·7 + 2; 3⁷ = 2,187 = 312·7 + 3; 4⁷ = 16,384 = 2,340·7 + 4; 5⁷ = 78,125 = 11,160·7 + 5; 6⁷ = 279,936 = 39,990·7 + 6 |
| `two_squares` | 07j: 5 = 1 + 4, 13 = 4 + 9, 17 = 1 + 16, 29 = 4 + 25, 37 = 1 + 36; 3, 7, 11, 19, 23, 31 are not sums of two squares |
| `inert_in_Q_sqrt_minus_7` | 07k: for d = 7 the primes up to 37 that stay inert (−7 not a square mod p) are 3, 5, 13, 17, 19, 31; on screen "illustration: d = 7 … the proof's d is far larger" (the proof's d is a prime ≡ 9239 mod 18480, RO §2) |
| `binom20` | 07l: the 21 terms C(20, k), k = 0 to 20, the middle one 184,756, summing to 2²⁰ = 1,048,576 (asserted) |
| `psi`, `psi_over_x_20_to_200` | 07m: Chebyshev's ψ(x) = 49.49, 94.05, 146.66, 206.15 at x = 50, 100, 150, 200; ψ(x)/x stays between 0.876 and 1.039 for 20 ≤ x ≤ 200, so the two illustrative lines 0.85x and 1.15x hold it there (asserted); the page draws ψ the same way |
| `box` | 07p: det 18, \|a\|·\|b\| = 30; a = (2, 1): det 6, ceiling 10 |
| `readouts` | 03g: (10⁶)^0.8 = 63,095.7, shown as 63,096; √10⁶ = 1,000. 02a: ln 1000 = 6.9, ln 10⁶ = 13.8 |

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
| 03h | `dwight` | "ten trillion zeros checked. so it's proved." / "false. infinity is bigger." | V5, V7 |
| 07h | `fry` (moving) | "not sure if a root of order m" / "or differentiating whole numbers" | I1, I2: the obstacle, in Alpöge's words |
| 07s | `interesting` | "I don't always pick a chain length" / "but when I do, it's √x" | F6; lands on the quote's last word (sync-3) |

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

- **Cut 3 retired these** (the script no longer says them): the example curve y² = x³ + 1 and its mod-31 and mod-13 pictures
  (H7a, M1, M5); "one in six, one in thirteen" (C2, replaced by the 1/ln n rows); the zeros at heights 30.4 and 32.9 (V8, C6); the
  wobble numbers 130 and 1,000 as a separate scene (02b keeps them). The old rows are in git history (commit 79a3dfe and earlier).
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
