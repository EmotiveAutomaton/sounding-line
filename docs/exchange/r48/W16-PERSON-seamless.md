# W16-PERSON-seamless · Do five personality scores help predict prompt exposure or first-party wording in held conversations?

**Registered prediction.** Describe all three gains. Keep task framing separate from the language of the response.

**Source and sample.** Class P. [Seamless Interaction](https://github.com/facebookresearch/seamless_interaction), [first-party annotations](https://huggingface.co/datasets/facebook/seamless-interaction), CC BY-NC 4.0. Of 4,284 participant records, 2,347 contain numeric values on all five traits and 2,280 match conversation sides. The other records in the original inventory contained the explicit nondisclosure marker. The table counts speakers and conversation sides for each comparison.

**Registered quantities.** For each held speaker, compare the average distribution of training speakers with one weighted by five-trait similarity. Keep partners and returning speakers together. Gains average each person equally, in nats per assigned prompt code (ipc_a or ipc_b) or per first-party word (1P-IS). Intervals use 2,000 paired draws of connected groups and separately of speakers. Control rows show means and central ranges from 200 panels of independent Gaussian traits with matched covariance or pairwise correlation −0.10. [Design and coding](../../design/stage-15/week16/PERSON_SEAMLESS.md).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| ipc_a · component interval | 0.000315329 [6.98737e-05, 0.000485587] | 2280 people | 67461 | Descriptive |
| ipc_a · speaker interval | 0.000315329 [0.000175845, 0.000472381] | 2280 people | 67461 | Descriptive |
| ipc_a · smooth null | -3.89011e-05 [-0.000185662, 0.000124026] | 2280 people | 67461 | Control |
| ipc_a · correlated error null | -3.46451e-05 [-0.000234658, 0.000143103] | 2280 people | 67461 | Control |
| ipc_b · component interval | -0.0051914 [-0.0102865, 0.0145133] | 424 people | 3518 | Descriptive |
| ipc_b · speaker interval | -0.0051914 [-0.00924989, -0.00150124] | 424 people | 3518 | Descriptive |
| ipc_b · smooth null | -0.000726091 [-0.00859453, 0.00816473] | 424 people | 3518 | Control |
| ipc_b · correlated error null | -0.00137135 [-0.0116479, 0.00917842] | 424 people | 3518 | Control |
| 1P-IS · component interval | -0.0133071 [-0.0282656, 0.00284386] | 60 people | 246 | Descriptive |
| 1P-IS · speaker interval | -0.0133071 [-0.0258878, -0.000805638] | 60 people | 246 | Descriptive |
| 1P-IS · smooth null | -0.0165569 [-0.0377954, 0.00533455] | 60 people | 246 | Control |
| 1P-IS · correlated error null | -0.013055 [-0.0356623, 0.00954576] | 60 people | 246 | Control |

**Verdict — description.** Pursuit OPENED. Warrant DESCRIPTIVE ONLY. Exposure concerns assigned prompts. Art and ToMpathy cannot use these role codes as personal Status or Belonging ratings. Rotating all five axes preserves the distance used here.

**Limit.** Prompt roles are assigned to tasks. No reliable speaker-to-role key is available. The first-party comparison measures wording, with only eleven independent conversation groups. It cannot identify an internal state, the cause of a feeling or a preferred social axis.

**Withholding and release condition.** Only population summaries are reported. No words, role assignments, identifiers or individual scores are released.

[Released table](W16-PERSON-seamless.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/PERSON-seamless.json)
