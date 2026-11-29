# Project assessment, 9 November 2026

*Claude's assessment for Abraham, written in the theory thread. It follows the 13 October assessment and uses the same record. One picture of the theory, with a "what's been tested" view, is at `claude/THEORY_PICTURE_WHOLE_2026-11-09.html`.*

*Read first-hand: the project record (the 13 October assessment, both level sets, the corrections log, the 20 October audit of publishable findings, the 30 October and 7 November state reads), Sounding Line at its 7 November head, Ghost at its 8 November head, and ToMpathy's main and engine branches. I can only see what's been pushed.*

## Verdict

- **The idea is still good.** Reading a maker from what they made, and what generated content does to that reading, is a live question with serious neighbors. Nothing since October makes it less worth doing.
- **The program has been off its own track for about four weeks.** The goal on 13 October was to set the idea where qualified people can judge it, with an engine that reads a maker from their work. Since 18 October the engine hasn't moved and no paper has been drafted. The effort went into a general theory of emotion and into machinery for keeping agents busy.
- **Your own data has answered a question you haven't put to it.** On people, a writer is highly visible in how she produces and barely visible in what she chooses, and model readers project themselves. That's a real result, and it's publishable. It also means the values panel, read as "this author's core values, from this page", has nothing measured behind it yet.
- **Worth continuing, narrower, with a decision date.**

## What stands, on one page

| Claim | Evidence | Standing |
|---|---|---|
| A writer is identifiable from how she produces | Typing rhythm picks her out of 45 writers 98% of the time, and 82% in a later test with galleries of 30. Finished-page habits: 42%, against 3% chance | Holds, in one corpus and one interface |
| Her choices carry little of her | Her handling of suggestions is a stable lean worth about a tenth of the variance. Two of her own decisions agree 42% of the time, against 41% for two random ones | Holds |
| Model readers don't forecast individuals | A 27B model lost to plain base rates even with her history, and put 43% on "edit" against the writers' 22%. Nineteen families of per-writer models found no gain | Holds for the open models tried |
| Pauses mark departures from autopilot | Pauses lengthen before words her own history makes surprising | An association; a matched stranger's history carries a larger coefficient |
| A revision's purpose can be read | 48.5% against 25% chance, replicated, with no invented purposes on 200 unchanged sentences | Holds, though 19 surface features beat the reader |
| The field's benchmarks leak | About a sixth of one shared task's validation pairs sit in the prior year's training data. A writing dataset's headline score falls about 30 points on unseen projects | Holds; as far as the record shows, the owners haven't been told |
| Watching can't separate some accounts of a person, and a designed probe can | Constructed worlds, exact readers | Holds in its worlds |
| Choosing what to look at next by expected information beats a fixed order | 0.065 nats per case across 175 blocks | Holds in its worlds, and fails when the true mechanism is missing |
| Generated content is "legible and empty" | No randomly built reader reproduces it, and it matches the complaint people make | Constructed worlds only |
| A real maker's goals or values can be read | Never recovered | Not shown |
| Channels, set points and the ladder | One word-scale test (PLAY's order failed, the rest inconclusive). Everything else is constructed or untested | Not shown on people |

The picture's "What's been tested" button shows the same thing by position.

## Why it feels like everything keeps getting overturned

The science isn't flipping. The bookkeeping is.

- **The unit of record is too small.**
  - Sounding Line's findings file has 1,708 entries, and 72% are operations. Its state file runs to 116,000 words.
  - [Stage 15's claim ledger](https://github.com/EmotiveAutomaton/sounding-line/blob/dcbcc26de488dcc4f1213dbbd7abf7fab4d8d024/results/phase_2_4_stage_15/CLAIM_LEDGER.json) has 652 rows, and 87% are infrastructure.
  - Ghost's V27 wrote 280 verdicts in its first two days: 84 met, 106 not met, 90 unresolved. Of the 280, 203 are texture variants.
- **Many verdicts were known before they ran.**
  - In five of V27's seven studies, the packet I wrote marks a primary as fixed "by construction" and "reported for scale". They still land in the ledger as "met" or "not met".
  - An earlier Ghost report says of its own registered results: "the registered verdicts are known before running".
  - [By its 8 November check](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/aaa8020ad566e55202580e03d5860d7c91580906/docs/versions/v27-motives-and-set-points/QUEUE_REPORT_2026-11-08.md), V27 had charged about 1 hour of its budget to the seven studies, 18 to preparation, and 49 to variants, follow-ups and repairs.
- **The human sample is small.** CoAuthor has 61 writers, and instruments keep stopping one short of a gate: 24 eligible writers where 25 were required, 17 of 20 calibration worlds where 18 were required.
- **The theory moves weekly,** so each result gets re-scored against a new target. The theory files hold about 450 hypothesis rows, and roughly half are marked open.
- **Part of the noise is mine.**
  - The corrections log counts several hundred errors in my own documents caught before delivery and about a dozen after, including evidence filed against you that was for you.
  - The packets I wrote to keep the workers busy did keep them busy. That optimized utilization, not learning.

## Where the four weeks went

- **13 October:** the assessment asked for three weeks of narrowing: fix the public front (quote errata, retired claims, repo front pages), run one cheap decisive experiment, publish a short paper by 27 October, and send eight targeted asks.
- **18 October:** the ToMpathy essay went up on [LessWrong](https://www.lesswrong.com/posts/qLX6gqwZxNy6fneXM/tompathy-building-empathic-ai), without the short paper. The engine branch's last commit is the same day.
- **20 October:** the audit found nine findings that would stand up in review. None shows the engine reading a person's values.
- **Since then:**
  - the post has no comments, as of today;
  - no paper, and no trace of that experiment in the pushed repos;
  - both research repos' front pages are still dated status notes written for agents;
  - Sounding Line's research slots sat unused for 98% of their hours on 27 to 29 October and 85% in Week 4, and its commits fell from 82 a week to 15;
  - this thread ran nine rounds of theory in seven days.

You have a word for this pattern: sublimation. A hard, near thing (getting judged, making the engine real) turned into a larger, more interesting, more distant one. My read, and you'd know better: the quiet after 18 October is part of why, and I'm sorry it landed that way. It was the outcome the 13 October pre-mortem listed first: "long documents and no specific ask get no reply". It isn't a verdict on the idea.

## On scope

You set the test yourself: scope bleed is fine if it drives toward the goal. The emotion theory passes in principle, because channels and set points are what panel three would use as priors. It fails in practice, because nothing in the engine consumes them yet and nothing on people tests them. The problem isn't that the theory grew. It grew ahead of anything that could use it or check it. You've enjoyed it, which is a good reason to keep it going at a pace that doesn't feed the queues.

## What I'd change

1. **Freeze the theory at today's tables for four weeks.** Keep one hour of theory talk a week, because it's where your best ideas come from and you like it. No packets come out of it.
2. **Stop the keep-busy machinery.** An idle queue is fine. Each repo gets one question a week, picked because the engine or a paper needs it, with a verdict that can come out either way.
3. **Fly first on a logged writer.** On 30 October I proposed one CoAuthor writer with panels one and two, and on 1 November you widened it to any page found on the web. The evidence points the other way: what reads a person here is the record of the making, and the finished page alone says who and little else. So:
   - one CoAuthor writer, using the replay the engine branch already has;
   - every span marked typed, accepted or edited;
   - departures from her own autopilot marked, with the measured numbers on the panel;
   - panel three says "no admitted reader";
   - then the same on your own writing, which needs a keystroke logger. It's the better test, because you can say whether it's true.
4. **Write two pages by 20 November.** The AAAI-27 Theory of Mind for AI workshop takes extended abstracts of at most two pages, double-blind, due 20 November, with decisions on 2 December ([call](https://tom4ai.github.io/AAAI2027/call-for-papers/)). Its topics include whether language models have theory of mind or only appear to, and you have a clean answer for one case: given a writer's history, a strong open model forecasts her worse than base rates and projects its own habits. The fuller human factors paper (a stable lean, a recognizable writer, no forecastable decisions) follows, and that's the one to find a co-author for.
5. **Send five asks,** each with one question and two pages attached. Two can be the leak reports to the benchmark owners: they're useful to the people receiving them, and they introduce you.
6. **Keep one scoreboard,** the table above. A row changes only when a primary on people lands, or a constructed result replicates. I'll maintain it, and everything else goes in an appendix you don't have to read.
7. **Set a decision date: Sunday 13 December.** By then first flight has passed or failed its checks, the workshop has answered, and five asks have answers or silence. If all three come back empty, the public form of the idea isn't ready and the theory is yours to enjoy. That would be a fine thing for it to be.

## Pre-mortem

- **The autopilot isn't hers.** A stranger's history already carries a larger coefficient than her own. Then panel two marks where anyone would slow down, which shows difficulty and not her.
- **First flight is dull.** Process marks may say little a writer cares about. Then the paper carries the public case alone.
- **The freeze kills the momentum that keeps you in it.** That's what the weekly hour is for.
- **Real objection (privacy):** a values reading of a named author is an inference about beliefs, and typing rhythm [can count as biometric data](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/guidance-on-biometric-data/key-data-protection-concepts). European data law treats both kinds as special categories. I'm not a lawyer. Read yourself and consenting writers first.

## Dissent, from philosophy of science

A programme that meets each anomaly by adding structure is, in Lakatos's word, degenerating, unless it also predicts something new. You named the risk yourself on 17 October: "If everything becomes calibration, the theory can't lose." The cure is two or three dated predictions that could embarrass you.

## Three things I can't see

- what came back from the IHFES talk;
- whether any targeted asks went out;
- whether there's engine work that hasn't been pushed.

## Appendix: counts, and where they come from

- **Sounding Line** (origin/main `dcbcc26de`, 7 November 03:16 PT).
  - `FINDINGS.md`: 1,708 entries, 1,232 of them operations records (72%), about 1.2 million words.
  - `docs/STATE.md`: 116,506 words.
  - Stage 15's claim ledger: 652 rows, 568 marked infrastructure or historical infrastructure (87%).
  - Theory files: 446 hypothesis rows by my count (216 open, 95 supported, 37 rejected, 18 void, 15 narrowed).
  - Commits per week: 82 (12 to 18 October), 53, 28, 15 (2 to 8 November).
  - The Week 5 packet of 7 November isn't mentioned anywhere in the pushed record.
- **Ghost** (origin/main `aaa8020ad`, 8 November 10:25 PT).
  - `FINDINGS.md`: 572 entries. V27 has 280: 5 primaries, 203 textures, 43 follow-ups, 16 precision, 12 healing, 1 re-read. Verdicts: 84 met, 106 not met, 90 unresolved.
  - The 8 November queue report: 559 packets; charges of 1.085 study hours, 17.802 preparation hours and 48.869 follow-up, healing and texture hours; K3's 34 dynamic cards unbuilt after a numerical gate failed.
  - V27's packet marks a primary as fixed by construction in K1, K2, K3, K4 and K5. K6's primary was expected "not met" from its pre-check. K7 (laughter) was open.
  - `CLAIMS.json`: 476 claims, all tagged "miniature, architecture untested".
  - 60 commits in the week of 2 to 8 November.
- **ToMpathy.** Main at `29728fa` (14 October): front end 0.2.0, whose status file says "No live inference backend". Engine branch `codex/0.3-engine` at `5f3ad0a` (18 October), not merged. No push to any branch since.
- **Public.** The LessWrong post of 18 October showed 0 comments on 9 November.
- **Checked on 9 November:** the AAAI-27 ToM4AI call lists submissions due 20 November (anywhere on Earth), extended abstracts of at most two pages, double-blind, and notification on 2 December.
- **Scoreboard sources:** `claude/PUBLISHABLE_FINDINGS_2026-10-20.md`, `claude/LEVEL_SET_AND_QUESTIONS_2026-10-19.md`, `claude/STATE_READ_AND_QUESTIONS_2026-10-30.md`, `claude/THEORY_WALKTHROUGH_2026-11-07.md`.
- **How this was checked:** by me, against the files and the project record. No independent reader checked it this round.
