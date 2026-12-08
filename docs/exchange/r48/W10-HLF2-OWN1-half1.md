# W10-HLF2-OWN1-half1 · Did a browser’s own choices predict its held-back choices better?

**Registered prediction.** Both gains must meet the registered rule, and crowd gain must clear zero on the nearest-even dimension. The margin is 0.000136 nats per choice.

**Source and sample.** Class P. Awad et al. (2018), Moral Machine. [Source archive](https://osf.io/3hvt2/). 150,595 returning browser fingerprints, 5,815,242 trace and 5,709,058 held-back dimension records. One response can supply two dimensions. This is visitor hash half 1, selected by the first SHA-256 byte modulo two before fitting.

**Registered quantities.** held back, not later. Within each browser, sort distinct choice keys by seeded hash and hold back the lowest half, rounding down. Fit the registered shrinkage operator, compare whole-browser log-loss gains, and bootstrap 2,000 times. Crowd probabilities use the trace. The bands describe browser-dimension cells.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| held back, not later / own_over_crowd, nats per choice | 0.00364848 [0.00354224, 0.00375056] | 150595 browser fingerprints | 5709058 | Predicted direction |
| held back, not later / own_beats_crowd, shuffled traces meeting rule | 0 | 200 shuffles | — | Descriptive |
| held back, not later / own_over_stranger, nats per choice | 0.00688293 [0.00677205, 0.00698874] | 150595 browser fingerprints | 5709058 | Predicted direction |
| held back, not later / own_beats_stranger, shuffled traces meeting rule | 3 | 200 shuffles | — | Descriptive |
| held back, not later / dimension-specific over general, nats per choice | 0.00262425 [0.00252356, 0.00272037] | 150595 browser fingerprints | — | Descriptive |
| held back, not later / Species, crowd trace probability | 0.791053 | 150595 roster browsers | — | Descriptive |
| held back, not later / Species, own_over_crowd, nats per choice | 0.0214865 [0.0211216, 0.0218122] | 144891 browser fingerprints | — | Descriptive |
| held back, not later / Species, own_over_stranger, nats per choice | 0.0235391 [0.023176, 0.0238822] | 144891 browser fingerprints | — | Descriptive |
| held back, not later / Intervention, crowd trace probability | 0.455207 | 150595 roster browsers | — | Descriptive |
| held back, not later / Intervention, own_over_crowd, nats per choice | 0.00145693 [0.00130475, 0.00160139] | 150595 browser fingerprints | — | Descriptive |
| held back, not later / Intervention, own_over_stranger, nats per choice | 0.00556341 [0.00540235, 0.00571582] | 150595 browser fingerprints | — | Descriptive |
| held back, not later / Gender, crowd trace probability | 0.562943 | 150595 roster browsers | — | Descriptive |
| held back, not later / Gender, own_over_crowd, nats per choice | 0.00290155 [0.00272284, 0.003074] | 144962 browser fingerprints | — | Descriptive |
| held back, not later / Gender, own_over_stranger, nats per choice | 0.00421836 [0.00403142, 0.00439705] | 144962 browser fingerprints | — | Descriptive |
| held back, not later / Fitness, crowd trace probability | 0.594703 | 150595 roster browsers | — | Descriptive |
| held back, not later / Fitness, own_over_crowd, nats per choice | 0.00213 [0.00194016, 0.00231333] | 142933 browser fingerprints | — | Descriptive |
| held back, not later / Fitness, own_over_stranger, nats per choice | 0.00330475 [0.00311377, 0.00349989] | 142933 browser fingerprints | — | Descriptive |
| held back, not later / 0 trace choices, gain over crowd | 0 | 16171 browser-dimension cells | — | Descriptive |
| held back, not later / 1-2 trace choices, gain over crowd | 0.00633561 | 226047 browser-dimension cells | — | Descriptive |
| held back, not later / 3-5 trace choices, gain over crowd | 0.012593 | 149315 browser-dimension cells | — | Descriptive |
| held back, not later / 6-9 trace choices, gain over crowd | 0.0133301 | 28171 browser-dimension cells | — | Descriptive |
| held back, not later / 10+ trace choices, gain over crowd | 0.00225858 | 163677 browser-dimension cells | — | Descriptive |

**Verdict — met.** Own versus crowd met. Own versus stranger met. The nearest-even dimension was Intervention, with crowd gain 0.001457 [0.001305, 0.001601].

**Limit.** The split is not in time, so this shows that her own choices tell her other choices and does not show that earlier ones tell later ones. A fingerprint identifies a browser. Four dimensions of one game are a narrow trace, and careless answering can contribute to a gain.

**Withholding and release condition.** The per-dimension, count-band and specific-over-general readings are descriptive. Chronological inference requires the separate ordered unit.

[Released table](W10-HLF2-OWN1-half1.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/HLF2-OWN1-half1.json)
