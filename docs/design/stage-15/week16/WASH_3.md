# W16-WASH-3 · Spatial description

Registered on December 23 before pairing any maps. Run this workstation study in the normal Week 16 CPU dispatcher. No end time, hour total or CPU limit applies. The existing [spatial bank](../../../exchange/r48/W16-WASH-3-cal.md) qualifies the volumetric route only.

## Binding decision

Use the sheet's public MNI branch. The task archive has no surface or label dictionary. The separate CANlab dense label atlas has sixteen subcortical labels before the cortical labels. Its cortical vertex positions match one header per task. That check does not establish a label correspondence to the volume or name an experimental contrast. The native image loader rejected the spacing metadata and the held inventory lacks a contrast design key. A three-task, two-pass read also exceeds the installed private reader allowance. No task measurement enters this job. Reopen the separate task comparison only on verified contrast and parcel keys, eligible input under the reader and a calibration at that shape. Require at least 1,000 distinct eligible people per task. The Horikawa edition cannot meet the eleven-person floor. It supplies no field. Never substitute a public term for a private participant response.

Check all 39 image names against the held inventory. Use the ten named targets in the four comparisons, all PET tracers clearing the floor, and no SPECT image. Match the provider author, target, tracer and cohort code. Counts in the table below refer to individual cohort templates. Never add counts across templates. The 5HT1a WAY filename says 36 and the original table says 35. Use the lower count for the support screen. For FDOPA, which is absent from the original table, check the separate source below. For every public input require the frozen provider manifest, size, scope and member hash. Never publish map vectors.

### PET source key

The [Hansen et al. atlas](https://doi.org/10.1038/s41593-022-01186-3) uses [Table S3](https://github.com/netneurolab/hansen_receptors/blob/f8b41da92a733f99368c1f39d4959731aa1316c1/manuscript/Table_S3.xlsx) for source credit. Its SHA-256 is `519a99ae54ffd6629ae3010c74d5711ad53ddb9d7f64a741a283f886564a48d0`. The following key identifies the original studies for the selected images. Hansen data are CC BY-NC-SA 4.0. The analysis resamples group images and aggregates the resulting statistics.

| Target | Tracer and reference participants | Original attribution |
| --- | --- | --- |
| D1 | SCH23390 13 | Kaller et al. 2017, European Journal of Nuclear Medicine and Molecular Imaging |
| D2 | fallypride 49, FLB457 37 and 55 | Jaworska et al. 2020, Neuropsychopharmacology. Smith et al. 2017 and Sandiego et al. 2015, Journal of Cerebral Blood Flow and Metabolism |
| FDOPA | fluorodopa 12 | [García-Gómez et al. 2018](https://doi.org/10.33588/imagendiagnostica.901.2), [JuSpace, Table 1](https://doi.org/10.1101/2020.04.17.046300) |
| MU | carfentanil 39 and 204 | Turtonen et al. 2021, Biological Psychiatry CNNI. Kantonen et al. 2020, NeuroImage |
| 5HT1a | WAY 35 | Savli et al. 2012, NeuroImage |
| 5HT2a | altanserin 19 and CIMBI 29 | Savli et al. 2012, NeuroImage. Beliveau et al. 2017, Journal of Neuroscience |
| CB1 | FMPEP-D2 22 and OMAR 77 | Laurikainen et al. 2019, NeuroImage. Normandin et al. 2015, Journal of Cerebral Blood Flow and Metabolism |
| M1 | LSN 24 | Naganawa et al. 2020, Journal of Nuclear Medicine |
| NAT | MRB 77 | Ding et al. 2010, Synapse |
| VAChT | FEOBV 18 | Aghourian et al. 2017, Molecular Psychiatry |

## Measurement

Use the [CANlab](https://github.com/canlab/Neuroimaging_Pattern_Masks) Schaefer 2018 400-region, 17-network, 2 mm MNI volume. Take the mean across voxels inside each cortical parcel after affine-aware linear interpolation. Use the calibration's zero convention for background and invalid voxels. Record coverage separately. Check coordinates in physical space. For each target average centered unit-length tracer profiles with equal weight and normalize again. Every contrast uses the same parcel order and all 400 parcels. There is no subcortical inference. Keep dopamine synthesis separate from receptor density.

Compare each target with the calibrated CANlab 2016 Neurosynth pFgA FDR .01 maps for reward, social interaction and fear. Add a separate reconstruction from the deprecated [Neurosynth v7 release](https://github.com/neurosynth/neurosynth-data). Respect the provider's feature row order. For each study reporting MNI coordinates mark each centroid within 10 mm of at least one focus once. A study has the term when its abstract TF-IDF weight is positive. For reward, social interaction, fear, default mode, sensory and salience use the difference in proportions of studies marking each parcel, with minus without that term. Require at least eleven studies on either side. Ignore unknown and Talairach coordinates. The two resources may share studies. They do not give independent replications.

Within each resource compare the D1 and FDOPA mean minus MU with reward minus social interaction. In v7 also compare mean 5HT1a and CB1 minus 5HT2a with fear minus default mode, and mean VAChT and M1 minus NAT with sensory minus salience. Normalize every component before taking differences, then normalize both differences. Use the correlation of the differences. The predicted sign for each is positive. Retain the full target by term matrix, including D2. Relative anatomical overlap cannot identify stress regulation, reward learning or the timing of a feeling.

## Controls and filing

The primary bank used a pooled variogram. As a check at each actual shape fit the same nonnegative variogram model to each functional field or difference before reading PET values. For each field draw 200 pairs of independent smooth fields and test each against 1,000 independent surrogates. Use separate deterministic streams, three warmups discarded and the original two-sided plus-one test at .05. Hold that field if more than 12 panels call. Keep all calibration counts and never try a second seed. For each qualified field compare observed Pearson correlations with 1,000 new surrogate correlations holding the PET profile fixed. Show the central 95% spatial reference band and the two-sided plus-one tail. These bands describe unrelated smooth fields. They are not sampling intervals for people. No whole-participant draws are possible from published group maps. There is no model selection or new protected lead. The continuous-rating error check does not apply to spatial templates.

## DESIGN CHECK (2026-12-23)

Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.

Gates, null/alternative/direction: under the null, ignoring autocorrelation can cause false positive overlap. Under the alternative a label shift or a reversed functional difference can give a false negative. Check identity, coordinates, known signs, null ties and support before comparison.

Verdict bands per arm, exhaustive: reject changed inputs or incomplete panels. Withhold failed or unsupported fields with their reason. Report all other contrasts descriptively with their own spatial controls. Do not issue an anatomical or clinical verdict.
