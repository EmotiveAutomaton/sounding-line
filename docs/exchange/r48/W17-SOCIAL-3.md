# W17-SOCIAL-3 · Do other authors join sooner when a comment echoes earlier discussion?

**Registered prediction.** If a comment makes earlier discussion easier to follow, more authors may join sooner. Surprising words or explicit connections might account for that pattern.

**Source and sample.** Class P. [Winning Arguments](https://www.convokit.cornell.edu/documentation/winning.html), the ChangeMyView archive in ConvoKit. Local research use under the archived terms. Only aggregate statistics are reproduced. 32,255 distinct contributing accounts across 2,803 threads and 172,375 eligible four-comment windows. Accounts stand in for people. Each window includes at least one other author.

**Registered quantities.** Each row gives the adjusted change in outcome standard deviations for a one standard deviation increase in one cue within this archive. Context overlap measures how much the current words help predict the preceding words. Word surprise measures how unexpected the current words are. Enter both with explicit links, controlling for thread, recent activity, emphatic language, size, clock time, last gap and position. Response speed is minus the log of one plus seconds to the next other author. Higher values mean faster replies. Count distinct other authors who ask a question or propose a hypothesis, who are new to the discussion, or who contribute at all. Brackets cover the middle 95% of 2,000 whole-thread resamples with nuisance adjustments fixed.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Context overlap and faster response | 0.00535973 [-0.00178097, 0.0126161] | 32255 people | 172375 | Descriptive |
| Word surprise and faster response | -0.00122031 [-0.00582646, 0.00323953] | 32255 people | 172375 | Descriptive |
| Explicit link and faster response | -0.00153988 [-0.00578503, 0.0027017] | 32255 people | 172375 | Descriptive |
| Context overlap and questioning authors | 0.00268828 [-0.00660994, 0.0111207] | 32255 people | 172375 | Descriptive |
| Word surprise and questioning authors | 0.018615 [0.0129249, 0.0240111] | 32255 people | 172375 | Descriptive |
| Explicit link and questioning authors | 0.00183258 [-0.00296788, 0.00709799] | 32255 people | 172375 | Descriptive |
| Context overlap and new authors | -0.00972099 [-0.0190456, -0.00075876] | 32255 people | 172375 | Descriptive |
| Word surprise and new authors | 0.0237158 [0.0186682, 0.0286244] | 32255 people | 172375 | Descriptive |
| Explicit link and new authors | 0.0025036 [-0.00230932, 0.00752154] | 32255 people | 172375 | Descriptive |
| Context overlap and other authors | -0.0085762 [-0.0182419, 0.0008385] | 32255 people | 172375 | Descriptive |
| Word surprise and other authors | 0.0373974 [0.0318563, 0.0425232] | 32255 people | 172375 | Descriptive |
| Explicit link and other authors | 0.00288558 [-0.00194603, 0.00791128] | 32255 people | 172375 | Descriptive |

**Verdict — Descriptive.** Of 12 eligible intervals, 3 lie above zero, 1 lie below and 8 include zero. Each compares one cue and one response within a single forum.

**Limit.** The design conditions on participation. It cannot estimate the probability of a reply, identify who read a comment or establish a causal effect. These are overlapping opportunities and descriptive intervals.

**Withholding and release condition.** The five other sites require safe historical intersections and complements of at least eleven contributors per nonempty group. Meetings need distinct speaker support, phone transcripts lack clocks and private calls need a separate disclosure decision. Omit unidentified terms or collapsed intervals.

[Released table](W17-SOCIAL-3.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK17/SOCIAL-3.json)
