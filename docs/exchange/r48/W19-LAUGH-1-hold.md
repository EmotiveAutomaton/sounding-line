# W19-LAUGH-1 · What can the recordings identify?

## 1. Question and claim

Can five laugh functions predict a subsequent response beyond affiliation and available acoustic cues? None of the three sources supports the registered human comparison.

## 2. Source, sample and whole-universe form

The AMI Meeting Corpus (Carletta et al., 2005) contributed XML annotations only. The graph used 171 meetings and 34 speaker components before identifying 138 four-role meetings. ICSI contributed meeting annotations and speaker metadata. The annotation sources use CC BY 4.0. CANDOR (Class S) remained sealed on the workstation. The target in each case is the whole source population. No headset recording was aligned to a word or exported.

## 3. Synthetic calibration and confound rivals

Each entry counts calls in 200 simulated panels with ideal mode labels. The first null has a single affiliation signal. The second assigns responses across components. Limits are 10 per null and 18 together, with monotone recovery of at least 180 at 0.25. These are checks of what a perfectly labeled instrument could do.

| Design | Affiliation | Reassigned | 0.15 | 0.25 | 0.40 |
|---|---:|---:|---:|---:|---:|
| AMI | 0 | 0 | 200 | 200 | 200 |
| CANDOR | 0 | 0 | 0 | 0 | 0 |

AMI passes this feasibility test. CANDOR fails recovery. All 75 ICSI meetings belong to one connected component even with exact enrollment tags. A held-out component comparison there cannot be calibrated.

## 4. Estimate and interval

**Withheld.** No human evaluation fold opened. No human estimate or interval follows from these simulations. Keep the fifth family position.

## 5. Independent check

A second calculation read the saved statistics and rechecked all calls. Separate XML inspection found nonempty addressing fields in 22 AMI scenario meetings. The manual documents 18 meetings. Neither count identifies the recipient codes or establishes coding before the reply. Rechecking the ICSI acts found no standalone joke tag and no verified compound grammar. There was no human score to rebuild. [Control table](../../../results/phase_2_4_stage_15/WEEK19/LAUGH-1_CONTROLS.json) · [Verifier](../../../runners/drive/cards/week19_laugh_hold.py)

## 6. What changes in ToMpathy

No parameter changes. A delayed reply alone cannot identify the function of a laugh.

## 7. Hard limit

AMI needs an authenticated recipient dictionary and reply-independent timing. ICSI needs independent speaker components as well as a joke codebook. CANDOR needs validated speaker-specific boundaries that resolve 400 and 500 milliseconds and a sensitive instrument. One-second summaries cannot resolve these cutoffs.
