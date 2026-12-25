# SOCIAL-1 · AMI role and word timing

## DESIGN CHECK (2026-12-24)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: under the null, confusing a job title with an instruction can increase apparent authority. Under the alternative an erroneous join can lower coverage. Require matching clock, word, role, training and marker decisions on the same eligible items.

Verdict bands per arm, exhaustive: reject any reader disagreement. Preserve uncertain labels as unresolved. Agreement qualifies an annotation path only. No lead decision, participant table or new study.

## What can be measured

Use only the [bound AMI annotations](SOCIAL_1.md) and the previously checked task and role definitions from Carletta et al. The original broad screen allowed any manager suggestion or elicitation. This stricter check asks whether the same person can supply both kinds of utterance with explicit language. It is a conservative proxy, not a source label. Sparse coverage cannot rule out less literal directives or remove a corpus from the registered comparison.

* A PM suggestion in class 6 must start with “you must”, “you have to” or “you need to” and continue for at least one word. Generic proposals and shared suggestions do not qualify.
* A request in classes 5, 8, 11 or 13 must name a part of the remote control or a technical feature. Use the fixed product vocabulary in [the reader](../../../../runners/drive/cards/week17_ami_context.py) across PM, ME, ID and UI. Leave all missing roles unresolved.
* Require a unique inclusive act span fully owned by one transcribed segment on the roster channel. Remove edge punctuation only. A break, missing time, overlap, second owner, or forced word outside the transcription window excludes that span. Follow the source warnings for TS3009c channel 3, EN2002a, EN2002c and EN2003a. Never assign by file order.

## Eligibility and verification

Keep the 171 meetings in their original five connected folds. In each worker, rebuild both training vocabularies on the other four folds only, excluding warned tracks. Use the existing lower training median and tie rule. Check the identity, onset, duration and surprise class of each candidate after a single um, uh or word gap independently. Candidate tokens are not adjudicated concepts. No gap proves silence. Count each held assignment once. Keep text, identifiers and individual labels in memory only. Do not read audio, partner responses as outcomes, votes, ratings or private sources.

Run the constructed cases and design lint, then verify with `python -m tools.week17_ami_roles --verify` and supply that exact plan hash to `--after`. The existing Gear 2 controller budgets four GiB and forecasts 300 CPU seconds per fold. Use one numerical thread per job, with no clock, CPU cap or GPU. Reconcile 682 held assignments, 11 warned channels, 171 meetings and the fold hashes against the original graph, with actual costs and independent checkpoint validation. Retain failure receipts. Do not change the protected family or admit a headset edition from a metadata review.
