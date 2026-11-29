# SHP1. The field check (E1; the lane's first job)

- **Before the job.** From the held survey codebooks (documents, not data: the survey codebook that rows SLD6 and SLD9 cite by page, and the scale report `SCALES_AND_COMPARABILITY.md` held beside the supplied files), the owner writes the list of scale variables at each wave for each line below, before any sealed job, and files it with its hash. A second, shorter list is filed with it as the registered fallback: the fields rows SLD8 and SLD9 already bound (the five traits, purpose, mastery, positive relations, the ladder). Both lists are fixed at SHP1 and are not changed after. The analyst's starting list, from memory of the public documentation and to be corrected against the codebook, is in the right-hand column for the second wave.

| What it stands in for | Scales looked for | Names to check at the second wave |
|---|---|---|
| The five traits, and agency | the trait composites | `B1SAGREE`, `B1SNEURO`, `B1SEXTRA`, `B1SCONS1`, `B1SOPEN` (bound); `B1SAGENCY` |
| Meaning | purpose in life | `B1SPWBU2` (bound) |
| Competence | environmental mastery; personal mastery; perceived control | `B1SPWBE2`, `B1SCTRL` (bound); `B1SMASTE` |
| Belonging, as a bond | positive relations; support from family, friends and a partner | `B1SPWBR2` (bound); `B1SKINPO`, `B1SFDSPO`, `B1SSPEMP` |
| Belonging, as nearness | social integration; how often she is in touch with family and friends | `B1SSWBSI`; the contact items by the codebook |
| Respect | her standing on the community ladder; social contribution | the ladder as row SLD9 bound it; `B1SSWBSC` |
| The body | self-rated health; chronic conditions (turned round); sleep | `B1PA1`; `B1SCHRON`; the sleep items by the codebook |
| A general good feeling, held in row SHP2 | life satisfaction; negative affect (turned round) | `B1SSATIS`; `B1SNEGAF` |

- **The job.** One sealed job on the three-survey alias returns roster sizes only: the complete-case roster on the filed list at each wave, and across the three waves. It releases no presence flag and no count for a single field. If a listed name is missing from the sealed table, the job exits with a registered code that gives the line of the filed list that failed, a line number and no value (amendment EN), so the owner knows which public name to correct. Rows SHP2 to SHP4 use SHP1's rosters unchanged.
- **The stand-in rule, fixed now.** A need's score is the mean of its listed scales, each standardized. A need with no scale on the filed list is dropped from rows SHP2 to SHP4, which say so (the handoff's branch rule). Belonging's two readings are kept apart where both exist.
- **Limit sentence.** A scale stands in for a need by its name and items. The check shows what can be asked of this panel, and measures nothing.
