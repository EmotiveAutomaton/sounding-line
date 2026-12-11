# W11-GEN3-ugm-kernel · Do older offers affect felt valence beyond the current offer?

**Registered prediction.** Test the signed weight of older offers at the source-matched margin, with passing within-play shuffles.

**Source and sample.** Class P. Heffner, Son and FeldmanHall (2021), Study 1, responder-role records as bound for UGM1. 201 responders, 4020 trials before the first gap.

**Registered quantities.** Time starts at the first trial. Estimate four free lag weights and the older tail, with 2,000 whole-responder bootstrap draws and 200 shuffles. The primary and expectation-adjusted streams are fitted separately.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| offer / w / lag 0 | 824.594 [788.762, 859.182] | 201 people | 4020 | Descriptive |
| offer / w / lag 1 | 5.37875 [-10.5428, 21.3248] | 201 people | 4020 | Descriptive |
| offer / w / lag 2 | -0.76585 [-15.2029, 13.8278] | 201 people | 4020 | Descriptive |
| offer / w / lag 3 | 3.70912 [-11.2045, 18.5878] | 201 people | 4020 | Descriptive |
| offer / w0 | 824.594 [788.762, 859.182] | 201 people | 4020 | Descriptive |
| offer / tail | 10.9805 [1.3001, 20.7706] | 201 people | 4020 | Descriptive |
| offer / lobe | 8.32202 [-15.8155, 32.91] | 201 people | 4020 | Descriptive |
| offer / lobe_ratio | 0.0100923 [-0.0192269, 0.0400747] | 201 people | 4020 | Descriptive |
| offer / shape | -0.988466 [-1.02197, -0.9542] | 201 people | 4020 | Descriptive |
| offer / negative-lobe shuffle passes | 0 | 201 people | 200 | Control |
| offer_minus_expected / w / lag 0 | 569.865 [539.86, 598.77] | 201 people | 4020 | Descriptive |
| offer_minus_expected / w / lag 1 | -14.9372 [-36.3628, 6.68499] | 201 people | 4020 | Descriptive |
| offer_minus_expected / w / lag 2 | -27.7603 [-45.8671, -8.24933] | 201 people | 4020 | Descriptive |
| offer_minus_expected / w / lag 3 | -2.5513 [-20.6878, 15.0666] | 201 people | 4020 | Descriptive |
| offer_minus_expected / w0 | 569.865 [539.86, 598.77] | 201 people | 4020 | Descriptive |
| offer_minus_expected / tail | 6.8836 [-9.83263, 23.5344] | 201 people | 4020 | Descriptive |
| offer_minus_expected / lobe | -45.2488 [-80.4631, -11.2384] | 201 people | 4020 | Descriptive |
| offer_minus_expected / lobe_ratio | -0.0794026 [-0.140381, -0.019914] | 201 people | 4020 | Descriptive |
| offer_minus_expected / shape | -1.09075 [-1.16044, -1.02276] | 201 people | 4020 | Descriptive |
| offer_minus_expected / negative-lobe shuffle passes | 0 | 201 people | 200 | Control |
| Calibrated older-offer margin | 0.1 | 201 people | — | Control |
| Calibration pass fraction, plant 0.0 | 0.05 | 100 invented worlds | — | Control |
| Calibration pass fraction, plant 0.1 | 1 | 100 invented worlds | — | Control |
| Calibration pass fraction, plant 0.2 | 1 | 100 invented worlds | — | Control |
| Calibration pass fraction, plant 0.4 | 1 | 100 invented worlds | — | Control |

**Verdict — missed.** Actual offer: missed. Expectation-adjusted stream: met. See CAL4-GEN3-ugm for sensitivity. The actual-offer calibration passed in 5 of 100 no-plant worlds and 100 of 100 at the smallest plant. The companion uses the offer minus the responder's expectation.

**Limit.** Responders rated how they felt after each computer offer. Each responder played one sequence.

**Withholding and release condition.** Only group summaries are filed. Participant keys and trial histories are absent. The closest actual-offer comparison is UGM1; the phone-game precedent is Rutledge et al. (2014).

[Released table](W11-GEN3-ugm-kernel.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/GEN3-ugm-kernel.json)
