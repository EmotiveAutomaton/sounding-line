# SPEECH-2 · Predicting one view from another

Preparation for Wave 3. Empirical work requires the completed six-position Holm check, a reviewed archive adapter and an authenticated SPEECH-2 calibration. No closing time, stop ladder or CPU ceiling applies.

## Which method can be used

The bank screens each estimator separately. Verify all 92 arms, including all 200 panels and all planted counts. Exclude a method on any overshoot or on more than ten discrete calls in a smooth world. The nested regression, energy model, temporal factors and rater barycenters failed at least one of their own screens. Canonical views passed their overshoot screens. That permits a description of shared predictability. No eligible test of discrete states remains. Report source coverage and method exclusions alongside the estimates.

## Comparison before any human fit

Each adapter must document the paired measurements, exact columns, units, label timing, availability of a separate two-dimensional valence and arousal baseline, and the cluster and contributor keys. Exclude any input derived from the held target. Do not manufacture valence or arousal from a rank-two projection. If that baseline is missing, label its comparison unavailable. A comparison with rank two alone cannot establish an advantage over valence and arousal.

Keep entire independent groups together in the five fixed folds. Never split a repeated contributor between groups. Where several people share a dependence group, verify the distinct-person count separately. Do not use a session, comment, file or recording count as a person count. A crossed design needs a separate reviewed split. Respect the source-specific rules of the sheet. Keep identifiers and individual predictions inside the worker.

For each outer test fold, use the other four folds for inner cross-validation. Fit centering, whitening and regression only on the current training data. Use paired features with documented units. Follow the calibrated canonical estimator and its registered grid. Restrict candidates to the common numerical rank available in all training splits. For rank selection, average squared errors within whole groups, then choose the smallest dimension within one group standard error of the best. Refit on the outer training groups. Leave the test fold untouched until scoring.

For the separate parsimony check, compare the selected rule with rank two and with the explicit valence and arousal baseline wherever measured. Use the same Gaussian variance for every rival, estimated separately for each response from outer training observations. Take the mean log-score difference per response and observation, then average within each group and equally over groups. Pair all 2,000 bootstrap draws by group. Retaining extra dimensions requires the 0.005-nat gain and a strictly positive lower bound on both comparisons. Report the rank choices across folds, all available ranks and all eligible rivals. Do not name a single universal channel count from a fold-dependent result.

## Verification before admission

The 200 stored panels reproduced all 92 calibration arms. The paired-view fixture reproduced the original canonical rank choice on the full ten-rank grid. A second fixture recovered six shared directions in the presence of a redundant seventh feature. Changing the outer test responses changed the scores and left the selected rank unchanged. Unrelated views and a missing plain baseline both withheld retention. A repeated person across groups, a split group, inadequate contributor support, an incomplete calibration and an excessive null count each stopped the comparison.

Each archive needs a reader that checks its eligible views and dependence groups. A successful fixture does not qualify an archive. Keep this build outside the completed unit count.

## Acted speech adapter before outcome access

Livingstone and Russo (2018) provide [RAVDESS 1.0.0](https://zenodo.org/records/1188976) and the [S1 validation workbook](https://doi.org/10.1371/journal.pone.0196391.s004). Use the speech audio archive and only the Speech worksheet's audio-only modality (AO). The audio is CC BY-NC-SA 4.0. The validation table is CC BY. Keep all recordings and clip-level measurements local.

The metadata-only check found 1,440 unique WAV keys and a one-to-one join with 1,440 AO rows. The seven fields are Modality, Channel, Emotion, Intensity, Statement, Repetition and Actor. Verify the full code mapping against Filename. The 24 actors each supply 30 recordings of each of two scripts. Compare the scripts separately so the words are constant within each comparison. The acted emotion and intensity labels are integrity checks only.

The original five-way hash of the actor codes leaves an empty fold. Keep the exact assignment made at binding. Compare the complete roster with the registered partition before allowing four occupied outer splits and three occupied inner splits. An empty bin has no test record. A missing actor, a changed allocation or a missing clip holds the source. Never pool or publish a fold-specific result. Pair the 2,000 resamples by actor across scripts.

The response view comprises PropCorr, Intensity(M), Intensity(SD), Genuineness(M) and Genuineness(SD) as supplied by external raters. Exclude reaction times, composite goodness, intended labels, identities, demographic fields and the workbook duration from the predictors. The other view uses only the waveform. Resample to 8 kHz and measure duration, RMS level and its change between halves, burst rate, active time, voiced fraction and median and interquartile pitch in semitones. Center measurements within actor and script, using only that actor's recordings without ratings. Use the joint nonpitch subset for the entire script if any clip lacks ten voiced frames. A silent or corrupt clip holds the source. This describes within-actor variation in a complete set of performances.

The five responses support at most ranks two, three and four on the registered grid. The workbook supplies no separate valence and arousal pair. Show the comparison with rank two as a description and withhold retention and any claim about basins. Preserve the matched continuous and correlated-error checks before interpretation. This adapter cannot validate a natural conversation detector or identify the actor's internal state.

The [reader](../../../../runners/drive/cards/week16_ravdess.py) matched all keys to the original binding without decoding recordings or comparing human ratings. Its fixtures use generated tones, a full invented response grid and a deliberately reassigned actor. The pitch check uses a one-octave change. The level check doubles the amplitude. Removing pitch from one clip must leave the other script unchanged. Replaying the calibration reproduced all 92 arms. Archive scoring still requires the full SPEECH-2 worker, the Holm receipt and a reviewed launch.

### Acted recording layout correction

The first attempt stopped at the mono input check before any acted comparison was fitted. A full read of the authenticated edition checked the CRC and dimensions of all 1,440 files. The inputs are 48 kHz 16-bit PCM. Some carry two exact copies of the mono track. Accept that layout only after comparing every sample in both tracks for equality. Select one copy, keep its original sample values and time axis, and fail if even one sample differs. Verify the channel inventory and preserve every label and fold. A synthetic fixture checks both representations against the original mono reader and rejects a one-sample difference. The retry repeats the synthetic controls and keeps the earlier charge.

## Hilton and Moser paired speech

Use the [Hilton and Moser archive](https://zenodo.org/records/5525161) held under `open/hilton-moser-vocalizations`. The [reader](../../../../runners/drive/cards/week16_hilton.py) checks the bound copy of `IDS-corpus-raw.zip` against its reviewed SHA-256 and verifies the role mapping in the local schema. Match the site and speaker together. There are 404 complete pairs. Keep the original recording keys inside the worker.

In this edition the classic ZIP directory offsets wrap once at 2³² bytes. Treating the difference as a prefix misplaces the earlier files. Reconstruct the physical offsets in memory only, requiring one wrap and exact adjacency for all 3,140 directory entries. Check the local name, compression, size and trailing descriptor against the directory. Preserve the original archive and the decoder's overlap and CRC checks. Any mismatch holds the archive.

The header audit verified 808 paired WAV headers, all stereo at 44.1 kHz. Both 16-bit integer PCM and 32-bit IEEE floating point occur. A header check cannot verify decoded samples. The admitted reader must read each full member to its CRC, normalize each channel, reject invalid or silent audio and average channels before applying the same waveform measures as for acted speech. Use the six nonpitch measures across both roles if any clip has fewer than ten voiced frames.

Predict infant-directed measurements from adult-directed measurements and separately reverse the roles. Give each speaker one observation in each direction. Center on training speakers only. Centering both recordings on their speaker mean would reveal the target through the predictor. Assign speakers by the SHA-256 of `W16|CARE|` followed by the site and speaker key, modulo five. Keep the same speaker order and the same 2,000 paired resamples for both directions. Return only whole-sample summaries. There is no separate valence and arousal measurement. Withhold retention and any claim about discrete states or the listener's response.

The fixtures use invented pairs and generated tones. They check both encodings, the loss of pitch support, missing and mismatched speakers, corrupt checksums and shifted boundaries. Full recording checks and both directions belong to the reviewed SPEECH-2 worker.

### Paired recording format correction

The second attempt stopped on a floating-point sample above the integer PCM full-scale reference. Before any paired fit, the workstation verified the bound ZIP digest and all 808 paired headers, decoded every IEEE float member to its CRC, and checked both channels for finite values and the mix for silence. All passed. The observed peak fits inside the first sixteenth above full scale. The counts and sample extrema stay in the local inspection record.

For this authenticated edition alone, allow that sixteenth of headroom on 32-bit IEEE float channels. Reject nonfinite values, larger excursions, clipping introduced by the decoder, and silent mixes. Pass the original values through without clipping or per-recording scaling. Keep integer PCM normalization and the default waveform bound unchanged. A generated stereo tone must preserve its expected RMS level difference above unity. Check both channels before mixing, including a bad sample concealed by the other channel. Repeat the controls and all comparisons, preserving both earlier attempts.

## Additional control before scoring

The original synthetic projection centered the predictor and assumed a zero target origin in the ridge step. Raw acoustic levels, durations and mean judgements require an intercept. Subtract the training target mean and restore it to predictions, including for rank two and the plain rival. A translation of either view must leave the held gains unchanged. Preserve the earlier bank, all of its exclusions and its original counts. Before fitting any human data, require the corrected canonical rule to pass the same zero-overshoot rule in all twelve smooth controls, using the same 200 seeded panels for each world and the same held sequences. Record the four planted recovery counts separately. A failed screen blocks that rule across archives.

## Natural conversations

Use [Seamless Interaction](https://github.com/facebookresearch/seamless_interaction), CC BY-NC 4.0. Take the 491 first-party side keys from the authenticated binding. No state response or rationale enters this comparison. Require nonempty transcript and voice activity files and at least two such sides per speaker before within-speaker centering. The metadata screen gives 447 sides from 96 speakers in 20 connected groups. Keep the connected-component key and all five original bins from the full side inventory. Only four bins have repeated speakers. Keep partners and return visits together, including the partner voice activity used to measure timing. Check each consumed file against its provider hash. Stream the audio one file at a time. Do not retain words, embeddings, audio, predictions or person identifiers on disk.

Use the locked CPU MiniLM sentence encoder from the earlier content-feature intake. Tokenize each side in order, process nonoverlapping 254-token chunks with the two boundary tokens, normalize each mean-pooled vector and average by unpadded content length. Add log word count, log voice activity seconds, positive minus negative word share and the filled-pause and hedge shares using the fixed lists in the reader. These are lexical descriptions. No lexical score measures a participant's reported pleasantness.

Use a separate 16-column audio view with no transcript-derived target. Take pitch median and interquartile range in semitones, terminal change, successive pitch variation, RMS level and half-to-half change, bursts per second, voiced and unvoiced fractions, internal pause share, overlap share, median partner offset to own onset, onset rate, median and interquartile active interval length, and the interquartile range of partner gaps. Use the same 8 kHz pitch algorithm as for acted speech. The unvoiced fraction cannot identify a sigh. Compute timing on the supplied intervals in seconds. A missing pitch or turn statistic removes its column everywhere. Never impute an unobserved tone or turn. Center each view within each fully held or fully training speaker, without borrowing across views.

Describe canonical prediction of audio from the transcript view and the reverse. The fitted shared dimensions describe cross-view information. A joint representation containing the scoring target would be circular. No gain here can reinstate the failed speech detector, attribute a specific need to a dimension or establish retention without a separate valence and arousal baseline.

## Archive coverage

Check the Emo-FilM film by annotator graph before using any consensus curve. If whole films and all their contributors cannot be held together in separate folds, report coverage only. Keep the 14 registered films in their original spelling. No pooling of seconds across split contributors is allowed. The failed temporal control also excludes the planned CoAuthor trajectory fit. The failed rater model excludes GoEmotions and both ISEAR languages. Count their inputs and preserve their exclusions. Do not reinterpret an unpaired trajectory or a repeated rater as two independent modalities.

## DESIGN CHECK

Lessons read from sections 2 through 5 and Controls section 1. For independent views, repeated people or selection on the test fold could produce an apparent gain. Smooth correlated measurements can have shared predictive dimensions without discrete states. Under a planted alternative, a redundant column can conceal the supported rank. Check separation with changed held targets, repeated owners, rank-deficient inputs, a planted cross-view signal and the original ten-rank fixture. A failed input check holds its source. A failed method screen excludes that method. A missing baseline withholds retention. This component has no separate dispatch entry.
