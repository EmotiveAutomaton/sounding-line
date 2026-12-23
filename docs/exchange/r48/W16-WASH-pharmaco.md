# W16-WASH-pharmaco · How do classified responses and choice shares differ between each active condition and placebo?

**Registered prediction.** Estimate paired differences without a directional decision or a pooled treatment effect.

**Source and sample.** Class P. Cavanagh et al. [ds003987](https://openneuro.org/datasets/ds003987/versions/1.0.0) and Cavanagh and Frank [ds004532](https://openneuro.org/datasets/ds004532/versions/1.2.0), both CC0. Chakroun et al., [OSF vzs63](https://osf.io/vzs63/), CC BY 4.0. Derived paired summaries. See the [study protocol](../../design/stage-15/week16/WASH-pharmaco.md). Use complete numbered assignments and classified events in all required visits for each measure. Observations count classified events or block rows across the conditions required for inclusion. Sources may overlap and are never pooled.

**Registered quantities.** Subtract the person’s placebo proportion from each active proportion in percentage points. For amphetamine use explicit feedback, Go and NoGo outcomes. For cabergoline use labeled choices and feedback. For the bandit task average six block percentages within condition from Figure 5. Use 2,000 whole-cluster draws for 95% percentile intervals. For each source or domain, 200 synthetic normal panels check averaging at the first contrast’s cluster count. Count positive lower bounds at zero and find the first shift reaching 160 at 0, 0.1, 0.25, 0.5, 1 or 2 standard deviations.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| PST correct feedback · 10 mg minus placebo (pp) | 0.668481 [-1.30364, 2.7582] | 23 people | 16526 | Descriptive |
| PST correct feedback · 20 mg minus placebo (pp) | -0.776601 [-3.50649, 1.79377] | 23 people | 16526 | Descriptive |
| Go hits · 10 mg minus placebo (pp) | 2.66322 [0.96284, 4.49763] | 23 people | 12377 | Descriptive |
| Go hits · 20 mg minus placebo (pp) | 2.08377 [0.0562136, 4.54402] | 23 people | 12377 | Descriptive |
| NoGo correct rejection · 10 mg minus placebo (pp) | -1.10076 [-3.31608, 0.845411] | 23 people | 2479 | Descriptive |
| NoGo correct rejection · 20 mg minus placebo (pp) | -0.724638 [-3.62319, 1.57005] | 23 people | 2479 | Descriptive |
| Training correct responses · Cab minus placebo (pp) | 0.181831 [-4.1383, 4.40404] | 27 people | 8860 | Descriptive |
| Test correct responses · Cab minus placebo (pp) | -0.0204821 [-5.21164, 5.10455] | 27 people | 6436 | Descriptive |
| Positive feedback · Cab minus placebo (pp) | -0.545727 [-2.59268, 1.47855] | 27 people | 8861 | Descriptive |
| directed · L-dopa minus placebo (pp) | -2.42834 [-4.22663, -0.902463] | 31 people | 558 | Descriptive |
| directed · haloperidol minus placebo (pp) | 0.409595 [-1.4459, 2.13843] | 31 people | 558 | Descriptive |
| random · L-dopa minus placebo (pp) | 1.3346 [-1.0545, 3.90311] | 31 people | 558 | Descriptive |
| random · haloperidol minus placebo (pp) | 1.0663 [-1.32702, 4.05153] | 31 people | 558 | Descriptive |
| exploitation · L-dopa minus placebo (pp) | 1.09374 [-1.61919, 3.73975] | 31 people | 558 | Descriptive |
| exploitation · haloperidol minus placebo (pp) | -1.4759 [-4.48232, 1.63563] | 31 people | 558 | Descriptive |
| amphetamine · null calls | 11 | 200 panels | — | Control |
| amphetamine · first shift with at least 160 calls (SD) | 1 | 200 panels | — | Control |
| cabergoline · null calls | 4 | 200 panels | — | Control |
| cabergoline · first shift with at least 160 calls (SD) | 1 | 200 panels | — | Control |
| bandit · null calls | 9 | 200 panels | — | Control |
| bandit · first shift with at least 160 calls (SD) | 1 | 200 panels | — | Control |

**Verdict — description.** Visit mapping checks include a reversed order. The three Figure 5 choice shares sum to 100 in each block. The synthetic diagnostic tests averaging alone. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. Exposure covers these source tasks. Art and ToMpathy cannot infer individual intent from these aggregates.

**Limit.** These within-person summaries depend on classified events and recorded assignments. They cannot establish a neurotransmitter mechanism, a time course or a treatment recommendation.

**Withholding and release condition.** Hold Figure 2 because a labeled percentage exceeds 100. Hold the hormone, pupil and oxytocin comparisons for absent trial data, absent pupil measures or an unresolved treatment key respectively. No visit or participant rows are released.

[Released table](W16-WASH-pharmaco.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/WASH-pharmaco.json)
