# W10-BRS1-purity · Are writing bursts more concentrated on a single topic than a sentence-position-matched reference?

**Registered prediction.** Positive excess purity at the registered two-second threshold.

**Source and sample.** Class P. CoAuthor writing sessions and original event timestamps. 61 contributing writers from the verified roster of 61 across 1,399 logs.

**Registered quantities.** Compare topic purity with the reference stratified by sentence position. Resample whole writers and report one- and five-second thresholds alongside the primary.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Two-second bursts, excess topic purity | -0.00235872 [-0.00386271, -0.000743773] | 61 people | 23807 | Descriptive |
| 1.0 seconds / excess purity | -0.0022059 [-0.00359673, -0.000853846] | 61 people | 25920 | Descriptive |
| 1.0 seconds / purity | 0.96541 | 61 people | — | Descriptive |
| 1.0 seconds / ref_purity | 0.967616 | 61 people | — | Descriptive |
| 1.0 seconds / n_bursts | 25920 | 61 people | — | Descriptive |
| 2.0 seconds / excess purity | -0.00235872 [-0.00386271, -0.000743773] | 61 people | 23807 | Descriptive |
| 2.0 seconds / purity | 0.955197 | 61 people | — | Descriptive |
| 2.0 seconds / ref_purity | 0.957556 | 61 people | — | Descriptive |
| 2.0 seconds / n_bursts | 23807 | 61 people | — | Descriptive |
| 5.0 seconds / excess purity | -0.00325907 [-0.00525879, -0.00123555] | 61 people | 21116 | Descriptive |
| 5.0 seconds / purity | 0.94411 | 61 people | — | Descriptive |
| 5.0 seconds / ref_purity | 0.947369 | 61 people | — | Descriptive |
| 5.0 seconds / n_bursts | 21116 | 61 people | — | Descriptive |
| 1.0 seconds / permutation band centre | 2.23963e-06 [-0.000746888, 0.000751368] | 61 people | 200 | Control |
| 1.0 seconds / shuffles meeting criterion | 0 | 61 people | 200 | Control |
| 2.0 seconds / permutation band centre | 6.12786e-05 [-0.000724756, 0.000847313] | 61 people | 200 | Control |
| 2.0 seconds / shuffles meeting criterion | 0 | 61 people | 200 | Control |
| 5.0 seconds / permutation band centre | 4.89763e-05 [-0.000751698, 0.000849651] | 61 people | 200 | Control |
| 5.0 seconds / shuffles meeting criterion | 0 | 61 people | 200 | Control |

**Verdict — below support floor, descriptive.** Observed topic purity was slightly lower than the matched reference at all three thresholds.

**Limit.** 61 writers. A longer pause before a topic change also fits planning. Only surviving word onsets with registered timing are attributed.

**Withholding and release condition.** Only summary measures are reported. Sentence text and word-level provenance stay in the working area.

[Released table](W10-BRS1-purity.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/BRS1-purity.json)
