# W13-GAME-paths · Does the direction of earlier feedback matter after separating surprise size and current offer?

**Registered prediction.** An earlier rating might improve the next decision forecast after controlling for choices and outcomes.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Additional checks](../../design/stage-15/week13/CHECKS.md). One final play per returning player. Two or three plays and four or more are disjoint. Split the current offer into gains, losses and mixed options. Only earlier or comparator gambles with a nonzero shock supply a direction.

**Registered quantities.** Within exact trial and current offer, partial out absolute feedback size, then compare positive with negative surprises. Repeat at four lags, equivalent leads and unrelated whole paths matched on play-count group. Use 2,000 player-cluster draws on score contributions after adjustment. Require 20 contributing players. [Operator](../../../runners/drive/cards/week13_paths.py).

2-3 plays / gain / past 1: 0.00118567 [-0.00481921, 0.00734175] (11078 gamble probability difference).

<details><summary>All 145 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| 2-3 plays / gain / past 1 eligible | 70928 |  decisions | — | Descriptive |
| 2-3 plays / gain / past 1 | 0.00118567 [-0.00481921, 0.00734175] | 11078 gamble probability difference | — | Descriptive |
| 2-3 plays / loss / past 1 eligible | 70358 |  decisions | — | Descriptive |
| 2-3 plays / loss / past 1 | -0.0170265 [-0.0242738, -0.00964742] | 11061 gamble probability difference | — | Descriptive |
| 2-3 plays / mixed / past 1 eligible | 51411 |  decisions | — | Descriptive |
| 2-3 plays / mixed / past 1 | -0.0356325 [-0.0433941, -0.0283774] | 11000 gamble probability difference | — | Descriptive |
| 2-3 plays / gain / future 1 eligible | 68393 |  decisions | — | Descriptive |
| 2-3 plays / gain / future 1 | -0.00587067 [-0.0121067, 0.000222527] | 11052 gamble probability difference | — | Descriptive |
| 2-3 plays / loss / future 1 eligible | 72925 |  decisions | — | Descriptive |
| 2-3 plays / loss / future 1 | -0.00335025 [-0.0106329, 0.00337776] | 11079 gamble probability difference | — | Descriptive |
| 2-3 plays / mixed / future 1 eligible | 50480 |  decisions | — | Descriptive |
| 2-3 plays / mixed / future 1 | -0.00386267 [-0.0110807, 0.00331456] | 10977 gamble probability difference | — | Descriptive |
| 2-3 plays / gain / unrelated 1 eligible | 70693 |  decisions | — | Descriptive |
| 2-3 plays / gain / unrelated 1 | -0.00289701 [-0.00873732, 0.00353628] | 11073 gamble probability difference | — | Descriptive |
| 2-3 plays / loss / unrelated 1 eligible | 70472 |  decisions | — | Descriptive |
| 2-3 plays / loss / unrelated 1 | 0.00357098 [-0.00370418, 0.0102263] | 11070 gamble probability difference | — | Descriptive |
| 2-3 plays / mixed / unrelated 1 eligible | 51532 |  decisions | — | Descriptive |
| 2-3 plays / mixed / unrelated 1 | 0.00147898 [-0.00591185, 0.00961481] | 11000 gamble probability difference | — | Descriptive |
| 2-3 plays / gain / past 2 eligible | 68359 |  decisions | — | Descriptive |
| 2-3 plays / gain / past 2 | 0.0107053 [0.00457525, 0.0168375] | 11067 gamble probability difference | — | Descriptive |
| 2-3 plays / loss / past 2 eligible | 68073 |  decisions | — | Descriptive |
| 2-3 plays / loss / past 2 | -0.0206257 [-0.0277107, -0.0133822] | 11055 gamble probability difference | — | Descriptive |
| 2-3 plays / mixed / past 2 eligible | 49823 |  decisions | — | Descriptive |
| 2-3 plays / mixed / past 2 | -0.0283563 [-0.0361159, -0.0207797] | 10991 gamble probability difference | — | Descriptive |
| 2-3 plays / gain / future 2 eligible | 66343 |  decisions | — | Descriptive |
| 2-3 plays / gain / future 2 | -0.00726803 [-0.0134505, -0.000907057] | 11038 gamble probability difference | — | Descriptive |
| 2-3 plays / loss / future 2 eligible | 69452 |  decisions | — | Descriptive |
| 2-3 plays / loss / future 2 | -0.00614634 [-0.0131052, 0.000858182] | 11068 gamble probability difference | — | Descriptive |
| 2-3 plays / mixed / future 2 eligible | 49146 |  decisions | — | Descriptive |
| 2-3 plays / mixed / future 2 | -0.00359097 [-0.011516, 0.00428494] | 10963 gamble probability difference | — | Descriptive |
| 2-3 plays / gain / unrelated 2 eligible | 68294 |  decisions | — | Descriptive |
| 2-3 plays / gain / unrelated 2 | -0.00773187 [-0.0143284, -0.00159097] | 11068 gamble probability difference | — | Descriptive |
| 2-3 plays / loss / unrelated 2 eligible | 68334 |  decisions | — | Descriptive |
| 2-3 plays / loss / unrelated 2 | 0.00258582 [-0.00437387, 0.00966957] | 11060 gamble probability difference | — | Descriptive |
| 2-3 plays / mixed / unrelated 2 eligible | 49627 |  decisions | — | Descriptive |
| 2-3 plays / mixed / unrelated 2 | -0.00213325 [-0.00990602, 0.00561672] | 10987 gamble probability difference | — | Descriptive |
| 2-3 plays / gain / past 4 eligible | 63470 |  decisions | — | Descriptive |
| 2-3 plays / gain / past 4 | 0.00670408 [0.000610968, 0.0129551] | 11041 gamble probability difference | — | Descriptive |
| 2-3 plays / loss / past 4 eligible | 63696 |  decisions | — | Descriptive |
| 2-3 plays / loss / past 4 | -0.0182105 [-0.0256631, -0.0106223] | 11046 gamble probability difference | — | Descriptive |
| 2-3 plays / mixed / past 4 eligible | 46234 |  decisions | — | Descriptive |
| 2-3 plays / mixed / past 4 | -0.0187109 [-0.0265927, -0.0107788] | 10965 gamble probability difference | — | Descriptive |
| 2-3 plays / gain / future 4 eligible | 61742 |  decisions | — | Descriptive |
| 2-3 plays / gain / future 4 | -0.000925404 [-0.00746132, 0.00529048] | 11026 gamble probability difference | — | Descriptive |
| 2-3 plays / loss / future 4 eligible | 63836 |  decisions | — | Descriptive |
| 2-3 plays / loss / future 4 | -0.00385028 [-0.0111373, 0.00372167] | 11031 gamble probability difference | — | Descriptive |
| 2-3 plays / mixed / future 4 eligible | 45733 |  decisions | — | Descriptive |
| 2-3 plays / mixed / future 4 | -0.00635243 [-0.014801, 0.00199362] | 10903 gamble probability difference | — | Descriptive |
| 2-3 plays / gain / unrelated 4 eligible | 63665 |  decisions | — | Descriptive |
| 2-3 plays / gain / unrelated 4 | 0.00132368 [-0.00544055, 0.00782767] | 11061 gamble probability difference | — | Descriptive |
| 2-3 plays / loss / unrelated 4 eligible | 63492 |  decisions | — | Descriptive |
| 2-3 plays / loss / unrelated 4 | -0.000789353 [-0.00771543, 0.0068641] | 11059 gamble probability difference | — | Descriptive |
| 2-3 plays / mixed / unrelated 4 eligible | 46243 |  decisions | — | Descriptive |
| 2-3 plays / mixed / unrelated 4 | 0.00196756 [-0.00570439, 0.00993429] | 10934 gamble probability difference | — | Descriptive |
| 2-3 plays / gain / past 8 eligible | 54162 |  decisions | — | Descriptive |
| 2-3 plays / gain / past 8 | 0.00441579 [-0.00242615, 0.0111271] | 11005 gamble probability difference | — | Descriptive |
| 2-3 plays / loss / past 8 eligible | 54002 |  decisions | — | Descriptive |
| 2-3 plays / loss / past 8 | -0.0103001 [-0.0179022, -0.00239589] | 11005 gamble probability difference | — | Descriptive |
| 2-3 plays / mixed / past 8 eligible | 39369 |  decisions | — | Descriptive |
| 2-3 plays / mixed / past 8 | -0.0113315 [-0.0200032, -0.00277668] | 10851 gamble probability difference | — | Descriptive |
| 2-3 plays / gain / future 8 eligible | 52036 |  decisions | — | Descriptive |
| 2-3 plays / gain / future 8 | -0.00078398 [-0.00818638, 0.00616656] | 10944 gamble probability difference | — | Descriptive |
| 2-3 plays / loss / future 8 eligible | 53596 |  decisions | — | Descriptive |
| 2-3 plays / loss / future 8 | -0.00758246 [-0.0158458, 0.00033757] | 10962 gamble probability difference | — | Descriptive |
| 2-3 plays / mixed / future 8 eligible | 38596 |  decisions | — | Descriptive |
| 2-3 plays / mixed / future 8 | -0.0201595 [-0.0289023, -0.0117316] | 10766 gamble probability difference | — | Descriptive |
| 2-3 plays / gain / unrelated 8 eligible | 54126 |  decisions | — | Descriptive |
| 2-3 plays / gain / unrelated 8 | 0.00164076 [-0.00565381, 0.00901368] | 11014 gamble probability difference | — | Descriptive |
| 2-3 plays / loss / unrelated 8 eligible | 54216 |  decisions | — | Descriptive |
| 2-3 plays / loss / unrelated 8 | 0.00437017 [-0.00350162, 0.0120943] | 11003 gamble probability difference | — | Descriptive |
| 2-3 plays / mixed / unrelated 8 eligible | 39191 |  decisions | — | Descriptive |
| 2-3 plays / mixed / unrelated 8 | 0.000754849 [-0.00791237, 0.00950223] | 10847 gamble probability difference | — | Descriptive |
| 4+ plays / gain / past 1 eligible | 25946 |  decisions | — | Descriptive |
| 4+ plays / gain / past 1 | -0.0121414 [-0.0222379, -0.0014502] | 4136 gamble probability difference | — | Descriptive |
| 4+ plays / loss / past 1 eligible | 25882 |  decisions | — | Descriptive |
| 4+ plays / loss / past 1 | -0.0283766 [-0.0403449, -0.0166766] | 4135 gamble probability difference | — | Descriptive |
| 4+ plays / mixed / past 1 eligible | 18903 |  decisions | — | Descriptive |
| 4+ plays / mixed / past 1 | -0.0373426 [-0.0492763, -0.0246846] | 4102 gamble probability difference | — | Descriptive |
| 4+ plays / gain / future 1 eligible | 25092 |  decisions | — | Descriptive |
| 4+ plays / gain / future 1 | -0.0107254 [-0.0202461, -0.00126608] | 4126 gamble probability difference | — | Descriptive |
| 4+ plays / loss / future 1 eligible | 26562 |  decisions | — | Descriptive |
| 4+ plays / loss / future 1 | -0.0160844 [-0.0273645, -0.00509023] | 4143 gamble probability difference | — | Descriptive |
| 4+ plays / mixed / future 1 eligible | 18706 |  decisions | — | Descriptive |
| 4+ plays / mixed / future 1 | -0.00926883 [-0.0213457, 0.00286733] | 4088 gamble probability difference | — | Descriptive |
| 4+ plays / gain / unrelated 1 eligible | 25829 |  decisions | — | Descriptive |
| 4+ plays / gain / unrelated 1 | -0.00914059 [-0.0200012, 0.00182166] | 4138 gamble probability difference | — | Descriptive |
| 4+ plays / loss / unrelated 1 eligible | 26052 |  decisions | — | Descriptive |
| 4+ plays / loss / unrelated 1 | -0.00813311 [-0.0200107, 0.00353968] | 4134 gamble probability difference | — | Descriptive |
| 4+ plays / mixed / unrelated 1 eligible | 18850 |  decisions | — | Descriptive |
| 4+ plays / mixed / unrelated 1 | -0.00575997 [-0.019467, 0.00779107] | 4098 gamble probability difference | — | Descriptive |
| 4+ plays / gain / past 2 eligible | 25006 |  decisions | — | Descriptive |
| 4+ plays / gain / past 2 | -0.000902151 [-0.0105095, 0.00940941] | 4136 gamble probability difference | — | Descriptive |
| 4+ plays / loss / past 2 eligible | 25201 |  decisions | — | Descriptive |
| 4+ plays / loss / past 2 | -0.0304963 [-0.0423318, -0.0190503] | 4140 gamble probability difference | — | Descriptive |
| 4+ plays / mixed / past 2 eligible | 18148 |  decisions | — | Descriptive |
| 4+ plays / mixed / past 2 | -0.0435208 [-0.0562194, -0.0304181] | 4101 gamble probability difference | — | Descriptive |
| 4+ plays / gain / future 2 eligible | 24488 |  decisions | — | Descriptive |
| 4+ plays / gain / future 2 | 0.00408622 [-0.00569072, 0.0146579] | 4128 gamble probability difference | — | Descriptive |
| 4+ plays / loss / future 2 eligible | 25242 |  decisions | — | Descriptive |
| 4+ plays / loss / future 2 | 0.000271277 [-0.0119142, 0.0117322] | 4125 gamble probability difference | — | Descriptive |
| 4+ plays / mixed / future 2 eligible | 18109 |  decisions | — | Descriptive |
| 4+ plays / mixed / future 2 | -0.0148855 [-0.0279146, -0.00228724] | 4094 gamble probability difference | — | Descriptive |
| 4+ plays / gain / unrelated 2 eligible | 24908 |  decisions | — | Descriptive |
| 4+ plays / gain / unrelated 2 | 0.00731573 [-0.00341962, 0.0185221] | 4132 gamble probability difference | — | Descriptive |
| 4+ plays / loss / unrelated 2 eligible | 25148 |  decisions | — | Descriptive |
| 4+ plays / loss / unrelated 2 | 0.0106431 [-0.00076648, 0.0216002] | 4137 gamble probability difference | — | Descriptive |
| 4+ plays / mixed / unrelated 2 eligible | 18299 |  decisions | — | Descriptive |
| 4+ plays / mixed / unrelated 2 | 0.000775221 [-0.012682, 0.0143154] | 4095 gamble probability difference | — | Descriptive |
| 4+ plays / gain / past 4 eligible | 23159 |  decisions | — | Descriptive |
| 4+ plays / gain / past 4 | -0.00972136 [-0.0200225, 0.00103904] | 4126 gamble probability difference | — | Descriptive |
| 4+ plays / loss / past 4 eligible | 23419 |  decisions | — | Descriptive |
| 4+ plays / loss / past 4 | -0.0299672 [-0.042112, -0.0179615] | 4122 gamble probability difference | — | Descriptive |
| 4+ plays / mixed / past 4 eligible | 17006 |  decisions | — | Descriptive |
| 4+ plays / mixed / past 4 | -0.0230242 [-0.036389, -0.00997631] | 4074 gamble probability difference | — | Descriptive |
| 4+ plays / gain / future 4 eligible | 22615 |  decisions | — | Descriptive |
| 4+ plays / gain / future 4 | -0.0146001 [-0.0253023, -0.00425401] | 4111 gamble probability difference | — | Descriptive |
| 4+ plays / loss / future 4 eligible | 23264 |  decisions | — | Descriptive |
| 4+ plays / loss / future 4 | -0.0211269 [-0.0332086, -0.00957966] | 4112 gamble probability difference | — | Descriptive |
| 4+ plays / mixed / future 4 eligible | 16899 |  decisions | — | Descriptive |
| 4+ plays / mixed / future 4 | -0.0110486 [-0.0245387, 0.00226774] | 4069 gamble probability difference | — | Descriptive |
| 4+ plays / gain / unrelated 4 eligible | 23303 |  decisions | — | Descriptive |
| 4+ plays / gain / unrelated 4 | -0.0043611 [-0.0157042, 0.00755496] | 4116 gamble probability difference | — | Descriptive |
| 4+ plays / loss / unrelated 4 eligible | 23394 |  decisions | — | Descriptive |
| 4+ plays / loss / unrelated 4 | 7.47745e-05 [-0.011963, 0.0120859] | 4143 gamble probability difference | — | Descriptive |
| 4+ plays / mixed / unrelated 4 eligible | 16887 |  decisions | — | Descriptive |
| 4+ plays / mixed / unrelated 4 | -0.00105339 [-0.0139472, 0.0123529] | 4076 gamble probability difference | — | Descriptive |
| 4+ plays / gain / past 8 eligible | 19739 |  decisions | — | Descriptive |
| 4+ plays / gain / past 8 | -0.00687265 [-0.0187138, 0.00508006] | 4102 gamble probability difference | — | Descriptive |
| 4+ plays / loss / past 8 eligible | 19938 |  decisions | — | Descriptive |
| 4+ plays / loss / past 8 | -0.0232522 [-0.0359638, -0.00955741] | 4107 gamble probability difference | — | Descriptive |
| 4+ plays / mixed / past 8 eligible | 14385 |  decisions | — | Descriptive |
| 4+ plays / mixed / past 8 | -0.0253018 [-0.0393347, -0.010701] | 4035 gamble probability difference | — | Descriptive |
| 4+ plays / gain / future 8 eligible | 19184 |  decisions | — | Descriptive |
| 4+ plays / gain / future 8 | -0.000583011 [-0.0119268, 0.0110195] | 4077 gamble probability difference | — | Descriptive |
| 4+ plays / loss / future 8 eligible | 19422 |  decisions | — | Descriptive |
| 4+ plays / loss / future 8 | 0.00579634 [-0.00710562, 0.0198209] | 4071 gamble probability difference | — | Descriptive |
| 4+ plays / mixed / future 8 eligible | 14179 |  decisions | — | Descriptive |
| 4+ plays / mixed / future 8 | -0.0153031 [-0.0295965, -0.0013112] | 3994 gamble probability difference | — | Descriptive |
| 4+ plays / gain / unrelated 8 eligible | 19624 |  decisions | — | Descriptive |
| 4+ plays / gain / unrelated 8 | 0.00696158 [-0.00640192, 0.0197273] | 4107 gamble probability difference | — | Descriptive |
| 4+ plays / loss / unrelated 8 eligible | 19930 |  decisions | — | Descriptive |
| 4+ plays / loss / unrelated 8 | -0.00796511 [-0.0208712, 0.00567529] | 4114 gamble probability difference | — | Descriptive |
| 4+ plays / mixed / unrelated 8 eligible | 14508 |  decisions | — | Descriptive |
| 4+ plays / mixed / unrelated 8 | 0.01537 [0.000433505, 0.0294188] | 4037 gamble probability difference | — | Descriptive |
| unidentified cells | 0 | 72 of 72 strata | — | Descriptive |

</details>

**Verdict — description.** The source was already inspected. This comparison carries no fresh confirmation.

**Limit.** These selected contrasts may reflect gambling propensity or dependence across trials. Unidentified cells give support only. Intervals hold the nuisance adjustment fixed. Future and unrelated paths test confounding, without identifying causation.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-GAME-paths.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/GAME-paths.json)
