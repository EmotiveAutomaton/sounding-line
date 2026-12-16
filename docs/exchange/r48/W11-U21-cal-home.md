# W11-U21-cal-home · What difference in reactions to criticism could the home comparison detect?

**Registered prediction.** Check support and reproducibility before any dependent comparison.

**Source and sample.** Class P. OpenESM Wave 1, interaction diaries 0057 and 0056 as identified by the unit. Counts refer to the listed projection. Repeated observations and people are counted separately.

**Registered quantities.** Used the observed interaction counts, role shares and unmoderated slopes in twenty constructed diaries per cell. Fit B supplies the margin and smallest difference recovered in at least sixteen diaries.

<details><summary>Worlds and measured margin</summary>

~~~text
# pf_items.py (round 44): PF_P=1453 PF_NMAX=139.0 PF_KAPPA_ANGRY=0.9265985595244349 PF_KAPPA_ASHAMED=0.49755249268972107 PF_KAPPA_SAD=0.4829960874677216 PF_REP=20
cell	theta	phi_angry	phi_soft	clev	spread_role	law	N_REP	people_med	pairs_med	share_med	share_below	share_above	ratioA_true	ratioA_med	ratioA_p05	ratioA_p95	ratioA_below	ratioA_above	ratioA_weak	ratioB_med	ratioB_p05	ratioB_p95	ratioB_below	ratioB_above	ratioB_weak
NOTHING	0.000000	0.000000	0.000000	0.000000	0.000000	logistic	20	820.500000	583869.500000	-0.028527	0.0000	0.0000	0.000000	-0.025807	-0.247229	0.112093	0.0000	0.0000	0.0000	-0.001512	-0.238925	0.125760	0.0000	0.0000	0.0000
LEVEL_ROLE	-0.500000	0.000000	0.000000	0.000000	0.000000	logistic	20	785.000000	518088.500000	0.007089	0.0000	0.0500	0.000000	-0.005399	-0.173683	0.140238	0.0000	0.0000	0.0000	0.002508	-0.166574	0.153541	0.0000	0.0000	0.0000
LEVEL_ROLE_NORMAL	-0.500000	0.000000	0.000000	0.000000	0.000000	normal	20	782.500000	517808.000000	0.001019	0.0000	0.0500	0.000000	0.012195	-0.198393	0.222423	0.0500	0.0000	0.0000	0.035048	-0.215347	0.223170	0.0500	0.0500	0.0000
CRIT_ROLE	0.000000	0.000000	0.000000	0.500000	0.000000	logistic	20	826.500000	632922.500000	0.025430	0.0000	0.0500	0.000000	0.020223	-0.199554	0.159000	0.0000	0.0000	0.0000	0.055241	-0.111086	0.148840	0.0000	0.0000	0.0000
UNIFORM_0.4	0.000000	-0.400000	-0.400000	0.000000	0.000000	logistic	20	812.000000	531246.000000	-0.143873	0.5000	0.0000	0.000000	0.028400	-0.065847	0.135998	0.0000	0.1000	0.0000	0.039274	-0.046060	0.126776	0.0000	0.0500	0.0000
SPREAD_ROLE_0.3	0.000000	0.000000	0.000000	0.000000	0.300000	logistic	20	849.500000	650349.500000	-0.101645	0.2500	0.0000	0.000000	-0.006059	-0.093710	0.107689	0.0000	0.0000	0.0000	-0.001119	-0.054908	0.091236	0.0000	0.0000	0.0000
SPREAD_ROLE_M0.3	0.000000	0.000000	0.000000	0.000000	-0.300000	logistic	20	780.500000	503865.500000	0.075130	0.0000	0.1000	0.000000	-0.079727	-0.443117	0.113542	0.0000	0.0000	0.0000	-0.037263	-0.394138	0.142444	0.0000	0.0000	0.0000
HIS_0.2	0.000000	-0.200000	0.200000	0.000000	0.000000	logistic	20	817.000000	575914.500000	-0.270335	1.0000	0.0000	-0.400000	-0.355932	-0.610899	-0.225066	0.8500	0.0000	0.0000	-0.363613	-0.539758	-0.239899	0.9500	0.0000	0.0000
HIS_0.4	0.000000	-0.400000	0.400000	0.000000	0.000000	logistic	20	813.000000	583857.000000	-0.589423	1.0000	0.0000	-0.800000	-0.813889	-1.115782	-0.600364	1.0000	0.0000	0.0000	-0.839154	-1.080115	-0.596104	1.0000	0.0000	0.0000
HIS_0.6	0.000000	-0.600000	0.600000	0.000000	0.000000	logistic	20	818.500000	586048.500000	-0.849422	1.0000	0.0000	-1.200000	-1.190578	-1.429609	-1.039754	1.0000	0.0000	0.0000	-1.197259	-1.386294	-1.044801	1.0000	0.0000	0.0000
ANGER_ONLY_0.4	0.000000	-0.400000	0.000000	0.000000	0.000000	logistic	20	809.500000	551390.000000	-0.386950	1.0000	0.0000	-0.400000	-0.427430	-0.547074	-0.267231	1.0000	0.0000	0.0000	-0.395473	-0.573085	-0.257613	1.0000	0.0000	0.0000
HIS_0.4_LEVEL	-0.500000	-0.400000	0.400000	0.500000	0.000000	logistic	20	803.500000	542889.000000	-0.600129	1.0000	0.0000	-0.800000	-0.861062	-1.092588	-0.592720	1.0000	0.0000	0.0000	-0.855119	-0.987109	-0.606352	1.0000	0.0000	0.0000
# A	m_ratio	0.443117	set by cell	SPREAD_ROLE_M0.3
# A	largest share read below where the claim is absent, ratio contrast	0.0500	in cell	LEVEL_ROLE_NORMAL
# A	smallest planted size met at the margin in at least four worlds of five	HIS_0.4	as a difference of shares	0.800000
# A	largest share weak	0.0000	in cell	NOTHING
# B	m_ratio	0.394138	set by cell	SPREAD_ROLE_M0.3
# B	largest share read below where the claim is absent, ratio contrast	0.0500	in cell	LEVEL_ROLE_NORMAL
# B	smallest planted size met at the margin in at least four worlds of five	HIS_0.4	as a difference of shares	0.800000
# B	largest share weak	0.0000	in cell	NOTHING
# plain	largest share read below where the claim is absent, plain contrast	0.5000	in cell	UNIFORM_0.4
~~~

</details>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| margin | 0.394138 | 1453 people | — | Descriptive |
| minutes | 5.82468 | 1453 people | — | Descriptive |
| people | 1453 | 1453 people | — | Descriptive |
| reports | 10632 | 1453 people | — | Descriptive |
| smallest | 0.8 | 1453 people | — | Descriptive |

**Verdict — calibrated.** The source-shaped table provides a recoverable size and margin.

**Limit.** Roles stand in for rank. People choose whom to meet and the setting can change the criticism.

**Withholding and release condition.** Only aggregate evidence is released. Individual records and scores stay local.

[Released table](W11-U21-cal-home.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/U21-cal-home.json)
