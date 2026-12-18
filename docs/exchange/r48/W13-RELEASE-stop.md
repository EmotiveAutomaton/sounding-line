# W13-RELEASE-stop · Does resolving uncertainty change the next inspection at equal opportunity?

**Registered prediction.** Resolving a specific uncertainty could predict a private repair beyond total vigilance.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). 1,600 simulated editors with 24 opportunities each, eight stipulated agent types.

**Registered quantities.** Randomize one of three disclosures. Estimate each next-action risk and its difference from sham. Resample the same editing agent as a cluster. [Operator](../../../runners/drive/cards/week13_release.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| style resolved / stop | 0.351114 | 12842 12842 decisions | — | Descriptive |
| style versus sham / stop | 0.102836 [0.0910402, 0.1148] |  risk difference | — | Descriptive |
| meaning resolved / stop | 0.371929 | 12782 12782 decisions | — | Descriptive |
| meaning versus sham / stop | 0.123651 [0.111581, 0.135986] |  risk difference | — | Descriptive |
| sham resolved / stop | 0.248278 | 12776 12776 decisions | — | Descriptive |
| style resolved / style | 0.150366 | 12842 12842 decisions | — | Descriptive |
| style versus sham / style | -0.197552 [-0.20894, -0.186619] |  risk difference | — | Descriptive |
| meaning resolved / style | 0.459787 | 12782 12782 decisions | — | Descriptive |
| meaning versus sham / style | 0.111869 [0.0997382, 0.123567] |  risk difference | — | Descriptive |
| sham resolved / style | 0.347918 | 12776 12776 decisions | — | Descriptive |
| style resolved / meaning | 0.49852 | 12842 12842 decisions | — | Descriptive |
| style versus sham / meaning | 0.0947165 [0.0832069, 0.106839] |  risk difference | — | Descriptive |
| meaning resolved / meaning | 0.168284 | 12782 12782 decisions | — | Descriptive |
| meaning versus sham / meaning | -0.23552 [-0.248552, -0.222786] |  risk difference | — | Descriptive |
| sham resolved / meaning | 0.403804 | 12776 12776 decisions | — | Descriptive |

**Verdict — description.** This tests recovery under the stated generator.

**Limit.** Only the generated rules are identified. Neither a check nor its duration establishes human motivation.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-RELEASE-stop.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/RELEASE-stop.json)
