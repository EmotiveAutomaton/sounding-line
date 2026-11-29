# Does a more voiced laugh draw fewer joiners when voicing is measured over the same initial half second?

The results thread predicted that the earlier negative association would disappear or turn positive with equal windows. The rival required a negative half-second estimate with its interval below zero in both corpora.

ICSI Meeting Corpus (Janin et al., 2003) and AMI Meeting Corpus (Carletta et al., 2005), including OpenSLR SLR16 under its modified CC BY-NC-SA terms. Each corpus has a separate fit. The half-second analysis included 2,808 laughs from 51 people in 75 ICSI meetings and 2,544 laughs from 179 people in 171 AMI meetings.

On the held-out roster, a laugh had to last through the measurement window with no other speaker starting to laugh. Voicing is the fraction of acoustically active frames that are voiced. Joining means another speaker started laughing in the next 1.5 seconds. Coefficients are differences in joining probability per unit of voiced fraction. Model 1 compares laughs by the same person and holds laugh length fixed. Model 2 also adjusts for relative level and recent laughter. Model 3 also adjusts for the meeting. Each interval uses 2,000 whole-meeting draws. Each model has 200 within-laugher shuffles of joining, with the middle 95% of shuffled estimates in the table. The 0.3-second window is the registered second reading.

With the half-second window, the within-laugher coefficient was +0.085 (95% interval +0.020 to +0.152) in ICSI and -0.037 (95% interval -0.127 to +0.047) in AMI. All three ICSI intervals were positive. All three AMI intervals included zero. The earlier negative association did not reproduce across both corpora.

With the 0.3-second window, all three ICSI intervals and the first AMI interval included zero. The two AMI models adjusting for relative level and recent laughter had negative intervals. The AMI reading depends on the window and adjustment.

A funnier moment can increase both voicing and joining. Only laughs still alone at the end of the window enter the analysis. Laughter that overlaps speech is excluded from ICSI and may be a kind of its own.

Original and independent replay aggregates matched for each corpus. All 2,400 shuffle estimates were checked. Across 4 charged attempts LGH8 used 17,016.7656 CPU-seconds.

[Released estimates and shuffle bands](../../../docs/exchange/r48/LGH8.csv) · [All shuffle estimates](LGH8_SHUFFLES.csv) · [Analysis code](../../../runners/drive/cards/week8_lgh8.py) · [ICSI replay](LGH8_ICSI_EQUAL_WINDOWS_COMPONENT.md) · [AMI replay](LGH8_AMI_EQUAL_WINDOWS_COMPONENT.md).
