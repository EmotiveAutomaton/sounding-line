# W11-U31-cal-belonging · What separate contribution is detectable for belonging?

**Registered prediction.** Check support and reproducibility before any dependent comparison.

**Source and sample.** Class P. BLS American Time Use Survey Activity, Who and Well-Being, 2010, 2012, 2013 and 2021. Counts refer to the listed projection. Repeated observations and people are counted separately.

**Registered quantities.** The equal-happiness simulation used three episodes per person, the complete-case count and the smaller share for paired kinds. The table gives the null margin and smallest recoverable contribution with a better episode.

<details><summary>Worlds and measured margin</summary>

~~~text
# pf_equal.py (round 44): P=40846 E=3 share=0.333104 N_REP=20 B=300 n_shuffle=50 PF_RMIN=0.1 PF_SMIN=0.2 bootstrap-seed=[rep,7]; the rule is ops/op_equal.py
cell	dG	feed	rel	lam2	N_REP	people_med	happier	plain_med	held_med	L_sad_med	L_stressed_med	L_pain_med	L_tired_med	n_inst_med	Lmin_med	Lmin_p05	Lmin_p95	cleared	void	old_above	lo_med	Lmax_med	missed
NOTHING	0.000000	0.000000	0.600000	0.000000	20	40846.000000	0.0500	0.006924	0.007320	0.008268	0.008243	0.008216	0.008233	4.000000	0.007320	-0.012516	0.019009	0.0500	0.0000	0.0500	-0.017175	0.008268	0.9500
ONE_GOOD_0.3_r0.4	0.300000	0.000000	0.400000	0.000000	20	40846.000000	1.0000	0.235259	0.152873	0.005957	0.002464	0.004443	0.003020	2.000000	0.002464	-0.025361	0.026150	0.0000	0.0000	1.0000	-0.025853	0.006273	1.0000
ONE_GOOD_0.3_r0.6	0.300000	0.000000	0.600000	0.000000	20	40846.000000	1.0000	0.231493	0.109108	0.004908	0.002886	0.006195	-0.006443	4.000000	-0.007705	-0.016919	0.012767	0.0000	0.0000	1.0000	-0.039497	0.012805	1.0000
ONE_GOOD_0.3_r0.8	0.300000	0.000000	0.800000	0.000000	20	40846.000000	1.0000	0.233075	0.070212	0.005670	0.005843	0.005468	0.002690	4.000000	-0.005885	-0.037952	0.011956	0.0000	0.0000	1.0000	-0.040351	0.014282	1.0000
ONE_GOOD_0.6_r0.4	0.600000	0.000000	0.400000	0.000000	20	40846.000000	1.0000	0.447179	0.293117	0.009151	0.005751	0.000245	0.011219	2.000000	0.001936	-0.022143	0.025441	0.0500	0.0000	1.0000	-0.038460	0.017436	0.9500
ONE_GOOD_0.6_r0.6	0.600000	0.000000	0.600000	0.000000	20	40846.000000	1.0000	0.444591	0.211287	0.016667	0.010794	-0.003022	0.016820	4.000000	-0.000789	-0.035727	0.021284	0.0000	0.0000	1.0000	-0.054584	0.027241	1.0000
ONE_GOOD_0.6_r0.8	0.600000	0.000000	0.800000	0.000000	20	40846.000000	1.0000	0.450576	0.139519	0.019619	0.015356	0.007693	0.010504	4.000000	-0.009644	-0.038454	0.016018	0.0000	0.0000	1.0000	-0.065230	0.032664	1.0000
MOOD_0.6	0.600000	0.000000	0.600000	0.500000	20	40846.000000	1.0000	0.451874	0.281439	0.225242	0.014069	0.001890	0.018710	2.000000	0.014069	-0.020453	0.038013	0.1000	0.0000	1.0000	-0.024903	0.225242	0.0000
NEG_0.6	0.600000	0.000000	0.600000	0.000000	20	40846.000000	1.0000	0.446625	0.212339	0.003963	0.003765	-0.001206	-0.002365	4.000000	-0.010332	-0.042316	0.023917	0.0000	0.0000	1.0000	-0.059210	0.018206	1.0000
AFFECT_0.6	0.600000	0.000000	0.600000	0.000000	20	40846.000000	1.0000	0.450911	0.282518	0.221053	0.219069	0.194487	0.186565	4.000000	0.181114	0.157709	0.208803	1.0000	0.0000	1.0000	0.145317	0.223191	0.0000
FEED_0.05	0.000000	0.050000	0.600000	0.000000	20	40846.000000	0.0500	0.062992	0.063270	0.063426	0.063371	0.063367	0.063378	4.000000	0.063214	0.042791	0.083664	1.0000	0.0000	1.0000	0.041028	0.063426	0.0000
FEED_0.1	0.000000	0.100000	0.600000	0.000000	20	40846.000000	0.0500	0.128924	0.130105	0.129184	0.129185	0.129349	0.129189	4.000000	0.129115	0.111617	0.150782	1.0000	0.0000	1.0000	0.107245	0.129349	0.0000
FEED_0.2	0.000000	0.200000	0.600000	0.000000	20	40846.000000	0.0000	0.257580	0.254396	0.252655	0.252453	0.252467	0.252979	4.000000	0.252008	0.239492	0.265922	1.0000	0.0000	1.0000	0.232190	0.253034	0.0000
FEED_0.3	0.000000	0.300000	0.600000	0.000000	20	40846.000000	0.0000	0.374401	0.375417	0.375975	0.375999	0.375929	0.376030	4.000000	0.375382	0.355601	0.387642	1.0000	0.0000	1.0000	0.353026	0.376032	0.0000
BOTH_0.05	0.600000	0.050000	0.600000	0.000000	20	40846.000000	1.0000	0.507160	0.272880	0.081460	0.084980	0.080502	0.078629	4.000000	0.066491	0.044288	0.091441	0.7500	0.0000	1.0000	0.012100	0.096137	0.2500
BOTH_0.1	0.600000	0.100000	0.600000	0.000000	20	40846.000000	1.0000	0.562547	0.330894	0.133788	0.130799	0.129493	0.140482	4.000000	0.117554	0.078834	0.146260	1.0000	0.0000	1.0000	0.064163	0.153729	0.0000
BOTH_0.2	0.600000	0.200000	0.600000	0.000000	20	40846.000000	1.0000	0.680173	0.450528	0.253716	0.244744	0.249382	0.250259	4.000000	0.235010	0.198971	0.256977	1.0000	0.0000	1.0000	0.186871	0.266872	0.0000
BOTH_0.3	0.600000	0.300000	0.600000	0.000000	20	40846.000000	1.0000	0.777312	0.545405	0.355266	0.353351	0.350067	0.339463	4.000000	0.334510	0.310803	0.365336	1.0000	0.0000	1.0000	0.282496	0.375902	0.0000
BOTH_0.2_r0.4	0.600000	0.200000	0.400000	0.000000	20	40846.000000	1.0000	0.678610	0.524426	0.247888	0.246606	0.249777	0.257505	2.000000	0.243406	0.225332	0.270985	1.0000	0.0000	1.0000	0.206668	0.254946	0.0000
WORSE_0.2	-0.600000	0.200000	0.600000	0.000000	20	40846.000000	0.0000	-0.219271	0.046482	0.264283	0.264512	0.269814	0.254273	4.000000	0.046482	0.032286	0.064297	1.0000	0.0000	1.0000	0.023832	0.297985	0.0000
# m_L	0.038013	set by cell	MOOD_0.6
# largest share cleared where there is one goodness and no feed	0.1000	in cell	MOOD_0.6
# share cleared where the affect ratings share something meaning does not	1.0000	with median L_min	0.181114
# largest share the older rule reads above where there is one goodness and no feed	1.0000	in cell	ONE_GOOD_0.3_r0.4
# smallest feed cleared at the margin in at least four worlds of five, with a better episode	BOTH_0.1	in scale points	0.100000
# smallest feed cleared at the margin in at least four worlds of five, with no better episode	FEED_0.05	in scale points	0.050000
# share cleared at the margin with a less reliable happy rating	1.0000
# share cleared at the margin where the kind is worse and has a feed	0.8000
# largest share read as missed at the size 0.2 where a feed of that size or more is planted	0.0000	in cell	FEED_0.2
# smallest share read as missed at that size where there is one goodness and no feed	0.0000	in cell	MOOD_0.6
~~~

</details>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| episodes | 120626 | 40846 people | — | Descriptive |
| margin | 0.038013 | 40846 people | — | Descriptive |
| minutes | 17.9393 | 40846 people | — | Descriptive |
| people | 40846 | 40846 people | — | Descriptive |
| share | 0.333104 | 40846 people | — | Descriptive |
| smallest | 0.1 | 40846 people | — | Descriptive |

**Verdict — calibrated.** The source-shaped table provides a recoverable size and margin.

**Limit.** A momentary mood shared by the feeling answers but absent from meaning can imitate a separate contribution. A mood of the moment could colour every feeling answer while leaving the judgement of meaning unchanged. No rule on these six ratings can exclude it.

**Withholding and release condition.** Only aggregate evidence is released. Individual records and scores stay local.

[Released table](W11-U31-cal-belonging.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/U31-cal-belonging.json)
