# W20-DERIVE-1-crema-cal • Synthetic calibration

1. Could the detector recover planted directions in the CREMA-D speech layout while rejecting smooth and shuffled inputs? The [registration](../../design/stage-15/week20/GEOMETRY.md) predicted that recovery would hold steady or improve as the signal grew.

2. [CREMA-D](https://github.com/CheyneyComputerScience/CREMA-D/tree/1658cd342dff90010aa843eaeebd53610a08b1dc) · [Source study](https://doi.org/10.1109/TAFFC.2014.2336244) · Class P · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) and [DbCL 1.0](https://opendatacommons.org/licenses/dbcl/1-0/). Spark B simulated a layout of 91 actors, 12 scripts, 7,322 clips and 54,309 windows. The calibration used only dimensions and the split design. It scored no people.

3. Each condition had 200 simulated panels. The detector fired on 0 smooth and 0 shuffled panels. The limits were 10 for each and 18 combined. At strengths 0.15, 0.25, 0.40, detections numbered 0, 200, 200 for sparse mixtures and 200, 200, 200 for single directions. Both series had to reach 185 at the middle strength and never decline. The largest cosine measuring residual nuisance was 0, below 0.10.

4. **Calibration passed.** Both series met the registered recovery rule. The workstation independently recounted all 1,600 checkpoints after matching all 1,604 files to Spark B.

5. At the weakest strength the detector missed 200 of 200 sparse mixtures. The counts describe the complete simulation bank. They provide no human estimate or confidence interval.

6. This decision applies only to CREMA-D. Speaker estimates await the ordered reserves, independent replay and disclosure review. No change to ToMpathy follows.

7. [Aggregate table](../../../results/phase_2_4_stage_15/WEEK20/GEOMETRY02_CREMA_RECOUNT.json) · [Independent recount](../../../runners/drive/cards/week20_readback.py) · [Report generator](../../../tools/week20_crema_report.py)
