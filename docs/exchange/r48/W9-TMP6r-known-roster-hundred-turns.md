# W9-TMP6r-known-roster-hundred-turns · Do writing-trained scores track speakers' own affect and enjoyment at 100 turns?

**Registered prediction.** Worry and unpleasant outputs track own bad feeling beyond matched controls. Need tags do not track traits beyond controls.

**Source and sample.** Class S. CANDOR Tabular from BetterUp Labs, BetterUp, Inc.; Reece et al. (2023), The CANDOR corpus, Science Advances 9, eadf3197. [Tabular release](https://huggingface.co/datasets/betterup/candor-tabular). 742 speakers with 100 turns apiece in a qualifying conversation.

**Registered quantities.** One hundred hash-selected turns per speaker in one complete-rating conversation with at least 100 turns for that speaker. Common eligibility across own and partner outcomes. Two matched random-head controls. Fine, coarse and pooled forms use the installed selector. The retry requires every member of a previously disclosed roster to qualify.

worry / affect: 0.143092 [0.0660086, 0.220626] (742 people).

<details><summary>All 36 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| worry / affect | 0.143092 [0.0660086, 0.220626] | 742 people | — | Descriptive |
| worry / affect / iso reference | -0.00322395 [-0.113642, 0.103256] | 742 people | — | Descriptive |
| worry / affect / rot reference | -0.000587401 [-0.112091, 0.125322] | 742 people | — | Descriptive |
| SADNESS / affect | 0.018875 [-0.0553796, 0.0918653] | 742 people | — | Descriptive |
| SADNESS / affect / iso reference | -0.00434499 [-0.103554, 0.0942249] | 742 people | — | Descriptive |
| SADNESS / affect / rot reference | 0.0051834 [-0.0999568, 0.0964543] | 742 people | — | Descriptive |
| RAGE / affect | 0.078932 [0.0111588, 0.147627] | 742 people | — | Descriptive |
| RAGE / affect / iso reference | -0.00162276 [-0.102463, 0.11883] | 742 people | — | Descriptive |
| RAGE / affect / rot reference | 0.00077104 [-0.104019, 0.108006] | 742 people | — | Descriptive |
| FEAR / affect | 0.0480785 [-0.018681, 0.118776] | 742 people | — | Descriptive |
| FEAR / affect / iso reference | -0.00652372 [-0.103146, 0.0859881] | 742 people | — | Descriptive |
| FEAR / affect / rot reference | -0.00144884 [-0.0904754, 0.0912036] | 742 people | — | Descriptive |
| DISGUST / affect | -0.0152914 [-0.0821917, 0.0580131] | 742 people | — | Descriptive |
| DISGUST / affect / iso reference | -0.00339543 [-0.0867112, 0.093902] | 742 people | — | Descriptive |
| DISGUST / affect / rot reference | 0.00126382 [-0.112152, 0.0853649] | 742 people | — | Descriptive |
| SHAME / affect | 0.0253428 [-0.0523387, 0.0995247] | 742 people | — | Descriptive |
| SHAME / affect / iso reference | -0.000936911 [-0.0861128, 0.0962447] | 742 people | — | Descriptive |
| SHAME / affect / rot reference | 0.00274141 [-0.0889747, 0.0910038] | 742 people | — | Descriptive |
| worry / how_enjoyable | 0.150696 [0.0811052, 0.219451] | 742 people | — | Descriptive |
| worry / how_enjoyable / iso reference | -0.010392 [-0.112863, 0.116712] | 742 people | — | Descriptive |
| worry / how_enjoyable / rot reference | -0.00332696 [-0.131286, 0.116139] | 742 people | — | Descriptive |
| SADNESS / how_enjoyable | 0.0365974 [-0.0425588, 0.10949] | 742 people | — | Descriptive |
| SADNESS / how_enjoyable / iso reference | -0.00287239 [-0.0962643, 0.101537] | 742 people | — | Descriptive |
| SADNESS / how_enjoyable / rot reference | 0.00844591 [-0.109003, 0.101467] | 742 people | — | Descriptive |
| RAGE / how_enjoyable | 0.106148 [0.0362101, 0.178609] | 742 people | — | Descriptive |
| RAGE / how_enjoyable / iso reference | -0.00162047 [-0.111236, 0.11712] | 742 people | — | Descriptive |
| RAGE / how_enjoyable / rot reference | -0.00189567 [-0.119039, 0.0914582] | 742 people | — | Descriptive |
| FEAR / how_enjoyable | 0.0633095 [-0.00887556, 0.131831] | 742 people | — | Descriptive |
| FEAR / how_enjoyable / iso reference | -0.00772838 [-0.108739, 0.0921166] | 742 people | — | Descriptive |
| FEAR / how_enjoyable / rot reference | 0.00119544 [-0.0854752, 0.104912] | 742 people | — | Descriptive |
| DISGUST / how_enjoyable | 0.0441684 [-0.0316114, 0.120125] | 742 people | — | Descriptive |
| DISGUST / how_enjoyable / iso reference | 0.00147558 [-0.10159, 0.0991866] | 742 people | — | Descriptive |
| DISGUST / how_enjoyable / rot reference | -0.0012467 [-0.131817, 0.0883463] | 742 people | — | Descriptive |
| SHAME / how_enjoyable | 0.0402003 [-0.0377107, 0.118176] | 742 people | — | Descriptive |
| SHAME / how_enjoyable / iso reference | 0.00073779 [-0.0989628, 0.104097] | 742 people | — | Descriptive |
| SHAME / how_enjoyable / rot reference | 0.000535808 [-0.0980649, 0.0927365] | 742 people | — | Descriptive |

</details>

**Verdict — affect table released; trait comparison withheld.** The worry score correlated positively with the recorded affect and enjoyment ratings and exceeded both matched reference bands. None of the five unpleasant tags exceeded both bands for affect. The coarse form supplied no trait table, so the trait prediction remains open.

**Limit.** One roster and one release test; a refusal says nothing about the cells. The reader was trained on writing. These spoken turns were transcribed by a machine.

**Withholding and release condition.** The installed selector released the coarse affect form and its 200 indexed rotations. It withheld the trait table.

[Released table](W9-TMP6r-known-roster-hundred-turns.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK9/TMP6r-known-roster-hundred-turns.json) · [Retained reporting terms and source credits](../../design/stage-15/R48_SOURCE_TERMS.md)
