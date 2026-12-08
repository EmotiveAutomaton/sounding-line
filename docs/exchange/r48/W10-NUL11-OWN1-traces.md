# W10-NUL11-OWN1-traces · Did a browser’s own choices predict its held-back choices better?

**Registered prediction.** Both gains must meet the registered rule, and crowd gain must clear zero on the nearest-even dimension. The margin is 0.000136 nats per choice.

**Source and sample.** Class P. Awad et al. (2018), Moral Machine. [Source archive](https://osf.io/3hvt2/). 301,689 returning browser fingerprints, 11,793,312 trace and 11,580,288 held-back dimension records. One response can supply two dimensions. The extended control permutes whole traces 2,000 times.

**Registered quantities.** held back, not later. Within each browser, sort distinct choice keys by seeded hash and hold back the lowest half, rounding down. Fit the registered shrinkage operator, compare whole-browser log-loss gains, and bootstrap 2,000 times. Crowd probabilities use the trace. The bands describe browser-dimension cells.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| held back, not later / own_over_crowd, nats per choice | 0.00369033 [0.00361209, 0.00376457] | 301689 browser fingerprints | 11580288 | Predicted direction |
| held back, not later / own_beats_crowd, shuffled traces meeting rule | 0 | 2000 shuffles | — | Descriptive |
| held back, not later / own_over_stranger, nats per choice | 0.00691465 [0.00683605, 0.00698977] | 301689 browser fingerprints | 11580288 | Predicted direction |
| held back, not later / own_beats_stranger, shuffled traces meeting rule | 58 | 2000 shuffles | — | Descriptive |
| held back, not later / dimension-specific over general, nats per choice | 0.00265921 [0.00258627, 0.00272945] | 301689 browser fingerprints | — | Descriptive |
| held back, not later / Species, crowd trace probability | 0.790477 | 301689 roster browsers | — | Descriptive |
| held back, not later / Species, own_over_crowd, nats per choice | 0.0215492 [0.0212923, 0.0217796] | 290330 browser fingerprints | — | Descriptive |
| held back, not later / Species, own_over_stranger, nats per choice | 0.0236165 [0.0233662, 0.0238477] | 290330 browser fingerprints | — | Descriptive |
| held back, not later / Intervention, crowd trace probability | 0.455002 | 301689 roster browsers | — | Descriptive |
| held back, not later / Intervention, own_over_crowd, nats per choice | 0.00149929 [0.00139438, 0.001602] | 301689 browser fingerprints | — | Descriptive |
| held back, not later / Intervention, own_over_stranger, nats per choice | 0.00558785 [0.00548, 0.00569319] | 301689 browser fingerprints | — | Descriptive |
| held back, not later / Gender, crowd trace probability | 0.562305 | 301689 roster browsers | — | Descriptive |
| held back, not later / Gender, own_over_crowd, nats per choice | 0.00285272 [0.00271902, 0.00297987] | 290281 browser fingerprints | — | Descriptive |
| held back, not later / Gender, own_over_stranger, nats per choice | 0.00416736 [0.00403151, 0.00430153] | 290281 browser fingerprints | — | Descriptive |
| held back, not later / Fitness, crowd trace probability | 0.594362 | 301689 roster browsers | — | Descriptive |
| held back, not later / Fitness, own_over_crowd, nats per choice | 0.00218364 [0.00206658, 0.00230993] | 286286 browser fingerprints | — | Descriptive |
| held back, not later / Fitness, own_over_stranger, nats per choice | 0.00336635 [0.00324328, 0.0034915] | 286286 browser fingerprints | — | Descriptive |
| held back, not later / 0 trace choices, gain over crowd | 0 | 32264 browser-dimension cells | — | Descriptive |
| held back, not later / 1-2 trace choices, gain over crowd | 0.00640279 | 453458 browser-dimension cells | — | Descriptive |
| held back, not later / 3-5 trace choices, gain over crowd | 0.0125123 | 298137 browser-dimension cells | — | Descriptive |
| held back, not later / 6-9 trace choices, gain over crowd | 0.0135298 | 56278 browser-dimension cells | — | Descriptive |
| held back, not later / 10+ trace choices, gain over crowd | 0.00233439 | 328449 browser-dimension cells | — | Descriptive |

**Verdict — met.** Own versus crowd met. Own versus stranger met. The nearest-even dimension was Intervention, with crowd gain 0.001499 [0.001394, 0.001602].

**Limit.** The split is not in time, so this shows that her own choices tell her other choices and does not show that earlier ones tell later ones. A fingerprint identifies a browser. Four dimensions of one game are a narrow trace, and careless answering can contribute to a gain.

**Withholding and release condition.** The per-dimension, count-band and specific-over-general readings are descriptive. Chronological inference requires the separate ordered unit.

[Released table](W10-NUL11-OWN1-traces.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/NUL11-OWN1-traces.json)
