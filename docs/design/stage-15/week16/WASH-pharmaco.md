# W16-WASH-pharmaco · Paired behavior under recorded drug and placebo conditions

Analyze the three documented within-person sources separately. Never infer treatment from visit order. Require one complete assignment permutation per included person. For the OpenNeuro sources, map numbered assignment columns to identically numbered sessions. Check source-row uniqueness within file and visit. Ignore ambiguous events. Use only people with classified outcomes for every required condition of that measure. Compute the active minus placebo difference within each person first. All quantities are percentage points.

- In [Cavanagh et al., ds003987](https://openneuro.org/datasets/ds003987/versions/1.0.0) (CC0), compare each labeled dose separately. Score the fraction correct among explicit correct and incorrect PST feedback events, hits among Go hits, wrong buttons and misses, and correct rejections among NoGo correct rejections and false alarms.
- In [Cavanagh and Frank, ds004532](https://openneuro.org/datasets/ds004532/versions/1.2.0) (CC0), compare Cab to Placebo for the correct fraction of labeled left and right responses in training and test separately, and for positive feedback among +1 and 0 events. Exclude uncoded sessions. Do not pool across studies.
- In [Chakroun et al., OSF vzs63](https://osf.io/vzs63/) (CC BY 4.0), use Figure 5 percentages for directed, random and exploitative choices. Verify the three categories sum to 100, then average equally across the six blocks within each person and condition. Derive paired differences for both active treatments. Withhold Figure 2 because its labeled percentage exceeds 100 during range qualification. Do not clip it or invent an alternative unit.

Observations count classified events or contributing block-by-treatment rows, including all conditions required to admit a person. The other three promoted sources do not jointly document trial measures and treatment or timing usable here. Hold the hormone participant table, oddball timing without pupil data and oxytocin without a verified assignment key.

Follow the [common checks](R46.md). These within-person summaries depend on classified events and recorded assignments. They cannot establish a neurotransmitter mechanism, a time course or a treatment recommendation.

## DESIGN CHECK (2026-12-23)

Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.

Gates, null/alternative/direction: An unmatched visit under the null can create a contrast, and swapping session order could reverse a true contrast. Check a deliberately reversed visit, an incomplete person, the sign of a planted difference and a null contrast.

Verdict bands per arm, exhaustive: reject identity changes, withhold failed or unsupported arms and report the other eligible estimates descriptively.
