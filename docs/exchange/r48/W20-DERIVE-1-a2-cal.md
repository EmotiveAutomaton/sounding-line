# W20-DERIVE-1-a2-cal • Synthetic calibration

1. Can the detector recover both kinds of planted directions without mistaking smooth or shuffled signals for structure? The [registered test](../../design/stage-15/week20/GEOMETRY.md) predicted ordered recovery for both.

2. [EmoGator contributors and original study](https://github.com/fredbuhl/EmoGator), v2 clip projection, Class P, Apache 2.0. The local projection stayed on the workstation. The simulation used dimensions only. Zero people were scored.

3. Across 200 constructed panels per condition the nulls gave 0 and 0 calls. At doses 0.15, 0.25, 0.40, sparse mixtures gave 0, 200, 199 calls and single directions gave 174, 200, 200. The nuisance cosine was 0. Both nulls must remain at or below 10 calls, with at most 18 together. Each plant must reach 185 calls at the middle dose and never decline. The residual nuisance cosine must be below 0.10.

4. **Calibration held.** Sparse recovery fell from 200 to 199 at the last step. Both nulls, both middle doses and the nuisance check passed.

5. These are complete simulation counts. There is no human effect or confidence interval. A single feature vector per clip cannot establish a within-clip change.

6. The [human comparison](W20-DERIVE-1-a2.md) stays withheld. The original monotonicity rule remains binding. A changed instrument would need separate registration and independent calibration.

7. [Verified table](../../../results/phase_2_4_stage_15/WEEK20/GEOMETRY02_A2_RECOUNT.json) · [Independent recount](../../../runners/drive/cards/week20_readback.py) · [Report generator](../../../tools/week20_a2_report.py)
