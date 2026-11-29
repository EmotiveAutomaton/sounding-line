# State read, 18 October: what the first wave found

18 October 2026, as of 05:30 PDT. Sounding Line at `3a9bb1e2b`, Ghost Scale at `14e2f69d6`, ToMpathy unchanged on GitHub since 15 October (`82789fd`). I read every Sounding Line result file that landed since yesterday's packet and spot-checked the key numbers against their saved outputs. Study names are in parentheses for tracing; the text describes each one in plain words.

## 1. Bottom line

- **Sounding Line ran.** Seven instruments and shared passes and nine first-tier cards landed between Saturday 13:40 and Sunday 02:15, after a first day in which no card ran. Then it stalled. Since 02:15 only short pilots have run, because the remaining cards aren't built, one rule I wrote deadlocked, and another stopped two cards for environmental reasons (section 4).
- **One strong association, and it isn't shown to be personal.** Writers pause less before a word that earlier human text in the same interface predicts. It's about as strong when her sessions are reassigned to fake writers, though weaker, with an interval spanning zero, when the history is one other writer's.
- **The instrument check says our lens can't see personal taste yet, and shows why.** The fitted taste readers raise false alarms in every world where nothing was planted. The likely cause is the test I specified, which estimates its directions from the same outcomes it tests; a stylized simulation reproduces that, though V4 itself didn't isolate the cause. A reader handed the true feature sees the planted taste fine. And a fitted reader predicts better only when the taste was planted in its own coordinates. So every writer-level null about taste is uninformative until the test is recalibrated.
- **What the data show about the person so far is a lean, and maybe a session.** Writers differ in how often they say yes, not measurably in what they say yes to. On near-identical situations a writer agrees with herself 50% of the time within a sitting and 42% across sittings, and with other writers 36%. But two random decisions from the whole corpus agree about 41% of the time, so the cross-sitting figure may be no better than chance.
- **Ghost finished three studies and froze its discoveries.** Its results bear directly on your fear, play and pervasiveness positions (section 5). **ToMpathy** pushed nothing I can see.

## 2. Sounding Line: what landed

States follow the packet's interval rules: positive or negative means the 95% interval excludes zero in that direction; marginal means it includes zero but points the predicted way; null means it doesn't.

### Instruments and shared passes

| Question | Result | Reading |
|---|---|---|
| Are the logs fine enough to time pauses? (TC) | 99.2% of typed characters arrive one at a time; clock resolution 1 ms | Yes. Timing studies can run on logged intervals |
| How much of a writer's handling is predictable from her own repeats? (V5) | Same writer, different session: 42.2% agreement on near-identical situations. Same session: 50.2%. Different writers: 36.5%. Personal headroom 0.029 half-Brier [0.002, 0.064], from 20 writers with repeat pairs | Small, and it needs a chance baseline (section 3) |
| Can our readers see planted taste and habit? (V4) | Taste readers: false alarms in 10 of 10 zero-effect worlds and 20 of 20 identity-shuffled worlds. Habit reader: 2 to 3 of 10 false alarms. Oracle reader: sees all three plants at medium strength with clean nulls. Held-out prediction at medium strength: +0.003 when taste sat in the reader's own coordinates, about 0 when it sat in a different (lexical) space; habit +0.0004 even for the oracle | Labeled blind for taste and habit. The failure is the test, not the data |
| Does suggestion content forecast handling beyond the backbone? (P4) | +0.0086 half-Brier [−0.002, +0.021], below the 0.01 useful margin | Unresolved |
| Do writer offsets add beyond content? (P4 extension) | +0.0074 [0.003, 0.012]; a within-session outcome shuffle gains +0.0081 too | The gain is each writer's base rates, her lean, not content taste |
| The logged GPT-3 "probability" field (P8) | Recovered for all 69,109 suggestions; 21 values exceed 1 | Not a probability; meaning unresolved |
| Sentence and edit ledger (P5) | 203,462 edits: 123,865 housekeeping, 14,590 content, 65,007 excluded | Ready |
| Leave-writer-out word trigram baseline (P6) | 460,507 tokens; mean surprisal 5.1 nats | Ready |

### First-tier comparisons

| Question (study) | Result, 95% interval | State | What it means |
|---|---|---|---|
| Do writers pause less before words their own past sessions predict, beyond what the crowd predicts? (D33) | 0.047 log-seconds per nat [0.033, 0.060]; 41 writers, 78,602 words. Sessions reassigned to fake writers: 0.055 [0.019, 0.089]. One fixed other writer's history: 0.019 [−0.012, 0.051] | positive, not personal | History-predictable words come faster, from anyone's recent history. Its stronger-baseline test (GPT-2 medium as the crowd) hasn't run |
| Are a writer's one-prompt habits slower than her everywhere habits? (D30) | Local minus pervasive pause: +0.103 log-s [−0.0004, 0.221], about 11% longer. With her repetition count added: +0.108 [0.012, 0.214]. Fake writers: +0.115 [0.001, 0.221] | marginal, then positive, not personal | Likely word type (topic words against function words and punctuation). Descriptive only: everywhere markers are typed faster (13.9 against 8.2 characters a second) and revised more (6.9% against 5.4%) |
| Are suggestions outside her earlier repertoire accepted less? (D32) | −0.040 log-odds [−0.110, 0.020]; 100-cluster version −0.039 [−0.089, −0.0005] | marginal | Weak at most. When declined, they were hovered more, not less: 60.2% against 56.3% [+0.2, +8.2 points] |
| Are declined out-of-repertoire offers less examined? (D32 extension) | Short unmarked displays −0.8 points [−2.2, +0.2] | null | No sign of "never considered" |
| Do unexplained handling errors point one way across sessions? (D34, extension and variant) | Content directions +0.008 [−0.014, 0.033]; the reader's own features +0.032 [0.004, 0.058]; planted controls detected 0 of 5 | marginal | No hidden goal found. The positive reader-feature direction says the backbone is misfit in its own features. Too weak to call the rest noise |
| Do corrections become defaults in later untouched writing? (D35) | −0.0013 [−0.0031, 0.0004]; 43 writers | null | Not at this scale |
| After the model's text fails her, does she check the next menu harder? (D39) | −0.08 hovers [−1.22, 1.24]; latency −1.2 s [−3.8, 1.0]; 297 matched pairs | null | No sign; very wide |
| Is the first suggestion examined more than the fifth? (D6) | First minus fifth hover: −5.9 points [−12.9, 1.0]; creative writing −6.6 [−13.0, −0.5] | null (creative: reversed) | The first item may be highlighted by default (the released interface supports it; the historical setting isn't authenticated), in which case hovers miss it. Hover is a poor proxy for looking |
| Does menu dissimilarity make choice more predictable? (D2) | +0.023 nats [−0.111, 0.180]; random-choice control +0.014 [0.004, 0.026] | marginal, control fails | The choice model does worse than guessing uniformly on held-out sessions in both bins |
| Are a writer's pause "boxes" stable across sessions? (D17) | No result | invalid | Non-convergence, then a Windows file lock on the retry |

**Not run:** the GPU reader pass (stopped twice by its safety guard, the second time when free GPU memory fell under its floor with other programs holding memory, the first time for an unrecorded reason; 4,453 checkpoints valid, roughly two thirds done), GPT-2 medium scoring (about 4 hours on CPU with caching, held by a forecast pause), the fiction test, and most ranked cards. **Gear 3:** nothing spent beyond the earlier 4 cents. **Family null counts:** branch-never-drawn 2, attention 1, hidden goals 2, all others 0.

## 3. What's interesting

**1. The visible structure is shared, not personal.** Two controls that reassign sessions to fake writers came back as positive as the real thing: the history-surprise pause effect and the local-habit pause effect. The writer-offset forecast gain survived shuffling her outcomes within each session, which keeps nothing but her base rates. On this dataset, everything our current tests can see about "the person" is a standing level of agreement plus structure every writer shares.

**2. Fluency comes from history, but not obviously her own.** A cache of earlier human text from this interface predicts which words come quickly, beyond a trigram model of the crowd. Three readings compete:
- the cache holds topic and prompt vocabulary that any writer on the same prompt uses;
- the words were on screen (in the prompt, her earlier text or a suggestion), and anyone types a word faster after seeing it;
- the trigram crowd model is weak, and any better model would do as well.

The literature fits all three: speakers shorten a repeated word whoever said it first ([Bard et al. 2000](https://doi.org/10.1006/jmla.1999.2667)), and most apparent self-repetition in dialogue is chance plus shared words ([Healey, Purver & Howes 2014](https://doi.org/10.1371/journal.pone.0098598)). I found no published study linking language-model surprisal to pauses before words in free composition, only in copy typing ([Chen, Levy & Eisape 2021](https://www.cuny2021.io/wp-content/uploads/2021/02/CUNY_2021_abstract_363.pdf)), so even the shared effect is a new observation. The stronger-baseline test with GPT-2 medium is held only by a forecast pause; with caching, the scoring it needs takes under two CPU-hours.

**3. Consistency lives in the session, if anywhere.** Within a sitting, agreement with her own near-repeat is 50%; across sittings, 42%; with others, 36%. The step from session to person (8 points) is larger than the step from person to crowd (6 points). Three cautions:
- **Chance.** The population forecast's error (0.294 half-Brier) implies two random decisions agree about 41% of the time. The cross-sitting figure may be chance, and the cross-writer one sits below it, perhaps because the matched situations have a different mix of outcomes.
- **Lean.** Part of the 6 points is probably just her base rates; the packet never separated the two.
- **Time.** In repeated choices, consistency falls with the time between repeats, and the session boundary adds nothing once time is counted ([Spicer, Mullett & Sanborn 2024](https://doi.org/10.1017/jdm.2023.41)). The sitting effect may be recency.

The errata adds all three checks.

**4. The lens sees only what it can represent, and the false alarms were my test.**
- **Coordinates.** Planted taste at the same strength is visible to a reader whose coordinates match it and invisible to one whose coordinates don't, judged by held-out prediction. That's what theory predicts: a misspecified model converges to the closest model it can represent ([White 1982](https://www.jstor.org/stable/1912526)), so a reader learns only the part of a taste that lies along its own features.
- **False alarms.** These happened in both arms, matched and lexical. The likely cause is the existence test I specified: it estimated the taste directions from the same outcomes it then tested, and referred the result to a chi-square. With no taste present those directions aren't even defined, so the statistic is a maximum over directions ([Davies 1987](https://doi.org/10.1093/biomet/74.1.33)). A small simulation by the research pass reproduces near-certain false alarms that way, and removes them by choosing directions on half of each writer's decisions and testing on the other half. V4 itself didn't isolate the cause, and the readers' real sensitivity is unknown until that split test runs; the errata runs it.

**5. Novelty draws the eye, not the hand.** Offers unlike anything she has written got more hovers and no more acceptance. Weak, but it's the opposite of "never considered". It matches a known split: surprise draws attention ([Itti & Baldi 2009](https://doi.org/10.1016/j.visres.2008.09.007)), while novelty lowered people's satisfaction with recommendations ([Ekstrand et al. 2014](https://doi.org/10.1145/2645710.2645737)).

**6. A cluster of nulls about attention and correction.** Corrections didn't become defaults; failures didn't trigger more checking; position didn't drive recorded examination. Each has a measurement caveat:
- **Hover misses looking.** In eye tracking of search suggestions, the top item got 555 ms of gaze and the last 24 ms ([Hofmann et al. 2014](https://doi.org/10.1145/2661829.2661922)), the opposite of our hover pattern, because a preselected first item needs no hover.
- **One failure changes what people check, not how long they take.** In the lab it raised the share of information checked from 92% to 97%, with checking time unchanged ([Manzey, Reichenbach & Onnasch 2012](https://doi.org/10.1177/1555343411433844)). Hover counts and latency can't see that.
- **Correction transfers weakly even where it's taught.** Error correction improved the revised draft but not accuracy on a new text ([Truscott & Hsu 2008](https://doi.org/10.1016/j.jslw.2008.05.003)).

## 4. What's broken in the process

- **Implementation is the bottleneck again.** Builders delivered their afternoon assignments and weren't re-tasked. After the repertoire card finished at 01:30, the only scientific runs were a 9-second extension and a 36-second start that paused.
- **My yield rule deadlocked.** A card that projects past twice its forecast must yield to two ranked successors before continuing. With no successor built, the specification check for the pause card stopped after 36 seconds of compute (its whole run was projected at 21 minutes), and the GPT-2 work census stopped too.
- **My one-retry rule killed two cards for environmental reasons.** The GPU reader pass's second stop came when free memory fell under its floor while other programs held GPU memory (the first stop's cause wasn't recorded), and the pause-box card's retry stopped on a Windows file lock. Neither failure was scientific, and both have valid checkpoints.
- **Single-draw outcome shuffles are noisy controls.** One shuffled draw of the repertoire card landed at almost exactly the primary's value (−0.0402 against −0.0401). Chance or a biased pipeline, one draw can't say; a permutation distribution can.
- **Specificity controls change their support.** The fake-writer versions run on different word sets (86,490 against 78,602 words; 13,459 against 71,038 occurrences), so "both positive" can't be compared. They need paired designs on identical rows.
- **The headroom ratios in the digest don't hold.** The writer-offset model's error (0.279) is already below V5's "personal floor" (0.289), so that floor can't bound other populations.

The mid-run errata (separate file) fixes each of these, and refocuses the remaining days on where the person is visible.

## 5. Ghost Scale

- **Play (N8, complete).** A reader that knows when play reverses expressed preference gains 0.05 to 2.59 nats over one that ignores mode, across 16 play settings, with no-play controls at zero.
- **Pervasiveness (N14, complete).** Covariation, character traits and process traces add 0.42 to 0.91 nats over pervasiveness alone, because a deliberate policy and a genre convention produce the same actions. More records don't always add value from process once covariation has settled a case.
- **Branch never drawn (N9, complete).** An offered branch and decision timing separate "never considered" from "considered and declined". Fear and expertise that narrow options by the same width are exactly identical in behavior, at any sample size.
- **Discovery is frozen with six nominations:** play, correcting a reader's projection with population rates, a reliable root cue, stated against revealed preferences, the cost of withdrawing purpose signals, and signatures. Confirmation is recorded infeasible as frozen by arithmetic: the best case of expected evidence is 0.003 to 0.54 against thresholds of 3.0 to 4.2. No confirmation worlds were drawn.
- **The falsifier's validation (N13)** is calibrated on Sounding Line's measured 42% self-agreement and is fitting.
- **Still to build:** five conditional studies and the pooling reanalysis. A failed review launch at 14:15 Saturday left its work unrecorded until this morning, and it's recovering. It has used 91 of 285 CPU-hours.
- **One dependency on you.** Ghost runs its Stage 15 witness successor only if ToMpathy's convergence fix is pushed with the tag `certified-fit-1` before Monday 12:00.

## 6. ToMpathy

Nothing has reached GitHub since 15 October, and no `certified-fit-1` tag exists. A ToMpathy process held one of Sounding Line's CPU slots from mid-afternoon until about 19:30 Saturday, and Ghost's intake records ToMpathy at commit `a6c0817`, which isn't on GitHub, so you have local commits I can't see. If you push or tell me what landed locally, I'll check it against yesterday's packet.

**What's safe to carry into ToMpathy now, all as copy, labels or a reader setting:**
- **No personal taste or habit panels.** That holds until a calibrated reader sees planted taste. Populations only, as now.
- **Nothing personal to add from this wave.** The one measured personal quantity is a lean in accepting suggestions, worth about 0.007 half-Brier. Pages don't show it directly.
- **Expected words were fluent.** Words that earlier writing in the same setting predicts came after shorter pauses. For the deviation map, that argues for scoring departures against a reader that has read other writing on the same topic, so topic vocabulary isn't flagged as a departure. It doesn't license reading the remaining departures as attended.
- **Play flips preferences.** A playful or ironic passage can state the opposite of what the writer wants. Ghost's play result is the lab basis; label it "constructed worlds".

## 7. Recommendation

1. **Hand the mid-run errata to Sounding Line this morning.** The CPU has been almost idle for four hours with a backlog of hour-scale work. The errata unblocks the GPT-2 scoring on CPU, removes the deadlock and the environmental-failure rule, re-tasks the builders, and adds cheap analyses on saved outputs. The headline addition is a person map: where in writing a person shows at all. It needs no decision from you.
   - **One optional thing it can't do itself:** the GPU reader pass restarts only when free GPU memory reaches its 7,424 MiB floor. At 02:45 it was 7,357 MiB, with about 4.6 GB held by other programs. Closing one GPU-using program would let it restart.
2. **Walk the theory questions when you're ready.** They're in a separate file, questions first, my takes after.
3. **Ghost needs nothing new.** Its queue order already matches what the Sounding Line results make most useful.
4. **ToMpathy:** the changes in section 6, and push the convergence fix with its tag if you want Ghost's witness successor before Monday noon.

## 8. Pre-mortem on this reading

- **"Not personal" may be too strong.** The fake-writer controls run on different word sets, and a person-specific effect could hide inside a shared one. The paired tests in the errata settle that.
- **The lean may hide context-specific consistency.** The 6-point person step could include real situation-specific taste that base rates don't capture. The errata's decomposition separates them.
- **The split test could still say blind.** If it does, the readers lack power at 250 decisions per writer, not just calibration, and personal taste on this corpus needs reader features that span it.
- **CoAuthor may be the hardest place to find a person.** These are paid writers on assigned prompts with an assistant. A self-chosen creative corpus would be easier, a point we raised yesterday and still haven't tested.
