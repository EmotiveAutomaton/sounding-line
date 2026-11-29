# SET8. The count curve on real diaries (the analyst's; rule-defined)

- **Rule.** Every diary with a median of 14 or more days a person and at least one feeling bound with one need or event. For k = 7, 14, 21, 30, 45 and 60 days where the diary has them: draw k of her days at random, twenty times, and compute the stepped-up repeat of the level, of the dial and of each slope (`ops/op_person_slopes.py`). Of the diaries with no pair bound, the six of 30 days or more a person (0004, 0015, 0033, 0037, 0040, 0066) are bound by row ADM3's method if they hold any feeling with any event, and listed as empty if not. The diaries of 14 to 29 days with no usable pair (0001, 0014, 0035, 0055 and 0076, which bind none, and 0060, whose one pair has a feeling answered yes or no) are listed by id and left out this week.
- **Filed.** One curve a diary and setting, beside SET1's curve for a diary of that count.
- **Guess (the analyst's).** At every count real people's curves lie below the made world's middle spread.
- **Limit sentence.** Days dropped at random are not days never asked. A person who answers for 60 days differs from one who stops at 14.
- **What changes in the engine.** The number of days the engine should ask for before it shows a person row.
