# W11-U31-cal-body · What separate contribution is detectable for body?

**Registered prediction.** Check support and reproducibility before any dependent comparison.

**Source and sample.** Class P. BLS American Time Use Survey Activity, Who and Well-Being, 2010, 2012, 2013 and 2021. Counts refer to the listed projection. Repeated observations and people are counted separately.

**Registered quantities.** The equal-happiness simulation used three episodes per person, the complete-case count and the smaller share for paired kinds. The table gives the null margin and smallest recoverable contribution with a better episode.

<details><summary>Worlds and measured margin</summary>

~~~text
# pf_equal.py (round 44): P=40871 E=3 share=0.182038 N_REP=20 B=300 n_shuffle=50 PF_RMIN=0.1 PF_SMIN=0.2 bootstrap-seed=[rep,7]; the rule is ops/op_equal.py
cell	dG	feed	rel	lam2	N_REP	people_med	happier	plain_med	held_med	L_sad_med	L_stressed_med	L_pain_med	L_tired_med	n_inst_med	Lmin_med	Lmin_p05	Lmin_p95	cleared	void	old_above	lo_med	Lmax_med	missed
NOTHING	0.000000	0.000000	0.600000	0.000000	20	40871.000000	0.0000	-0.005580	-0.002891	-0.001424	-0.001485	-0.001477	-0.001544	4.000000	-0.003485	-0.022479	0.017679	0.0000	0.0000	0.0000	-0.027765	-0.001345	1.0000
ONE_GOOD_0.3_r0.4	0.300000	0.000000	0.400000	0.000000	20	40871.000000	1.0000	0.226927	0.147599	-0.001122	-0.002290	-0.009946	0.000189	2.000000	-0.006471	-0.030432	0.024170	0.0500	0.0000	1.0000	-0.040072	0.005456	0.9500
ONE_GOOD_0.3_r0.6	0.300000	0.000000	0.600000	0.000000	20	40871.000000	1.0000	0.236913	0.111412	0.005574	0.008578	0.006049	0.006599	4.000000	-0.004527	-0.032431	0.012167	0.0000	0.0000	1.0000	-0.043853	0.013486	1.0000
ONE_GOOD_0.3_r0.8	0.300000	0.000000	0.800000	0.000000	20	40871.000000	1.0000	0.234813	0.069244	0.005494	0.002634	0.004213	0.010977	4.000000	-0.000562	-0.020450	0.020029	0.0000	0.0000	1.0000	-0.038209	0.017969	1.0000
ONE_GOOD_0.6_r0.4	0.600000	0.000000	0.400000	0.000000	20	40871.000000	1.0000	0.443985	0.286320	0.006888	0.009761	0.004114	0.018206	2.000000	-0.001657	-0.019948	0.032501	0.0000	0.0000	1.0000	-0.043801	0.018934	1.0000
ONE_GOOD_0.6_r0.6	0.600000	0.000000	0.600000	0.000000	20	40871.000000	1.0000	0.453057	0.221348	0.025229	0.025715	0.017955	0.013709	4.000000	0.003306	-0.017348	0.027514	0.0000	0.0000	1.0000	-0.052788	0.042043	1.0000
ONE_GOOD_0.6_r0.8	0.600000	0.000000	0.800000	0.000000	20	40871.000000	1.0000	0.449105	0.133033	0.017913	0.016508	-0.004411	0.014271	4.000000	-0.014757	-0.043562	0.026426	0.0000	0.0000	1.0000	-0.071509	0.040710	1.0000
MOOD_0.6	0.600000	0.000000	0.600000	0.500000	20	40871.000000	1.0000	0.449041	0.280602	0.219539	0.011381	0.001612	-0.003250	2.000000	0.011381	-0.012274	0.044797	0.1500	0.0000	1.0000	-0.027141	0.219539	0.0000
NEG_0.6	0.600000	0.000000	0.600000	0.000000	20	40871.000000	1.0000	0.447507	0.213361	0.006806	0.014314	0.000173	0.005599	4.000000	-0.004388	-0.040660	0.028553	0.0000	0.0000	1.0000	-0.064400	0.018858	1.0000
AFFECT_0.6	0.600000	0.000000	0.600000	0.000000	20	40871.000000	1.0000	0.454063	0.285659	0.223240	0.218146	0.196594	0.192999	4.000000	0.189539	0.161503	0.202227	1.0000	0.0000	1.0000	0.146995	0.223846	0.0000
FEED_0.05	0.000000	0.050000	0.600000	0.000000	20	40871.000000	0.0500	0.071258	0.070035	0.070753	0.070610	0.070594	0.071089	4.000000	0.068072	0.055273	0.083980	1.0000	0.0000	1.0000	0.039726	0.071089	0.0000
FEED_0.1	0.000000	0.100000	0.600000	0.000000	20	40871.000000	0.0500	0.131883	0.133604	0.135850	0.135920	0.135797	0.135847	4.000000	0.132586	0.109016	0.154963	1.0000	0.0000	1.0000	0.106285	0.135984	0.0000
FEED_0.2	0.000000	0.200000	0.600000	0.000000	20	40871.000000	0.0000	0.257168	0.255138	0.256369	0.256199	0.256433	0.256119	4.000000	0.253307	0.236653	0.273695	1.0000	0.0000	1.0000	0.227406	0.256651	0.0000
FEED_0.3	0.000000	0.300000	0.600000	0.000000	20	40871.000000	0.1000	0.384075	0.379484	0.375724	0.375592	0.376008	0.375920	4.000000	0.375016	0.365535	0.391259	1.0000	0.0000	1.0000	0.347773	0.376478	0.0000
BOTH_0.05	0.600000	0.050000	0.600000	0.000000	20	40871.000000	1.0000	0.500420	0.269637	0.078351	0.076808	0.067766	0.073803	4.000000	0.050959	0.020432	0.079195	0.4500	0.0000	1.0000	-0.005981	0.090162	0.5500
BOTH_0.1	0.600000	0.100000	0.600000	0.000000	20	40871.000000	1.0000	0.563912	0.331325	0.139171	0.131350	0.143853	0.127733	4.000000	0.118171	0.079882	0.136949	1.0000	0.0000	1.0000	0.068726	0.148818	0.0000
BOTH_0.2	0.600000	0.200000	0.600000	0.000000	20	40871.000000	1.0000	0.675724	0.447533	0.256584	0.254015	0.241133	0.250695	4.000000	0.231714	0.192652	0.266568	1.0000	0.0000	1.0000	0.170168	0.268782	0.0000
BOTH_0.3	0.600000	0.300000	0.600000	0.000000	20	40871.000000	1.0000	0.781771	0.548000	0.348132	0.350629	0.345705	0.360232	4.000000	0.332610	0.308953	0.355214	1.0000	0.0000	1.0000	0.277116	0.363411	0.0000
BOTH_0.2_r0.4	0.600000	0.200000	0.400000	0.000000	20	40871.000000	1.0000	0.667663	0.516061	0.235204	0.238600	0.241543	0.237426	2.000000	0.231475	0.200371	0.245335	1.0000	0.0000	1.0000	0.193934	0.244995	0.0000
WORSE_0.2	-0.600000	0.200000	0.600000	0.000000	20	40871.000000	0.0000	-0.212063	0.052563	0.280075	0.282084	0.282266	0.267261	4.000000	0.052563	0.030027	0.069070	0.9500	0.0000	0.9500	0.027453	0.293203	0.0000
# m_L	0.044797	set by cell	MOOD_0.6
# largest share cleared where there is one goodness and no feed	0.1500	in cell	MOOD_0.6
# share cleared where the affect ratings share something meaning does not	1.0000	with median L_min	0.189539
# largest share the older rule reads above where there is one goodness and no feed	1.0000	in cell	ONE_GOOD_0.3_r0.4
# smallest feed cleared at the margin in at least four worlds of five, with a better episode	BOTH_0.1	in scale points	0.100000
# smallest feed cleared at the margin in at least four worlds of five, with no better episode	FEED_0.05	in scale points	0.050000
# share cleared at the margin with a less reliable happy rating	1.0000
# share cleared at the margin where the kind is worse and has a feed	0.7000
# largest share read as missed at the size 0.2 where a feed of that size or more is planted	0.0000	in cell	FEED_0.2
# smallest share read as missed at that size where there is one goodness and no feed	0.0000	in cell	MOOD_0.6
~~~

</details>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| episodes | 120887 | 40871 people | — | Descriptive |
| margin | 0.044797 | 40871 people | — | Descriptive |
| minutes | 18.05 | 40871 people | — | Descriptive |
| people | 40871 | 40871 people | — | Descriptive |
| share | 0.182038 | 40871 people | — | Descriptive |
| smallest | 0.1 | 40871 people | — | Descriptive |

**Verdict — calibrated.** The source-shaped table provides a recoverable size and margin.

**Limit.** A momentary mood shared by the feeling answers but absent from meaning can imitate a separate contribution. A mood of the moment could colour every feeling answer while leaving the judgement of meaning unchanged. No rule on these six ratings can exclude it.

**Withholding and release condition.** Only aggregate evidence is released. Individual records and scores stay local.

[Released table](W11-U31-cal-body.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/U31-cal-body.json)
