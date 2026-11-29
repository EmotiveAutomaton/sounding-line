# SET9. A rater's weights in speed dating (the analyst's)

- **Gate.** Row SET1's table at fifteen occasions.
- **Ask.** `ops/op_person_slopes.py`: `y` is her yes or no; `X` is the partner's attractiveness, intelligence and ambition as the other raters saw them (row GAT3's consensus, which leaves her own rating out); `person` is the rater; `half` is the parity of the date's order.
- **Scored.** `verdict(result, "level", "repeats", bar=0.5)` and, for each of her three weights, `verdict(result, "slope_0", "repeats", bar=0.5)` to `"slope_2"`. Nothing fades between dates, so the game's bar for a level does not apply here.
- **Guess (the analyst's).** Only her level, how often she says yes, repeats. Her weights do not.
- **Limit sentence.** About fifteen four-minute dates a rater. No column for sex is read and no analysis by sex is made.
- **What changes in the engine.** Nothing unless a weight repeats; then LUST's row could carry a person's weights.
