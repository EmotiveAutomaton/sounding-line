# W10-HLF2-OWN1-half0 · Did a browser’s own choices predict its held-back choices better?

**Registered prediction.** Both gains must meet the registered rule, and crowd gain must clear zero on the nearest-even dimension. The margin is 0.000136 nats per choice.

**Source and sample.** Class P. Awad et al. (2018), Moral Machine. [Source archive](https://osf.io/3hvt2/). 151,094 returning browser fingerprints, 5,978,070 trace and 5,871,230 held-back dimension records. One response can supply two dimensions. This is visitor hash half 0, selected by the first SHA-256 byte modulo two before fitting.

**Registered quantities.** held back, not later. Within each browser, sort distinct choice keys by seeded hash and hold back the lowest half, rounding down. Fit the registered shrinkage operator, compare whole-browser log-loss gains, and bootstrap 2,000 times. Crowd probabilities use the trace. The bands describe browser-dimension cells.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| held back, not later / own_over_crowd, nats per choice | 0.00373213 [0.00362381, 0.0038399] | 151094 browser fingerprints | 5871230 | Predicted direction |
| held back, not later / own_beats_crowd, shuffled traces meeting rule | 0 | 200 shuffles | — | Descriptive |
| held back, not later / own_over_stranger, nats per choice | 0.00694812 [0.00683924, 0.00705689] | 151094 browser fingerprints | 5871230 | Predicted direction |
| held back, not later / own_beats_stranger, shuffled traces meeting rule | 7 | 200 shuffles | — | Descriptive |
| held back, not later / dimension-specific over general, nats per choice | 0.00269415 [0.00259099, 0.0027949] | 151094 browser fingerprints | — | Descriptive |
| held back, not later / Species, crowd trace probability | 0.789916 | 151094 roster browsers | — | Descriptive |
| held back, not later / Species, own_over_crowd, nats per choice | 0.0216129 [0.0212801, 0.0219648] | 145439 browser fingerprints | — | Descriptive |
| held back, not later / Species, own_over_stranger, nats per choice | 0.0236702 [0.0233212, 0.0240273] | 145439 browser fingerprints | — | Descriptive |
| held back, not later / Intervention, crowd trace probability | 0.454803 | 151094 roster browsers | — | Descriptive |
| held back, not later / Intervention, own_over_crowd, nats per choice | 0.0015415 [0.00139712, 0.0016914] | 151094 browser fingerprints | — | Descriptive |
| held back, not later / Intervention, own_over_stranger, nats per choice | 0.00561628 [0.00546648, 0.00576887] | 151094 browser fingerprints | — | Descriptive |
| held back, not later / Gender, crowd trace probability | 0.561684 | 151094 roster browsers | — | Descriptive |
| held back, not later / Gender, own_over_crowd, nats per choice | 0.00280387 [0.00261319, 0.00298448] | 145319 browser fingerprints | — | Descriptive |
| held back, not later / Gender, own_over_stranger, nats per choice | 0.00414483 [0.0039501, 0.00433151] | 145319 browser fingerprints | — | Descriptive |
| held back, not later / Fitness, crowd trace probability | 0.594029 | 151094 roster browsers | — | Descriptive |
| held back, not later / Fitness, own_over_crowd, nats per choice | 0.00223705 [0.00206969, 0.0024168] | 143353 browser fingerprints | — | Descriptive |
| held back, not later / Fitness, own_over_stranger, nats per choice | 0.00340889 [0.00323229, 0.00359579] | 143353 browser fingerprints | — | Descriptive |
| held back, not later / 0 trace choices, gain over crowd | 0 | 16093 browser-dimension cells | — | Descriptive |
| held back, not later / 1-2 trace choices, gain over crowd | 0.00646967 | 227411 browser-dimension cells | — | Descriptive |
| held back, not later / 3-5 trace choices, gain over crowd | 0.0124321 | 148822 browser-dimension cells | — | Descriptive |
| held back, not later / 6-9 trace choices, gain over crowd | 0.0137304 | 28107 browser-dimension cells | — | Descriptive |
| held back, not later / 10+ trace choices, gain over crowd | 0.0024097 | 164772 browser-dimension cells | — | Descriptive |

**Verdict — met.** Own versus crowd met. Own versus stranger met. The nearest-even dimension was Intervention, with crowd gain 0.001541 [0.001397, 0.001691].

**Limit.** The split is not in time, so this shows that her own choices tell her other choices and does not show that earlier ones tell later ones. A fingerprint identifies a browser. Four dimensions of one game are a narrow trace, and careless answering can contribute to a gain.

**Withholding and release condition.** The per-dimension, count-band and specific-over-general readings are descriptive. Chronological inference requires the separate ordered unit.

[Released table](W10-HLF2-OWN1-half0.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/HLF2-OWN1-half0.json)
