# W10-TXT1-rehearsal · Do topics and tags together predict traits better than either alone?

**Registered prediction.** Each added feature block should improve held-out writer prediction beyond its permutation band.

**Source and sample.** Class S. Invented writers on the reviewed Spark image. 200 invented writers, with 100 comments each.

**Registered quantities.** Fit 32 topics on training writers. Compare topic shares, 19 trained tag means and both together on held-out writers. Each interval uses 2,000 whole-writer draws. Each comparison has 200 label permutations and 200 shuffled-block controls. The calibration fixed gain margins of 0.2297 for topics and 0.2554 for tags.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Openness / adding topics to tags | 0.390157 [0.294213, 0.502139] | 200 people | 20000 | Descriptive |
| Openness / adding topics to tags / permutation band centre | -0.00699632 [-0.163327, 0.149335] | 200 people | 200 | Control |
| Openness / adding topics to tags / shuffled passes | 0 | 200 people | 200 | Control |
| Openness / adding tags to topics | 0.297655 [0.219696, 0.383703] | 200 people | 20000 | Descriptive |
| Openness / adding tags to topics / permutation band centre | 0.0302198 [-0.111191, 0.17163] | 200 people | 200 | Control |
| Openness / adding tags to topics / shuffled passes | 0 | 200 people | 200 | Control |
| Neuroticism / adding topics to tags | 0.38315 [0.286995, 0.493147] | 200 people | 20000 | Descriptive |
| Neuroticism / adding topics to tags / permutation band centre | 0.0341424 [-0.12903, 0.197315] | 200 people | 200 | Control |
| Neuroticism / adding topics to tags / shuffled passes | 0 | 200 people | 200 | Control |
| Neuroticism / adding tags to topics | 0.297288 [0.219842, 0.383716] | 200 people | 20000 | Descriptive |
| Neuroticism / adding tags to topics / permutation band centre | 0.00874276 [-0.111842, 0.129327] | 200 people | 200 | Control |
| Neuroticism / adding tags to topics / shuffled passes | 0 | 200 people | 200 | Control |
| Extraversion / adding topics to tags | 0.377499 [0.283088, 0.486784] | 200 people | 20000 | Descriptive |
| Extraversion / adding topics to tags / permutation band centre | 0.0139487 [-0.131756, 0.159654] | 200 people | 200 | Control |
| Extraversion / adding topics to tags / shuffled passes | 0 | 200 people | 200 | Control |
| Extraversion / adding tags to topics | 0.306848 [0.228173, 0.393111] | 200 people | 20000 | Descriptive |
| Extraversion / adding tags to topics / permutation band centre | 0.00826491 [-0.134482, 0.151012] | 200 people | 200 | Control |
| Extraversion / adding tags to topics / shuffled passes | 0 | 200 people | 200 | Control |
| Agreeableness / adding topics to tags | 0.375524 [0.282969, 0.482583] | 200 people | 20000 | Descriptive |
| Agreeableness / adding topics to tags / permutation band centre | 0.0106202 [-0.160878, 0.182118] | 200 people | 200 | Control |
| Agreeableness / adding topics to tags / shuffled passes | 0 | 200 people | 200 | Control |
| Agreeableness / adding tags to topics | 0.306587 [0.226387, 0.394789] | 200 people | 20000 | Descriptive |
| Agreeableness / adding tags to topics / permutation band centre | 0.0336911 [-0.111181, 0.178563] | 200 people | 200 | Control |
| Agreeableness / adding tags to topics / shuffled passes | 0 | 200 people | 200 | Control |
| Conscientiousness / adding topics to tags | 0.376479 [0.282179, 0.484618] | 200 people | 20000 | Descriptive |
| Conscientiousness / adding topics to tags / permutation band centre | 0.0253297 [-0.134224, 0.184883] | 200 people | 200 | Control |
| Conscientiousness / adding topics to tags / shuffled passes | 0 | 200 people | 200 | Control |
| Conscientiousness / adding tags to topics | 0.305879 [0.22755, 0.394501] | 200 people | 20000 | Descriptive |
| Conscientiousness / adding tags to topics / permutation band centre | 0.0214318 [-0.109717, 0.152581] | 200 people | 200 | Control |
| Conscientiousness / adding tags to topics / shuffled passes | 0 | 200 people | 200 | Control |

**Verdict — planted signals recovered.** Openness / adding topics to tags met. Openness / adding tags to topics met. Neuroticism / adding topics to tags met. Neuroticism / adding tags to topics met. Extraversion / adding topics to tags met. Extraversion / adding tags to topics met. Agreeableness / adding topics to tags met. Agreeableness / adding tags to topics met. Conscientiousness / adding topics to tags met. Conscientiousness / adding tags to topics met.

**Limit.** The two independent signals were deliberately planted.

**Withholding and release condition.** All ten registered trait comparisons were released.

[Released table](W10-TXT1-rehearsal.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/TXT1-rehearsal.json) · [Retained reporting terms and source credits](../../design/stage-15/R48_SOURCE_TERMS.md)
