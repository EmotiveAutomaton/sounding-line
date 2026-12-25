# SOCIAL-1 · Seamless conversation timing

## DESIGN CHECK (2026-12-24)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: a partner's voice or an acting instruction can create false context variation under the null. Under the alternative a dropped side or intervening turn can reduce coverage or assign the wrong partner. Preserve the complete source graph, clocks and pair assignments and require agreement between the direct and independent measurements.

Verdict bands per arm, exhaustive: a custody or measurement disagreement stops that task. An empty or ambiguous input supplies no implied voice, pause or partner. Agreement qualifies the source measurements for later review only. No primary effect, public cell, fifth study family or Holm position is added.

## Source and unit

Use the two registered cumulative manifests and the exact [prompt rule](SOCIAL_CONTEXT_SUPPORT.md). Retain all 106 selected pairs and both participants from the earlier structural review. Compute connected components twice on all 129,370 sides before selection. For computational work only, give every appearance of a focal person to one of five workers, balanced by assigned sides. Read a partner on both workers if necessary, but count each focal side exactly once. Neither the number of workers nor the number of speakers gives the number of independent clusters. Keep each connected component in the same fold. This check never makes a fold by splitting a component.

The eligibility question is whether a speaker covers both contexts before and after the waveform and adjacent-partner checks. Check further whether both contexts ever occur for that same speaker with the same unordered pair of assigned IPC styles. The roster supplies no role order from the participant suffix. A style-pair match cannot establish that an individual received an identical instruction or distinguish an instructed voice from a spontaneous change. No annotation, survey, transcript, or other source is needed to measure this coverage.

## Time and signal

Check each recording against its manifest and read its original mono 48 kHz PCM or floating-point samples through SciPy. Use the registered polyphase conversion to 8 kHz and the [pitch definition](SOCIAL_PITCH.md). Verify the voice activity intervals against a sweep of endpoints. Keep the common recording length. Bound activity inward for frames and competing activity outward. Allow one filter radius on either side. Check 40 ms frames on the 10 ms grid with both autocorrelation calculations and two frame ownership algorithms. Preserve intervals with no valid pitch in turn order. A usable adjacent partner needs ten voiced frames from each party in consecutive nonoverlapping intervals with distinct speakers. Ties and intervening speech must not manufacture a new partner. Voice activity segments serve as operational turns for qualification. They do not establish a concept or an independent context assignment.

## Execution

After the native fixtures, run `python -m tools.week17_seamless_source --verify` and use the exact digest with `--after`. The existing Gear 2 controller admits up to five local CPU workers with one numerical thread each, 5 GiB projected peak per worker, and a planning estimate of 1,000 CPU seconds each for decoding, frame checks and replay. No GPU, deadline, stop ladder or CPU ceiling. No Class S access. Retain local aggregate counts, checksums, measured attempt charges and native identities only. Inspect every COMPLETE or FAILED receipt and the block. Check both reading paths and all 212 focal assignments before moving to the paired analysis. Retain failed attempts and use a fresh reviewed repair for any failure. No early scoring or publication.
