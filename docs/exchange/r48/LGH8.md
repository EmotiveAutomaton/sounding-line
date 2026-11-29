# LGH8 · Does a more voiced laugh draw fewer joiners when voicing is measured over the same initial half second?

**Registered prediction.** The results thread predicted that the earlier negative association would disappear or turn positive with equal windows. The rival required a negative half-second estimate with its interval below zero in both corpora.

**Source and sample.** Class P. ICSI Meeting Corpus (Janin et al., 2003) and AMI Meeting Corpus (Carletta et al., 2005), including OpenSLR SLR16 under its modified CC BY-NC-SA terms. Each corpus has a separate fit. The half-second analysis included 2,808 laughs from 51 people in 75 ICSI meetings and 2,544 laughs from 179 people in 171 AMI meetings.

**Registered quantities.** On the held-out roster, a laugh had to last through the measurement window with no other speaker starting to laugh. Voicing is the fraction of acoustically active frames that are voiced. Joining means another speaker started laughing in the next 1.5 seconds. Coefficients are differences in joining probability per unit of voiced fraction. Model 1 compares laughs by the same person and holds laugh length fixed. Model 2 also adjusts for relative level and recent laughter. Model 3 also adjusts for the meeting. Each interval uses 2,000 whole-meeting draws. Each model has 200 within-laugher shuffles of joining, with the middle 95% of shuffled estimates in the table. The 0.3-second window is the registered second reading.

ICSI, 0.5 seconds, voicing model 1: 0.0854301 [0.0203515, 0.152035] (51 people).

<details><summary>All 48 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| ICSI, 0.5 seconds meetings | 75 | 51 people | 2808 | Support |
| ICSI, 0.5 seconds laughers | 51 | 51 people | 2808 | Support |
| ICSI, 0.5 seconds laughs | 2808 | 51 people | 2808 | Support |
| ICSI, 0.5 seconds, voicing model 1 | 0.0854301 [0.0203515, 0.152035] | 51 people | 2808 | Descriptive |
| ICSI, 0.5 seconds, voicing model 1 shuffle 2.5th percentile | -0.0743053 | 51 people | 2808 | Control |
| ICSI, 0.5 seconds, voicing model 1 shuffle 97.5th percentile | 0.0940427 | 51 people | 2808 | Control |
| ICSI, 0.5 seconds, voicing model 2 | 0.0691652 [0.00534651, 0.132865] | 51 people | 2808 | Descriptive |
| ICSI, 0.5 seconds, voicing model 2 shuffle 2.5th percentile | -0.0738882 | 51 people | 2808 | Control |
| ICSI, 0.5 seconds, voicing model 2 shuffle 97.5th percentile | 0.0924556 | 51 people | 2808 | Control |
| ICSI, 0.5 seconds, voicing model 3 | 0.0898808 [0.0233309, 0.150736] | 51 people | 2808 | Descriptive |
| ICSI, 0.5 seconds, voicing model 3 shuffle 2.5th percentile | -0.0821916 | 51 people | 2808 | Control |
| ICSI, 0.5 seconds, voicing model 3 shuffle 97.5th percentile | 0.097543 | 51 people | 2808 | Control |
| ICSI, 0.3 seconds meetings | 75 | 51 people | 3209 | Support |
| ICSI, 0.3 seconds laughers | 51 | 51 people | 3209 | Support |
| ICSI, 0.3 seconds laughs | 3209 | 51 people | 3209 | Support |
| ICSI, 0.3 seconds, voicing model 1 | 0.0302538 [-0.0457253, 0.102366] | 51 people | 3209 | Descriptive |
| ICSI, 0.3 seconds, voicing model 1 shuffle 2.5th percentile | -0.0660275 | 51 people | 3209 | Control |
| ICSI, 0.3 seconds, voicing model 1 shuffle 97.5th percentile | 0.0883068 | 51 people | 3209 | Control |
| ICSI, 0.3 seconds, voicing model 2 | 0.0149338 [-0.061227, 0.0855228] | 51 people | 3209 | Descriptive |
| ICSI, 0.3 seconds, voicing model 2 shuffle 2.5th percentile | -0.0665393 | 51 people | 3209 | Control |
| ICSI, 0.3 seconds, voicing model 2 shuffle 97.5th percentile | 0.0878742 | 51 people | 3209 | Control |
| ICSI, 0.3 seconds, voicing model 3 | 0.026262 [-0.0522354, 0.0960102] | 51 people | 3209 | Descriptive |
| ICSI, 0.3 seconds, voicing model 3 shuffle 2.5th percentile | -0.0658267 | 51 people | 3209 | Control |
| ICSI, 0.3 seconds, voicing model 3 shuffle 97.5th percentile | 0.0821008 | 51 people | 3209 | Control |
| AMI, 0.5 seconds meetings | 171 | 179 people | 2544 | Support |
| AMI, 0.5 seconds laughers | 179 | 179 people | 2544 | Support |
| AMI, 0.5 seconds laughs | 2544 | 179 people | 2544 | Support |
| AMI, 0.5 seconds, voicing model 1 | -0.0370427 [-0.127294, 0.0467529] | 179 people | 2544 | Descriptive |
| AMI, 0.5 seconds, voicing model 1 shuffle 2.5th percentile | -0.0691254 | 179 people | 2544 | Control |
| AMI, 0.5 seconds, voicing model 1 shuffle 97.5th percentile | 0.0970166 | 179 people | 2544 | Control |
| AMI, 0.5 seconds, voicing model 2 | -0.0639149 [-0.158106, 0.0188741] | 179 people | 2544 | Descriptive |
| AMI, 0.5 seconds, voicing model 2 shuffle 2.5th percentile | -0.080503 | 179 people | 2544 | Control |
| AMI, 0.5 seconds, voicing model 2 shuffle 97.5th percentile | 0.101748 | 179 people | 2544 | Control |
| AMI, 0.5 seconds, voicing model 3 | -0.0679417 [-0.161498, 0.0200225] | 179 people | 2544 | Descriptive |
| AMI, 0.5 seconds, voicing model 3 shuffle 2.5th percentile | -0.0847048 | 179 people | 2544 | Control |
| AMI, 0.5 seconds, voicing model 3 shuffle 97.5th percentile | 0.0991574 | 179 people | 2544 | Control |
| AMI, 0.3 seconds meetings | 171 | 183 people | 3091 | Support |
| AMI, 0.3 seconds laughers | 183 | 183 people | 3091 | Support |
| AMI, 0.3 seconds laughs | 3091 | 183 people | 3091 | Support |
| AMI, 0.3 seconds, voicing model 1 | -0.0454742 [-0.11356, 0.0228974] | 183 people | 3091 | Descriptive |
| AMI, 0.3 seconds, voicing model 1 shuffle 2.5th percentile | -0.0510292 | 183 people | 3091 | Control |
| AMI, 0.3 seconds, voicing model 1 shuffle 97.5th percentile | 0.0611437 | 183 people | 3091 | Control |
| AMI, 0.3 seconds, voicing model 2 | -0.0788278 [-0.147785, -0.0103668] | 183 people | 3091 | Descriptive |
| AMI, 0.3 seconds, voicing model 2 shuffle 2.5th percentile | -0.056285 | 183 people | 3091 | Control |
| AMI, 0.3 seconds, voicing model 2 shuffle 97.5th percentile | 0.0604145 | 183 people | 3091 | Control |
| AMI, 0.3 seconds, voicing model 3 | -0.0877726 [-0.154582, -0.0176799] | 183 people | 3091 | Descriptive |
| AMI, 0.3 seconds, voicing model 3 shuffle 2.5th percentile | -0.0554505 | 183 people | 3091 | Control |
| AMI, 0.3 seconds, voicing model 3 shuffle 97.5th percentile | 0.0708638 | 183 people | 3091 | Control |

</details>

**Verdict — earlier negative association not reproduced.** With the half-second window, the within-laugher coefficient was +0.085 (95% interval +0.020 to +0.152) in ICSI and -0.037 (95% interval -0.127 to +0.047) in AMI. All three ICSI intervals were positive. All three AMI intervals included zero. The earlier negative association did not reproduce across both corpora. With the 0.3-second window, all three ICSI intervals and the first AMI interval included zero. The two AMI models adjusting for relative level and recent laughter had negative intervals. The AMI reading depends on the window and adjustment.

**Limit.** A funnier moment can increase both voicing and joining. Only laughs still alone at the end of the window enter the analysis. Laughter that overlaps speech is excluded from ICSI and may be a kind of its own.

**Withholding and release condition.** All registered fits, intervals, support counts and shuffle estimates are reported by corpus and window. [Full shuffle table](../../../results/phase_2_4_stage_15/WEEK8/LGH8_SHUFFLES.csv).

[Released table](LGH8.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK8/LGH8_EQUAL_WINDOW_JOINING.md)
