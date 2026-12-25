# Week 17 · DERIVE-candor

## Home-only design

Use only the [checked, ordered 2020 source](CANDOR_TEXT.md) and the [eight lower-resolution acoustic measures](CALL_VOICE.md) of the same call side. Apply the frozen offline text encoder and the same lexical features as DERIVE-1. Same call duration for the two sides, measured from time zero to the last Audiophile end. No decoder of token identifiers. No use of recordings or missing pitch as a silence label. The available cadence and prosody measurements do not reproduce waveform slope or tilt.

Join by call and speaker. Project only the three keys and the eight registered numeric columns. Estimate change as post minus pre. Keep the speaker's other six reported endpoints separate. To distinguish outgoing from received ratings, add the partner's own liking and status answers about the focal speaker as separate descriptive sensitivity estimates by reversing the call key. Never infer a received rating from the focal person's expectation.

Check five original connected-component folds and at least 250 eligible sides per endpoint, with at least eleven distinct speakers and eleven connected components. Drop singletons for the within-speaker comparison on each endpoint. Require two valid repeated observations of each surviving speaker. Preserve whole partner networks in training and holdout. Fit a separate nested model per endpoint, learning text PCA, voice residualization and canonical interactions in training only. Use the frozen common outer-training residual scale and separately tuned penalties. Draw entire connected components 2,000 times with common group weights inside each paired comparison. Hold flat intervals or inadequate support. No significance decision or amendment to the protected family.

Run [the operator](../../../../runners/drive/cards/week17_candor_pair.py) via the comparison dispatcher with the [constructed test](../../../../tests/test_week17_candor_pair.py). Use the home workstation, one numerical thread, 9 GiB admission and an estimate of 4,400 CPU seconds without a clock, GPU or CPU ceiling. Recompute from source twice within the sealed byte limit. No text, individual keys, per-side scores or embeddings persist. All numerical comparisons remain private. No release form is opened. Require historical comparisons and disclosure approval before a public cell.

## Connected keys at the grouping boundary

The first nested-validation attempt stopped before scoring. A component key can have several fields. Convert the full key to one categorical index per side before checking support and resampling. Preserve the original whole-component folds and the ordered speaker pairs. Test the graph on two meetings per pair, including the actual predictor width. Keep both private passes independent. No intermediate speaker features are saved.
