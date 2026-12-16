# W11-U14b-cal · What steepening could a noisy interest proxy detect at the observed date counts?

**Registered prediction.** Check support and reproducibility before any dependent comparison.

**Source and sample.** Class P. Constructed data at the shape of the Columbia Speed Dating sign-up roster. Counts refer to the listed projection. Repeated observations and people are counted separately.

**Registered quantities.** Simulated one noisy trait proxy at reliability 0.5 using the 551-rater date distribution and the open response shape.

<details><summary>Worlds and measured margin</summary>

~~~text
# pf_arrow.py (round 44): P=551 NMAX=22 TRAIT=1 REP=20 SHAPES=open BETAS=0.5,-0.3,0.3; seeds default_rng([44,6,2,shape,cell,rep]); ratio contrast own = a:mod/a minus mean of b:mod/b and c:mod/c
shape	cell	c	gen	own	xlev	spread	law	N_REP	people_med	pairs_med	a_med	b_med	c_med	gmod_med	gmod_above	gmod_below	own_true	own_med	own_p05	own_p95	own_above	own_below	weak
open	NOTHING	0.0	0.0	0.0	0.0	0.0	logistic	20	546.0	46961.0	0.499594	-0.306168	0.288598	0.006227	0.0000	0.0000	0.000000	0.021640	-0.038563	0.129494	0.0000	0.0000	0.0000
open	LEVEL_1	1.0	0.0	0.0	0.0	0.0	logistic	20	540.5	44169.0	0.485500	-0.286058	0.295159	0.006728	0.0500	0.1000	0.000000	-0.006278	-0.088791	0.123960	0.0000	0.0000	0.0000
open	LEVEL_1_NORMAL	1.0	0.0	0.0	0.0	0.0	normal	20	542.0	45179.5	0.472604	-0.275945	0.279352	0.013848	0.1000	0.0000	0.000000	0.049893	-0.136695	0.103218	0.0000	0.0000	0.0000
open	LEVEL_1_SKEW	1.0	0.0	0.0	0.0	0.0	skew	20	543.0	43956.5	0.493955	-0.290893	0.291003	0.033862	0.2000	0.0000	0.000000	-0.009933	-0.100390	0.084767	0.0500	0.0000	0.0000
open	XLEVEL_0.3	0.5	0.0	0.0	0.3	0.0	logistic	20	546.0	45033.5	0.489941	-0.299076	0.292386	-0.001574	0.0000	0.0500	0.000000	-0.008081	-0.128005	0.061359	0.0000	0.0500	0.0000
open	SPREAD_0.3	0.5	0.0	0.0	0.0	0.3	logistic	20	543.0	46002.0	0.490898	-0.290965	0.295151	-0.099590	0.0000	0.9500	0.000000	-0.015169	-0.178524	0.154184	0.0000	0.1000	0.0000
open	SPREAD_M0.3	0.5	0.0	0.0	0.0	-0.3	logistic	20	546.0	45368.5	0.487653	-0.298093	0.304887	0.099021	0.9000	0.0000	0.000000	0.023206	-0.122138	0.122830	0.0000	0.0000	0.0000
open	GENERAL_0.3	0.5	0.3	0.0	0.0	0.0	logistic	20	546.0	46914.0	0.478572	-0.297183	0.277632	0.107829	0.9500	0.0000	0.000000	0.013551	-0.102503	0.094611	0.0500	0.0500	0.0000
open	OWN_0.1	0.5	0.0	0.1	0.0	0.0	logistic	20	545.5	46235.0	0.509354	-0.303830	0.302509	0.033163	0.2000	0.0000	0.100000	0.081248	-0.035812	0.202872	0.1000	0.0000	0.0000
open	OWN_0.2	0.5	0.0	0.2	0.0	0.0	logistic	20	546.0	45746.5	0.489591	-0.300397	0.298337	0.082454	0.7000	0.0000	0.200000	0.173927	0.064628	0.284326	0.4500	0.0000	0.0000
open	OWN_0.3	0.5	0.0	0.3	0.0	0.0	logistic	20	545.0	45826.0	0.475391	-0.294719	0.297028	0.087149	0.9500	0.0000	0.300000	0.205685	0.062716	0.342471	0.6500	0.0000	0.0000
open	OWN_0.5	0.5	0.0	0.5	0.0	0.0	logistic	20	545.5	45428.0	0.480847	-0.297207	0.310593	0.174121	1.0000	0.0000	0.500000	0.358026	0.179442	0.500739	0.9500	0.0000	0.0000
open	OWN_0.3_SPREAD	0.5	0.0	0.3	0.0	0.3	logistic	20	541.5	45093.5	0.457625	-0.298111	0.292543	0.019830	0.0000	0.0000	0.300000	0.193993	0.141007	0.315355	0.6000	0.0000	0.0000
open	OWN_0.3_GENERAL	0.5	0.3	0.3	0.0	0.0	logistic	20	547.0	46236.5	0.479582	-0.291881	0.291826	0.198535	1.0000	0.0000	0.300000	0.226604	0.072579	0.374830	0.7000	0.0000	0.0000
open	OWN_0.3_SKEW	1.0	0.0	0.3	0.0	0.0	skew	20	542.0	43753.0	0.505117	-0.305184	0.319267	0.116108	0.9500	0.0000	0.300000	0.205284	0.106124	0.277291	0.7000	0.0000	0.0000
# open	m_own	0.154184	set by cell	SPREAD_0.3
# open	largest share above where the arrow has no steepening of its own, ratio contrast	0.0500	in cell	LEVEL_1_SKEW
# open	largest share above or below where the arrow has no steepening of its own, single moderation	0.9500	in cell	SPREAD_0.3
# open	smallest own steepening met at the margin in at least four worlds of five	OWN_0.5	as a share of the slope for one SD of the trait	0.5
# open	share met at the margin with a spread change beside it	0.6000
# open	share met at the margin with a general steepening beside it	0.7000
# open	share met at the margin with a skewed spread and a level shift beside it	0.7000
~~~

</details>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| dates / 1 | 5 | 551 raters | — | Descriptive |
| dates / 2 | 10 | 551 raters | — | Descriptive |
| dates / 3 | 16 | 551 raters | — | Descriptive |
| dates / 4 | 20 | 551 raters | — | Descriptive |
| dates / 5 | 22 | 551 raters | — | Descriptive |
| margin | 0.154184 | 551 raters | — | Descriptive |
| minutes | 0.192352 | 551 raters | — | Descriptive |
| raters | 551 | 551 raters | — | Descriptive |
| smallest | 0.5 | 551 raters | — | Descriptive |

**Verdict — calibrated.** The source-shaped table provides a recoverable size and margin.

**Limit.** Proxy reliability of one half is assumed. No measured preference or choice contrast enters the simulation.

**Withholding and release condition.** Only aggregate evidence is released. Individual records and scores stay local.

[Released table](W11-U14b-cal.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/U14b-cal.json)
