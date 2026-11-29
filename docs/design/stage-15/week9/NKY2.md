# NKY2. Which mood answers which need's frustration, across episodes (the analyst's)

- **Source.** The need-support writing's ratings, Studies 1c and 2b only (about 396 people), the two studies that hold the nine mood words. No text is read.
- **Ask.** `ops/op_own_cross.py`, with ratings on both sides: `R` is the three needs' frustration scores (again their satisfaction scores); `Y` is three mood scores (the mean of depressed and unhappy; worried; the mean of angry and frustrated). The happy score (the mean of happy, joyful, pleased and enjoyment) is left out of `Y` and kept for the control alone, so that a cross row of opposite sign does not lift the margin. `covariates` are the study's dummy; `cluster` is the person. Registered pairs: relatedness frustration with depressed and unhappy; autonomy frustration with angry and frustrated. Then the same contrast by design: in Study 2b (about 198 people), each mood under low need support against high (`ops/op_cell_contrast.py`, one stratum, since Study 2b alone of Study 2 holds the mood words).
- **Guesses (the analyst's, from the map).** Both registered pairs clear zero and their cross rows (`kind="above"`). No guess for worried.
- **Control.** Every frustration score goes with less of the happy score.
- **Limit sentence.** One episode a person, recalled to order, with needs and mood rated together. A general bad memory moves every score.
- **Prior art.** Need frustration and negative affect are tied in print in general; the cell-by-cell form is row NKY1's, carried to a new set. Not called new.
- **What changes in the engine.** The people's side of the key column: which need's miss shows as which feeling.
