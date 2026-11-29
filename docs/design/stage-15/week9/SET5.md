# SET5. Diaries: her own slopes (D3, first part)

- **Sources and pairs.** One component for each diary below, as row SAD1 ran components.

| Diary | People | Occasions a person | Feelings | Needs or events |
|---|---|---|---|---|
| 0039 | 515 | 64 days | sadness | belonging |
| 0064 | 245 | 21 days by 6 | sadness, anger, fear, interest | belonging |
| 0056 | 327 | 19 days by 5 | pride, shame, sadness, anger | respect; criticism, admired, respected, upstaged |
| 0072 | 562 | 16 days | sadness, anger, fear, interest | autonomy, belonging, competence, respect |
| 0062 | 322 | 13 days by 4 | sadness, anger, fear | autonomy, belonging, competence, respect |
| ewhvs | 1,102 | up to 10 evenings | the mean of `na1` to `na5`; the mean of `pa1` to `pa5` | satisfaction less dissatisfaction for autonomy, competence, relatedness |
| 0057 | 2,272 | 8 days by 3 | pride, shame, sadness, anger | respect; criticism, admired, respected, upstaged |
| 0063 | 173 | 5 days by 10 | sadness, fear, interest | autonomy, belonging, competence, respect |
| 0070 | 82 | 5 days by 10 | sadness, anger, fear | competence |

- **Ask.** `ops/op_person_slopes.py` for each diary and feeling: `y` the feeling, `X` one column a need (its rating centred on her own mean, so that a shortfall is negative) or an event, `person`, `half` the parity of the day. A diary's count is the median number of occasions with the pair observed.
- **Scored.** Only settings the gate table passes at the diary's count: the level, the dial (the sum of her slopes) and each need's share, each by `repeats` at the bars of section 1 (0.5 in a diary; a dial met at 0.5 is also scored at 0.7 and, if met at 0.5 alone, filed as repeating, short of recovered). On held-out days, her own against a stranger's as the handoff's D3 asks: `verdict(result, None, "pooled_slopes_beat_group")`. A feeling caught by the floor rule (section 1) is not scored by this fit; it goes to `ops/op_settings_inv.py` with `robust=True`, and its plain figures are filed as a description.
- **Guess (the results thread's).** It fails at 7 days. In the longest diaries the dial and one need's share pass.
- **Control.** In each diary, the group's slope of a bad feeling it holds on the shortfall of a need it holds is positive. The pair: sadness on belonging in 0039, 0064, 0072, 0062 and 0063; sadness on respect in 0056 and 0057; sadness on competence in 0070; in ewhvs, which has no sadness item, the mean of `na1` to `na5` on the shortfall of relatedness.
- **Limit sentence.** Needs and feelings are rated at the same prompt. A slope can be a bad day colouring both. Where a diary has several occasions a day its count is in occasions, and the made world counted days: occasions inside a day share the day, so the gate is a best case for those diaries (0064, 0056, 0062, 0057, 0063, 0070).
- **Prior art.** As SET1's.
- **What changes in the engine.** Whether his "relative weightings" can be recovered from a person's own reports, and at how many days.
