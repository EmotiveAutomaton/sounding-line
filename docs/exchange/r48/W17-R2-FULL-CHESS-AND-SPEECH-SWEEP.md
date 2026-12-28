# W17-R2-FULL-CHESS-AND-SPEECH-SWEEP · How much of the chess and speech archives supports the registered measurements?

**Registered prediction.** Two independent game header readers should agree exactly. Every microphone and recording pair should be accounted for once, including unusable signals.

**Source and sample.** Class P. Lichess rated standard games for May and June 2017 (CC0), ICSI Meeting Corpus close-talk audio (CC BY 4.0) and Meta Seamless Interaction naturalistic audio and activity labels (CC BY-NC 4.0, noncommercial research). The two chess archives contain 23,206,519 games. The speech inventory comprises 624 channels in 75 meetings and 46,810 two-sided recordings. Accounts, channels and recordings can recur. The inventories do not identify a count of distinct people.

**Registered quantities.** We counted accounts with two appearances or more across the two months. Time bands use initial seconds plus 40 increments, with boundaries at 180, 480 and 1,500 seconds. Accounts can appear in multiple bands. Only linked ICSI tracks support turn attribution. We excluded redactions and used separate recording diagnostics for the other channels. We removed competing speech from linked turns. We measured 40 ms frames every 10 ms at 8 kHz. F1 to F3 are means over frames with three accepted order-10 linear prediction poles. The slope uses 200 to 3,500 Hz. Each Haar energy sums squared detail coefficients of log power over uninterrupted runs. These are finite archive totals and frame summaries. No sampling interval, null band or directional outcome test was registered for them.

Accounts playing at least twice: 264804 (296647 accounts).

<details><summary>All 94 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Accounts playing at least twice | 264804 | 296647 accounts | — | Support |
| Repeat accounts active in both months | 153496 | 264804 repeat accounts | — | Support |
| Games read across May and June | 2.32065e+07 | 2 months | — | Support |
| Distinct accounts | 296647 | 46413038 player slots | — | Support |
| May games | 1.16939e+07 | 23206519 games | — | Support |
| May unidentified appearances | 0 | 23387838 player slots | — | Support |
| May games, bullet | 3.32152e+06 | 11693919 games | — | Support |
| May games, blitz | 5.52522e+06 | 11693919 games | — | Support |
| May games, rapid | 2.60126e+06 | 11693919 games | — | Support |
| May games, classical | 204139 | 11693919 games | — | Support |
| May games, unknown | 41779 | 11693919 games | — | Support |
| June games | 1.15126e+07 | 23206519 games | — | Support |
| June unidentified appearances | 0 | 23025200 player slots | — | Support |
| June games, bullet | 3.37269e+06 | 11512600 games | — | Support |
| June games, blitz | 5.46034e+06 | 11512600 games | — | Support |
| June games, rapid | 2.45187e+06 | 11512600 games | — | Support |
| June games, classical | 190343 | 11512600 games | — | Support |
| June games, unknown | 37364 | 11512600 games | — | Support |
| Bullet at least once among repeat accounts | 96054 | 264804 repeat accounts | — | Support |
| Bullet at least twice | 78112 | 264804 repeat accounts | — | Support |
| Bullet appearances by repeat accounts | 1.33837e+07 | 13388422 player slots | — | Support |
| Blitz at least once among repeat accounts | 177823 | 264804 repeat accounts | — | Support |
| Blitz at least twice | 162797 | 264804 repeat accounts | — | Support |
| Blitz appearances by repeat accounts | 2.19616e+07 | 21971108 player slots | — | Support |
| Rapid at least once among repeat accounts | 154395 | 264804 repeat accounts | — | Support |
| Rapid at least twice | 140073 | 264804 repeat accounts | — | Support |
| Rapid appearances by repeat accounts | 1.00949e+07 | 10106258 player slots | — | Support |
| Classical at least once among repeat accounts | 57208 | 264804 repeat accounts | — | Support |
| Classical at least twice | 41386 | 264804 repeat accounts | — | Support |
| Classical appearances by repeat accounts | 785650 | 788964 player slots | — | Support |
| Unknown at least once among repeat accounts | 19507 | 264804 repeat accounts | — | Support |
| Unknown at least twice | 13414 | 264804 repeat accounts | — | Support |
| Unknown appearances by repeat accounts | 155306 | 158286 player slots | — | Support |
| ICSI meetings with linked turns | 54 | 75 meetings | — | Support |
| ICSI linked turns · channels | 333 | 624 channels | — | Support |
| ICSI linked turns · source intervals | 8007 | 333 channels | — | Support |
| ICSI linked turns · intervals with active frames | 6510 | 333 channels | — | Support |
| ICSI linked turns · candidate frames | 799169 | 333 channels | — | Support |
| ICSI linked turns · active frames | 740020 | 333 channels | — | Support |
| ICSI linked turns · frames with three accepted poles | 695267 | 333 channels | — | Support |
| ICSI linked turns · mean F1 in Hz | 517.142 | 695267 accepted frames | — | Descriptive |
| ICSI linked turns · mean F2 in Hz | 1585.53 | 695267 accepted frames | — | Descriptive |
| ICSI linked turns · mean F3 in Hz | 2502.39 | 695267 accepted frames | — | Descriptive |
| ICSI linked turns · mean negative slope in dB/octave | 6.6917 | 740020 active frames | — | Descriptive |
| ICSI linked turns · level 1 total detail energy in dB² | 1.47268e+06 | 366776 coefficients | — | Descriptive |
| ICSI linked turns · level 2 total detail energy in dB² | 3.81737e+06 | 180282 coefficients | — | Descriptive |
| ICSI linked turns · level 3 total detail energy in dB² | 8.49734e+06 | 87052 coefficients | — | Descriptive |
| ICSI linked turns · level 4 total detail energy in dB² | 1.18681e+07 | 40731 coefficients | — | Descriptive |
| ICSI unresolved tracks · channels | 135 | 624 channels | — | Support |
| ICSI unresolved tracks · source intervals | 135 | 135 channels | — | Support |
| ICSI unresolved tracks · intervals with active frames | 135 | 135 channels | — | Support |
| ICSI unresolved tracks · candidate frames | 5.16544e+07 | 135 channels | — | Support |
| ICSI unresolved tracks · active frames | 2.4505e+07 | 135 channels | — | Support |
| ICSI unresolved tracks · frames with three accepted poles | 2.18613e+07 | 135 channels | — | Support |
| ICSI unresolved tracks · mean F1 in Hz | 538.951 | 21861282 accepted frames | — | Descriptive |
| ICSI unresolved tracks · mean F2 in Hz | 1573.71 | 21861282 accepted frames | — | Descriptive |
| ICSI unresolved tracks · mean F3 in Hz | 2524.01 | 21861282 accepted frames | — | Descriptive |
| ICSI unresolved tracks · mean negative slope in dB/octave | 7.16586 | 24504961 active frames | — | Descriptive |
| ICSI unresolved tracks · level 1 total detail energy in dB² | 2.18713e+07 | 12036633 coefficients | — | Descriptive |
| ICSI unresolved tracks · level 2 total detail energy in dB² | 5.35183e+07 | 5820000 coefficients | — | Descriptive |
| ICSI unresolved tracks · level 3 total detail energy in dB² | 1.10393e+08 | 2715983 coefficients | — | Descriptive |
| ICSI unresolved tracks · level 4 total detail energy in dB² | 1.51391e+08 | 1209054 coefficients | — | Descriptive |
| ICSI unassigned tracks · channels | 156 | 624 channels | — | Support |
| ICSI unassigned tracks · source intervals | 156 | 156 channels | — | Support |
| ICSI unassigned tracks · intervals with active frames | 156 | 156 channels | — | Support |
| ICSI unassigned tracks · candidate frames | 5.38394e+07 | 156 channels | — | Support |
| ICSI unassigned tracks · active frames | 5.36209e+07 | 156 channels | — | Support |
| ICSI unassigned tracks · frames with three accepted poles | 4.5888e+07 | 156 channels | — | Support |
| ICSI unassigned tracks · mean F1 in Hz | 535.677 | 45887958 accepted frames | — | Descriptive |
| ICSI unassigned tracks · mean F2 in Hz | 1572.8 | 45887958 accepted frames | — | Descriptive |
| ICSI unassigned tracks · mean F3 in Hz | 2536.84 | 45887958 accepted frames | — | Descriptive |
| ICSI unassigned tracks · mean negative slope in dB/octave | 7.121 | 53620854 active frames | — | Descriptive |
| ICSI unassigned tracks · level 1 total detail energy in dB² | 2.14139e+07 | 26804462 coefficients | — | Descriptive |
| ICSI unassigned tracks · level 2 total detail energy in dB² | 4.66509e+07 | 13396686 coefficients | — | Descriptive |
| ICSI unassigned tracks · level 3 total detail energy in dB² | 9.27361e+07 | 6692578 coefficients | — | Descriptive |
| ICSI unassigned tracks · level 4 total detail energy in dB² | 1.33749e+08 | 3341077 coefficients | — | Descriptive |
| Seamless · channels with supported pairs | 89502 | 93620 channels | — | Support |
| Seamless · empty channels | 480 | 93620 channels | — | Support |
| Seamless · channels without activity labels | 3218 | 93620 channels | — | Support |
| Seamless · pairs without usable turns or support | 2059 | 46810 pairs | — | Support |
| Seamless · pairs excluded for incompatible clocks | 0 | 46810 pairs | — | Support |
| Seamless paired turns · source intervals | 3.89138e+06 | 89502 channels | — | Support |
| Seamless paired turns · intervals with active frames | 3.57439e+06 | 89502 channels | — | Support |
| Seamless paired turns · candidate frames | 6.02269e+08 | 89502 channels | — | Support |
| Seamless paired turns · active frames | 5.91701e+08 | 89502 channels | — | Support |
| Seamless paired turns · frames with three accepted poles | 5.62342e+08 | 89502 channels | — | Support |
| Seamless paired turns · mean F1 in Hz | 534.251 | 562342123 accepted frames | — | Descriptive |
| Seamless paired turns · mean F2 in Hz | 1469.95 | 562342123 accepted frames | — | Descriptive |
| Seamless paired turns · mean F3 in Hz | 2426.79 | 562342123 accepted frames | — | Descriptive |
| Seamless paired turns · mean negative slope in dB/octave | 8.04591 | 591701240 active frames | — | Descriptive |
| Seamless paired turns · level 1 total detail energy in dB² | 1.02156e+09 | 294580832 coefficients | — | Descriptive |
| Seamless paired turns · level 2 total detail energy in dB² | 2.82827e+09 | 146064789 coefficients | — | Descriptive |
| Seamless paired turns · level 3 total detail energy in dB² | 6.85321e+09 | 71795305 coefficients | — | Descriptive |
| Seamless paired turns · level 4 total detail energy in dB² | 1.12701e+10 | 34573602 coefficients | — | Descriptive |

</details>

**Verdict — coverage verified.** Both readers found 264,804 repeat accounts. Of those, 153,496 appeared in both months. Only 333 channels in 54 meetings supported linked turns. Of 46,810 pairs, 44,751 supported signal processing.

**Limit.** Missing game end times prevent identifying a ten-minute stop. Repeated recordings and overlapping frames preclude treating these counts as independent observations. The second speech pass verified the inventory and sums without refitting the waveforms.

**Withholding and release condition.** No registered aggregate is withheld. Source rows, keys, speech and individual profiles stay local under R48. A stopping analysis requires verified end times and a qualified control. No game outcomes were read.

[Released table](W17-R2-FULL-CHESS-AND-SPEECH-SWEEP.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK17/R2-FULL-CHESS-AND-SPEECH-SWEEP.json)
