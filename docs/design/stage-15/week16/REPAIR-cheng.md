# W16-REPAIR-cheng · Affirmation and repair intentions

Use Cheng and colleagues, [Studies 2 and 3](https://osf.io/smvw7/), [article](https://doi.org/10.1126/science.aec8352), under the archived MIT terms. Fit the randomized intention-to-treat difference in repair_score separately within each study. Predict lower intentions in the affirmation condition. Report the contrast in trust_score on observed responses as a companion. Keep each study_row in its own study. Treat a study response as one participant under the supplied design. Give each scenarioNum by is_anthro stratum its observed fraction of the Study 2 sample. Use scenarioNum alone in Study 3. Hold these weights fixed across arms and resample whole respondents within each arm and stratum.

Contrast an explicit action marker on responseText or the first assistant_response following user_submit. Use the release array in time order, including ties. Ignore all other message content. Record the number of assistant responses per log and the share reaching three replies. The marker requires an action verb and a suggestion or direct imperative in the same sentence without a nearby negation. Treat it as a mediator description only. Predict fewer suggestions with affirmation. Retain neither content nor respondent data. Check the two condition mappings, reply ownership and sign separately. The project licence is retained alongside the source. No original data or code from the provider are redistributed.

Follow the [common checks](R46.md). A repair intention does not document behavior, the action dictionary cannot identify motives and a postassignment message cannot establish mediation.

## DESIGN CHECK (2026-12-23)

Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.

Gates, null/alternative/direction: Counting the system prompt or a user submission as advice could give a false positive under the null. Exchanging nonsycophantic and affirmative conditions would give a false negative under the alternative. Test tied turns, negation, perfect arm separation and a pure scenario offset.

Verdict bands per arm, exhaustive: reject identity changes, withhold failed or unsupported arms and report the other eligible estimates descriptively.
