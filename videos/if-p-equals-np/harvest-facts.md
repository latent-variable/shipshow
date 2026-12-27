# Fact check: HARVEST (checked 2026-12-25)

CONFIRMED = primary seen. REPORTED = secondary only. NOT SUPPORTED = do not say it.
Saved copies: harvest-dl/docs/ beside this file. US government text is quoted; other sources are mostly paraphrased.

## 1. NSA, 2 December 2026: CONFIRMED
- Press release "NSA Advises Immediate Transition to Post-Quantum Cryptography to Protect National Security Systems", Dec. 2, 2026: "Adversaries are already collecting encrypted information to decrypt once the capabilities become available."
- https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/ (nsa.gov refuses scripts; read from the web.archive.org copy of 2026-12-25).
- Same release, the context: "Frontier SI companies have engaged with the U.S. government to responsibly disclose recent discoveries that impact the security of some cryptographic systems currently in use."
- The sentence is in the release, NOT in the 7-page advisory PDF (https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF).
- Does not support: naming any adversary; anything decrypted; any evidence offered; anything about Bitcoin. It is an assertion without a shown case.

## 2. US-China Commission brief, 21 December 2026: CONFIRMED
- "The Threats to America's Encrypted Data: China, AI, and Quantum Computing" (staff issue brief).
- https://www.uscc.gov/sites/default/files/2026-12/The_Threats_To_America%27s_Encrypted_Data_China_AI_and_Quantum_Computing.pdf
- "Evidence suggests that China is pursuing a “Harvest Now, Decrypt Later” (HNDL) strategy that allows China to collect encrypted data today in anticipation of future breakthroughs in quantum computing or AI that could enable decryption."
- "Building on these capabilities, Beijing will likely collect encrypted U.S. data with long-term intelligence value."
- Does not support: "China holds X of our encrypted data" or "was caught storing it". The footnote for "evidence suggests" is a Forbes column, a Sunday Times story and a Cloud Security Alliance note. The second quote is a forecast ("will likely"), citing a 2021 Booz Allen report. The thefts it lists (OPM, Equifax) are not shown to be encrypted data held for later.
- It also says authentication systems are not exposed to HNDL (signatures are a different problem from stored secrets).

## 3. Europol and UC3M, "Harvest now, decrypt later", 7 October 2026: CONFIRMED
- https://www.europol.europa.eu/cms/sites/default/files/documents/Harvest-now-decrypt-later.pdf (page: https://www.europol.europa.eu/publications-events/publications/harvest-now-decrypt-later)
- On the state of play: "there is currently no clear evidence that HNDL is being systematically exploited at scale" (Conclusions).

| Captured traffic | Readable later? |
|---|---|
| TLS 1.2 with RSA key transport (no forward secrecy) | Yes. One server key, stolen or computed, opens every recorded session |
| TLS 1.2 (ECDHE/DHE) and TLS 1.3 | Stealing the server's long-term key later is NOT enough. A large quantum computer still could, one key exchange at a time |
| SSH (usual key exchanges) | Same: safe from a stolen host key, not from a quantum break of the recorded exchange |
| OpenPGP files and mail | Yes, if the recipient's private key is later obtained or computed |
| Resumed TLS session whose first handshake was never captured | No |
| TLS 1.0/1.1 | At risk now, with no quantum computer |
| Hybrid post-quantum key exchange | Designed to hold unless both halves break (OpenSSH has it by default since 9.0, 2022) |

- Does not support: "forward secrecy protects you from quantum". It protects against later key theft only. Also no case of anyone actually doing HNDL.

## 4. The 2013 leaked procedures and the law now: CONFIRMED
- Leaked: "Exhibit B", NSA minimization procedures under FISA s.702, signed by AG Holder 7-28-09, published by the Guardian 20 June 2013. Scan: https://assets.documentcloud.org/documents/716634/exhibit-b.pdf (archived copy), pp. 5-6.
- "In the context of a cryptanalytic effort, maintenance of technical data bases requires retention of all communications that are enciphered or reasonably believed to contain secret meaning, and sufficient duration may consist of any period of time during which encrypted material is subject to, or of use in, cryptanalysis."
- The declassified 31 October 2011 version has the same language: https://assets.aclu.org/live/uploads/document/foia/minimization_procedures_used_by_nsa_in_connection_with_fisa_sect_702.pdf
- Latest public 702 version found, dated July 19, 2024 (released May 2, 2025): "NSA may also retain unminimized section 702-acquired information that reasonably appears to be encrypted or to contain secret meaning for a sufficient duration to permit exploitation." ... "Once information is decrypted or deciphered, the retention period, if applicable for such information, is five years from the date of decryption or decipher." https://www.intelligence.gov/assets/documents/702-documents/declassified/2024/2024_Sep_702_Cert_Amended_NSA_Minimization_Procedures_Redacted.pdf
- Statute, 50 U.S.C. 1813(b)(3)(B) (2014): "A covered communication shall not be retained in excess of 5 years, unless" ... "(iii) the communication is enciphered or reasonably believed to have a secret meaning". https://www.law.cornell.edu/uscode/text/50/1813 . It applies to collection not otherwise authorized by court order, so not to 702 itself.
- Does not support: "the NSA keeps every encrypted message in the world". These rules govern Americans' communications caught in the collection (the exception to deleting them). "Of use in" is wider than "being worked on". Not checked: whether s.702 procedures newer than July 2024 are public, or the 2026 status of s.702 authority.

## 5. Bitcoin
**Satoshi's coins: CONFIRMED as an estimate; the attribution is NOT proven.**
- Sergio Lerner: one early miner ("Patoshi") mined about 22,000 blocks (https://bitslog.com/2019/04/16/the-return-of-the-deniers-and-the-revenge-of-patoshi/). About 1.1 million BTC; he does not claim proof it is Satoshi. A 2026 Bitquery rebuild gives roughly 0.9 to 1.17 million depending on strictness (REPORTED).
- Keys: one public key per block reward, so roughly 22,000. Early rewards are pay-to-public-key, so the key is written on the chain (spot-checked block 9 on blockstream.info: p2pk).
- Google Quantum AI and co-authors, arXiv 2603.28846v2 (April 2026): Satoshi-attributed accounts hold about 1 million BTC behind P2PK scripts. https://arxiv.org/pdf/2603.28846v2

**Total exposed supply (public key visible): it moves, so always give method and date.**
| Figure | Date | Method / source |
|---|---|---|
| about 6.9M BTC | as of the paper (spring 2026) | CONFIRMED, Google paper: P2PK, P2TR, P2MS plus reused addresses, BigQuery data. P2PK alone 1.7M+; dormant exposed about 2.3M |
| 7.27M (36.1%) | 3 Dec 2026 | REPORTED, CryptoQuant via The Block, 16 Dec |
| 6.35M (31.6%) | 13 Dec 2026 | REPORTED, same; drop mostly Binance and Upbit moving coins. CryptoQuant calls it an upper bound, not coins at risk |
- https://www.theblock.co/news/macro/2026-12-16-bitcoin-supply-exposed-to-quantum-risk-drops-cryptoquant-455839

**Which break moves them.** A way to compute a private key from a public key on secp256k1 (the curve under ECDSA/Schnorr). Shor on a large quantum computer does it (Google estimates at most 1,200 logical qubits and 90 million Toffoli gates, or 1,450 and 70 million). CONFIRMED.
**Would practical P = NP? Yes (inference from definitions).** Checking a candidate private key is fast, so finding one is an NP search problem. Clay's official statement by Cook says a practical algorithm for an NP-complete problem would have devastating consequences for cryptography (https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf). It must be practical: a polynomial algorithm with astronomical constants moves nothing. P = NP would in principle reach hashed (unexposed) addresses and symmetric keys too, which Shor does not.

**December news the film cannot ignore: REPORTED.**
- NYT, 7 Dec (read via Decrypt): Anthropic and OpenAI models found a serious classical (no quantum computer) weakness in elliptic-curve cryptography. Severity and curves not public; one source said only a weaker form. https://decrypt.co/384794/anthropic-openai-found-flaw-in-weaker-version-of-elliptic-curve-cryptography-report
- The labs' joint statement credits people: "while testing unreleased models, researchers at OpenAI and Anthropic separately found weaknesses". Do not say the models found them.
- The labs' joint statement of 5 Dec confirms unnamed "weaknesses in some of the cryptography that protects the internet" (CONFIRMED, saved in ../../pnp-primary/raw/oai.txt). It does not mention elliptic curves or Bitcoin.

## 6. Bitcoin price
**Levels: CONFIRMED** from Coinbase daily candles (UTC), https://api.exchange.coinbase.com/products/BTC-USD/candles
| Point | USD |
|---|---|
| 1 Dec open | 59,540 |
| 3 Dec close (day low 50,727) | 52,753 |
| 5 Dec low (month low) | 40,788 |
| 9 Dec close | 50,439 |
| 16 Dec close | 43,982 |
| 25 Dec close | 49,873 (down 16% on the month) |
| 1 Jan 2026 open | 87,498 (25 Dec is down 43% on the year) |
| 6 Oct 2025 high | 126,296 (down 61% from it) |

**Causes: REPORTED.** Timing is solid; no one can prove why a price moved.
- 2-3 Dec: NSA and agency warnings; analysts and CNBC tie the fall to them; more than $2B liquidated. https://www.cnbc.com/amp/2026/12/03/bitcoin-btc-crypto-quantum-security-risks.html
- The old coins (CONFIRMED, The Block): 189 untouched 50 BTC block rewards, mined 4 Dec 2009 to 24 June 2010, 9,450 BTC. The first moved at 11:27 p.m. Eastern on Wednesday 2 December, which is 3 December in UTC. Owner unknown; no theft shown.
- 3 Dec: an unverified social post (Martin Shkreli) claiming a bigger proof. 4-5 Dec: 2009 coins moved and an explorer (Arkham) labelled an address Satoshi's, then withdrew the label. https://www.theblock.co/newsletters/data-and-insights/2026-12-09-cryptos-quantum-selloff-452615
- Alongside: ETF outflows (record $6.2B in November, nearly $2B in December); Fed raised a quarter point on 9 Dec and signalled more. https://uk.finance.yahoo.com/news/bitcoin-rebound-50-000-falters-063947905.html
- Recovery: calmer quantum fears, lower oil, tech rebound, Anthropic research on wallet defences. https://uk.finance.yahoo.com/news/bitcoin-climbs-above-48-000-111344547.html
- Year: higher Fed rates and money going to AI stocks (CNBC, https://www.cnbc.com/2026/12/04/bitcoin-price-today-quantum-fears.html); also failed US crypto legislation, hacks (a $6.3B Binance hack in late October 2026), ETF withdrawals (Bloomberg via Yahoo, above). Most of the fall from the peak happened BEFORE December.
- NOT SUPPORTED: "Bitcoin crashed because its cryptography was broken", or December explaining the year.

## 7. Locks failing around the mathematics: CONFIRMED
Weak key generation:
- CVE-2023-39910 ("Milk Sad", Libbitcoin Explorer 3.0.0-3.6.0): "The use of an mt19937 Mersenne Twister PRNG restricts the internal entropy to 32 bits regardless of settings." "this was exploited in the wild in June and July 2023." https://nvd.nist.gov/vuln/detail/CVE-2023-39910
- CVE-2023-31290 (Trust Wallet browser extension): "allows theft of funds because the entropy is 32 bits, as exploited in the wild in December 2022 and March 2023." https://nvd.nist.gov/vuln/detail/CVE-2023-31290
- Does not support any dollar total (none checked).

Physical attacks:
- DOJ, 13 Sep 2024: a home-invasion crew leader got 47 years; the crew "held victims at gunpoint, assaulted them, and bound them with plastic cable ties". https://www.justice.gov/archives/opa/pr/twelve-defendants-sentenced-violent-home-invasion-robberies-steal-cryptocurrency
- DOJ Minnesota, 18 Jun 2026: two brothers pleaded guilty over a 19 Sep 2025 armed robbery; a family held at gunpoint for over 8 hours and more than $8 million transferred. https://www.justice.gov/usao-mn/pr/brothers-plead-guilty-8-million-armed-cryptocurrency-kidnapping-case (a plea; check for sentencing before saying more)
- (Both DOJ pages read from web.archive.org copies.) Do not support "crypto holders are commonly attacked".

## 8. Stored traffic read years later: Venona, CONFIRMED
- CIA, "Venona: Soviet Espionage and the American Response, 1939-1957", preface. https://www.cia.gov/resources/csi/static/Venona-Soviet-Espionage-and-the-American-Response-1939-1957.pdf
- The US Army began collecting enciphered Soviet telegrams in 1939.
- Why it worked: "The flaw in the Soviet messages resulted from the manufacturers' duplication of one-time pad pages, rather than from a malfunctioning random-number generator or extensive re-use of pages by code clerks." Duplicates on more than 35,000 pages, made in early 1942.
- "some messages and passages remained unexploitable even after 37 years of effort."
- Does not support: that waiting beats good encryption. It worked because of a manufacturing blunder plus years of analysis; a properly used one-time pad is unbreakable, even with P = NP.
- No documented case of stored modern internet encryption (TLS, SSH etc.) being decrypted years later by breaking the mathematics turned up. That is a search result, not proof of absence.

## 9. The bet itself
- **Is HNDL about quantum computers?** Mainly, and it began there. In December 2026 it widened: NSA says "once the capabilities become available" after citing AI discoveries plus quantum; the Commission says "quantum computing or AI"; Europol also counts key theft and advanced methods. CONFIRMED. None of them mentions P versus NP.
- **Has any state been shown to be doing it? NOT SUPPORTED.** States are shown to intercept and keep encrypted traffic by their own rules (item 4 is the US one, a retention permission). HNDL by China or anyone is assessed or asserted (items 1, 2); Europol says no clear evidence of systematic use at scale.

## Corrections the story needs
1. **Real old coins moved this month.** From 3 Dec, hundreds of BTC-reward-sized 2009-2010 coins moved for the first time (The Block counted 9,450 BTC by 5 Dec; https://theblock.co/news/ecosystems/2026-12-05-414-million-of-the-earliest-bitcoin-ever-mined-started-moving-for-the-first-time-this-week-450781). Owners unknown, no theft shown, not the Patoshi set. Cold open 9 and Act 1 ("you'd see old coins move") will sound like this. Say the Satoshi coins have NOT moved, and never imply these were stolen.
2. "No attack on its curve has been shown" becomes "shown publicly". A classical elliptic-curve weakness is reported (item 5); which curves is unknown. Act 4 should carry it, as reported.
3. "The oldest coins, about 1.1 million, attributed to its creator": "about 1.1 million early coins that researchers attribute to one miner, widely believed to be its creator". Not all the oldest coins are in it.
4. "About 22,000 exposed keys": fine as "about"; it is Lerner's block count.
5. "Nobody can move" / "No one can touch it": nobody without the key.
6. "Encrypted messages may be kept as long as they are being worked on": the text says "subject to, or of use in, cryptanalysis", about Americans' messages caught up in collection; today, five more years after decryption.
7. Attribute HNDL: "the NSA says adversaries are collecting"; "a commission says evidence suggests China is". Never "China has been caught".
8. Act 5, "can't take back a copy made fourteen years ago": true. Forward secrecy would not save that copy from a quantum computer or P = NP, only from later key theft.
9. Cold open 7, "could take longer than there has been a universe": for today's ordinary computers and known methods. Act 4 should not let it cover quantum.

---

# A. VENONA (deep check): CONFIRMED unless marked

Sources (US government; nsa.gov refuses scripts, so read from web.archive.org copies):
- [S] NSA, "The VENONA Story": https://www.nsa.gov/portals/75/documents/about/cryptologic-heritage/historical-figures-publications/publications/coldwar/venona_story.pdf
- [O] NSA, "VENONA: An Overview": https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/crypto-almanac-50th/VENONA_An_Overview.pdf
- [C] CIA/NSA, "Venona: Soviet Espionage and the American Response, 1939-1957" (1996, with released messages): https://www.cia.gov/resources/csi/static/Venona-Soviet-Espionage-and-the-American-Response-1939-1957.pdf

**Start.** 1 February 1943. [S]: "Miss Gene Grabeel, a young Signal Intelligence Service employee who had been a schoolteacher only weeks earlier, started the project on 1 February 1943." The order came from Col. Carter Clarke of Army Military Intelligence [C]; so "who began it" is Clarke ordered, Grabeel started. [C]: she stayed on it 36 years.
**Place.** Arlington Hall, Virginia. Former girls' school: yes, Arlington Hall Junior College for Women; the Army took possession 10 June 1942 (https://www.army.mil/article/105000/arlington_hall_from_coeds_to_codewords).
**Collected since.** 1939. [O]: "American cable companies, at the direction of the U.S. Army, had been collecting VENONA messages since 1939, but there was no serious effort against the traffic until 1 February 1943." So about 3.5 years on the shelf; [O] says the system was then believed unbreakable.
**How many.**
- Collected: "thousands" [S]; "many thousands" sent 1940-48 [O]. NOT SUPPORTED: any exact total, or "hundreds of thousands" (no NSA/CIA source found).
- Read even in part: "only about 3,000" [O]; "more than 2,900" [C].
- By year, KGB New York to Moscow: 49% of 1944, 15% of 1943, 1.8% of 1942 readable. KGB Washington to Moscow 1945: 1.5% [S].

**The pad.** Messages were turned into code-book numbers, then random digits from a one-time pad page were added.
- Known (from the traffic): duplicate key pages exist, in different pads, used by different users. [C]: in early 1942 "the KGB's cryptographic center in the Soviet Union for some unknown reason printed duplicate copies of the “key” on more than 35,000 pages of additive". Duplicates showed up from mid-1942 to June 1948, mostly 1942-44.
- Assumed: WHY. [C] says "for some unknown reason". [O] says "as a result of pressures brought by the German advance on Moscow". That is an explanation, not a documented Soviet record. Script it as "probably, under wartime pressure".
- First clue: Lt. Richard Hallock, autumn (October) 1943. Genevieve Feinstein (November 1944) and Cecil Phillips advanced finding the matches. Meredith Gardner rebuilt the code book. Do not say one person "broke Venona".
- Moscow learned of it, [C] "believe", through agents William Weisband and Kim Philby.

**Gardner, 20 December 1946.** [S]: "A week later, on 20 December 1946, he broke into another KGB message that had been sent to Moscow Center two years earlier which contained a list of names of the leading scientists working on the Manhattan Project".
- The message: New York 1699 to Moscow, 2 December 1944 ([C], Translation 74). Legible names include Hans Bethe, Niels Bohr, Enrico Fermi, John von Neumann, Bruno Rossi, George Kistiakowsky, Emilio Segre, G. I. Taylor, William Penney, Arthur Compton, Ernest Lawrence, Harold Urey, Edward Teller, Percy Bridgman.
- A list of scientists on the project, NOT a list of spies. Gap: about two years. He had read phrases from KGB traffic earlier (31 July 1946), so it was not the first break.
- [C]: Gardner recalled Weisband, a Soviet agent, watching him extract that list.

**Klaus Fuchs.** Identified as covernames CHARLES and REST in summer 1949 [S] (FBI determination, September 1949 [C]) from messages decrypted 1947-49; one quoted a paper he wrote. British interrogation followed; [C] chronology: "24 January Klaus Fuchs confesses to espionage" (1950). Venona pointed to him; the case rested on his confession, not on the decrypts in court.

**End and publication.** NSA decided in 1978; the program ended 1 October 1980 [S][O]. First public release July 1995 (49 translations) [S][C]; five more releases followed.

**Longest gap, sent to read.** At least 35 years shown in the released papers: New York 782, sent 26 May 1943, carries a reissued translation dated 5 May 1978 ([C], Translation 7). A reissue means parts were read earlier and more was recovered later, and most of that text is still unrecovered. So say "some were still being worked on 35 years after they were sent". The true maximum is NOT established. ([C] also: some passages stayed unreadable "even after 37 years of effort".) Nothing supports "read for the first time after 35 years".

---

# B. LuBian and the 127,000 BTC (deep check)

Sources:
- [M7] Milk Sad research, 20 Apr 2024: https://milksad.info/posts/research-update-7/
- [M14] 4 Aug 2025: https://milksad.info/posts/research-update-14/  ([M15] /research-update-15/, 15 Nov 2025; [M19] /research-update-19/, 15 Mar 2026)
- [MW] Milk Sad disclosure: https://milksad.info/disclosure.html
- [A] Arkham's 2 Aug 2025 findings, as reported by CoinDesk: https://www.coindesk.com/tech/2025/08/02/arkham-says-usd3-5b-lubian-bitcoin-theft-went-undetected-for-nearly-five-years (Arkham's own thread not seen)
- [F] US verified complaint in rem, 14 Oct 2025, No. 1:25-cv-05745 (E.D.N.Y.): https://www.justice.gov/usao-edny/media/1416266/dl
- [I] Indictment 1:25-cr-00312: https://www.justice.gov/usao-edny/media/1416286/dl
- [PR] DOJ release, 14 Oct 2025: https://www.justice.gov/usao-edny/pr/chairman-prince-group-indicted-operating-cambodian-forced-labor-scam-compounds-engaged (web.archive.org copy)

**The movement: CONFIRMED on the chain by researchers; "theft" is their reading.**
- 28 Dec 2020. [M14]: about 136,951 BTC sat in the weak wallets of this key range; a withdrawal run lasted about two hours and left about 193 BTC. About $3.7B moved that day, of which Milk Sad suspects about $3.44B went to the attacker (some went to a LuBian payout address). Milk Sad calls it "likely stolen".
- [A]: 127,426 BTC, $3.5B then; over 90% of LuBian's holdings on 28 Dec, a further ~$6M on the Omni layer two days later; LuBian moved its remaining 11,886 BTC to recovery wallets by 31 Dec.
- Three different numbers, do not mix: 127,426 (Arkham, stolen), 127,271 (US complaint, the coins it wants forfeited), 136,951 (Milk Sad, held in the weak range before the run).

**The weak keys: CONFIRMED (research).**
- [M15]: the 256-bit keys came "from 32-bit inputs to the Mersenne Twister pseudorandom number generator (PRNG) algorithm" (MT19937-32). 2^32 = 4,294,967,296 starting points. [M14]: one seed was also used at several offsets (several wallets per seed).
- Time to search: [MW], about the same-sized Libbitcoin flaw, "a few days of computation on the average gaming PC, at most". That is for searching the 32-bit space against known addresses, not a timing of the LuBian attack.
- NOT SUPPORTED: naming the software. [M7]: "we don't know yet which faulty wallet software was responsible". It is NOT Trust Wallet, and probably not Libbitcoin's "bx" ("Milk Sad"). Do not say Milk Sad's bug emptied LuBian.

**Messages to the thief: CONFIRMED they exist; authorship unproven.**
- OP_RETURN text, [M14]: "MSG from LB. To the whitehat who is saving our asset, you can contact us through [address left out] to discuss the return of asset and your reward." (Cut the e-mail address on screen.)
- Sent on 3 Jul 2022 and 25 Jul 2024, many copies to different addresses. So the first came about 18 months after the movement.
- [A]: over 1,500 transactions, 1.4 BTC spent. Chen's filing reportedly says "more than 1,400". REPORTED; I did not count them on chain. Arkham reads them as genuine; Milk Sad warns that anyone holding the weak keys could also send from these addresses.

**When it became public.**
- April 2024: Milk Sad published the emptied billion-dollar weak range and linked it to lubian.com [M7, M14].
- 2 Aug 2025: Arkham called it a theft and said it was first to report it [A]. Say "Arkham publicised the theft in August 2025", not "nobody knew until then".

**The US filing: CONFIRMED.**
- [F]/[PR], 14 Oct 2025: civil forfeiture of "approximately 127,271 bitcoin, currently worth approximately $15 billion", which the release calls the largest forfeiture action in Justice Department history. Already in US custody.
- ALLEGED: the coins are proceeds and instrumentalities of fraud and money laundering by Chen Zhi, founder of Prince Group (indicted; presumed innocent); 25 unhosted wallets; "Chen personally maintained records of the wallet addresses and seed phrases associated with the private keys for each" ([F] n.6).
- ALLEGED: Lubian was one of Chen's mining businesses used to launder money ([F], [I]; the court papers name it). The complaint says Lubian's addresses were only 30% funded by newly mined coins.
- NOT ESTABLISHED / NOT SAID: that there was a theft; who moved the coins in December 2020; how or when the US obtained the keys or coins. The complaint only says the coins were "subsequently transferred" and are "currently in the custody of the United States". Every address in the complaint's table is in Milk Sad's weak list [M15], which shows the keys were guessable, not who guessed them.
- REPORTED: Chen's March 2026 filing says a government forfeiture notice gave a seizure date of 23 July 2024, and Arkham shows about 120,576 BTC moving from "LuBian hacker" addresses to addresses it labels US government in July 2024. https://mdf-law.com/bitcoin-seizure/ , https://cointelegraph.com/news/china-raises-alarm-united-states-lubian-127k-bitcoin-hack

**Court, to December 2026: REPORTED (docket not readable to me).**
- 10 Mar 2026: Chen moved to dismiss the forfeiture. No ruling on it found.
- CONFIRMED (read, Case 1:25-cv-05745, document 317, filed 10 Mar 2026, page 5): his lawyers say the coins came "from legitimate business operations" and that in late December 2020 all of them were "stolen by persons unknown". Page 6: the transfer took about two hours and the coins then sat still for nearly 43 months; page 6 also says the ledger messages came from his side's wallets, asking for the coins back. These are one party's claims.
- The film therefore gives his answer aloud, next to the charge.
- Around 25 Sep 2026: Judge Kovner struck claims by nine alleged fraud victims for lack of standing. https://www.kucoin.com/news/flash/judge-blocks-9-alleged-fraud-victims-from-contesting-127-271-bitcoin-forfeiture
- Jan 2026: Cambodia sent Chen to China, not to the US. https://www.theblock.co/news/regulation/2026-01-07-alleged-crypto-scam-boss-linked-15-billion-bitcoin-deported-china-cambodia-arrest-384674
- NOT SUPPORTED: any final forfeiture judgment, or any finding about who took the coins. Check PACER on the day of release.

**China's claim: REPORTED.** November 2025, the National Computer Virus Emergency Response Center (state-backed) published an analysis of 127,272 BTC, alleging a state-level hack and that the US government later took the coins over, citing the four quiet years. An allegation; the US position is that these are criminal proceeds. Original Chinese report not read. https://cointelegraph.com/news/china-raises-alarm-united-states-lubian-127k-bitcoin-hack

**"The largest crypto theft at the time it happened": only with attribution.** Arkham says it is the largest on record, and at $3.5B it dwarfs earlier known thefts by value at the time. But nobody knew in December 2020, "theft" is not judicially established, and prosecutors frame the coins differently. Safe line: "Arkham, which publicised it, calls it the largest bitcoin theft ever recorded."

**Script warnings for A and B**
- Venona: not "one code breaker" and not "they broke the cipher". The Soviets' manufacturing mistake broke it, for some messages. Most traffic was never read.
- LuBian: the weak keys are shown; the thief is not identified; the US has not said how it got the coins; the fraud and laundering claims are allegations. Do not name anyone as the thief, and do not say or imply the US stole or hacked them.
- Both stories are failures around the mathematics. Neither shows P = NP or a broken cipher.

---

# C. P versus NP and the one-time pad
- **Poll: CONFIRMED.** Gasarch's third poll (run 2018, published SIGACT News, March 2019): 109 of 124 respondents (88%) said P is not NP, 15 (12%) said it is. https://www.cs.umd.edu/users/gasarch/BLOGPAPERS/pollpaper3.pdf . It is self-selected respondents, not "88% of all researchers". It is the newest edition I found.
- **Prize: CONFIRMED.** Clay Mathematics Institute: $1 million for each Millennium Problem, P vs NP among them. https://www.claymath.org/millennium-problems/
- **One-time pad: CONFIRMED.** Shannon, "Communication Theory of Secrecy Systems", Bell System Technical Journal 28 (1949). Perfect secrecy means the intercept leaves the probabilities of the messages unchanged, and it "requires, if the number of messages is finite, the same number of possible keys". https://pages.cs.wisc.edu/~rist/642-spring-2014/shannon-secrecy.pdf . The proof does not depend on computing power, so P = NP does not touch it. Only if the key is random, as long as the message, secret and never reused. Venona is what reuse does.

# D. What a practical P = NP method would do
These are inferences from the definition (anything quick to check becomes quick to find), not experiments. All assume an explicit, actually fast algorithm; a proof alone, or one with astronomical constants, does nothing.

| Target | Answer | Why, and the limit |
|---|---|---|
| Bitcoin private key from a public key | Yes | Checking a key is fast, so finding it is an NP search. Would also attack hashed addresses in principle |
| Forge a software update | Yes, against public-key code signing | A signature is checked quickly by design, so a valid one can be searched for, including post-quantum signatures. It does not by itself get the file onto a victim's machine |
| Read recorded web traffic | Yes, for TLS as used on the web | The recorded handshake fixes the session secret; finding it is a search. Forward secrecy and post-quantum key exchange do not help. The recording must exist and include the handshake |
| One-time pad | No | Every plaintext of that length fits some key |

Cook's Clay statement supports the general point ("devastating consequences for cryptography"); it does not list these three.

---

# E. The third cut (checked 2026-12-26)
New spoken lines only, by take number. CONFIRMED and REPORTED as above; INFERENCE follows from definitions, not from a test.

Sources:
- [GL] Gödel's letter, original and translation: https://www.cs.princeton.edu/~chazelle/courses/BIB/goedel-letter.pdf
- [AAR] Aaronson's survey: https://www.scottaaronson.com/papers/pnp.pdf
- [IMP] Impagliazzo, 1995: https://www.cs.columbia.edu/~tal/3261/Impagliazzo5worlds.pdf
- [FORT] Fortnow: https://lance.fortnow.com/papers/files/pnp-cacm.pdf
- [FA] FBI affidavit with criminal complaint, 2023: United States v. St. Felix, M.D.N.C. Not linked here: its pages name private details of the victims.
- [DS] DOJ sentencing release, 13 Sep 2024: https://www.justice.gov/archives/opa/pr/twelve-defendants-sentenced-violent-home-invasion-robberies-steal-cryptocurrency

## Puzzles (1-08b)
- **Exams into hours, boxes onto trucks. CONFIRMED for timetables (abstract only):** https://doi.org/10.1137/0205048 . Packing is REPORTED: https://en.wikipedia.org/wiki/Bin_packing_problem . Overstated if: every timetable or load is hard.
- **Sudoku, Tetris, Candy Crush.** Hard only with boards of any size. Sudoku REPORTED: https://en.wikipedia.org/wiki/Mathematics_of_Sudoku . Tetris CONFIRMED with all pieces known and a prepared board: https://arxiv.org/pdf/cs/0210020 . Candy Crush CONFIRMED for reaching a score in set swaps: https://arxiv.org/pdf/1403.1911 . Overstated if: said of the phone games or a 9 by 9 Sudoku.
- **1972, twenty-one problems. REPORTED** (paper not read): https://en.wikipedia.org/wiki/Karp%27s_21_NP-complete_problems . Overstated if: Sudoku, Tetris or Candy Crush are shown among the twenty-one.
- **"The list has been growing ever since."** The later results above illustrate it; no count was checked.

## Weak wallets (1-10b)
- **Four billion starting points, 25,000 bitcoin in April 2019. CONFIRMED (research):** 2^32 starts; 24,999 bitcoin into four guessable wallets. https://milksad.info/posts/research-update-7/ and https://milksad.info/posts/research-update-15/
- **"Every wallet on the government's list began at one of them." CONFIRMED (research).** The list is the table in the US complaint, and every address in it is on the researchers' weak list. That does not cover every wallet the company had, or every wallet the coins passed through; some went to a company address not shown to be weak.
- **"Try all four billion, and you find every one."** Means these weak wallets, knowing how each start was turned into keys. It is not the software or the method of whoever moved the coins, which are unknown.

## The code book (2-07)
- **A second lock, doubts, years. CONFIRMED:** https://www.cia.gov/resources/csi/static/Venona-Soviet-Espionage-and-the-American-Response-1939-1957.pdf . A captured code book existed, but was not identified as usable until the 1950s.
- **"Used to read clay tablets for a living." REPORTED:** Richard Hallock was an Assyriologist working on ancient tablets. https://en.wikipedia.org/wiki/Richard_Hallock and https://cdli.ox.ac.uk/wiki/hallock_richard_treadwell . NSA calls him an archaeologist; no record of him digging was found.

## Gödel's letter (3-01b, 3-01c)
- **March 1956, sorry, how fast, "quite possible". CONFIRMED** [GL]. His word is that it is within the realm of possibility. "Any yes or no question" means mathematical ones, and he excepts choosing the axioms. Overstated if: he "stated P versus NP", or believed it likely; or the scene is staged as a deathbed.
- **Von Neumann, dies the next winter, no reply found. CONFIRMED** that he died in February 1957: https://en.wikipedia.org/wiki/John_von_Neumann (secondary). Whether he replied or even considered it is not known: https://www.cs.columbia.edu/~tal/3261/sipserpnp.pdf . Never say he did not answer.

## If a fast method were known (3-02b, 3-05, 3-05b)
All assume an explicit method that is fast in practice. A proof alone does none of this.
- **Car, card, new locks, coins. INFERENCE** [AAR]. The car needs enough key presses overheard (https://en.wikipedia.org/wiki/Rolling_code , REPORTED). The card needs enough of its payment codes seen, and bank fraud checks still run (https://en.wikipedia.org/wiki/EMV , REPORTED). "Those too" covers lattice locks such as https://csrc.nist.gov/pubs/fips/203/final . Coins need a public key that has been seen. Overstated if: any of this is possible today, or "by night" is read as a measured time.
- **Routes, chips, proofs, learning. CONFIRMED as these authors' arguments** [FORT] [IMP]. Best for the problem as modelled; proofs of reasonable length only; the rule must itself run quickly. "A lot of what we mean by learning" is opinion.
- **Writing as you. CONFIRMED that one researcher argued it** [IMP]. It assumes a simple rule lies under the behaviour. "Open your bank" is INFERENCE.

## A fast method that is no use (3-07 to 3-07d)
- **How the work grows. CONFIRMED** as the definition [AAR]. "Longer than the age of the universe" says what such a method could do, not what one must do.
- **Faster multiplication. CONFIRMED:** Harvey and van der Hoeven, https://www.texmacs.org/joris/nlogn/nlogn.pdf . The threshold is where their proof starts to hold. Overstated if: the idea can never be made practical below it.
- **The program you could write tonight. CONFIRMED** (universal search) [AAR, footnote 4]. It needs answers that can be checked. With no answer it may run for ever, and the hidden factor is enormous. Overstated if: "we already have the fast algorithm".
- **Knuth. CONFIRMED** as his opinion: https://www.informit.com/articles/article.aspx?p=2213858&seqNum=17 . He expects a method exists and doubts anyone will know how fast its work grows, or get a method from the proof. His books are on programming, not on this question.

## If they are different (3-09 to 3-09d)
- **The survey. CONFIRMED:** 109 of 124 who answered said different. https://www.cs.umd.edu/users/gasarch/BLOGPAPERS/pollpaper3.pdf . Self-selected, run in 2018, and not all of them experts. "Nobody can prove it" means nobody has; recheck before release.
- **August 2010.** Posted 6 August, about a hundred pages (REPORTED: https://www.scientificamerican.com/article/million-dollar-problem-cracked/ ). The "bet" was a one-sided pledge of $200,000 added to the prize (CONFIRMED: https://scottaaronson.blog/?p=456 ). By 13 August the view was that it was fatally flawed (https://scottaaronson.blog/?p=458 ). Overstated if: "disproved in a day".
- **The locks in the way. CONFIRMED** [AAR, on natural proofs]. It holds only if a certain kind of strong lock exists, and blocks one family of proofs, not all.
- **A proof would not promise your lock. CONFIRMED** [AAR] [IMP]: it speaks of the hardest cases, and a lock needs randomly made ones to be hard. "We trust it because people have tried to break it" is a fair summary, not a proof of safety.

## The robbery (3-10 to 3-10g)
An affidavit is one officer's sworn account before trial, so 3-10 to 3-10f are told as its account. The money sat in an account held by a company: the robbers did not face bitcoin's own signature maths. The victims are private people; identify nobody and never show a page of the affidavit uncropped.

| Spoken, in brief | Status | Limit: overstated if |
|---|---|---|
| April 2023; someone inside a couple's email | Affidavit [FA]; email access also CONFIRMED at trial [DS] | The affidavit says "believed" about whose email; do not say they read everything |
| Same kind of car for three days | Affidavit only for the detail; days of surveillance at trial [DS] | It is apparent surveillance, not proof of one same car |
| Clipboard and vest the day before | Affidavit only | Told as proved in court |
| 7:30, "checking the pipes" | Affidavit only | Told as proved in court |
| Both tied at gunpoint | Affidavit; guns and ties at trial [DS] | Adding detail beyond the line |
| Taken upstairs, cut loose to type | Affidavit; forced access at trial [DS] | The cut tie is told as proved in court |
| Speakerphone; he knows the account | Affidavit only | The caller is named, or merged with the crew leader |
| A company holds the coins; log-in and phone code | Affidavit only for the steps | A bitcoin key or signature was broken |
| Three transfers, $156,853, about 45 minutes, fourth refused | Affidavit only; trial says over $150,000 [DS] | It was cash: it was that value in cryptocurrency |
| Free, and reach a neighbor | Affidavit only | Told as proved in court |
| Same morning, an account opened with one man's license | Affidavit only | It took all the money: only part. Its stated intervals disagree, so give no count of minutes |

- **3-10g, the jury, 47 years. CONFIRMED** [DS]. The verdict and sentence cover several robberies and schemes, not this morning alone. The man sentenced is the crew leader, not the voice on the phone.
- **The witness. CONFIRMED:** he pleaded guilty and got more time in 2025. https://www.justice.gov/opa/pr/florida-man-sentenced-over-six-years-witness-retaliation-assault (read from an archive copy). The assault came after the first sentence.
- **Appeal.** The convictions and 47 years were upheld on 19 October 2026: https://www.ca4.uscourts.gov/opinions/244578.U.pdf . The case may still be under appeal, so never say "final".
