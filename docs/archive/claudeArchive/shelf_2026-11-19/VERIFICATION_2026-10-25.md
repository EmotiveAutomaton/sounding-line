# Independent checks, 25 October 2026

*Four independent checkers reviewed this wave before delivery, against the repositories and the cited sources, then rechecked each document after every round of fixes until no major problem remained. Line numbers refer to the drafts as checked in each round.*


---

# Theory document

# Independent check of THEORY_RESEARCH_2026-10-25.md

Draft checked: /home/claude/THEORY_RESEARCH_2026-10-25.md (3,786 words, 338 lines). Line numbers below are the draft's.

Repositories, read only: sounding-line at 8779df833, ghost-scale-sim at 8165fb817 (searched with `git grep HEAD`), tp-review at 5f3ad0a. All three working trees were clean; nothing was edited, committed, fetched or checked out.

Web: 67 WebFetch calls, only on draft URLs, doi.org links for draft DOIs, and their redirect targets. doi.org rate limited this shared session repeatedly. Several publishers refused automated reads outright: APA PsycNET (robots rule), Wiley, Royal Society, PNAS, Science/AAAS, Taylor and Francis, UC Press (client error), ScienceDirect (robots rule), JSTOR (script challenge). Every citation on those hosts is marked "not checked" in the table at the end. Nothing below is filled in from memory as if checked; where I give a recollection it is labelled as one.

Counts: 17 major findings, 36 minor findings, 18 high-priority items that could not be verified.

## Style

Pass. No em dash (U+2014), no en dash (U+2013), no other dash characters, and none of the three banned words in any inflected form. The only non-ASCII characters are é, ê and ≥. The 97 spaced hyphens are all list markers; the two "--" strings are the horizontal rules on lines 15 and 19.

## Major findings

### M1. Part 1 leak: question 3 states a Part 2 result as its premise
- Location: Part 1, line 13: "If warning people about a source doesn't stop them absorbing from it, what does protect them? Is declining to model someone a protection, or a blind spot?"
- What's wrong: The conditional is J's finding (line 200): "Warning writers that an AI assistant was biased, before or after writing, didn't reduce the attitude shift ... Labels didn't protect." It also matches the Sounding Line result quoted in the same bullet. The second sentence gives away L's answer: line 229, "Bonding then reduces how much people model the out-group ... Parochialism follows", which is the "blind spot" horn. "Protect" also echoes line 200 ("Labels didn't protect") and line 203 ("which filters protect a habit layer").
- Evidence: draft lines 13, 200, 203, 229.
- Fix: Drop the premise and ask the open question, for example: "What, if anything, stops a person absorbing from a source they distrust? What would declining to model someone do to that?" Leave out "warning", "protect" and "blind spot".

### M2. Part 1 leak: question 2 offers Part 2's objection as one of the two answers
- Location: Part 1, line 11: "Is uptake gated by an accurate projection of someone, or by how similar they seem?"
- What's wrong: "Or by how similar they seem" is D's Refinement 2 (line 105): "People trust on perceived similarity, not an accurate projection. Accuracy is the normative target, not what people do." L (line 229) gives the same answer: "Trust runs on perceived value similarity, and uptake runs through shared reality with trusted audiences." His own position (D heading, line 93) is "an accurate projection ... plus similar ends". The question recasts it as Part 2's either/or, with "seem" carrying the answer.
- Evidence: draft lines 11, 93, 105, 106, 229.
- Fix: Ask without the contrast: "What gates whether you take something in from someone, and what would your answer predict about whom we absorb from?" If a contrast is wanted, use only terms from his walk.

### M3. B verdict overclaims what EV1 licenses and breaks the draft's own "supported" definition
- Location: B verdict, line 52: "Divergence-as-attention is supported at the word level, and the program has the first evidence."
- What's wrong: The EV1 number on line 60 is reported correctly. The repo, though, licenses only the scoped association and rules out reading it as attention: "This is a conditional association on retained words, not causal attention evidence." It also scopes the analysis to surviving content words (44,494 of 78,602 words, 41 writers), with "Survival into the final document selects the analyzed population." The draft defines "supported" as "replicated evidence for it" (line 24). EV1 is a single unreplicated in-house analysis, and line 61 says no peer-reviewed test exists.
- Evidence: sounding-line results/phase_2_4_stage_15/DRIVE/EV1_PAUSES_V1.md line 5 ("not causal attention evidence"), line 11 (slope +0.072960162, interval +0.0603 to +0.0865), line 26 (44,494 of 78,602 words), line 30 ("This result does not cover deleted words ... or the cause of a pause. Survival into the final document selects the analyzed population"); FINDINGS.md lines 405 to 409 (public claim "newly licensed only for the scoped association, not causal attention").
- Fix: Change the verdict to "The pyramid is supported. Divergence as attention is untested; the program has one scoped, unreplicated association (EV1: flagged words came after longer pauses, within session, on surviving content words), which is consistent with it but is not attention evidence." Give the EV1 limits in the bullet on line 60.

### M4. GEN1 reported without its failed controls, and called a null against the draft's own wording rule
- Location: C, line 80 ("GEN1's contrast is small. It is 10 against 12 of 24 writers identified") and line 91 ("the CoAuthor null was the environment").
- What's wrong: 10 of 24 against 12 of 24 is correct (41.67% creative, 50.00% argumentative). The draft leaves out that both genre-level fake-writer references failed their centering gates in both channels. The record concludes that the comparison "supplies no validated basis", and the repo's own latest digest keeps the qualifier. Part 3 (line 250) then requires that a null read "not detected; sensitivity untested", never "negative", until an instrument check lands. Calling GEN1 "the CoAuthor null" breaks that rule. Rhythm identified 100% of writers in both genres, at ceiling, which matters for the length argument (M6).
- Evidence: sounding-line results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.md line 5 ("Both genre-level fake-writer references fail their centering gates in both channels"), lines 11 to 12 (accuracies), lines 22 to 25 (gate table: creative and argumentative fake references "Fail"; positive genre claim licensed "No"); DIGEST_20261024.md line 7 ("failed genre-level fake-writer controls ... retain their original scopes").
- Fix: Write "GEN1 identified 10 of 24 writers from creative writing and 12 of 24 from argument (style channel; rhythm was at ceiling in both). Its genre-level fake-writer references failed, so no fiction advantage was detected and its sensitivity is untested." Replace "the CoAuthor null" on line 91 with "the CoAuthor non-detection".

### M5. C verdict "untested directly" is contradicted by GEN1 and by the draft's own ABC-NL1 citation
- Location: C verdict, line 74 ("untested directly"), and line 76 ("Nobody has compared the same writers' fiction and argument at matched length").
- What's wrong: GEN1 is that comparison. Its frozen hypothesis is "At matched exposure, an exact program identifies the same writer more accurately from creative writing than argumentative writing", and each writer has "identical session counts and total retained typed-word counts in the two genres." ABC-NL1, cited on the next line, is a fully crossed same-writer design: eight writers, each writing three fiction, three argument and three description texts, average 908 words. It found "differences in genre override differences in education level and authorship."
- Evidence: GEN1_COMPARISON_20261023.md line 3; GEN1_INPUTS_20261022.md lines 20 to 21; https://dh-abstracts.library.virginia.edu/works/21 (Baayen, Tweedie, Neijt, van Halteren and Krebbers, ALLC/ACH 2000).
- Fix: Write "Tested directly in two small designs. ABC-NL1 (eight writers, fully crossed) found genre outweighed authorship. The program's GEN1 (24 writers, typed words matched within writer) detected no fiction advantage, with failed fake-writer controls. Neither settles it." Delete line 76 or limit it to "No large study has ...".

### M6. The length explanation misdescribes GEN1's unit of analysis
- Location: C, line 82 ("Length. About 300 typed words per session, against the 2,500 to 5,000 words stable attribution needs") and line 91 (F3: "If fiction pulls ahead only at length, the CoAuthor null was the environment").
- What's wrong: GEN1 did not identify writers from single sessions. It pooled each writer's sessions within prompt halves, separately by genre. The matched input is 238,310 typed words over 990 sessions and 24 writers, about 241 typed words per session (not about 300, and including later-deleted words). That works out to about 41 sessions per writer, so about 10 sessions and roughly 2,500 typed words per writer, genre and half on average (halves need not be equal). GEN1 was therefore already at the bottom of the draft's 2,500 to 5,000 range, not at 300. The length account of the GEN1 result is much weaker than stated. F3's 3,000-word arm is barely longer than GEN1's profiles, so "fiction pulls ahead only at length" would not show that the CoAuthor result came from the environment. The 2,500 to 5,000 figure has no citation.
- Evidence: sounding-line docs/design/stage-15/drive/GEN1_COMPARISON_20261023.md line 28 ("Use the already frozen prompt halves, separately by genre in the primary mode") and line 32 ("Pool session counts ... never average session averages"); results/phase_2_4_stage_15/DRIVE/GEN1_INPUTS_20261022.md lines 15 to 16 (24 writers, 990 sessions, 238,310 typed-word occurrences) and line 25 ("Completed production includes later-deleted words"). The arithmetic is mine.
- Fix: Replace the Length item with "Length is probably not the explanation: GEN1 pooled about ten sessions per writer, genre and half, roughly 2,500 typed words per profile, near the low end of what stable attribution needs (cite the source of the threshold)." Recast F3 as a test of whether fiction pulls ahead in edited prose at 3,000 words and beyond, without inferring what caused the CoAuthor result. Promote prompt anchoring to the lead explanation.

### M7. Révész et al. 2019 misreported: the five-to-one is recall comments from twelve L2 writers, not revision counts
- Location: B pushback, line 64: "An unfiltered attention map is a typo map. Language fixes outnumber content revisions about five to one (Révész et al. 2019)."
- What's wrong: The roughly 5:1 figure is the share of stimulated-recall comments about revisions that referred to translation (language) processes, 70%, against planning processes, 14%. It is not a count of revisions. Twelve of the thirty participants gave recall, and all were advanced Chinese L1 users writing an IELTS Task 2 in English as a second language. The largest language category was lexical encoding (52%), which is word choice, not typos. The abstract supports only "Revisions focused more on language- than content-related issues." The draft lists this source as read in full.
- Evidence: https://doi.org/10.1017/S027226311900024X, resolved to the Cambridge Core full text (read through offset 100,000): "participants referred to translation mechanisms more frequently (70%) than to planning processes (14%)"; "All 30 participants were L2 users of English with Mandarin as their first language"; "lexical encoding (52%)".
- Fix: Write "In one keystroke and eye-tracking study of 30 advanced second-language writers, revisions focused more on language than content, and in recall comments language processes outnumbered planning about five to one (Révész et al. 2019). An unfiltered attention map may be mostly a wording map." Drop "typo".

### M8. A's bottom line restates the mechanism its own evidence rejects
- Location: A, line 44: "Anger fires on a blocked want, so the signature turns a natural block into evidence."
- What's wrong: Two bullets earlier the draft cites "No appraisal component was necessary or sufficient for anger (Kuppens et al. 2003)" and "Aversive feeling alone primes anger (Berkowitz 1989)" (lines 39 to 40). If goal obstruction is neither necessary nor sufficient, anger does not "fire on" a blocked want. The supportable claim is probabilistic: given a logged block, anger raises the odds that the blocked outcome was wanted. Neither source could be fetched (APA), but the contradiction is internal to the draft.
- Fix: Write "Anger often follows a blocked want, so when the block is logged, an anger signature is evidence that the blocked outcome mattered, without a designed probe. It is weak evidence without a logged trigger, because anger also follows aversive events that block nothing."

### M9. Probable wrong citation for the trust, confidence and cooperation model
- Location: D, line 98: "The trust, confidence and cooperation model splits trust (from perceived similarity of values) from confidence (from past performance) (Siegrist et al. 2000; Earle & Siegrist 2008)."
- What's wrong: Twyman et al. 2008, read in full, attributes the trust and confidence model to "Siegrist et al.'s (2003) model". Siegrist, Cvetkovich and Roth 2000 is, by my unverified recollection, the salient value similarity paper, which covers the trust half only and has no confidence construct. The Wiley page could not be fetched. "Earle & Siegrist 2008" has no entry in Sources.
- Evidence: https://www.cambridge.org/core/product/0418FF94D82819F14E32273515638700/core-reader ("These findings support Siegrist et al.'s model"; "It is not clear how this finding should be accommodated within Siegrist et al.'s (2003) model").
- Fix: Cite the 2003 Siegrist, Earle and Gutscher paper in Risk Analysis that Twyman et al. reference for the split, after confirming its DOI. Keep Siegrist et al. 2000 only for "trust follows perceived value similarity", and add a Sources entry for Earle and Siegrist or drop it.

### M10. H's two "contested" calls do not reach the draft's own bar
- Location: H verdict, line 157 ("Two of your sub-claims are contested"), line 163 (Contested 1) and line 164 (Contested 2).
- What's wrong: The draft defines "contested" as "a central part conflicts with strong evidence" (line 26). Contested 1 (the mechanisms are associative, so no deeper end is represented) mixes levels of analysis. A structure can serve a deeper end functionally, which is how "a guess at the best way to serve a deeper end" reads, without representing that end. Kruglanski's associative account does not conflict with a functional claim. Contested 2 infers anatomy from hormones. One 1996 study showing cortisol and testosterone rises after insult (line 162) is what a cortically learned structure driving subcortical and endocrine systems would also produce. It does not show the learned structure "doesn't stay cortical". Neither call rests on strong conflicting evidence.
- Fix: Recast both as open questions, for example: "Open 1: does the structure represent the deeper end, or only serve it? Associative accounts need no representation (Kruglanski et al. 2018), so say which you mean. Open 2: learned honor engages stress and dominance physiology (Cohen et al. 1996), so the learned structure drives subcortical systems; whether it lives outside cortex is not shown." Change the verdict to "supported as a mechanism; two sub-claims need sharpening".

### M11. H's end markers contradict H's own sacred-values bullet
- Location: H, line 165 ("Sacred values are your strongest form. They refuse trade-offs, draw outrage when violated, and ignore quantity") against lines 166 to 171 ("Only three markers separate an end from a means ... Size of sacrifice, refusal to price and moral language show how much something is valued, not whether it is an end").
- What's wrong: The evidence that makes sacred values the "strongest form" is refusal to trade off (refusal to price) and outrage (moral language). The next bullet rules out both as markers of an end. By the draft's own markers, the sacred-values literature does not show these values are ends, so they cannot be the strongest form of end on that evidence. "Only three markers" is also presented as settled when it is the pass's own proposal, with no citation. W12 (line 173) is built on these markers.
- Fix: Label the markers as a proposal: "The pass proposes three markers ...". Then either say the sacred-values evidence shows how strongly something is held but not, by these markers, that it is an end, or explain why refusing a cheaper substitute differs from refusing to price, and give the sacred-values result that meets marker 3.

### M12. J verdict "supported as a mechanism" covers declining to model, not filtering
- Location: J verdict, line 194: "supported as a mechanism, with one objection the panel can't ignore."
- What's wrong: The claim under test is filtering by declining to model someone. The "for" evidence (lines 197 to 198: automatic dispositional inference, effortful empathy avoided) supports only that people decline to model. Nothing cited shows that declining filters what is absorbed. The objection on line 200 is evidence against that protective function. Under the draft's definitions this is "mixed" at best. "The panel" is not defined anywhere in the document.
- Fix: Write "Mixed. People do decline to model others when it is effortful or fast inference suffices (supported). That this filters what they absorb is untested, and the warning results cut against it."

### M13. L verdict: the cited registered replication is about trust, not the in-group finding
- Location: L verdict, line 223 ("the caring chemistry story didn't replicate"), and line 228 ("Oxytocin raised ethnocentrism in one set of experiments (De Dreu et al. 2011), but oxytocin's social effects lack robust support, and a registered replication was null (Declerck et al. 2020)").
- What's wrong: Declerck et al. 2020 is "A registered replication study on oxytocin and trust". It replicated Kosfeld et al. 2005's trust-game result and found "no effect of OT on trusting behaviour in the MSC condition". It does not test ethnocentrism or in-group favouritism. Placed straight after De Dreu et al. 2011, the sentence reads as though the in-group result failed to replicate. No cited source supports that. "Lack robust support" also has no citation. Declerck has five authors (Declerck, Boone, Pauwels, Vogt, Fehr); the Sources entry lists three.
- Evidence: https://www.nature.com/articles/s41562-020-0878-x (reached from doi.org/10.1038/s41562-020-0878-x): title, Nature Human Behaviour 4(6):646-655, replication of Kosfeld et al. (2005), null on trust.
- Fix: Write "Oxytocin raised in-group favouritism in one set of experiments (De Dreu et al. 2011). The wider oxytocin and prosociality literature has replicated poorly; a registered replication of the oxytocin and trust effect was null (Declerck et al. 2020). The in-group result itself has not, to our knowledge, been replicated." Change the verdict to "the caring-chemistry story rests on weak ground", and add a citation for the broader claim or drop it.

### M14. M verdict "holds up" with no evidence
- Location: M, line 234 ("Verdict: your refinement holds up") and lines 235 to 236.
- What's wrong: The section cites nothing. Both bullets restate the refinement and its link to H. "Holds up" is not one of the four verdict words and implies support that the section does not give.
- Fix: Write "Untested. The refinement is coherent with H's revealed-price logic; no study yet measures departures that resist group sanding." Or add the evidence that supports it.

### M15. Part 3 reports rules as already written into all three repositories; none of them has these rules, and Ghost says the opposite
- Location: Part 3, line 245 ("Follow-ups and healing passes are now standing rules in all three repositories, written into each agent's operating instructions"), lines 246 to 252.
- What's wrong: At the given commits no agent instruction file contains "never idle", "two prepared items", a twice-repair healing rule, a fixed follow-up menu, or "not detected; sensitivity untested". Ghost's operating contract currently says the opposite of "Never idle" and "Healing ... up to twice": "An idle machine is a state to report, not an instruction to invent work"; "Their reservations and raw failures remain retained; do not retry them"; "it never retries or invents studies". tp-review (ToMpathy) has no AGENTS.md, CLAUDE.md or other agent instruction file. Sounding Line has no Stage 15 claim ledger yet (line 256 says it "reinstates" one). The rules may be in this delivery's packets, but the draft says they are already in place.
- Evidence: ghost-scale-sim AGENTS.md lines 10 to 11, 28, 38 and 871 (at HEAD 8165fb817); tp-review `git ls-files` shows no agent instruction file; sounding-line `git grep` over AGENTS.md, CLAUDE.md and docs/*.md finds none of the rule phrases; `git ls-files results/phase_2_4_stage_15` has no ledger file.
- Fix: Use future or conditional tense: "This delivery asks each repository to adopt these as standing rules in its operating instructions: ... Ghost's current contract says the reverse on idling and retries, so it changes there only on your approval." Do the same for the claim ledger ("will reinstate").

### M16. "T3c confirms it" reports a confirmation that does not exist
- Location: K, line 218: "T3c confirms it on Padmakumar & He's randomized arms."
- What's wrong: No T3c exists anywhere in sounding-line. Padmakumar and He's logs are a locked holdout whose outcomes stay unread until Tier 4 confirmation. "Confirms" is result language for an unrun card, which is the kind of wording the draft's own rule (line 257, "Allowed wording is fixed by status") is meant to stop.
- Evidence: `git grep T3c` in sounding-line returns nothing; docs/design/stage-15/drive/PACKET_20261017_PUBLIC.md line 135 ("This is the Tier 4 holdout ... No card reads its outcomes before Tier 4").
- Fix: Write "T3c will test it on Padmakumar & He's randomized arms, a locked holdout."

### M17. The header promises that Part 2 flags thin sourcing where it matters; it never does
- Location: line 5: "a few sources were read only in abstract or secondary form; Part 2 says where it matters."
- What's wrong: The Part 2 body flags only the Korean War figure (line 215). The source behind "The objection that matters for ToMpathy" (line 200), Williams-Ceci et al. 2026, is marked "(A, press release)" only in the Sources list. Abstract-only sources also carry G's replication claim (Klein, A), K's contradiction (Vaidis, A), L's verdict (Balliet, De Dreu, Declerck, all A) and A's case against the strong form (Kuppens, Berkowitz, Siegel, all A). Separately, the source marked as read in full that I could check most deeply (Révész) was misreported (M7).
- Fix: Add an inline marker wherever a verdict-bearing sentence rests on an abstract, secondary or press-release reading, for example "(abstract and press release only)" after the Williams-Ceci citation. Or change line 5 to say the markers appear only in Sources.

## High-priority items I could not verify (any of these is major if wrong)

1. Klein et al. 2022, "failed a 17-lab replication" (line 148). doi.org gave a client error, then rate limits twice. Unverifiable without search. My unverified recollection is that the Many Labs 4 abstract reports 21 labs and N = 2,220, so confirm the 17 before sending. The study tested one mortality-salience effect (worldview defense), not the theory's effect in general.
2. Williams-Ceci et al. 2026, N = 2,582 and "before or after writing, didn't reduce" (line 200). Client error twice. Unverifiable without search, and the draft itself read only the abstract and a press release.
3. Echterhoff, Higgins and Groll 2005, "biased memory for two weeks" (line 211) and "mediated by trust in the audience" (line 106). APA blocked by robots rule. Unverifiable without search. Recollection to check: the classic two-week delay comes from Higgins and Rholes 1978, so confirm the 2005 paper had a two-week delay.
4. Jakesch et al. 2023, "about twice as likely", "d about 0.2", "mostly unnoticed" (line 212). The arXiv abstract reports N = 1,506 and the opinion and attitude shifts but none of these three figures. The full text could not be reached by an allowed URL.
5. Wu et al. 2018, "r ≥ .95" (line 35). Wiley client error.
6. Houlihan et al. 2023, "twenty emotions" and "preferences about fairness, not just money" (line 36). Royal Society client error.
7. Siegel et al. 2018 (Psychological Bulletin), "202 studies" (line 41). APA blocked.
8. Balliet, Wu and De Dreu 2014, "d = 0.32" and love not hate (line 226). APA blocked.
9. Cameron et al. 2019, "11 studies" and "the avoidance vanished when empathy was framed as effective" (line 198). APA blocked. Recollection to check: the efficacy manipulation told participants they were good at empathizing (self-efficacy, not whether empathy works), and it reduced rather than removed avoidance.
10. De Dreu et al. 2011, ethnocentrism (line 228). PNAS client error.
11. Allport 1937 direct quotation (line 160). The DOI resolves to JSTOR stable 1416626, but the page is behind a script challenge. Confirm that the quote is from this article and not from Allport's 1937 book.
12. Tetlock 2003, organ-sale opponents softened under reframing (line 165). ScienceDirect blocked.
13. Cohen et al. 1996, cortisol and testosterone (line 162). APA blocked.
14. Kruglanski et al. 2018, repeated pairing, unique link, immediacy (line 161). APA blocked.
15. Kuppens et al. 2003 and Berkowitz 1989 (lines 39 to 40). APA blocked.
16. Gilbert and Malone 1995 DOI (line 326). The draft contains no DOI string at all, only "Psychological Bulletin 117(1):21-38 (DOI from memory, unverified)", so the note does not match the line. By APA's pattern (compare the draft's Berkowitz DOI 10.1037/0033-2909.106.1.59 for Psychological Bulletin 106(1):59), the DOI would be 10.1037/0033-2909.117.1.21. I did not resolve it, because it is not in the draft and APA DOIs are robots-blocked here. Unverifiable without search.
17. Korean War prisoners, "about 16.5% collaborated, by a secondary source" (line 215). No citation. Unverifiable.
18. "the 2,500 to 5,000 words stable attribution needs" (line 82). No citation. Unverifiable.

## Minor findings

1. Part 1 near-leak, Q1, line 9: "carries its own reward" echoes H's marker "acting on it carries affect of its own" (line 168) and Kruglanski's "affect from the activity itself" (line 161). Borderline. Consider "is wanted for itself" to avoid the "carries ... its own" phrasing.
2. Verdict vocabulary. Line 23 says verdicts use four words, but A and K use "contradicted"; E uses "real" and "not fundamental"; G uses "defensible" and "unfalsifiable"; L uses no verdict word; M uses "holds up". F (line 127) says "mixed" while also saying the convergence claim is "untested". Under the definitions that should be "untested; component evidence mixed". Either add "contradicted" to the legend or use the four words throughout.
3. E objection, line 118: "more history never makes the current estimate worse" holds in expectation, not on every realization. Add "in expectation". The objection is also closer to a stress test than a refutation, since the right change model is unknown and must be learned from history too. Say that the trade-off returns one level up.
4. D Refinement 2, line 105: whether this is "a real objection" depends on whether his trust claim is descriptive or normative; the draft's own sentence says accuracy is the normative target. Say "a real objection if the claim is descriptive". "Not an accurate projection" is also too strong: Twyman et al. found that accuracy feedback raised trust too, and revealed trust was more sensitive to accuracy than stated trust. Use "often on perceived similarity rather than an accurate projection".
5. D, line 105: Twyman et al. also found that physical similarity (matched sex and age) raised trust, F(1,143) = 5.62. That is direct support for Refinement 2, and the draft does not use it.
6. D, line 101: warmth and benevolence are not value similarity. Mayer et al.'s split of benevolence from integrity (line 103) shows the mapping is loose. Say "related axes", not "the same two axes".
7. D, line 106: saying-is-believing concerns the communicator's memory of their own audience-tuned message. Calling it "uptake" is an analogy; say so.
8. Sources list is missing entries for in-text citations: Lazarus 1991, Flower and Hayes 1981, Panero et al. 2016, Camerer et al. 2018, Earle and Siegrist 2008, Padmakumar and He 2024, the Korean War secondary source, and the attribution-length threshold source.
9. The Freyd entry (line 304) should be Johnson-Freyd and Freyd 2013, "Revenge and forgiveness or betrayal blindness?", Behavioral and Brain Sciences 36(1):23-24, a commentary on McCullough et al. It is an argument, not data; consider "Johnson-Freyd and Freyd argue ...".
10. Declerck et al. 2020 author list (line 336) omits Vogt and Fehr.
11. A, line 41: "Siegel et al. 2018" is ambiguous in the text; E cites a different Siegel 2018. Add the journal in A.
12. C, line 79: Kestemont et al. 2012 had no argument arm, but "no study had an argument arm" overgeneralizes from one paper. The paper's cross-genre result (prose against drama: 77.27% accuracy, macro F1 55.72%, against 96.36% within long prose) is direct support for "genre can swamp authorship" and could be cited there.
13. C, line 78: Goldstein-Stewart et al.'s essays answered opinion prompts and are not labelled argumentative; the corpus is 21 people. Say "opinion essays, 21 writers".
14. G, line 152: Keramati and Gutkin prove equivalence between maximizing discounted drive-reduction reward and minimizing discounted deviation from a setpoint, and only when future reward is discounted (gamma below 1). "In bounds" and "provably equals" without the condition overstate it.
15. L, line 227: Brewer lists moral superiority, perceived threat, common goals (anticipated cooperation promoting hostility), social comparison, and power politics or leaders, as conditions that can link the two. "Needs" overstates, "competition" is better "social comparison", and the counterintuitive common-goals item is missing.
16. I, line 188: Krajbich et al. argue that response-time asymmetries cannot be taken as evidence for a dual-process switch; they do not show there is no switch. Use "not evidence of a System 1 or 2 switch".
17. G, line 147: Turner et al.'s result holds under stated environmental symmetries ("sufficient", in the abstract). Add "under broad conditions".
18. G, line 145: the evolution example is not in Hubinger et al.'s abstract, and "humans don't value the base objective at all" could not be verified. It is likely stronger than the paper. Use "humans pursue proxies rather than fitness itself".
19. A, line 45: Armstrong and Mindermann show that a planner and a reward cannot be separated from behaviour without normative assumptions. They say nothing about emotion. Applying the result to a model of how emotions arise is an analogy; mark it as one.
20. I, line 183: Amodio et al. 2004 shows larger ERNs for race-biased responses and better control, but has nothing on internal motivation; that is the 2008 paper. Split the citation.
21. B, line 57: Medimorec and Risko's abstract reports pause rates in three duration bands at word, sentence and paragraph boundaries, linking word-boundary pauses to word frequency and sentence-boundary pauses to sentence length. A duration gradient is not in the abstract, and paragraphs were examined. Rephrase to what the abstract supports, or mark it as abstract only.
22. K, line 214: N = 4,898 is recruited; 3,822 entered the post-essay analyses and 2,724 the attitude-change analyses. The study also found a significant attitude difference between the counterattitudinal essay and the neutral essay. That supports "Writing it moves you a little" (line 216), so cite Vaidis there too.
23. K, line 210: the truth-effect meta-analysis concerns mostly trivia statements. Moving from it to indoctrination needs a caveat.
24. F, line 131: Maner et al. (excluded people seek new bonds) cuts against convergence on being alone, unless his walk already includes the outward push. State how it bears on the convergence claim, or move it to the "against" side.
25. F, line 138: a simulation that never produces a global collapse would not falsify a claim about people. Use "fails in its cleanest simulated form".
26. J, line 200: "the same pattern" is loose. In Williams-Ceci, warnings changed nothing measurable. In Sounding Line, labels lowered acceptance (0.37 to 0.27 in L268) without improving discrimination. Use "a related pattern: labels moved acceptance, not discrimination".
27. J, line 200: "Labels didn't protect" is a categorical negative for a non-detection; the draft's own null rule (line 250) would say "a protective effect was not detected".
28. B, line 61: "found no peer-reviewed test" comes from a search that ran out partway (line 5). Say the search was partial.
29. B, lines 63 and 65: "Planning often runs in parallel with typing" and "Editing can be an automatic interrupt" have no citations.
30. I, line 184: "the best-supported case" is a comparative claim with no comparison set. Use "a well-supported case".
31. A, line 48: a dismissed offer is not necessarily the AI failing the writer (writers dismiss offers they never needed). Note that the trigger is ambiguous.
32. G, line 148: it was one classic mortality-salience effect (worldview defense) that failed, not the theory's effect in general.
33. Identifier collisions. In Sounding Line, F1, F2 and F3 already name open Stage 15 cards (docs/design/stage-15/SOUNDING_LINE_NEXT_ROUND_SPEC_2026-10-14.md lines 274, 305, 333; TODO.md line 623), and T3 and T4 already name twin references (results/phase_2_4_stage_15/TWIN_REFERENCES/T3_README.md; CURRENT_STATUS.md line 363). The new fiction and trust cards need distinct names.
34. Part 3, line 256: the Stage 4 claim ledger's fields are estimand, strongest rival, scope, pursuit, warrant and public wording (results/phase_2_4_stage_4/CLAIM_LEDGER.json). The proposed ledger (control status, scope, source line, correction class) is a new schema, not a reinstatement. Say "a new ledger modelled on".
35. Part 3, line 265: the $10 cap is confirmed (sounding-line AGENTS.md lines 374 to 376; CURRENT_STATUS.md lines 309 to 310). The $5 forecast is not in the repository, and Gear 3 needs his explicit per-use approval (AGENTS.md line 374). Make the approval request explicit.
36. J and K, lines 197 and 326: the Gilbert and Malone citation describes the content correctly by my reading, but the source line says "DOI from memory" while giving no DOI (see unverified item 16). Fix the note either way.

## Repository claims checked (quoted)

- EV1, +0.073 log-pause per page IQR, permutation reference passing (line 60): correct. EV1_PAUSES_V1.md line 11, "Original conditional slope | +0.072960162"; line 7, "Departure units are the page interquartile range of allocated word surprisal"; line 12, "bias check passes". Scope limits omitted (M3).
- GEN1, 10 against 12 of 24 (line 80): correct. GEN1_COMPARISON_20261023.md line 11, "Style, primary | 24 | 41.67% | 50.00%". Failed controls omitted (M4).
- About 300 typed words per session (line 82): not found in the repository. The GEN1 matched cohort averages about 241 (GEN1_INPUTS_20261022.md lines 15 to 16).
- Labels move acceptance, not discrimination, in model readers (line 200): correct. FINDINGS.md line 38211 (L268: acceptance 37% to 27, 22 and 5, AUROC flat) and line 39434 (L298, second reader).
- CoAuthor logs dismissed offers (line 48): correct. FINDINGS.md lines 1293 to 1297 (S15-DRIVE-D20-1018, dismissed suggestions) and line 1858 (55,671 declined offers). Note that D20 already found dismissed-suggestion words in later typing above a matched baseline, "Exposure, causation and person-specific uptake remain unestablished". K could cite it as the program's existing evidence.
- Standing rules in all three repositories (line 245): not found; contradicted in Ghost (M15).
- T3c (line 218): not found (M16).
- Stage 15 claim ledger (line 256): not present yet; Stage 4 and 5 ledgers exist with a different schema (minor 34).
- Gear 3 $10 cap (line 265): confirmed; $5 forecast not found (minor 35).
- All "This week" card IDs (W3 to W13, E3, E4, PP1 to PP6, WD1, WD2, T4, T5, CA2, WB3, F1 to F3): plans, not results. None is defined in the repositories at these commits under the meanings given, so they presumably live in this delivery's packets. Not errors, except the collisions in minor 33.

## Citation check table

Status key. Full text: the relevant body text was read. Abstract: abstract or landing summary only. Metadata: DOI resolved to the named work, but no content was readable. Not checked: the reason is given; treat as unverifiable without search.

| # | Citation as in draft | Where used | Status | Result |
|---|---|---|---|---|
| 1 | Lazarus 1991 | A | Not checked (no Sources entry or link) | Unverifiable without search |
| 2 | Moors et al. 2013, 10.1177/1754073912468165 | A | Metadata | Resolves to Moors, Ellsworth, Scherer and Frijda, Emotion Review 5(2):119-124; text restricted |
| 3 | Wu et al. 2018, 10.1111/cogs.12548 | A | Not checked (Wiley client error) | r ≥ .95 unverified |
| 4 | Houlihan et al. 2023, 10.1098/rsta.2022.0047 | A | Not checked (Royal Society client error) | Unverified |
| 5 | Kuppens et al. 2003, 10.1037/1528-3542.3.3.254 | A | Not checked (APA robots) | Unverified |
| 6 | Berkowitz 1989, 10.1037/0033-2909.106.1.59 | A | Not checked (APA robots) | Unverified |
| 7 | Siegel et al. 2018 Psych Bull, 10.1037/bul0000128 | A | Not checked (APA robots) | "202 studies" unverified |
| 8 | Armstrong and Mindermann 2018, arXiv 1712.05812 | A | Abstract | Supports non-identifiability of planner and reward; no emotion content (minor 19) |
| 9 | Flower and Hayes 1981 | B | Not checked (no Sources entry) | Unverifiable without search |
| 10 | Hayes 2012, 10.1177/0741088312451260 | B | Abstract | Resolves correctly (Written Communication 29(3):369-388); supports "models of writing" |
| 11 | Galbraith and Baaijen 2018, 10.1080/00461520.2018.1505515 | B | Not checked (not attempted; same publisher returned client error) | Unverified |
| 12 | Medimorec and Risko 2017, 10.1007/s11145-017-9723-7 | B | Abstract | Resolves correctly (Reading and Writing 30(6):1267-1285; 101 students); partial support (minor 21) |
| 13 | Révész et al. 2019, 10.1017/S027226311900024X | B | Full text | Misreported (M7) |
| 14 | Baaijen and Galbraith 2018, 10.1080/07370008.2018.1456431 | B | Not checked (T&F client error) | Unverified |
| 15 | ABC-NL1 2000, dh-abstracts works/21 | C | Abstract (full conference abstract) | Supports genre over authorship; contradicts line 76 (M5) |
| 16 | Goldstein-Stewart et al. 2009, ACL E09-1039 | C | Full text | Supports 90% essay accuracy from other genres (Table 6); 21 writers, opinion essays (minor 13) |
| 17 | Kestemont et al. 2012, clips PDF | C | Full text | English Studies 93(3):340-356; supports long-prose attributability; no argument arm (minor 12) |
| 18 | Panero et al. 2016 | C | Not checked (no Sources entry) | Unverifiable without search |
| 19 | Camerer et al. 2018 | C | Not checked (no Sources entry) | Unverifiable without search |
| 20 | Dodell-Feder and Tamir 2018, Princeton page | C | Abstract | Supports g = .15 to .16 (14 studies, 53 effect sizes) |
| 21 | Siegrist, Cvetkovich and Roth 2000, 10.1111/0272-4332.203034 | D | Not checked (not attempted; Wiley blocks) | Probable misattribution of the TCC model (M9) |
| 22 | Earle and Siegrist 2008 | D | Not checked (no Sources entry) | Unverifiable without search |
| 23 | Twyman, Harvey and Harries 2008, Cambridge reader | D | Full text | Supports separate effects of accuracy and value similarity, no interaction; also physical similarity (minor 5) |
| 24 | Fiske, Cuddy and Glick 2007, 10.1016/j.tics.2006.11.005 | D | Not checked (not attempted; ScienceDirect robots) | Unverified |
| 25 | Sperber et al. 2010, 10.1111/j.1468-0017.2010.01394.x | D | Not checked (not attempted; Wiley blocks) | Unverified |
| 26 | Mayer, Davis and Schoorman 1995, 10.5465/amr.1995.9508080335 | D | Metadata | Resolves to JSTOR stable 258792; content not readable |
| 27 | Echterhoff, Higgins and Groll 2005, 10.1037/0022-3514.89.3.257 | D, K | Not checked (APA robots) | "Two weeks" and trust mediation unverified |
| 28 | Behrens et al. 2007, 10.1038/nn1954 | E | Abstract | Supports (Nature Neuroscience 10:1214-1221) |
| 29 | Diaconescu et al. 2014, 10.1371/journal.pcbi.1003810 | E | Full text | Supports volatility of adviser intentions (16 pairs) |
| 30 | Siegel et al. 2018 NHB, 10.1038/s41562-018-0425-1 | E | Abstract | Supports (Nature Human Behaviour 2:750-756) |
| 31 | McCullough, Kurzban and Tabak 2013, 10.1017/S0140525X11002160 | F | Abstract | Supports exploitation risk and relationship value |
| 32 | Maner et al. 2007, 10.1037/0022-3514.92.1.42 | F | Not checked (not attempted; APA robots) | Unverified; placement issue (minor 24) |
| 33 | Schweitzer, Hershey and Bradlow 2006, 10.1016/j.obhdp.2006.05.005 | F | Metadata | Resolves to Elsevier PII S0749597806000665; ScienceDirect robots block; content unverified |
| 34 | Freyd commentary 2013, 10.1017/S0140525X12000398 | F | Abstract | Johnson-Freyd and Freyd, BBS 36(1):23-24; supports betrayal blindness (minor 9) |
| 35 | Bouchard 2008, 10.1086/594507 | G | Metadata | Resolves to "Causal processes, fitness, and the differential persistence of lineages" (Philosophy of Science) |
| 36 | Hubinger et al. 2019, arXiv 1906.01820 | G | Abstract | Evolution example not in abstract; "not at all" unverified (minor 18) |
| 37 | Friston 2010, 10.1038/nrn2787 | G | Abstract | Supports ("Adaptive agents must occupy a limited repertoire of states") |
| 38 | Omohundro 2008, selfawaresystems page | G | Abstract (landing page) | AGI 2008 proceedings; supports self-protection drive |
| 39 | Turner et al. 2021, arXiv 1912.01683 | G | Abstract | Supports under environmental symmetries (minor 17) |
| 40 | Klein et al. 2022, 10.1525/collabra.35271 | G | Not checked (client error, then rate limited twice) | "17-lab" unverified (unverified item 1) |
| 41 | Keramati and Gutkin 2014, 10.7554/eLife.04811 | G | Full text | Supports with conditions (minor 14) |
| 42 | Allport 1937, 10.2307/1416626 | H | Metadata | Resolves to JSTOR stable 1416626; quote unverified |
| 43 | Kruglanski et al. 2018, 10.1037/rev0000095 | H | Not checked (not attempted; APA robots) | Unverified |
| 44 | Cohen et al. 1996, 10.1037/0022-3514.70.5.945 | H | Not checked (not attempted; APA robots) | Unverified |
| 45 | Tetlock 2003, 10.1016/S1364-6613(03)00135-9 | H | Not checked (not attempted; ScienceDirect robots) | Organ-sale reframing unverified |
| 46 | Atran and Ginges 2012, 10.1126/science.1216902 | H | Not checked (not attempted; same publisher returned client error) | Unverified |
| 47 | Berns et al. 2012, 10.1098/rstb.2011.0262 | H | Not checked (not attempted; Royal Society blocks) | Unverified |
| 48 | Dickinson 1985, 10.1098/rstb.1985.0010 | H | Not checked (not attempted; Royal Society blocks) | Unverified |
| 49 | Monteith 1993, 10.1037/0022-3514.65.3.469 | I | Not checked (APA robots) | Unverified |
| 50 | Monteith et al. 2002, 10.1037/0022-3514.83.5.1029 | I | Not checked (APA robots) | Unverified |
| 51 | Amodio et al. 2004, 10.1111/j.0963-7214.2004.01502003.x | I | Abstract | Supports ERN and control; no internal-motivation result (minor 20) |
| 52 | Amodio, Devine and Harmon-Jones 2008, 10.1037/0022-3514.94.1.60 | I | Not checked (APA robots) | Unverified |
| 53 | Plant and Devine 1998, 10.1037/0022-3514.75.3.811 | I | Not checked (APA robots) | Unverified |
| 54 | Moskowitz et al. 1999, 10.1037/0022-3514.77.1.167 | I | Not checked (APA robots) | Unverified |
| 55 | Krajbich et al. 2015, 10.1038/ncomms8455 | I | Abstract | Supports with nuance (minor 16) |
| 56 | Gilbert and Malone 1995, no DOI given | J | Not checked (no DOI in draft; APA robots) | Unverified item 16 |
| 57 | Cameron et al. 2019, 10.1037/xge0000595 | J | Not checked (APA robots) | Unverified item 9 |
| 58 | Waytz, Young and Ginges 2014, 10.1073/pnas.1414146111 | J | Not checked (not attempted; PNAS returned client error) | Unverified |
| 59 | Williams-Ceci et al. 2026, 10.1126/sciadv.adw5578 | J | Not checked (client error twice) | Unverified item 2 |
| 60 | Dechêne et al. 2010, 10.1177/1088868309352251 | K | Abstract | Supports 51 studies (PSPR 14(2):238-257) |
| 61 | Jakesch et al. 2023, arXiv 2302.00560 | K | Abstract | N = 1,506; specific figures absent (unverified item 4) |
| 62 | Vaidis et al. 2024, 10.1177/25152459231213375 | K | Abstract | Supports 39 labs, 19 countries, 4,898 recruited (minor 22) |
| 63 | Korean War secondary source | K | Not checked (uncited) | Unverifiable |
| 64 | Balliet, Wu and De Dreu 2014, 10.1037/a0037737 | L | Not checked (APA robots) | Unverified |
| 65 | Brewer 1999, Bard PDF | L | Full text | JSI 55(3):429-444; supports with nuance (minor 15) |
| 66 | De Dreu et al. 2011, 10.1073/pnas.1015316108 | L | Not checked (PNAS client error) | Unverified |
| 67 | Declerck, Boone and Pauwels 2020, 10.1038/s41562-020-0878-x | L | Abstract | Oxytocin and trust replication, not in-group (M13) |
| 68 | Waytz and Epley 2012 | L | Not checked (no link) | Unverifiable without search |
| 69 | Padmakumar and He (dataset, line 218) | K | Not checked (no Sources entry) | The repository cites arXiv 2309.05196 |
| 70 | Attribution-length threshold, 2,500 to 5,000 words (line 82) | C | Not checked (uncited) | Unverifiable |


---

# Sounding Line Stage 15 week 3 packet

# Adversarial check: Sounding Line Stage 15 week 3 packet (draft of 25 October)

**What was checked.** `/home/claude/SOUNDING_LINE_STAGE15_WEEK3_PACKET_2026-10-25.md` (964 lines, sha256 `cf266b5c3e24...`), against the Sounding Line repository at `8779df833` (read only), the Ghost repository at `8165fb817` (via `git show HEAD:`), the Ghost draft (sha256 `64e09381...`) and the ToMpathy draft (sha256 `cde10f06...`; note it was modified at 10:02 PDT during this review, so its line numbers below refer to that version). The local ToMpathy clone (`82789fd`) was read only to resolve the `certified-fit-1` tag. Draft line numbers are given in parentheses. Web checks used only URLs that appear in the draft (or the DOI redirect they produced). No repository was modified.

**Totals.** 12 major, 41 minor. Style is clean: no em dashes, no en dashes, and none of the three banned words (three U+2212 minus signs are used as arithmetic minus).

---

## Major findings

### M1. ScholaWrite is listed as never analysed; it has been analysed repeatedly, including PP3's own design

- **Severity.** Major (wrong fact about existing results; it also hides prior evidence PP3 needs).
- **Location.** Section 1, row "Data held, never analysed": "ScholaWrite (keystroke logs with expert intention labels) is held from Stage 9" (147). Section 2.2, PP3: "Data. ScholaWrite (held from Stage 9)" (264).
- **What's wrong.** ScholaWrite intention labels have been modelled several times, with leave-one-project-out, and the results are at or near chance. PP3 is presented as a new ground-truth instrument and cites none of it.
- **Evidence.**
  - `results/g177/scholawrite_ceiling.json` line 3: `"mean_macro_f1": 0.04805682194493475`; line 26: `"verdict": "LABEL-NOISE-AT-THIS-GRAIN (the interface boundary is a fact about the annotation itself)"` (15-way labels recovered from the edit's own realized delta, 800 per project).
  - `results/g177/scholawrite_lopo.json`: per-project leave-one-project-out frequency and Markov baselines (macro-F1 about 0.04 to 0.08).
  - `docs/TOOLS.md` line 3459: "Grouped baseline completes on 2,000 sampled boundaries across all five held-project folds; record gains over previous-transition rivals are not established for either target."
  - `FINDINGS.md` line 26405: "A training-frequency prior beats every tested model on both main CoAuthor views and in 27 of 30 ScholaWrite project/target/view cells."
  - `FINDINGS.md` lines 29280 to 29290 (L68): BERT weighted F1 0.741 on the shipped split, where "all five projects appear in both train and test" and "1,060 of 1,241 unique test before-text prefixes also occur in train"; L69 replicates with RoBERTa at 0.730.
- **Suggested fix.** Move ScholaWrite out of "never analysed" and say what was run. In PP3, cite g177, the Stage 9 H08 baseline and Stage 10 L386 to L389; add the training-frequency prior as a comparator beside the label-permutation baseline; state in advance that the 15-way secondary is expected near the g177 ceiling; keep leave-one-project-out, which L68 shows is required.

### M2. Section 0.4 attributes a "chance-centred flag" to rule 5, and narrows rule 5's scope without saying so

- **Severity.** Major (misquoted rule).
- **Location.** Section 0.4: "What this replaces. Rule 5's same-row fake-writer reference, and its chance-centred flag." (101). Section 0.2: "rule 5 is replaced by section 0.4" (40).
- **What's wrong.** Errata rule 5 contains no chance-centred flag. It requires the fake control to run on the same rows as its primary and a real-writer paired bootstrap of own minus fake. The chance-centred quarter-SD check on fake references came from the agent's EV3 design check, which extended rule 4's flag; the draft's own section 0.2 attributes the 0.25-SD flag to rule 4. Separately, rule 5 governs "Every writer-label or session-reassignment control", not only identification. Section 0.4 defines replacements only for gallery identification, so non-identification reassignment controls (the D30 and D33 history controls, EV2-style recurrence references, D33's supported run in the backlog) lose their governing rule silently.
- **Evidence.** `docs/design/stage-15/drive/SOUNDING_LINE_MIDRUN_ERRATA_2026-10-18.md` line 24 (rule 5: "A fake-writer control runs on the **same rows** as its primary ... Report own minus fake with a bootstrap that resamples real writers"); line 23 (rule 4: "flags a card when its permutation mean lies more than 0.25 of its own SD from zero"); `docs/design/stage-15/drive/EV3_IDENTIFICATION_20261019.md` line 5 ("A chance-centered fake mean beyond one quarter of its standard deviation flags either sign"); `docs/design/stage-15/drive/WEEK_PACKET_20261018.md` lines 22 to 23.
- **Suggested fix.** Reword 0.4: it replaces rule 5 for identification references, and it retires the chance-centred quarter-SD check that the EV3 and GEN1 designs applied to fake references (an extension of rule 4's flag). Then state what governs non-identification reassignment controls: either rule 5 continues for them, or name the replacement.

### M3. "as A0 already did": A0 sent no CoAuthor text

- **Severity.** Major (wrong fact, inside the privacy clause).
- **Location.** Section 0.6, Privacy: "Raw CoAuthor text goes to the Gear 3 provider only inside section 5's nodes, as A0 already did." (132).
- **What's wrong.** A0 ran constructed known-answer items only. The cited precedent doesn't exist.
- **Evidence.** `results/phase_2_4_stage_15/DRIVE/A0_V2.json` line 1: `"constructed_only":true`, and every question has `"natural_data_admission":false`; `G3-A0.md` line 4: "All nine constructed questions ran on 200 known-answer items each". The nearest real precedents in the repo are Stage 14's Gear 3 cells built from writers' earlier decision histories (`FINDINGS.md`, G3-S14-API-PROFILE-PILOT and G3-S14-MAKER-1), and the 17 October packet's section 10.5 (`PACKET_20261017_PUBLIC.md` lines 868 to 872), which named the exact text types the curator accepted sending.
- **Suggested fix.** Delete "as A0 already did". Following 17 October section 10.5, list the CoAuthor material each node sends (PROC: every sentence of every final document; AUTH: pairs of typed texts up to 400 words; GOAL: text around 5,000 long pauses; VAL: argumentative essays; P: edit before-and-after pairs), so the handoff records consent for each.

### M4. T3c can't confirm T3, and it spends FX1's holdout without saying so

- **Severity.** Major (design can't answer its question).
- **Location.** Section 2.6, T3c: "Primary. T3's frozen index in writers' own typed text, model arms minus the no-model arm." and "This is the program's Tier 4 holdout. Nothing reads its outcomes before this card." (602 to 605).
- **What's wrong.**
  - Estimand mismatch. T3 tests cross-session capture (features from suggestions shown before session k appearing in her own typing in session k, against a placebo); the draft says "The open question is across sessions" (587). T3c's primary is a between-arm comparison of typed text, which is the within-session effect, and the draft itself cites Padmakumar & He as finding writers' own typed text unchanged within a session (586). A positive T3 and null T3c wouldn't disconfirm cross-session capture; a positive T3c wouldn't confirm it.
  - Holdout conflict. The 17 October packet assigns this holdout to FX1 ("Data: the Padmakumar & He holdout and fresh CoAuthor folds") and keeps its outcome fields unread until Tier 4. Separating typed from accepted text requires reading acceptance events, which are FX1's outcomes. The draft never mentions FX1.
- **Evidence.** `PACKET_20261017_PUBLIC.md` lines 66, 742 and 893. arXiv 2309.05196 abstract (fetched): the user-written portion "remains unaffected by model collaboration".
- **Suggested fix.** After the schema census, if writers did several sessions in a recorded order across arms, define T3c's primary as T3's seen-minus-placebo index in sessions that follow model-arm sessions, with the arm order as the randomization; otherwise relabel T3c as a within-session replication and stop calling it confirmation. Either way, state whether this spends FX1's holdout, and if so release FX1's claim on it in writing or restrict T3c to fields FX1 doesn't use.

### M5. E3's identification contrast is far too small to see anything

- **Severity.** Major (underpowered to the point of being uninformative, presented as decisive in section 3).
- **Location.** Section 2.4, E3: "Primary. Identification under section 0.4, from style features pooled over each writer's post-frustration windows, minus the same from her matched post-neutral windows, with equal word counts." (454).
- **What's wrong.** NP1 has 292 runs over 61 writers, about 4.8 per writer. At 50 words each that is about 240 words per writer, about 120 per half under 0.4's disjoint prompt split. The draft's own section 2.7 says stable attribution needs 2,500 to 5,000 words (634). PMAP's style channel, with all of each writer's typed text in each half, identified 0.467 of 45 writers. Both E3 arms will sit near chance, neither will meet 0.4's pass rule, and the difference of two noise-level accuracies can't move. The primary also doesn't say which 0.4 quantity is differenced (raw accuracy, or real minus context-only).
- **Evidence.** `NP1_SOURCE_RECOVERY_20261022.md` line 20 (292 runs; mean writer rate 0.209 per session); `PMAP.md` line 12 (style real accuracy 0.466667, 45 writers); `GEN1_COMPARISON_20261023.md` line 14 (238,310 typed words for 24 writers, about 9,900 each).
- **Suggested fix.** Replace identification with a measure that works at this size, for example the distance of post-frustration style vectors to her own profile from all her other typed text, minus the same for matched post-neutral windows, each against the population, writer-clustered. If identification is kept, run the C(e) planted calibration first to show the expected accuracy at this probe length.

### M6. WC2's persistence ratio can't separate the rival it is named to guard against, and its denominator is biased

- **Severity.** Major (a reference that can't separate the named rival).
- **Location.** Section 2.4, WC2 Route: "on the persistence ratio: (her advantage − context) / (kept-span advantage − context) ... Interval above 0.5 ... Interval below 0.5" (435 to 438). Section 9: "A lingering taste passes for a surviving end. Guard: the persistence ratio against the kept-span level." (863 to 864).
- **What's wrong.**
  - Both rivals predict a positive numerator. The ratio grades size, not mechanism, so it can't tell a surviving end from a lingering taste. The word-overlap contrast in "Also report" (440) is the test that separates them, but it isn't the guard or the route.
  - The kept-span level is measured on text that follows a span still on the page. Ordinary continuation makes the next 50 words resemble an adjacent kept span; a deleted span is gone. The denominator is inflated by adjacency, which biases the ratio toward "a trace at most" by construction.
  - No rule covers a denominator whose interval reaches zero or below, where the ratio is undefined or explodes.
- **Evidence.** Draft lines 431 to 441 and 863 to 864.
- **Suggested fix.** Route on the separating contrast: "same end, new means" requires the embedding advantage above context with its interval above zero, and the word-overlap advantage within a stated equivalence band of context. Match adjacency in the kept-span reference (for example, start both arms' 50-word windows at the next sentence boundary). Compute the ratio only when the denominator's lower bound clears a stated minimum; otherwise report "unresolved".

### M7. PP3's route and the guards built on it can't be computed

- **Severity.** Major (a route and a guard that can't produce their quantity).
- **Location.** Section 2.2, PP3 Route: "This is the ground-truth check on any 'what she is doing now' readout, including WC1's goals and ToMpathy's current-attention marks. Report the share of goal readouts it supports." (273). Section 5, GOAL: "(convergent validity for WC1 and PP3)" (791). Section 9: "Guard: the Markov comparator, drop-one-goal sensitivity, GOAL's labels and PP3's ground truth." (854).
- **What's wrong.** PP3 classifies ScholaWrite intention labels from ScholaWrite process features. WC1's five goals are defined on CoAuthor tokens, several of which (suggestion request, acceptance, "alternatives looked at (offers displayed ...)") have no ScholaWrite counterpart, and no mapping between ScholaWrite's labels and WC1's goals exists. GOAL labels CoAuthor pauses, so it can't validate a ScholaWrite classifier. "The share of goal readouts it supports" has no defined computation.
- **Evidence.** Draft lines 263 to 274, 375 to 401, 791 and 854. `results/phase_2_4_stage_9/intake/SCHOLAWRITE_SOURCE_REVIEW.json` line 1: "two paper-author annotators assign spans; labels not writer self-report".
- **Suggested fix.** Either define a WC1 variant that runs on ScholaWrite with goals 1 to 4 and suggestion-free tokens, freeze a mapping from ScholaWrite labels to those goals before outcomes, and report agreement; or delete the WC1 and ToMpathy claims from PP3's route, drop "PP3's ground truth" from the pre-mortem and "PP3" from GOAL's row, and keep PP3 as a ScholaWrite-only instrument.

### M8. CA3's prediction step is undefined, and CA1 relies on VAL codes VAL won't produce

- **Severity.** Major (the primary can't be computed as written).
- **Location.** Section 2.5, CA3: "Use her choice-derived direction, fitted only on comparisons without explanations, to predict the values she states in held-out explanations ... Primary. Mean AUC across values, individual minus country" (518 to 524). CA1: "the same with Gear 3 node VAL's value codes of the candidates as features, if VAL lands" (509). Section 5, VAL row (788).
- **What's wrong.** CA1's direction lives in a PCA space of candidate-response embeddings. CA3 never says how that direction yields a score for each of ten Schwartz values on a held-out explanation, so no AUC is defined. CA1's VAL variant needs value codes of candidates, but section 5 scopes VAL to explanations and CoAuthor essays.
- **Evidence.** Draft lines 499 to 524 and 788.
- **Suggested fix.** Add candidate responses (or a frozen sample) to VAL's scope and cost, refit CA1's individual reader on value-coded candidate features, and define each annotator's per-value score as her fitted weight on that value; CA3 then predicts each value's presence in her held-out explanations from those weights. Or freeze value prototypes in embedding space before outcomes and score her direction's projection on each.

### M9. T5's primary is undefined and very likely has no support

- **Severity.** Major (design can't answer its question as written).
- **Location.** Section 2.6, T5: "Event. An AI failure in view: an accepted suggestion at least 80% deleted within 30 seconds and retyped." "Outcomes. Her request and acceptance rates over the next 10 menus." "Primary. The drop in acceptance after a failure that follows a long run of good acceptances, minus after a short run" (568 to 577).
- **What's wrong.** "Long run", "short run", "good acceptances" and "retyped" are undefined, so the frozen primary isn't specified. Support is likely absent: sessions average about 12 menus (16,855 decisions over 1,399 sessions), so a failure preceded by a long run and followed by 10 menus within one session is rare. D38, using all 429 failures and needing only 5 menus on each side, kept 109 events and nine writers with both session halves. T5 adds a 30-second window, retyping, 10 following menus and a split by preceding run length.
- **Evidence.** `PACKET_20261017_PUBLIC.md` line 20 (1,399 sessions, 16,855 decisions); `D38.md` line 16 ("The source has 429 model-failure ... 109 model events pass the source/window screen"); `D38-canonical.md` line 37 ("nine of 61 writers with both session halves").
- **Suggested fix.** Define the thresholds (for example, a long run is at least k consecutive accepted-and-kept suggestions, k frozen at the pre-event median), say whether windows may cross session boundaries or shorten them to 5 menus, and count support before freezing, with a stated minimum (for example, 20 writers contributing both long-run and short-run events). If support fails, record T5 as unsupported, not null.

### M10. E4's event can't separate paying from predictability, and the closest prior result (D20) was null

- **Severity.** Major (no reference that separates the obvious rival).
- **Location.** Section 2.4, E4: "Event. She dismisses a menu, then types text whose embedding is close to one of the dismissed offers: cosine at least the 90th percentile of typed-to-offer similarity on the same prompt." "Primary. The split-half reliability of each writer's rate of paying for her own words" (468 to 470).
- **What's wrong.** CoAuthor offers are GPT-3 continuations of her own text, so her next typed text resembles a dismissed offer whenever the model predicted her continuation, whether or not she read or rejected it. A stable per-writer rate then measures how predictable she is, or how often she dismisses unread, and the within-prompt writer-label null can't separate that from "paying to say it herself". E4 has no context-only reference (WC2 has one). The closest existing result isn't cited: D20's extension found dismissed-suggestion uptake reliability null in 46 writers, with every outcome-permutation reference flagging bias.
- **Evidence.** `D20-uptake-reliability.md` line 13 ("Content-word overlap: reliability | -0.02280035586 | [-0.4084890318, 0.4339100774] | ... | null"), line 18 (46 writers), line 27 (bias warnings); `D20.md` line 11.
- **Suggested fix.** Add WC2's context-only reference (other writers' typed text at the same prompt position against the same dismissed offers) and define the event on her advantage above it; use examination evidence where it exists (hovers, with D6's caveat); cite D20 and say what E4 adds. Consider making the price itself (time and characters beyond the context-only expectation) the primary.

### M11. T4's primary has its sign inverted

- **Severity.** Major (the frozen contrast answers the opposite question and fires the route on the wrong result; trivial fix).
- **Location.** Section 2.6, T4: "Primary. Held-out log-loss on the last third of her sessions, (d) minus (a), writer-clustered. Direction: positive." (619).
- **What's wrong.** Log-loss is a loss. Read literally, a positive (d) minus (a) means the volatility-adaptive filter is worse than the whole-history mean, and section 3's route ("T4 positive | Maker estimates in ToMpathy weight recent works by a volatility-adaptive rate", 754) would then fire on the opposite finding. Other cards say "log-loss gain" explicitly (WC1, 395; CA1, 505). (d) also names two estimators ("a Kalman filter ... or Bayesian online change-point detection", 617), so the primary isn't unique.
- **Suggested fix.** "Primary. Held-out log-loss gain of (d) over (a), that is, log-loss of (a) minus log-loss of (d)." Pick one estimator for (d) and report the other as a secondary.

### M12. Standing amendment B contradicts errata rule 2, which the draft keeps in force

- **Severity.** Major (a replacement that contradicts an in-force rule without saying so).
- **Location.** Section 0.3 B: "Engineering and resource reasons include a crash, out-of-memory, a dependency, a data defect, a join error or a cost pause." "Up to two healing attempts per card; this amends row 9's single retry." (61 to 63). Section 0.2: "rules 1, 2, 3 and 6 stay in force" (38).
- **What's wrong.** Errata rule 2 says "Scientific and engineering failures (non-convergence, failed known-answer tests, invalid data, code bugs) keep exactly one retry." B gives engineering and data failures two attempts and says only that it amends row 9, so two in-force rules contradict. B.2 requires inputs unchanged, which a data-defect repair can't satisfy, and S3 (in force) routes source defects to a labelled canonical successor. Rule 2's environmental interruptions (unlimited resumes) aren't distinguished from B's "out-of-memory", and a "cost pause" is S4's checkpoint pause, not a failure.
- **Evidence.** `SOUNDING_LINE_MIDRUN_ERRATA_2026-10-18.md` line 21; `WEEK_PACKET_20261018.md` lines 35 to 36 (S3, S4); `PACKET_20261017_PUBLIC.md` line 43 (row 9).
- **Suggested fix.** Say B amends both row 9 and rule 2's "exactly one retry". State that rule 2's environmental resumes don't use up healing attempts; route data defects to S3's canonical successor (or B.3's `.h1`, frozen before it runs), not B.2; and say a cost pause goes first to S4, then to B.3 if a cheaper exact implementation is needed.

---

## Minor findings

Each item gives the location, what's wrong, the evidence and the fix.

1. **0.3 C, follow-up cap conflict.** "Positive or marginal | (a) ... (b) ... (c) ... (d)" registers up to four follow-ups "at once" (71), against "At most three follow-ups per parent per week" (79). These amendments are permanent, so fix before handoff: name the three, for example (a), (d), then (c) where a second dataset exists, else (b).
2. **0.3 C (c), "second dataset or holdout `.r`".** Automatic follow-ups could spend a locked Tier 4 holdout (Padmakumar & He) without review. Exclude Tier 4 holdouts from automatic `.r`.
3. **0.3 C (e), "an instrument check `.c`".** The 17 October packet used `.c` for planted calibration on positives (`PACKET_20261017_PUBLIC.md` line 88). Use a new suffix or say it is redefined.
4. **0.3 D, "keeps the old fields (card, estimand, outcome, strongest rival, scope, warrant, public wording, estimate)".** The Stage 4 and 5 ledgers have `card, estimand, outcome, strongest_rival, scope, pursuit, warrant, public_wording, detail, at`; there is no `estimate`. List `estimate` as new, and keep `pursuit`, `detail` and `at`.
5. **0.3 D, "every claim in the 18 October and 25 October packets' state tables".** The 18 October week packet has no state table. Name the 17 October packet's section 1 and the 18 October week packet's section 0 bullets.
6. **0.2, "The stone rules stay".** The list omits ruling 7, "Material spend only behind positive results" (`PACKET_20261017_PUBLIC.md` line 51). The $10 tranche is consistent with the 17 October reading, which applies ruling 7 to extensions past $10 (line 804), so restate it with that reading.
7. **0.4, "EV3's final-document reference matches it: 0.0143 observed, 0.0141 predicted".** Correct, but the typed-fragment variant, built from the same 200 reassignments, has fake mean 0.0300 against 0.0111 predicted and chance 0.0222 (`EV3_IDENTIFICATION_V1.md` line 12), and GEN1's rhythm fakes are above chance at 100% real accuracy (predicted 0). Report both EV3 variants.
8. **WA0, Primary and Route.** The primary names only the permutation null, but 0.4's pass needs both tests. The badge route licenses the residualised final-document variant, which ToMpathy can't compute on a web page because the AI share is unknown. Require raw and residualised variants to pass both 0.4 tests before licensing.
9. **PP1, "its timestamp resolution is undocumented".** TC measured it: 99.23% single-character insertions, 1 ms minimum positive interval, 0.020% zero intervals (`TC.md` line 6). D30's timing positive control already shows word-onset intervals 0.417 log units above within-word ones (`D30.p-week-recovery.md` line 18), and D17 fitted a 3-component mixture with slow-weight writer ICC 0.724 (`D17-complete.md` line 11). The sentence-over-word gradient is near certain and partly mechanical (capitals and punctuation add keystrokes), so passing PP1 is a low bar for "sees the pyramid". "The posterior of the slow component" is also ambiguous in a 3-component mixture. Cite TC and D17, say whether the very-long component counts as hesitation, and control the mechanical intervals.
10. **PP1 Route, "They run on ScholaWrite (PP3's data) and, if intaken, KLiCKe".** KLiCKe has one session per writer (`PACKET_20261017_PUBLIC.md` line 87), so PP4 and PP5 (ii) can't run there. ScholaWrite's author IDs are project-scoped and its terms forbid identification (`SCHOLAWRITE_SOURCE_REVIEW.json`: "custom no-redistribution/no-identification research terms"), so PP5 (ii) can't run there either. List which cards run on each fallback.
11. **PP2, surprisal measures.** These need LM scoring of the corpus in two contexts. P7's CPU extrapolation for the full corpus was about 4 hours (errata line 99) and P7 is cost-held, so a 2 CPU-hour ceiling can't cover them. EV1 departures exist only for surviving engine-scored words (44,494 of 78,602; `EV1_PAUSES_V1.md` line 23), which selects sentences that survived. Name the model and its cost, or split the surprisal comparison into its own card, and report the survival selection.
12. **PP4, "This is the later-edit class of the errata's immediate/later split".** It is a subset (at least 30 seconds, after a pause). Say so. PP4 also depends on PP1's route, which section 2.9 omits.
13. **WB1, surrogates.** First-order surrogates from whole-session transition counts don't keep within-session drift (typing speed and menu use early versus late), which can register as pieces. Add a sensitivity using transition counts per third of the session.
14. **WC1, Primary.** Situation-conditioned frequency is a non-sequential comparator that any persistent latent-state model beats, and WC3's gate uses it too. Make the Markov chain the primary comparator, or gate WC3 on beating it.
15. **WC2 and E3, "unchosen offers in the same menu" and "dismissed offers".** These must use P2's canonical choices: the logged selection disagrees in 2,510 of 12,196 selected rows (`SELECTED_OPTION_AUDIT_20261018.json`, D12 counts), and NP1's 429 events use D38's original accepted-span definition. Specify canonical choices.
16. **T3, Placebo and Features.** Placebo features aren't matched to seen features on corpus frequency (seen features skew common). "Chosen on the discovery half of writers" doesn't say whether it means WB1's split. Frequency-match the placebo and name the split.
17. **CA1, "against annotator labels permuted within prompt".** This needs prompts shared across annotators. The intake notes that rows are conversations and the turn structure needs the codebook (`DATA_INTAKE_VALIDATION.json`, qualifications). If most prompts are annotator-written, the null is degenerate. Have CA0 report the share of comparisons on shared prompts and define a fallback. Also, 6 CPU-hours to embed the candidates of 233,319 comparisons (arXiv abstract) on 2 threads looks low; run the pilot first.
18. **CA4.** No primary contrast or direction is given, though 0.5 requires one. Add "Real minus context-only accuracy under 0.4. Direction: positive."
19. **CA5, Primary.** "Split-half reliability of rater deviations from their demographic group's item means" measures leniency if deviations are averaged, and leniency is trivially reliable. Centre deviations within rater, define the profile (for example by DICES harm category), and state the question.
20. **Section 5, VAL forecast and cap against its scope.** 233,319 comparisons times the draft's 44% gives about 100,000 explanations. At about 400 tokens per request that is about 40M input tokens, about $2.00 before `budget.py`'s 1.3 input margin, plus an output reservation at `max_tokens` 32 of about $0.80, so the reservation exceeds the $2.50 cap. A κ of at least 0.6 on ten binary values from 100 items is also undefined or unstable for rare values. Freeze a sample size, and define the rung κ (pooled across values, or per value with a prevalence floor).
21. **Section 5, Code bullets.** They omit constants the guard checks. `runners/drive/budget.py` lines 12 to 15 hard-code `CAMPAIGN='G3-S15-DRIVE-1'`, the approval path `drive-20261016` and `CUTOFF` 2026-10-20T00:00Z, which has passed. Line 22 refuses `'Reserve'` as a node, and line 30 refuses totals past 1,000 cents per campaign. Node caps sum to exactly $10.00 and reservations book at ceilings, so late nodes (K, P) can be refused while actual spend is near $5. List the constant changes, and reconcile each node before reserving the next.
22. **Section 5, Reserve "Known-answer reruns after a recorded prompt fix".** Rerunning a rung on the same 100 items after tuning the prompt overfits the rung, and it conflicts with "A node that fails its rung stops there". Allow one prompt fix, rerun on fresh rung items.
23. **AUTH.** "The owner labels the node's first 100 items blind" isn't needed, because authorship is known. The first 100 argument pairs that gate AUTH should be excluded from F1's primary. The pair count is unspecified (the $0.30 forecast implies roughly 4,000 to 5,000 pairs).
24. **Section 2.9, gates.** Several are incomplete: F1's primary needs AUTH; CA3 also needs CA1 (its own header says so); T3c needs the Padmakumar & He intake and a positive, frozen T3; PP4 needs PP1's route. PP3's header also lacks "ready at handoff", though 2.9 lists it as ready.
25. **F2, "The 17 October card as written".** The draft changes the cost (3 CPU-hours against "1 CPU-hour", `PACKET_20261017_PUBLIC.md` line 421) and K's cap ($2.50 against $5, line 786). Its one-line question ("fear in a low-threat scene") is D31's extension (discounting), not its primary (the author's leave-book-out fearful rate). Say "as written, with these changes" and quote the primary.
26. **F3.** "At least 3,000 words each" doesn't allow disjoint 3,000-word gallery and probe profiles. The power figures mix assumptions: by the McNemar formula, 470 authors for 5 points assumes about 15% discordant pairs; at 30% discordance, which the "233 for 10 points" figure assumes, 5 points needs about 940. SPGC has no essay label (LoC subjects only), so the essay frame needs a frozen rule. "Shuffled labels score at chance" holds only for uniform relabeling (Ghost `FOLLOWUP_RESULTS_2026-10-23.md` line 37: "Every uniform relabeling reference is exactly centered at 1/N"), so say which construction is used.
27. **WE1, Precondition.** The Personal Values Dictionary isn't among section 4's intakes, and 0.6 allows "section 4's intakes only", so the precondition can't be met as written. VAL also codes "argumentative essays" (final documents with accepted AI text), not "typed text".
28. **Section 6, backlog.** D37 "as specified on 17 October" includes "Report: as a share of V5's headroom" (`PACKET_20261017_PUBLIC.md` line 639), which errata rule 6, kept in force, forbids. D9 (line 756) runs on DICES and Community Alignment, and its extension is a chance-centred identification test that overlaps CA1's records-needed curve and CA4. Reconcile D9 or drop it.
29. **Section 6, DR1 controls.** What a "within-writer permutation" of a reading-order contrast permutes was never specified (`DR1_STYLE_PARITY_20261022.md` line 20: "The precise exchangeability construction and real-writer paired uncertainty still require implementation and known-answer validation"). Define it before running.
30. **Section 1, wording.**
    - D30's "no advantage for her own history over another writer's": the comparison was against reassigned (fake-writer) histories (`D30.p-week-recovery.md` line 17).
    - "Downloaded and counted on 15 October": the receipt is 2026-10-15T03:47Z, which is 14 October, 20:47 PDT.
31. **Section 7, cross-repository.**
    - Ghost's draft also sends W8's adaptive-reader advantage (for T4) and W10's dose-response shape (for T3) (Ghost draft line 592), but this draft's from-Ghost row lists only W1, W2, W4, W6 and W7.
    - ToMpathy's current draft expects "PP1, PP2 and PP5's definitions and results" (its line 228), but this draft sends definitions only.
32. **Sources.**
    - Listed but never cited in the body: Sutton, Precup & Singh 1999; Botvinick & Plaut 2004; Roeser et al. 2025.
    - Cited in the body but not listed: Hayes & Flower; Tian, Crossley & Van Waes 2025.
    - "Wang et al. 2025, ScholaWrite": the arXiv page (v5, 17 June 2026) lists Khanh Chi Le first.
    - "ICLR 2026": the venue isn't shown on the Community Alignment arXiv abstract page.
33. **Section 2.7, "nobody has tested it directly, at matched length, with the same writers".** The cited ABC-NL1 page describes eight writers each writing fiction, argument and description at about 1,000 words (average 908). It found genre dominant and no authorial structure, which is a direct, small, null test. Reword.
34. **Section 2.5, "generated by negatively-correlated sampling to span value dimensions".** The abstract supports negatively-correlated sampling of candidate sets, but "to span value dimensions" isn't stated there.
35. **PP3, "from 10 writers".** ScholaWrite author IDs are project-scoped, not established persons (`SCHOLAWRITE_SOURCE_REVIEW.json`).
36. **WA1, "The 20 October audit found ... worse than uniform for three of four models".** The audit isn't in the repo. The Stage 14 adapter table (`FINAL_ADAPTER_TABLE_20261015.json`) has no uniform contrasts to check it against. The 20% figure is consistent with the selected-option audit (2,510 of 12,196 selected rows), but that audit covered Stage 15 consumers, not the Stage 14 adapters. Cite or file the audit.
37. **P3c, "Its classifier is a RoBERTa-base model".** This can't be verified without search. My unverified recollection is that the released checkpoint is RoBERTa-large in size, which would roughly triple CPU inference cost. Time it in the pilot.
38. **WD2, Primary.** Removed text is disproportionately the tail of the span, so style distance may track tail trimming. Put position in the primary model.
39. **0.5, Defaults.** They specify 200 within-writer permutations, but PP4, WB3, WC3, WC4, E4 and WD1 use writer-label permutations within prompt for reliability nulls, with no count given. State the count.
40. **T5, "noting the assignment mechanism isn't documented".** This can't be verified here: the CoAuthor DOI page returned a client error. The 16 October packet records that the CoAuthor paper describes four GPT-3 decoding settings (`docs/design/stage-15/drive/PACKET.md` line 387). Check the paper before asserting this.
41. **Section 8, final digest timing.** The final digest at 20:00 PST comes before the 22:00 drain, so results landing during the drain miss it (the 18 October packet did the same). Add a short drain addendum.

---

## External facts (item 6), checked only through URLs the draft cites

| Fact in draft | Status | Evidence |
|---|---|---|
| Community Alignment: five countries; negatively-correlated sampling | Confirmed | arXiv 2507.09650 abstract (233,319 comparisons, five countries, negatively-correlated sampling) |
| Community Alignment: 90,256 rows, 3,603 annotators, CC-BY-4.0 | Confirmed (repo) | `DATA_INTAKE_VALIDATION.json` line 1 |
| Community Alignment: median about 26 conversations, more than 2,500 prompts with at least 10 annotations, 44% with explanations, ICLR 2026 | Unverifiable without search | Not on the abstract page; the dataset card URL isn't cited in the draft |
| DICES-350: 123 raters by 350 conversations, paper's 104 | Confirmed (repo) | `DATA_INTAKE_VALIDATION.json` (43,050 rows); `DATA_INTAKE.md` lines 18 to 21 |
| DICES rater demographics | Unverifiable without search | No URL cited |
| ScholaWrite: about 62,000 changes, 5 papers | Confirmed | arXiv 2502.02904 ("nearly 62K text changes", "five computer science preprints") |
| ScholaWrite: 10 writers, two annotators, 15 intentions, agreement 0.71 | Confirmed (repo); metric type ("weighted F1") unverifiable | `FINDINGS.md` line 29112; `SCHOLAWRITE_SOURCE_REVIEW.json`; g177 label list of 15 |
| KLiCKe: 4,992 essays | Consistent with repo | `PACKET_20261017_PUBLIC.md` line 138 |
| KLiCKe: CC BY-NC-ND 3.0 | Unverifiable without search | No URL in the draft |
| SPGC public domain; essays available | Unverifiable without search | No URL in the draft (repo holds SPGC metadata 2018-07-18 per `K_D31_READINESS_20261019.json`) |
| PAN 2019 fan-fiction "open on Zenodo" | Unverifiable without search | No URL |
| ConvoKit pre-2019 subreddit corpora; the Reddit date | Unverifiable without search | No URL |
| IteraTeR classifier is RoBERTa-base | Unverifiable without search | No URL; see minor 37 |
| PERSUADE discourse elements | Unverifiable | DOI resolves to an Assessing Writing article (pii S1075293522000630); page body not retrievable |
| Padmakumar & He arms and user-text finding | Confirmed | arXiv 2309.05196 abstract |
| CoAuthor decoding assignment | Unverifiable | DOI fetch failed (client error) |
| Claude Haiku 5.5 batch prices $0.05 and $0.25 per million | Unverifiable without search; consistent with repo | `PACKET_20261017_PUBLIC.md` line 781; `budget.py` line 85 uses the same rates. "For prompts up to 100,000 tokens" is new and unverifiable |

---

## Coverage note: checked and found correct

- **State table (section 1).**
  - EV1: +0.073 [+0.060, +0.086], reference passes, scoped route wording (`EV1_PAUSES_V1.md` line 11).
  - EV2: +1.38 [0.046 to 3.14, rounds to 0.05], reference passes, route wording (line 53).
  - GEN1: 41.67% against 50.00%, -8.33 [-20.83, 0.00], rhythm 100% in both; per-genre fakes fail and genre-difference references pass; 10 against 12 of 24; landed 2026-10-23T13:53:11 PDT.
  - DR1: interval crosses zero, controls never ran; 3.59, 1.79 and 1.48 sessions on style; rhythm about 1 session.
  - NP1: 1.08 pooled, 0.69 by writer, 429, 292 and 792.
  - EV4: delivered 23 October; Ghost committed it in `ceb9859fa`; ToMpathy's clone lacks it and the ToMpathy draft says uncommitted (EV4 delivery commit `4800d2675` matches the ToMpathy draft).
  - D24 null (-0.0032 [-0.0124, 0.0073]); D30 crossed primary unresolved and paired comparisons null.
  - SDT1 not built; Ghost N17 "passes only within the stipulated synthetic model".
  - P1 at 5,087 against 7,424 MiB (`OPS_LOG.md` line 450).
  - DR1 controls 2,832.06 of 7,200 s charged, projection 31,027.85 s, 200 permutation banks plus one fake bank.
  - P7 and D33 cost-held; P3's blind reference and classifier not built (INDEX line 397).
  - Idle since GEN1, about 40 hours.
- **Section 0.4 arithmetic.**
  - (1 - 0.377778)/44 = 0.014141 against the observed 0.014333.
  - PMAP's rhythm fake mean 0.034111 against chance 1/45; 5 of 6 complete PMAP channels have fake means above chance.
  - Ghost's derivation and its "methods warning" wording (`FOLLOWUP_RESULTS_2026-10-23.md` line 37; exchange note line 3).
- **Rules.**
  - 17 October section 2: rows 2 (N = 4/3/2 slots, 2 threads), 3 (three builders), 9 (single retry), 10 (3 agent-hours plus one 3-hour extension; shared passes 4 hours, 2 attempts, matching P3c's box) and 12 (pilot rule).
  - Errata rules 1, 3, 4, 6 and 7 are described correctly, and rule 4 is indeed outcome-shuffle only with a 0.25-SD flag.
  - S1 to S7 are in section 1 of the 18 October week packet; S6 does say "Wednesday freeze".
- **Pins and tools.** `certified-fit-1` resolves to `5f3ad0a304727fff5e1a6beca592e786ee71b181`. These all exist: `runners/run_bst_gridworld.py`, `results/bst2009_reference/` (Experiment 1 passed at exact-value grade, FINDINGS L119; Experiments 2 and 3 open), `tools/theory_lint.py`, `tools/design_lint.py`, `tools/codex_watch.py`, `.agents/skills/grind/SKILL.md`, `runners/audit_multiplicity.py`, `runners/drive/budget.py`, and the Stage 4 and 5 claim ledgers.
- **Card facts.**
  - Stage 14 adapter rounds use equal-writer half-Brier with a frozen 0.01 margin under writer and crossed intervals, so WA1's plant units and "twice the margin (0.02)" match, and the 2.5% bound for a plant at the margin is right.
  - The 20% selection error matches 2,510 of 12,196 selected rows.
  - P8 extracted decoding settings for all 69,109 suggestions.
  - V2's H1 and H2 are same-session and own-session history.
  - The errata's 2-second burst boundary and immediate/later split exist (errata 2.7).
- **IDs and counts.** Every card ID used anywhere is defined in the draft or is a prior card, Ghost W card or ToMpathy B item. 34 cards plus WB1b make 35; 17 are ready; there are 8 families.
- **Dates and times.** 25 October is a Sunday. GEN1 landed on 23 October, a Friday. These conversions are correct: Wednesday 28 October 12:00 PDT is 19:00Z; Friday 30 October 17:00 PDT is 2026-10-31T00:00Z; Thursday 29 and Saturday 31 October fall on those days; Sunday 1 November 20:00 and 22:00 PST are 2026-11-02T04:00Z and 06:00Z (DST ends that morning); the 22 October talk date is right.
- **Gear 3.** Caps sum to exactly $10.00; forecasts sum to $4.95 ("about $5"); the per-campaign $10 refusal exists in code (`budget.py` line 30).
- **Cross-packet.** Ghost's dates and items match for WB1 (Wednesday 12:00 PDT), W1 and W2 (Thursday 12:00 PDT), W4 (Saturday) and the PP1, E3, WC2 and T4 results. ToMpathy's pin, its EV4 commit item, its identity-badge rule, and its B2, B3, B8, B10 and B15 references all match.
- **Readiness.** All 17 ready cards have inputs recorded in the repo, or covered by a section 4 intake (CA0's paper and encoder, P3c's classifier) or an explicit precondition (WA1). None is blocked outright, but T5 likely lacks support (M9) and PP3's route can't be computed (M7). Private inputs (P2 timelines, NP1 ledger, PMAP session summaries, Stage 14 saved likelihoods) aren't in this clone; their existence is attested only by the committed receipts.
- **Capacity.** Ready-card ceilings total about 26 CPU-hours and the whole tree about 60, far inside N = 4 slots for a week. Builder load is about 100 agent-hours plus follow-ups, feasible with three builders.


---

# Ghost V25 week packet

# Adversarial check: Ghost Scale Sim V25 week packet (draft of 25 October 2026)

Checked: `/home/claude/GHOST_SCALE_V25_WEEK_PACKET_2026-10-25.md` (6,840 words, 661 lines, mtime 09:29).
Repository: `/home/claude/emotiveautomaton/ghost-scale-sim` at `8165fb817` (committed 2026-10-23 13:28 PDT), read only; results read with `git show HEAD:`.
Cross-packet: Sounding Line draft (mtime 09:29), ToMpathy draft (re-read after it changed on disk at 10:02 and again at 10:16; line numbers below are from the 10:16 revision; its items are now TE1 to TE9), Sounding Line repo at `8779df833`.
Line numbers below refer to the draft unless a path is given. "Draft L42" means line 42 of the Ghost draft.

Method notes, stated plainly:
- No simulator was run. For W2 I wrote my own small calculation of the card exactly as specified (scripts in `/tmp/claude-0/-home-claude/d83dcd99-5b90-5a62-a6cc-2bccc8ccc1ed/scratchpad/chk/`, files `w2_ident.py`, `w2_curve.py`, `w2_readout.py`). Assumptions: one record is one transition, the state starts at zero, 3 replicates per hypothesis for the posterior curves, 20 per hypothesis at stationarity for the readout.
- Citations were checked only through doi.org links, the redirect each DOI itself returned, doi.org handle records, and URLs printed in the draft. Two fetch attempts strayed outside that rule (a psycnet doiLanding URL and a royalsocietypublishing.org URL that I built by hand); both were refused by the sites and returned nothing. No personal identifier was sent anywhere.

Severity key: **major** = wrong fact, broken convention the agent would trip on, infeasible or unpooled budget, or a design that cannot answer its question. **minor** = wording, consistency, polish.

---

## Major findings

### M1. The N16 background lane rests on two false premises and lacks a stop rule (major)

**Location.** Section 0.2: "Its confirmation needs CPU, not builder time, and the CPU is otherwise idle"; "One worker, at the lowest priority"; Section 8: "N16 in the background needing no builder time"; Section 5, Mon 26: "N16's confirmation starts in the background lane".

**What is wrong.**
1. *Builder time.* No production path exists. The pilot runner hardcodes a four-block pilot and the V24 protocol says it never admits production. The repo's own status table lists frozen production order, thresholds, power and cost calibration, and an uncertainty assessment as unbuilt. Checkpoint and resume at block boundaries, yielding the slot to W studies, and a sequential e-value ledger over about 260 blocks are new engineering. Section 1 of the draft itself says "Production | Nothing prepared".
2. *Idle CPU.* The concurrent Sounding Line packet runs a counted CPU lease and a never-idle rule on the same host. Sounding Line's records show 3 counted slots with one further slot reserved for the ToMpathy demo. That fits either 8 to 11 logical processors (N = 3) or at least 12 with one of four held back; I could not pin the exact count. Either way, Sounding Line can fill 6 to 8 threads all week under its own rule, the demo slot takes more, and Ghost adds two workers: the host is at or near saturation. A lowest-priority worker gets only leftover cycles, so 64 CPU-hours inside 159 wall-hours (2026-10-26T15:00Z to 2026-11-02T06:00Z) is not assured.
3. *Priority convention.* "Lowest priority" departs from the repo's below-normal rule; the V24 admission code rejects any other priority, so a contract modelled on it would refuse the plan.
4. *No drain rule.* The only stop rule is a CPU projection above 64 hours. Nothing says what happens if wall-clock throughput means the run cannot finish by the drain, and "never killed mid-block" needs an explicit last-block start time.

**Evidence.**
- `runners/run_v24_pilot.py:114`: `plan=dict(kind='pilot',family='N16',identity='v24-n16-pilot-1',blocks=4,...,cpu_cap_seconds=5400,wall_cap_seconds=14400`.
- `docs/versions/v24-powered-readers/PROTOCOL.md:19`: "The pilot runner does not admit production at any time."
- `docs/versions/v24-powered-readers/IMPLEMENTATION_STATUS.md:30-32`: remaining items "Frozen production order, thresholds, power and cost calibration"; "Separately freeze any powered design"; "Separately frozen powered design and uncertainty assessment".
- `results/v24/CURRENT_STATUS.json` (`git show HEAD:`), `next_eligible_card`: "N1, T4, isolated dependency work and powered production designs remain separate unprepared scope."
- `AGENTS.md:49-50`: "N1, T4, dependency isolation and powered promotion designs retain their explicit unprepared scope."
- Sounding Line draft L33: "N = 4 slots with at least 12 logical processors, 3 with 8 to 11, 2 below that; at most 2 numerical threads per worker". Sounding Line draft L55-59: "Keep at least two ready cards per CPU slot ... Any idle hour while commissioned work remains is a defect". SL repo `results/phase_2_4_stage_15/DRIVE/WEEK_RUNTIME_20261018.json`: `"counted_slots":3,...,"reserved_demo_slot":true`. SL repo `docs/design/stage-15/drive/WEEK_REVIEW_20261018.md:63-64`: "Reserve one CPU slot conservatively while the handoff is resolved".
- `ghostscale/validation/soundingline/v24/contract.py:35-36`: `if plan.get('numerical_threads')!=1 or plan.get('priority')!='below-normal': raise ValueError(...)`.
- Budget arithmetic that does hold: measured pilot cost 2,182.7 CPU-s per 4 blocks (`N16_PILOT_REPORT.md:49-52`), so 260 blocks is 39.4 CPU-hours; 1.5 times that is 59.1, under 64. With the README's 53.68-hour forecast the same margin is 80.5, over 64.

**Suggested fix.** Say that N16 production needs a bounded build: a production runner with block checkpoints and resume, slot yielding, and the e-value ledger, plus the freeze of order, alpha and the e-LOND gamma, with its own builder-time allowance and a start condition ("starts after its runner passes controls and replay", not "Monday 08:00"). Run the worker at below-normal priority, matching the repo rule, and let the scheduler yield at block boundaries rather than relying on OS priority. Add a throughput rule: at the first checkpoint after 24 wall-hours, project completion from measured CPU-seconds per wall-hour; if completion falls after the drain, keep running but report the e-value at the last complete block before the drain as the stopping time, which the predictable-betting design allows. Name the last block start time (for example drain minus twice the measured wall time per block). Name the production contract file and its window end.

---

### M2. The standing amendments create spending with no pool, can recurse, and silently reverse AGENTS.md rules (major)

**Location.** Section 0.1 ceilings table and "32 CPU-hours for W1 to W13, plus 6 hours protected"; Section 0.3 A ("Keep at least two prepared packets queued"), B ("admits a healing packet with its own reservation"), C ("register up to three follow-up packets ... capped at half its parent's family ceiling"); Section 0.5 ("shed in the card's order").

**What is wrong.**
1. The thirteen ceilings sum to exactly 32 (4+2+4+3+3+2+3+2+1+2+2+2+2). Follow-ups and healing packets therefore have no pool. First-generation follow-ups alone can claim up to 3 x 0.5 x 32 = 48 CPU-hours; healing packets are uncapped in hours.
2. Nothing stops follow-ups from spawning follow-ups. Each follow-up is a verified result, so C fires again, and the cap stays at half the family ceiling at every generation, with no decay. With A ("never idle while commissioned work remains") the queue only empties when the budget does.
3. Section 0.5 says "shed in the card's order", but W6, W7, W8, W9, W10, W11, W12 and W13 have no shed order, so an over-ceiling projection on those cards goes straight to the 1.5x allowance and then to trigger 1.
4. "If the projection passes the family ceiling" does not say whether the projection is the scaled measured cost or the 1.5x reservation.
5. The contract is to hold only `probe` and `study` kinds, yet the packet charges protocols, engineering fixtures, follow-ups and healing packets to families. V24 needed a separate `preparation` kind and a 2-hour preparation allowance for exactly this.
6. AGENTS.md says an idle machine is a state to report, and it lists the continuous-queue loop as deliberately not carried over. V21's standing rule allows one bounded repair per family. AGENTS.md also treats failures as urgent events. Amendments A, B and C reverse or change all three without naming the text they supersede, while the packet says "They keep Ghost's integrity rules". "Preparing the next commissioned packet comes before acknowledging any event" can delay a failure acknowledgement.

**Evidence.** Draft L29-37 (ceilings); `AGENTS.md:10-11` ("An idle machine is a state to report, not an instruction to invent work"); `AGENTS.md:865-871` ("The continuous-queue loop ... That is still not carried over ... the correct response to an idle machine here is to report state, not to invent work"); `AGENTS.md:271` ("with one bounded repair per family"); `AGENTS.md:47-48`; `ghostscale/validation/soundingline/v24/contract.py:21` (`preparation_seconds=2*3600`); `runners/run_v24_pilot.py:128` (`kind='preparation'` accounting).

**Suggested fix.** Add a separate follow-up and healing pool to the V25 contract (for example 6 CPU-hours, drawn only after a card's own primary is verified), and state that follow-ups and healing packets never displace this packet's cards. Limit follow-ups to one generation: a follow-up does not register follow-ups. Give W6 to W13 shed orders, or say "these cards have no sheddable factors; an over-ceiling projection goes to the 1.5x allowance". Define the projection as the scaled measured cost and the reservation as 1.5 times it. Add `preparation`, `followup` and `healing` kinds to the contract with their pools. In the AGENTS.md amendment, quote the three passages it supersedes (lines 10-11, 865-871 and 271) and say failure events are acknowledged first.

---

### M3. Known-answer checks: several are not deterministic or not computable, two cards have none, and amendment B.4 turns instrument failures into "findings" (major)

**Location.** Every card's "Known-answer check"; Section 0.3 B.4: "A scientific failure (a failed known-answer check, an alias where none was expected) is a finding, not an engineering failure; it is reported, not healed."

**What is wrong.** Checks that can fail by chance, cannot be evaluated as written, or are false under the card's own model:
- **W1 "Consistency"**: "rises from 8 to 128 to 512 records in every block" is a per-block path property of random data. It can fail by chance, and two saturated posteriors at 1.0 in float64 do not "rise". It also contradicts "No fixed bar is set".
- **W2**: "A disturbance on the controlled perception is cancelled to within noise". Under the card's dynamics the closed-loop coefficient is 0.9 minus g, so with g = 0.5 a +2 disturbance leaves 0.8 after one step and 0.32 after two, about three noise standard deviations at sigma = 0.25. For p = x1 + x2, a disturbance on x1 is cancelled in the sum but not in x1 (x1's residual is (0.9 - g)^k + 0.9^k). There is no horizon or tolerance.
- **W3**: "strategies 1, 3 and 4 approach zero regret as records grow, with zero capture". Strategy 3's limit depends on an unspecified reliability-mixing rule; unless its weight goes to 1, regret and capture stay nonzero. "Approach as records grow" has no finite pass rule at 8, 32 and 128 records.
- **W7**: true only if the habit distribution puts zero mass on every vetoed type. Suppose instead it means "no violation happened in this sample", and a replaced unit is redrawn from the habit distribution over allowed types (the card does not say). Then under (a) the final-text likelihood is habit(t)/Z_G, which favours goal subsets with more vetoes, while under (b) all consistent subsets tie. That is the opposite of "(b) adds nothing".
- **W8**: "the adaptive reader's drift posterior concentrates on zero" has no criterion, and separating drift 0 from 0.02 needs many records. "Whole-history reader is optimal" holds in expectation, not per block.
- **W9**: "type inference matches counting" when the exploiter is absent. A library of {benevolent, mixed} does not reproduce a beta-binomial over a rate.
- **W11**: "With equal care, full contact and q = 0, the groups converge". Full contact is not in the grid (c is 0.1 or 0.5), inference noise keeps agents moving, and there is no tolerance.
- **W12**: "a sacred value and a heavy finite end above that quantity's price tie exactly" holds only if both refuse with the same probability, but the choice rule is unspecified. A Boltzmann end type refuses with probability below 1 while lexical refusal is certain. "Without the affect signal, habit and end tie under devaluation" fails because the end type loses honour's instrumental value at devaluation and so drops partly, while habit persists fully.
- **W4 and W5** have no known-answer check at all. W4's null set calibrates a threshold to 5% by construction and cannot fail; W5's "true library" row has zero loss by definition.

B.4 makes this worse. In this repo a failed known-answer control is an instrument failure that blocks acceptance, not a result about the mechanism. Under B.4, a reader bug, or a chance failure of one of the stochastic checks above, would be published as a scientific finding and never repaired.

**Evidence.** `AGENTS.md:599-606` ("Validate the ruler before the signal ... Every measure ships with a null that can fail it, written before the run"); `docs/versions/v24-powered-readers/PROTOCOL.md:96-100` ("Before data, run N16's known-answer controls ... Any failure retains the failed attempt and prevents a scientific acceptance"); `PROTOCOL.md:20-22` (admission requires controls); draft L201-204, L240, L350, L307, L415, L474, L549, L442-444.

**Suggested fix.** Rewrite each check as an exact statement about likelihoods or noise-free responses, with a tolerance:
- W1: expected posterior mass on truth, computed exactly over the record distribution, is non-decreasing; report per-block values without a bar.
- W2: in the noise-free system the controlled perception's deviation follows (0.9 - g)^k and an uncontrolled variable's follows 0.9^k, within 1e-12.
- W3: specify the mixing rule and check that strategy 1's and strategy 4's limiting policies equal the oracle's exactly.
- W7: build the check with habit mass zero on vetoed types.
- W8: with drift and hazard fixed at zero the adaptive reader reproduces the whole-history posterior within 1e-12.
- W9: a stake-independent rate library equal to the counting prior reproduces counting within 1e-12.
- W11: with noise-free inference and c = 1, distance falls below a stated tolerance by a stated round.
- W12: fix the choice rule, then state which pairs tie.
- W4: add a placebo with no deviant makers in which estimated-population and individual detection must agree within a stated band.
- W5: add a check where the "wrong" library is a relabelling of the true one and the loss is exactly zero.

Change B.4 to read: a failed known-answer check is an instrument failure; it is retained, diagnosed and healed under B; only a result that contradicts a substantive expectation outside the known-answer set is a finding.

---

### M4. Most primaries cannot come out against their stated direction; W13 is unfalsifiable as designed (major)

**Location.** "Direction: positive" in W3, W6, W7, W8, W9, W10, W11, W12 and W13; W13 "Primary. Type log-score gain from 4 shifted-environment records over 4 more training records"; W13 known-answer check "homeostatic and proxy agents tie exactly".

**What is wrong.**
- *Information arguments.* For a correctly specified exact reader and any fixed true hypothesis h, the expected log-score gain from extra observations y is KL(p(y|h) || p(y|data)), which is never negative. That fixes the sign of:
  - W6 (reader 3 adds frustration signals to reader 2's data);
  - W7 ((b) refines (a));
  - W8 (the adaptive reader is Bayes for the generator when the generator lies in its grid and the comparison window is fixed across settings);
  - W13 (shifted records have positive KL; training records have exactly zero type information by the card's own known-answer check).
- *Construction.* W3, W9, W10 and W11 fix the sign by construction, as Section 8 concedes for W3, W10 and W11. W12's type definitions fix it too (see M9).
- Only W1, W2 and W4 can come out against their direction, and W5 is descriptive.

A "positive" verdict on the others is uninformative, and per-block negatives would only be noise.

*W13 specifically.* The comparison is (KL from 4 shifted records) minus 0. It is positive whenever any decorrelation changes any type's choices, so it can fail only through a bug or a degenerate shift. It does not test "persistence at the top" at all, because the simulator assigns the agent's type.

**Evidence.** Draft L573-579; L266, L300, L404, L466, L378, L543, L435; Section 8, L629-630.

**Suggested fix.** Replace these directional primaries with magnitude or records-needed estimands that have a stated minimum meaningful size (for example "records needed to reach 1 nat of type evidence", or "gain per natural block in nats"). Move the falsifiable content to the misspecified arms (W6 temperament and wrong kappa, W8 wrong hazard, W3 omission). For W13, add a homeostatic type that treats the cue as Bayesian evidence of restoration and learns the decorrelation online. Early shifted records then alias it with the proxy type, and the question "how many shifted records until a persistence optimizer that uses cues can be told from a proxy optimizer" can come out either way. Report the result as a design for real data, not as a test of the hypothesis.

---

### M5. W2: the quantity of interest is identified passively and is saturated by 32 records, so the primary measures almost nothing (major)

**Location.** W2: "Observed: x at every step. The actions stay hidden ... With actions observed and noise this small, the reader saturates within four records"; "Primary. After 32 natural records, the true (perception, reference) log-score gain from 4 designed disturbances over 4 more natural records"; "Shed order: 1. the sigma1 = sigma2 = 1 cell".

**What is wrong.** Hiding the actions hides little. The reader is given the open-loop plant (0.9 decay), the gain grid, the action noise and both sigmas, and it sees x at every step. So it recovers a + d from x(t+1) minus 0.9x(t), and the closed-loop coefficient (0.9 - g) and intercept g·r identify gain, reference and perception directly. In my calculation of the card as specified, the posterior mass on the true (perception, reference) after 32 natural records was:

| sigma1, sigma2 | median mass | share above 0.99 | mean gain, designed minus natural (nats) |
|---|---:|---:|---:|
| 0.25, 0.25 | 1.000 | 0.94 | +0.006 |
| 0.25, 1 | 1.000 | 0.82 | -0.004 |
| 1, 0.25 | 1.000 | 0.77 | +0.004 |
| 1, 1 | 0.964 (0.945 in a second run) | 0.30 | +0.002 |

The posterior is already above 0.99 in most cases by 16 records. The informative range is 2 to 8 records, and the sigma1 = sigma2 = 1 cell, the only one not saturated at 32, is the first one shed. The test for the controlled variable earns its keep when the open-loop dynamics are unknown; this design supplies them, which is the same kind of privilege as the V24 pilot's "supplied policies". The passive variance readout is the informative output: at 32 stationary records it names the controlled perception 67 to 92% of the time, worst where the uncontrolled variable has sigma = 0.25, as the draft predicts. But it too divides by the known open-loop variance, which Sounding Line's WC4 does not have. So W2's failure rate is a lower bound for WC4.

**Evidence.** Scratch calculations `w2_ident.py`, `w2_curve.py`, `w2_readout.py` (paths in method notes). Draft L218-246. V24 limitation: `FOLLOWUP_RESULTS_2026-10-23.md:49` ("Disturbance classifies supplied policies; it does not reconstruct an unknown controlled variable"). Sounding Line draft L421 (WC4 normalizes by the population's within-writer variance, not a known open-loop variance).

**Suggested fix.** Choose one of two routes.
- (a) Make the open-loop decay (for example {0.8, 0.9, 0.95}) and the disturbance variances unknown reader hypotheses, so passive data no longer pin the controller and designed disturbances can matter. Keep the primary at 32 records.
- (b) Keep the plant known and move the primary to 4 and 8 natural records.

Either way, take the sigma1 = sigma2 = 1 cell out of the shed order, define a record as one transition, and state the initial state. Route the readout's failure rate to WC4 labelled "with the open-loop variance known; a lower bound on failure without it". Fix the known-answer check as in M3.

---

### M6. W6 cannot test whether emotion-like signatures reveal wants, and reader 4 does not implement an unlogged trigger (major)

**Location.** W6: "a frustration signal fires with probability 1 - exp(-kappa · w·e_k)"; readers 1 to 4; "reader 4: choices plus frustration signals, with the blocked piece unobserved"; "how many natural blocks match one designed satiation probe from W1"; Section 6 lead question "which intervention or signature separates them (W1, W6)".

**What is wrong.**
1. The generator wires frustration to the blocked piece's value under the true ends, and the base reader is given that link. The study can measure how much an assumed-valid signature adds, but it cannot come out against "signatures reveal wants". The temperament variant adds noise but keeps the link. There is no rival generator in which frustration tracks something else, such as a blocked habit, a violated expectation or effort.
2. Because the signature is a function of w·e_k, the same quantity that drives choice, it cannot separate any pair of hypotheses whose values agree on every available piece. That is exactly W1's exact-tie class (two ends sharing every available piece), and the card's own known-answer check says so. Frustration can break only level-shifted aliases (choices are invariant to adding a constant within a situation) and confusions between habit or beta and weights. The lead question in Section 6 therefore cannot get the answer it implies for the alias class W1 names.
3. A block always hits the chosen piece, and the chosen piece is in the choice record. So "the blocked piece unobserved" is impossible. In the base model a frustration event implies a block, so reader 4 differs from reader 3 only on non-frustrated blocks. Reader 4 versus 3 measures the value of logging block occurrence, not the cost of an unlogged trigger.
4. "Block" here means an outcome blocked after choice. W1's "block" means a piece removed before choice, and ToMpathy TE6 and TE7 use both senses.

**Evidence.** Draft L253-275; W1 exact-tie check L202; ToMpathy draft (10:16 revision) L214 ("a natural block in the record") and L228 ("Block ... If this way were closed"); Sounding Line draft L446-448 (the research pass supports only the weak form when the trigger is known).

**Suggested fix.** Add a rival generator in which frustration fires on blocked habit pieces and on expectation violations regardless of value, and give the reader both generators, so it must infer which link holds. Make reader 4 a real unlogged trigger: report frustration at the session level, or with a lag of one or two records, so the reader cannot tell which piece was blocked. Restate the lead question as "which aliases a value-linked signature can break (level-shifted, habit) and which it cannot (shared-piece)". Rename W6's event to "outcome block" or "frustrated outcome".

---

### M7. W8: the U-shape prediction only partly follows, and the card cannot show it as specified (major)

**Location.** W8 "Prediction to test": "With the correct change model, the exact reader's error falls steadily as history grows. Static and windowed readers show a U-shape over window length. The U appears for the exact reader only when its hazard is wrong."

**What is wrong.**
1. For static and windowed readers under drift, a U over window length does follow (bias against variance). But only windows 8 and 32 plus the whole history are run, three points, so an interior minimum will not appear in settings whose optimum lies below 8 or between 32 and the full length.
2. The exact reader has no window, so "U over window length" is undefined for it. The analogue is history length.
3. With the correct model, the exact reader's expected error is non-increasing in history length, because conditioning on more data cannot raise expected conditional entropy. Under drift it plateaus at a volatility floor: it does not "fall steadily".
4. The U for the exact reader appears only when its assumed hazard or drift is too low. An over-estimated hazard discounts old data too fast and gives a flat, worse curve with no U. If the "wrong hazard" arm is set high, the card will report "no U" and seem to refute a correct prediction.
5. The primary's history length ("at the last record") is not given.
6. A "local linear trend" on a step-1/4 simplex grid is ill-defined: one step moves a quarter of the weight.

**Evidence.** Draft L392-415. Prior work the card should cite: `docs/versions/v21-supporting-mechanisms/DRIFT_REPORT.md:7` ("Static inference assumes no change; fast and slow filters reset all roles with hazards 1/8 and 1/64"). Sounding Line T4 states the weaker, correct form, "more history never makes the current estimate worse" (Sounding Line draft L609).

**Suggested fix.** Use windows 4, 8, 16, 32, 64 and 128 and the whole history. Make history length (for example 32, 128 and 512) a factor for every reader, including the exact one. Run the wrong-hazard arm at half and at twice the true hazard. Restate the prediction: "with the correct model, error is non-increasing in history and flattens at a floor set by volatility; a U over history appears when the reader under-estimates volatility; over-estimation gives a flat curve at a worse level". Fix the primary's history length. Define the trend model on a finer grid (step 0.1) or as a latent continuous slope projected onto the grid.

---

### M8. W10's filters and its repetition arm are settled by construction, so the card cannot say what protects (major)

**Location.** W10: "habit: choice propensities that grow with every production of a piece, regardless of belief"; "or merely shows it N times (repetition)"; "declining to model the source ... affects the explicit layer only"; "the dose-response shape across N, which Sounding Line's T3 can compare against"; Pre-mortem: "The useful outputs are the dose-response shape and which filters protect".

**What is wrong.**
1. Under the stated habit rule, showing a piece without producing it never changes the habit layer, so the repetition arm gives zero absorption by definition. That contradicts the card's own "Why" (repetition until it becomes the default autocomplete).
2. Filter 4 acts only on the explicit layer, so by construction it cannot touch habitual absorption. The curator's "filtering works by declining to model someone" is defined to fail here.
3. Filter 2 halves the increment, so it halves absorption by definition.
4. The dose-response shape is whatever growth rule the agent picks, and the rule (linear, saturating, normalized) is unspecified.

So neither of the pre-mortem's "useful outputs" is an output. Sounding Line's T3 reports "dismissed minus placebo (exposure alone)"; W10's prediction for that contrast would be an artifact of the rule.

**Evidence.** Draft L364-386; Sounding Line draft L594-596 (T3's dose-response, accepted minus dismissed, dismissed minus placebo).

**Suggested fix.**
- Give the habit layer an exposure term with its own weight (for example "propensity grows by eta for each production and by lambda·eta for each attended exposure"), and cross lambda over {0, 0.25, 1} so repetition can matter or not.
- Let filter 4 act on what the learner attends to: declining to model the source reduces attended exposures, and therefore the habit increment, through lambda. It can then help or not.
- Declare two or three growth rules (linear, saturating and normalized) and report the dose-response under each, so the shape is not one choice.
- Label every W10 output "under the stated habit rule".

---

### M9. W12's markers are its type definitions, and its primary repeats V23 N4d (major)

**Location.** W12 type list (instrumental, habit, end, sacred); "Insensitivity to quantity is the sacred-value marker"; "The research pass finds only three markers separate ends from means ... Test that claim here"; known-answer checks.

**What is wrong.**
1. Each type is defined by the marker meant to diagnose it: sacred is lexical refusal at any quantity, habit is persistence after devaluation without affect, and end is own weight plus own affect. "Which observations separate which types" is therefore read off the definitions, and "Test that claim here" cannot fail. The end and instrumental types have identical trade-off behaviour before devaluation by design, so "size and price markers can't separate them" is assumed, not found.
2. The primary, varied quantities against a single quantity for sacred against heavy finite, is V23 N4d's closed result: fixed stakes alias the weighted and lexicographic rules, and varying stakes break the alias.
3. The sacred type's affect, the quantity range relative to the weight grid, and the choice noise are unspecified; the second known-answer check is not exact (see M3).

**Evidence.** Draft L421-444; `docs/versions/v23-research-division/N4D_REPORT.md:28-30` ("Fixed stakes favoring goal one alias the weighted and goal-one lexicographic rules; varying stakes break that alias"); `docs/versions/v23-research-division/FINAL_REPORT.md:21`; V23 N11 devaluation probes `N11_REPORT.md:3`.

**Suggested fix.**
- Generate types from mechanisms rather than markers. For example, use an agent with terminal and instrumental value components, a model-free habit cache that can carry affect (habit disruption distress), and a sacred type implemented as a very large finite weight plus taboo-trade aversion. Then ask which observations separate them, at quantity ranges set before data.
- Cite N4d. Make the primary the part N4d did not test: whether devaluation, substitution and affect separate end from habit from instrumental when habits can also carry affect.
- Specify the choice rule with a lapse rate so lexical refusal does not create probability-zero events.

---

### M10. W4's null set is matched across readers but not to the people it must stand for (major)

**Location.** W4: "A null set. Per world and alpha, 256 extra makers placed exactly at mu. They set thresholds only"; "Matched false detection ... 5% of the null set is flagged"; "estimated population: the average of the other 63 makers' individual posteriors"; route "Sounding Line's CA1 and CA2 compare it with real annotators".

**What is wrong.**
1. Nulls sit exactly at the population mean, the least deviant point possible. The population's non-deviant makers (deviation under 0.2) are spread around mu and will be flagged more often than the null. So "5% false detection" is not the operational false-alarm rate for non-deviant people, which is what a records-needed curve compared with real annotators needs. Real annotators are never exactly at their country mean.
2. Population makers get a leave-one-out prior from 63 others; null makers, being outside the 64, get all 64.
3. The flag rule across three ends and two directions (six posterior probabilities) and the definition of "deviation of at least 0.2" (max over ends?) are unspecified, and the 5% calibration depends on both.
4. There is no failable control (see M3).

**Evidence.** Draft L478-506; Sounding Line draft L508 (CA1 "gives a records-needed curve") and L512-515 (CA2).

**Suggested fix.**
- Calibrate thresholds on held-out population makers whose largest deviation is below 0.1, drawn from the same Dirichlet prior. Keep the exact-mu set as a second, reported null.
- Give null makers a leave-one-out prior from a random 63 of the 64.
- Define deviation as the largest absolute deviation over ends, and the flag as the largest of the six posterior probabilities against one threshold.
- Report both the matched rate and the rate among near-mean population makers.

---

### M11. The claim ledger does not match ToMpathy's lookup or Ghost's own record conventions (major)

**Location.** Section 0.3 D: "`docs/versions/v25-pieces-and-ends/CLAIMS.json`, one row per reportable claim" with eight listed fields.

**What is wrong.**
1. ToMpathy's standing amendment D and its new `claims` list read each companion row's id, public wording and control status. Ghost's field list has no id field and no control status. Sounding Line's ledger has both.
2. ToMpathy expects ledger rows for Ghost's V23 R4, N5 and N7, but Ghost's D has no backfill instruction (Sounding Line's has one).
3. D is "permanent" but its file lives in a version folder, so V26 has nowhere defined to put rows.
4. AGENTS.md already names `docs/theory/READING_INTENT.md` as the claim store, and V21 and V22 keep `WARRANT_LEDGER.json`. AGENTS.md warns that two overlapping conventions are worse than one.
5. AGENTS.md requires every result to say whether it is about a method or a mechanism; the ledger has no such field.

**Evidence.** ToMpathy draft (10:16 revision) L58-59 ("quotes the companion repository's claim-ledger row: its id, public wording and control status"; "Ghost's R4, N5 and N7 from V23 move to ledger lookups") and L103 (a `claims` list, "each entry `{ledgerId, wording, controlStatus, source}`"); Sounding Line draft L84-97; `AGENTS.md:656` (READING_INTENT "the hypothesis store"), `AGENTS.md:647`, `AGENTS.md:872-875`; `docs/versions/v22-mechanism-tests/WARRANT_LEDGER.json` (rows with id, status, finding, report).

**Suggested fix.**
- Put the ledger at a version-independent path (for example `docs/theory/CLAIMS.json`) and say that READING_INTENT.md lines cite its ids.
- Add the fields: id (format `G-<version>-<card>-<n>`), control status (passes, biased reference, invalid, untested), and method or mechanism.
- Backfill at handoff the rows ToMpathy names (V23 R4, N5, N7, N16) and every claim in Section 1's tables, with W0's correction as the first changed row.

---

### M12. "Every decision is made here" is not true for W3 and W7 to W13; the agent has no authority to fill the gaps (major)

**Location.** Header: "Every decision is made here. Return to the curator only on the triggers"; Section 0.4: the probe is admitted on "a complete card".

**What is wrong.** Cards cannot be complete without choices the packet does not make:
- W3: the eight candidate libraries; the reliability-mixing rule.
- W7: the replacement rule; the habit grid; units per plan (4 x 4 = 16, yet the primary is "at 32 units").
- W8: history length; slope grid; trend model on the grid; drift and hazard grids.
- W9: epsilon; stake levels; the "mixed" type; the network model and its "shared feature".
- W10: the habit growth rule; the useful pieces whose learning cost is measured.
- W11: within-group care; initial weights; stereotype value; update rule.
- W12: weight grid; quantity range; choice noise; sacred affect.
- W13: the four decorrelations; bounds; choice rule.
- W1: the "switch" situation.
- W5: the split mapping and "uniform effects".

None of these is a trigger, so the agent must either stall or invent settings. Its operating rules discourage inventing ("no undeclared model settings"; "it never retries or invents studies"). Last time this came up the owner had to authorize analyst choices explicitly.

**Evidence.** `AGENTS.md:91-100` ("the owner authorizes reasonable analyst choices ... New choices are provisional, not curator theory claims"); `AGENTS.md:37-38` ("it never retries or invents studies"); `AGENTS.md:299` ("No ... undeclared model settings"); draft L285, L298, L300.

**Suggested fix.** Add one sentence to Section 0.4: "Where a card leaves a modelling choice open, the agent chooses, declares it in the card's protocol before any draw, marks it provisional, and lists it in the daily line; this is not a trigger." Fix W7's unit count (8 units per section, or two plans per record set).

---

### M13. Section 1 misstates the needs-and-drives finding (major, a wrong fact about prior results)

**Location.** Section 1, Needs and drives row: "The need behind a drive is readable only where consequences or satiation vary".

**What is wrong.** In the saved cells the need is readable whenever the actions' public consequences differ by need, with no satiation and no consequence swap. Setting 1 (no satiation, no swap, informative) gives 100% tie-credit accuracy for all four mechanisms. Satiation alone never made it readable: settings 4 and 8 (satiation, uninformative) stay at the 25% alias. The repo's own wording names action consequences only.

**Evidence.** `results/v24/followups-20261023/NEEDS_DRIVES_RESULT.json` at prefix 64: settings 0, 2, 4, 6, 8 and 10 give 0.25 for every mechanism; setting 1 gives 1.0, 1.0, 1.0, 1.0. `ghostscale/validation/soundingline/v24/needs_drives.py:17-20` (settings = satiation x swap x informative; index 1 is satiation "none", swap False, informative True). `FOLLOWUP_RESULTS_2026-10-23.md:21` ("when the action consequences supply no distinguishing information").

**Suggested fix.** Write: "readable wherever the actions' public consequences differ by need (98.18% in those cells); exactly aliased where they do not (25% tie credit); satiation was not needed for identification in this miniature". Then check whether the bearing on W1's satiation probe still holds.

---

## Minor findings

m1. **Header cross-reference.** "Return to the curator only on the triggers in section 8" (L3); the triggers are Section 7 and Section 8 is the pre-mortem. Fix: "section 7".

m2. **As-of date.** Section 1 is titled "State on 25 October (`8165fb817`)", but that commit is from 23 October 13:28 PDT and `results/v24/CURRENT_STATUS.json` is stamped 2026-10-23T20:16Z. Charges after that time are not included. Fix: "as of 23 October, 13:28 PDT (`8165fb817`)".

m3. **"314 CPU-seconds in all".** The repo says 314.406250 CPU-seconds "across their original/replay/review parents. This excludes separately charged preparation, monitoring and landing checks" (`FOLLOWUP_RESULTS_2026-10-23.md:47`). Fix: "314 CPU-seconds of execution, replay and review".

m4. **Gallery row omits the matched reference.** It drops the matched within-context reference (6.67%), which is above the 5.76% context-only accuracy (`FOLLOWUP_RESULTS:3`; saved cell: accuracy 0.057639, within-group reference 0.066667). Fix: add "against a matched within-context reference of 6.67%".

m5. **Reader history.** "as in versions 13 to 24": V13 and V14 also ran PyMDP readers (`docs/versions/v13-common-ground/RESULTS.md:108-115`), and V18.3 trained recurrent readers. Fix: "like the exact readers used in versions 13 to 24".

m6. **Qualifier wording.** "constructed, architecture untested" differs from the AGENTS.md hard-rule wording "miniature [em dash] architecture untested" (`AGENTS.md:625-629`); V24 writes "miniatures, architecture untested" (`FOLLOWUP_RESULTS:49`). ToMpathy TE6 copies Ghost's new wording, so either amend AGENTS.md explicitly or use "miniature, architecture untested" in Ghost and ToMpathy.

m7. **Source of the 260-block sizing.** "Freeze them from the pilot's provisional sizing (about 260 blocks)": the 260 comes from the retained V23 design calibration (`results/v24/preparation/N16_DESIGN_CALIBRATION.json`: `forecast.independent_blocks` 260, `assumed_alpha` 0.1, `assumed_first_gamma` 0.5, log threshold log 20; limitation "The assumed first-family e-LOND threshold is not a frozen V24 confirmation order"). Fix: name that file and say the freeze must fix alpha and gamma.

m8. **"Production conditions".** "admitted under the protocol's production conditions": the protocol has one admission rule (`PROTOCOL.md:20-22`). Production also needs the frozen order and thresholds and the power and uncertainty items (see M1). Name the production contract file.

m9. **W7 route overstates.** "(b) positive: ToMpathy's current-attention marks carry goal evidence" overstates what a constructed result licenses. ToMpathy keeps timeline entries "untested" (ToMpathy L188) and quotes constructed witnesses as such (TE6). Fix: "may cite W7 as constructed-world support".

m10. **Effect sizes do not convert.** W6 and W7 promise "expected effect sizes and record counts" to E3, PP2 and PP4, whose estimands differ in kind (identification-accuracy difference, hesitation slope, split-half reliability; Sounding Line draft L256, L284, L454). Log-score gains in nats do not convert. Fix: route which conditions carry information and records needed, not effect sizes.

m11. **T3 description.** "Sounding Line's T3 tests capture by accepted AI text": T3's exposure is suggestions she was shown, with accepted minus dismissed as a secondary (Sounding Line draft L589-596). Fix: "capture by suggestions she saw".

m12. **W12 unrouted.** W12 has no Route and is missing from Section 4, but ToMpathy now receives "W12's result" for TE7's fourth question (ToMpathy L230, L260). Add a ToMpathy row.

m13. **Sounding Line receiving list.** It omits W8 (for T4) and W10 (for T3) and says "No card waits on them" (Sounding Line draft L822), while W8 and W10 say T4 and T3 "can" use them. Align: either SL lists them as digest reading, or Ghost drops the implied use.

m14. **Delivery mechanics.** "ToMpathy, via `docs/exchange`" does not say whose folder. Sounding Line's packet explicitly approves aggregate copies into recipients' folders (Sounding Line draft L824); Ghost's has no such approval. "The same" also sends W2, W8 and W10 to ToMpathy, which has no slot for them. State the folder and the approval.

m15. **UTC times.** W2's route and W5's input time omit UTC while the others give it (12:00 PDT is 19:00Z).

m16. **ToMpathy item ids.** ToMpathy's items are now TE1 to TE9, renamed from E1 to E9 in today's revisions to avoid clashing with Sounding Line's E3 and E4. Ghost's draft cites no ToMpathy item ids, so nothing breaks, but covering notes should say TE6 and TE7.

m17. **W1 prior work.** "Habit against end" via satiation is true by construction (the h bonus is independent of w) and was already shown in V22 B2 (`docs/versions/v22-mechanism-tests/FINAL_REPORT.md:18`), V23 N11 devaluation probes (`N11_REPORT.md:3`) and V24 needs-drives' "selective-satiation known answer" (`CARDS.json`). Keep it as a control and cite those. Also define the "switch" situation.

m18. **W3 prior work.** W3 should cite V22 A1 ("Source inference beats the three tested fixed trusts", `docs/versions/v22-mechanism-tests/FINAL_REPORT.md:13`) as the prior result on global trust against source modelling.

m19. **W9 Freyd and the dependence question.** "betrayal blindness (Freyd)" has no source entry. The "Dependence" question conflates belief and decision: an exact Bayesian reader's posterior does not depend on the cost of leaving, only its choice does. Model a reader with a cost of belief or report beliefs and decisions separately. The "mixed" type and the network extension's "ends" and "shared feature" are undefined.

m20. **Dimitrakakis and Rothkopf wording.** "multitask inverse planning in Dimitrakakis & Rothkopf's sense": their method is joint Bayesian inference with structured priors across tasks (Springer abstract). Averaging other makers' posteriors is a leave-one-out empirical prior. Fix: "a leave-one-out empirical prior, a simple stand-in for their hierarchical approach".

m21. **W5 specification.** "split" does not say how the true piece's choices map onto the two split pieces; "uniform effects" could mean (0.5, 0.5, 0.5) or a uniform prior over effects.

m22. **W6 terminology.** "blocks" also collides with ToMpathy's "natural block" (covered in M6; listed so the rename reaches ToMpathy TE6).

m23. **Ambiguous probe definition.** The probe's "smallest" and "largest" setting are undefined for multi-factor cards, and the probe's replay and review must both fit inside 1,800 CPU-seconds to price the review as 0.5 requires. Say so.

m24. **Citation precision.** Hubinger et al.'s claim about humans as proxy optimizers is not on the abstract page; the full text was not fetched, so it is unverified here. Langosco et al. frame goal misgeneralization as out-of-distribution but do not say "only". Kleiman-Weiner et al.'s "in proportion to how much they care" could not be checked (the Elsevier landing page is script-only). Unverifiable without search: the content support for Kuppens 2003, Berkowitz 1989, Balliet 2014, Kruglanski 2018 and Schweitzer 2006 (landing pages blocked or script-only).

m25. **No V25 status file.** The packet names no `results/v25/CURRENT_STATUS.json` or monitor arrangement for V25. AGENTS.md's terminal-event and twelve-hour monitor rule (`AGENTS.md:47-48`) will apply by default; say so.

---

## Direct answers to the specific questions

- **W2 identifiability.** Yes, and too easily. With the plant and noise supplied, (perception, reference) is identified from passive states and is near saturation by 16 to 32 records (M5). Hiding actions only delays saturation from about 4 to about 16 records.
- **W6.** No. It measures what an assumed-valid signature adds, cannot refute the claim, cannot break shared-piece aliases, and its reader 4 does not hide the trigger (M6).
- **W8 U shape.** Partly. It follows for windowed readers but the window grid is too coarse to show it. For the exact reader the correct-model curve is monotone non-increasing, and a U arises only with an under-estimated hazard (M7).
- **W12 markers.** Not falsifiable: the markers are the type definitions, and the primary repeats V23 N4d (M9).
- **W13.** Unfalsifiable as designed. Training records carry exactly zero type information by its own check, so the primary is a non-negative KL minus zero (M4).
- **Null sets.** W4's are matched across readers but not to near-mean population members (M10). W6's b = 0 condition and W7's no-violation condition are exact nulls once constructed as in M3. W1's, W2's, W12's and W13's comparisons are matched on record count.
- **Probe and study kinds.** Not in the repo (V24 uses only `pilot` and accounting `preparation`). The draft defines them nearly well enough to implement, but omits kinds and pools for fixtures, follow-ups and healing (M2) and the multi-factor setting definitions (m23).

---

## Coverage note: checked and found correct

**Calendar.** Sunday 25 October; Monday 26 at 08:00 PDT = 15:00Z; Wednesday 28, Thursday 29 and Saturday 31 at 12:00 PDT = 19:00Z; Sunday 1 November at 20:00 PST = 2026-11-02T04:00Z and 22:00 PST = 06:00Z. DST ends 1 November. V24 closes 2026-10-25T22:00-07:00. Section 5 weekdays and weekday-to-date pairs are all right. Window length is 159 hours to drain and 157 to the last new start.

**V24 facts.**
- `v24/contract.py` admits pilots only, within OPEN to CLOSE (L28-31).
- Accounting: 25,627.54 s charged = 7.12 h; 32.88 h remain; 8 h protected (CURRENT_STATUS.json).
- N16 pilot: 0.066551 nats, all four blocks positive (`N16_PILOT_REPORT.md:18-24`). Linear 39.4 CPU-hours (L52). 53.68 "optimistic" (V24 README L46-48). Review 1,064.1 s against original 560.4 s, about twice.
- D5: 18.8 CPU-hours (README L61-62).
- T1 and T3: zero worlds, retained, not retried. Their reservations (10,717.4 s and 7,140 s) are 69.7% of the charge. T3 failed in its largest setting.
- Eight follow-ups verified.
- 64-hour bar is the protocol's (`PROTOCOL.md:53`; `v24/evidence.py:58` `max_cpu_hours=64`). The protocol declares mixture readers, predictable betting and complete balanced blocks, and leaves order and thresholds unfrozen (`PROTOCOL.md:26-56`).
- Score set and 16-block convention match `FOLLOWUP_PROTOCOL_2026-10-23.md:56-72`. Worker, thread, priority, GPU and synchronization rules match V24 README L79-82 and `AGENTS.md:148-153`.

**Follow-up results.**
- 5.76%, 2.22% and 100% are correct.
- The identity-excluding derivation (1 - accuracy)/(N - 1) is correct algebraically (a uniform derangement sends the true label uniformly to the other N - 1). The saved cell fits it exactly: 0.942361/44 = 0.021417.
- Higher-goal editing 81.25% with the stated alias conditions; set points 100% with a public set point; disturbance 98.96% on supplied policies; context convergence 0.150 against 0.025.

**N16 stress map and W0.**
- 48 truth-omitted cells; means -0.044416 to +0.086741; lowest block -0.056958; six negative cells, all N4d (policies P3, P4 and P5 at 2 and 4 probes).
- W0's sentence is verbatim at `FOLLOWUP_RESULTS:41` and is the only copy in the repo.
- The result's limitation line says truth-omitted mixtures "receive comparator support". log(0.1) is the protocol's analytic lower bound (`PROTOCOL.md:26-28`), not an assigned score. W0's correction is right.

**Other prior work.** V22 A3: 0.428 to 0.043 without coupling, and uptake retained when procedures carry it (`A3_REPORT.md:15`, L28). Section 3 ids exist (V24 `FAMILY_SECONDS`).

**Conventions.** `docs/versions/v25-pieces-and-ends/` and `ghostscale/validation/soundingline/v25/contract.py` follow the vNN-slug and `v24/contract.py` patterns. The standing-amendment heading is identical across all three packets. AGENTS.md permits editing itself with an announcement (`AGENTS.md:671`).

**Arithmetic.** Ceilings sum to 32. Hypothesis counts are right: 210 (15 x 2 x 7), 30, 20 (6 choose 3), 36 (step-0.1 simplex with floor 0.1), 15 (step-1/4 simplex).

**W2 readout example.** The draft's example of where the readout fails (an uncontrolled variable with sigma = 0.25) matches the worst cell in my calculation.

**Cross-packet.**
- Every Sounding Line id Ghost cites exists: E3, PP1, PP2, PP4, WB1, WC2, WC4, T3, T4, CA1, CA2.
- WB1's four effect measures match W5's "three with the largest spread".
- Delivery times match (W1 and W2 on Thursday 29 at 12:00 PDT; W4 on Saturday 31; WB1 on Wednesday 28 at 12:00 PDT).
- Sounding Line's statement of Ghost's gallery derivation matches.
- ToMpathy TE6's qualifier, reader naming and W6 role match Ghost. TE7's three interventions and the W1 due time match. ToMpathy's rows for W1, W6, W7, W3, W4, N16's confirmation state and the stress-map sentence match Ghost's routes.

**Citations resolved and supporting their sentences.**
- Todorov and Jordan 2002 (Nat Neurosci 5:1226): minimal-intervention idea in the abstract.
- Marken 2014 (APP 76:255): test for the controlled variable.
- Behrens et al. 2007 (Nat Neurosci 10:1214): volatility.
- Adams and MacKay 2007 (arXiv): online changepoints.
- Dimitrakakis and Rothkopf 2012 (LNCS 7188:273).
- Armstrong and Mindermann (arXiv 1712.05812; NeurIPS 2018): planner and reward not separable without assumptions.
- Brewer 1999 (J Soc Issues 55:429): "Ingroup love is not a necessary precursor of outgroup hate".
- Keramati and Gutkin 2014 (eLife 3:e04811): reward-seeking equivalent to physiological stability.
- Dickinson 1985 (handle record resolves to "Actions and habits: the development of behavioural autonomy", Phil Trans B 308:67).
- Langosco et al. (arXiv 2105.14111) and Turner et al. (arXiv 1912.01683): titles and authors correct.
- Omohundro, "The Basic AI Drives" (AGI 2008): self-protection drive.

**Citations registered but with content unverified.** The APA DOIs for Botvinick and Plaut, Kuppens, Berkowitz, Balliet and Kruglanski are registered (responseCode 1). The three old-format ones encode the right ISSN, volume, issue and first page (Psych Rev 111(2):395; Emotion 3(3):254; Psych Bull 106(1):59). Kleiman-Weiner et al. resolves to a Cognition PII; Schweitzer et al. resolves to an OBHDP PII.

**Style.** Zero em dashes (U+2014), zero en dashes (U+2013), and none of the three banned words in any inflection. Only U+2212 minus signs appear among dash-like characters.


---

# ToMpathy engine packet, round 1

# Adversarial check: TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-10-25.md

Checked 25 October 2026 against: ToMpathy `/home/claude/tp-review` at `5f3ad0a` (a worktree of `/home/claude/emotiveautomaton/tompathy`), Sounding Line at `8779df833`, Ghost Scale Sim at `8165fb817`, the Sounding Line week 3 packet and the Ghost V25 packet (both 25 October), the 18 October v2 ToMpathy packet (Track B), the 18 October carry-forward, and the superseded wing addendum. Read-only throughout; no fetch, no edits. Draft line numbers refer to `/home/claude/TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-10-25.md`.

Tally: 9 major, 30 minor.

---

## Major findings

### M1. Goal-hierarchy nodes do not carry spans in any engine output

- **Severity:** major (wrong fact the agent will build on).
- **Location:** intro, line 13, "`goalHierarchy` nodes with spans"; E3 line 64, "goal-hierarchy nodes already carry spans"; E3 line 67, "departures inside its spans"; E4 line 82, "the deepest hierarchy node whose span contains the latest change".
- **What's wrong:** The schema has an optional singular `span` (not `spans`), required only for `level: "sentence"`. No engine path emits it. The live preview builds nodes with `regions` only, at two levels: one `document` node (governing) and up to 20 `paragraph` nodes, each a group of adjacent paragraphs. The admitted builder also emits `regions` only. The only nodes with spans in the repository are the authored safe example's sentence nodes in the frontend. So "departures inside its spans" and "deepest node whose span contains" cannot be computed as written, and the live "pyramid" has two tiers, not word/sentence/paragraph/document.
- **Evidence:** `src/core/model.ts` 409-448 (node schema; `span` optional at 435-441) and 735-736 (span required only for sentence level); `engine/tompathy_engine/packet/contract.py` 261-272 (`span: Span | None`); `engine/tompathy_engine/preview/judgments.py` 137 (node dict: id, maker, label, description, regions, evidence, basis, evidenceStatus, level "document" or "paragraph"; no span) and 159-167 (`goal_groups`: one priority group plus at most 19); `engine/tompathy_engine/packet/goals.py` 58-71 (regions only); `src/core/example-hierarchy.ts` 162-176 (the only spans, authored); `src/components/ProcessHierarchy.tsx` 299-306 (preview flattens every non-document node to one tier); none of the eight `engine/tests/fixtures/packets/*.json` has a node with a span.
- **Fix:** Say that nodes carry `regions`, not spans, and assign departures to nodes by region membership (a departure's `span.region` in the node's `regions`). State that the live hierarchy is a document node over paragraph-group nodes, so E3's density is per paragraph group and E4's "deepest node" is a paragraph group. Drop "with spans" from the intro list.

### M2. The packet holds phrase and sentence departures, not word-level departures

- **Severity:** major (wrong fact; E2 would badge items EV1 never tested, and E3's density counts something other than described).
- **Location:** intro line 15, "word-level departures (`preview/build.py`)"; E2 lines 50-52, "Apply it: to departure items (EV1's wording), in their current-attention and signature roles"; E3 lines 65-67 and 71, "compute from existing frames ... departures inside its spans ... 'tested on logs' for the word-level link only".
- **What's wrong:** Per-word token losses exist only inside `preview/surface.py`; they are not emitted. `summarize_deviation` builds 1 to 3 word phrases and whole sentences, keeps the top 15 non-overlapping phrases plus every sentence at or above the page's 90th percentile, and `render_deviation` turns each into a hypothesis with one span (and, if not recurring, a current-attention frame). `partition_attention` then cuts overlapping frames into non-overlapping cells, so one departure can sit in several frames, and frames also carry payoff items ("Pays off", "Resolves fast"). Departure items have no type field; the code finds them by the description prefix "Where this text went somewhere". Consequences:
  - E2 would put EV1's word-level wording on sentence-level items. EV1 covers single surviving typed words; Sounding Line routes sentence-level marks through PP2 ("PP2 positive: ToMpathy can mark sentence-level divergences as candidate attention, beside EV1's word-level marks").
  - EV2 selected phrases from each document's first 15 candidates; signature items can also be sentences, which EV2 does not cover.
  - E3's "density" counts selected top phrases and top-decile sentences, and summing over frames double counts and mixes in payoff items.
- **Evidence:** `engine/tompathy_engine/preview/surface.py` 23-58 (`words`), 111-148 (phrase groups 129-137, top 15 at 138-143, top-decile sentences 144-146, departure formula 122); `engine/tompathy_engine/preview/build.py` 58-92 (`render_deviation`; prefix match at 61; recurring rule at 82; spans at 86; frames at 89-90) and 148-167 (`partition_attention`); `engine/tompathy_engine/preview/payoff.py` 54-60 and 193-196 (payoff items in the same frames); Sounding Line `results/phase_2_4_stage_15/DRIVE/EV1_PAUSES_V1.md` (44,494 surviving engine-scored words) and `EV2_SIGNATURES_V1.md` ("first 15 candidates"); Sounding Line week 3 packet line 739.
- **Fix:** Call them "phrase and sentence departures (`preview/surface.py`, emitted by `preview/build.py`)". In E2, apply EV1's badge only to phrase items (1 to 3 words) and EV2's only to phrase signatures; sentence items stay "untested" until PP2. Add an explicit marker on departure hypotheses (for example a `finding: "departure"` field in both schemas) instead of matching description text. In E3, compute from departure hypotheses' own spans, deduplicated by hypothesis id, not from partitioned frames.

### M3. E2 names the wrong file for the enum, and `basis` cannot carry a ledger id

- **Severity:** major (symbol not where the draft says; one instruction is impossible under both schemas).
- **Location:** E2 line 47, "Add `field-tested` to `evidenceStatus` in both schemas (`src/core/model.ts`, ...)"; line 49, "Its `basis` carries the claim-ledger id and wording."
- **What's wrong:**
  - The item-level enum (hypotheses, hierarchy nodes, current-attention items) is `previewLabels` in `src/core/preview.ts`; `model.ts` imports it. `model.ts` itself holds two other `evidenceStatus` enums: maker evidence (`admitted | constructed-tested | unvalidated`) and `globalFindings` (`descriptive | constructed-tested`). Editing `model.ts` changes the wrong surfaces. Display labels and reasons live in `src/components/PreviewStatus.tsx`.
  - `basis` is a closed six-value enum in both schemas (`choices`, `corrections`, `history`, `text-surface`, `population`, `model-judgment`) and also derives `entry`; both schemas reject a mismatch. It cannot hold an id or wording. The engine model forbids extra fields, and preview packets reject unknown fields in the frontend, so any new carrier must be added to both schemas together.
- **Evidence:** `src/core/preview.ts` 18-22; `src/core/model.ts` 4 (import), 305 (globalFindings enum), 320 (maker evidence enum), 504-510 (preview items need evidenceStatus and basis), 1037-1042 (unknown preview fields rejected; entry must match basis); `engine/tompathy_engine/packet/contract.py` 166-179 (`PreviewLabels`, basis Literal, entry derivation); `engine/tompathy_engine/ledger/schema.py` 19-20 (`extra="forbid"`); `src/components/PreviewStatus.tsx` 11-15.
- **Fix:** Point the agent at `src/core/preview.ts` (`previewLabels`) and `contract.py` (`PreviewLabels`), plus the label and reason maps in `PreviewStatus.tsx`, and say the maker-evidence and global-findings enums stay unchanged. Replace "Its basis carries" with a new optional field in both schemas, for example `claim: {ledgerId, wording, controlStatus, source}`, and keep `basis` as it is (departures stay `text-surface`).

### M4. E4 cannot be represented in the packet, and the records lack what it needs

- **Severity:** major (item cannot be built as described; silent schema and adapter changes).
- **Location:** E4 lines 81-89, "Where a record has order and timing (the CoAuthor adapter path, and Wikipedia histories at revision grain), compute for each step ... a `currentAttention` frame tagged with that node ... pauses above the writer's own level-specific median ... from the record's timing".
- **What's wrong:**
  - **Schema.** A current-attention frame is `{maker, span, items}` with no node tag and no step or time field; frames for one maker must not overlap (both validators) and the preview merges overlaps into partition cells, so a frame per step would either fail validation or lose its order. Items must reference `kind: "attention"` hypotheses. A node tag and a step index need new fields in both schemas.
  - **CoAuthor.** The adapter's compiled records carry order and timing only at the suggestion-episode grain (`Decision.t_open`, `t_resolve`, `cost.latency_s`, `source_ordinal`); the only `Revision` is the final document. Per-change timestamps and positions, which "latest change" and word/sentence/paragraph pauses need, are read from the raw events by `replay.py` and then dropped. `features/timing.py` only standardizes decision latency. No CoAuthor document has a goal hierarchy unless the goal module (a model call, about 170 s per call on the CPU pin) runs on it.
  - **Wikipedia.** Revisions carry timestamps and parent order, but changes are diff hunks in wikitext coordinates. Nothing in the preview maps them onto captured regions. The only locator is the admitted path's exact, unique match of projected text in a surviving region (`packet/modules.py`), region-level only; deleted or ambiguous text stays unlocated. Revision gaps (minutes to years) are not pause timing at any of E4's three levels.
  - **Meaning.** The preview hierarchy is "a functional reading: what the page seems built to do", owned by the unattributed page maker on history pages, not any editor's historical plan.
- **Evidence:** `src/core/model.ts` 356-373 (frame schema), 864-876 (no overlap); `engine/tompathy_engine/packet/validate.py` 195-205; `engine/tompathy_engine/preview/build.py` 148-167; `engine/tompathy_engine/adapters/coauthor.py` 85-92 (final revision only), 174-195 (Decision rows); `engine/tompathy_engine/adapters/replay.py` 31-155 (walks every event, emits episodes only); `engine/tompathy_engine/features/timing.py` 9-25; `engine/tompathy_engine/adapters/wiki.py` 96-117, 121-125; `engine/tompathy_engine/adapters/history.py` 113-133 (hunks become Correction rows with before and after text, no position); `engine/tompathy_engine/packet/modules.py` 168-220; `engine/tompathy_engine/preview/makers.py` 59-61 (unattributed maker inserted first); `src/App.tsx` 1790.
- **Fix:** Rewrite E4 as: add an optional time-ordered structure in both schemas (for example `attentionTimeline: [{maker, step, t, region, node, evidence}]`) instead of one current-attention frame per step. For Wikipedia, locate each revision's surviving inserted text with the `packet/modules.py` matcher and record unlocated changes as unlocated; assign the paragraph-group node by region. For CoAuthor, extend the adapter (or a sibling module reusing `replay.py`) to emit per-change events with timestamp and position, and say that a hierarchy for a CoAuthor document needs the goal module to run on it. Defer the pause marks to that extension.

### M5. The pre-mortem's guard against rare words and topic shifts does not work

- **Severity:** major (wrong fact; it is the only mitigation offered for that failure).
- **Location:** pre-mortem lines 150-151, "densities use the engine's page-normalized departure, which is already relative to the page's own median."
- **What's wrong:** The departure exists, but it is `(mean content-word nats - page median) / page IQR`, an affine rescaling within one page. Every within-page ranking, the top-15 phrase selection, the top-decile sentence rule and E3's top-decile node rule are unchanged by it, so it removes nothing about rare words or topic changes on that page. EV1's positive slope is conditional on population surprisal, word length, log frequency, sentence start, following punctuation and personal surprise; the raw departure E3 counts carries exactly what EV1 partialled out. The holdouts drop names, numbers, code and 32 stopwords only.
- **Evidence:** `engine/tompathy_engine/preview/surface.py` 13 (stopword list), 52 (holdout rule), 116-122 (median, IQR, departure); Sounding Line `results/phase_2_4_stage_15/DRIVE/EV1_PAUSES_V1.json` (`covariates`).
- **Fix:** Replace the guard with one that acts: residualize word departure on log frequency and word length (EV1's covariates) before counting, or label the density "may track rare words and topic changes; untested", and add a test page where a block of rare but predictable words must not dominate the shading.

### M6. E5 needs a new trained model and labelled data that no packet delivers

- **Severity:** major (silently needs new data and a new model; conflicts with Sounding Line's privacy rule).
- **Location:** E5 lines 91-93, "from a local role classifier, never a paid call at read time. Sounding Line's PROC labels may train it."
- **What's wrong:** No role classifier exists in the engine. PROC labels are per-sentence labels on CoAuthor final documents; Sounding Line's packet routes only "PP1, PP2 and PP5's definitions" to ToMpathy, keeps outputs aggregate, and says raw CoAuthor text goes to the Gear 3 provider "and nowhere else". Training a classifier needs sentence text with labels, then a pin and its own validation. Separately, "a level between paragraph and sentence" assumes sentence nodes the preview does not have (M1), and the preview pane flattens every non-document node to one tier, so a new level would not display without a frontend change.
- **Evidence:** Sounding Line week 3 packet lines 130-132 (privacy), 290-302 (PP5, PROC), 787 (PROC node), 821 (what ToMpathy receives); `src/components/ProcessHierarchy.tsx` 299-306; `engine/tompathy_engine/preview/judgments.py` 137.
- **Fix:** Scope E5 this week to recording PP5's definitions and result in B12, plus a design note. Building a classifier becomes its own item with a named training source (a public corpus with discourse labels, or a model Sounding Line trains and delivers under its privacy rule), a pin and receipts, and a change to the preview layout so a third tier can show.

### M7. E8's piece module cannot read WB1's alphabet "through the existing adapter"

- **Severity:** major (silently needs an adapter change and per-event data).
- **Location:** E8 lines 117-118, "a module that reads CoAuthor-format process records through the existing adapter"; line 122, "Show the goal posterior per stretch as current attention's ...".
- **What's wrong:** WB1's alphabet is built from replayed text changes with the session clock: bursts with no gap of 2 s or more, pauses of 2 s or more, deletion runs, revision moves away from the end of the text, plus menu events, with tercile bins. The adapter emits only episode-level `Decision` and `Correction` rows and the final `Revision`; per-change timestamps and positions are dropped. The goal posterior per stretch has the same representation gap as E4 (time stretches are not final-text spans), and preview packets force relative support, so a posterior cannot be shown as a probability there.
- **Evidence:** `engine/tompathy_engine/adapters/coauthor.py` 47-213; `engine/tompathy_engine/adapters/replay.py` 31-155; Sounding Line week 3 packet lines 318-350 (WB1 alphabet); `src/core/model.ts` 509.
- **Fix:** Say the module reads raw CoAuthor events, reusing `quill.py` and `replay.py` to emit per-change events (time, position, inserted and deleted units, menu event), and that the compiled ledger rows are not enough. Route the goal readout through the same new time-ordered structure proposed for E4, on research packets only.

### M8. E9 depends on B15, which does not exist and is scheduled after it

- **Severity:** major (cannot be built as described this week).
- **Location:** E9 lines 126-128, "When reading a maker's other works (B15), weight works by the volatility-adaptive rate T4 reports".
- **What's wrong:** B15 is listed under "Later" in the carry-forward, and this draft keeps the carry-forward "after the items here", so B15 comes after E9. There are no per-work maker estimates in the engine to weight. A creator-level model across works also runs into `PRIVACY.md`, which promises ToMpathy does not "create a model" of the creator; B16 requires a `PRIVACY.md` update before any creator view. T4's adaptive reader is a per-writer filter (Kalman process noise or change points) fitted on her own earlier sessions over handling choices, so "the rate T4 reports" needs defining.
- **Evidence:** `/home/claude/TOMPATHY_THREE_VIEWS_CARRY_FORWARD_2026-10-18.md` 31, 163-174, 188-194; `PRIVACY.md` 64; Sounding Line week 3 packet 607-621 (T4) and 754, 821.
- **Fix:** If T4 is positive, record the rate and its definition in B15's spec and in B12; build the weighting when B15 is built, after B16's privacy update. Name what Sounding Line sends (a population rate, or a per-maker filter to fit).

### M9. Standing amendment B lets the agent "repair and rerun" failing batteries

- **Severity:** major (a permanent instruction that conflicts with the battery gates and with the sibling packets' healing rules).
- **Location:** section 0 line 25, "A failing test, build or battery gets a diagnosed repair and rerun, up to twice, without waiting to be asked."
- **What's wrong:** A failing battery is usually a scientific result (Q9 failed at 88%; Q10 failed on Haiku). The 18 October packet says a failing question stays disabled and gates are unchanged, B6 requires any prompt or item change to be written down before rerunning, and B13 requires pre-registration. Sounding Line's healing rule keeps inputs, comparators, seeds and contrasts unchanged and turns design changes into new frozen cards; Ghost's says a scientific failure "is reported, not healed". As written, amendment B licenses up to two unregistered prompt edits and reruns per failing gate, permanently.
- **Evidence:** `/home/claude/TOMPATHY_DEMO_AND_ENGINE_PACKET_2026-10-18_v2.md` 118, 277-280; carry-forward 135-145; Sounding Line week 3 packet 61-65; Ghost V25 packet 58-62.
- **Fix:** Limit healing to engineering and resource failures (crash, dependency, timeout, memory, a test broken by a known code change). A battery that fails its gate is recorded as failed and stays disabled; any prompt or item change is pre-registered as a new battery run under B6 and B13's rules.

---

## Minor findings

1. **Location:** intro line 16, "located inspection events (`packet/process_signals.py`)". **Wrong:** they exist but are dormant: region-level (span 0 to region end), admitted path only, tier T2 plus an "attention" admission, from `ContextEvent` rows at the exact capture revision; no collector produces them and the checkout holds no admissions. **Evidence:** `engine/tompathy_engine/packet/process_signals.py` 24-91. **Fix:** say "region-level, admitted-only, currently produced by nothing", or drop them from the list.
2. **Location:** line 22, "The remote shows nothing since 18 October". **Wrong:** consistent with local refs (`origin/codex/0.3-engine` and annotated tag `certified-fit-1` both at `5f3ad0a`, commit 18 October 07:04 PDT) but not verified for today: this clone's fetch refspec covers `main` only, the 25 October fetches (06:09 and 06:46 PDT) recorded only `main`, and `origin/codex/0.3-engine` was last updated 18 October 09:17 PDT. **Evidence:** `/home/claude/emotiveautomaton/tompathy/.git/config`; `.git/FETCH_HEAD`; `.git/logs/refs/remotes/origin/codex/0.3-engine`. **Fix:** write "as last fetched on 18 October", or confirm with `git ls-remote origin codex/0.3-engine` before handoff.
3. **Location:** line 23, "AGENTS.md if present, otherwise ... `STATUS.md`". **Wrong:** there is no `AGENTS.md` at `5f3ad0a`, and `STATUS.md` is a status page the agent does not load as instructions; Sounding Line and Ghost put theirs in `AGENTS.md` under "Standing amendments, 25 October". **Fix:** create `AGENTS.md` with that heading.
4. **Location:** line 27, amendment D, "Hand-copied numbers are replaced by ledger lookups." **Wrong:** the hand-copied numbers are in `engine/tompathy_engine/preview/findings.py` (Sounding Line V1, V2; Ghost R4, N5, N7 from V23); Ghost's new ledger starts at V25 (W0 is its first row) and Sounding Line's backfill list may not cover V1 and V2, so some findings will have no row. **Fix:** name `findings.py` and state the fallback (keep with source path and pinned commit, marked "no ledger row", or remove).
5. **Location:** line 5, "keeps its order, after the items here". **Wrong:** this silently moves B13 (first in the carry-forward, and kept first by the wing addendum this supersedes) behind nine items. **Fix:** say so explicitly, or keep B13 first.
6. **Location:** line 5, "The curator is reworking the bottom-right panel". **Wrong:** ambiguous; B11 called its inset "the bottom-right of the Expertise panel", the same panel E3 edits, and the side panel is a single column. **Fix:** name the component the curator owns (for example the Core values region, `ValueTabs.tsx` and `ValueList.tsx`).
7. **Location:** E1 line 36. **Wrong:** no path is given for the manifest. **Evidence:** Sounding Line `results/phase_2_4_stage_15/DRIVE/EV4_DELIVERY_20261023.json` (commit `4800d2675`). **Fix:** give that path, and add a `-text` rule for `docs/sounding-line-engine-features-2026-10-20/**` in `.gitattributes`, as the repository already does for archived files, so Windows checkouts keep the hashed bytes.
8. **Location:** E2 line 42, "never admission witnesses. So none of them fits." **Wrong:** `globalFindings` already has a `descriptive` status used for Sounding Line results; and Sounding Line results can become witnesses through the admission path (carry-forward chain link 3). **Evidence:** `src/core/model.ts` 305; `contract.py` 425; `preview/findings.py` 7; carry-forward line 43. **Fix:** say the item-level enum lacks a descriptive value, and "not admission witnesses by themselves".
9. **Location:** E2 lines 43-52. **Wrong:** no pin or scope condition. EV1 and EV2 are pinned to `5f3ad0a` and the Qwen2.5-0.5B preview reader; EV1 excludes deleted words and accepted AI text. **Evidence:** `EV1_PAUSES_V1.md`; EV4 `README.md`. **Fix:** badge only items produced by that reader identity and departure definition; otherwise "untested".
10. **Location:** E2 line 45 versus E6 line 96. **Wrong:** EV2's pass rests on a fake-writer reassignment reference with a 0.25 SD flag; read literally, E6's identity rule would void it. Sounding Line's packet still lists EV2 as passing and WA0 does not rerun it. **Fix:** state that EV2 is a recurrence contrast, not an identification reference, or let its ledger row's control status decide.
11. **Location:** E2 lines 54-56. **Wrong:** drops two qualifiers from the superseded wing addendum: quote WA0 "with '45 writers, one interface, final documents'", and a pass on PMAP's own (typed-text) channel licenses no page badge. **Evidence:** wing addendum lines 26-27. **Fix:** restore both.
12. **Location:** E2 line 57, "Rhythm stays owner-capture only". **Wrong:** the preview already has a "Sentence rhythm" habit item (sentence length), distinct from B2's typing rhythm. **Evidence:** `preview/build.py` 51-52. **Fix:** say "B2's timing rhythm"; the sentence-length item follows the habit rule.
13. **Location:** E2 line 48, label "tested on logs". **Wrong:** `GoalCloud.tsx` sizes the badge by status (54 px for "lab-tested", 46 otherwise), so the longer label will clip; the label and reason maps and a CSS class also need entries. **Evidence:** `src/components/GoalCloud.tsx` 184-186; `PreviewStatus.tsx` 13-14; `src/mind.css` 1932-1934. **Fix:** list these three edits.
14. **Location:** E2 line 49 and E6 line 103, ledger ids. **Wrong:** Sounding Line's Stage 15 ledger does not exist yet (only stages 4, 5 and 5r have `CLAIM_LEDGER.json`); it is backfilled at its handoff. **Fix:** until the row lands, cite `S15-EV1-PAUSES-V1` and `S15-EV2-SIGNATURES-V1` with the EV4 table row and file hash.
15. **Location:** E3 lines 73 and 77, "the hover card". **Wrong:** the process hierarchy pane has no hover card; it uses an SVG `<title>` and an in-cell `EvidenceBadge`; `HoverCard` is used only by `ValueList` and `GoalCloud`. **Evidence:** `ProcessHierarchy.tsx` 753, 821-823. **Fix:** say "the node tooltip and label badge", or add a hover card as a stated change.
16. **Location:** E3 line 75, "On the safe example". **Wrong:** the safe example is authored, its attention frames are hand-written, it has no departures, and the engine never reads it; no engine fixture combines departures with a hierarchy. **Evidence:** `src/core/attention.ts` 37-46; fixture census. **Fix:** test on the engine reading of the example (A4) or a new engine fixture.
17. **Location:** E3 lines 70-72. **Wrong:** a node has one `evidenceStatus` (preview sets it to unvalidated, model-judgment), but the draft gives the density a "tested on logs" badge and the node reading "untested", and does not say where the divergence flag lives. **Evidence:** `preview/build.py` 186-187. **Fix:** add `attentionEvidence` (status plus claim) and `divergence` fields beside the density.
18. **Location:** E3 lines 64 and 71, "where, within the writer's plan, attention went"; "the writer departed ... most here". **Wrong:** EV1 is a conditional association with pauses, not "coincide"; the hierarchy is a functional reading of the page; on history pages departures and nodes belong to "Artifact (unattributed text)". **Fix:** "where departures concentrate within the page's functional outline"; "this part departs most from expected wording".
19. **Location:** E3 line 72, "until ... PP2 (sentence level) or PP5 (plan boundaries) lands". **Wrong:** live nodes are paragraph groups and the document; neither PP2 nor PP5 tests paragraph-group density. **Fix:** say which node level each result would license, and that paragraph-group density stays "untested" either way.
20. **Location:** E3 lines 66-70. **Wrong:** live runs often stop at the time budget; uncovered regions would read as zero density, and short groups (the priority group is one paragraph) dominate a top-decile rule. **Evidence:** `preview/build.py` 69, 344-350. **Fix:** compute only over `preview.coverage`, show "not read" elsewhere, and set a minimum word count for a divergence mark.
21. **Location:** E4 line 85, "pauses above the writer's own level-specific median". **Wrong:** marks about half of all pauses, and conflicts with Sounding Line's timing rules (writer-typed text only, drop intervals touching suggestions or multi-character inserts, residualise on within-word interval, lognormal mixture, "never a fixed threshold"), so a later PP2 licence would not transfer. **Evidence:** Sounding Line week 3 packet 214-220. **Fix:** adopt PP1's definition and hesitation probability as delivered.
22. **Location:** E4 line 88 and receiving table line 136, PP4. **Wrong:** PP4 tests second-look target profiles, not pauses, and Sounding Line routes "PP1, PP2 and PP5's definitions" to ToMpathy, not PP4. **Evidence:** Sounding Line week 3 packet 276-288, 741, 821. **Fix:** drop PP4 from E4, or ask Sounding Line to route it.
23. **Location:** E4 line 87, "needs no gate; it is structure, not inference". **Wrong:** labelling an edit location as current attention is an inference; the engine's analogous "Where edits concentrated" frames are gated behind the "attention" admission and described as "weak evidence of attention". **Evidence:** `packet/modules.py` 168-206. **Fix:** show it as "untested" with that same description.
24. **Location:** E6 line 96. **Wrong:** omits the pass criteria. **Evidence:** Sounding Line week 3 packet 110. **Fix:** add "a pass needs permutation p below 0.05 and real minus context-only with its writer-cluster 95% interval above zero".
25. **Location:** E6 line 103, "reverts to 'untested' at the next build". **Wrong:** the preview cache key is the implementation hash (`.py` and `.yaml` files only) plus inputs and reader identities; a ledger data file is not in it, and saved sessions store whole packets, so cached and saved readings keep a superseded badge. **Evidence:** `engine/tompathy_engine/admission.py` 27-35; `serve/app.py` 330-332; `src/core/model.ts` 1051-1074. **Fix:** resolve badge state from the ledger at render time, or put the ledger digest in the cache key.
26. **Location:** E7 line 113, W12. **Wrong:** W12 is not routed to ToMpathy in Ghost's cross-repository table or in this draft's receiving table, and no tip is drawn anywhere this week (preview strips drive items; no admissions). **Evidence:** Ghost V25 packet 587-596; `preview/build.py` 177-182. **Fix:** add W12 to the receiving table and say the fourth question is recorded for when tips exist.
27. **Location:** E8 lines 115 and 122. **Wrong:** the gate names only the Markov comparison; WC1's primary is the gain over situation-conditioned frequency. "What she seems to be doing now" puts a gendered pronoun in UI text. **Fix:** require both, and use "what the writer seems to be doing now".
28. **Location:** item ids E1 to E9. **Wrong:** Sounding Line's packet has cards E3 and E4, and Ghost routes W6 and W7 "for E3, PP2 and PP4" (Sounding Line's E3), while this draft routes W6 and W7 to "E3 and E4's badge text". **Evidence:** Sounding Line week 3 packet 444, 461; Ghost V25 packet 592; draft line 141. **Fix:** prefix ToMpathy items (for example TE1 to TE9).
29. **Location:** pre-mortem line 157, "badges quote real-minus-context figures". **Wrong:** EV1 (slope) and EV2 (own minus other) have no context-only figure. **Fix:** "badges quote the ledger row's estimate; identity badges quote real minus context-only".
30. **Location:** pre-mortem line 158, Williams-Ceci et al. 2026. **Wrong:** unverifiable without search: `https://doi.org/10.1126/sciadv.adw5578` failed to load twice (client error), so neither the resolution nor "two preregistered experiments" could be checked. N = 2,582 matches two earlier local notes; "two preregistered experiments" appears in no local source; `THEORY_RESEARCH_2026-10-25.md` grades this source "(A, press release)" and adds "before or after writing". **Fix:** confirm against the paper before release, or drop "two preregistered experiments" and keep "N = 2,582".

Also noted, not counted: B2, B4, B8, B11 and B12 may exist only in unpushed local work; where an item builds on one (E1 on B8, E2 on B2, E7 on B4 and B11), say what to do if it is absent.

---

## Coverage note: checked and found correct

- **Git.** `origin/codex/0.3-engine` and annotated tag `certified-fit-1` both resolve to `5f3ad0a` (commit 18 October 07:04 PDT; tag created 09:45 PDT, message cites `TOMPATHY_ENGINE_PACKET_2026-10-17.md` fixes 1 and 2). `main` and `origin/main` are at `29728fa` (v0.2.0). The review worktree is clean.
- **Frontend.** `src/components/ProcessHierarchy.tsx` exists and is fed by `packet.goalHierarchy.nodes`, filtered by maker, in `src/App.tsx` 517-525 and 1804-1849, inside "Expertise (Previous attention)". Badge labels are admitted "tested", constructed-tested "lab-tested", unvalidated "untested", with the reasons the draft implies (`PreviewStatus.tsx` 13-14).
- **Current attention.** Frames are `{maker, span{region,start,end}, items[{hypothesis, support, evidenceStatus, basis, entry}]}`, at most 3,000 frames and 40 items. Non-recurring departures do enter them (`preview/build.py` 89-90).
- **Departures.** They are page-normalized as the pre-mortem says: (mean nats minus page median) over page IQR (`surface.py` 122). What that normalization achieves is M5.
- **Adapters.** The CoAuthor adapter carries episode-level order and timing. Wikipedia histories carry revision timestamps and parent order. `packet/process_signals.py` holds located inspection events. `docs/DRIVE_ADMISSION_CHAIN.md` is absent, as the draft allows. `docs/OWNER_CAPTURE_EVIDENCE.md` confirms owner captures are final text only.
- **Track B and carry-forward.** B1 (scheduler, N16 gate and random share), B2 (style, owner-only rhythm with device caveat), B3 ("lean (criterion)"), B4 (owner probe; first question verbatim), B8 (EV4 table as badge source), B11 (devaluation question verbatim; kept by B11 v2), B12 (`docs/DRIVE_ADMISSION_CHAIN.md`) and B15 (reading many works, "later") all match the draft's uses.
- **E1.** 12 files in `docs/sounding-line-engine-features-2026-10-20`. Delivered 2026-10-23T12:41:55-07:00 with recorded curator approval. Not committed by the delivery. Every hash in `EV4_DELIVERY_20261023.json` matches Sounding Line's source package at `8779df833`. Ghost committed its copy in `ceb9859fa` (23 October 12:51 PDT, on `origin/main`), and all 12 hashes match there too. None of the files contains CR, and `.gitignore` ignores none of them.
- **E2 numbers.**
  - EV1: slope +0.072960, 95% interval +0.060293 to +0.086473. The within-session permutation reference passes its bias check, and a fake-writer control is inapplicable. Wording verbatim: "tested on human writing logs: flagged words came after longer pauses".
  - EV2: 1.384153 per 10,000 words, interval 0.046113 to 3.141935; paired real minus fake 1.377820, interval 0.054907 to 3.136307. The reassignment reference passes. Wording verbatim: "recurs in the writer's other work".
  - Both round to the draft's figures. The EV4 table marks both "reference passes; scoped route".
- **Cross-packet ids.** All exist and mean what the draft assumes: WA0, PP1, PP2, PP4, PP5, WB1, WB2, WB3, WC1, T4 and WD1 in Sounding Line's packet; W1, W3, W6, W7, W12, N16 and W0's stress-map sentence in Ghost's. Exceptions are minor 22 and 26. The W1 alias map is due Thursday 29 October 12:00 PDT, which is 19:00Z. The E6 rule text matches Sounding Line 0.4 ("same-row fake-writer reference, and its chance-centred flag") and Ghost 0.6 ("exact finite-library readers", "constructed, architecture untested", stated choice model). The E7 table matches Ghost's three interventions.
- **Dates.** 25 October 2026 is a Sunday, 29 October a Thursday and 1 November a Sunday. DST ends 1 November 2026. 22:00 PST on 1 November is 2026-11-02T06:00Z.
- **Style.** No em dashes, en dashes, figure dashes or minus signs, and no hyphens used as dashes. None of "crucially", "leverage", "navigate" in any form. The only non-ASCII characters are β and ρ (two each). 1,950 words.


---

# ToMpathy engine packet, round 2

# Re-check, round 2: TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-10-25.md (rewrite, TE1 to TE9)

Checked 25 October 2026 against the same pins as round 1: ToMpathy `/home/claude/tp-review` at `5f3ad0a`, Sounding Line at `8779df833`, Ghost Scale Sim at `8165fb817`, and the Sounding Line and Ghost week packets. Those two packets are unchanged since 09:29 PDT; this draft was saved at 10:02 PDT. Read-only throughout. Line numbers refer to the rewritten draft (3,480 words).

**Tally.**
- Round 1: 8 of 9 majors resolved; M4 partly resolved, with its remaining gaps now N1 and N2. 25 of 30 minors resolved; 5 partly resolved and carried below.
- New in round 2: 3 majors (N1 to N3, all in TE3 and TE4) and 24 minors (the 5 carried plus 19 new).

---

## 1. Round 1 findings, one by one

### Majors

| Id | Status | Where, or what remains |
|---|---|---|
| M1, nodes have no spans | Resolved | Lines 18-22; TE3 counts by region (line 124); TE4's `node` is chosen by region (line 154) |
| M2, departures are phrases and sentences | Resolved | Lines 24-29; TE2 lines 100-104; TE3 lines 123-127. Residual details are minors 7 and 8 |
| M3, wrong enum file; `basis` can't carry an id | Resolved | TE2 lines 90-99. Every file and symbol name is correct: `previewLabels` in `src/core/preview.ts`, `PreviewLabels` in `contract.py`, `EvidenceBadge` label and reason maps in `PreviewStatus.tsx`, `.evidence-field-tested` in `src/mind.css`, the 54 and 46 px rule in `GoalCloud.tsx` |
| M4, E4 not representable | Partly resolved | The direction is right: a new timeline structure, the Wikipedia matcher, a CoAuthor extractor, the meaning caveat. The structure as specified can't hold what TE4 asks of it (N1), and the stated hierarchy cost is wrong (N2) |
| M5, rare-word guard | Resolved | TE3 lines 134-137; pre-mortem lines 244-245 |
| M6, E5 classifier | Resolved | TE5 lines 173-179 |
| M7, E8 adapter | Resolved | TE8 line 208 reads raw events through TE4's extractor. The extractor's timing source is minor 1; the posterior field is in N1 |
| M8, E9 depends on B15 | Resolved | TE9 lines 217-220 |
| M9, healing reruns of batteries | Resolved | Amendment B, lines 51-54 |

### Minors

| Id | Status | Where, or what remains |
|---|---|---|
| m1 inspection events | Resolved | Line 38 |
| m2 remote claim | Partly | Line 47: "As last fetched here" reads as the agent's own clone (minor 3) |
| m3 AGENTS.md | Resolved | Line 49 |
| m4 findings fallback | Resolved | Lines 57-58. New schema gap: minor 5 |
| m5 B13 order | Resolved | Line 8 |
| m6 bottom-right panel | Resolved | Line 7. New shared-component note: minor 9 |
| m7 manifest path, `-text` | Resolved | Lines 70-71 |
| m8 "descriptive" | Partly | Line 78 overstates (minor 4) |
| m9 pin and scope | Resolved | Lines 79 and 83. The pin can't yet be checked: minor 6 |
| m10 EV2 versus identity rule | Resolved | Lines 87 and 185 |
| m11 qualifiers | Resolved | Lines 109-110 |
| m12 rhythm | Resolved | Line 111 |
| m13 UI edits | Resolved | Lines 94-96 |
| m14 interim ids | Resolved | Line 105. `S15-EV1-PAUSES-V1` and `S15-EV2-SIGNATURES-V1` appear in the EV4 table |
| m15 hover card | Resolved | Line 140 |
| m16 safe example | Resolved | Line 142 |
| m17 node status fields | Resolved | Line 127 |
| m18 wording | Resolved | Lines 121 and 130 |
| m19 licence path | Resolved | Line 132 |
| m20 coverage and short nodes | Resolved | Line 127 covers coverage. The new floor introduces N3 |
| m21 pause definition | Resolved | Line 166 |
| m22 PP4 | Partly | PP4 is gone, but line 167 now cites PP2 for pause marks (minor 16) |
| m23 "no gate" | Resolved | Lines 163-164 |
| m24 pass thresholds | Resolved | Line 183 |
| m25 cache and stale badges | Resolved | Lines 192-194. Precedence detail: minor 23 |
| m26 W12 | Partly | Lines 204 and 234, but Ghost's packet doesn't route W12 to ToMpathy (minor 21) |
| m27 WC1 gate, pronoun | Resolved | Lines 212-213 |
| m28 id collision | Resolved | Line 9 |
| m29 real minus context | Resolved | Line 251 |
| m30 citation | Partly | Still unverifiable without search; "across two experiments" is still unsupported locally (minor 24) |

---

## 2. Major findings, new or remaining

### N1. TE4's `attentionTimeline` can't hold what TE4 asks of it, and the CoAuthor path can't place changes in regions

- **Severity:** major. A builder trips on it at once, when writing the two schemas and the preview validation.
- **Location:** TE4 line 153, "Add an optional `attentionTimeline` to research packets in both schemas: `[{maker, step, t, region, node, evidence}]`"; line 154; lines 160 and 163; line 168, "live pages get timelines only through revision histories"; TE8 line 213, "Show the goal posterior per stretch in TE4's timeline".
- **What's wrong:**
  1. **"Research packets" isn't a packet type.** Packets have `provider.mode` (admitted or preview) and `origin` (synthetic example, imported or live provider). The Wikipedia timeline is built in the live preview, which line 168 confirms. So the field has to be accepted in preview packets, and the frontend rejects unknown preview fields.
  2. **The entry shape lacks what TE4 requires.** Line 163 says every entry reads "untested" with the description "weak evidence of attention"; line 156 says to record unlocated changes as unlocated. The shape has no status, basis or description field and no located flag, and `region` and `node` aren't nullable. Preview validation requires `evidenceStatus` and `basis` on every item. Revisions aren't packet evidence today, so the `evidence` ids have nothing to point at.
  3. **CoAuthor positions can't be mapped to regions as written.**
     - The extractor's positions are UTF-16 offsets in the document as it stood at that change.
     - A CoAuthor session has no captured regions until someone builds an artifact from its final document.
     - Mapping surviving inserted text to final positions needs per-change provenance. `quill.apply_delta` already takes an `insertion_owner` argument that can tag each change.
     - Deleted text has no final position.
     - The Wikipedia matcher is no substitute: it needs at least 3 characters and a unique match, and CoAuthor changes are mostly single characters.
  4. **No room for TE8's posterior.** TE8 wants a goal posterior per stretch in the same structure, but entries have no field for it, and a stretch of tokens is not a step.
- **Evidence:**
  - Packet type and validation: `src/core/model.ts` 281-306 (packet header), 504-510 (preview items need `evidenceStatus` and `basis`), 1037-1038 (unknown preview fields rejected).
  - Unlocated changes: `engine/tompathy_engine/packet/modules.py` 176-180 (at least 3 characters, unique region).
  - Positions: `engine/tompathy_engine/adapters/quill.py` 31 (`apply_delta(..., insertion_owner=None, ...)`); `engine/tompathy_engine/adapters/replay.py` 110-120 (each delta is applied to the then-current document).
  - Regions and goal input: `engine/tompathy_engine/preview/judgments.py` 78-112 (the goal module reads `packet["artifact"]["regions"]`).
- **Fix:**
  - Replace "research packets" with "preview and imported packets", and add the field in both schemas.
  - Give each entry `{maker, step, t, located, region|null, node|null, evidence, evidenceStatus, basis: "history", description}`, and extend the preview check to cover them. Add one packet evidence entry per revision or session.
  - For CoAuthor: build an artifact (paragraph regions and a title) from the final document, and tag every inserted unit with its change index through `apply_delta`'s `insertion_owner`. Map surviving units to regions; mark deleted ones unlocated.
  - For TE8, add an optional `goals` field (goal to posterior) on entries that close a stretch, or a parallel stretch list.

### N2. The hierarchy cost is per call, not per document, and the run has no CPU budget

- **Severity:** major. It is a wrong fact that drives a resource decision on a shared machine.
- **Location:** TE4 line 161, "a model call of about 170 s per document on the CPU pin. Run it on a fixed sample, not the corpus."
- **What's wrong:**
  - The goal module makes one call per paragraph group plus one governing call, up to 21 per document.
  - On pages of up to about 20 paragraphs, every group is a single paragraph, so a 5-paragraph CoAuthor document costs about 6 calls.
  - The 170 s figure is per call, measured on the art essay's long groups. Short CoAuthor paragraphs will be faster per call but still need several calls.
  - A sample sized on "170 s per document" will run several times longer than planned, on one thread. The draft sets no CPU cap and no coordination with Sounding Line's counted lease. The 18 October packet used a lock file beside the shared slot directory for exactly this.
- **Evidence:**
  - Call count: `engine/tompathy_engine/preview/judgments.py` 100-150 (one call per group plus governing) and 153 ("At most 21 calls"); `goal_groups` at 159-167.
  - The 170 s figure: `/home/claude/TOMPATHY_DEMO_AND_ENGINE_PACKET_2026-10-18_v2.md` 71 ("Each goal call takes about 170 seconds on one thread") and 105.
  - The lock file: same packet, 134-137 (`tompathy-demo-prep.lock`).
  - Sounding Line's counted CPU lease: `/home/claude/SOUNDING_LINE_STAGE15_WEEK3_PACKET_2026-10-25.md` 33.
- **Fix:** Say "one call per paragraph group plus one governing call (up to 21); about 170 s per call on the art essay, less on short paragraphs; measure the first three documents". Set a cap on the sample (for example 3 CPU-hours or 20 documents, whichever comes first), and write the lock file beside the shared slot directory while it runs.

### N3. TE3's 50-content-word floor rests on a wrong picture of the grouping, and it blanks the demo page

- **Severity:** major. The stated rationale misdescribes the engine, and the rule produces no divergence marks on the bundled example.
- **Location:** TE3 line 129, "at least 50 content words ... it stops the one-paragraph priority group from winning on shortness."
- **What's wrong:**
  - The priority group is not the only single-paragraph group. `goal_groups` uses size `ceil((n - 1) / 19)`, or 18 when the priority paragraph sits mid-page. So on any page of up to about 20 regions, every group is one region.
  - The bundled example (`src/core/example.ts`: title plus nine passages, ten regions) gives ten one-region groups.
  - Under the engine's own content-word definition (the `surface.py` word pattern, its 32-word stoplist and its held-out rule), those groups have 3, 30, 34, 38, 41, 30, 38, 36, 35 and 37 content words. None reaches 50.
  - So no node can ever be marked divergent on the demo page. The same holds for most short essays and blog posts, whose groups are single paragraphs, often under 50 content words.
- **Evidence:** `engine/tompathy_engine/preview/judgments.py` 159-167; `src/core/example.ts` 18-29; `src/core/artifact.ts` 3-40 (one region per string); `engine/tompathy_engine/preview/surface.py` 10-13 and 50-52. The counts were recomputed with that pattern, stoplist and held-out rule.
- **Fix:** Replace the hard floor with a shrunk density: `(departures + k * page_rate) / (content_words + k)`, with k = 50 content words, then mark the top decile of shrunk densities. Short groups are then pulled toward the page rate instead of excluded. Correct the rationale to "single-region groups are common on short pages". Add a test on the example's engine reading (A4) that states how many marks it expects.

---

## 3. Minor findings, carried and new (24)

1. **Line 36, "`replay.py` reads per-change times and positions".** `replay.py` reads positions (text deltas) but never reads timestamps. Per-event times are read in `adapters/coauthor.py` 51 (`_time` on `eventTimestamp`). **Fix:** the extractor takes times from the raw events, as `coauthor.py` does.
2. **Lines 19-21.** "Every non-document node on one tier" holds only for preview readings (`previewGroups` is set only when the goals module ran; `src/App.tsx` 1810). `packet/goals.py` (admitted path) builds "governing goal" and "local goal" levels with multiple parents by region containment, not "one document node over paragraph groups". **Fix:** attribute the description to the preview path and give the admitted levels.
3. **Line 47, "As last fetched here (18 October)" (carried, m2).** **Fix:** "as last fetched in the curator's review clone (18 October)".
4. **Line 78, "`globalFindings` already reports them as 'descriptive'" (carried, m8).** `preview/findings.py` reports Sounding Line V2 as descriptive and V1 as constructed-tested, and EV1 and EV2 aren't in it. **Fix:** "already reports Sounding Line's V2 as 'descriptive'".
5. **Lines 56-58, amendment D.** `GlobalFinding` has no field for a ledger id or control status (`source, claim, number, interval, unit, evidenceStatus, link`; `model.ts` 305, `contract.py` 419-426), and TE2's `claim` object is added to preview items only. **Fix:** give `GlobalFinding` the same optional `claim` object in both schemas.
6. **Lines 79 and 102, "produced by the pinned reader and definition".** EV4 records the engine commit (`engine_pin` `5f3ad0a`) but not the reader identity. The engine's reader identity comes from whatever model revision was installed (`preview/readers.py` 22-36, 76), and Sounding Line's public export records say only that identities "agree". **Fix:** ask Sounding Line for the export's reader identity (model revision and manifest sha256) and compare it with `packet.preview.readers`.
7. **Lines 98 and 102-103.** One `claim` object per item, but phrase signatures get both EV1's and EV2's wording. **Fix:** make it `claims: []`, or give signatures EV2 only.
8. **Lines 100-104.** The marker `finding: "departure"` doesn't separate phrases from sentences. `summarize_deviation` rows carry no unit, and a 1 to 3 word sentence shares a span with its phrase (`render_deviation` deduplicates by span; `preview/build.py` 73-78). **Fix:** carry the unit from `surface.py` (`departure-phrase` or `departure-sentence`) and say which wins when a phrase is its whole sentence.
9. **Line 7 versus line 94.** `EvidenceBadge` is shared, and `ValueList.tsx` renders it (108, 280). The change is additive (value items never get the new status), but the curator is reworking that component. **Fix:** tell him `PreviewStatus.tsx` changes.
10. **Lines 123-125.** The draft doesn't say whether signature (recurring) departures count toward density, or which content-word definition applies. **Fix:** say whether signatures count, and use the engine's definition (not in `STOP`, not held) over covered regions.
11. **Line 137.** Residualising per-word departure "before grouping" changes the departure definition that TE2's EV1 badge is pinned to, and per-word scores exist only inside `surface.py`. **Fix:** residualise for the density count only, or drop EV1's badge from residualised departures.
12. **Line 146.** "Rare but predictable words" contradicts itself for a language-model score, since predictable means low surprisal. The test also needs reader scores, which CI lacks. **Fix:** "rare but routine for the topic (a repeated technical term)", built with a fake reader that returns stated per-word losses.
13. **Line 157, "shows when each part of it was written".** The preview fetches the 20 most recent revisions by default (`App.tsx` 357; `serve/app.py` 37), so older text has no entry. **Fix:** "when each part changed within the fetched window".
14. **Line 156, the matcher.**
    - `visible_text` drops `<ref>` tags, but the capture keeps inline citation markers: `content.ts` 158-162 excludes `.reflist`, not `sup.reference`.
    - So any changed paragraph containing a "[12]" marker fails the exact match.
    - **Fix:** strip bracketed citation markers from region text at match time. Don't change the capture, which would change anchors and cache keys.
15. **TE4 evidence.** `hide_usernames` leaves `excerpt` and `source` values untouched (`preview/makers.py` 14). **Fix:** say timeline evidence must not quote editor usernames.
16. **Line 167, pause marks "until PP2 licenses" (carried, m22).** PP2 licenses sentence-level divergence marks, not pauses. The cards that bear on pauses as attention are PP6 ("process marks locate what matters", Sounding Line packet 743) and PP3 (ground truth, 740). **Fix:** name PP6, or PP3 for "what she is doing now".
17. **Line 171.** `replay.py` exposes counts (`deltas`, `event_counts`) and `final_document`, not an ordered per-change list. **Fix:** test that the extracted changes rebuild `final_document` exactly, and that their count equals `deltas`.
18. **Line 42, "TE5's later classifier" shares the extractor.** A plan-role classifier reads final sentences; only plan-boundary pauses need per-change timing. **Fix:** "TE5's later pause layer", or drop TE5.
19. **Line 206, "both its comparators".** WC1 has three (token frequency, situation-conditioned frequency, Markov chain); the body at line 212 names the two that matter. **Fix:** match the header to the body.
20. **Line 219, "Say which of two things Sounding Line sends".** The agent can only record it, and line 230 expects "its definition", which Sounding Line's packet doesn't promise (line 821: "T4's adaptive rate"). **Fix:** "record which"; ask Sounding Line to add the definition.
21. **Line 234, W12 (carried, m26).** Ghost's cross-repository rows for ToMpathy (Ghost packet 591-594; "the same" covers W1, W2, W4, W6, W7, W8 and W10) don't include W12. **Fix:** add a matching row to Ghost's packet, or say "read from Ghost's final note".
22. **Line 235, W4 gloss.** W4 measures how many records it takes before a maker's deviation from her population shows (Ghost packet 476). **Fix:** keep "deviation from her population" in the gloss.
23. **Lines 192-194 with lines 57-58 and TE2.** The engine writes `field-tested` into packets and does the `findings.py` lookups, while the app resolves badges from its snapshot, and the draft doesn't say which wins. **Fix:** the rendered badge is the lower of the packet's status and the snapshot's; the engine and app read one snapshot file. Also, "B15's spec" (lines 218 and 235) has no file in the repository; name one.
24. **Line 252, citation (carried, m30).** `https://doi.org/10.1126/sciadv.adw5578` failed again (client error), so this is unverifiable without search. "Across two experiments" appears in no local source; `THEORY_RESEARCH_2026-10-25.md` grades the source "(A, press release)"; the press release isn't linked. **Fix:** keep "N = 2,582" and drop the experiment count until checked against the paper, or link the press release.

---

## 4. Checked and correct in the rewrite

- **"What the engine has today" (lines 16-38), apart from minors 1 and 2.**
  - At most 20 paragraph-group nodes plus one document node.
  - Only the authored safe example's sentence nodes use `span`; the production example's spans are Ghost readings, not nodes.
  - History-page outlines belong to "Artifact (unattributed text)" (`makers.py` 59-61, inserted before the goal module runs).
  - The departure selection, the prefix match, the frame shape and non-overlap rule, and the dormant inspection events all match the code.
- **TE1.** Hash file path and commit `4800d2675` are correct; Ghost's copy is in `ceb9859fa`; `-text` is the right attribute. Checking before committing is the right order.
- **TE2.**
  - Every file and symbol name is correct.
  - EV1: +0.073, interval +0.060 to +0.086, conditional on its covariates; permutation reference passes; surviving typed words only.
  - EV2: +1.38, interval 0.05 to 3.14; reassignment reference passes.
  - Both badge wordings are verbatim, and the interim FINDINGS ids exist.
- **TE3.** Counting from hypotheses' own spans, deduplicated, and restricting to `preview.coverage` are both correct. `coverage` is set by the deviation module.
- **TE4.** The frame limits, the matcher's location and rule, revision timing, owner captures being final text, and the PP1 timing rules quoted from Sounding Line's packet (lines 214-220) are all correct.
- **TE5 to TE9.** Correct as written, apart from minors 18 to 20 and 23.
  - TE6's pass thresholds, cache-key fact and render-time fix are right.
  - TE7's W1 time (12:00 PDT, 29 October) and the W12 note are right.
  - TE8's alphabet and gates are right.
- **Order and dates.** B13 first; W4 due Saturday 31 October (correct weekday); 22:00 PST on 1 November is 2026-11-02T06:00Z.
- **Style.** No em dashes, en dashes or other dash characters, and no hyphens used as dashes. None of the three banned words. The only non-ASCII characters are β and ρ.


---

# Theory document, round 2

# Re-check of the revised THEORY_RESEARCH_2026-10-25.md (round 2)

Draft re-checked: /home/claude/THEORY_RESEARCH_2026-10-25.md as revised (5,207 words, 371 lines). Line numbers below are the revised draft's. Round 1 findings: /tmp/claude-0/-home-claude/d83dcd99-5b90-5a62-a6cc-2bccc8ccc1ed/scratchpad/verify_theory_research.md

Repositories were read only at the same commits (sounding-line 8779df833, ghost-scale-sim 8165fb817, tp-review 5f3ad0a). As asked, I did not check cross-references to the Sounding Line and Ghost packets.

Web: 11 WebFetch calls, all on URLs or DOIs in the revised draft and their redirects, plus 10 WebSearch queries. No query, URL or header contained a personal identifier: searches used paper titles, quoted phrases and topic words, never author or user names. This search tool returns titles and links without snippets. A search can therefore suggest that a phrase exists in a document, but it cannot confirm a number. Search-only evidence is labelled that way below.

## Bottom line

- All 17 round-1 majors are resolved, except M17 (inline flags for thin sources), which is partly resolved; what remains of it is minor.
- The revision introduced 3 new majors: two in "What holds together" and one in E's anti-capture bullet.
- No Part 1 question leaks Part 2 content. Two borderline items remain: Q3's presupposition (my own suggested wording) and the revision note above Part 1.
- Minor findings now open: 22 (6 carried over or partly resolved from round 1, 16 new).
- Style passes: no em or en dash, none of the three banned words.

## 1. Round-1 majors, status

| # | Round-1 finding | Status | Note |
|---|---|---|---|
| M1 | Q3 leak (warning premise, "protect", "blind spot") | Resolved | Line 15 is neutral. Minor residual, see section 5 |
| M2 | Q2 leak ("how similar they seem") | Resolved | Line 13 is neutral; "gates" is his own term |
| M3 | B overclaim on EV1 | Resolved | Verdict line 66; scope quoted correctly from EV1_PAUSES_V1.md line 5 |
| M4 | GEN1 failed controls dropped | Resolved | Line 92 matches GEN1_COMPARISON_20261023.md lines 5 and 22 to 25 |
| M5 | C "untested directly" | Resolved | Line 88; the verdict uses no legend word (minor R1) |
| M6 | Length argument misdescribes GEN1 | Resolved | Line 99; the uncited threshold is gone; FIC3 recast on line 107 |
| M7 | Révész ratio misreported | Resolved | Line 78 |
| M8 | "Anger fires on a blocked want" | Resolved | Lines 57 to 58 |
| M9 | TCC model citation | Resolved | Siegrist, Earle and Gutscher 2003 abstract: "Trust is based on value similarity, and confidence is based on performance" (ideas.repec.org page in draft). Earle and Siegrist 2008 names the TCC framework |
| M10 | H "contested" calls | Resolved | Open 1 and Open 2, lines 182 to 183 |
| M11 | H markers against sacred values | Resolved | Lines 184 and 190 |
| M12 | J verdict | Resolved | Line 213 |
| M13 | L oxytocin replication | Resolved | Nave, Camerer and McCullough 2015 confirmed. Declerck author list fixed. New minor N12 on the hedge |
| M14 | M "holds up" | Resolved | Line 257. New minor N13 |
| M15 | Part 3 rules described as already in place | Resolved | Line 268 is accurate: none of the repos has the rules, and Ghost's AGENTS.md lines 11, 28, 38 and 871 say the reverse |
| M16 | "T3c confirms it" | Resolved | Line 238 |
| M17 | Header promises inline flags that don't exist | Partly resolved | Most are now flagged inline. Still missing for Roeser et al. 2025 (A), which carries two B claims, and Declerck et al. 2020 (A), which carries L's verdict, plus several supporting sources. See R2 |

## 2. Round-1 minors, status

| # | Topic | Status |
|---|---|---|
| 1 | Q1 near-leak | Resolved (line 11) |
| 2 | Verdict vocabulary | Partly resolved: "contradicted" added and E, F, L, M fixed; C and G still use no legend word (R1) |
| 3 | E "in expectation" and stress test | Resolved as worded, but my round-1 suggestion about the trade-off returning one level up was imprecise; see N4 |
| 4 | D Refinement 2, descriptive or normative | Resolved (lines 121 to 124) |
| 5 | Twyman physical similarity | Resolved (line 122) |
| 6 | Warmth is not value similarity | Resolved in D (line 117); reintroduced by the synthesis (NM1) |
| 7 | Saying-is-believing is an analogy | Resolved (line 125) |
| 8 | Missing Sources entries | Resolved. The Korean War figure and the length threshold were removed rather than sourced, which is fine |
| 9 | Johnson-Freyd and Freyd authorship | Resolved |
| 10 | Declerck authors | Resolved |
| 11 | Siegel ambiguity | Resolved |
| 12 | Kestemont | Resolved (line 94) |
| 13 | Goldstein-Stewart | Resolved (line 95) |
| 14 | Keramati and Gutkin | Resolved (line 171) |
| 15 | Brewer | Resolved (line 247) |
| 16 | Krajbich | Resolved (line 207) |
| 17 | Turner | Resolved (line 166) |
| 18 | Hubinger | Partly resolved: now a direct quotation whose exact wording I could not verify (R3) |
| 19 | Armstrong and Mindermann analogy | Resolved (line 59) |
| 20 | Amodio split | Resolved (line 202) |
| 21 | Medimorec and Risko | Resolved (line 71 matches the abstract) |
| 22 | Vaidis N and the essay-versus-neutral result | Resolved. Direction confirmed: Table 4 post-essay means of 2.60 (high-choice counterattitudinal) and 2.66 (low choice) against 2.14 (neutral), on a 1 to 9 scale, with the essays arguing for the position |
| 23 | Dechêne caveat | Resolved (line 229) |
| 24 | Maner placement | Resolved (line 153) |
| 25 | F simulation | Resolved (line 157) |
| 26 | J "same pattern" | Resolved (line 219) |
| 27 | "Labels didn't protect" | Resolved in J (line 219); the synthesis reverts to "warnings don't" (N2) |
| 28 | B absence claim | Resolved (line 75) |
| 29 | B uncited pushback | Resolved. Roeser et al. 2025 and Hayes and Flower 1983 both support the sentences (section 6) |
| 30 | I "best-supported" | Resolved |
| 31 | A dismissed offers | Resolved (line 62) |
| 32 | G Klein generalization | Resolved (line 167) |
| 33 | Card ID collisions | Resolved. FR1, PR1, TR3, TR3c, TR4, TR5, FIC1, FIC2 and FIC3 have zero existing uses in sounding-line at HEAD |
| 34 | Claim ledger tense and schema | Resolved (line 279) |
| 35 | Gear 3 approval | Partly resolved (R4) |
| 36 | Gilbert and Malone note | Partly resolved (R5) |

## 3. Round-1 unverified items, status

| # | Item | Status now |
|---|---|---|
| 1 | Klein et al. 2022 lab count | Resolved. cos.io announcement (in draft): "We recruited 21 labs across the U.S."; "the labs collected data from 2,200+ participants"; Study 1 of Greenberg et al. (1994), worldview defense, not replicated. Line 167 matches |
| 2 | Williams-Ceci et al. 2026 | Resolved at press-release level. Cornell release, 11 March 2026: two experiments, more than 2,500 participants, autocomplete suggestions leaning to a set position, and warnings before or after writing did not reduce the shift. Line 219 matches |
| 3 | Echterhoff 2005, two weeks and trust mediation | Partly. The two-week claim is now attributed to Higgins and Rholes 1978 via Echterhoff, which is the right attribution. A full-text copy of Echterhoff et al. 2005 appears in search results, so a full reading is plausible, but I could not read it. "Mediated by trust" (line 125) is unverified |
| 4 | Jakesch figures (twice as likely, d about 0.2, mostly unnoticed) | Still unverified; the search returned titles only |
| 5 | Wu et al. 2018, r ≥ .95 | Still unverified |
| 6 | Houlihan et al. 2023, twenty emotions | Search only: the open-access PMC copy comes back for a query including "20 emotions" |
| 7 | Siegel et al. 2018 (Psych Bull), 202 studies | Search only: the paper's PDF and PMC copy come back for the exact phrase "202 studies" |
| 8 | Balliet et al. 2014, d = 0.32 | Search only: the paper's repository record comes back for the exact phrase |
| 9 | Cameron et al. 2019 | Resolved. APA release (in draft): 11 experiments, more than 1,200 participants; being told they were good at empathy raised empathy choices. Line 217 matches |
| 10 | De Dreu et al. 2011 | Still unverified (PNAS blocks fetches) |
| 11 | Allport 1937 quotation | Search only, fairly strong: the exact phrase returns the Classics in the History of Psychology reprint of "The Functional Autonomy of Motives" (psychclassics.yorku.ca/Allport/autonomy.htm), so the source is the 1937 article, not the book |
| 12 | Tetlock 2003 organ sales | Still unverified |
| 13 | Cohen et al. 1996 | Still unverified |
| 14 | Kruglanski et al. 2018 | Still unverified |
| 15 | Kuppens 2003, Berkowitz 1989 | Still unverified, now flagged inline as abstract only |
| 16 | Gilbert and Malone DOI | Still unverified; see R5 |
| 17 | Korean War figure | Removed from the draft |
| 18 | Length threshold | Removed from the draft |

Two more unverified items: Schweitzer et al. 2006's "unless deception had come first" (line 152). My unverified recollection is that deception accompanied the untrustworthy acts rather than preceding them. And Roeser et al. 2025's first author, which the cited NSF page does not show.

## 4. New errors introduced by the revision

### New majors

**NM1. The synthesis contradicts D on the number and content of the channels**
- Location: line 36 ("Read together, the verdicts below fit one shape: two channels and a gate") and line 39 ("The ends channel (benevolence, integrity). What someone is after shows where acting costs them").
- What's wrong: D says "Refinement 1: two channels may be too few" (line 118). It separates integrity from benevolence (line 119) and says "warmth isn't the same as shared values" (line 117). The synthesis keeps two channels by putting benevolence and integrity together under an "ends channel". Its content is what someone is after, which is neither benevolence (goodwill toward the reader) nor integrity (principles the reader accepts). The frame Abraham reads first re-merges three constructs that D says to keep apart, and D's own refinement contradicts "fit one shape: two channels".
- Fix: Write "two channels, possibly three, and a gate". Label the second channel by its content, for example "ends (what they are after, and how close it is to yours)", and add "D suggests benevolence and integrity may need to be separate from it."

**NM2. "Where it doesn't gel yet" misstates the F and J verdicts**
- Location: line 41: "Three claims aren't yet stated so that data could count against them: persistence at the top (G), betrayal converging on 'alone' (F), and declining to model as a filter (J)."
- What's wrong: J's verdict (line 213) says filtering is "untested, and the warning results cut against it", so data already count against it. F's verdict is "untested" (line 148), which the legend defines as "nobody has run the test", and F names what would count against the claim in simulation (line 157). Only G is flagged as at risk of being unfalsifiable (line 161). The summary tells him that two testable claims, one of them already under pressure from data, are unfalsifiable as stated.
- Fix: "One claim isn't yet stated so that data could count against it: persistence at the top (G). Two are stated but untested: betrayal converging on 'alone' (F, testable first in simulation) and declining to model as a filter (J, where the warning results already cut against it)."

**NM3. E's anti-capture bullet gets both mechanisms backwards for the case that matters**
- Location: line 141: "If you meant that a reader who discounts stale history can't be held by an old reputation, volatility-adaptive readers do exactly that, and faster updating about bad agents is the asymmetry such a mechanism needs."
- What's wrong, part 1: A volatility-adaptive reader discounts old history only as much as the volatility it has inferred. A long, consistent record lowers that estimate and slows the reader's updating, so the reader is easier to hold with the old reputation. That is the long-con route to capture. Behrens et al. (abstract, line 134) is the finding that learning rates track inferred volatility, which falls in stable periods.
- What's wrong, part 2: Siegel et al. 2018 (Nature Human Behaviour) found that beliefs about bad agents are more uncertain and so shift more readily. The authors note this "could support forgiveness when a negative first impression turns out to be wrong" (abstract, fetched in round 1). That protects against being held by an old bad reputation. For the more likely meaning of capture, being held by an old good reputation while someone exploits it, the reader needs fast updating about agents believed good. That is the opposite of the asymmetry reported.
- Why the hedge doesn't help: "I'm not sure that's what you meant" covers the interpretation of "anti-capture", not the reasoning, which fails under the bullet's own reading whenever the old reputation is good.
- Fix: "If you meant a reader who can't be held by an old reputation: volatility-adaptive readers help only after they have seen change. A long, consistent record makes them slower, which is how a good reputation captures them. Siegel et al.'s asymmetry (beliefs about bad agents update faster) protects against an old bad reputation, not an old good one. Resisting capture by a trusted source needs fast updating about agents believed good, the opposite of what that study found. Say which you meant."

### New and remaining minors (22)

Remaining or partly resolved from round 1:

- R1. Verdict vocabulary. C's verdict (line 88, "tested directly in two small designs ...") and G's (line 161, "defensible", "at risk of being unfalsifiable") use none of the five legend words. For C, "untested at adequate size, no advantage detected" would fit. For G: "untested as psychology; at risk of being unfalsifiable".
- R2. Inline flags (M17 residual). The header (line 3) promises inline flags, but these sources marked (A) or (N) in Sources carry Part 2 sentences unflagged: Roeser et al. 2025 (lines 71 and 77), Declerck et al. 2020 (line 250), Bouchard 2008 (line 163), Turner et al. 2021 (line 166), Fiske et al. 2007 and Sperber et al. 2010 (line 117), Plant and Devine 1998 (line 205), Krajbich et al. 2015 (line 207), and Lazarus 1991 and Moors et al. 2013 (line 48). Add "(abstract)" or "(not checked)" after each, or soften the header promise.
- R3. Hubinger quotation (line 164). "humans tend not to place explicit value on evolution's objective" could not be verified. An exact-phrase search for the full sentence did not return the paper; a search for a shorter fragment returned the arXiv PDF as the top hit, which is weak evidence. A direct quotation must be exact, so check it against the PDF or paraphrase.
- R4. Gear 3 (line 288). "Handing over the packet is the per-use approval the repository requires." Sounding Line's AGENTS.md line 374 requires "the curator's explicit per-use approval". Approval implied by handing over is weaker than explicit approval. Make it an explicit opt-in, for example "If you approve this Gear 3 use (up to $10), say so when you hand over the packet; otherwise the agent skips this section."
- R5. Gilbert and Malone (line 358). The "DOI from memory" note is gone. The entry now has no marker, so under the Sources header it reads as "read in full or in large part", which is doubtful for an APA paper the pass couldn't fetch. Add "(not checked)", and add the DOI 10.1037/0033-2909.117.1.21 only after verifying it.
- R6. Q3 presupposition (line 15). "What, if anything, stops a person absorbing from a source they distrust?" This is my round-1 suggested wording. On re-reading, "if anything" hints that the answer may be "nothing", which is J's result. Optional: "What determines what a person absorbs from a source they distrust? What would declining to model someone do to that?"

New:

- N1. Revision note above Part 1 (line 3). "Several verdicts are now weaker" previews Part 2. The pointer to `claude/VERIFICATION_2026-10-25.md`, which contains the answers, sits above the questions and invites him to read it before his theory pass, which is the pre-emption he asked to avoid. Move the note below the Part 2 break or to the end, and keep only "Answer Part 1 before reading further" above Part 1.
- N2. Synthesis, the gate (line 40). If uptake runs on trust and perceived similarity, a bias warning should lower trust and narrow the gate. That warnings don't help is at least as much evidence that this uptake bypasses the gate (fluency, self-generation) as that "the gate never consults the label". The Cornell release adds that a group given the same arguments as a list, instead of co-writing, shifted less, which points to co-writing itself. "Warnings don't" is also categorical where J says "not detected". Suggested: "If that's right, warnings should help when they lower trust; that they weren't detected to help suggests part of uptake bypasses the gate, through fluency or through writing the words oneself. Which is a conjecture to test."
- N3. Synthesis compression (lines 38 to 39). "More history helps a reader with the right model of change" overstates E's "never makes the current estimate worse, in expectation" and drops E's caveat. "Where an emotion-like signature turns the block into evidence" drops A's requirement of a model of how emotions arise. Use "doesn't hurt, in expectation" and add "given a model of how emotions arise".
- N4. E stress test (line 140) and verdict (line 132). This corrects my own round-1 suggestion. Learning volatility from history does not by itself bring back a penalty for more history: with a correctly specified hierarchical model, more history improves the volatility estimate too. The trade-off returns one level up only when the reader's model of how volatility itself changes is wrong. Line 143 already says this for W8 ("only when it underestimates volatility"). By the legend, this bullet is not a stress test of his claim, since it partly rescues the claim. "Contested" here rests on a theoretical argument, not on empirical evidence. Suggested: "One level up: a reader's model of how volatility itself changes can be wrong, and no reader knows it for sure, so the penalty can return in practice." Call the verdict "contested on theory".
- N5. Legend against use (line 32). "Objections carry one of two labels", but A's "Against the strong form", B's "Pushback", G's "strongest objection" and J's "objection that matters" carry neither. Label them, or change the legend to "some objections are labelled".
- N6. ScholaWrite (line 82). "Recovered at near chance" holds only for the unvalidated zero-shot reader: FINDINGS.md L161, lines 33825 to 33845, gives 0.063 to 0.115 macro-F1 against mechanical floors of 0.04 to 0.08. Fine-tuned classifiers reached about 0.58 weighted F1 on the faithful arm (TODO.md line 3619). Suggested: "which zero-shot readers recovered near the floors and fine-tuned classifiers recovered well above them".
- N7. C, lines 96 to 97. "That is the environment problem you suspected" equates an instrument failure (failed fake-writer references) with his worry about the writing environment. The failed controls also aren't a reason that stories in particular hide authors. Move item 1 out of the "Why CoAuthor might hide authors in stories" list into a separate line about GEN1's sensitivity, and let him say what he meant by environment.
- N8. D, line 114. In "(Siegrist, Earle & Gutscher 2003; Earle & Siegrist 2008, abstract)" the "abstract" tag is ambiguous. Sources marks the 2003 paper (N), but it was checked at abstract level on ideas.repec.org, so (A) is right. The 2003 DOI is 10.1111/1539-6924.00349 (per that page) and could be used as the link.
- N9. Sources marker (N) (line 297). "Not rechecked in this pass" is the wrong label for sources first added in this pass: Lazarus 1991, Flower and Hayes 1981, Siegrist, Earle and Gutscher 2003. Use "(not checked)" or the real status.
- N10. H, line 190. "A means that persists after devaluation without affect is a habit (Dickinson 1985)": "without affect" is the pass's addition, not Dickinson's. This was already in the first draft and I missed it in round 1. Use "A means that persists after devaluation is a habit (Dickinson 1985); on the pass's proposal, one without affect of its own."
- N11. L, line 252. "If trust runs on perceived value similarity, and uptake on shared reality with trusted audiences, then bonding reduces how much people model the out-group" is a non sequitur: Waytz and Epley's finding is empirical and does not follow from those premises. Use "Add that bonding reduces how much people model distant others (Waytz & Epley 2012, secondary), and parochialism follows without a hate term."
- N12. L, line 251. "As far as this pass found, the in-group result itself hasn't been replicated." A title-only search surfaces at least one conceptual follow-up, "Oxytocin increases liking for a country's people and national flag but not for other cultural symbols or consumer products" (PMC4122242). I did not read it. Use "no direct replication found; conceptual follow-ups exist and were not reviewed".
- N13. M, line 259. "No study yet measures departures that resist group sanding" is an absolute absence claim from a search that ran out. Add "that this pass found".
- N14. K, line 234. "Choice did nothing" is categorical for a non-significant difference. Use "choice made no detectable difference" (the study is large, so this is strong).
- N15. K, line 238. "Padmakumar & He's randomized arms": the abstract describes "a controlled experiment" and does not say how writers were assigned. Use "controlled arms" unless randomization is confirmed.
- N16. The gate, line 40, and L, line 252, support each other. The synthesis cites L for the gate, and L's route assumes the gate. Cite D alone for the gate, or say both rest on the same premise.

## 5. Part 1 leak check (round 2)

- Q1 (line 11): no leak.
- Q2 (line 13): no leak; "gates" is his own term (D, line 125: "an analogy for your gate").
- Q3 (line 15): no content leak. The borderline presupposition is in R6.
- Above Part 1 (line 3): not a question setup, but "Several verdicts are now weaker" and the link to the verification document precede the questions (N1).
- "What holds together" sits below the break, so it is not a Part 1 leak.

## 6. Sources list check (new and changed entries)

| Entry | Checked how | Result |
|---|---|---|
| Lazarus 1991, 10.1037/0003-066X.46.8.819 | Not checked (APA) | The DOI pattern fits American Psychologist 46(8):819; marked (N), see N9 |
| Flower and Hayes 1981, 10.2307/356600 | Not checked (JSTOR blocks) | Marked (N), see N9 |
| Hayes and Flower 1983, ERIC ED240608 | Full text | "A Cognitive Model of the Writing Process in Adults", NIE final report, 11 October 1983. Supports line 79: "the EDITING process is triggered automatically ... it will interrupt any other ongoing process" (scan reads "triggereo") |
| Roeser et al. 2025, NSF PAR 10614280 | Abstract | "Typing in tandem: Language planning in multisentence text production is fundamentally parallel", JEP: General 154(7):1824-1854. Six keystroke datasets from child and adult writers; "strong evidence in favour of the parallel view across all datasets"; sentence-initial intervals longer than word-initial "when pausing occurred"; boundary intervals "often too brief to plausibly represent time to plan". Supports lines 71 and 77. The page shows no authors or DOI and says the full text opens 1 July 2026 |
| Siegrist, Earle and Gutscher 2003 (RePEc) | Abstract | Confirmed: Risk Analysis 23(4):705-716, DOI 10.1111/1539-6924.00349. Should be marked (A), see N8 |
| Earle and Siegrist 2008 (RePEc) | Abstract | Confirmed: IJGEI 8(1/2):17-29, presents the TCC framework. The abstract does not itself define trust and confidence; the 2003 paper carries that |
| Klein et al. 2022 announcement (cos.io) | Full page | Confirmed (section 3) |
| Cameron et al. 2019 APA release | Full page | Confirmed (section 3) |
| Williams-Ceci et al. 2026 Cornell release | Full page | Confirmed (section 3) |
| Padmakumar and He 2024, arXiv 2309.05196 | Abstract | Confirmed title, three conditions (GPT-3, InstructGPT, none). arXiv v1 is 2023 (v3 July 2024); "randomized" not stated (N15) |
| Nave, Camerer and McCullough 2015, 10.1177/1745691615600138 | Abstract | Confirmed: "Does Oxytocin Increase Trust in Humans? A Critical Review of Research", Perspectives on Psychological Science 10(6):772-789: "the cumulative evidence does not provide robust convergent evidence that human trust is reliably associated with OT" |
| Declerck, Boone, Pauwels, Vogt and Fehr 2020 | Abstract (round 1) | Confirmed; needs an inline (A) flag (R2) |
| Higgins and Rholes 1978 (S, via Echterhoff) | Not checked | Attribution plausible |
| Gilbert and Malone 1995 | Not checked | Needs a marker (R5) |

Every in-text citation in the revision has a Sources entry.

## 7. Style

Pass. No em dash, en dash or other dash characters; none of the three banned words in any form. The only non-ASCII characters are é (4), ê (2) and ≥ (1).

## 8. What this round used

WebFetch (all URLs in the revised draft):
- https://www.cos.io/blog/many-labs-4-failure-replicate-mortality-salience-effect-and-without-original-author-involvement
- https://www.news.cornell.edu/stories/2026/03/ai-assistants-can-sway-writers-attitudes-even-when-theyre-watching-bias
- https://www.apa.org/news/press/releases/2019/04/empathy-mental-effort
- https://par.nsf.gov/biblio/10614280
- https://doi.org/10.1177/1745691615600138, then https://journals.sagepub.com/doi/10.1177/1745691615600138
- https://ideas.repec.org/a/wly/riskan/v23y2003i4p705-716.html
- https://ideas.repec.org/a/ids/ijgenv/v8y2008i1-2p17-29.html
- https://www.smsu.edu/resources/webspaces/academics/collegenow/ED240608.pdf
- https://arxiv.org/abs/2309.05196
- https://journals.sagepub.com/doi/10.1177/25152459231213375 (Vaidis Table 4 means)

Search results relied on (titles and links only):
- [Classics in the History of Psychology: Allport, functional autonomy](https://psychclassics.yorku.ca/Allport/autonomy.htm), the exact-phrase match for the Allport quotation
- [Risks from Learned Optimization (arXiv PDF)](https://arxiv.org/pdf/1906.01820), top hit for a fragment of the Hubinger quotation; full-sentence search did not return it
- [Oxytocin increases liking for a country's people and national flag ... (PMC4122242)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4122242/), conceptual follow-up for N12
- [Echterhoff, Higgins and Groll 2005, full-text PDF](https://www.uni-muenster.de/imperia/md/content/psyifp/aeechterhoff/wintersemester2011-12/seminarsozialekognitionundattribution/echterhoffhigginsgroll_jpsp2005.pdf), showing a full reading was possible
- [Siegel et al. 2018 PDF](https://www.affective-science.org/pubs/2018/siegel-et-al-fingerprints-2018.pdf) and [PMC5876074](https://pmc.ncbi.nlm.nih.gov/articles/PMC5876074), returned for "202 studies"
- [In-group favoritism in cooperation: a meta-analysis (record)](https://dare.uva.nl/id/6a43594a-d6ad-40d8-87f3-4f3c413629f2), returned for "d = 0.32"
- [Emotion prediction as computation over a generative theory of mind (PMC10239682)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10239682/), returned for "20 emotions"
- [Co-Writing with Opinionated Language Models (arXiv PDF)](https://arxiv.org/pdf/2302.00560); no figures confirmable without snippets


---

# Theory document, round 3

# Round 3 check of THEORY_RESEARCH_2026-10-25.md

Draft checked: /home/claude/THEORY_RESEARCH_2026-10-25.md, third revision (5,436 words, 373 lines). Line numbers are this revision's. Earlier rounds: verify_theory_research.md and verify_theory_research_r2.md in the same scratchpad folder.

Method: I read the whole revision and checked every changed passage against my round-2 findings. I needed no searches and no fetches: every new factual claim either repeats something verified in rounds 1 and 2 or is a packet description you asked me not to check. The repository was read only. I confirmed that FX1 is an existing Tier 4 holdout card (sounding-line docs/design/stage-15/drive/PACKET_20261017_PUBLIC.md line 66: "Tier 4, confirmation: frozen now, run after the talk on locked holdouts (FX1, and Padmakumar & He's writers, section 5)").

## Result

- NM1, NM2 and NM3 are resolved.
- Of the 22 minors, 21 are resolved and 1 is partly resolved: three inline flags are missing, and one of the three was dropped in this revision.
- The changed passages contain no new major error.
- Part 1 has no leak.
- Style passes: no em or en dash, none of the three banned words; the only non-ASCII characters are é, ê and ≥.

## 1. New majors from round 2

| # | Status | Evidence |
|---|---|---|
| NM1 | Resolved | Line 38: "two channels, possibly three, and a gate". Line 41 names the ends channel by its content and says "D suggests benevolence and integrity may need to sit apart from this channel, which would make three." |
| NM2 | Resolved | Line 43 now matches F (line 150) and J (line 215): G is not yet falsifiable as stated; F and J are stated but untested, and J's warning results already cut against it. |
| NM3 | Resolved | Line 143 now gives the correct directions for volatility-adaptive readers and for Siegel et al.'s asymmetry, and asks which meaning he intended. |

## 2. The 22 minors from round 2

| # | Status | Evidence |
|---|---|---|
| R1 verdict vocabulary | Resolved | C (line 90): "untested at adequate size"; G (line 163): "untested as psychology ..."; E (line 134): "contested on theory" |
| R2 inline flags | Partly resolved | Added for Roeser (lines 73, 79), Declerck (252), Bouchard (165), Turner (168), Fiske and Sperber (119), Plant & Devine (207), Krajbich (209), Lazarus and Moors (50). Still missing: see section 3 |
| R3 Hubinger quotation | Resolved on your check | Line 166 cites section 1.1; Sources line 340 says "quotation checked against the PDF". I could not confirm the wording independently (search returns titles only) |
| R4 Gear 3 approval | Resolved | Line 290 asks for explicit per-use approval at hand-over and says the agent skips Gear 3 otherwise |
| R5 Gilbert & Malone marker | Resolved in Sources | Line 360 is (NC); the missing inline flag is counted under R2 |
| R6 Q3 presupposition | Resolved | Line 15 |
| N1 note above Part 1 | Resolved | Line 3 keeps only "Answer Part 1 before reading further"; the revision note moved below the break (line 25) |
| N2 gate conjecture | Resolved | Line 42 |
| N3 synthesis compression | Resolved | Line 40 ("doesn't hurt, in expectation") and line 41 ("evidence only given a model of how emotions arise") |
| N4 E stress test and verdict | Resolved | Line 134 and line 142, relabelled "Partly for you, one level up", with the misspecification condition stated |
| N5 legend against use | Resolved | Line 34: "Where it matters, an objection carries one of two labels" |
| N6 ScholaWrite | Resolved | Line 84 (zero-shot near the floors, fine-tuned much better) matches FINDINGS.md L161 and TODO.md line 3619 |
| N7 C environment | Resolved | Line 98 is now a separate sensitivity bullet and asks what he meant |
| N8 D inline and Sources for 2003 | Resolved | Line 116; Sources line 323 is (A) with DOI 10.1111/1539-6924.00349, which matches the RePEc record fetched in round 2 |
| N9 (N) marker | Resolved | Line 299 now uses (NC), "not checked in this pass" |
| N10 Dickinson attribution | Resolved | Line 192 |
| N11 L non sequitur | Resolved | Line 254 |
| N12 L replication hedge | Resolved | Line 253 |
| N13 M absence claim | Resolved | Line 261 |
| N14 "choice did nothing" | Resolved | Line 236: "choice made no detectable difference" |
| N15 "randomized arms" | Resolved | Line 240: "controlled arms ... It doesn't run this week" |
| N16 circular support | Resolved | The gate (line 42) cites D only; L (line 254) cites D |

## 3. Open minor (1)

**R2 residual: three inline flags are still missing, against the promise on line 25.**
- Line 25 says: "Where a claim rests on an abstract, a press release, a secondary source or a source not checked in this pass, it says so inline."
- Line 71: "(Flower & Hayes 1981; Hayes 2012, abstract)". Flower & Hayes is (NC) in Sources (line 309) but carries no inline flag.
- Line 218: "(Gilbert & Malone 1995)". It is (NC) in Sources (line 360) but carries no inline flag.
- Line 236: "(Vaidis et al. 2024, 4,898 recruited)". The inline "abstract" flag was present in round 2 and was dropped in this revision; Sources (line 367) still says (A).
- Fix: write "(Flower & Hayes 1981, not checked; Hayes 2012, abstract)", "(Gilbert & Malone 1995, not checked)" and "(Vaidis et al. 2024, 4,898 recruited, abstract)". If you count the round-2 Table 4 reading as more than abstract-level, change Vaidis's Sources marker instead and leave line 236 as it is.

## 4. New errors in the changed passages

None found. Checked: the synthesis (lines 36 to 43), the verdicts for C, E and G (lines 90, 134, 163), E's bullets (lines 142 to 143), the Echterhoff wording (line 127), the Schweitzer wording (line 154), the Hubinger citation (line 166), the Dickinson sentence (line 192), L (lines 252 to 254), M (line 261), Gear 3 (line 290), and the Sources entries. Two notes, not counted as findings:
- Line 25 says "two rounds of independent checking". After this round it should say three, if the note stays.
- Line 63: "level-shifted and habit aliases" is packet vocabulary that Part 2 doesn't define. A short gloss would help him if he reads the brief before the Ghost packet. Something like: an alias is a different want that produces the same record.

## 5. Part 1

No leak. The three questions (lines 11, 13, 15) are neutral and use only his own terms. Above Part 1 there is only the instruction to answer first (line 3) and the unchanged framing lines 5 and 7.

## 6. Still unverified (carried over, unchanged passages)

These were open after round 2 and weren't in the changed passages: the Jakesch figures (line 233), Wu's r ≥ .95 (line 51), De Dreu 2011, Tetlock's organ-sale reframing (line 186), Cohen 1996, Kruglanski, and Kuppens and Berkowitz (flagged inline as abstract only). They need someone with publisher access.


---

# Sounding Line packet, round 2

# Re-check, round 2: Sounding Line Stage 15 week 3 packet

**What was checked.**
- The revised draft `/home/claude/SOUNDING_LINE_STAGE15_WEEK3_PACKET_2026-10-25.md` (1,096 lines, 15,080 words, sha256 `cef39ea0...`, saved 11:22 PDT).
- Against the Sounding Line repository at `8779df833` and the Ghost repository at `8165fb817` (both unchanged since round 1, read only).
- For cross-references, the current Ghost draft (sha256 `a058890c...`, 11:17 PDT) and ToMpathy draft (sha256 `9cf99142...`, 11:19 PDT).
- Line numbers in parentheses refer to the revised SL draft unless marked otherwise.
- I judged the packet itself; I didn't read the fixer's notes.
- Web use: draft-cited URLs only (DOI redirects followed), plus 4 of the 8 allowed searches. Some search results gave titles only, and a few DOI pages were blocked; those claims are marked "unverified" below.
- No repository or draft was modified.

**Bottom line.**
- **Round 1's 12 majors:** 11 resolved. M9 (TR5) is resolved as specified (the terms are now defined and a support count is added), but the fix introduced a new confound, reported as N1.
- **Round 1's 41 minors:** 37 resolved, 4 partly resolved.
- **New:** 2 major, 26 minor.
- **ID collisions:** none.
- **Dates, times and arithmetic:** all correct.
- **Style:** clean (no em or en dashes, none of the three banned words).

---

## 1. Status of round 1's findings

### Majors

| # | Finding | Status | Note |
|---|---|---|---|
| M1 | ScholaWrite "never analysed" | Resolved | New section 1 row (176) and PP3's prior-work list (317 to 321), comparators (325) and 15-way expectation (328). Residual wording is in new minor 5 |
| M2 | Rule 5 misquoted; rule 5's scope | Resolved | Section 0.4 (121) and section 0.2 (45) now attribute the flag correctly and keep rule 5 for non-identification controls. Residuals are in new minors 2 and 3 |
| M3 | "as A0 already did" | Resolved | Section 0.6 (160) and section 5's data-transfer list (878 to 886) |
| M4 | T3c estimand and FX1 holdout | Resolved | TR3c (686 to 692) is frozen this week and runs at Tier 4 in one read with FX1, with an explicit cross-session design and a labelled within-session fallback. Residual is in new minor 16 |
| M5 | E3 identification underpowered | Resolved | FR1 (511 to 530) replaces identification with self-proximity and adds a support count and a calibration. The calibration has a new problem (new minor 11) |
| M6 | WC2 ratio and kept-span reference | Resolved as asked | WC2 now routes on embedding plus word overlap, matches window starts and floors the ratio's denominator. But the overlap discriminator I proposed is flawed: see N2 |
| M7 | PP3's route and guards | Resolved | PP3's route is now "ScholaWrite only" (331); GOAL serves WC1 only (912); the pre-mortem guard was changed (975) |
| M8 | CA3 undefined | Resolved | Frozen leave-annotator-out value prototypes, a cosine score, a per-value AUC and a 5% prevalence floor (596 to 599). Residual is in new minor 15 |
| M9 | TR5 undefined, no support | Resolved as specified, superseded by N1 | Terms are defined and a support count is set (649 to 653), but the new outcome definition is confounded by construction |
| M10 | E4 predictability | Resolved | PR1 adds a context-only reference, an examined-against-fast contrast, a support count and D20's prior (539 to 545). Residual is in new minor 13 |
| M11 | T4 sign | Resolved | "log-loss of (a) minus log-loss of (d)" (707); BOCPD moved to a secondary (706) |
| M12 | B against rule 2 | Resolved | B amends row 9 and rule 2 explicitly and routes data defects to S3 and cost to S4 (67 to 78). Residual is in new minor 1 |

### Minors

37 are resolved: 2 to 9, 11 to 28, 30 to 35, and 37 to 41. Highlights:
- Section 0.3 C now caps follow-ups at three, adds one generation only, and excludes holdouts from `.r`.
- `.ic` is the new instrument-check suffix, and `.c` keeps its 17 October meaning.
- The ledger fields match Stage 4 and 5, and ruling 7 is restored.
- EV3's typed variant and GEN1's rhythm fakes are reported.
- WA0 requires raw and residualised variants under both tests.
- PP1 cites TC and D17, adds the mechanical indicator and defines hesitation.
- PP2s is split out, and PP4's gate is fixed.
- WB1 has the per-third sensitivity; WC1's primary comparator is now the Markov chain.
- Canonical choices are the default; TR3's placebo is frequency-matched on WB1's split.
- CA0 has the shared-prompt fallback; CA4 has a primary; CA5 is centred within rater.
- VAL has a sample, a pooled κ and a prevalence rule.
- The `budget.py` constants and reconcile-before-next-node are listed.
- The rung prompt fix uses fresh items; AUTH's rung is excluded from FIC1's primary.
- All of section 2.9's gates are fixed.
- FIC2 states its changes; FIC3 has 6,000 words, a frozen essay frame and corrected power figures.
- WE1's dictionary is intake 8; D37 drops the V5 share; D9 is dropped.
- The section 1 wording is fixed; the cross-repository rows match both companions.
- Sources are fixed: Le et al.; ICLR 2026 is confirmed on the dataset card.
- ABC-NL1 is reworded, IteraTeR is confirmed as RoBERTa-large, WD2's position term is added, the permutation count is stated, TR5's assignment claim is softened, and a drain addendum is added.

Four are partly resolved:
- **1 (follow-up caps).** "One exploratory card `.x` ... inside the cap of three" (89) has no rule for a positive parent that already registered three. Say `.x` replaces the last-registered follow-up, or is registered only when fewer than three exist.
- **10 (PP1 fallbacks).** ScholaWrite is allowed "PP2's and PP4's within-writer contrasts" (285). PP4's primary is a between-writer split-half reliability across prompts (345), which ScholaWrite (5 papers, project-scoped IDs) can't supply. Drop PP4 from the ScholaWrite fallback.
- **29 (DR1 controls).** The construction (926) treats date, random and directed orders as exchangeable. They aren't:
  - the random arm is a mean over 200 orders, while the other two are single sequences;
  - date order is already known to be slower (3.59 against 1.79 sessions).
  
  Permuting labels across them inflates the null, so the test is conservative and low-powered. A planted order effect checks power, not size. Replace it with a randomization test: rank the directed sequence among that writer's 200 random orders, combine ranks across writers, and validate size on a no-effect plant.
- **36 (WA1's audit claims).** "Worse than uniform" is now correctly flagged as unfiled (221). But "Stage 14's personal-adapter rounds took their 'true choice' labels from that field" (220) is still unverified in the repository: the Stage 14 receipts say only "recorded selection" (for example `P03_QWEN_ACCEPTED_THIRD_MAIN_PUBLIC.json`: "recorded selection not in multi-option support"). Let WA1a establish it, or cite the source.

---

## 2. New findings

### N1. TR5's primary is confounded by construction (major)

- **Location.** Section 2.6, TR5 (649 to 661):
  - "Window. The 5 menus before and after the event, inside the session."
  - "Run length. The number of consecutive accepted-and-kept suggestions before the event (kept: at least 80% of the accepted characters still present at session end)."
  - "Outcomes. Her acceptance rate ... over the 5 menus after, minus the 5 before."
  - "Primary. The drop in acceptance after a failure that follows a long run, minus after a short run".
- **What's wrong.**
  - **Regression to the mean.** The run of consecutive acceptances sits inside the 5-menu pre-window that is the outcome's baseline. A long run forces a high pre-window acceptance rate (near 100% once the run reaches 5). A short run means a recent non-acceptance and a lower pre-window rate. Post-window acceptance regresses toward her mean either way. So "drop after long minus after short" is positive by construction, with no change in trust at all. The curator's prediction (a larger drop after a long run) and the stationary-Bayesian rival (buffering) both yield a positive primary, and the test can't separate them.
  - **Post-treatment classification.** "Kept" is judged at session end. Accepted text she deletes after the failure (plausibly because of it: the betrayal account predicts re-checking earlier AI text) turns a long run into a short one. The grouping variable then depends on her reaction to the event.
  - This is the definition I suggested in round 1 ("at least k consecutive accepted-and-kept suggestions"). Combined with the new before-and-after outcome, it creates the confound.
- **Evidence.** Draft lines 649 to 661. Sessions average 12.0 menus (16,855 decisions over 1,399 sessions, `PACKET_20261017_PUBLIC.md` line 20). D38's window rule is "up to ten completed pre-event and strictly later menus, with at least five on each side" (`D38.md` line 16).
- **Suggested fix.**
  - Define "kept" at the moment of the event (at least 80% of the accepted characters still present when the failure occurs).
  - Measure the failure effect against matched non-failure controls: kept acceptances by the same writer, at a similar session position, after a run of the same length. Compute the same after-minus-before change for both, and take failure minus control within run-length bins.
  - The primary is then long minus short on that difference-in-differences. Report the raw drops beside it only as descriptives.

### N2. WC2's route uses content-word overlap, which can't separate wording from content (major)

- **Location.** Section 2.4, WC2: "Word overlap. The same contrast on content-word overlap with the deleted span" (500); "Same end, new means: the embedding advantage above context ... and word overlap within the band of context" (503); "Lingering taste: the embedding and word-overlap advantages both above context. 'The wording lingers ...'" (504).
- **What's wrong.** The central "same end, new means" case is a writer who deletes the AI's span and makes the same point in her own words. That keeps the span's key content words (its nouns and topic terms), so content-word overlap rises above context. The route then labels her case "the wording lingers". The band (a quarter of the context-only reference's between-writer SD) makes this stricter still: "same end, new means" is reachable only by a paraphrase that avoids even the key nouns. The route is biased toward "lingering taste". I proposed this discriminator in round 1 without specifying the overlap measure; that was imprecise.
- **Evidence.** Draft lines 497 to 505.
- **Suggested fix.** Measure wording with phrase-level overlap: shared word bigrams and trigrams, or function-word sequences, against the same context-only reference. Route "same end, new means" on the embedding advantage above context with phrase-level overlap inside the band, and "lingering taste" on phrase-level overlap above it. Report content-word overlap as a descriptive.

### New minors

1. **Section 0.3 B, retry counts.** "Up to two healing attempts per card or pass" (76) conflicts with row 10's shared passes, which allow "at most 2 attempts" in total; P3c keeps "2 attempts" (246). Also, B doesn't say whether non-convergence (a "scientific" failure in rule 2) heals. Say shared passes keep row 10's count, and classify non-convergence.
2. **Rule 5 and reliability nulls.** Rule 5 now governs "every writer-label or session-reassignment control except identification references" (45). The reliability cards (PP4, WB3, WC3, WC4, WD1, PR1's secondary) report only a writer-label permutation p. State how rule 5's own-minus-fake applies: real minus permutation-mean reliability, with a real-writer paired bootstrap, beside the permutation p.
3. **Section 0.4, "the EV3 and GEN1 designs".** PMAP's design applied the chance-centred check too (`PMAP.md` line 19: "All six complete channel controls also retain their distributions and chance-centered checks"). Add PMAP.
4. **Section 0.6, the ToMpathy lock.**
   - The slot is held "while the lock exists", with no expiry, so a stale lock holds a slot indefinitely.
   - The lock's path isn't named. The current slot directory is `results/.cpu-slots-20261017` (`batch_runtime_v4.py` line 42), and the new runtime version may rename it.
   
   Name the path and add an expiry, for example ToMpathy's 3 CPU-hour cap plus a margin, or a timestamp in the lock.
5. **ScholaWrite wording (176, 316, 318, 321).**
   - g177's 0.048 is the mean of the per-project values (`scholawrite_ceiling.json` line 3), not "0.048 per project".
   - L68's leak isn't "across projects": the shipped split is within-project, so near-duplicate states cross the train/test boundary.
   - ScholaWrite was held before Stage 9 (L68 is a Phase 1 entry).
6. **GEN1.ic's power is degenerate (208 to 216).**
   - GEN1's style contrast rests on 2 discordant writers. Its bootstrap SE of 0.0577 on 24 writers with δ = -0.083 implies discordance near 8.3%.
   - A difference can't exceed the discordance, and an exact two-sided McNemar test needs at least 6 discordant writers all in one direction to reach 5% (2 × 0.5^6 = 0.031).
   - So nothing is detectable "at GEN1's observed discordance rate and at twice it". The answer, "uninformative about genre", is knowable now.
   - The route also lacks branches for a significant difference or for failing references.
   
   State the analytic answer, and if the card is kept, compute power over assumed per-genre accuracies with a discordance estimated from the data.
7. **PP2s (307 to 313).** It doesn't define word surprisal. P7's exact common word probability is unadmitted (`P7_WORD_EVENT_NATIVE_20261019.md` line 5: "a common word probability and the scientific comparison remain unadmitted"); only per-token losses were validated (`P7-hybrid-pilot.md`). Declare the definition, for example summed subword surprisal with the trailing-boundary term as a stated approximation, with its own known-answer check. Also cite D33 and EV1, which already model word-onset pauses with population surprise.
8. **PP3, Primary (326).** Macro-F1 rewards minority-class guesses that a frequency prior never makes, and Stage 10's prior won on proper scores. Add half-Brier against the frequency prior as a secondary, so a macro-F1 "gain" can't come from guessing rare classes.
9. **PP4, "Why the filter" (337).** The five-to-one ratio (70% against 14%) is for stimulated-recall comments on revisions; pause-related comments overall were 48% translation against 35% planning, and 12 of the 30 writers did recall (Révész et al., fetched through the draft's DOI). Say "in recall comments on revisions".
10. **WC2, beyond N2.**
    - There is no "unresolved" branch for an embedding advantage above context with overlap neither inside the band nor clearly above it.
    - "Within the band" isn't defined as a test (for example, the interval inside ±band).
    - Starting the window "at the next sentence boundary after the deletion" (496) skips the immediate rewrite, where a new means would show first. Consider a second window that starts at the deletion, for the deleted arm only, as a sensitivity.
11. **FR1, "Calibration first" (524).** It splices her own other text into neutral windows, but that text already builds her profile (523). That proximity rises is then partly guaranteed, so the check overstates sensitivity, and the same circularity could pass a later `.ic`. Splice held-out text that is excluded from the profile.
12. **FR1's route in section 3 (848).** Self-proximity shows more of her style, not recovered wants. Calling it "support for the weak form of reading wants from emotion-like events" overreaches; say "her writing moves toward her own profile after repeated AI failure".
13. **PR1, examination.** Open time may track how relevant the offers were, or planning while the menu sits open. Report the balance between examined and fast menus of a predictability proxy measured before she types (offer-to-preceding-text similarity, P8's logged score), and adjust if they differ.
14. **CA1, "set the ceiling from the pilot" (586).** This leaves S4 without a fixed ceiling. State one (for example 12 CPU-hours) and let S4 apply.
15. **CA3.**
    - Section 5 drops values under 5% prevalence in the 100-item rung (903), while CA3 uses 5% prevalence in its own sample (599); pick one.
    - CA3 refits her direction on unexplained comparisons, unlike CA1's half split; say so.
    - Prototypes share the population's chosen-minus-unchosen direction, which dominates the cosines. Centre each prototype on the mean over all explained comparisons.
16. **TR3c (690).** "With arm order as the randomisation" presumes Padmakumar & He randomised the order; confirm it in the census. Tying TR3c to FX1's single read means it waits on FX1's preconditions (V4 seeing taste, N13), which may never hold. Say so, or allow a single TR3c-only read with FX1's fields still hashed.
17. **TR4, (d) (704).** The Kalman filter's scale for categorical handling choices is unstated (for example, log-ratios of class shares). State it.
18. **GOAL.** Section 5 sends "the 200 characters of typed text before and after each of 5,000 sampled long pauses" (881). The text after a pause shows the outcomes that define WC1's goals 1 to 4 (a sentence completed, text added, moved toward the topic, revised), so GOAL's agreement with WC1 is partly circular. For convergent validity, send only the text before the pause.
19. **Section 5, AUTH's transfer line (880).** "Pairs of one writer's typed text" is wrong for half the pairs, which come from two writers. Say "pairs of typed texts, each from one writer".
20. **P3c.**
    - "If the projection fits the box" (242) mixes a CPU projection with an agent-hour box.
    - A sampled run leaves D22, D4, PP4 and WD2 with partial labels. Say how those consumers restrict to labelled events.
21. **Naming.**
    - FIC1 keeps the alias "GEN1b" (731), so one card has two IDs.
    - "PP2s" sits next to the `.s` follow-up suffix (PP2's specification curve would be `PP2.s`).
    - A bare "c" means "CPU" in P3c and "confirmation" in TR3c, while `V4.c` and `.c` mean calibration.
    
    None collides in the repositories (section 3), but renaming PP2s (for example to PP7) would avoid a misread.
22. **Section 2.7, Kestemont et al. 2012 (720).**
    - The 96% and 77% are unmasking verification accuracies over pairs that are mostly different-author: F1 is 94.7% within prose and 55.7% across genres, on five authors (fetched PDF).
    - The paper doesn't train on one genre and test on the other; it pairs prose with plays.
    
    Say "verification" and quote F1, or add the caveat.
23. **FIC3, PAN 2019 (770).** The task is open-set (the true author may be absent), and Zenodo shows a newer version of record 3530313. Pin the version and handle unknown-author problems in the pipeline.
24. **Header banner (3).** "Draft, not ready for handoff" must come out before handoff.
25. **ToMpathy's draft, stale against this packet.**
    - TE8 still calls situation-conditioned frequency "its primary comparator" for WC1 (ToMpathy draft line 247).
    - TE2's habit and style conditions require only the residualised variant (lines 116 to 117), while this packet requires raw and residualised (201 to 203).
26. **Literature claims I couldn't verify.**
    - Medimorec & Risko 2017: pauses at word boundaries tracking word frequency and at sentence boundaries tracking sentence length (268). The DOI page returned a client error, and search returned the title only.
    - Roeser et al. 2025: a lognormal mixture with a third component, and planning in parallel with typing (264, 966). The DOI page is robots-blocked, and search didn't surface the paper.
    - Padmakumar & He's "38 writers" (687), carried from the 17 October packet; it isn't in the arXiv abstract.

---

## 3. ID collisions

| New ID | SL repo (`git grep HEAD`, whole tree) | Ghost repo (`git grep HEAD`: md, py, txt, json) | ToMpathy clone (`82789fd`) | Ghost draft | ToMpathy draft |
|---|---|---|---|---|---|
| FR1, PR1 | 0 | 0 | 0 | FR1 only, as a reference to this card (327, 692, 696) | none |
| TR3, TR3c, TR4, TR5 | 0 | 0 | 0 | TR3 and TR4 as references (442, 487, 692, 696). Ghost's own T1, T3, T4 remain distinct | TR4 as a reference (TE9, 252 to 266) |
| FIC1, FIC2, FIC3 | 0 | 0 | 0 | none | none |
| GEN1.ic, GEN1b, PP2s, WB1b | 0 | 0 | 0 | none | none |

No collisions. The old IDs were removed from the SL draft: "F1" now appears only in "macro-F1" and "F1 0.25". Every ID the draft uses is either defined in it (36 cards plus WB1b, which is 37) or is a prior card, a Ghost W card, a ToMpathy B or TE item, or a FINDINGS id. Naming risks are in new minor 21.

---

## 4. Dates, times and arithmetic

- **Times.**
  - 25 October is a Sunday.
  - No new starts after Sunday 1 November 20:00 PST, which is 2026-11-02T04:00Z; drain by 22:00 PST, which is 06:00Z. Daylight saving ends that morning.
  - The drain addendum is due by 23:00 PST.
  - The paid cutoff is Friday 30 October, 17:00 PDT, which is 2026-10-31T00:00Z, matching `CUTOFF`.
  - The WB1 delivery is Wednesday 28 October, 12:00 PDT (19:00Z).
  - Ghost delivers W1 and W2 on Thursday 29 October, 12:00 PDT, and W4 on Saturday 31 October.
  - The reader identity is due Monday 26 October, 20:00 PDT.
  - The intake receipt is dated 14 October, 20:47 PDT (2026-10-15T03:47Z).
- **Counts.**
  - Cards: 36 defined plus WB1b is 37. Ready: the 17 listed in section 2.9 plus GEN1.ic is 18. There are 8 families.
- **Gear 3.**
  - Caps: 2.00 + 2.50 + 2.50 + 1.00 + 0.50 + 0.50 = $9.00. Forecasts: $4.65 ("about $5").
  - My rough reservations at `budget.py`'s rates (1.3 × input, full `max_tokens` output) all fit under their caps: PROC about $1.35, VAL about $1.00 for about 30,000 explanations, AUTH about $0.36, GOAL about $0.17, K about $0.65, P under $0.50.
- **FIC3 power (McNemar formula).** At 15% discordance, 469 authors detect 5 points and 115 detect 10. At 30%, 940 and 233. These match the draft.
- **Other arithmetic.**
  - GEN1 per writer, genre and prompt half: 990/96 = 10.3 sessions and 238,310/96 = 2,482 words ("about ten", "roughly 2,500").
  - FR1: 292 runs over 61 writers is about 4.8 runs, about 240 words per writer and about 120 per half.
  - The audit's mismatch rate: 2,510 of 12,196 selected rows is 20.6% ("about one selection in five").
  - TR5's statement that D38 kept 109 of 429 matches `D38.md` line 16 and `D38-canonical.md` lines 35 to 37.

---

## 5. External facts introduced or changed by the fix

| Claim | Status | Evidence |
|---|---|---|
| Community Alignment: >3,500 annotators, >200,000 comparisons, median 26 conversations, 44% with explanations, CC-BY-4.0, ICLR 2026 | Verified | Dataset card (cited URL): ">3,500 unique annotators", "median number of conversations per annotator is 26", "For 44% of comparisons", Fourteenth ICLR (2026). It also notes about 31% of conversations start with annotator-written prompts, which bears on CA0's shared-prompt check |
| IteraTeR classifier: RoBERTa-large, 24 layers, five labels | Verified | Cited `config.json`: `num_hidden_layers` 24, `hidden_size` 1024, labels clarity, fluency, coherence, style, meaning-changed |
| KLiCKe: about 5,000 essays; MIT licence on GitHub | Verified (repository page) | Cited GitHub page: "MIT license", "~5,000 argumentative essays". The data sits on Google Drive with terms unstated, so "read at intake" is right |
| PAN 2019, Zenodo 3530313, open | Verified | "PAN19 Authorship Analysis: Cross-Domain Authorship Attribution", "Dataset Open", 2019-11-06; open-set task; a newer version exists |
| ConvoKit subreddit corpora to October 2018 | Verified | Cited doc: "from its inception until Oct 2018" |
| Kestemont et al. 2012: 77% and 96% | Numbers verified; framing needs care | See new minor 22 |
| Goldstein-Stewart et al. 2009: 90% from other genres, 21 writers | Verified | Held-out essay genre, trained on the other five genres: 90% with several feature sets; 21 undergraduates |
| Révész et al. 2019: 30 advanced L2 writers, language over content, five to one | Verified with a qualification | See new minor 9 |
| Hayes & Flower 1983: editing as an interrupt | Verified | Cited PDF: "The EDITING and GENERATING processes may interrupt other processes" |
| Haiku 5.5 batch prices $0.05 and $0.25 per million | Consistent, not fully verified | Search titles: "Claude Haiku 5.5 launches with $0.10 input pricing for shorter prompts", "cut prices 90%, prompts over 100k pay 5x". A 90% cut from $1 and $5 gives $0.10 and $0.50, and the batch discount of half gives $0.05 and $0.25. The output rate isn't in any title, and dropping the over-100K qualifier is harmless at these prompt sizes |
| CoAuthor: "four instances" of GPT-3 | Consistent | A search for the quoted phrase returns the CoAuthor paper first (title only) |
| Medimorec & Risko 2017; Roeser et al. 2025; Padmakumar & He's 38 writers | Unverified | See new minor 26 |

**Sources consulted (searches):**
- [computingforgeeks: Claude Haiku 5.5 released](https://computingforgeeks.com/claude-haiku-5-5-released-features-benchmarks/)
- [techenclave: Claude Haiku 5.5 launches with $0.10 input pricing](https://techenclave.com/news/items/claude-haiku-5-5-launches-with-0-10-input-pricing-for-shorter-prompts)
- [braindetox: Reading the Claude Haiku 5.5 price table](https://braindetox.kr/en/posts/claude_haiku_5_5_release_pricing_2026.html)
- [letsdatascience: Claude Haiku 5.5 cut prices 90%](https://letsdatascience.com/blog/claude-haiku-5-5-cut-prices-90-prompts-over-100k-pay-5x)
- [CoAuthor paper (arXiv 2201.06796)](https://arxiv.org/pdf/2201.06796)
- [Birmingham research portal: Pauses in written composition](https://research.birmingham.ac.uk/en/publications/pauses-in-written-composition-on-the-importance-of-where-writers-)
- [NTU repository: Modelling typing disfluencies as finite mixture process](https://irep.ntu.ac.uk/id/eprint/43931)

---

## Coverage note: checked and found correct in this round

- **Standing amendments.**
  - A acknowledges failures and triggers first.
  - B covers what heals, what doesn't, and how rule 2's environmental resumes, S3 and S4 apply.
  - C's menu holds at most three, with `.ic`, an unsupported row, one generation only and no holdout spending.
  - D's fields and id scheme match: `S15-EV1-PAUSES-V1` and `S15-EV2-SIGNATURES-V1` exist in `FINDINGS.md` (lines 405 and 453).
  - The targets exist: `AGENTS.md`, `.agents/skills/grind/SKILL.md`, and `.claude/skills/grind/SKILL.md` as a pointer.
- **Sections 0.2, 0.4 and 0.5.**
  - All seven errata rules and S1 to S7 are accounted for.
  - Ruling 7's reading matches the 17 October packet (line 804).
  - 0.4's numbers and Ghost's derivation are unchanged and correct.
  - The canonical-choice default cites the right audit.
- **Section 0.6.** "No Sounding Line code reads [the lock] yet" is correct: `week_policy.py` reserves by time (`DEMO_END` 2026-10-20 20:00 PDT) and receipt, not by lock. The 8 GiB-after-peak rule matches the existing policy.
- **WA0.** The route requires raw and residualised variants.
- **TR3c.** It holds the holdout correctly.
- **TR4.** The sign is fixed.
- **CA0 to CA5.** As described; CA3 is now computable.
- **Gear 3 section.** Constants, caps, rung rules, data-transfer list and order match `budget.py`'s guard; there is no Reserve node, and `reconcile()` exists.
- **Section 4 intakes.** As tabled above.
- **Section 6.** D9 is dropped, and D37 runs without its V5 share.
- **Section 7.** Matches the current Ghost draft (lines 691 to 696) and ToMpathy draft (lines 261 to 267), including the reader identity, which the repository holds (`ENGINE_EXPORT_RECEIVED_20261018.json`: `reader_manifest_sha256` 7612cbcd...).
- **Ghost wording.** "Outcome block" against "remove" (Ghost draft line 294), and W2's failure rate labelled as a lower bound for WC4 (line 286).
- **Readiness.** All 18 ready cards have inputs in the repository or under a section 4 intake. Support counts (WC2, FR1, PR1, TR5) gate freezing rather than blocking dispatch. TR3 and TR4 can reproduce WB1's seeded split independently.


---

# Sounding Line packet, round 3

# Re-check, round 3: Sounding Line Stage 15 week 3 packet

**What was checked.**
- **The draft.** `/home/claude/SOUNDING_LINE_STAGE15_WEEK3_PACKET_2026-10-25.md` (1,115 lines, 16,235 words, sha256 `f318308f...`, saved 11:53 PDT).
  - I diffed it against the pre-fix copy `sl_before_r2.md`, which is byte-identical to the round 2 version (`cef39ea0...`).
  - Then I read it in full.
- **Repositories, all read only and unchanged:**
  - Sounding Line at `8779df833`;
  - Ghost at `8165fb817`;
  - the ToMpathy clone at `82789fd`.
- **Companion drafts:** ToMpathy (sha256 `c1061367...`, 11:54 PDT) and Ghost (sha256 `6c46ab32...`, 11:46 PDT).
- **Web use:**
  - 2 of the 4 allowed searches;
  - one fetch of a draft-cited URL (the NSF page for Roeser et al.);
  - one retry of a draft-cited DOI (Medimorec & Risko, still blocked).
- **Conventions:**
  - Line numbers refer to the current SL draft unless marked.
  - The "Draft" banner is ignored, as asked.
  - Nothing was modified.

**Bottom line.**
- **N1 (TR5's confound):** resolved. The rewrite introduced a sign error in TR5's primary, reported as N3 (major).
- **N2 (WC2's content-word overlap):** resolved in substance. The new equivalence band is underspecified, reported as R3-1. That is the most consequential minor: under some readings it can recreate N2's lean or make the headline route unreachable.
- **The 30 open minors:**
  - 28 resolved;
  - 1 mostly resolved (round 2 minor 21, with a low-risk residual that isn't counted);
  - 1 deferred by you (the banner).
- **New findings:** 1 major (N3) and 10 minor (R3-1 to R3-10).
- **PP7:** no collision in any repository or companion draft.
- **Dates, times and arithmetic in the changed passages:** correct.
- **Style:** clean. There are no em or en dashes and none of the three banned words.

---

## 1. N1 and N2

### N1: resolved

The fix is at lines 662 to 666 and 671.
- **The confound is gone by design.**
  - "Kept" is judged at the moment of the failure.
  - Each failure gets matched non-failure controls: same writer, same session-position decile, a kept acceptance after a run of the same length, and a window anchored at the same delay after acceptance as the failure's deletion.
  - The same after-minus-before change is computed for failures and controls, differenced within run-length bins, and the primary is long minus short.
  - Regression to the mean therefore hits both arms equally.
- **Pooling at 5 is right.** Pooling runs of 5 or more fits the 5-menu pre-window: past 5, the pre-window's composition can't change, so the top bin keeps no residual regression.
- **Support is tight but plausible.**
  - The rule asks for at least 60 failures with a matched control, from 20 writers, out of the 109 events D38 kept after its source and window screen (`D38.md` line 16).
  - It gates freezing, as it should.
- **Both bins should exist.** The program's handling marginals are 51% accept, 25% edit, 23% dismiss and 1% ignore (`FINDINGS.md`, L352, line 42276). So the median pre-event run should be 1 or 2, not 0.
- **Residuals:**
  - smaller details, in R3-2;
  - the primary's sign, in N3.

### N2: resolved in substance

- **The fix (lines 508 and 510 to 517, and pre-mortem line 1000):**
  - wording is now measured by shared word bigrams and trigrams against the context-only reference;
  - content-word overlap is descriptive only;
  - "inside the band" is a TOST: the 90% interval within ±band;
  - an "Unresolved" branch exists;
  - a sensitivity window starts at the deletion.
- **Residual:** the band's scale and the "above the band" rule are underspecified (R3-1).

---

## 2. New major finding

### N3. TR5's primary has the wrong sign (major)

- **Location.** Section 2.6, TR5:
  - "Outcome. For failures and controls alike, her acceptance rate (and request rate) over the 5 menus after, minus the 5 before." (665)
  - "Primary. ... the failure's change minus its matched controls' change. The primary is long minus short on that difference, writer-clustered. Direction: positive." (671)
  - "The curator's account predicts a larger relative drop after a long run." (672)
- **What's wrong.**
  - The change is after minus before, so a drop is negative.
  - A failure that lowers acceptance makes "failure change minus control change" negative.
  - A larger drop after a long run makes it more negative in the long bin.
  - So long minus short is **negative** under the curator's account and **positive** under the stationary Bayesian's buffering.
  - The draft says "Direction: positive", and section 3 routes "TR5 positive" to "Trust in the AI moves like trust in a person: by the history a failure breaks, not by a running count" (858). The rival's result would be credited to the curator's account.
  - Round 2 defined the primary on "the drop", so positive was correct then. Restating it as "change" flipped the sign. This is the same class of error as round 1's M11 (TR4's sign).
- **Evidence.**
  - Current draft lines 665, 671 to 673 and 858.
  - Round 2 text (`sl_before_r2.md` lines 653 and 658 to 661): "Outcomes ... over the 5 menus after, minus the 5 before" and "Primary. The drop in acceptance after a failure that follows a long run, minus after a short run ... Direction: positive."
- **Suggested fix.** Define the primary on drops: the failure's drop (before minus after) minus its matched controls' drop, within each bin, then long minus short, with "Direction: positive". Alternatively keep "change" and write "Direction: negative (a larger drop after a long run)", changing section 3's row to match. Either way, state in the same units which sign each rival predicts.

---

## 3. Status of the 30 open minors

| # | Finding | Status | Evidence in the current draft |
|---|---|---|---|
| Orig. 1 | `.x` past three follow-ups | Resolved | "registered only while the parent has fewer than three follow-ups" (89) |
| Orig. 10 | PP4 in ScholaWrite's fallback | Resolved | "PP2's within-writer contrast only. PP4's primary compares writers" (291). A new count error sits in the same line (R3-9) |
| Orig. 29 | DR1 exchangeability | Resolved | A randomization test ranks directed and date order among each writer's 200 random orders, with size validated on a no-effect plant (941). Ties need handling (R3-8) |
| Orig. 36 | WA1's label source | Resolved | "WA1a first establishes whether that is the same field" (224, 228) |
| 1 | B's retry counts, non-convergence | Resolved | Non-convergence heals when the estimand is unchanged (68); "Shared passes keep row 10's count: at most 2 attempts in all" (76) |
| 2 | Rule 5 for reliability nulls | Resolved | Real minus permutation mean, real-writer paired bootstrap, beside the p (143) |
| 3 | PMAP in section 0.4 | Resolved | "the EV3, GEN1 and PMAP designs" (121) |
| 4 | Lock path and expiry | Resolved | Path, JSON `expires_at`, cap at 04:00Z, stale-lock rule, tests (152 to 155). Robustness residuals are in R3-6 |
| 5 | ScholaWrite wording | Resolved | "mean macro-F1 0.048 over projects", within-project split, "held since Phase 1" (178, 323 to 328). L69 does replicate the split caveat (`docs/TOOLS.md` line 3195) |
| 6 | GEN1.ic's degenerate power | Resolved | Analytic answer stated (212), and the route covers failing references, a significant difference and a null. Wording residuals are in R3-3 and R3-4 |
| 7 | Word surprisal undefined | Resolved | Summed subword surprisal plus the trailing boundary term, a stated approximation, with its own known-answer check; EV1 and D33 cited (314, 316). Refinement in R3-5 |
| 8 | PP3 half-Brier | Resolved | Line 335 |
| 9 | Révész scope | Resolved | "in the recall comments on revisions (12 of the 30 writers did recall)" (345) |
| 10 | WC2: unresolved branch, TOST, early window | Resolved | Lines 510, 513 and 517 |
| 11 | FR1's circular calibration | Resolved | A held-out quarter, excluded from the profile (534 to 535) |
| 12 | FR1's route | Resolved | "That shows more of her style; it doesn't by itself recover what she wants" (862) |
| 13 | PR1's balance check | Resolved | Offer similarity and P8's logged score, added as a covariate if they differ (555). P8's scores are "producer scores", not probabilities (`P8.md` line 8); using them as a proxy is fine |
| 14 | CA1's ceiling | Resolved | "At most 12 CPU-hours ... S4 applies past that" (598) |
| 15 | CA3: prevalence, refit, centring | Resolved | Centred prototypes (608), refit on unexplained comparisons (609), one prevalence rule (611, 918) |
| 16 | TR3c's randomisation and FX1 wait | Resolved | Lines 703 and 705 |
| 17 | TR4 (d)'s scale | Resolved | Additive log-ratios with a pseudo-count (718). The class set is in R3-10 |
| 18 | GOAL's circularity | Resolved | Text before the pause only (896, 927) |
| 19 | AUTH's transfer wording | Resolved | "pairs of typed texts, each text from one writer" (895) |
| 20 | P3c units, partial labels | Resolved | The CPU-hour projection and sample; consumers restrict to labelled events and report the share (247 to 248) |
| 21 | Naming | Mostly resolved | GEN1b is gone (0 hits), and PP2s is now PP7. The bare "c" still means CPU in P3c and confirmation in TR3c, against the `.c` suffix. Neither is in any repository, so the risk is low. Not counted |
| 22 | Kestemont framing | Resolved | F1 94.7% and 55.7%, verification, genre pairing (734) |
| 23 | PAN 2019 open-set, version | Resolved | Closed-set, `<UNK>` dropped, version pinned (784, 883) |
| 24 | Banner | Deferred by you | Not counted |
| 25 | ToMpathy draft stale | Resolved | ToMpathy draft line 247 now says "the Markov chain (its primary comparator)"; lines 116 to 117 require raw and residualised for habit and style |
| 26 | Unverified literature | Resolved as framing | **Roeser:** now verified (section 6). **Medimorec & Risko:** labelled "read in abstract"; the title is confirmed by search, the content is still unverifiable here. **Padmakumar & He's 38:** attributed "by the 17 October packet's count" |

---

## 4. New minor findings

### R3-1. WC2's equivalence band is underspecified (minor; borderline)

- **Location.** Section 2.4, WC2:
  - "The equivalence band for phrase overlap is frozen now: a quarter of the context-only reference's between-writer SD." (510)
  - "Lingering taste: the embedding advantage above context, and phrase overlap above the band." (512)
  - "No direction: the embedding advantage's interval includes zero." (514)
- **What's wrong.**
  - **(a) Which SD.** The context-only reference is computed per event on "other writers' typed text" (506), so it is presumably an average.
    - If the band is a quarter of the SD of those averaged reference values, it can be far narrower than the noise in her single-window advantage.
    - The TOST then almost never passes, and "same end, new means" becomes unreachable.
    - If the band uses the SD of single reference windows, it can work. For example, with about 150 roughly independent events and equal SDs, power is about 84% at a true zero difference. It falls quickly if her advantage is more variable than the reference, which a retyping tail makes likely.
    - The draft doesn't say which SD, and there is no check that the projected interval width at the support count fits inside the band.
  - **(b) "Above the band"** isn't tied to an interval. Read as a point estimate above a narrow band, noise alone routes about half of true "same end" cases to "lingering taste", which is N2's lean again.
  - **(c) No branch for the embedding advantage below context.** That is an interval entirely below zero: she moves away from the failed direction, and no route covers it.
  - **(d) Content can still leak into bigrams.** Bigrams still catch multiword content terms. A paraphrase keeps a span's specific noun compounds (for example "carbon tax"). The context-only reference removes only compounds that are common on the prompt.
- **Evidence.** Draft lines 505 to 514.
- **Suggested fix.**
  - Set the band in interpretable units. Either use a planted calibration (splice one, two and three of the span's trigrams into neutral windows, and set the band at the overlap of the smallest plant that counts as lingering wording), or define the SD explicitly as that of single reference windows.
  - Before freezing, project the 90% interval half-width at the support count from the kept-span reference. If it exceeds the band, record now that "same end" can't be reached.
  - Judge "above the band" by the interval's lower bound.
  - Add a "moves away" branch.
  - Count only n-grams containing at least one function word in the primary phrase measure, or make function-word sequences co-primary.

### R3-2. TR5's controls leave three details open (minor)

- **Location.** Section 2.6, TR5: "an accepted suggestion she kept, after a run of the same length, with its window anchored at the same delay after acceptance as the failure's deletion" (664).
- **What's wrong.**
  - **The control's "kept" timing isn't stated.** This covers both the control acceptance and its run. If it is judged at session end, controls are selected on her later behaviour (she never went back and deleted that text), which plausibly correlates with post-window acceptance. That is the post-treatment problem N1 removed from the failures.
  - **"The moment of the failure" isn't defined when deletion is gradual.**
  - **The session-position decile could be the acceptance's or the anchor's.**
- **Evidence.** Draft lines 661 to 665.
- **Suggested fix.**
  - Judge the control's own kept status and its run at the control's anchor, whatever the span's later fate (risk-set sampling).
  - Define the failure time as the first moment at least 80% of the span is gone.
  - Match the decile at the anchor.

### R3-3. GEN1.ic's route and section 3 overstate or contradict the analytic answer (minor)

- **Location.**
  - GEN1.ic's route: "They pass, and it isn't: 'no genre difference above about 25 points detected'" (220) and "The rebuilt references fail: GEN1 stays 'sensitivity untested'" (218).
  - Section 3: "GEN1.ic's minimum detectable difference is above 20 points" (848).
  - Section 2.7: "so its sensitivity is untested; GEN1.ic checks it" (731).
- **What's wrong.**
  - **25 points is a floor, not a sensitivity.**
    - Below 25 points, detection is impossible.
    - At 25 points, power is at most 58%, even with every discordant writer in one direction: P(Bin(24, 0.25) ≥ 6) = 0.578.
    - 80% power needs about 31 points in that best case (0.771 at 30 points, 0.896 at 35).
    - So the null branch's wording reads as a sensitivity claim the design can't make.
  - **The failing-references branch contradicts the analytic answer.** "Sensitivity untested" ignores what line 212 already records: GEN1 is uninformative below 25 points.
  - **Section 3's row is settled before running.** The analytic floor is 25 points, so the condition "above 20" always holds, and GEN1.ic doesn't output a "minimum detectable difference" at all.
- **Evidence.** Draft lines 212, 218 to 220, 731 and 848. The binomial tails were computed here.
- **Suggested fix.**
  - **Null branch:** "not detected; differences under 25 points were undetectable by design; power above that is in the curve".
  - **Failing-references branch:** "uninformative below 25 points; sensitivity above that untested".
  - **Section 3's row:** make it unconditional ("GEN1 is recorded as uninformative about genre differences under 25 points"), or key it to the power curve's 80% point.

### R3-4. GEN1.ic's power curve can't hold discordance fixed (minor)

- **Location.** GEN1.ic, Do: "a power curve over assumed per-genre accuracies (40% to 90%), with the discordance rate estimated from the data" (216).
- **What's wrong.**
  - A paired difference can't exceed the discordance rate. GEN1's estimate is about 8% (2 of 24), so most accuracy pairs on a 40% to 90% grid are impossible under it.
  - I proposed this wording in round 2. It was imprecise.
- **Evidence.** Draft line 216. GEN1's 2 discordant writers (`GEN1_COMPARISON_20261023.md`, as derived in round 2).
- **Suggested fix.** Estimate the within-writer dependence between the two genre outcomes from GEN1's 2 × 2 table (for example the odds ratio, or phi), hold that fixed, and let discordance follow from each assumed pair of accuracies.

### R3-5. PP7's approximation has a free exact form (minor)

- **Location.** PP7: "summed surprisal of the word's subword tokens, plus the next token's word-boundary term, a stated approximation" (316).
- **What's wrong.**
  - GPT-2's tokens carry the leading space. So a word's first token also encodes the boundary that ended the previous word.
  - The exact word probability also divides by the probability of a word start at the word's own onset (Pimentel & Meister 2024). The same forward pass gives that term.
  - Without it, word-onset surprisal partly measures whether the previous word was complete, which is the quantity PP7 regresses hesitation on.
  - This refines my own round 2 suggestion.
  - The remaining approximation, canonical tokenization paths only, is the one P7's bounds work studied (`P7_WORD_BOUNDS_20261019.md`).
- **Evidence.** Draft line 316. Pimentel & Meister: title and venue confirmed by search (arXiv 2406.14561, EMNLP 2024). The formula is from my reading of the paper, not re-fetched here.
- **Suggested fix.** Add the leading-boundary correction and call the remaining approximation "canonical tokenization only". Alternatively, keep the approximation and say why.

### R3-6. The lock rule's two gaps (minor)

- **Location.** Section 0.6: "ToMpathy writes the lock when its run starts, with `expires_at` at the run's projected end and no later than ... (2026-11-02T04:00Z)" (152); "While a valid lock exists: keep one counted slot free" (153).
- **What's wrong.**
  - **(a) A race at start.**
    - The lease only gates new Sounding Line starts.
    - If all N slots are busy when ToMpathy writes the lock and starts, its run overlaps N workers until one finishes.
    - ToMpathy's own 16 GiB free-RAM check (ToMpathy draft line 285) covers memory but not CPU.
  - **(b) No ceiling on `expires_at` relative to the lock's creation.** One mistaken write (for example `expires_at` at the 04:00Z cap on Monday) would hold a slot all week.
- **Confirmed correct.**
  - `claim_slot` counts only `slot-{i}.json` (`runners/drive/cards/batch_runtime.py` lines 41 to 53), so a lock file in the slot directory isn't miscounted.
  - The path is gitignored (`.gitignore` line 59: `results/.cpu-slots-*/`), so it can't be committed by accident.
  - The ToMpathy draft's lock text (line 193) matches path, field, cap and expiry handling.
- **Suggested fix.**
  - ToMpathy writes the lock first and starts once fewer than N slot files exist. Alternatively, accept the overlap explicitly.
  - The lease ignores a lock whose `expires_at` is more than 6 hours after its file time (3 CPU-hours plus margin) and logs it as malformed.

### R3-7. Section 5's conditional approval leaves two paths unstated (minor)

- **Location.** Section 5, Authority: "This campaign runs only if he states that approval when he hands over the packet ... Without that statement, skip section 5 ... FIC1's primary (AUTH)" (889).
- **What's wrong.**
  - **(a) Late approval.** Nothing says whether an approval he states after handoff but before Friday's paid cutoff unblocks section 5. Under a strict reading, the blocked cards stay blocked all week.
  - **(b) FIC1 loses its primary.** Without AUTH, FIC1's primary ("AUTH's AUC in stories minus in arguments", 755) doesn't exist. FIC1 would then run with no primary, against section 0.5's "one primary contrast".
- **Evidence.** Draft lines 745 to 760 and 889.
- **Suggested fix.**
  - A later approval, recorded verbatim the same way before the cutoff, unblocks section 5.
  - Without AUTH, either FIC1's primary falls back to variant (a) under section 0.4 (stories minus arguments, with the exact McNemar test), or FIC1 is blocked whole.

### R3-8. DR1's randomization test needs tie handling and a named primary (minor)

- **Location.** Section 6, DR1 controls: "rank the directed sequence's sessions-to-identification among that writer's 200 random orders ... Combine ranks across writers: the mean rank against its uniform null" (941).
- **What's wrong.**
  - **Ties.** Sessions-to-identification is an integer and heavily tied: on style, directed averages 1.48 sessions and random 1.79; on rhythm, about 1 everywhere. With mid-ranks, a rank among 200 random orders isn't uniform under the null, and the test is conservative.
  - **No primary is named.** DR1's primary is style, directed minus random (`DR1_MAIN_20261022.md` line 7: "Style is the primary"). The draft runs two rank tests (directed and date) and names neither as primary, nor states the direction.
- **Evidence.** `DR1_MAIN_20261022.md` line 7 (style primary), lines 21 and 23 (stable-identification means), and line 28 ("There is no censoring").
- **Suggested fix.**
  - Use randomised tie-breaking, which makes the null exactly uniform, or compute each writer's null from its own random-order distribution (mid-p).
  - State the primary: style, directed among random, where a low mean rank favours directed reading. Date order is secondary.

### R3-9. ScholaWrite's ID count conflicts (minor)

- **Location.** PP1's route: "PP4's primary compares writers, which five project-scoped IDs can't support" (291), against PP3: "on 5 papers, under 10 project-scoped author IDs" (323).
- **What's wrong.** The dataset has 10 writer IDs on 5 preprints, so line 291's "five" is wrong.
- **Evidence.** `docs/TOOLS.md` line 3195: "61,504 keystroke edits, 10 writers, 5 preprints".
- **Suggested fix.** Write "ten project-scoped IDs on five papers" in line 291.

### R3-10. TR4 (d)'s class set departs from the program's four handling classes (minor)

- **Location.** TR4 (d): "additive log-ratios of the session's handling-class shares (accepted, dismissed, closed without a choice; pseudo-count 0.5)" (718).
- **What's wrong.**
  - **The program uses four classes:** accept, edit, dismiss and ignore. They run at 51%, 25%, 23% and 1% (`FINDINGS.md` line 42276, L352), and the drive packet's "four handling classes" (`docs/design/stage-15/drive/PACKET.md` line 109).
  - **(d) merges edit into accepted** without saying why, and doesn't say whether (a) to (c), (e) and (f) predict the same set. The primary compares log-losses, so they must.
  - **The base class is unnamed.** If it is "closed without a choice" (about 1%), every log-ratio rides on the pseudo-count.
- **Evidence.** Draft line 718; the files cited above.
- **Suggested fix.**
  - Use the four classes, or state why edit is merged.
  - Say that all six predictors use the same class set.
  - Name accepted as the base class.

---

## 5. PP7 collision check

| Where | Search | Result |
|---|---|---|
| Sounding Line, whole tree at `HEAD` | `git grep -I -i -E '\bPP[-_ ]?7\b'` (text files) | 0. Without `-I`, only byte matches in `docs/assets/visual-map.jpg` and `results/pan25_channels/hard_train.npz`, which aren't IDs |
| Ghost, whole tree at `HEAD` | Same search, text files, completed (exit 1 = no match). A sanity check for `W2` matches as expected | 0. Without `-I`, only byte matches in five zip files under `results/v17/` |
| ToMpathy clone at `82789fd` | Same search | 0 |
| Ghost and ToMpathy drafts | `grep` for PP7 and PP2s | 0 |
| SL draft | PP2s | 0. PP7 appears 6 times (289, 302, 313, 315, 826, 852), all for this card |

No collision. PP7 sits beside P7 (the same GPT-2 medium model, also surprisal) and the backlog's "P7 refinement" (946). The draft keeps them apart ("P7's cost hold doesn't cover this sample", 315), so the misread risk is low. Not counted.

---

## 6. Dates, times, arithmetic and facts in the changed passages

- **Times.**
  - The lock cap, Sunday 1 November 20:00 PST, is 2026-11-02T04:00Z.
  - The paid cutoff, Friday 30 October 17:00 PDT, is 2026-10-31T00:00Z, matching the planned `CUTOFF`.
- **GEN1.ic.**
  - 2 × 0.5^6 = 0.03125. Five one-way discordant writers give 0.0625, so 6 is the minimum.
  - 6/24 is 25 points.
  - GEN1's 2 discordant writers carry over from round 2's derivation.
- **Counts.**
  - Cards: 36 defined plus WB1b is 37.
  - Ready: 17 listed plus GEN1.ic is 18.
  - Families: 8.
- **Section 5's blocked list.**
  - It is complete for the cards that need a node: PP5, PP6, CA3, WE1's fallback, FIC1's primary, FIC2, WC1's convergent check and P3c's fallback.
  - The extras that wait on PROC (PR1's "what she pays for", PP4's PP5 role) are already conditional ("once they land", "if PP5 has landed").
  - None of the 18 ready cards needs a node.
- **Gear 3.**
  - Caps total $9.00, and forecasts total $4.65.
  - `budget.py`'s guard requires the approval's `campaign` to equal `CAMPAIGN` and `first_paid_cents` to be 1,000 (line 19). The plan sets `CAMPAIGN = 'G3-S15-WEEK3'` and keeps the 1,000. The guard fails closed if the approval file omits the new campaign name.
- **PP7.**
  - GPT-2 medium is P7's pinned model (`BATCH_PLAN_20261017_W1_PUBLIC.md` line 173).
  - "About 4 hours" matches `P7-hybrid-pilot.md` line 17 ("4.009 hours").
- **Section 0.4.** PMAP's rhythm fake mean is 0.034111 against chance 1/45 (`PMAP.md` line 13).
- **ScholaWrite.**
  - "About 62,000" matches 61,504 edits.
  - The ID count conflict is R3-9.
- **Roeser et al. 2025.** Verified on the cited NSF page:
  - *Journal of Experimental Psychology: General* 154(7), 1824 to 1854;
  - interkey intervals modelled "with a two-distribution mixture model";
  - "planning of the next text unit is performed in parallel with previous execution";
  - results "in line with the parallel view".
  
  So lines 270, 981 and 1089 are right.
- **Medimorec & Risko 2017.**
  - The DOI page still returns a client error.
  - A search confirms the title only ("Pauses in written composition: on the importance of where writers pause").
  - The draft's "read in abstract" is honest framing. The content claim stays unverifiable here.
- **Style.** Zero em dashes, zero en dashes (counted by code point) and none of the three banned words.

**Sources consulted (searches):**
- [Birmingham research portal: Pauses in written composition](https://research.birmingham.ac.uk/en/publications/pauses-in-written-composition-on-the-importance-of-where-writers-)
- [Teesside research portal: Pauses in written composition](https://research.tees.ac.uk/en/publications/pauses-in-written-composition-on-the-importance-of-where-writers-/)
- [arXiv 2406.14561: How to Compute the Probability of a Word](https://arxiv.org/abs/2406.14561)
- [ACL Anthology preview: 2024.emnlp-main.1020](https://preview.aclanthology.org/setup/2024.emnlp-main.1020)

**Fetched (draft-cited):** [Roeser et al. 2025, NSF PAR record](https://par.nsf.gov/biblio/10614280).

---

## Coverage note: checked and found correct in this round

- **Standing amendments.**
  - B: non-convergence heals, and shared passes keep 2 attempts.
  - C: the `.x` rule.
  - Section 0.5: rule 5 for reliability cards.
  - Section 0.4: PMAP.
- **Lock.**
  - The path and JSON `expires_at` match.
  - Stale and absent locks are ignored.
  - All locks are ignored after 04:00Z.
  - Valid, expired and absent tests are listed.
  - The lock doesn't collide with `claim_slot`'s files and is gitignored.
  - The ToMpathy draft's text matches.
- **TR5.**
  - Matching on writer, decile, run length and delay.
  - Pooling at 5.
  - Support count against D38's 109.
  - Raw drops reported as descriptives only.
  - Pre-mortem guard.
- **WC2.**
  - The phrase measure, the TOST definition, the four branches, the deletion-anchored sensitivity window, the persistence ratio's floor and the pre-mortem wording.
- **GEN1.ic.** The analytic statement, the within-writer swap test (equivalent to exact McNemar on binary outcomes) and the three route branches.
- **PP7.**
  - The definition, the known-answer check and the citations of EV1 and D33.
  - Sampling under a 1-hour cost probe and the 3 CPU-hour ceiling.
  - Dispatch after PP1.
  - The section 3 row.
- **Gear 3.**
  - Approval at handoff, recorded verbatim, in both the authority and code bullets.
  - The skip path with S6 blocking (S6 text: `WEEK_PACKET_20261018.md` line 38).
  - The data-transfer line scoped to "his approval of section 5".
  - GOAL's before-only text, in both the transfer list and the node table.
  - AUTH's wording.
  - VAL's prevalence rule, deferred to CA3.
  - The new section 3 row and pre-mortem item.
- **Other changed passages.**
  - FR1's held-out calibration and route.
  - PR1's balance check.
  - CA1's 12 CPU-hour ceiling.
  - CA3's centred prototypes and refit.
  - TR3c's census-dependent randomisation and "frozen, unrun" rule.
  - TR4's log-ratio filter (class set aside).
  - Kestemont's figures.
  - FIC1 without the GEN1b alias.
  - PAN closed-set with `<UNK>` dropped.
  - P3c's sample rule.
  - WA1a's label-field step.
  - The ScholaWrite row (L68 and L69 both bear on the split).
  - Révész's scope.
  - Roeser's mixture wording.
- **Cross-repository.**
  - Section 7 still matches the Ghost draft (lines 744 to 749) and the ToMpathy draft (line 265).
  - ToMpathy's TE2 (116 to 117) and TE8 (241, 247) now agree with this packet.


---

# Ghost packet, round 2

# Round 2: adversarial re-check of the rewritten Ghost V25 week packet

Checked: `/home/claude/GHOST_SCALE_V25_WEEK_PACKET_2026-10-25.md` (mtime 11:17:36 PDT, 765 lines, about 10,100 words). I judged the packet itself and did not read the fixer's notes.
Cross-packet: the ToMpathy draft at mtime 11:19, read for its Ghost-facing lines only. I re-checked those lines after a further edit at 11:23; the lines cited here are unchanged. As instructed, I did not check Sounding Line's side of the cross-references.
Repository: unchanged, read only, at `8165fb817`. "L42" means line 42 of the rewritten draft.

Method notes:
- No simulator was run. I wrote three small calculations of my own in `/tmp/claude-0/-home-claude/d83dcd99-5b90-5a62-a6cc-2bccc8ccc1ed/scratchpad/chk/`:
  - `w2_r2.py`: W2's new primary and its plant arm, card as specified.
  - `w11_r2.py`: W11's new stereotype rule, card as specified.
  - `w8_r2.py`: a scalar proxy for W8's U statistic. It is a proxy for the shape only, not W8's 66-point choice world.
- I used 7 of the 8 allowed web searches. No personal identifier went into any URL, query or header.

Severity key as before: **major** = wrong fact, broken convention the agent would trip on, infeasible or unruled budget, or a design that cannot answer its question; **minor** = wording, consistency, polish.

---

## 1. Status of the round-1 findings

### Majors

| # | Round-1 finding | Status | Note |
|---|---|---|---|
| M1 | N16 lane: builder time, idle CPU, priority, drain | **Resolved** | Bounded build, start condition, below-normal priority, throughput and drain rule, contract file and window are all present (L53-68). Residual: build step 3 omits N16's own known-answer controls (minor n4). |
| M2 | No pool for follow-ups and healing; recursion; missing shed orders; projection; kinds; AGENTS.md reversals | **Mostly resolved** | Four pools summing to 46 (L29-36); one generation of follow-ups (L98); every card has a shed order or "no sheddable factors"; projection defined (L143); kinds listed; superseded AGENTS.md lines quoted (L74-77). Residual: healing and follow-ups share one pool with no priority or overflow rule (new major R2). "The same admission checks" would reject the new kinds (minor n2). |
| M3 | Non-exact checks; W4 and W5 lacked controls; B.4 | **Partly resolved** | B.4 fixed: failed known-answer checks are now healed (L84). W4 and W5 now have checks. "Exact" is now the rule (L128). But several rewritten checks are false or inexact as specified (new major R3). |
| M4 | Primaries could not come out against their direction; W13 unfalsifiable | **Resolved in principle** | Primaries now carry minimum sizes, built-in contrasts are labelled "for scale", and W13 is now a records-needed design. But four of the new primaries have design errors: W8 (R4), W10 (R5), W11 (R6) and W9 (R7). |
| M5 | W2 saturated at 32 records | **Resolved** | The primary moved to 4 and 8 records, there is a plant-misspecified arm, and the sigma = 1 cell is never shed. My rerun confirms both the primary and the plant arm can fail (section 5). |
| M6 | W6 could not test signatures; reader 4 not unlogged; "block" collision | **Mostly resolved** | Rival generator, assumed-link reader, alias-class statement, falsifiable arm and the "outcome block" and "remove" naming are all in. Residual: reader 4 still observes outcome blocks, so its trigger is ambiguous only when two or more blocks fall in one 8-record window (minor n5). |
| M7 | W8 U shape | **Partly resolved** | Window grid, history factor, two wrong-hazard arms and the restated prediction are in. The new primary's "positive under half hazard" does not follow (new major R4). My round-1 fix suggested half and twice arms without saying that half is too mild; the rewrite inherited that gap. |
| M8 | W10 settled by construction | **Partly resolved** | λ exposure term, three growth rules and labelling are in. Residuals: the primary threshold can be met at N = 0 (new major R5); filter 4 now equals filter 2 on habit by construction (minor n9); the λ = 0 check is false for filter 3 (in R3). |
| M9 | W12 circular, repeats N4d | **Resolved** | Types are generated from mechanisms, N4d is cited and not repeated, a novel-context probe is added, and the three-marker claim can now fail (L510). Residual: both known-answer checks are inexact (in R3). |
| M10 | W4 null not matched to near-mean people | **Partly resolved** | There are now two null sets, a leave-one-out prior for nulls, and defined deviation and flag. But the new near-mean null is degenerate on the grid (new major R8), and the placebo is a random-draw check (in R3). |
| M11 | Ledger interface | **Resolved** | `docs/theory/CLAIMS.json` with id, control status and method-or-mechanism fields, plus backfill of R4, N5, N7 and N16 (L101-115). This matches ToMpathy's amendment D and its `ledgerRows` fields (ToMpathy L60-61, L105). |
| M12 | "Every decision is made here" | **Resolved** | Open-choice authorization added (L126). |
| M13 | Needs-and-drives misstatement | **Resolved** | L188 now matches the saved cells (setting 1 at 100% for all four mechanisms; satiation alone stays at 25%). |

### Minors

| # | Status | # | Status |
|---|---|---|---|
| m1 trigger section | Resolved (L6) | m14 delivery mechanics | Resolved (L687; ToMpathy row now lists exactly what TE items consume) |
| m2 as-of date | Resolved (L170-172) | m15 UTC times | Resolved (all deadlines now carry UTC) |
| m3 314 CPU-s scope | Resolved (L180) | m16 TE ids | Resolved (Ghost cites TE3, TE4, TE6, TE7) |
| m4 6.67% reference | Resolved (L187) | m17 W1 switch, prior work | Resolved (L211, L240) |
| m5 PyMDP history | Resolved (L153) | m18 V22 A1 | Resolved (L371) |
| m6 qualifier wording | Resolved (L159; ToMpathy TE6 L219 matches) | m19 Freyd, belief vs decision, W9 types | Partly resolved: source added and verified, types defined, beliefs and decisions separated; but see R7 |
| m7 sizing source | Resolved (L58) | m20 D&R wording | Resolved (L566) |
| m8 production prerequisites | Resolved (L56-61); see n4 | m21 W5 split and missing | Resolved (L599-600) |
| m9 W7 route | Resolved (L366) | m22 W6 terminology | Resolved (L294; ToMpathy L222-223) |
| m10 effect-size units | Resolved (L327, L367, L692) | m23 probe settings | Resolved (L142) |
| m11 TR3 description | Resolved (L420) | m24 citations | Resolved; all verified this round (section 6) |
| m12 W12 unrouted | Resolved on Ghost's side (L522, L694); ToMpathy's matching sentence is stale (n12) | m25 status file, monitor | Resolved (L27) |
| m13 SL receiving | Resolved on Ghost's side (L692) | | |

---

## 2. New or remaining major findings

### R1. A stale "not ready" banner sits at the top (major: blocking, trivial fix)

**Location.** L3: "Draft, not ready for handoff (25 October, 10:20 PDT). An independent check found 13 major and 25 minor problems that aren't fixed yet. ... Don't hand this to the agent until the fixes are in."

**What is wrong.** The rewrite answers those findings, but the banner still tells every reader the packet is unfixed and must not be handed over. If it ships, the agent will read a spec sheet that says not to act on it. The path it cites (`claude/VERIFICATION_2026-10-25.md`) is a project document, not a repository path.

**Fix.** Delete the banner, or replace it with a dated line saying which check the packet answers.

### R2. Healing and follow-ups share one 6-hour pool with no priority and no overflow rule (major: new pool gap)

**Location.** L35 (pool table), L85 ("charged to the follow-up and healing pool"), L97 ("capped at half its parent's family ceiling and at what remains in the pool"), L51 ("never displace this packet's cards").

**What is wrong.**
- Healing now covers failed known-answer checks, which block acceptance (L84). So a card that fails needs its heal to land at all.
- A heal re-runs the failed packet "with its own reservation, priced from measurement", so it can cost as much as the card's study.
- Follow-ups registered after Thursday's W1 and W2 results could take up to 2 and 1 hours of the 6.
- Nothing says healing has first claim on the pool. Nothing says what happens when a heal is needed and the pool is empty: trigger 1 covers only projections above 1.5 times a ceiling. A late failure in W8 to W13 could then leave a card unhealable with no rule, which contradicts "never displace this packet's cards".

**Fix.** Give healing first claim: hold 3 of the 6 hours for healing until Saturday 31 October 12:00 PDT (19:00Z), and let follow-ups use only the rest. Charge a heal that exceeds the remaining pool to the card's own 1.5x allowance in the studies pool, and beyond that use trigger 1.

### R3. Several rewritten "exact" known-answer checks are false or inexact as specified (major)

The packet now says every check is exact to 1e-12 (L128), and B.1 routes any failure to healing (L84). The checks below will fail on a correct implementation of the card as written, so each would burn a heal and stall its card.

| Card | Check as written | Why it fails | Fix |
|---|---|---|---|
| **W7** (L359) | "With habit mass zero on every vetoed type ... (b) and (a) give identical goal-subset posteriors" | The world puts positive mass on every type (L336), so the reader's habit hypotheses all have positive vetoed mass. Under (a) the likelihood carries a 1/Z_G factor per unit and under (b) it does not, so the goal posteriors differ even on zero-violation data. | Run the check with the reader's habit fixed at the zero-vetoed-mass fixture. |
| **W10** (L446) | "With λ = 0, repetition gives zero absorption under every filter" | Filter 3 still produces the preferred alternative after each exposure (an η increment), which lowers the disliked piece's habitual share under any normalized or proportional choice rule. Absorption is then negative, not zero. | Exclude filter 3, or define absorption as the increase only. |
| **W12** (L517) | "end and habit types give identical trade-off likelihoods" | Trade-offs vary quantity (L502). The end's terminal value scales with the honour at stake, while the habit cache adds a fixed per-act bonus (L495). They match only at one quantity. | Restrict the check to the trained quantity, or make the cache bonus proportional to honour at stake. |
| **W12** (L518) | "refuses every trade offer with probability 1 minus the lapse rate, at every quantity" | A very large finite weight under softmax gives refusal below 1, not to 1e-12 at every quantity. A uniform lapse over two options gives 1 minus half the lapse rate, not 1 minus the lapse rate. | State the lapse convention and require the margin to exceed about 28/β within the declared quantity range. |
| **W13** (L674) | "In training, all types give identical choice likelihoods" | Internal variables are graded (L654). A homeostatic agent values deficit reduction, so its value varies with the deficit, while a binary cue does not. The check holds only if the cue's intensity equals the restoration amount and the mixed type's weights are normalized. | Declare both. |
| **W13** (L675) | "With a learning rate of zero, the learner's likelihood ... equals the proxy type's" | True only if the learner cannot sense restoration directly. Under "restoration without the cue" a learner that senses its internal state still values restoration. | Declare "the cue is the learner's only evidence of restoration". |
| **W4** (L583) | Placebo: detection rates "must agree within 2 percentage points" | This is a random-draw tolerance, not an exact check (L128 forbids those), so it fails by chance a few percent of the time. It is also near-tautological, because both readers are calibrated to 5% on the same null. | Use an exact placebo: with the estimated-population prior replaced by the uniform prior, flags equal the individual reader's flags exactly. |
| W1 (L238), minor | "One satiation probe ... gives the two hypotheses different likelihoods" | Exact only in a fixture where the shared ends' column varies across the probe situation's available pieces. | Say so. |

### R4. W8's new primary predicts a positive U under half hazard, but the model gives about zero (major)

**Location.** L475: "The U statistic ... under the half-hazard arm, against the twice-hazard arm. The prediction is positive under half hazard and within 0.02 nats of zero under twice hazard."

**What is wrong.** A change-point or drift reader with assumed volatility v' forgets on a horizon of about 1/v'. At half the true value that horizon is only twice the optimum. Beyond it, extra history barely moves the posterior, so the error at 512 records is not above the error at 128 and U is about zero. A U over histories of 32, 128 and 512 appears only when the assumed volatility is near zero (near-static). The "positive" part also has no minimum size, though U is non-negative by definition.

**Evidence.** In my scalar proxy (`w8_r2.py`: 19-point Bernoulli rate, exact HMM reader, 400 runs per cell), U at half the true value was:

| True process | U at half the true value | U at the true value | U at twice | U with assumed volatility 0 |
|---|---:|---:|---:|---:|
| Hazard 1/64 | 0.000 | 0.000 | 0.000 | 100.6 |
| Hazard 1/16 | 0.000 | 0.000 | 0.000 | 110.7 |
| Walk 0.02 | 0.013 | 0.000 | 0.000 | 11.7 |
| Walk 0.05 | 0.009 | 0.003 | 0.000 | 18.8 |

The proxy is not W8's world, but the forgetting-horizon argument does not depend on it. My round-1 suggestion of "half and twice" did not warn of this.

**Fix.** Add arms with assumed volatility at 0 (the static case) and at one tenth of the true value. Restate the prediction as "U grows as assumed volatility falls below the truth; at half it stays within 0.02 nats of zero; at one tenth or zero it exceeds 0.1 nats". Make the primary the U at one tenth against twice, with that 0.1-nat minimum. Add history lengths 16 and 64 so the region between 1/h and 1/h' is sampled.

### R5. W10's primary can be met at N = 0 (major)

**Location.** L438: "the number of exposures at which the habitual choice rate of the disliked piece first exceeds 0.1, at α = 0.2, under filter 1".

**What is wrong.** Neither the number of pieces nor the initial habit propensities are given. With equal starting propensities over 10 or fewer pieces, the disliked piece's habitual rate starts at 1/K, at least 0.1: 0.167 with six pieces, or 0.133 if multiplied by 0.8 for α = 0.2. So "records needed" would be zero for every rule. The answer is then set entirely by an open choice the agent makes. This also breaks the header's claim that every primary carries a meaningful minimum size (L17).

**Fix.** Define the primary relative to baseline: "first exceeds its N = 0 rate by 0.1". Declare K and the initial propensities in the card (for example six pieces with the disliked piece at its own N = 0 rate). Say whether "habitual choice rate" is conditional on habit mode or multiplied by 1 − α.

### R6. W11's stereotype rule makes the groups cross, so its "distance" misreads crossing as separation (major)

**Location.** L627: withheld inference assigns "the group stereotype (that group's starting mean) instead of inferring", with the update w ← w + care × (target − w) (L624). L629: primary is "distance ... at q = 0.5 minus at q = 0 ... It can come out either way."

**What is wrong.**
- Moving toward the other group's starting mean pulls each group past the middle toward the other's starting position.
- In mean field, the signed gap a − b obeys d' = d − care·c·[(2 − q)d + 0.4q], with fixed point −0.4q/(2 − q) = −0.133 at q = 0.5. At q = 0 the gap decays to zero.
- So the primary's |distance| rises with q because the groups swap sides, not because they stay apart, and its sign is predictable rather than open.
- Declining to model someone also means not learning from them. Adopting a caricature of their values is the opposite of a filter.

**Evidence.** My own run of the card as specified (`w11_r2.py`, 200 runs per cell), at round 50:

| Inference | c | q | Signed gap a − b | Share of runs with A below B |
|---|---:|---:|---:|---:|
| Noise-free | 0.1 | 0 | +0.018 | 0% |
| Noise-free | 0.1 | 0.5 | −0.081 | 100% |
| Noise-free | 0.5 | 0 | +0.000 | 37% |
| Noise-free | 0.5 | 0.5 | −0.131 | 100% |
| Noisy | 0.1 | 0 | +0.025 | 45% |
| Noisy | 0.1 | 0.5 | −0.070 | 72% |
| Noisy | 0.5 | 0 | −0.004 | 49% |
| Noisy | 0.5 | 0.5 | −0.131 | 99% |

**Fix.** Implement withheld inference as no update on that interaction, which is what declining to model means. Report the signed gap a − b, not |a − b|. If a stereotype arm is wanted, keep it as a separate labelled arm, and say that it produces crossing toward the caricature.

### R7. W9's new primary cannot separate the two predictions (major)

**Location.** L529-534 (types and network); L541: "the share of close partners whose predicted high-stakes defection rises above 0.5 under the hierarchical reader, at k = 1, 3 and 8. The curator's claim predicts a large share at every k; the research pass predicts it only with few close partners ... Either can fail."

**What is wrong.**
1. **Low-stakes histories carry no type information.** All three types defect at rate ε at low stakes, so low-stakes records have a likelihood ratio of exactly 1 between types. The n factor (5, 20, 80) therefore does nothing for the type and hierarchical readers. "The cooperations needed before type inference's prediction falls below 0.2" (L543) is infinite if those cooperations are low-stakes. Recovery in the deception variant cannot come from low-stakes good behaviour either.
2. **k cannot matter.** Close partners have no histories of their own. Under the hierarchical reader every partner's predicted defection is therefore the same posterior mean, so the "share" is 0 or 1 and does not depend on k. Which one it is gets set by the unspecified Beta prior. k can matter only if partners carry their own high-stakes records.
3. **"A large share" has no number.**

**Fix.**
- Give each close partner m high-stakes trials of its own (for example m in {0, 2, 8}) drawn from its type.
- Say whether recovery trials are high-stakes.
- Fix the Beta prior (for example Beta(1, 4), with Beta(1, 1) as a sensitivity).
- State the curator's prediction as a number (for example at least half of partners above 0.5 at k = 8) and the research pass's (below a quarter at k = 8 with m = 8).
- Note that n affects only the counting reader.

### R8. W4's new near-mean null is degenerate on its own grid (major)

**Location.** L571: "256 held-out makers drawn from the same Dirichlet prior with deviation below 0.1"; L577: "deviations of at least 0.2"; L583: "within 0.1 of μ".

**What is wrong.** Weights and μ = (0.5, 0.3, 0.2) both lie on the step-0.1 grid, so every deviation is a whole number of tenths.
- In exact arithmetic, "below 0.1" admits μ alone, so the near-mean null is the exact-mean null again.
- In floating point, it admits an arbitrary 4 of the 7 points within one tenth: (0.4, 0.3, 0.3), (0.5, 0.2, 0.3), μ, and (0.6, 0.2, 0.2). Whether a point qualifies depends on rounding (0.5 − 0.4 = 0.09999999999999998).
- "At least 0.2" in floating point silently drops three grid points whose deviation is exactly 0.2: (0.6, 0.1, 0.3), (0.7, 0.1, 0.2) and (0.7, 0.2, 0.1) (0.7 − 0.5 = 0.19999999999999996).

**Evidence.** My enumeration of the 36 grid points (inline Python, recorded in the transcript).

**Fix.** Work in integer tenths. Define the near-mean null as "largest deviation at most one tenth" (seven grid points, weighted by the Dirichlet prior), primary deviations as "at least two tenths", and the placebo's "within 0.1" as "at most one tenth".

---

## 3. New minor findings

n1. **Overclaim in the header.** L17 says "Every primary can come out against its prediction", but W5 is descriptive and W10 and W13 report records needed with no stated prediction. Reword: "every primary is a magnitude, a records-needed figure with a stated size, or a falsifiable arm".

n2. **Admission checks would reject the new kinds.** L26 says "the same admission checks", but V24's admission rejects any kind other than `pilot` (`v24/contract.py:30-31`). Say "the same resource and window checks, with the kinds in the pool table".

n3. **"claw.markdown".** The authority quote's "claw.markdown" (L72) is a transcription of "CLAUDE.md"; annotate it so a permanent operating contract does not carry the artifact.

n4. **N16's own controls.** N16's build step 3 (L60) lists the e-value instrument's controls but not N16's own known-answer controls (informative choice, fully aliased, posterior arithmetic, support, selection probability; `N16_PILOT_REPORT.md:37-39`), which the protocol requires before data (`PROTOCOL.md:96`).

n5. **W6 reader 4.** Reader 4 (L304) still sees which records had outcome blocks. At b = 0.1, about 19% of 8-record windows hold two or more blocks, so the trigger is ambiguous mostly at b = 0.3. For a fully unlogged trigger, hide the outcome blocks from reader 4 as well, or stop calling it "a real unlogged trigger".

n6. **Falsifiable arms without thresholds.** W6's and W7's falsifiable arms (L309, L352) have no minimum meaningful size; add one (for example −0.05 nats).

n7. **Unclear denominator.** W7's "evidence per attention event" (L350) does not say whether the denominator counts all attention events or only violation events.

n8. **W3 reliability rule.** W3's reliability weight (L392) needs "the learner's best piece", which is unknown under effect uncertainty; define success computably (for example "the outcome's utility under w_L exceeds the learner's prior expected best"). W3's second check (L408) is true by definition.

n9. **W10 filters tie.** Filter 4 (L436) now acts on habit exactly as filter 2 does, so they tie on habitual absorption by construction. Label that.

n10. **W12 blocking affect.** W12 does not say whether the end type shows distress when blocked. That choice decides whether affect separates end from habit-with-affect, so declare it before data.

n11. **W9 does have sheddable factors.** "No sheddable factors" (L552) is inaccurate: n = 80, k = 8 and the deception variant are all sheddable.

n12. **ToMpathy TE7 is stale.** ToMpathy TE7 (ToMpathy L239) still says "If Ghost's W12 is positive ... Insensitivity to the amount is the sacred-value marker". The rewritten W12 has a records-needed primary, routes "if a marker separates end from habit-with-affect" (L522), and no longer tests quantity insensitivity. Align TE7 with the new route.

n13. **W8 "for scale" line.** W8's "non-negative in expectation" (L478) holds only if the best window is chosen once across settings, not per setting.

n14. **Report the e-value on a cost stop.** §0.2 (L64) says that when the cost projection is exceeded the run reports "the evidence so far as descriptive". The predictable-betting e-value stays valid at that stopping time, so report it as such, as L68 already does for the drain.

n15. **W2 primary is skewed.** W2's gain distribution is heavily skewed: the median is 0.001 to 0.13 nats against a mean of 0.10 to 0.25. Report the median and the share above 0.1 beside the mean.

n16. **Berkowitz wording.** "Aversive affect alone primes it" (L290) is slightly stronger than the abstract's "to the degree that they arouse negative affect".

---

## 4. Budget arithmetic and dates

**Budget.**
- Pools: 32 + 2 + 6 + 6 = 46, correct. Family ceilings sum to 32, correct.
- N16: separate 64-hour contract. The measured pilot cost (2,182.7 CPU-seconds per 4 blocks) gives 39.4 hours for 260 blocks; 1.5 times that is 59.1, inside 64. 1.5 x 53.68 = 80.5, correct as stated. The build's CPU is charged inside the 64.
- Worst-case Ghost demand is 46 + 64 = 110 CPU-hours against two workers over 159 wall-hours (318 worker-hours), about 35% utilization. The host contention risk is acknowledged and has a shedding rule (L148, L737-738).
- Remaining budget issue: the pool rule gap (R2).

**Dates.** All correct:
- Header 15:00Z and 06:00Z; V24 closes 22:00 PDT tonight; drain 2026-11-02T06:00Z.
- 12:00 PDT is 19:00Z on Wednesday 28, Thursday 29 and Saturday 31.
- Sunday 1 November 20:00 PST is 04:00Z on 2 November; 22:00 PST is 06:00Z.
- Every weekday in §5 is right.

**Style.** Zero em dashes, zero en dashes, none of the three banned words. The only match for "todo" was "Todorov".

---

## 5. W2 rerun against the new design (`w2_r2.py`)

Designed-minus-natural gain on the true (perception, reference), in nats, averaged over all 30 hypotheses x 4 replicates per cell. A record is one transition; the state starts at zero.

**Correct plant (decay 0.9).**

| sigma1, sigma2 | n = 4: posterior mass before | n = 4: mean / median gain | n = 8: posterior mass before | n = 8: mean / median gain |
|---|---:|---:|---:|---:|
| 0.25, 0.25 | 0.83 | +0.25 / +0.04 | 0.95 | +0.14 / +0.005 |
| 0.25, 1 | 0.48 | +0.15 / +0.03 | 0.76 | +0.16 / +0.003 |
| 1, 0.25 | 0.48 | +0.17 / +0.01 | 0.85 | +0.17 / +0.001 |
| 1, 1 | 0.17 | +0.16 / +0.13 | 0.25 | +0.10 / +0.05 |

The new primary is no longer saturated, and it sits near its 0.1-nat threshold, so it can come out either way. Round-1 M5 is resolved.

**Plant-misspecified arm.** Means range from −0.037 (decay 0.8, n = 4, sigma = (1, 0.25)) and −0.006 (decay 0.8, n = 8, sigma = (1, 1)) up to +0.25. This arm can fail, as the card intends.

---

## 6. Cross-packet and citations

**ToMpathy (11:19).**
- TE6 quotes "miniature, architecture untested" (L219), names "remove" as the before-choice route (L222), and limits signatures to logged outcome blocks breaking level-shifted and habit aliases (L223). All of this matches Ghost W6, L328.
- TE7's table uses Satiate, Switch and "Remove (before the choice)" with the W1 due date (L231-237), matching Ghost W1.
- The receiving rows (L268-274) match Ghost's ToMpathy row (L694).
- Amendment D and the `ledgerRows` fields (L60-61, L105) match Ghost's ledger fields.
- Only mismatch: n12 (TE7's W12 sentence).

**Citations verified this round.**
- **Hubinger et al. 2019:** the quoted phrase "humans tend not to place explicit value on evolution's objective" is verbatim, in section 1.1 ([ar5iv full text](https://ar5iv.labs.arxiv.org/html/1906.01820)).
- **Johnson-Freyd & Freyd 2013:** the DOI resolves to "Revenge and forgiveness or betrayal blindness?", Behavioral and Brain Sciences 36(1):23-24, a commentary arguing that dependence on the betrayer favours betrayal blindness ([Cambridge](https://www.cambridge.org/core/journals/behavioral-and-brain-sciences/article/abs/revenge-and-forgiveness-or-betrayal-blindness/184E0BBE569B14CF27FF136A188C85F5)).
- **Kuppens et al. 2003:** the abstract says "none of the components is necessary or sufficient for anger" ([KU Leuven record](https://lirias.kuleuven.be/74446)).
- **Berkowitz 1989:** "frustrations generate aggressive inclinations to the degree that they arouse negative affect" ([ScienceOpen](https://scienceopen.com/document/vid/3b9fe896-42ae-439b-b42b-8230296e5a56)); see n16.
- **Balliet, Wu & De Dreu 2014:** "intergroup discrimination in cooperation is the result of ingroup favoritism rather than outgroup derogation" ([UvA record](https://dare.uva.nl/id/6a43594a-d6ad-40d8-87f3-4f3c413629f2)).
- **Kruglanski et al. 2018:** "A structural model of intrinsic motivation: On the psychology of means-ends fusion", Psychological Review 125(2):165-182, DOI 10.1037/rev0000095. The abstract includes "goal-related affective experience of the activity" ([FGCU record](https://scholarscommons.fgcu.edu/esploro/outputs/journalArticle/A-structural-model-of-intrinsic-motivation/99383895028106570)).
- **Kleiman-Weiner, Saxe & Tenenbaum 2017:** the abstract says "value alignment both externally to the values of others and internally to make moral theories consistent with one's own attachments and feelings", which matches the rewritten L620 ([MIT DSpace](https://dspace.mit.edu/handle/1721.1/118457)).
- **Schweitzer, Hershey & Bradlow 2006:** trust "can be effectively restored when individuals observe a consistent series of trustworthy actions", but trust harmed with deception "never fully recovers" ([Penn repository](https://repository.upenn.edu/oid_papers/25)).

The round-1 citations were unchanged and remain verified.

---

## Coverage note: checked and found correct in the rewrite

**Repository facts.**
- §0.2's quotes and values (`PROTOCOL.md:19`; `IMPLEMENTATION_STATUS.md`; `N16_DESIGN_CALIBRATION.json`: 260 blocks, α 0.1, γ 0.5, log 20, and the limitation sentence).
- The fair-sign null and positive fixture (`PROTOCOL.md:45-47`).
- The 64-hour bar, the below-normal rule, and the AGENTS.md quotes at lines 10-11, 865-871 and 271.
- "AGENTS.md already requires this" (lines 88-89).
- §1's revised rows (6.67%; needs-and-drives against the saved cells; the 314 CPU-second scope).
- W0.
- The prior-work citations to V21 DRIFT, V22 A1/A3/B2, V23 N4d/N11 and V24's selective-satiation check.

**Exact checks that are correct as written.**
- W1: exact tie, posterior arithmetic, habit control.
- W2: noise-free decay formulas, including x1's (δ/2)(0.9^k + (0.9 − g)^k) under p = x1 + x2.
- W3: first check.
- W5: relabelling check.
- W6: both checks.
- W8: zero-drift reduction.
- W9: rate-library check.
- W10: η = 0 check.
- W11: noise-free c = 1 contraction to below 0.01 by round 50.

**Arithmetic and counts.** 66-point step-0.1 simplex (W8); 210, 30, 20, 36 hypothesis counts; 46-hour pool total.

**Other.**
- Section and trigger cross-references.
- All dates and UTC conversions.
- Style.


---

# Ghost packet, round 3

# Round 3: narrow re-check of the Ghost V25 week packet

**Checked:** `/home/claude/GHOST_SCALE_V25_WEEK_PACKET_2026-10-25.md` (mtime 11:46:21 PDT, 811 lines, about 11,650 words). I re-read the whole file.

**Cross-packet:** ToMpathy (mtime 11:47), Ghost-facing lines only (TE6, TE7, the receiving table). I did not check Sounding Line's side.

**Method:**
- No simulator was run and no web searches were used (0 of 4).
- I read the fixer's scripts in `chk_fix/` and wrote my own independent checks in `/tmp/claude-0/-home-claude/d83dcd99-5b90-5a62-a6cc-2bccc8ccc1ed/scratchpad/chk/`:
  - `w11_r3.py`: the new skip rule and its comparison, 1,600 populations per arm.
  - `w8_r3.py`: the U proxy scored the way the card now specifies, 300 runs per cell.
  - `w9_r3.py`: the hierarchical-reader rise, 300 worlds per cell, two world constructions.
- "L42" means line 42 of the current draft.

---

## 1. Are R2 to R8 resolved?

| # | Status | Evidence |
|---|---|---|
| R1 banner | **Not fixed, deferred by decision.** L3 still says "not ready ... Don't hand this to the agent". It must come off at filing. | L3 |
| R2 pool priority | **Resolved.** Healing has first claim, and 3 of the 6 hours are reserved until Saturday 12:00 PDT (19:00Z). Overflow goes to the card's 1.5x allowance, then trigger 1, which now covers heals. A follow-up that doesn't fit isn't run. | L51-53, L87, L99, L767 |
| R3 checks | **Resolved, one residue.** W7 fixes the reader's habit at the fixture. W10's λ = 0 check now says filter 3's rate falls. W12's tie holds at the trained quantity, and its refusal probability is 0.99 with βΔ > 28. W13 declares cue intensity equal to restoration and the cue as the only evidence. W4's placebo is now an exact uniform-prior check, with the old placebo demoted to "descriptive". W1's tie-break names its fixture condition. Residue: W13's two checks also need the learner's initial trust in the cue set to 1 (minor p1). | L240, L361, L453, L542-543, L620-622, L719-721 |
| R4 W8 | **Resolved, by a departure that holds up.** The primary is now U at one tenth minus U at twice, averaged over four settings, predicted to be at least 0.1. Section 3 has my check; one minor issue with how the proxy table was scored (p5). | L468-496 |
| R5 W10 | **Resolved.** K = 6, starting propensity 10 each, a rate of 1/6 at N = 0, and a primary of "exceeds 1/6 by 0.1", run up to 200. My arithmetic: under the linear rule forced production gets there at N = 9 and repetition with λ = 0.25 at N = 33; saturating at N = 16; normalized at N = 8. None is degenerate. | L424-445 |
| R6 W11 | **Partly resolved.** The skip rule, the signed gap and the labelled stereotype arm fix the crossing problem, and the mean-field figures are right. But the new falsifiable comparison's tolerance sits below the sampling noise (new major X2). | L657-686 |
| R7 W9 | **Resolved, by a departure that holds up.** Each partner has m high-stakes trials, recovery trials are high-stakes, there are three hyperpriors with mean 0.2, and both predictions are numerical. My independent calculation reproduces the packet's figures (section 3). Minor notes p2 and p3. | L553-589 |
| R8 W4 | **Resolved.** Integer tenths throughout; the near-mean null is the 7 points within one tenth, prior-weighted; deviations are counted from two tenths. Minor p4 on how the Dirichlet is written. | L596-614 |

## 2. Are the minors resolved?

**n1 to n11 and n13 to n16 are resolved:**
- n1: L17.
- n2: L26.
- n3: L74.
- n4: L62.
- n5: L306, reader 4 now has no block log.
- n6: L311 and L354, thresholds of −0.05.
- n7: L352, per violation event.
- n8: L394 and L410.
- n9: L443.
- n10: L520.
- n11: L586-589.
- n13: L499.
- n14: L66.
- n15: L273.
- n16: L292, now "aversive events generate aggressive inclinations to the degree that they arouse negative affect". The abstract's own word is "frustrations"; that difference is acceptable.

**n12 is resolved on the ToMpathy side.** TE7 (ToMpathy L239) now records an owner question only "if Ghost's W12 finds an observation that separates an end from a habit that carries affect within 32 observations". It attributes the micro-sacrifice question to V23 N4d. The receiving row (L270) reads "W12's result | TE7's owner questions". This matches Ghost W12's route (L547). TE6 still matches W6 (ToMpathy L219, L223).

---

## 3. The three departures

### W9: the factor is now the hyperprior's concentration
- **Arithmetic.** All three hyperpriors have mean 0.2 (0.1/0.5, 1/5, 4/20).
- **Closed form at m = 0.** Every partner then has the same prediction, so k cannot matter.
  - Before the betrayal: 0.2 × 0.95 + 0.8 × (0.75 × 0.05 + 0.25 × 0.5) = 0.32.
  - After it, the posterior mean share is E[θ | defection] = (0.1625 μ + 0.7875 E[θ²]) / (0.1625 + 0.7875 μ). That gives 0.4625 (homogeneous), 0.266 (moderate) and 0.219 (heterogeneous).
  - The resulting predictions are 0.527, 0.372 and 0.335. Only the homogeneous one crosses 0.5, so its rise is 1.00 at every k. The packet's claim checks out.
- **My simulation at m = 2** (`w9_r3.py`), rise at k = 1, 3, 8:

| Hyperprior | Defection stipulated | Defection conditioned on |
|---|---|---|
| Homogeneous | 0.24, 0.04, 0.01 | 0.17, 0.02, 0.01 |
| Moderate | 0.00, 0.01, 0.01 | 0.00, 0.02, 0.01 |

  The packet's 0.19, 0.01, 0.00 for homogeneous, and "no rise at all" for moderate and heterogeneous, are reproduced within noise. It also doesn't matter whether the defection is stipulated or conditioned on.
- **Verdict.** The design is sound, the predictions are numerical, and k now matters through the partners' own trials. Notes: p2 (the homogeneous collapse is knife-edge) and p3 (the primary's answer is already computed).

### W8: U at one tenth minus U at twice
- **The fixer's proxy didn't use the card's scoring.** `chk_fix/w8_tenth.py` scores −log of the posterior on the true value, with no mixture. The card scores on an ε = 0.01 mixture with the uniform prior (L470).
- **Re-scored the card's way** (`w8_r3.py`, 300 runs per cell, histories 16 to 512), U at one tenth:

| Setting | My U (mixture scoring) | Packet's table |
|---|---:|---:|
| Hazard 1/64 | 0.031 | 0.07 |
| Hazard 1/16 | 0.196 | 0.21 |
| Walk 0.02 | 0.331 | 0.71 |
| Walk 0.05 | 0.525 | 0.57 |
| **Mean minus U at twice** | **0.27** | **0.39** |

  U at twice is 0.000 in every setting. So the prediction of at least 0.1 nats still holds, with margin.
- **The "Static: above 9" column is impossible under the card's own scoring.** The mixture caps the error at −log(0.01/19) = 7.55 nats in the proxy and −log(0.01/66) = 8.79 on W8's grid. Re-scored, static gives U of 2.7 to 4.1. See p5.
- **Verdict.** The prediction is supported, and the fail conditions are computable.

### W11: skipping an update, compared against lowered care
- **The mean field is right.** The gap shrinks by a factor of 1 − 2·care·c·(1 − q) per round, giving 0.087 and 0.018 at c = 0.1. Noise-free simulation agrees: 0.0895 with skipping, 0.0868 at care 0.15, 0.0184 at q = 0.
- **But the card's inference is noisy, and the comparison can't resolve 0.02.** With noisy inference (4 choices, a grid posterior), the run-level SD of the signed gap is about 0.13. The comparison is then decided by chance; see the new major X2.

---

## 4. New major findings

### X1. W12 counts a built-in result against the research pass (major)

**Location.** L535: "its claim that size and price don't mark ends fails in this model if trade-offs at varied quantities alone reach 1 nat (they can, because the end's value scales with the stake and the habit's bonus doesn't)". Also L516-517.

**What is wrong.** The habit type is now defined with a fixed per-act bonus "whatever the honor at stake", and the end's terminal weight scales with the stake. So size separates end from habit because of how the types were written, not because of anything the study finds. Whether 1 nat is reached in 32 observations then depends only on the quantity range, which is an open choice made before data (L522).

Listing this as an outcome that "would count against the research pass" breaks the packet's own rule (L17: "Where a card's sign is fixed by construction, the card says so and reports that contrast for scale only"). It also brings back the circularity of round-1 M9 for the size marker. A final note could then say "the research pass's size/price claim fails" on the strength of a modelling choice.

**Fix.** Choose one:
- Let the habit cache learn a stake-dependent value over the trained stakes, as a model-free cache trained across varied stakes would. Size then separates end from habit only outside the trained range, and the claim becomes testable.
- Keep the fixed bonus, but move the second bullet to "for scale, fixed by construction" and drop "would count against the research pass".

### X2. W11's falsifiable comparison, and its magnitude, are drowned by sampling noise at 16 populations (major)

**Location.**
- L673: "q = 0.5 at care 0.3 against q = 0 at care 0.15 ... signed gaps within 0.02 of each other. It fails if inference noise makes them differ by more."
- L672: magnitude, "A difference under 0.02 counts as none".
- L139: 16 whole-world blocks per setting, where one W11 world is one 8-agent population.

**What is wrong.** With the card's noisy inference, the signed gap at round 50 varies a lot from run to run. In `w11_r3.py` (1,600 populations per arm) the SD was 0.126 to 0.132 at c = 0.1 and 0.057 to 0.063 at c = 0.5. The means agree as the mean field predicts (0.0512 against 0.0495 at c = 0.1), so the true difference is about 0.002. Yet the difference between two 16-population means exceeds 0.02 in 65% of resamples at c = 0.1 and 36% at c = 0.5. The comparison would usually report that "skipping does not act like lowered care" when, in expectation, it does. The magnitude (skip minus q = 0, about 0.040 with noise) falls under its own 0.02 bar in 32% of resamples at c = 0.1.

**Fix.** Put enough populations in each block that the standard error is well below the tolerance. With 64 populations per block, the standard error of the 16-block difference is about 0.13 × √(2/1,024) ≈ 0.006. Alternatively, set the tolerance at twice the measured standard error. Say which, and keep the noise-free mean-field figures as the stated expectation.

---

## 5. New minor findings

p1. **W13 initial trust (L705, L719-721).** Both exact checks also need the learner's initial trust in the cue set to 1. With any lower starting trust, its utility is trust × cue, and its softmax differs from the proxy's in training and at learning rate 0. Declare it.

p2. **W9 knife-edge (L573-575).** The homogeneous m = 0 collapse rests on a prediction of 0.527 against the 0.5 bar. It holds across benevolent-to-mixed splits (0.527 to 0.559 for splits from 1:1 to 9:1), but not across ε. At ε = 0.08 the prediction is 0.506, and at ε = 0.1 it is 0.494, so there is no collapse; it crosses 0.5 near ε ≈ 0.085 (closed form, mine). Report the predicted defection level beside the share above 0.5, and say the collapse depends on ε below about 0.085.

p3. **W9's answer is already known (L571-575).** The primary's result is already computed in the packet, and the curator's claim is scored in its least favourable cell (moderate hyperprior, m = 2). State that the card's run replicates a known calculation, and that the new information is in the atypical, deception and dependence arms. Also: the deception variant still doesn't say how a misreported type enters the likelihood.

p4. **W4 Dirichlet wording (L597).** "Dirichlet(α μ) ... with μ = (5, 3, 2) tenths" could be read with μ = (5, 3, 2) as parameters, which is ten times the intended concentration. Write "parameters α·(0.5, 0.3, 0.2), evaluated at each point's proportions (tenths/10)".

p5. **W8 proxy table (L481-489).** It was computed on the unmixed log-score, unlike the card's ε-mixture score (L470). Under the card's score the averaged prediction is 0.27, not 0.39, and the static column cannot exceed 7.55 (proxy) or 8.79 (W8's grid), so "above 9" is impossible. Recompute the table, or label it "unmixed score".

p6. **W7 zero events (L352).** Per-violation-event evidence is undefined when a case has no violation events. Say it pools across a block: total gain over total violation events.

p7. **W11's "deterministic" check (L681).** Partner sampling is still random. Partner choices that keep landing on each group's near side can hold the gap near 0.05, though random draws make that negligible. Use the mean-field update (each agent moves toward the other group's mean) or a fixed partner schedule, so the check is exact as L130 requires.

---

## 6. Budget, dates, style

- **Budget.** Pools are 32 + 2 + 6 + 6 = 46, and ceilings sum to 32. Healing reserve 3 of 6 until Saturday 31 October 12:00 PDT (19:00Z). N16: 64 against 1.5 x 39.4 = 59.1. No new arithmetic errors.
- **Dates.** Every date and conversion is correct: 08:00 PDT is 15:00Z; 12:00 PDT is 19:00Z on Wednesday 28, Thursday 29 and Saturday 31; 20:00 PST is 04:00Z and 22:00 PST is 06:00Z on 2 November.
- **Cross-references.** All valid: sections 0.1 to 0.5, 1, 7; trigger 1.
- **Style.** Zero em dashes, zero en dashes, none of the three banned words.

## Coverage note

Re-checked and correct in the changed passages:
- **Pools and N16 (§0.1, §0.2):** pool and priority rules; N16 control list and e-value reporting at a cost stop.
- **Amendments and admission (§0.3, §0.4, header):** the authority note's transcription gloss; the admission-kind wording; the exactness rule; the header's three primary types.
- **W1, W2, W6:** W1's tie-break fixture condition; W2's median reporting; W6's reader 4 and arm thresholds.
- **W7, W3:** W7's fixture check and per-event primary; W3's reliability rule and strategy-5 check.
- **W10:** primary arithmetic under all three growth rules, and both checks.
- **W12:** affect declaration and both exact checks (0.99 refusal with βΔ > 28 is right).
- **W9, W4:** W9's figures, reproduced independently; W4's integer-tenth rules and exact check.
- **W11, W13:** W11's mean field; W13's declared conditions, apart from p1.
- **Cross-packet:** ToMpathy's TE6 and TE7 against W6 and W12.


---

# ToMpathy engine packet, round 3

# Re-check, round 3 (narrow): TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-10-25.md

Same pins and constraints as rounds 1 and 2. This round checks two things: whether N1 to N3 are fixed, and whether the changed passages (including the new header, line 12, the TR4 renames and the new receiving rows) introduce new errors. Cross-packet routing is judged against what this draft asks for. Line numbers refer to the current draft (290 lines).

**Tally:**
- N1, N2 and N3 are resolved.
- No new major findings.
- 16 minors: 15 new, plus the citation, which is still unverifiable without search.
- One cross-packet dependency belongs in Sounding Line's fix (section 3). It is not counted.

---

## 1. N1 to N3

| Id | Status | Evidence |
|---|---|---|
| N1, timeline structure | **Resolved** | See points 1 to 4 below. Residual details are minors 6 to 10 |
| N2, hierarchy cost | **Resolved** | See below. Its coordination guard needs a Sounding Line rule (section 3) |
| N3, divergence floor | **Resolved** | See below. Residuals are minors 3 to 5. Correction to my round 2: the engine reading of the example has nine regions, not ten (minor 3) |

**N1 in detail:**
1. Lines 170-176 allow the timeline in preview and imported packets, in both schemas.
2. Entries carry `located`, `evidenceStatus`, `basis` and `description`, and `region` and `node` are null when unlocated. The preview validation is extended, and each revision or session gets an evidence entry.
3. Lines 184-185 place CoAuthor changes. I verified `quill.apply_delta(..., insertion_owner=...)`: it tags inserted units, retained units keep their owners, and deleted units drop out (`adapters/quill.py` 31-60). The described mapping works.
4. Line 242 adds TE8's `goals` field.

**N2 in detail.** Lines 186-188 now say one call per paragraph group plus one governing call (up to 21), about 170 s per call on long groups, measured on the first three documents, with a cap of 3 CPU-hours or 20 documents. That matches `preview/judgments.py` 100-153.

**N3 in detail.** Lines 141-147 replace the floor with `(d + k r) / (w + k)`, k = 50, and the rationale is corrected. The algebra holds: a node's shrunk density exceeds r exactly when its raw density d/w exceeds r. So when any departures exist, the top node always has at least one.

---

## 2. Minor findings (16)

**Header and TE2**

1. **Line 3, header.** "The last round of fixes ... hasn't been rechecked" is stale once this round lands. **Fix:** "Checked three times; the round 3 fixes are minor."
2. **Lines 109-110, unit marker merge.**
   - **Problem:**
     - In today's code the phrase row wins a span collision: `summarize_deviation` lists phrases before sentences, and `render_deviation` keeps the first row with a given span (`surface.py` 138-146; `build.py` 71-78). So "the sentence unit wins" needs explicit code: set the unit to `departure-sentence` when the later sentence row collides.
     - Collisions are rare. Sentence spans include terminal punctuation, and every sentence but the first includes its leading space (`surface.py` 12). So only a short, unpunctuated, region-final line such as a heading collides.
   - **Fix:** say both.

**Amendment D**

3. **Line 64, `GlobalFinding.claims`.** `GlobalFinding` already has a `claim` field: the finding's sentence (`model.ts` 305; `contract.py` 421). A sibling `claims` list invites confusion. **Fix:** name it `ledgerRows`, or state that `claim` stays the text and `claims` holds ledger rows.

**TE3**

4. **Lines 142 and 161, nine regions, not ten.**
   - **Problem:** A4 sends "exactly the nine passages" through the pasted-text path, which makes one region per blank-line-separated passage and puts the title in `artifact.title`. So the engine reading has nine single-region groups holding 30 to 41 content words.
     - The ten regions (title plus nine passages, 3 to 41 content words) belong to the authored safe example, which the engine never reads. My round 2 conflated the two.
     - The expected count of marks is still one: the top decile of nine is the maximum, barring ties.
   - **Evidence:** `/home/claude/TOMPATHY_DEMO_AND_ENGINE_PACKET_2026-10-18_v2.md` 98 and 102; `src/App.tsx` 2649-2653.
   - **Fix:** say "nine single-region groups (30 to 41 content words)" and "the top decile of nine". Better still, have the test read the group count from the reading.
   - **Also:** the test needs the pinned reader, which CI doesn't have. Save the reading as a fixture, or mark the test local-only.
5. **Line 147, which nodes can be marked.** Shrinkage leaves a zero-departure node just below r when its word count is small, since `k r / (w + k)` approaches r. On pages with 11 or more nodes, the top decile holds two or more nodes. When departures are sparse, a short heading with no departures can outrank a node that has one, and be labelled "this part departs most from expected wording". On a page with no departures, every shrunk density is zero, so an "at or above the threshold" rule marks every node. **Fix:** mark only nodes with at least one departure whose raw density exceeds r, and no node on a page with no departures.
6. **Line 164, the known-failure fixture.** A term repeated across paragraphs is classed as a recurring signature (departure above zero and present in two or more sections or paragraphs; `build.py` 80-82). Line 137 excludes signatures from density, so the term can never dominate the shading. **Fix:** repeat the term within one paragraph, or use several distinct rare terms.

**TE4**

7. **Lines 172 and 174, `node` can be null when located.**
   - **Problem:** besides an unlocated change, `node` is null when the page or document has no hierarchy:
     - no goal producer is configured (`build.py` 314-315);
     - the governing call is dropped;
     - no group was judged (`judgments.py` 103-104, 151-152);
     - the CoAuthor document is outside the sample.
   - **Fix:** say `node` is null whenever no paragraph-group node covers the region.
8. **Line 178, entries per revision.** One revision can change several regions, but an entry holds one region. **Fix:** one entry per located hunk, sharing the revision's `step`; one unlocated entry for hunks that don't match.
9. **Line 176, evidence size.** Packets over 2,000,000 characters are rejected on both the import and live paths (`model.ts` 1115-1116; `provider.ts` 181, 203-204). Evidence excerpts may run to 20,000 characters (`model.ts` 493), and the history window can be raised to 500 revisions (`App.tsx` 2203). **Fix:** keep each excerpt to the changed fragment, a few hundred characters at most.
10. **Line 179, stripping markers.** `visible_text` keeps literal brackets that aren't links ("[sic]", "[he]"; `wiki.py` 121-134). Stripping every bracketed span from region text would break those matches. **Fix:** strip only citation-marker forms: `[12]`, `[a]`, `[note 3]`, `[citation needed]`.
11. **Line 185, placing CoAuthor changes.**
    - `make_capture` collapses whitespace and trims each paragraph, so region offsets aren't final-document offsets (`capture.py` 18-19, 40-56). Keep a map from final-document UTF-16 units to (region, offset).
    - Units present at initialization carry no owner (for example a pre-filled prompt); they aren't changes.
    - Pure deletions insert nothing, so this rule leaves every one unlocated.
    - **Fix:** say all three, and either accept that revision events from pure deletions go unlocated or place them by the nearest surviving neighbour unit.

**TE6**

12. **Line 223, "the lower of the packet's status and the snapshot's".** The three statuses have no defined order, and field-tested is not comparable with lab-tested. **Fix:** "a superseded or non-passing snapshot row turns field-tested into untested; nothing else changes". Also give the snapshot's path, since the Python engine reads it at run time and the app bundles it at build time.

**TE8**

13. **Line 235, header gate.** "Only if WB1 routes to pieces, then WC1 beats ..." gates the whole item on WC1, but pieces need only WB1. The wing addendum gave them separate gates (T-W2 and T-W3). **Fix:** "Pieces: only if WB1 routes to pieces. Goals: only if WC1 beats both comparators."
14. **Line 242, the `goals` field.**
    - **Problem:**
      - The field isn't in TE4's entry list, and both validators reject unknown fields.
      - Imported CoAuthor packets need not be preview packets, so "preview rules force relative support" may not apply.
    - **Fix:** add `goals` to TE4's entry schema in both schemas, and state "relative support, never a probability" as TE8's own rule.

**Pre-mortem**

15. **Line 279, "the lock file Sounding Line's lease reads".** This is true only once Sounding Line's packet carries the rule (section 3). **Fix:** keep it, but make it conditional on the Sounding Line fix, or add a local guard: don't load the 9B model unless at least 16 GiB of RAM is free.
16. **Line 284, citation (carried).** Still unverifiable without search. "Across two experiments" is gone; "as reported in the abstract" can't be checked from here.

---

## 3. Cross-packet dependency for the Sounding Line fix (not counted)

- **What TE4 and the pre-mortem assume.** TE4 line 189 says to hold `tompathy-demo-prep.lock` "so Sounding Line's counted lease sees it", and the pre-mortem (line 279) relies on that.
- **Why it doesn't hold today.** The reservation that honoured the lock was a time-limited section-2 rule in Sounding Line's 18 October packet: "It removes it when done, and in any case by Tuesday 20:00". It was never a standing decision. Sounding Line's 25 October packet doesn't carry it forward: its rules in force are the 17 October section 2, the errata rules 1, 2, 3 and 6, S1 to S7, and the stone rules. No Sounding Line code reads the lock; `git grep` finds only design documents.
- **Fix.** Add the reservation to Sounding Line's week 3 packet for the duration of ToMpathy's CoAuthor goal run: keep one counted slot free, and start a card only with at least 8 GiB free after its peak.
- **Evidence:** `/home/claude/SOUNDING_LINE_WEEK_PACKET_2026-10-18.md` 62-67 and 27-39; `/home/claude/SOUNDING_LINE_STAGE15_WEEK3_PACKET_2026-10-25.md` 33-52 (as saved at 10:21, which still has no reservation).
- **Note.** The 17 October rule that "a new start needs 6 GiB free RAM" still applies, so the remaining risk is a lost CPU slot and tighter memory, bounded by TE4's 3 CPU-hour cap.

---

## 4. Checked and correct in the changed passages

- **Header and ids.** Line 12's id note is correct, and no old Sounding Line ids remain. TR4 appears in TE9 and the receiving table, and there are no stray T3, T4, E3, E4 or F1 to F3 ids. TE ids don't collide with Ghost's T1, T3 and T4 or with Sounding Line's TR ids.
- **"What the engine has today".**
  - Pyramid (lines 21-27): document over at most 20 paragraph groups; group length `ceil((n - 1) / 19)`, 18 when the priority sits mid-page, which "about 20" covers; admitted levels "governing goal" and "local goal" by region containment; one tier in preview readings; outline owned by the unattributed page maker.
  - Records (line 41): `replay.py` applies deltas, and `coauthor.py` reads `eventTimestamp` (with a `timestamp` fallback).
- **TE2.**
  - The reader-identity check is correct: `preview.readers` entries hold `id`, `revision`, `sha256` and `backend`, and `sha256` is the manifest digest (`preview/readers.py` 34-36, 76). Compare against the departure reader, which is the first entry; SmolLM2 is appended when the agreement module runs (`build.py` 59-60, 129-130).
  - The `claims` list now covers phrase signatures that carry both EV1 and EV2.
- **TE3.** What counts (non-recurring departures, the engine's content-word definition, coverage, no partitioned frames), the formula and its units, and the "untested" evidence rule are all correct.
- **TE4.**
  - The schema, validation and evidence entries are correct.
  - The matcher (at least 3 characters, unique, `packet/modules.py`) and the citation-marker cause (`content.ts` excludes `.reflist`, not `sup.reference`) are correct.
  - The 20-revision default, `hide_usernames` skipping `excerpt` and `source`, the extractor's time and delta sources, and `insertion_owner` are correct.
  - The cost, cap and three-document measurement are correct.
  - PP6 as the licence for pause marks and PP3 for "doing now" wording are correct.
  - The tests (rebuild `final_document`; count equals `deltas` on a reconstructed session) are correct.
- **TE9 and receiving table.** The `docs/B15_READING_MANY_WORKS.md` target exists only once created, which TE9 says to do. The new rows (PP3 and PP6; the EV1 and EV2 export's reader identity; TR4 with its definition; W12; W4 with its gloss) match what TE2 to TE9 consume.
- **Style.** No em dashes, en dashes or other dash characters in the draft, and no hyphens used as dashes. None of "crucially", "leverage" or "navigate". The only non-ASCII characters are β and ρ.
