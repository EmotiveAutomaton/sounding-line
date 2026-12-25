# W17-DERIVE-cremad · Do clearer acoustic cues predict more agreement from voices than from faces?

**Registered prediction.** Acoustic resemblance to the intended emotion should track agreement more strongly in the voice condition. This is descriptive.

**Source and sample.** Class P. [CREMA-D](https://github.com/CheyneyComputerScience/CREMA-D), [Cao and colleagues (2014)](https://doi.org/10.1109/TAFFC.2014.2336244). ODbL 1.0 and DbCL 1.0. Recordings and responses stay local. After 38 exclusions the archive contains 7,404 clips, 218,565 responses and 2,443 judges. Both judge panels covered every modality on 7,266 clips from 91 actors.

**Registered quantities.** Measure resemblance by the squared distance advantage of the intended emotion over other emotions, using duration, root mean square amplitude, peak amplitude and sign changes. Learn category means on other actors. For each clip, a scoring judge earns the fraction of independent reference judges who chose the same label. Center resemblance within actor, multiply by agreement and average equally across actors. The first contrast uses voice agreement minus face agreement. Each 95% interval uses 2,000 draws on the named axis. Each control used 200 simulated panels. Admission required at most ten positive calls under the null and at least 160 with the planted signal.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Voice minus face · resampling actors | 0.00265755 [0.00145173, 0.00387727] | 91 actors | 7266 | Descriptive |
| Voice minus face · resampling judges | 0.00265755 [0.00124053, 0.00405451] | 1221 scoring judges | 7266 | Descriptive |
| Voice and face · resampling actors | 0.00368447 [0.00280637, 0.00463207] | 91 actors | 7266 | Descriptive |
| Voice and face · resampling judges | 0.00368447 [0.00247063, 0.00497699] | 1221 scoring judges | 7266 | Descriptive |
| Positive calls without a signal | 1 | 200 simulated panels | — | Control |
| Positive calls with a known signal | 200 | 200 simulated panels | — | Control |

**Verdict — Descriptive.** Both controls passed. The two resampling schemes estimate the same contrast while varying different groups.

**Limit.** The reference panel stays fixed. Neither interval captures both actor and judge variation together. Agreement can reflect a shared mistake.

**Withholding and release condition.** The separate voice and face estimates are withheld together. The reference groups would leave a complement below eleven, and either component could reveal the other by subtraction. Releasing both requires adequate support in every intersection and complement.

[Released table](W17-DERIVE-cremad.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK17/DERIVE-cremad.json)
