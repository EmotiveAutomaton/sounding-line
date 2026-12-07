# W10-TXT1-research-tags1 · Do topics and tags together predict traits better than either alone?

**Registered prediction.** Each added feature block should improve held-out writer prediction beyond its permutation band.

**Source and sample.** Class S. PANDORA, Gjurković et al. (2021), under the retained aggregate-reporting terms. 868 previously released TOP1 writers, with 100 comments each.

**Registered quantities.** Fit 32 topics on training writers. Compare topic shares, 19 trained tag means and both together on held-out writers. Gains are differences in held-out Spearman rank correlation. Each interval uses 2,000 whole-writer draws. The band uses 200 permutations of trait labels. A separate 200 shuffles test the added block. The calibration fixed gain margins of 0.2297 for topics and 0.2554 for tags.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Openness / adding topics to tags | -0.0100427 [-0.0670009, 0.044043] | 868 people | 86800 | Descriptive |
| Openness / adding topics to tags / permutation band centre | 0.00483336 [-0.0634518, 0.0731185] | 868 people | 200 | Control |
| Openness / adding topics to tags / shuffled passes | 0 | 868 people | 200 | Control |
| Openness / adding tags to topics | 0.00739624 [-0.0316511, 0.0482198] | 868 people | 86800 | Descriptive |
| Openness / adding tags to topics / permutation band centre | 0.00576427 [-0.0569311, 0.0684596] | 868 people | 200 | Control |
| Openness / adding tags to topics / shuffled passes | 0 | 868 people | 200 | Control |
| Neuroticism / adding topics to tags | 0.00671979 [-0.0467388, 0.0604127] | 868 people | 86800 | Descriptive |
| Neuroticism / adding topics to tags / permutation band centre | 0.0144548 [-0.0655627, 0.0944724] | 868 people | 200 | Control |
| Neuroticism / adding topics to tags / shuffled passes | 0 | 868 people | 200 | Control |
| Neuroticism / adding tags to topics | 0.00525497 [-0.0396947, 0.047719] | 868 people | 86800 | Descriptive |
| Neuroticism / adding tags to topics / permutation band centre | 0.00357651 [-0.0615261, 0.0686791] | 868 people | 200 | Control |
| Neuroticism / adding tags to topics / shuffled passes | 0 | 868 people | 200 | Control |
| Extraversion / adding topics to tags | 0.011024 [-0.0382763, 0.0584506] | 868 people | 86800 | Descriptive |
| Extraversion / adding topics to tags / permutation band centre | 0.0152031 [-0.0580572, 0.0884634] | 868 people | 200 | Control |
| Extraversion / adding topics to tags / shuffled passes | 0 | 868 people | 200 | Control |
| Extraversion / adding tags to topics | 0.0199905 [-0.0288212, 0.0674399] | 868 people | 86800 | Descriptive |
| Extraversion / adding tags to topics / permutation band centre | 0.0139626 [-0.0536781, 0.0816034] | 868 people | 200 | Control |
| Extraversion / adding tags to topics / shuffled passes | 0 | 868 people | 200 | Control |
| Agreeableness / adding topics to tags | 0.00339624 [-0.0485791, 0.0515339] | 868 people | 86800 | Descriptive |
| Agreeableness / adding topics to tags / permutation band centre | 0.0196429 [-0.0568228, 0.0961087] | 868 people | 200 | Control |
| Agreeableness / adding topics to tags / shuffled passes | 0 | 868 people | 200 | Control |
| Agreeableness / adding tags to topics | 0.0445599 [-0.00429641, 0.0954147] | 868 people | 86800 | Descriptive |
| Agreeableness / adding tags to topics / permutation band centre | 0.00297271 [-0.0556315, 0.0615769] | 868 people | 200 | Control |
| Agreeableness / adding tags to topics / shuffled passes | 0 | 868 people | 200 | Control |
| Conscientiousness / adding topics to tags | 0.0445283 [-0.00937741, 0.0954226] | 868 people | 86800 | Descriptive |
| Conscientiousness / adding topics to tags / permutation band centre | 0.0100629 [-0.0605642, 0.08069] | 868 people | 200 | Control |
| Conscientiousness / adding topics to tags / shuffled passes | 0 | 868 people | 200 | Control |
| Conscientiousness / adding tags to topics | 0.0213724 [-0.0257807, 0.0686251] | 868 people | 86800 | Descriptive |
| Conscientiousness / adding tags to topics / permutation band centre | 0.00552699 [-0.0487284, 0.0597824] | 868 people | 200 | Control |
| Conscientiousness / adding tags to topics / shuffled passes | 0 | 868 people | 200 | Control |

**Verdict — missed.** Openness / adding topics to tags missed. Openness / adding tags to topics missed. Neuroticism / adding topics to tags missed. Neuroticism / adding tags to topics missed. Extraversion / adding topics to tags missed. Extraversion / adding tags to topics missed. Agreeableness / adding topics to tags missed. Agreeableness / adding tags to topics missed. Conscientiousness / adding topics to tags missed. Conscientiousness / adding tags to topics missed.

**Limit.** Traits have mixed source units in the release. Topic and tag scores come from the same writing on one site.

**Withholding and release condition.** All ten registered trait comparisons were released.

[Released table](W10-TXT1-research-tags1.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/TXT1-research-tags1.json) · [Retained reporting terms and source credits](../../design/stage-15/R48_SOURCE_TERMS.md)
