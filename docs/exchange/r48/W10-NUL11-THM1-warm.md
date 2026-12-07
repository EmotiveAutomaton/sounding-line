# W10-NUL11-THM1-warm · Can the warm-side control estimate a thermal slope after shuffling votes?

**Registered prediction.** Shuffling thermal sensation within each building breaks its relation to temperature. Count passing and unsupported copies separately.

**Source and sample.** Class P. ASHRAE Global Thermal Comfort Database II v2.1.0, Földváry Ličina et al. (2018), CC BY 4.0. [Parent binding](../../design/stage-15/week10/THM1_SIDES_BINDING.md). The original warm-side fit uses 12,252 votes from 37 buildings. The data projection lacks a distinct-person key.

**Registered quantities.** Reuse the registered warm-side fit. For 2,000 copies shuffle votes within each building and re-estimate its neutral temperature. Each pooled fit needs 30 eligible buildings.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Warm buildings / far-to-near slope ratio | 0.631772 [0.451459, 0.894267] | 37 buildings | 12252 | Descriptive |
| Shuffled fits below support floor | 2000 | 2000 shuffled copies | — | Control |
| Supported shuffled fits | 0 | 2000 shuffled copies | — | Support |
| steeper_far shuffled passes | 0 | 2000 shuffled copies | — | Control |
| duller_far shuffled passes | 0 | 2000 shuffled copies | — | Control |

**Verdict — observed estimate reproduced, all shuffled fits void.** The original warm-side estimate and both interval endpoints reproduced. All 2,000 shuffles fell below the building floor, leaving no estimable comparison under shuffling.

**Limit.** Temperatures and votes come from different occupants. This control does not establish a false-positive rate. Parkinson (2016) studied thermal pleasure, a different measure.

**Withholding and release condition.** All registered aggregate cells are filed. Participant halves require a person key.

[Released table](W10-NUL11-THM1-warm.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/NUL11-THM1-warm.json)
