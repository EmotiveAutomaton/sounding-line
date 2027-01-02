# W20-DERIVE-1-ravdess-cal • Synthetic calibration

1. Can the detector recover both kinds of planted directions while rejecting smooth and shuffled inputs? The [registered test](../../design/stage-15/week20/GEOMETRY.md) predicted nondecreasing recovery with increasing signal strength.

2. [RAVDESS speech archive, release 1.0.0](https://zenodo.org/records/1188976) · [Original validation study](https://doi.org/10.1371/journal.pone.0196391) · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Class P. The speech recordings stayed on the workstation. Spark B received only the dimensions and split design for these simulations. The simulations used neither song recordings nor human ratings.

3. Each condition had 200 artificial panels. The smooth and shuffled nulls gave 0 and 0 detections. At doses 0.15, 0.25, 0.40, sparse mixtures gave 20, 200, 200 detections and single directions gave 200, 200, 200. The maximum residual nuisance cosine was 0. Each null permits at most 10 detections and both together permit at most 18. Both series must reach 185 at the middle dose and never decline. The cosine must be below 0.10.

4. **Calibration passed.** The independent workstation count matched the Spark B decision across all eight conditions.

5. The counts cover all simulated panels. They give no estimate or confidence interval for human voices. The planted directions have no emotion labels.

6. The instrument qualified for the RAVDESS comparison only. Speaker results require contributor checks, ordered reserve tiers, independent replay and release review. The five protected family positions remain fixed.

7. [Verified table](../../../results/phase_2_4_stage_15/WEEK20/GEOMETRY02_RAVDESS_RECOUNT.json) · [Independent recount](../../../runners/drive/cards/week20_readback.py) · [Report generator](../../../tools/week20_ravdess_report.py)
