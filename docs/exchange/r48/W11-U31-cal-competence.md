# W11-U31-cal-competence · What separate contribution is detectable for competence?

**Registered prediction.** Check support and reproducibility before any dependent comparison.

**Source and sample.** Class P. BLS American Time Use Survey Activity, Who and Well-Being, 2010, 2012, 2013 and 2021. Counts refer to the listed projection. Repeated observations and people are counted separately.

**Registered quantities.** The equal-happiness simulation used three episodes per person, the complete-case count and the smaller share for paired kinds. The table gives the null margin and smallest recoverable contribution with a better episode.

<details><summary>Worlds and measured margin</summary>

~~~text
# pf_equal.py (round 44): P=40871 E=3 share=0.0938811 N_REP=20 B=300 n_shuffle=50 PF_RMIN=0.1 PF_SMIN=0.2 bootstrap-seed=[rep,7]; the rule is ops/op_equal.py
cell	dG	feed	rel	lam2	N_REP	people_med	happier	plain_med	held_med	L_sad_med	L_stressed_med	L_pain_med	L_tired_med	n_inst_med	Lmin_med	Lmin_p05	Lmin_p95	cleared	void	old_above	lo_med	Lmax_med	missed
NOTHING	0.000000	0.000000	0.600000	0.000000	20	40871.000000	0.0000	-0.000807	0.002114	-0.000932	-0.000968	-0.000855	-0.000897	4.000000	-0.001308	-0.018679	0.021591	0.0500	0.0000	0.0500	-0.038765	-0.000771	0.9500
ONE_GOOD_0.3_r0.4	0.300000	0.000000	0.400000	0.000000	20	40871.000000	1.0000	0.232475	0.152019	-0.000302	0.004116	-0.003712	-0.002261	2.000000	-0.003946	-0.021583	0.016826	0.0000	0.0000	1.0000	-0.042979	0.009075	1.0000
ONE_GOOD_0.3_r0.6	0.300000	0.000000	0.600000	0.000000	20	40871.000000	1.0000	0.240621	0.114293	0.009711	0.009417	0.008092	0.009104	4.000000	-0.003235	-0.035176	0.030820	0.0000	0.0000	1.0000	-0.045288	0.015568	1.0000
ONE_GOOD_0.3_r0.8	0.300000	0.000000	0.800000	0.000000	20	40871.000000	1.0000	0.231797	0.069545	0.005420	0.009128	0.001329	0.005463	4.000000	-0.004978	-0.021720	0.018298	0.0000	0.0000	1.0000	-0.049380	0.018182	1.0000
ONE_GOOD_0.6_r0.4	0.600000	0.000000	0.400000	0.000000	20	40871.000000	1.0000	0.446902	0.290637	0.012052	0.019784	0.016270	0.020096	2.000000	0.009366	-0.029423	0.033333	0.0000	0.0000	1.0000	-0.035839	0.024871	1.0000
ONE_GOOD_0.6_r0.6	0.600000	0.000000	0.600000	0.000000	20	40871.000000	1.0000	0.455418	0.224889	0.029650	0.033023	0.031235	0.024086	4.000000	0.006563	-0.021367	0.037739	0.0000	0.0000	1.0000	-0.058104	0.053558	1.0000
ONE_GOOD_0.6_r0.8	0.600000	0.000000	0.800000	0.000000	20	40871.000000	1.0000	0.453172	0.140363	0.023974	0.022391	-0.002472	0.016065	4.000000	-0.006424	-0.051515	0.040402	0.0500	0.0000	1.0000	-0.068967	0.036492	0.9500
MOOD_0.6	0.600000	0.000000	0.600000	0.500000	20	40871.000000	1.0000	0.450499	0.282738	0.224950	0.012298	0.003743	0.006921	2.000000	0.012298	-0.020770	0.049239	0.1000	0.0000	1.0000	-0.034690	0.224950	0.0000
NEG_0.6	0.600000	0.000000	0.600000	0.000000	20	40871.000000	1.0000	0.448556	0.213227	0.010711	0.015017	-0.003723	0.009683	4.000000	-0.013627	-0.053638	0.040005	0.0000	0.0000	1.0000	-0.076229	0.019446	1.0000
AFFECT_0.6	0.600000	0.000000	0.600000	0.000000	20	40871.000000	1.0000	0.448162	0.278637	0.217541	0.211150	0.192371	0.190141	4.000000	0.182343	0.154866	0.209225	1.0000	0.0000	1.0000	0.137761	0.221662	0.0000
FEED_0.05	0.000000	0.050000	0.600000	0.000000	20	40871.000000	0.0000	0.073399	0.073447	0.071654	0.071650	0.071815	0.072133	4.000000	0.069742	0.048989	0.093330	1.0000	0.0000	1.0000	0.035108	0.072137	0.0000
FEED_0.1	0.000000	0.100000	0.600000	0.000000	20	40871.000000	0.0500	0.133838	0.136128	0.138691	0.138765	0.138505	0.139383	4.000000	0.134589	0.108322	0.167260	1.0000	0.0000	1.0000	0.098530	0.139412	0.0000
FEED_0.2	0.000000	0.200000	0.600000	0.000000	20	40871.000000	0.0000	0.249434	0.249749	0.253987	0.254441	0.255478	0.254938	4.000000	0.248396	0.224412	0.286873	1.0000	0.0000	1.0000	0.213944	0.255530	0.0000
FEED_0.3	0.000000	0.300000	0.600000	0.000000	20	40871.000000	0.0500	0.382931	0.385481	0.381269	0.381290	0.381086	0.382068	4.000000	0.379481	0.363163	0.393678	1.0000	0.0000	1.0000	0.344890	0.381476	0.0000
BOTH_0.05	0.600000	0.050000	0.600000	0.000000	20	40871.000000	1.0000	0.499881	0.269560	0.076644	0.074058	0.056899	0.077555	4.000000	0.050160	0.010446	0.089123	0.3500	0.0000	1.0000	-0.011076	0.084535	0.6500
BOTH_0.1	0.600000	0.100000	0.600000	0.000000	20	40871.000000	1.0000	0.563084	0.329752	0.139817	0.134407	0.145773	0.127834	4.000000	0.116371	0.084811	0.151066	1.0000	0.0000	1.0000	0.064655	0.152333	0.0000
BOTH_0.2	0.600000	0.200000	0.600000	0.000000	20	40871.000000	1.0000	0.673728	0.442045	0.247812	0.250473	0.236880	0.255138	4.000000	0.217524	0.185363	0.281009	1.0000	0.0000	1.0000	0.160943	0.268916	0.0000
BOTH_0.3	0.600000	0.300000	0.600000	0.000000	20	40871.000000	1.0000	0.775076	0.545212	0.347392	0.346899	0.336532	0.351729	4.000000	0.332173	0.282778	0.358318	1.0000	0.0000	1.0000	0.273839	0.368607	0.0000
BOTH_0.2_r0.4	0.600000	0.200000	0.400000	0.000000	20	40871.000000	1.0000	0.673587	0.521208	0.246087	0.251556	0.255325	0.245154	2.000000	0.233639	0.211179	0.255878	1.0000	0.0000	1.0000	0.187573	0.252542	0.0000
WORSE_0.2	-0.600000	0.200000	0.600000	0.000000	20	40871.000000	0.0000	-0.211294	0.053817	0.279935	0.280390	0.277388	0.273308	4.000000	0.053817	0.025316	0.074861	0.8500	0.0000	0.9000	0.016747	0.295468	0.0000
# m_L	0.049239	set by cell	MOOD_0.6
# largest share cleared where there is one goodness and no feed	0.1000	in cell	MOOD_0.6
# share cleared where the affect ratings share something meaning does not	1.0000	with median L_min	0.182343
# largest share the older rule reads above where there is one goodness and no feed	1.0000	in cell	ONE_GOOD_0.3_r0.4
# smallest feed cleared at the margin in at least four worlds of five, with a better episode	BOTH_0.1	in scale points	0.100000
# smallest feed cleared at the margin in at least four worlds of five, with no better episode	FEED_0.05	in scale points	0.050000
# share cleared at the margin with a less reliable happy rating	1.0000
# share cleared at the margin where the kind is worse and has a feed	0.7500
# largest share read as missed at the size 0.2 where a feed of that size or more is planted	0.0000	in cell	FEED_0.2
# smallest share read as missed at that size where there is one goodness and no feed	0.0000	in cell	MOOD_0.6
~~~

</details>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| episodes | 120887 | 40871 people | — | Descriptive |
| margin | 0.049239 | 40871 people | — | Descriptive |
| minutes | 18.0974 | 40871 people | — | Descriptive |
| people | 40871 | 40871 people | — | Descriptive |
| share | 0.0938811 | 40871 people | — | Descriptive |
| smallest | 0.1 | 40871 people | — | Descriptive |

**Verdict — calibrated.** The source-shaped table provides a recoverable size and margin.

**Limit.** A momentary mood shared by the feeling answers but absent from meaning can imitate a separate contribution. A mood of the moment could colour every feeling answer while leaving the judgement of meaning unchanged. No rule on these six ratings can exclude it.

**Withholding and release condition.** Only aggregate evidence is released. Individual records and scores stay local.

[Released table](W11-U31-cal-competence.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/U31-cal-competence.json)
