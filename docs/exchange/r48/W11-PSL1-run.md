# W11-PSL1-run · How does the timing of rewards predict ratings in the phone game?

**Registered prediction.** The added term must increase held-out skill by at least 0.002 with a positive interval and passing shuffles.

**Source and sample.** Class P. The released Rutledge smartphone gambling game. Prior work: Rutledge, Skandali, Dayan and Dolan (2014) modeled momentary happiness using fading reward and expectation histories. 14,808 repeat players and 57,932 plays on the matched roster before any endpoint exclusions. Counts by fit appear below.

**Registered quantities.** Use the three registered event streams, hold apart play halves, and resample whole players 2,000 times. The fixed and chosen rates come from GEN1. The weights are descriptive. Where the sheet defines a shuffled comparison, its pass count and denominator appear together.

run / fsb_run vs fsb held-out gain: 6.69198e-05 [-0.000255222, 0.00039369] (14808 people).

<details><summary>All 152 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| run / fsb held-out skill | -0.319466 [-0.344189, -0.296834] | 14808 people | 521388 | Descriptive |
| run / fsb_run held-out skill | -0.319399 [-0.34406, -0.29679] | 14808 people | 521388 | Descriptive |
| run / lsb held-out skill | -0.330904 [-0.355582, -0.3082] | 14808 people | 521388 | Descriptive |
| run / lsb_run held-out skill | -0.33039 [-0.354965, -0.307894] | 14808 people | 521388 | Descriptive |
| run / fsb_run vs fsb held-out gain | 6.69198e-05 [-0.000255222, 0.00039369] | 14808 people | 521388 | Descriptive |
| run / fsb_run vs fsb shuffle passes | 0 | 14808 people | 200 | Control |
| run / lsb_run vs lsb held-out gain | 0.000514956 [7.10689e-05, 0.000962298] | 14808 people | 521388 | Descriptive |
| run / lsb_run vs lsb shuffle passes | 0 | 14808 people | 200 | Control |
| run, fsb_run, all, lags_0 weight | 0.0883407 [0.0825879, 0.0942625] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_1 weight | 0.050757 [0.0458821, 0.0555954] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_2 weight | 0.139302 [0.134747, 0.144421] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_3 weight | 0.0500112 [0.0462781, 0.0539051] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_4 weight | 0.0293832 [0.026023, 0.0326529] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_5 weight | 0.0678595 [0.0649681, 0.0707183] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_6 weight | 0.0313681 [0.0289176, 0.0339168] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_7 weight | 0.0221993 [0.0202857, 0.0240026] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_8 weight | 0.0432369 [0.0414246, 0.0450839] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_9 weight | 0.0217353 [0.0189992, 0.0243975] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_10 weight | 0.0197554 [0.0176357, 0.0216704] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_11 weight | 0.0325922 [0.0307657, 0.034307] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_12 weight | 0.0165834 [0.0144448, 0.0189248] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_13 weight | 0.0154508 [0.0136519, 0.0171359] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_14 weight | 0.0218645 [0.0203198, 0.0234371] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_15 weight | 0.0141678 [0.0117911, 0.0165051] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_16 weight | 0.0145123 [0.0125788, 0.0164116] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_17 weight | 0.0176245 [0.0160153, 0.0192716] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_18 weight | 0.0117823 [0.00888937, 0.0148749] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_19 weight | 0.011651 [0.00933312, 0.0141329] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_20 weight | 0.0144444 [0.012503, 0.0164212] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_21 weight | 0.00976258 [0.00725413, 0.0123618] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_22 weight | 0.009898 [0.00779328, 0.0120029] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, lags_23 weight | 0.010245 [0.00861038, 0.0120505] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, tail_0 weight | 0.0139332 [0.0121712, 0.0157069] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, tail_1 weight | 0.0118849 [0.0104944, 0.0133257] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, tail_2 weight | 0.0173581 [0.0161719, 0.0186081] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, slope_0 weight | -0.0137364 [-0.0211532, -0.00657769] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, slope_1 weight | -0.00115047 [-0.00752696, 0.00521787] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, slope_2 weight | -0.0176575 [-0.0228329, -0.0124884] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, bend_0 weight | 0.00238875 [-0.000804661, 0.00561143] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, bend_1 weight | 0.000514242 [-0.00211592, 0.00309995] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, bend_2 weight | 0.00506301 [0.00293575, 0.00709117] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, run_0 weight | -0.00501358 [-0.00947507, -0.000643483] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, run_1 weight | -0.00518154 [-0.00858978, -0.00170148] | 14808 people | 521388 | Descriptive |
| run, fsb_run, all, run_2 weight | -0.00528137 [-0.00809042, -0.00245581] | 14808 people | 521388 | Descriptive |
| run, fsb_run, half0, lags_0 weight | 0.0860278 [0.0768129, 0.0949702] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_1 weight | 0.0539502 [0.0468707, 0.0608768] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_2 weight | 0.142998 [0.136491, 0.149395] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_3 weight | 0.0489626 [0.0431695, 0.054969] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_4 weight | 0.0317737 [0.0271124, 0.0363614] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_5 weight | 0.0704944 [0.0662441, 0.0748067] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_6 weight | 0.0309381 [0.0272774, 0.0345072] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_7 weight | 0.022752 [0.0197998, 0.0254886] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_8 weight | 0.0447883 [0.0422322, 0.0472967] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_9 weight | 0.0222202 [0.0184758, 0.0261878] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_10 weight | 0.0198441 [0.0166417, 0.0230525] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_11 weight | 0.0346849 [0.0318142, 0.0373705] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_12 weight | 0.0170752 [0.0136315, 0.0206085] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_13 weight | 0.0148689 [0.0121924, 0.0174449] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_14 weight | 0.0213924 [0.0191363, 0.0236837] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_15 weight | 0.0155639 [0.0119939, 0.0188964] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_16 weight | 0.014616 [0.0117606, 0.0175736] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_17 weight | 0.0169491 [0.0144835, 0.0193919] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_18 weight | 0.0121295 [0.00764762, 0.0164469] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_19 weight | 0.0128446 [0.00931262, 0.0164568] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_20 weight | 0.0132722 [0.0103021, 0.0162157] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_21 weight | 0.0107361 [0.00710295, 0.0144271] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_22 weight | 0.00996495 [0.00691533, 0.0131293] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, lags_23 weight | 0.00904788 [0.00651447, 0.0116952] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, tail_0 weight | 0.0133992 [0.0104862, 0.0160623] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, tail_1 weight | 0.0129097 [0.0108408, 0.0150527] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, tail_2 weight | 0.0164024 [0.0145855, 0.0182662] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, slope_0 weight | -0.0102376 [-0.0213127, 0.00116246] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, slope_1 weight | -0.0044799 [-0.0138361, 0.00513904] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, slope_2 weight | -0.0221787 [-0.0299177, -0.014254] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, bend_0 weight | 0.000768768 [-0.00384422, 0.00540566] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, bend_1 weight | 0.000871305 [-0.00312626, 0.00459767] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, bend_2 weight | 0.00695561 [0.00374317, 0.0100174] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, run_0 weight | -0.00729498 [-0.0138861, -0.000718319] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, run_1 weight | -0.00821507 [-0.0131556, -0.00300923] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half0, run_2 weight | -0.00631561 [-0.0106613, -0.00173154] | 14808 people | 244674 | Descriptive |
| run, fsb_run, half1, lags_0 weight | 0.0903839 [0.0820158, 0.0985328] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_1 weight | 0.0480894 [0.0421088, 0.0542517] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_2 weight | 0.136144 [0.130609, 0.141924] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_3 weight | 0.0509064 [0.0453422, 0.0567696] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_4 weight | 0.0273898 [0.0231915, 0.031758] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_5 weight | 0.0656008 [0.0620657, 0.0692386] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_6 weight | 0.0317272 [0.0284261, 0.035185] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_7 weight | 0.0217566 [0.0192945, 0.0243852] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_8 weight | 0.0419178 [0.0396264, 0.0442036] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_9 weight | 0.0213011 [0.0176644, 0.0250471] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_10 weight | 0.0196924 [0.0170132, 0.022505] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_11 weight | 0.030783 [0.0283868, 0.0331604] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_12 weight | 0.0161363 [0.0130752, 0.0191094] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_13 weight | 0.0159516 [0.0136899, 0.018324] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_14 weight | 0.0222759 [0.0202596, 0.0243648] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_15 weight | 0.0128689 [0.00940053, 0.016128] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_16 weight | 0.0144452 [0.0119115, 0.0170055] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_17 weight | 0.0181949 [0.0161358, 0.0202334] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_18 weight | 0.0114141 [0.00738007, 0.0154324] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_19 weight | 0.010637 [0.00757919, 0.0137197] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_20 weight | 0.0154282 [0.012886, 0.0179571] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_21 weight | 0.00882292 [0.00528867, 0.0123231] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_22 weight | 0.00986807 [0.00705148, 0.0125431] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, lags_23 weight | 0.0112628 [0.0088964, 0.0133986] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, tail_0 weight | 0.0143671 [0.0118436, 0.0166876] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, tail_1 weight | 0.0110242 [0.00910553, 0.0129074] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, tail_2 weight | 0.0181689 [0.0166405, 0.0197785] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, slope_0 weight | -0.0168781 [-0.0283227, -0.00633908] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, slope_1 weight | 0.00165071 [-0.00675268, 0.00955888] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, slope_2 weight | -0.0138166 [-0.0205826, -0.00702716] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, bend_0 weight | 0.00387737 [-0.000510535, 0.00851998] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, bend_1 weight | 0.000206907 [-0.00308943, 0.00372681] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, bend_2 weight | 0.00345611 [0.000796206, 0.0063336] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, run_0 weight | -0.00277521 [-0.00882396, 0.00318753] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, run_1 weight | -0.00273179 [-0.00718833, 0.00163959] | 14808 people | 276714 | Descriptive |
| run, fsb_run, half1, run_2 weight | -0.00441134 [-0.008326, -0.000666493] | 14808 people | 276714 | Descriptive |
| run, lsb_run, all, level_0 weight | 0.0800057 [0.0772915, 0.0828516] | 14808 people | 521388 | Descriptive |
| run, lsb_run, all, level_1 weight | 0.0582948 [0.0561662, 0.0605947] | 14808 people | 521388 | Descriptive |
| run, lsb_run, all, level_2 weight | 0.114994 [0.112272, 0.117747] | 14808 people | 521388 | Descriptive |
| run, lsb_run, all, slope_0 weight | -0.0200728 [-0.0230857, -0.0171168] | 14808 people | 521388 | Descriptive |
| run, lsb_run, all, slope_1 weight | -0.0197621 [-0.0221762, -0.0173569] | 14808 people | 521388 | Descriptive |
| run, lsb_run, all, slope_2 weight | -0.0178735 [-0.019971, -0.0157335] | 14808 people | 521388 | Descriptive |
| run, lsb_run, all, bend_0 weight | 0.00859498 [0.00717566, 0.0100924] | 14808 people | 521388 | Descriptive |
| run, lsb_run, all, bend_1 weight | 0.00780603 [0.00660837, 0.00895379] | 14808 people | 521388 | Descriptive |
| run, lsb_run, all, bend_2 weight | 0.0106702 [0.00971876, 0.0115766] | 14808 people | 521388 | Descriptive |
| run, lsb_run, all, run_0 weight | -0.00724852 [-0.011696, -0.00283281] | 14808 people | 521388 | Descriptive |
| run, lsb_run, all, run_1 weight | -0.00639247 [-0.00975874, -0.00293673] | 14808 people | 521388 | Descriptive |
| run, lsb_run, all, run_2 weight | -0.00864209 [-0.0114541, -0.00583297] | 14808 people | 521388 | Descriptive |
| run, lsb_run, half0, level_0 weight | 0.0800587 [0.0760354, 0.0841338] | 14808 people | 244674 | Descriptive |
| run, lsb_run, half0, level_1 weight | 0.0609604 [0.0576912, 0.0639647] | 14808 people | 244674 | Descriptive |
| run, lsb_run, half0, level_2 weight | 0.116644 [0.113029, 0.120007] | 14808 people | 244674 | Descriptive |
| run, lsb_run, half0, slope_0 weight | -0.0189393 [-0.0233578, -0.0145483] | 14808 people | 244674 | Descriptive |
| run, lsb_run, half0, slope_1 weight | -0.0235713 [-0.0270146, -0.0200801] | 14808 people | 244674 | Descriptive |
| run, lsb_run, half0, slope_2 weight | -0.0184863 [-0.021374, -0.0155192] | 14808 people | 244674 | Descriptive |
| run, lsb_run, half0, bend_0 weight | 0.00750681 [0.00545762, 0.0095151] | 14808 people | 244674 | Descriptive |
| run, lsb_run, half0, bend_1 weight | 0.00895652 [0.00730596, 0.0105548] | 14808 people | 244674 | Descriptive |
| run, lsb_run, half0, bend_2 weight | 0.01077 [0.00937456, 0.0121718] | 14808 people | 244674 | Descriptive |
| run, lsb_run, half0, run_0 weight | -0.00895784 [-0.0152642, -0.00246937] | 14808 people | 244674 | Descriptive |
| run, lsb_run, half0, run_1 weight | -0.00996735 [-0.0149429, -0.00480866] | 14808 people | 244674 | Descriptive |
| run, lsb_run, half0, run_2 weight | -0.0095828 [-0.0138387, -0.00505296] | 14808 people | 244674 | Descriptive |
| run, lsb_run, half1, level_0 weight | 0.079867 [0.0763368, 0.0833157] | 14808 people | 276714 | Descriptive |
| run, lsb_run, half1, level_1 weight | 0.0560838 [0.0534044, 0.0588046] | 14808 people | 276714 | Descriptive |
| run, lsb_run, half1, level_2 weight | 0.113563 [0.110561, 0.116586] | 14808 people | 276714 | Descriptive |
| run, lsb_run, half1, slope_0 weight | -0.0209812 [-0.0249512, -0.017173] | 14808 people | 276714 | Descriptive |
| run, lsb_run, half1, slope_1 weight | -0.0165789 [-0.0196775, -0.0135406] | 14808 people | 276714 | Descriptive |
| run, lsb_run, half1, slope_2 weight | -0.0173388 [-0.0201621, -0.0146231] | 14808 people | 276714 | Descriptive |
| run, lsb_run, half1, bend_0 weight | 0.00954562 [0.00766128, 0.0114355] | 14808 people | 276714 | Descriptive |
| run, lsb_run, half1, bend_1 weight | 0.00683903 [0.00541155, 0.00830268] | 14808 people | 276714 | Descriptive |
| run, lsb_run, half1, bend_2 weight | 0.0105801 [0.00928912, 0.0117679] | 14808 people | 276714 | Descriptive |
| run, lsb_run, half1, run_0 weight | -0.00555911 [-0.0115854, 0.000489723] | 14808 people | 276714 | Descriptive |
| run, lsb_run, half1, run_1 weight | -0.00346844 [-0.00773164, 0.000977128] | 14808 people | 276714 | Descriptive |
| run, lsb_run, half1, run_2 weight | -0.00785063 [-0.0118232, -0.00414462] | 14808 people | 276714 | Descriptive |

</details>

**Verdict — held-out prediction comparison.** fsb_run versus fsb missed. lsb_run versus lsb missed. For the slope-reference rows the sign is interpretable only where the gain is met.

**Limit.** Each play contains twelve ratings in a gambling game. The primary older-event contrast uses lags three through seven. Faster forgetting and tracking a rise can look alike here.

**Withholding and release condition.** Released aggregate fits only. Individual play histories are omitted. The Round 42 bundle contains the fixed-rate and two-rate simulation sign patterns.

[Released table](W11-PSL1-run.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/PSL1-run.json)
