# W12-X23-extra-gates · Exploratory. Which requirements prevent the simulated detectors from qualifying?

**Registered prediction.** Exploratory. X23-map had no qualifying length. Each requirement is checked separately here.

**Source and sample.** Class P. The five verified Week 12 X23 count tables and the exact reconstructed map. Each detector has 40 layouts across five durations, four sample sizes and two sampling rates. The same simulated diaries are scored by all three detectors.

**Registered quantities.** At learning rate 0.1 require 80% detection, at most 10% calls in each control, and rising recovery across rates. Count overlapping failures, then count layouts failing each requirement alone.

exposure / Detected learning at 0.1: 25 (40 layouts).

<details><summary>All 69 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| exposure / Detected learning at 0.1 | 25 | 40 layouts | — | Descriptive |
| exposure / Clean on all four controls | 0 | 40 layouts | — | Descriptive |
| exposure / Pass before requiring rising recovery | 0 | 40 layouts | — | Descriptive |
| exposure / Pass all requirements | 0 | 40 layouts | — | Descriptive |
| exposure / Fail fixed | 30 | 40 layouts | — | Descriptive |
| exposure / Additional passes if only fixed omitted | 0 | 40 layouts | — | Descriptive |
| exposure / Fail trait | 31 | 40 layouts | — | Descriptive |
| exposure / Additional passes if only trait omitted | 0 | 40 layouts | — | Descriptive |
| exposure / Fail jump | 40 | 40 layouts | — | Descriptive |
| exposure / Additional passes if only jump omitted | 0 | 40 layouts | — | Descriptive |
| exposure / Fail patch | 30 | 40 layouts | — | Descriptive |
| exposure / Additional passes if only patch omitted | 0 | 40 layouts | — | Descriptive |
| exposure / Fail sensitivity | 15 | 40 layouts | — | Descriptive |
| exposure / Additional passes if only sensitivity omitted | 0 | 40 layouts | — | Descriptive |
| exposure / Fail rise | 39 | 40 layouts | — | Descriptive |
| exposure / Additional passes if only rise omitted | 0 | 40 layouts | — | Descriptive |
| exposure / Mean pass fraction in fixed | 0.63725 | 8000 simulated diaries | — | Descriptive |
| exposure / Mean pass fraction in trait | 0.642625 | 8000 simulated diaries | — | Descriptive |
| exposure / Mean pass fraction in jump | 0.910625 | 8000 simulated diaries | — | Descriptive |
| exposure / Mean pass fraction in patch | 0.663 | 8000 simulated diaries | — | Descriptive |
| exposure / Mean pass fraction in 0.02 | 0.900375 | 8000 simulated diaries | — | Descriptive |
| exposure / Mean pass fraction in 0.05 | 0.745125 | 8000 simulated diaries | — | Descriptive |
| exposure / Mean pass fraction in 0.1 | 0.664875 | 8000 simulated diaries | — | Descriptive |
| rise / Detected learning at 0.1 | 25 | 40 layouts | — | Descriptive |
| rise / Clean on all four controls | 0 | 40 layouts | — | Descriptive |
| rise / Pass before requiring rising recovery | 0 | 40 layouts | — | Descriptive |
| rise / Pass all requirements | 0 | 40 layouts | — | Descriptive |
| rise / Fail fixed | 29 | 40 layouts | — | Descriptive |
| rise / Additional passes if only fixed omitted | 0 | 40 layouts | — | Descriptive |
| rise / Fail trait | 30 | 40 layouts | — | Descriptive |
| rise / Additional passes if only trait omitted | 0 | 40 layouts | — | Descriptive |
| rise / Fail jump | 40 | 40 layouts | — | Descriptive |
| rise / Additional passes if only jump omitted | 0 | 40 layouts | — | Descriptive |
| rise / Fail patch | 28 | 40 layouts | — | Descriptive |
| rise / Additional passes if only patch omitted | 0 | 40 layouts | — | Descriptive |
| rise / Fail sensitivity | 15 | 40 layouts | — | Descriptive |
| rise / Additional passes if only sensitivity omitted | 0 | 40 layouts | — | Descriptive |
| rise / Fail rise | 39 | 40 layouts | — | Descriptive |
| rise / Additional passes if only rise omitted | 0 | 40 layouts | — | Descriptive |
| rise / Mean pass fraction in fixed | 0.64325 | 8000 simulated diaries | — | Descriptive |
| rise / Mean pass fraction in trait | 0.645375 | 8000 simulated diaries | — | Descriptive |
| rise / Mean pass fraction in jump | 0.90475 | 8000 simulated diaries | — | Descriptive |
| rise / Mean pass fraction in patch | 0.650875 | 8000 simulated diaries | — | Descriptive |
| rise / Mean pass fraction in 0.02 | 0.9 | 8000 simulated diaries | — | Descriptive |
| rise / Mean pass fraction in 0.05 | 0.743125 | 8000 simulated diaries | — | Descriptive |
| rise / Mean pass fraction in 0.1 | 0.663375 | 8000 simulated diaries | — | Descriptive |
| repair / Detected learning at 0.1 | 0 | 40 layouts | — | Descriptive |
| repair / Clean on all four controls | 1 | 40 layouts | — | Descriptive |
| repair / Pass before requiring rising recovery | 0 | 40 layouts | — | Descriptive |
| repair / Pass all requirements | 0 | 40 layouts | — | Descriptive |
| repair / Fail fixed | 0 | 40 layouts | — | Descriptive |
| repair / Additional passes if only fixed omitted | 0 | 40 layouts | — | Descriptive |
| repair / Fail trait | 39 | 40 layouts | — | Descriptive |
| repair / Additional passes if only trait omitted | 0 | 40 layouts | — | Descriptive |
| repair / Fail jump | 0 | 40 layouts | — | Descriptive |
| repair / Additional passes if only jump omitted | 0 | 40 layouts | — | Descriptive |
| repair / Fail patch | 28 | 40 layouts | — | Descriptive |
| repair / Additional passes if only patch omitted | 0 | 40 layouts | — | Descriptive |
| repair / Fail sensitivity | 40 | 40 layouts | — | Descriptive |
| repair / Additional passes if only sensitivity omitted | 0 | 40 layouts | — | Descriptive |
| repair / Fail rise | 21 | 40 layouts | — | Descriptive |
| repair / Additional passes if only rise omitted | 0 | 40 layouts | — | Descriptive |
| repair / Mean pass fraction in fixed | 0.035625 | 8000 simulated diaries | — | Descriptive |
| repair / Mean pass fraction in trait | 0.72825 | 8000 simulated diaries | — | Descriptive |
| repair / Mean pass fraction in jump | 0.03125 | 8000 simulated diaries | — | Descriptive |
| repair / Mean pass fraction in patch | 0.231875 | 8000 simulated diaries | — | Descriptive |
| repair / Mean pass fraction in 0.02 | 0.075625 | 8000 simulated diaries | — | Descriptive |
| repair / Mean pass fraction in 0.05 | 0.09475 | 8000 simulated diaries | — | Descriptive |
| repair / Mean pass fraction in 0.1 | 0.113 | 8000 simulated diaries | — | Descriptive |

</details>

**Verdict — description.** The exposure detector reached 80% detection in 25 of 40 layouts and exceeded the false-call limit for a single jump in 40. The rise detector reached 80% detection in 25 of 40 layouts and exceeded the false-call limit for a single jump in 40. The repair detector reached 80% detection in 0 of 40 layouts and exceeded the false-call limit for a single jump in 0. Removing any one requirement alone admitted no additional layout.

**Limit.** These counts describe one simulated learning rule. Omitting a requirement illustrates a failure mode and does not qualify a design.

**Withholding and release condition.** All registered aggregate results are reported. Individual records remain private.

[Released table](W12-X23-extra-gates.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK12/X23-extra-gates.json)
