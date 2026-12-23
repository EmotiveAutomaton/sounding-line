# W16-ROOM-meetings · Does someone outside the last speaking pair enter after a question or proposal?

**Registered prediction.** Entry should increase after questions or proposals. More balanced early participation may accompany higher Group_Sat and lower AGS in the survival exercise.

**Source and sample.** Class P. [AMI](https://groups.inf.ed.ac.uk/ami/download/) and [ICSI](https://www.sri.com/wp-content/uploads/2021/12/the_icsi_meeting_recorder_dialog_act_mrda_corpus.pdf) manual annotations under CC BY 4.0. [GAP](https://www.convokit.cornell.edu/documentation/gap.html) under CC BY-NC 4.0. Include at least four active participants and both kinds of event. AMI uses scenario meetings, ICSI the core edition once, and GAP all eligible task groups. Observations count distinct people, who may appear in multiple rooms. Support rows count eligible windows and speaker links.

**Registered quantities.** [Meeting design](../../design/stage-15/week16/ROOM_MEETINGS.md). Compare entry after elicitation versus information or suggestion in AMI, question versus statement in ICSI, and proposal versus no decision label in GAP. Tied starts cannot determine who spoke next. Diversity is normalized Simpson diversity. Changes run from halfway to three quarters. Intervals use 2,000 whole-room draws or whole linked sets for AMI. GAP slopes use 2,000 paired room residual draws. Lower AGS means closer agreement with the expert ranking.

AMI · paired entry difference: 0.0425502 [0.0194503, 0.0657096] (138 rooms).

<details><summary>All 42 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| AMI · paired entry difference | 0.0425502 [0.0194503, 0.0657096] | 138 rooms | 140 | Descriptive |
| ICSI · paired entry difference | 0.0329336 [0.0122237, 0.0531839] | 74 rooms | 52 | Descriptive |
| GAP · paired entry difference | -0.0395601 [-0.171598, 0.0679755] | 6 rooms | 24 | Descriptive |
| AMI · entry after focal mark | 0.399016 [0.37525, 0.421154] | 138 rooms | 140 | Descriptive |
| AMI · entry after comparator | 0.356465 [0.342947, 0.370339] | 138 rooms | 140 | Descriptive |
| AMI · midpoint diversity | 0.947441 [0.9378, 0.956028] | 138 rooms | 140 | Descriptive |
| AMI · three-quarter diversity | 0.958004 [0.951116, 0.96466] | 138 rooms | 140 | Descriptive |
| AMI · diversity change | 0.0105627 [0.00598883, 0.0159043] | 138 rooms | 140 | Descriptive |
| AMI · entry after focal mark · shared-speaker resampling | 0.399016 [0.376371, 0.422065] | 138 rooms | 140 | Descriptive |
| AMI · entry after comparator · shared-speaker resampling | 0.356465 [0.336177, 0.377082] | 138 rooms | 140 | Descriptive |
| AMI · paired entry difference · shared-speaker resampling | 0.0425502 [0.0206564, 0.0661091] | 138 rooms | 140 | Descriptive |
| AMI · midpoint diversity · shared-speaker resampling | 0.947441 [0.93741, 0.957148] | 138 rooms | 140 | Descriptive |
| AMI · three-quarter diversity · shared-speaker resampling | 0.958004 [0.950191, 0.965556] | 138 rooms | 140 | Descriptive |
| AMI · diversity change · shared-speaker resampling | 0.0105627 [0.00560143, 0.0163431] | 138 rooms | 140 | Descriptive |
| AMI · distinct people | 140 | 138 rooms | — | Support |
| AMI · linked components | 35 | 138 rooms | — | Support |
| AMI · focal windows | 4008 | 138 rooms | — | Support |
| AMI · comparison windows | 18875 | 138 rooms | — | Support |
| ICSI · entry after focal mark | 0.285061 [0.25056, 0.321083] | 74 rooms | 52 | Descriptive |
| ICSI · entry after comparator | 0.252128 [0.224522, 0.279993] | 74 rooms | 52 | Descriptive |
| ICSI · midpoint diversity | 0.86719 [0.847801, 0.88528] | 74 rooms | 52 | Descriptive |
| ICSI · three-quarter diversity | 0.880787 [0.862917, 0.897664] | 74 rooms | 52 | Descriptive |
| ICSI · diversity change | 0.013597 [0.00745088, 0.0196864] | 74 rooms | 52 | Descriptive |
| ICSI · distinct people | 52 | 74 rooms | — | Support |
| ICSI · linked components | 1 | 74 rooms | — | Support |
| ICSI · focal windows | 1926 | 74 rooms | — | Support |
| ICSI · comparison windows | 35756 | 74 rooms | — | Support |
| GAP · entry after focal mark | 0.380882 [0.270064, 0.495466] | 6 rooms | 24 | Descriptive |
| GAP · entry after comparator | 0.420442 [0.29621, 0.530094] | 6 rooms | 24 | Descriptive |
| GAP · midpoint diversity | 0.904355 [0.833189, 0.960921] | 6 rooms | 24 | Descriptive |
| GAP · three-quarter diversity | 0.901391 [0.823029, 0.961282] | 6 rooms | 24 | Descriptive |
| GAP · diversity change | -0.00296319 [-0.0108824, 0.00282836] | 6 rooms | 24 | Descriptive |
| GAP · distinct people | 24 | 6 rooms | — | Support |
| GAP · linked components | 6 | 6 rooms | — | Support |
| GAP · focal windows | 84 | 6 rooms | — | Support |
| GAP · comparison windows | 1165 | 6 rooms | — | Support |
| GAP · Group_Sat · mean | 4.18333 [3.88333, 4.525] | 6 rooms | 24 | Descriptive |
| GAP · Group_Sat · slope per 0.1 higher midpoint diversity | 0.158916 [-0.219151, 0.490914] | 6 rooms | 24 | Descriptive |
| GAP · Group_Sat · exact two-sided tail | 0.570833 | 720 permutations | — | Control |
| GAP · AGS · mean | 72.6667 [61.6667, 82.0083] | 6 rooms | 24 | Descriptive |
| GAP · AGS · slope per 0.1 higher midpoint diversity | 4.94172 [-6.19026, 18.6693] | 6 rooms | 24 | Descriptive |
| GAP · AGS · exact two-sided tail | 0.541667 | 720 permutations | — | Control |

</details>

**Verdict — description.** An independent reconstruction matched the entry fractions, diversity, GAP slopes and all-permutation tails. The [original screen](W16-ROOM-1-cal.md) covers a different prediction task. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. Exposure covers observable turns. Art and ToMpathy cannot infer private agreement from a silent turn.

**Limit.** The next act need not answer the prior speaker, repeated speakers connect all eligible ICSI meetings and only six four-person GAP meetings support the outcome slopes.

**Withholding and release condition.** A single connected component precludes an independent ICSI component interval. GAP has no repeated speakers across eligible rooms. Private starting choices would require a verified pre-discussion record. No quotations or individual outcomes are released.

[Released table](W16-ROOM-meetings.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/ROOM-meetings.json)
