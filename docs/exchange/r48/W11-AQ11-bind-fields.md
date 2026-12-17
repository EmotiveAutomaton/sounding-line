# AQ11-bind · Source fields

## Held field key

The held folder contains one data table, `study1_ug.csv`. The readme and methods describe the task. Short descriptions of ancillary fields follow the column labels where no separate dictionary is supplied. The time units of the response-time fields are unspecified here.

| Field | Meaning |
|---|---|
| `sub` | Participant key. Values omitted. |
| `role` | Self indicates the responder. Other indicates the third-party decision maker. |
| `trial` | Within-person round number. |
| `unfairness` | Offer unfairness variable. Use reward for the amount offered. |
| `RP` | Predicted amount for the responder before the offer. |
| `RP_RT` | Time to predict the offer. |
| `EP_X1` | Expected pleasantness on the horizontal axis. |
| `EP_Y1` | Expected activation on the vertical axis. |
| `EP_RT` | Time to place the predicted emotion on the grid. |
| `feedback_X1` | Experienced pleasantness after seeing the offer. |
| `feedback_Y1` | Experienced activation after seeing the offer. |
| `feedback_RT` | Time to place the experienced emotion on the grid. |
| `choice` | Accept or reject. The supplied model labels the probability of 1 as rejection. |
| `choice_RT` | Decision time. |
| `partnerName` | Displayed partner label. Values omitted. |
| `reward` | Amount offered to the responder, before the decision. |
| `RPE` | Offered amount less predicted amount. |
| `EPE_X1` | Experienced less predicted pleasantness. |
| `EPE_Y1` | Experienced less predicted activation. |
| `RP_scale` | Scaled form of `RP`. The analysis uses scaling without centering for the prediction-error terms. |
| `EP_X1_scale` | Scaled form of `EP_X1`. The analysis uses scaling without centering for the prediction-error terms. |
| `EP_Y1_scale` | Scaled form of `EP_Y1`. The analysis uses scaling without centering for the prediction-error terms. |
| `feedback_X1_scale` | Scaled form of `feedback_X1`. The analysis uses scaling without centering for the prediction-error terms. |
| `feedback_Y1_scale` | Scaled form of `feedback_Y1`. The analysis uses scaling without centering for the prediction-error terms. |
| `reward_scale` | Scaled form of `reward`. The analysis uses scaling without centering for the prediction-error terms. |
| `unfairness_norm` | Normalized unfairness variable. |
| `EPE_X1_scale` | Scaled form of `EPE_X1`. The analysis uses scaling without centering for the prediction-error terms. |
| `EPE_Y1_scale` | Scaled form of `EPE_Y1`. The analysis uses scaling without centering for the prediction-error terms. |
| `RPE_scale` | Scaled form of `RPE`. The analysis uses scaling without centering for the prediction-error terms. |
| `erqCogReapp` | Cognitive reappraisal score. |
| `erqExpSupp` | Expressive suppression score. |
| `erqTotal` | Emotion regulation total. |
| `tasDesFeel` | Difficulty describing feelings score. |
| `tasIdeFeel` | Difficulty identifying feelings score. |
| `tasExtThink` | Externally oriented thinking score. |
| `tasTotal` | Questionnaire total. |
| `tasLabel` | Questionnaire classification. The held readme supplies no thresholds. |
| `age` | Age field, header only. |
| `gender` | Header only. No demographic values read. |
| `study` | Study indicator. |
