# W16-WASH-2b · Do changes in hormone levels accompany changes in the same person’s ratings?

**Registered prediction.** The row predicts a mean within-person progesterone correlation inside ±.06 for face and disgust ratings. The sheet’s summary gives a narrower ±.05. Report the interval and its larger absolute endpoint without treating either threshold as evidence of equivalence.

**Source and sample.** Class P. Jones and colleagues, [face preferences](https://osf.io/9b4y7/) under CC BY 4.0 and [disgust ratings](https://osf.io/93n2d/) for local tests only. No licence stated for the latter. The face inventory has 598 people across 3,842 dates and the disgust inventory has 375 across 2,276. They may overlap. Analyze each separately. Use only visits explicitly coded zero for pill use. Each comparison requires at least two paired dates and variation in both measures. Size counts people. Observations count person-dates.

**Registered quantities.** The [analysis plan](../../design/stage-15/week16/WASH_2B.md) averages available ratings by date within each task and separately by its original codes. Standardize both measures within person. Compare the equal-person mean correlation with a random slope fitted by restricted maximum likelihood. Intervals use 2,000 whole-person draws. A sensitivity check excludes two-date contributors. Control intervals show the middle 95% of 200 synthetic panels per diagnostic, matching covariance or adding errors correlated at −.10. The sign follows the original rating codes.

face · pooled · progesterone · mean personal r: -0.0420446 [-0.0965581, 0.0126116] (363 people).

<details><summary>All 261 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| face · pooled · progesterone · mean personal r | -0.0420446 [-0.0965581, 0.0126116] | 363 people | 2177 | Descriptive |
| face · pooled · progesterone · larger absolute endpoint of r | 0.0965581 | 363 people | 2177 | Descriptive |
| face · pooled · progesterone · random slope | -0.0315934 [-0.0786291, 0.0148561] | 363 people | 2177 | Descriptive |
| face · pooled · progesterone · mean personal r with at least three dates | -0.0322699 [-0.0820972, 0.0207779] | 349 people | 2149 | Descriptive |
| face · pooled · estradiol · mean personal r | -0.0260779 [-0.0793335, 0.0286633] | 363 people | 2177 | Descriptive |
| face · pooled · estradiol · random slope | -0.0134374 [-0.0632718, 0.0364393] | 363 people | 2177 | Descriptive |
| face · pooled · estradiol · mean personal r with at least three dates | -0.0156627 [-0.0675381, 0.034388] | 349 people | 2149 | Descriptive |
| face · pooled · testosterone · mean personal r | -0.0130194 [-0.0661523, 0.037677] | 363 people | 2177 | Descriptive |
| face · pooled · testosterone · random slope | -0.00678343 [-0.054393, 0.0389577] | 363 people | 2177 | Descriptive |
| face · pooled · testosterone · mean personal r with at least three dates | 0.00365029 [-0.0479517, 0.0545935] | 349 people | 2149 | Descriptive |
| face · pooled · cortisol · mean personal r | -0.0300945 [-0.0841435, 0.0246791] | 363 people | 2176 | Descriptive |
| face · pooled · cortisol · random slope | -0.0132667 [-0.0646113, 0.0352413] | 363 people | 2176 | Descriptive |
| face · pooled · cortisol · mean personal r with at least three dates | -0.0141097 [-0.0647693, 0.0378322] | 349 people | 2148 | Descriptive |
| face · health · progesterone · mean personal r | 0.00798155 [-0.0441722, 0.0595261] | 363 people | 2177 | Descriptive |
| face · health · progesterone · larger absolute endpoint of r | 0.0595261 | 363 people | 2177 | Descriptive |
| face · health · progesterone · random slope | -0.00235488 [-0.0467359, 0.0433961] | 363 people | 2177 | Descriptive |
| face · health · progesterone · mean personal r with at least three dates | 0.00257107 [-0.0452708, 0.0531298] | 349 people | 2149 | Descriptive |
| face · health · estradiol · mean personal r | -0.020427 [-0.0728588, 0.030108] | 363 people | 2177 | Descriptive |
| face · health · estradiol · random slope | -0.0160236 [-0.0641434, 0.0284976] | 363 people | 2177 | Descriptive |
| face · health · estradiol · mean personal r with at least three dates | -0.0155158 [-0.0644168, 0.0318594] | 349 people | 2149 | Descriptive |
| face · health · testosterone · mean personal r | -0.0024572 [-0.0567263, 0.0501054] | 363 people | 2177 | Descriptive |
| face · health · testosterone · random slope | 0.00645499 [-0.0403007, 0.0537454] | 363 people | 2177 | Descriptive |
| face · health · testosterone · mean personal r with at least three dates | 0.00890554 [-0.0441065, 0.0597467] | 349 people | 2149 | Descriptive |
| face · health · cortisol · mean personal r | 0.00338429 [-0.0486274, 0.0558551] | 363 people | 2176 | Descriptive |
| face · health · cortisol · random slope | 0.0143336 [-0.0349756, 0.0633913] | 363 people | 2176 | Descriptive |
| face · health · cortisol · mean personal r with at least three dates | 0.00925071 [-0.0435011, 0.0608749] | 349 people | 2148 | Descriptive |
| face · avg · progesterone · mean personal r | -0.0306231 [-0.0821181, 0.0222084] | 364 people | 2179 | Descriptive |
| face · avg · progesterone · larger absolute endpoint of r | 0.0821181 | 364 people | 2179 | Descriptive |
| face · avg · progesterone · random slope | -0.0358896 [-0.0821597, 0.0135775] | 364 people | 2179 | Descriptive |
| face · avg · progesterone · mean personal r with at least three dates | -0.0348046 [-0.0839152, 0.0129335] | 349 people | 2149 | Descriptive |
| face · avg · estradiol · mean personal r | -0.0169361 [-0.0682685, 0.0316687] | 364 people | 2179 | Descriptive |
| face · avg · estradiol · random slope | -0.012231 [-0.0599091, 0.0332111] | 364 people | 2179 | Descriptive |
| face · avg · estradiol · mean personal r with at least three dates | -0.00906808 [-0.0569775, 0.0424225] | 349 people | 2149 | Descriptive |
| face · avg · testosterone · mean personal r | 0.0118133 [-0.0413887, 0.0630021] | 364 people | 2179 | Descriptive |
| face · avg · testosterone · random slope | 0.00291818 [-0.0435789, 0.0495774] | 364 people | 2179 | Descriptive |
| face · avg · testosterone · mean personal r with at least three dates | 0.0151864 [-0.0318277, 0.0671149] | 349 people | 2149 | Descriptive |
| face · avg · cortisol · mean personal r | -0.0284841 [-0.0849077, 0.0242267] | 364 people | 2178 | Descriptive |
| face · avg · cortisol · random slope | -0.00972646 [-0.0576351, 0.0369652] | 364 people | 2178 | Descriptive |
| face · avg · cortisol · mean personal r with at least three dates | -0.00392035 [-0.0555989, 0.0499103] | 349 people | 2148 | Descriptive |
| face · sexdim · progesterone · mean personal r | -0.00533567 [-0.0572243, 0.047076] | 363 people | 2177 | Descriptive |
| face · sexdim · progesterone · larger absolute endpoint of r | 0.0572243 | 363 people | 2177 | Descriptive |
| face · sexdim · progesterone · random slope | -0.010101 [-0.056069, 0.0355501] | 363 people | 2177 | Descriptive |
| face · sexdim · progesterone · mean personal r with at least three dates | -0.0112804 [-0.0602526, 0.0402422] | 349 people | 2149 | Descriptive |
| face · sexdim · estradiol · mean personal r | 0.0113188 [-0.0431278, 0.0650485] | 363 people | 2177 | Descriptive |
| face · sexdim · estradiol · random slope | 0.0119322 [-0.0372928, 0.0602365] | 363 people | 2177 | Descriptive |
| face · sexdim · estradiol · mean personal r with at least three dates | 0.00604221 [-0.0438385, 0.0572121] | 349 people | 2149 | Descriptive |
| face · sexdim · testosterone · mean personal r | 0.0128129 [-0.0415483, 0.0660006] | 363 people | 2177 | Descriptive |
| face · sexdim · testosterone · random slope | 0.00274155 [-0.0442773, 0.0487035] | 363 people | 2177 | Descriptive |
| face · sexdim · testosterone · mean personal r with at least three dates | 0.0133269 [-0.0378207, 0.0636665] | 349 people | 2149 | Descriptive |
| face · sexdim · cortisol · mean personal r | -0.0431363 [-0.0939678, 0.0124736] | 363 people | 2176 | Descriptive |
| face · sexdim · cortisol · random slope | -0.0224772 [-0.0701464, 0.0261978] | 363 people | 2176 | Descriptive |
| face · sexdim · cortisol · mean personal r with at least three dates | -0.021944 [-0.0719811, 0.0306578] | 349 people | 2148 | Descriptive |
| face · sym · progesterone · mean personal r | -0.0144255 [-0.0640599, 0.0352275] | 364 people | 2179 | Descriptive |
| face · sym · progesterone · larger absolute endpoint of r | 0.0640599 | 364 people | 2179 | Descriptive |
| face · sym · progesterone · random slope | -0.00870621 [-0.0528622, 0.0368094] | 364 people | 2179 | Descriptive |
| face · sym · progesterone · mean personal r with at least three dates | -0.00644955 [-0.0533989, 0.0398226] | 349 people | 2149 | Descriptive |
| face · sym · estradiol · mean personal r | -0.0182905 [-0.0714413, 0.0359301] | 364 people | 2179 | Descriptive |
| face · sym · estradiol · random slope | -0.0127567 [-0.0617255, 0.0396928] | 364 people | 2179 | Descriptive |
| face · sym · estradiol · mean personal r with at least three dates | -0.0104807 [-0.059524, 0.0394072] | 349 people | 2149 | Descriptive |
| face · sym · testosterone · mean personal r | -0.0469989 [-0.0971374, 0.00422317] | 364 people | 2179 | Descriptive |
| face · sym · testosterone · random slope | -0.0272325 [-0.0720122, 0.0162708] | 364 people | 2179 | Descriptive |
| face · sym · testosterone · mean personal r with at least three dates | -0.0346923 [-0.0815543, 0.0142525] | 349 people | 2149 | Descriptive |
| face · sym · cortisol · mean personal r | -0.0455802 [-0.0987816, 0.00745854] | 364 people | 2178 | Descriptive |
| face · sym · cortisol · random slope | -0.0318875 [-0.0767148, 0.012545] | 364 people | 2178 | Descriptive |
| face · sym · cortisol · mean personal r with at least three dates | -0.0446739 [-0.0930034, 0.00508543] | 349 people | 2148 | Descriptive |
| disgust · pooled · progesterone · mean personal r | 0.0490372 [-0.00513481, 0.100464] | 347 people | 2070 | Descriptive |
| disgust · pooled · progesterone · larger absolute endpoint of r | 0.100464 | 347 people | 2070 | Descriptive |
| disgust · pooled · progesterone · random slope | 0.044183 [-0.00644798, 0.0901578] | 347 people | 2070 | Descriptive |
| disgust · pooled · progesterone · mean personal r with at least three dates | 0.0507937 [-0.000956938, 0.0996865] | 335 people | 2046 | Descriptive |
| disgust · pooled · estradiol · mean personal r | 0.0134974 [-0.0400181, 0.069619] | 347 people | 2070 | Descriptive |
| disgust · pooled · estradiol · random slope | 0.0189857 [-0.0309836, 0.0679767] | 347 people | 2070 | Descriptive |
| disgust · pooled · estradiol · mean personal r with at least three dates | 0.019951 [-0.0315155, 0.0713045] | 335 people | 2046 | Descriptive |
| disgust · pooled · testosterone · mean personal r | -0.00303956 [-0.0598781, 0.0522683] | 347 people | 2070 | Descriptive |
| disgust · pooled · testosterone · random slope | 0.0313324 [-0.017386, 0.0805768] | 347 people | 2070 | Descriptive |
| disgust · pooled · testosterone · mean personal r with at least three dates | 0.0267023 [-0.0244962, 0.0775658] | 335 people | 2046 | Descriptive |
| disgust · pooled · cortisol · mean personal r | -0.00789191 [-0.0642119, 0.0508386] | 347 people | 2069 | Descriptive |
| disgust · pooled · cortisol · random slope | 0.00509731 [-0.0470833, 0.0580771] | 347 people | 2069 | Descriptive |
| disgust · pooled · cortisol · mean personal r with at least three dates | 0.00973585 [-0.0454477, 0.0636955] | 335 people | 2045 | Descriptive |
| disgust · pathogen_disgust · progesterone · mean personal r | 0.0682266 [0.0152291, 0.122352] | 346 people | 2066 | Descriptive |
| disgust · pathogen_disgust · progesterone · larger absolute endpoint of r | 0.122352 | 346 people | 2066 | Descriptive |
| disgust · pathogen_disgust · progesterone · random slope | 0.0624338 [0.0133151, 0.111872] | 346 people | 2066 | Descriptive |
| disgust · pathogen_disgust · progesterone · mean personal r with at least three dates | 0.073452 [0.0223761, 0.123365] | 335 people | 2044 | Descriptive |
| disgust · pathogen_disgust · estradiol · mean personal r | 0.0210665 [-0.0308431, 0.0731847] | 346 people | 2066 | Descriptive |
| disgust · pathogen_disgust · estradiol · random slope | 0.0116821 [-0.0370459, 0.0625457] | 346 people | 2066 | Descriptive |
| disgust · pathogen_disgust · estradiol · mean personal r with at least three dates | 0.0247433 [-0.0246806, 0.0760288] | 335 people | 2044 | Descriptive |
| disgust · pathogen_disgust · testosterone · mean personal r | 0.00956364 [-0.0498825, 0.0643835] | 346 people | 2066 | Descriptive |
| disgust · pathogen_disgust · testosterone · random slope | 0.0215665 [-0.0304731, 0.0711416] | 346 people | 2066 | Descriptive |
| disgust · pathogen_disgust · testosterone · mean personal r with at least three dates | 0.024803 [-0.0281368, 0.0793408] | 335 people | 2044 | Descriptive |
| disgust · pathogen_disgust · cortisol · mean personal r | 0.0223737 [-0.0352828, 0.0787879] | 346 people | 2065 | Descriptive |
| disgust · pathogen_disgust · cortisol · random slope | 0.0222337 [-0.0298814, 0.0743725] | 346 people | 2065 | Descriptive |
| disgust · pathogen_disgust · cortisol · mean personal r with at least three dates | 0.0320636 [-0.024359, 0.0906364] | 335 people | 2043 | Descriptive |
| disgust · moral_disgust · progesterone · mean personal r | 0.0216693 [-0.0341595, 0.0779711] | 346 people | 2059 | Descriptive |
| disgust · moral_disgust · progesterone · larger absolute endpoint of r | 0.0779711 | 346 people | 2059 | Descriptive |
| disgust · moral_disgust · progesterone · random slope | 0.0113532 [-0.0420186, 0.0651279] | 346 people | 2059 | Descriptive |
| disgust · moral_disgust · progesterone · mean personal r with at least three dates | 0.0104718 [-0.0400824, 0.0631208] | 334 people | 2035 | Descriptive |
| disgust · moral_disgust · estradiol · mean personal r | 0.00461416 [-0.050129, 0.055775] | 346 people | 2059 | Descriptive |
| disgust · moral_disgust · estradiol · random slope | 0.00364112 [-0.0481573, 0.0540943] | 346 people | 2059 | Descriptive |
| disgust · moral_disgust · estradiol · mean personal r with at least three dates | -0.00120808 [-0.0513946, 0.0494897] | 334 people | 2035 | Descriptive |
| disgust · moral_disgust · testosterone · mean personal r | 0.0126615 [-0.0421215, 0.0669368] | 346 people | 2059 | Descriptive |
| disgust · moral_disgust · testosterone · random slope | 0.0249782 [-0.0266343, 0.0756398] | 346 people | 2059 | Descriptive |
| disgust · moral_disgust · testosterone · mean personal r with at least three dates | 0.0191045 [-0.0295015, 0.0718738] | 334 people | 2035 | Descriptive |
| disgust · moral_disgust · cortisol · mean personal r | -0.0265191 [-0.0794494, 0.028996] | 346 people | 2058 | Descriptive |
| disgust · moral_disgust · cortisol · random slope | -0.0151584 [-0.0667644, 0.0401417] | 346 people | 2058 | Descriptive |
| disgust · moral_disgust · cortisol · mean personal r with at least three dates | -0.00950783 [-0.0625262, 0.0446871] | 334 people | 2034 | Descriptive |
| disgust · sexual_disgust · progesterone · mean personal r | 0.061571 [0.00786766, 0.115017] | 345 people | 2044 | Descriptive |
| disgust · sexual_disgust · progesterone · larger absolute endpoint of r | 0.115017 | 345 people | 2044 | Descriptive |
| disgust · sexual_disgust · progesterone · random slope | 0.043694 [-0.00417824, 0.0915593] | 345 people | 2044 | Descriptive |
| disgust · sexual_disgust · progesterone · mean personal r with at least three dates | 0.0517778 [0.00102102, 0.102803] | 333 people | 2020 | Descriptive |
| disgust · sexual_disgust · estradiol · mean personal r | 0.000752461 [-0.0538623, 0.0567517] | 345 people | 2044 | Descriptive |
| disgust · sexual_disgust · estradiol · random slope | 0.0158281 [-0.0352677, 0.0679846] | 345 people | 2044 | Descriptive |
| disgust · sexual_disgust · estradiol · mean personal r with at least three dates | 0.00678558 [-0.045082, 0.0553996] | 333 people | 2020 | Descriptive |
| disgust · sexual_disgust · testosterone · mean personal r | 0.0204597 [-0.0376802, 0.0745859] | 345 people | 2044 | Descriptive |
| disgust · sexual_disgust · testosterone · random slope | 0.0419022 [-0.0107218, 0.0919072] | 345 people | 2044 | Descriptive |
| disgust · sexual_disgust · testosterone · mean personal r with at least three dates | 0.027203 [-0.0281431, 0.0798297] | 333 people | 2020 | Descriptive |
| disgust · sexual_disgust · cortisol · mean personal r | 0.026336 [-0.0287816, 0.0821317] | 345 people | 2043 | Descriptive |
| disgust · sexual_disgust · cortisol · random slope | 0.0351306 [-0.0146573, 0.0863748] | 345 people | 2043 | Descriptive |
| disgust · sexual_disgust · cortisol · mean personal r with at least three dates | 0.033291 [-0.0196021, 0.0854159] | 333 people | 2019 | Descriptive |
| face · pooled · progesterone · matched Gaussian · mean personal r | -0.0286416 [-0.0812815, 0.0193177] | 363 people | 2177 | Control |
| face · pooled · progesterone · matched Gaussian · random slope | -0.0296971 [-0.0726161, 0.0125258] | 363 people | 2177 | Control |
| face · pooled · progesterone · correlated error · mean personal r | -0.0443463 [-0.0610263, -0.0277223] | 363 people | 2177 | Control |
| face · pooled · progesterone · correlated error · random slope | -0.0345871 [-0.0527539, -0.0157309] | 363 people | 2177 | Control |
| face · pooled · estradiol · matched Gaussian · mean personal r | -0.0122212 [-0.0601847, 0.0420866] | 363 people | 2177 | Control |
| face · pooled · estradiol · matched Gaussian · random slope | -0.0114487 [-0.0545457, 0.0376667] | 363 people | 2177 | Control |
| face · pooled · estradiol · correlated error · mean personal r | -0.0301442 [-0.0449879, -0.0128296] | 363 people | 2177 | Control |
| face · pooled · estradiol · correlated error · random slope | -0.0182843 [-0.0330667, -0.00101793] | 363 people | 2177 | Control |
| face · pooled · testosterone · matched Gaussian · mean personal r | -0.00661015 [-0.04873, 0.0382016] | 363 people | 2177 | Control |
| face · pooled · testosterone · matched Gaussian · random slope | -0.00659837 [-0.0502943, 0.0334691] | 363 people | 2177 | Control |
| face · pooled · testosterone · correlated error · mean personal r | -0.0175481 [-0.0357194, 0.000885254] | 363 people | 2177 | Control |
| face · pooled · testosterone · correlated error · random slope | -0.01163 [-0.0281155, 0.00694386] | 363 people | 2177 | Control |
| face · pooled · cortisol · matched Gaussian · mean personal r | -0.011168 [-0.0584136, 0.0388056] | 363 people | 2176 | Control |
| face · pooled · cortisol · matched Gaussian · random slope | -0.0111593 [-0.0536951, 0.0384319] | 363 people | 2176 | Control |
| face · pooled · cortisol · correlated error · mean personal r | -0.0340007 [-0.0527666, -0.0178711] | 363 people | 2176 | Control |
| face · pooled · cortisol · correlated error · random slope | -0.01791 [-0.0365676, -0.00197469] | 363 people | 2176 | Control |
| face · health · progesterone · matched Gaussian · mean personal r | -0.00218571 [-0.0505805, 0.0527799] | 363 people | 2177 | Control |
| face · health · progesterone · matched Gaussian · random slope | -0.00134918 [-0.0528853, 0.0435951] | 363 people | 2177 | Control |
| face · health · progesterone · correlated error · mean personal r | 0.00311376 [-0.0151593, 0.0188353] | 363 people | 2177 | Control |
| face · health · progesterone · correlated error · random slope | -0.0076832 [-0.0263473, 0.00793104] | 363 people | 2177 | Control |
| face · health · estradiol · matched Gaussian · mean personal r | -0.0140648 [-0.0616695, 0.0347271] | 363 people | 2177 | Control |
| face · health · estradiol · matched Gaussian · random slope | -0.0141761 [-0.0600439, 0.0302823] | 363 people | 2177 | Control |
| face · health · estradiol · correlated error · mean personal r | -0.0240259 [-0.0412335, -0.00760502] | 363 people | 2177 | Control |
| face · health · estradiol · correlated error · random slope | -0.0200576 [-0.0355379, -0.00421511] | 363 people | 2177 | Control |
| face · health · testosterone · matched Gaussian · mean personal r | 0.00984056 [-0.046437, 0.0534308] | 363 people | 2177 | Control |
| face · health · testosterone · matched Gaussian · random slope | 0.00891633 [-0.0438499, 0.05427] | 363 people | 2177 | Control |
| face · health · testosterone · correlated error · mean personal r | -0.00853771 [-0.0278995, 0.00781222] | 363 people | 2177 | Control |
| face · health · testosterone · correlated error · random slope | -0.000711845 [-0.0215143, 0.0160996] | 363 people | 2177 | Control |
| face · health · cortisol · matched Gaussian · mean personal r | 0.012914 [-0.0338099, 0.0641154] | 363 people | 2176 | Control |
| face · health · cortisol · matched Gaussian · random slope | 0.0133243 [-0.0254985, 0.0562294] | 363 people | 2176 | Control |
| face · health · cortisol · correlated error · mean personal r | -0.00300076 [-0.0191877, 0.0138562] | 363 people | 2176 | Control |
| face · health · cortisol · correlated error · random slope | 0.00715248 [-0.00796782, 0.0242909] | 363 people | 2176 | Control |
| face · avg · progesterone · matched Gaussian · mean personal r | -0.0333335 [-0.0783764, 0.0178615] | 364 people | 2179 | Control |
| face · avg · progesterone · matched Gaussian · random slope | -0.0342339 [-0.0736345, 0.00842368] | 364 people | 2179 | Control |
| face · avg · progesterone · correlated error · mean personal r | -0.0331835 [-0.048241, -0.01436] | 364 people | 2179 | Control |
| face · avg · progesterone · correlated error · random slope | -0.0387703 [-0.0549465, -0.0211037] | 364 people | 2179 | Control |
| face · avg · estradiol · matched Gaussian · mean personal r | -0.0106709 [-0.0595479, 0.0424164] | 364 people | 2179 | Control |
| face · avg · estradiol · matched Gaussian · random slope | -0.0107743 [-0.0587764, 0.0299022] | 364 people | 2179 | Control |
| face · avg · estradiol · correlated error · mean personal r | -0.021975 [-0.0373854, -0.00834559] | 364 people | 2179 | Control |
| face · avg · estradiol · correlated error · random slope | -0.0176828 [-0.0332726, -0.00353422] | 364 people | 2179 | Control |
| face · avg · testosterone · matched Gaussian · mean personal r | 0.00147934 [-0.0504738, 0.0545401] | 364 people | 2179 | Control |
| face · avg · testosterone · matched Gaussian · random slope | 0.001294 [-0.0485041, 0.0484431] | 364 people | 2179 | Control |
| face · avg · testosterone · correlated error · mean personal r | 0.00480139 [-0.0138264, 0.0216229] | 364 people | 2179 | Control |
| face · avg · testosterone · correlated error · random slope | -0.00433733 [-0.0212903, 0.0123078] | 364 people | 2179 | Control |
| face · avg · cortisol · matched Gaussian · mean personal r | -0.00778808 [-0.0638009, 0.0381263] | 364 people | 2178 | Control |
| face · avg · cortisol · matched Gaussian · random slope | -0.00736634 [-0.0552759, 0.0394076] | 364 people | 2178 | Control |
| face · avg · cortisol · correlated error · mean personal r | -0.0336704 [-0.0515948, -0.0186492] | 364 people | 2178 | Control |
| face · avg · cortisol · correlated error · random slope | -0.0155272 [-0.0330507, -0.00053277] | 364 people | 2178 | Control |
| face · sexdim · progesterone · matched Gaussian · mean personal r | -0.00836111 [-0.0641619, 0.0367097] | 363 people | 2177 | Control |
| face · sexdim · progesterone · matched Gaussian · random slope | -0.00941573 [-0.051837, 0.034461] | 363 people | 2177 | Control |
| face · sexdim · progesterone · correlated error · mean personal r | -0.00880514 [-0.0238407, 0.00918581] | 363 people | 2177 | Control |
| face · sexdim · progesterone · correlated error · random slope | -0.0149051 [-0.0316713, 0.00434441] | 363 people | 2177 | Control |
| face · sexdim · estradiol · matched Gaussian · mean personal r | 0.0134796 [-0.0403438, 0.069644] | 363 people | 2177 | Control |
| face · sexdim · estradiol · matched Gaussian · random slope | 0.0135635 [-0.0287614, 0.0612077] | 363 people | 2177 | Control |
| face · sexdim · estradiol · correlated error · mean personal r | 0.00526242 [-0.013154, 0.0235463] | 363 people | 2177 | Control |
| face · sexdim · estradiol · correlated error · random slope | 0.00482167 [-0.0127879, 0.0214205] | 363 people | 2177 | Control |
| face · sexdim · testosterone · matched Gaussian · mean personal r | 0.00116959 [-0.046087, 0.0566311] | 363 people | 2177 | Control |
| face · sexdim · testosterone · matched Gaussian · random slope | 0.0023266 [-0.0376471, 0.0437596] | 363 people | 2177 | Control |
| face · sexdim · testosterone · correlated error · mean personal r | 0.00741853 [-0.0098845, 0.0265383] | 363 people | 2177 | Control |
| face · sexdim · testosterone · correlated error · random slope | -0.00303397 [-0.0188784, 0.0157789] | 363 people | 2177 | Control |
| face · sexdim · cortisol · matched Gaussian · mean personal r | -0.0187654 [-0.0614799, 0.0260479] | 363 people | 2176 | Control |
| face · sexdim · cortisol · matched Gaussian · random slope | -0.0197628 [-0.0591764, 0.0148428] | 363 people | 2176 | Control |
| face · sexdim · cortisol · correlated error · mean personal r | -0.0476044 [-0.0664796, -0.030187] | 363 people | 2176 | Control |
| face · sexdim · cortisol · correlated error · random slope | -0.0269557 [-0.0460486, -0.0107251] | 363 people | 2176 | Control |
| face · sym · progesterone · matched Gaussian · mean personal r | -0.00582011 [-0.0515934, 0.041398] | 364 people | 2179 | Control |
| face · sym · progesterone · matched Gaussian · random slope | -0.00597353 [-0.0507275, 0.0409471] | 364 people | 2179 | Control |
| face · sym · progesterone · correlated error · mean personal r | -0.0179613 [-0.0323259, -0.00352635] | 364 people | 2179 | Control |
| face · sym · progesterone · correlated error · random slope | -0.0128166 [-0.0266248, 0.00158578] | 364 people | 2179 | Control |
| face · sym · estradiol · matched Gaussian · mean personal r | -0.00862432 [-0.0678632, 0.0348146] | 364 people | 2179 | Control |
| face · sym · estradiol · matched Gaussian · random slope | -0.0104462 [-0.0549754, 0.0280587] | 364 people | 2179 | Control |
| face · sym · estradiol · correlated error · mean personal r | -0.0233764 [-0.0414959, -0.00817739] | 364 people | 2179 | Control |
| face · sym · estradiol · correlated error · random slope | -0.0184712 [-0.0359269, -0.0024695] | 364 people | 2179 | Control |
| face · sym · testosterone · matched Gaussian · mean personal r | -0.0274881 [-0.0720543, 0.0229593] | 364 people | 2179 | Control |
| face · sym · testosterone · matched Gaussian · random slope | -0.0258003 [-0.0731807, 0.0173486] | 364 people | 2179 | Control |
| face · sym · testosterone · correlated error · mean personal r | -0.0492026 [-0.067296, -0.0333857] | 364 people | 2179 | Control |
| face · sym · testosterone · correlated error · random slope | -0.0303497 [-0.0463672, -0.01399] | 364 people | 2179 | Control |
| face · sym · cortisol · matched Gaussian · mean personal r | -0.0282278 [-0.0735286, 0.0205712] | 364 people | 2178 | Control |
| face · sym · cortisol · matched Gaussian · random slope | -0.0292535 [-0.0696103, 0.0124998] | 364 people | 2178 | Control |
| face · sym · cortisol · correlated error · mean personal r | -0.0493343 [-0.0649658, -0.0350815] | 364 people | 2178 | Control |
| face · sym · cortisol · correlated error · random slope | -0.0366429 [-0.0527209, -0.0207897] | 364 people | 2178 | Control |
| disgust · pooled · progesterone · matched Gaussian · mean personal r | 0.0372741 [-0.00698817, 0.0856898] | 347 people | 2070 | Control |
| disgust · pooled · progesterone · matched Gaussian · random slope | 0.0397069 [-0.00106285, 0.0888549] | 347 people | 2070 | Control |
| disgust · pooled · progesterone · correlated error · mean personal r | 0.0414581 [0.0248491, 0.0599526] | 347 people | 2070 | Control |
| disgust · pooled · progesterone · correlated error · random slope | 0.0362187 [0.0211878, 0.0537068] | 347 people | 2070 | Control |
| disgust · pooled · estradiol · matched Gaussian · mean personal r | 0.0186531 [-0.0283624, 0.0683676] | 347 people | 2070 | Control |
| disgust · pooled · estradiol · matched Gaussian · random slope | 0.0180206 [-0.0311119, 0.0621847] | 347 people | 2070 | Control |
| disgust · pooled · estradiol · correlated error · mean personal r | 0.00668433 [-0.0104524, 0.0218836] | 347 people | 2070 | Control |
| disgust · pooled · estradiol · correlated error · random slope | 0.011428 [-0.005656, 0.0263388] | 347 people | 2070 | Control |
| disgust · pooled · testosterone · matched Gaussian · mean personal r | 0.0280384 [-0.0163653, 0.076125] | 347 people | 2070 | Control |
| disgust · pooled · testosterone · matched Gaussian · random slope | 0.0292982 [-0.0112624, 0.0775099] | 347 people | 2070 | Control |
| disgust · pooled · testosterone · correlated error · mean personal r | -0.0113991 [-0.0284362, 0.00519236] | 347 people | 2070 | Control |
| disgust · pooled · testosterone · correlated error · random slope | 0.0215633 [0.00390668, 0.0367171] | 347 people | 2070 | Control |
| disgust · pooled · cortisol · matched Gaussian · mean personal r | 0.00480771 [-0.0474722, 0.0586127] | 347 people | 2069 | Control |
| disgust · pooled · cortisol · matched Gaussian · random slope | 0.00444756 [-0.0388712, 0.0505616] | 347 people | 2069 | Control |
| disgust · pooled · cortisol · correlated error · mean personal r | -0.013588 [-0.0317556, 0.00154928] | 347 people | 2069 | Control |
| disgust · pooled · cortisol · correlated error · random slope | -0.00101368 [-0.0207542, 0.0144237] | 347 people | 2069 | Control |
| disgust · pathogen_disgust · progesterone · matched Gaussian · mean personal r | 0.0521356 [0.00117599, 0.110948] | 346 people | 2066 | Control |
| disgust · pathogen_disgust · progesterone · matched Gaussian · random slope | 0.053934 [0.00495253, 0.107293] | 346 people | 2066 | Control |
| disgust · pathogen_disgust · progesterone · correlated error · mean personal r | 0.0587467 [0.0419066, 0.0739002] | 346 people | 2066 | Control |
| disgust · pathogen_disgust · progesterone · correlated error · random slope | 0.0526897 [0.0371138, 0.0685007] | 346 people | 2066 | Control |
| disgust · pathogen_disgust · estradiol · matched Gaussian · mean personal r | 0.00900229 [-0.0480546, 0.0707572] | 346 people | 2066 | Control |
| disgust · pathogen_disgust · estradiol · matched Gaussian · random slope | 0.01005 [-0.0414174, 0.0592893] | 346 people | 2066 | Control |
| disgust · pathogen_disgust · estradiol · correlated error · mean personal r | 0.0156341 [-0.00464188, 0.0325276] | 346 people | 2066 | Control |
| disgust · pathogen_disgust · estradiol · correlated error · random slope | 0.00640047 [-0.0125703, 0.0250224] | 346 people | 2066 | Control |
| disgust · pathogen_disgust · testosterone · matched Gaussian · mean personal r | 0.0179816 [-0.0393184, 0.0753715] | 346 people | 2066 | Control |
| disgust · pathogen_disgust · testosterone · matched Gaussian · random slope | 0.0186398 [-0.0234985, 0.066125] | 346 people | 2066 | Control |
| disgust · pathogen_disgust · testosterone · correlated error · mean personal r | 0.00458031 [-0.011656, 0.0230797] | 346 people | 2066 | Control |
| disgust · pathogen_disgust · testosterone · correlated error · random slope | 0.0157716 [-0.00111485, 0.0329356] | 346 people | 2066 | Control |
| disgust · pathogen_disgust · cortisol · matched Gaussian · mean personal r | 0.0209632 [-0.0295909, 0.0735128] | 346 people | 2065 | Control |
| disgust · pathogen_disgust · cortisol · matched Gaussian · random slope | 0.0211154 [-0.0251688, 0.0669705] | 346 people | 2065 | Control |
| disgust · pathogen_disgust · cortisol · correlated error · mean personal r | 0.0162127 [-0.00246288, 0.037546] | 346 people | 2065 | Control |
| disgust · pathogen_disgust · cortisol · correlated error · random slope | 0.0160881 [-0.00116199, 0.037617] | 346 people | 2065 | Control |
| disgust · moral_disgust · progesterone · matched Gaussian · mean personal r | 0.00978706 [-0.0367115, 0.0575607] | 346 people | 2059 | Control |
| disgust · moral_disgust · progesterone · matched Gaussian · random slope | 0.0100497 [-0.0285838, 0.0542008] | 346 people | 2059 | Control |
| disgust · moral_disgust · progesterone · correlated error · mean personal r | 0.0167702 [-0.00225983, 0.0347218] | 346 people | 2059 | Control |
| disgust · moral_disgust · progesterone · correlated error · random slope | 0.00587188 [-0.0129142, 0.0234177] | 346 people | 2059 | Control |
| disgust · moral_disgust · estradiol · matched Gaussian · mean personal r | 0.00341879 [-0.0494852, 0.0562214] | 346 people | 2059 | Control |
| disgust · moral_disgust · estradiol · matched Gaussian · random slope | 0.00405794 [-0.0491991, 0.0481431] | 346 people | 2059 | Control |
| disgust · moral_disgust · estradiol · correlated error · mean personal r | 0.000380621 [-0.0168659, 0.0173542] | 346 people | 2059 | Control |
| disgust · moral_disgust · estradiol · correlated error · random slope | -0.00138691 [-0.0170491, 0.0151283] | 346 people | 2059 | Control |
| disgust · moral_disgust · testosterone · matched Gaussian · mean personal r | 0.0227468 [-0.0386079, 0.072856] | 346 people | 2059 | Control |
| disgust · moral_disgust · testosterone · matched Gaussian · random slope | 0.0224707 [-0.0259608, 0.071361] | 346 people | 2059 | Control |
| disgust · moral_disgust · testosterone · correlated error · mean personal r | 0.005198 [-0.0118854, 0.0215118] | 346 people | 2059 | Control |
| disgust · moral_disgust · testosterone · correlated error · random slope | 0.0168452 [-0.00050796, 0.0320463] | 346 people | 2059 | Control |
| disgust · moral_disgust · cortisol · matched Gaussian · mean personal r | -0.0125707 [-0.0642366, 0.0403911] | 346 people | 2058 | Control |
| disgust · moral_disgust · cortisol · matched Gaussian · random slope | -0.0136017 [-0.0594584, 0.0360258] | 346 people | 2058 | Control |
| disgust · moral_disgust · cortisol · correlated error · mean personal r | -0.0320422 [-0.0486119, -0.0150943] | 346 people | 2058 | Control |
| disgust · moral_disgust · cortisol · correlated error · random slope | -0.0208091 [-0.0387952, -0.00608303] | 346 people | 2058 | Control |
| disgust · sexual_disgust · progesterone · matched Gaussian · mean personal r | 0.0345473 [-0.0155835, 0.0850724] | 345 people | 2044 | Control |
| disgust · sexual_disgust · progesterone · matched Gaussian · random slope | 0.0355694 [-0.0126376, 0.0807206] | 345 people | 2044 | Control |
| disgust · sexual_disgust · progesterone · correlated error · mean personal r | 0.0516274 [0.0331862, 0.0723636] | 345 people | 2044 | Control |
| disgust · sexual_disgust · progesterone · correlated error · random slope | 0.0339249 [0.0174783, 0.0532814] | 345 people | 2044 | Control |
| disgust · sexual_disgust · estradiol · matched Gaussian · mean personal r | 0.0171538 [-0.0378478, 0.0664731] | 345 people | 2044 | Control |
| disgust · sexual_disgust · estradiol · matched Gaussian · random slope | 0.0167252 [-0.0293541, 0.0736983] | 345 people | 2044 | Control |
| disgust · sexual_disgust · estradiol · correlated error · mean personal r | -0.00500685 [-0.019431, 0.0174161] | 345 people | 2044 | Control |
| disgust · sexual_disgust · estradiol · correlated error · random slope | 0.00924139 [-0.00504995, 0.0306943] | 345 people | 2044 | Control |
| disgust · sexual_disgust · testosterone · matched Gaussian · mean personal r | 0.0406315 [-0.0140536, 0.102371] | 345 people | 2044 | Control |
| disgust · sexual_disgust · testosterone · matched Gaussian · random slope | 0.0403305 [-0.00893718, 0.0931059] | 345 people | 2044 | Control |
| disgust · sexual_disgust · testosterone · correlated error · mean personal r | 0.0125213 [-0.00325309, 0.0282429] | 345 people | 2044 | Control |
| disgust · sexual_disgust · testosterone · correlated error · random slope | 0.0324905 [0.0142278, 0.0498397] | 345 people | 2044 | Control |
| disgust · sexual_disgust · cortisol · matched Gaussian · mean personal r | 0.0330202 [-0.0202365, 0.0833647] | 345 people | 2043 | Control |
| disgust · sexual_disgust · cortisol · matched Gaussian · random slope | 0.0338635 [-0.0134438, 0.073926] | 345 people | 2043 | Control |
| disgust · sexual_disgust · cortisol · correlated error · mean personal r | 0.0193949 [0.0017776, 0.0367551] | 345 people | 2043 | Control |
| disgust · sexual_disgust · cortisol · correlated error · random slope | 0.0276762 [0.0128777, 0.0458475] | 345 people | 2043 | Control |

</details>

**Verdict — description.** Both [session shuffles](W16-WASH-2-cal.md) exceeded the allowance. Pursuit STALLED. Warrant DESCRIPTIVE ONLY. Art and ToMpathy cannot infer an endocrine mechanism or a person’s motives from these ratings.

**Limit.** Both session shuffles exceeded their false-call allowance. Concurrent ratings and hormone assays cannot establish a causal effect, a behavioral mechanism or equivalence.

**Withholding and release condition.** No person, visit key, individual assay, rating or prediction is released.

[Released table](W16-WASH-2b.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/WASH-2b.json)
