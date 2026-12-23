# W16-R3-SPEECH-chunk-overwriting · Do writers keep distinctive details more often after a familiar phrase than after isolated overlapping words?

**Registered prediction.** Phrase coverage should predict more retention and unpaired overlap less retention.

**Source and sample.** Class P. [Hippocorpus](https://allenai.org/data/hippocorpus), V3 and [CoAuthor](https://coauthor.stanford.edu/), original research logs. Only aggregate comparisons are released. See the [study protocol](../../design/stage-15/week16/R3-SPEECH-chunk-overwriting.md). Use unambiguous same-writer retellings and revision bursts touching at least two existing clauses. Observations count eligible clauses within a passage or burst.

**Registered quantities.** For each ten percentage points of coverage in the prior clause, estimate how often words and adjacent pairs unique to the current clause survive. Distinguish exact phrases from leftover shared words. Include lag three, length, position and unique word fraction. Remove passage or burst means. Refit both outcomes on whole-writer resamples. Use 2,000 whole-person draws for 95% percentile intervals. For each source use 200 synthetic normal panels with up to 512 clusters. Count positive lower bounds at zero and find the first shift reaching 160 at 0, 0.1, 0.25, 0.5, 1 or 2 standard deviations.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Retell · unique word retention · prior phrase | -0.00295338 [-0.0081805, 0.00248069] | 1280 people | 25471 | Descriptive |
| Retell · unique word retention · prior unpaired word | -0.000917054 [-0.00520366, 0.00362559] | 1280 people | 25471 | Descriptive |
| Retell · unique word retention · phrase minus word | -0.00203633 [-0.00779328, 0.00435108] | 1280 people | 25471 | Descriptive |
| Retell · unique word retention · prior phrase minus distant phrase | -0.00220406 [-0.0104024, 0.00611321] | 1280 people | 25471 | Descriptive |
| Retell · unique pair retention · prior phrase | -0.00426642 [-0.00712663, -0.00106303] | 1280 people | 25471 | Descriptive |
| Retell · unique pair retention · prior unpaired word | 0.00221479 [-0.000205646, 0.00452508] | 1280 people | 25471 | Descriptive |
| Retell · unique pair retention · phrase minus word | -0.00648122 [-0.00971809, -0.00314236] | 1280 people | 25471 | Descriptive |
| Retell · unique pair retention · prior phrase minus distant phrase | -0.00217421 [-0.00681258, 0.00257146] | 1280 people | 25471 | Descriptive |
| Revision · unique word retention · prior phrase | -0.000584666 [-0.00613236, 0.00170163] | 43 people | 14397 | Descriptive |
| Revision · unique word retention · prior unpaired word | 0.000352886 [-0.0035764, 0.0029701] | 43 people | 14397 | Descriptive |
| Revision · unique word retention · phrase minus word | -0.000937552 [-0.0053901, 0.00176553] | 43 people | 14397 | Descriptive |
| Revision · unique word retention · prior phrase minus distant phrase | -0.000211645 [-0.00701754, 0.0033563] | 43 people | 14397 | Descriptive |
| Revision · unique pair retention · prior phrase | -0.00160401 [-0.00740866, 0.000785708] | 43 people | 14397 | Descriptive |
| Revision · unique pair retention · prior unpaired word | -0.000149141 [-0.00488391, 0.00290473] | 43 people | 14397 | Descriptive |
| Revision · unique pair retention · phrase minus word | -0.00145487 [-0.0056268, 0.00153862] | 43 people | 14397 | Descriptive |
| Revision · unique pair retention · prior phrase minus distant phrase | -0.00165725 [-0.00897828, 0.00224152] | 43 people | 14397 | Descriptive |
| stories · null calls | 4 | 200 panels | — | Control |
| stories · first shift with at least 160 calls (SD) | 0.25 | 200 panels | — | Control |
| revisions · null calls | 7 | 200 panels | — | Control |
| revisions · first shift with at least 160 calls (SD) | 0.5 | 200 panels | — | Control |

**Verdict — description.** Constructed changes verified order, survival of distinctive details, UTF-16 boundaries and opposite slopes. The synthetic diagnostic tests averaging alone. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. Exposure covers these source tasks. Art and ToMpathy cannot infer individual intent from these aggregates.

**Limit.** Punctuation approximates clauses. Lexical survival also reflects topic and editing. An adjacent phrase and a competing word need not cause compression and interference. The two tasks have different writers. Shared prompts are not resampled.

**Withholding and release condition.** Use only the verified timing roster of 1,399 CoAuthor sessions across 61 writers. Exclude ambiguous matches and short passages. Release no writing, session links or individual coefficients.

[Released table](W16-R3-SPEECH-chunk-overwriting.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/R3-SPEECH-chunk-overwriting.json)
