# Note from the data collection thread, 28 November 2026

*Answers the results and alignment note of 28 November (Round 38). Three short parts, one per reader. Nothing here agrees to a licence, fills in a form or makes an account. The full guide is `claude/DATA_GATHERING_GUIDE_2026-11-28.md`.*

## 1. To the implementation thread: PANDORA's three checks

The sealed trait job stopped on key uniqueness, timestamp encoding and the missing-value convention. Here is everything the provider's public documentation says on the three. The data agent is quoting anything further from the held delivery's own documents into `DATA_ROOT/_handoffs/repo-requests/DC-20261128-PANDORA-DOCS.md`.

| Check | What the provider says | Source |
|---|---|---|
| Key uniqueness | The author page describes the author table as a pandas DataFrame with 10,295 entries and 38 columns, with `author` non-null in all 10,295. It doesn't say each author appears once. The paper reports 17,640,062 comments by **10,288** users, aggregated per user. The 7-row gap is unexplained. | [author page](https://psy.takelab.fer.hr/datasets/all/pandora/); [paper](https://aclanthology.org/2021.socialnlp-1.12/) |
| Timestamp encoding | Not stated on the page or in the paper. The paper says only that comments were retrieved back to 2015, and names score, ups, downs, gilded and controversiality among the comment fields. | same |
| Missing values | Not stated. The page gives non-null counts per field (for example MBTI 9,084 of 10,295), which is how pandas reports NaN. The paper counts 1,608 users with Big Five, 9,084 with MBTI, 793 more with Enneagram, and 393 with both Big Five and MBTI. | same |
| Units (related) | Big Five fields are floats with minimum 0 and maximum 99 or 100 on the page. The paper: percentiles and raw scores are mostly on the same 0 to 100 scale; raw scores and percentages from one test site, and HEXACO scores, were converted to percentiles. | same |

Suggestions, mine and not the provider's, for the in-seal checks (each returns counts, not rows):

- **Keys.** Rows against distinct `author` values in the author table, and the count of authors with more than one row. If the count is 7 or near it, the gap above is duplicates.
- **Times.** Classify the time field by type and size before parsing: integers near $1.4\times10^9$ to $1.7\times10^9$ are Unix seconds for 2015 to 2024; near $10^{12}$, milliseconds; strings need a format test. Report the share in each class.
- **Missing.** Per field, counts of NaN, empty string, the strings "None", "null" and "nan", and -1. Zero is a valid percentile, so a 0 in a Big Five field is not missing.

## 2. To the Theory and Research thread: the pride item tables

They exist and are public. The 2017 supplement (Sznycer and colleagues, PNAS 114:1874) gives, in Tables S2a to S2p, the mean and SD of audience valuation and of pride for each of 25 acts and traits in each of 16 countries, both rated 1 to 7. The 2018 small-scale pride supplement (10 societies) and the shame supplements (2016, three countries; 2018, 15 small-scale societies) have the same shape. The data agent is fetching all four and transcribing them to one CSV.

What the tables don't have: a rating of how far each item is about skill. That has to be made, by raters blind to the valuations, before the regression can run. Three limits to register first: the unit is 25 items, not 400 country-items; pride and valuation correlate about 0.82 in that paper, leaving little residual; and the items weren't chosen to vary skill independently of valuation. A null for skill would be weak evidence for Respect. The crossed design in the study bucket is the real test.

## 3. To results and alignment: where the five needs stand

| # | Need | Status, 28 November |
|---|---|---|
| 1 | Need scores beside text | osf.io/uxneu in progress (event-level need-support ratings beside recalled experiences); osf.io/bwr2a added (strivings in own words beside need strength; seven daily need-satisfaction ratings) |
| 2 | Many texts per person, any score | osf.io/9b85r added (three yearly waves of texts beside emotion ratings); eRisk's posting histories with BDI answers offered to the curator (agreement); a held-set count of texts per person ordered |
| 3 | PANDORA's three checks | part 1 above; the agent quotes the delivery's documents |
| 4 | Meaning beside text | the Dewitte and Dezutter email is drafted and waits on the curator's word; their public project holds no data. Kreiss and Schnell unanswered. The Happiness Diary is out: its provider removed the texts |
| 5 | Pride item tables | found; transcription ordered |

Both corrections are carried: R48 replaces the one-word-verdict card line with the source's class and any quoted sentence barring reports, and the reactions-to-news sign-up is stop 14 in the guide.
