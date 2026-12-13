The local ready list has been nonempty since 2026-12-13 01:45 UTC. 1 qualified unit awaits a start.

# Week 11 · Round 43, Block 46

The December 12 top-up and December 9 sheet share the existing ceiling of 3,700,000 CPU-seconds and eight local CPU slots. The top-up uses the workstation in Gear 2. The original diary shuffle is running. The closing table is due December 19 at 04:00 UTC.

| Pinned addition | SHA-256 |
|---|---|
| [Top-up](../design/stage-15/week11/TOPUP_2026-12-12.md) | `b5e03e6a26f1d3e0ab9a29869c49f8ac6ff145414f9d92fad897a376b09ffd63` |
| [Preflight bundle](../design/stage-15/week11/PREFLIGHT_2026-12-12_SL.zip) | `d76a920ae0dd7bf585f2704f7a7135a3e4e5dea72d4931d12be3eb670667055e` |

T20 passed five selftests. The held, rank, sort and weights simulators each reproduced their entire reference table exactly. [Qualification](r48/W11-T20-qualify.md).

## Unit roster

Snapshot 2026-12-13 02:03 UTC. Runnable means a reviewed, unstarted unit with its prerequisites met. Landed denotes a verified report or a branch closed by its cited report. Owners and outstanding checks appear on blocked lines.

4 shared reservations were active. Available memory was 48.4 GiB and commit headroom was 28.5 GiB. At this snapshot the ready units were memory: 1.

| Row | Unit | State | Evidence or owner |
|---|---|---|---|
| T20 | T20-qualify | landed | [W11-T20-qualify](r48/W11-T20-qualify.md) |
| T21 | T21-bind | landed | [W11-T21-bind](r48/W11-T21-bind.md) |
| T21 | T21-cal-0057 | landed | [W11-T21-cal-0057](r48/W11-T21-cal-0057.md) |
| T21 | T21-cal-0056 | landed | [W11-T21-cal-0056](r48/W11-T21-cal-0056.md) |
| T21 | T21-0057 | blocked | Sounding Line filing. Native completion verified. [W11-T21-0057](r48/W11-T21-0057.md) |
| T21 | T21-0056 | blocked | Sounding Line filing. Native completion verified. [W11-T21-0056](r48/W11-T21-0056.md) |
| T21 | T21-strata-0057 | blocked | Sounding Line filing. Native completion verified. [W11-T21-strata-0057](r48/W11-T21-strata-0057.md) |
| T21 | T21-feelings-list-0057 | landed | [W11-T21-feelings-list-0057](r48/W11-T21-feelings-list-0057.md) |
| T21 | T21-feelings-list-0056 | landed | [W11-T21-feelings-list-0056](r48/W11-T21-feelings-list-0056.md) |
| T21 | T21-feelings-0057 | runnable | Reviewed local source and fixture. Awaits dispatch under the shared resource floors. |
| T21 | T21-feelings-0056 | blocked | Sounding Line. Required native completion: T21-cal-0056-int-enthusiastic, T21-cal-0056-int-relaxed. |
| T21 | T21-cal-0056-int-enthusiastic | running | Counted local worker in Block 46. |
| T21 | T21-cal-0056-int-proud | blocked | Sounding Line filing. Native completion verified. Report in preparation. |
| T21 | T21-cal-0056-int-relaxed | running | Counted local worker in Block 46. |
| T21 | T21-cal-0056-int-success | blocked | Sounding Line filing. Native completion verified. Report in preparation. |
| T21 | T21-cal-0057-int-enthusiastic | blocked | Sounding Line filing. Native completion verified. Report in preparation. |
| T21 | T21-cal-0057-int-proud | blocked | Sounding Line filing. Native completion verified. [W11-T21-cal-0057-int-proud](r48/W11-T21-cal-0057-int-proud.md) |
| T21 | T21-cal-0057-int-relaxed | blocked | Sounding Line filing. Native completion verified. Report in preparation. |
| T21 | T21-cal-0057-int-success | blocked | Sounding Line filing. Native completion verified. [W11-T21-cal-0057-int-success](r48/W11-T21-cal-0057-int-success.md) |
| T31 | T31-bind | landed | [W11-T31-bind](r48/W11-T31-bind.md) |
| T31 | T31-cal | landed | [W11-T31-cal](r48/W11-T31-cal.md) |
| T31 | T31-stress | blocked | Sounding Line filing. Native completion verified. [W11-T31-stress](r48/W11-T31-stress.md) |
| T31 | T31-care-child | blocked | Sounding Line filing. Native completion verified. [W11-T31-care-child](r48/W11-T31-care-child.md) |
| T31 | T31-care-adult | blocked | Sounding Line filing. Native completion verified. [W11-T31-care-adult](r48/W11-T31-care-adult.md) |
| T31 | T31-v2 | blocked | Sounding Line filing. Native completion verified. [W11-T31-v2](r48/W11-T31-v2.md) |
| T31 | T31-who | blocked | Sounding Line filing. Native completion verified. [W11-T31-who](r48/W11-T31-who.md) |
| T42 | T42-bind | landed | [W11-T42-bind](r48/W11-T42-bind.md) |
| T42 | T42-cal | landed | [W11-T42-cal](r48/W11-T42-cal.md) |
| T42 | T42-0057 | landed | [W11-T42-0057](r48/W11-T42-0057.md) |
| T42 | T42-grain | landed | [W11-T42-grain](r48/W11-T42-grain.md) |
| T23 | T23-lattice-bind | landed | [W11-T23-lattice-bind](r48/W11-T23-lattice-bind.md) |
| T23 | T23-facets-bind | landed | [W11-T23-facets-bind](r48/W11-T23-facets-bind.md) |
| T23 | T23-drift-0057 | landed | [W11-T23-drift-0057](r48/W11-T23-drift-0057.md) |
| T23 | T23-drift-0056 | landed | [W11-T23-drift-0056](r48/W11-T23-drift-0056.md) |
| T23 | T23-dial-0057 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T23 | T23-cal-0039 | landed | No direct overall good-to-bad item with five levels binds. [W11-T23-lattice-bind](r48/W11-T23-lattice-bind.md) |
| T23 | T23-drift-0039 | landed | No direct overall good-to-bad item with five levels binds. [W11-T23-lattice-bind](r48/W11-T23-lattice-bind.md) |
| T23 | T23-cal-0064 | landed | No direct overall good-to-bad item with five levels binds. [W11-T23-lattice-bind](r48/W11-T23-lattice-bind.md) |
| T23 | T23-drift-0064 | landed | No direct overall good-to-bad item with five levels binds. [W11-T23-lattice-bind](r48/W11-T23-lattice-bind.md) |
| T23 | T23-cal-0072 | landed | No direct overall good-to-bad item with five levels binds. [W11-T23-lattice-bind](r48/W11-T23-lattice-bind.md) |
| T23 | T23-drift-0072 | landed | No direct overall good-to-bad item with five levels binds. [W11-T23-lattice-bind](r48/W11-T23-lattice-bind.md) |
| T23 | T23-cal-0060 | landed | No direct overall good-to-bad item with five levels binds. [W11-T23-lattice-bind](r48/W11-T23-lattice-bind.md) |
| T23 | T23-drift-0060 | landed | No direct overall good-to-bad item with five levels binds. [W11-T23-lattice-bind](r48/W11-T23-lattice-bind.md) |
| T23 | T23-cal-0062 | landed | No direct overall good-to-bad item with five levels binds. [W11-T23-lattice-bind](r48/W11-T23-lattice-bind.md) |
| T23 | T23-drift-0062 | landed | No direct overall good-to-bad item with five levels binds. [W11-T23-lattice-bind](r48/W11-T23-lattice-bind.md) |
| T81 | T81-bind-0056 | landed | [W11-T81-bind-0056](r48/W11-T81-bind-0056.md) |
| T81 | T81-cal-0057 | landed | [W11-T81-cal-0057](r48/W11-T81-cal-0057.md) |
| T81 | T81-0057 | blocked | Sounding Line filing. Native completion verified. [W11-T81-0057](r48/W11-T81-0057.md) |
| T81 | T81-feelings-0057 | blocked | Sounding Line. Required native completion: T21-feelings-0057. |
| T81 | T81-0056 | landed | The baseline lacks the required Extraversion and Agreeableness pair. [W11-T81-bind-0056](r48/W11-T81-bind-0056.md) |
| T51 | T51-bind | landed | [W11-T51-bind](r48/W11-T51-bind.md) |
| T51 | T51-forms-cal | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T51 | T51-kernel | blocked | Archive. Only the original first study is verified. A second ordered roster is required. |
| T51 | T51-forms | blocked | Sounding Line. Each planted form must be recovered in at least 16 of 20 worlds by T51-forms-cal. |
| T71–T75 | T71-bind | landed | [W11-T71-bind](r48/W11-T71-bind.md) |
| T71–T75 | T72-cal | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T71–T75 | T72 | blocked | Sounding Line. Requires T72-cal and the reviewed empirical implementation. |
| T71–T75 | T73-cal | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T71–T75 | T73 | blocked | Sounding Line. Requires T73-cal and the reviewed empirical implementation. |
| T71–T75 | T74 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T71–T75 | T75 | blocked | Sounding Line. Requires the T72–T74 group fits and the 11-person reporting check. |
| T52 | T52-list | landed | [W11-T52-list](r48/W11-T52-list.md) |
| T52 | T52-cal-0039 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T52 | T52-0039 | blocked | Sounding Line. Requires its own source-count kernel calibration and reviewed fit. |
| T52 | T52-cal-0056 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T52 | T52-0056 | blocked | Sounding Line. Requires its own source-count kernel calibration and reviewed fit. |
| T52 | T52-cal-0060 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T52 | T52-0060 | blocked | Sounding Line. Requires its own source-count kernel calibration and reviewed fit. |
| T52 | T52-cal-0062 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T52 | T52-0062 | blocked | Sounding Line. Requires its own source-count kernel calibration and reviewed fit. |
| T52 | T52-cal-0064 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T52 | T52-0064 | blocked | Sounding Line. Requires its own source-count kernel calibration and reviewed fit. |
| T52 | T52-cal-0072 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T52 | T52-0072 | blocked | Sounding Line. Requires its own source-count kernel calibration and reviewed fit. |
| T91 | T91-bind | landed | [W11-T91-bind](r48/W11-T91-bind.md) |
| T91 | T91-cal-0057 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T91 | T91-cal-0056 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T91 | T91-rank-0057 | blocked | Sounding Line. Requires a rank calibration and frozen feature/feeling order for this diary. |
| T91 | T91-rank-0056 | blocked | Sounding Line. Requires a rank calibration and frozen feature/feeling order for this diary. |
| T91 | T91-cond-0057 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T22 | T22-0057 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T22 | T22-0056 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| T43 | T43-bind | landed | [W11-T43-bind](r48/W11-T43-bind.md) |
| T92 | T92-export | landed | [W11-T92-export](r48/W11-T92-export.md) |
| T92 | T92-meter | blocked | ToMpathy. The blind 616-event reader input was verified locally. Its keyed eight-field G62 output is due. |
| TAUD | TAUD-class | landed | [W11-TAUD-class](r48/W11-TAUD-class.md) |
| TAUD · D | TAUD-SL-D11 | landed | [W11-TAUD-SL-D11](r48/W11-TAUD-SL-D11.md) |
| TAUD · B | TAUD-SL-D12-accept | landed | [W11-TAUD-SL-D12-accept](r48/W11-TAUD-SL-D12-accept.md) |
| TAUD · B | TAUD-SL-D17 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · C | TAUD-SL-D20 | blocked | ToMpathy. The reader must supply pleasantness for this specific source. |
| TAUD · B | TAUD-SL-D29 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · D | TAUD-SL-D33 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · D | TAUD-SL-D38 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · D | TAUD-SL-EV1 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · C | TAUD-SL-EV2 | blocked | ToMpathy. The reader must supply pleasantness for this specific source. |
| TAUD · B | TAUD-SL-PMAP-rhythm | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · D | TAUD-SL-V2 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · C | TAUD-SL-WA0-h1 | blocked | ToMpathy. The reader must supply pleasantness for this specific source. |
| TAUD · B | TAUD-SL-CA5 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · B | TAUD-SL-CA5r | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · B | TAUD-SL-DR1-context | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · B | TAUD-SL-S4b-rel | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · D | TAUD-SL-S6 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · D | TAUD-SL-B2 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · B | TAUD-SL-IN1 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · B | TAUD-SL-SP1 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · B | TAUD-SL-SP2 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-SL-MD1 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · D | TAUD-SL-MD3 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · B | TAUD-SL-IN5 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · C | TAUD-SL-IN6-u | blocked | ToMpathy. The reader must supply pleasantness for this specific source. |
| TAUD · B | TAUD-SL-TR1 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-SL-TR1-carry | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · B | TAUD-SL-IN11 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · B | TAUD-SL-IN12 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · B | TAUD-SL-IN13A | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-SL-ES1a-0057 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-SL-ES1c-0057 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-SL-ES1e-0057 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-SL-ES1-table-0057 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-SL-ES1a-0056 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-SL-ES1c-0056 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · C | TAUD-S15-W6-LA6-COMPLETE-20261119 | blocked | ToMpathy. The reader must supply pleasantness for this specific source. |
| TAUD · A | TAUD-S15-W6-LD3-0057-20261120 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-S15-W6-LD1-0056-20261120 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-S15-W6-LB1-0060-20261120 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-S15-W6-LB3-0072-20261120 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-S15-W6-LB2-0042-20261120 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-S15-W6-LB2-0043-20261120 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · B | TAUD-S15-W6-SC2-CANDOR-20261120 | blocked | Sounding Line. Verify whether the released group tables supply this control. |
| TAUD · A | TAUD-S15-W6-LB4-0070-20261120 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-S15-W6-LB4-0076-20261120 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-S15-W6-LB6-0063-20261120 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · D | TAUD-S15-W6-KP1-COMPLETE-20261121 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-S15-W6-PRD1-20261121 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · D | TAUD-S15-W6-WLG1-20261121 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · B | TAUD-S15-W6-PST-0056-MORE-20261121 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-S15-W6-PSD1-20261122 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-S15-W7-ATL-DIARIES | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · B | TAUD-S15-W7-SLD4-ANGER-TRAITS | landed | sealed; listed only. No complete control record verified for this exact quantity. [W11-TAUD-class](r48/W11-TAUD-class.md) |
| TAUD · D | TAUD-S15-W7-LGH3-ICSI-CONTEXT | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · D | TAUD-CRV1-pitch | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · D | TAUD-GAT1 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · D | TAUD-CAD2 | blocked | Sounding Line. Verify whether the released group tables supply this control. |
| TAUD · D | TAUD-CRV1-timing | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · B | TAUD-S15-W8-SLD8-R48 | landed | sealed; listed only. No complete control record verified for this exact quantity. [W11-TAUD-class](r48/W11-TAUD-class.md) |
| TAUD · B | TAUD-S15-W8-LKG2-R48 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-S15-W8-ACC1-R48 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-S15-W8-ADP1-R48 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · D | TAUD-S15-W8-GAT3-DN | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · D | TAUD-W9-BND1-dating | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · C | TAUD-W9-TMP6r-known-roster-hundred-turns | blocked | ToMpathy. The reader must supply pleasantness for this specific source. |
| TAUD · A | TAUD-W9-INV1-own | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-W9-INV4-0057-all-prompts | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · A | TAUD-W9-SET2-phone-recovered-FM | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · D | TAUD-W9-SPD1-keyed | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · C | TAUD-W9-TOP1-registered-writers | landed | sealed; listed only. No complete control record verified for this exact quantity. [W11-TAUD-class](r48/W11-TAUD-class.md) |
| TAUD · A | TAUD-W10-LEK1-game | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| TAUD · B | TAUD-W10-TRD1-levels-routing1 | landed | complete controls; skip. W10-NUL11-TRD1-diagonal repeats the original whole-person deal 2,000 times. Baseline traits and diary ratings use different forms. [W11-TAUD-class](r48/W11-TAUD-class.md) |
| TAUD · D | TAUD-W10-OWN1-all-heldback-b2 | blocked | Sounding Line implementation. Source bindings are available. The unit still needs its registered adapter and fixture. |
| Carried | T32 | blocked | Archive. A held source must contain both future thinking and meaning for the same respondent. |
| Carried | T33 | blocked | Archive. Identify the two diaries carrying a separately scored meaning report. |
| Carried | R4 laughter types | landed | Closed at source binding. The available annotations mark speakers and boundaries, without a laughter-type label. |
| Carried | Gated editing corpus (61,504 edits) | blocked | ToMpathy. The longer local source-specific reader pass follows its listed jobs. |
| Carried | Co-writing pause and rejection markers | blocked | Archive. The marker definitions and a pleasantness word list are missing. |
| Carried | Question-site persistence | blocked | Archive. The held parse lacks reputation, acceptance and view counts. |
| Carried | Settling-point simulations | blocked | Theory and Research / curator. The proposed worlds require a simulation-repository sheet. |
| Carried | STR2 second diary, KIN1, 2.1, 2.7, 3.2, SHP5, SAD1b, NKY1b, WWR1 and FAD3 | blocked | The archive, providers and curator retain the individual source and admission dependencies named in the Round 42 roster. |

The audit ordering, measurements and control decisions for all 74 studies are in the [classification report](r48/W11-TAUD-class.md). The worksheet behind it stays local.

The watcher returns at block completion, a registered interrupt, or the six-hour deadline. Next block deadline 2026-12-13 07:49 UTC.

## December 9 sheet and carried work

# Round 42 · Week 11 return, Block 46

Week 11 opened with its own gear on December 10 at 13:09:47 UTC. The shared limit is eight CPU slots and 3,700,000 CPU-seconds. The row limits sum to 2,905,000. MNP2 and TRS1 each have three sealed calls at up to 20,000 CPU-seconds per call. Four calls were used. The Round 42 studies use CPUs. The Round 43 group branch T75 alone may read gender. SET5S may use up to 300,000 CPU-seconds in a spare slot. The [Week 10 closing table](WEEK10_CLOSING_TABLE.md) accounts for 165 reports, 166 settled reservations and the withdrawal of the old CAL1 short-diary simulators.

| Pinned input | SHA-256 |
|---|---|
| [Round 42 sheet](../design/stage-15/week11/SHEET_2026-12-09.md) | `5efa2b99b7cf70d2fdcab69024eea111b21295e350d923ebd27919a0df3ef3b4` |
| [Round 42 preflight bundle](../design/stage-15/week11/PREFLIGHT_2026-12-09_SL.zip) | `00dba74c62c2795369c0ddedaa37d45e97855f92ad9655bf1abb5afb1429fc1f` |

The current-sheet line in AGENTS.md reads as follows.

**Current sheet: Week 11, `docs/design/stage-15/week11/SHEET_2026-12-09.md` (Round 42) and `docs/design/stage-15/week11/TOPUP_2026-12-12.md` (Round 43, amendments HJ to HM). Wake when the listed block finishes, at six hours, or at a registered interrupt.**

## Operator qualification

replay on python 3.13.2, numpy 2.4.6, scipy 1.17.1.

| Supplied operator | Result |
|---|---|
| op_carry_forms.py | Passed |
| op_cells.py | Passed |
| op_closes.py | Passed |
| op_kernel.py | Passed |
| op_model_compare.py | Passed |
| op_pid.py | Passed |
| op_split.py | Passed |
| op_thirds.py | Passed |

The [workstation replay](r48/W11-CAL4-replay.md) records the comparison for every table.

## What the four bindings found

- **TRC1-bind**. The original codebook and corrected date binding support nine primary marks and fourteen additional feeling marks. The report tabulates branch coverage, four-answer support and odd/even-day reliability. Helping is a reported act. [Coverage table](r48/W11-TRC1-bind.md).
- **RGE1-bind**. Interactions are ordered by the previously verified answered-prompt clock. The 0056 source supports only its partial descriptive table. Exact pair and episode counts appear in the report. [Coverage table](r48/W11-RGE1-bind.md).
- **ANG1-bind**. The original activity field qualified separately on 0057 and 0056. Both have three common categories. The report gives counts and labels for both candidates. [Coverage table](r48/W11-ANG1-bind.md).
- **STR2-bind**. The evening dictionary lists no separate stress rating. The five coded negative items were verified against Thompson’s Table 2. The fit closes on Neubauer Study 2. [Coverage table](r48/W11-STR2-bind.md).

## Sealed lane

Both rehearsals passed on invented data. Both original-roster research calls ended with native code 12 and no releasable form. No estimate, interval, count or shuffle rate was released from either research job. No further call in either form is scheduled. These outcomes do not decide a scientific claim.

## State of every commissioned unit

Snapshot taken at 02:03 UTC. The report link on each landed line carries the estimate, interval, analytical count, applicable margin and calibration, shuffle count and limit. A completed execution with an outstanding report is shown as blocked on filing. Parameterized rows identify the condition that creates each unit.

| Row | Unit or rule | State | Evidence, dependency or owner |
|---|---|---|---|
| GEN2 | GEN2-weights | landed | [Filed report](r48/W11-GEN2-weights.md) · descriptive weights. |
| GEN2 | GEN2-kernel | landed | [Filed report](r48/W11-GEN2-kernel.md) · outcome-stream comparisons filed. |
| GEN2 | GEN2-free | landed | [Filed report](r48/W11-GEN2-free.md) · held-out prediction comparison. |
| GEN2 | GEN2-bands | landed | [Filed report](r48/W11-GEN2-bands.md) · outcome-stream comparisons filed. |
| PSL1 | PSL1-run | landed | [Filed report](r48/W11-PSL1-run.md) · held-out prediction comparison. |
| PSL1 | PSL1-peak | landed | [Filed report](r48/W11-PSL1-peak.md) · held-out prediction comparison. |
| PSL1 | PSL1-ends | landed | [Filed report](r48/W11-PSL1-ends.md) · held-out prediction comparison. |
| GEN3 | GEN3-ugm-kernel | landed | [Filed report](r48/W11-GEN3-ugm-kernel.md) · missed. |
| GEN3 | GEN3-ugm-terms | landed | [Filed report](r48/W11-GEN3-ugm-terms.md) · void due to unpaired plays. |
| STR2 | STR2-bind | landed | [Filed report](r48/W11-STR2-bind.md) · binding filed. |
| STR2 | STR2-ewhvs | blocked | Sounding Line. Binding found no separate evening stress item. Closed on this source. |
| TRC1 | TRC1-bind | landed | [Filed report](r48/W11-TRC1-bind.md) · binding filed. |
| TRC1 | TRC1-levels | landed | [Filed report](r48/W11-TRC1-levels.md) · descriptive trait comparisons. |
| TRC1 | TRC1-needs-row | landed | [Filed report](r48/W11-TRC1-needs-row.md) · descriptive trait comparisons. |
| TRC2 | TRC2-general | landed | [Filed report](r48/W11-TRC2-general.md) · descriptive trait comparisons. |
| TRS1 | TRS1-rehearsal | landed | [Filed report](r48/W11-TRS1-rehearsal.md) · constructed rehearsal passed. |
| TRS1 | TRS1-research | landed | [Filed report](r48/W11-TRS1-research.md) · withheld. |
| MNP2 | MNP2-rehearsal | landed | [Filed report](r48/W11-MNP2-rehearsal.md) · constructed rehearsal passed. |
| MNP2 | MNP2-research | landed | [Filed report](r48/W11-MNP2-research.md) · withheld. |
| MNP2 | MNP2-tus | landed | [Filed report](r48/W11-MNP2-tus.md) · descriptive rank increase; equivalence void on shuffles. |
| RGE1 | RGE1-bind | landed | [Filed report](r48/W11-RGE1-bind.md) · binding filed. |
| RGE1 | RGE1-0057 | landed | [Filed report](r48/W11-RGE1-0057.md) · source-calibrated comparisons filed. |
| RGE1 | RGE1-table-0057 | landed | [Filed report](r48/W11-RGE1-table-0057.md) · descriptive matrices filed. |
| RGE1 | RGE1-table-0056 | landed | [Filed report](r48/W11-RGE1-table-0056.md) · descriptive matrices filed. |
| RGE1 | RGE1-0062 | landed | [Filed report](r48/W11-RGE1-0062.md) · source-calibrated comparisons filed. |
| RGE1 | RGE1-0072 | landed | [Filed report](r48/W11-RGE1-0072.md) · source-calibrated comparisons filed. |
| ANG1 | ANG1-bind | landed | [Filed report](r48/W11-ANG1-bind.md) · binding filed. |
| ANG1 | ANG1-0057 | landed | [Filed report](r48/W11-ANG1-0057.md) · setting and person comparisons filed. |
| ANG1 | ANG1-feelings | landed | [Filed report](r48/W11-ANG1-feelings.md) · descriptive setting shares filed. |
| ANG1 | ANG1-0056 | landed | [Filed report](r48/W11-ANG1-0056.md) · setting and person comparisons filed. |
| SOC1 | SOC1-replay | landed | [Filed report](r48/W11-SOC1-replay.md) · constructed comparison filed. |
| SOC1 | SOC1-grid | landed | [Filed report](r48/W11-SOC1-grid.md) · constructed comparison filed. |
| SOC1 | SOC1-rules | landed | [Filed report](r48/W11-SOC1-rules.md) · descriptive model-rule comparison. |
| CAL4 | CAL4-GEN3-ugm | landed | [Filed report](r48/W11-CAL4-GEN3-ugm.md) · source calibration filed. |
| CAL4 | CAL4-TRC1-0057 | landed | [Filed report](r48/W11-CAL4-TRC1-0057.md) · source calibration filed. |
| CAL4 | CAL4-RGE1-0057 | landed | [Filed report](r48/W11-CAL4-RGE1-0057.md) · source calibration filed. |
| CAL4 | CAL4-RGE1-0062 | landed | [Filed report](r48/W11-CAL4-RGE1-0062.md) · source calibration filed. |
| CAL4 | CAL4-RGE1-0072 | landed | [Filed report](r48/W11-CAL4-RGE1-0072.md) · source calibration filed. |
| CAL4 | CAL4-ANG1-0057 | landed | [Filed report](r48/W11-CAL4-ANG1-0057.md) · source calibration filed. |
| CAL4 | CAL4-ANG1-0056 | landed | [Filed report](r48/W11-CAL4-ANG1-0056.md) · source calibration filed. |
| CAL4 | CAL4-MNP2-tus | landed | [Filed report](r48/W11-CAL4-MNP2-tus.md) · source calibration filed. |
| CAL4 | CAL4-replay | landed | [Filed report](r48/W11-CAL4-replay.md) · registered replay completed. |
| CAL4 | CAL4-TRC1-0056 | landed | [Filed report](r48/W11-CAL4-TRC1-0056.md) · FEAR minus Stress descriptive. Stress minus FEAR descriptive. SADNESS minus Stress descriptive. Stress minus SADNESS descriptive. |
| SEN3 | SEN3-GEN2-K6 | landed | [Filed report](r48/W11-SEN3-GEN2-K6.md) · outcome-stream comparisons filed. |
| SEN3 | SEN3-GEN2-K10 | landed | [Filed report](r48/W11-SEN3-GEN2-K10.md) · outcome-stream comparisons filed. |
| SEN3 | SEN3-GEN2-lobe2 | landed | [Filed report](r48/W11-SEN3-GEN2-lobe2.md) · outcome-stream comparisons filed. |
| SEN3 | SEN3-GEN2-lobe4 | landed | [Filed report](r48/W11-SEN3-GEN2-lobe4.md) · outcome-stream comparisons filed. |
| SEN3 | SEN3-TRC1-stress | landed | [Filed report](r48/W11-SEN3-TRC1-stress.md) · descriptive trait comparisons. |
| SEN3 | SEN3-TRC1-interactions | landed | [Filed report](r48/W11-SEN3-TRC1-interactions.md) · descriptive trait comparisons. |
| SEN3 | SEN3-TRC1-other | landed | [Filed report](r48/W11-SEN3-TRC1-other.md) · descriptive trait comparisons. |
| SEN3 | SEN3-RGE1-same-day | landed | [Filed report](r48/W11-SEN3-RGE1-same-day.md) · registered sensitivity filed. |
| SEN3 | SEN3-RGE1-upper-half-anger | landed | [Filed report](r48/W11-SEN3-RGE1-upper-half-anger.md) · registered sensitivity filed. |
| SEN3 | SEN3-RGE1-respected | landed | [Filed report](r48/W11-SEN3-RGE1-respected.md) · registered sensitivity filed. |
| SEN3 | SEN3-RGE1-other-connection | landed | [Filed report](r48/W11-SEN3-RGE1-other-connection.md) · registered sensitivity filed. |
| SEN3 | SEN3-ANG1-min-cell2 | landed | [Filed report](r48/W11-SEN3-ANG1-min-cell2.md) · setting and person comparisons filed. |
| SEN3 | SEN3-ANG1-other-kind | landed | [Filed report](r48/W11-SEN3-ANG1-other-kind.md) · setting and person comparisons filed. |
| SEN3 | SEN3-ANG1-first-last-days | landed | [Filed report](r48/W11-SEN3-ANG1-first-last-days.md) · setting and person comparisons filed. |
| SEN3 | SEN3-MNP2-second-episode | landed | [Filed report](r48/W11-SEN3-MNP2-second-episode.md) · Product comparison descriptive, equivalence comparison void. |
| HLF3 | HLF3-GEN2-K6-shorter-memory | landed | [Filed report](r48/W11-HLF3-GEN2-K6-shorter-memory.md) · met · met. |
| HLF3 | HLF3-LAT2-0056-int-anxious-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0056-int-anxious-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0056-int-ashamed-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0056-int-ashamed-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0056-int-enthusiastic-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0056-int-enthusiastic-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0056-int-envious-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0056-int-envious-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0056-int-insecure-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0056-int-insecure-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0056-int-pleasure-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0056-int-pleasure-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0056-int-proud-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0056-int-proud-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0056-int-relaxed-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0056-int-relaxed-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0056-int-sad-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0056-int-sad-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0056-int-success-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0056-int-success-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0056-int-superior-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0056-int-superior-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0062-afraid-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0062-afraid-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0062-angry-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0062-angry-person-bound.md) · 0 undecided. 1 met. |
| HLF3 | HLF3-LAT2-0062-balanced-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0062-balanced-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0062-cheerful-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0062-cheerful-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0062-exhausted-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0062-exhausted-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0062-happy-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0062-happy-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0062-lively-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0062-lively-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0062-relaxed-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0062-relaxed-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0062-sad-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0062-sad-person-bound.md) · 0 undecided. 1 met. |
| HLF3 | HLF3-LAT2-0062-worried-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0062-worried-person-bound.md) · 0 met. 1 met. |
| HLF3 | HLF3-LAT2-0076-energy-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0076-energy-person-bound.md) · 0 descriptive below support floor. 1 descriptive below support floor. |
| HLF3 | HLF3-LAT2-0076-fidgety-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0076-fidgety-person-bound.md) · 0 descriptive below support floor. 1 descriptive below support floor. |
| HLF3 | HLF3-LAT2-0076-pa-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0076-pa-person-bound.md) · 0 descriptive below support floor. 1 descriptive below support floor. |
| HLF3 | HLF3-LAT2-0076-want-other-people-person-bound | landed | [Filed report](r48/W11-HLF3-LAT2-0076-want-other-people-person-bound.md) · 0 descriptive below support floor. 1 descriptive below support floor. |
| NUL12 | NUL12-GEN2-K6-shorter-memory | landed | [Filed report](r48/W11-NUL12-GEN2-K6-shorter-memory.md) · met. |
| NUL12 | NUL12-LAT2-0056-int-anxious-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0056-int-anxious-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0056-int-ashamed-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0056-int-ashamed-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0056-int-enthusiastic-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0056-int-enthusiastic-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0056-int-envious-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0056-int-envious-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0056-int-insecure-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0056-int-insecure-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0056-int-pleasure-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0056-int-pleasure-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0056-int-proud-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0056-int-proud-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0056-int-relaxed-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0056-int-relaxed-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0056-int-sad-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0056-int-sad-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0056-int-success-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0056-int-success-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0056-int-superior-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0056-int-superior-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0062-afraid-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0062-afraid-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0062-angry-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0062-angry-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0062-balanced-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0062-balanced-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0062-cheerful-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0062-cheerful-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0062-exhausted-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0062-exhausted-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0062-happy-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0062-happy-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0062-lively-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0062-lively-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0062-relaxed-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0062-relaxed-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0062-sad-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0062-sad-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0062-worried-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0062-worried-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0076-energy-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0076-energy-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0076-fidgety-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0076-fidgety-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0076-pa-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0076-pa-person-bound.md) · full met. |
| NUL12 | NUL12-LAT2-0076-want-other-people-person-bound | landed | [Filed report](r48/W11-NUL12-LAT2-0076-want-other-people-person-bound.md) · full met. |
| LAT2 | LAT2-census | landed | [Filed report](r48/W11-LAT2-census.md) · Source census. |
| LAT2 | LAT2-cells-0056 | landed | [Filed report](r48/W11-LAT2-cells-0056.md) · Descriptive trait table. |
| LAT2 | LAT2-cells-0010 | landed | [Filed report](r48/W11-LAT2-cells-0010.md) · Descriptive trait table. |
| LAT2 | LAT2-remaining-split | landed | All 4 census-named comparisons are filed on their individual lines below. |
| LAT2 | LAT2-remaining-closes | landed | [Source census](r48/W11-LAT2-census.md). No additional diary bound this comparison. |
| LAT2 | LAT2-remaining-cells | landed | All 2 census-named comparisons are filed on their individual lines below. |
| LAT2 | LAT2-pooled-setting | landed | [Filed report](r48/W11-LAT2-pooled-setting.md) · Descriptive table across diaries. |
| LAT2 | LAT2-pooled-closing | landed | [Filed report](r48/W11-LAT2-pooled-closing.md) · Descriptive table across diaries. |
| LAT2 | LAT2-pooled-trait | landed | [Filed report](r48/W11-LAT2-pooled-trait.md) · Descriptive table across diaries. |
| LAT2 | LAT2-split-0076 | landed | [Filed report](r48/W11-LAT2-split-0076.md) · Registered setting and person readings by feeling. |
| LAT2 | LAT2-split-0056 | landed | [Filed report](r48/W11-LAT2-split-0056.md) · Registered setting and person readings by feeling. |
| LAT2 | LAT2-split-0062 | landed | [Filed report](r48/W11-LAT2-split-0062.md) · Registered setting and person readings by feeling. |
| LAT2 | LAT2-split-0014 | landed | [Filed report](r48/W11-LAT2-split-0014.md) · Descriptive below the support floor. |
| SET5S | SET5S-0057 | running | Local CPU process has a native start or a current reservation. |
| WK11T | WK11T-closing-table | blocked | Sounding Line. Due Saturday December 19 at 04:00 UTC, Friday December 18 at 20:00 Pacific. |

## Source-dependent branches

| Unit | State | Input or owner |
|---|---|---|
| GEN3-pws-bind | landed | [Filed report](r48/W11-GEN3-pws-bind.md) · source binding filed. |
| GEN3-pws-kernel | landed | [Filed report](r48/W11-GEN3-pws-kernel.md) · descriptive. |
| PSL1 / cleaning-game running and peaked forms | landed | [Filed report](r48/W11-PSL1-pws-pairs.md) · Descriptive held-out comparison. |
| CAL4 / cleaning-game calibration | landed | [Filed report](r48/W11-CAL4-GEN3-pws.md) · source calibration filed. |
| STR2 / second diary | blocked | Archive. The Open Play 0075 codebook, Daily rows 29–43, leaves days without a reported event unscored. The Round 42 census has no confirmed second diary with three needs, same-occasion stress and at least twenty days. Resume when a source documents all three. |
| RGE1 / forgiving versus anger | landed | [Filed report](r48/W11-RGE1-forgiving-0060.md) · descriptive daily comparison. |
| MNP2 / independent sample | landed | [Filed report](r48/W11-MNP2-rochester.md) · Descriptive independent-source comparison. |
| KIN1 / friendship | blocked | Curator and provider. Provider registration and acceptance of the retained terms. Coverage of standing and closeness on the same pairs remains unverified. |
| Week 10 lines 2.1, 2.7 and 3.2 | blocked | Archive and curator. The Week 10 source and terms requirements stand, including acceptance for the daily stress release on 3.2. |
| SHP5, SAD1b, NKY1b, WWR1 and FAD3 | blocked | Archive and provider. The unresolved release, code or source requirements remain those registered in the Week 9 closing record. |

## Accounting and next wake

96,280.50 CPU-seconds had settled when this snapshot was taken. Four of six sealed calls were charged. Measured idle capacity since the first block was armed was 418.96 nominal slot-hours. This includes qualification time and periods when memory admission protected other workloads. A free nominal slot can still lack enough operating-system commit headroom. Both native dispatchers remain assigned to Gear 2.

The next owner deadline is 2026-12-13 07:49 UTC. Block completion or a genuine interrupt triggers an earlier inspection. The closing table is due December 19 at 04:00 UTC. The start freeze, drain and final filing are December 21 at 16:00, 18:00 and 19:00 UTC.

[All released reports and numerical tables](HELD_RESULTS_DIGEST.md) · [Week 11 method index](../../results/phase_2_4_stage_15/WEEK11/METHODS.md)

[Block 13 receipt and report reconciliation](../../results/phase_2_4_stage_15/WEEK11/BLOCK_13_RECONCILIATION.md) · [Current machine-readable roster](../../results/phase_2_4_stage_15/WEEK11/CURRENT.json)

[Block 14 and 15 reports, measured costs and receipt reconciliation](../../results/phase_2_4_stage_15/WEEK11/BLOCK_14_15_RECONCILIATION.md)

[Blocks 16–20 reports, measured costs and verified receipts](../../results/phase_2_4_stage_15/WEEK11/BLOCK_16_20_RECONCILIATION.md)
