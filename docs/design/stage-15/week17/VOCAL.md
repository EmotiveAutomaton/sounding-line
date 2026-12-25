# DERIVE-2 paired acoustic transfer across cultures

## DESIGN CHECK (2026-12-24)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: leakage of a person or culture inflates apparent prediction. Truncation or channel misreading can mask it. Test exact sample clocks, native coding, cancellation, endpoint removal and held-fold isolation.

Verdict bands per arm, exhaustive: refuse changed bytes or formats, missing culture, failed calibration or invalid held predictions. Otherwise retain a local companion description. A degenerate interval carries no reading. No separate vote.

## Design before opening

Read the known Hilton–Moser edition with the existing Week 16 checked central-directory offsets. Check the file SHA, each local header and descriptor, decompressed length, CRC and RIFF extent. Keep the original bytes in place. Use paired D and B speech across 404 speakers and 21 sites. Require 798 integer and 10 float files. Check both channels before mono averaging, allowing 17/16 only for this edition's float data. Drop a whole pair if either recording ends before the fixed two-second endpoint. Retain quiet inputs.

Match the [RAVDESS prediction clock](BURST.md) at 44.1 kHz. Use fourteen log powers, native 1,764-sample trailing windows 441 samples apart and a one-second forecast without resampling. Fit the original calibrated M1 through M7, full smooth and two-axis spectral rivals with shared outer training residual variance and separate inner penalties. No speaker, role, culture or other label enters as a feature. Assign sorted site indices modulo five, keeping both roles of every speaker in the same site fold and holding out whole sites for inner tuning. Keep D, B and their within-pair B minus D contrast, average across speakers within culture and weight cultures equally. Draw 2,000 whole cultures with replacement in paired sets of 21. Never publish a site or speaker.

Run the native test followed by `python -m tools.week17_companion_slots --run vocal`. Use one local Gear 2 worker and one thread with a four-GiB request and a 900 CPU-second forecast. No clock or CPU ceiling. Check replay, charges and native exit. Keep the result under the parent pending the remaining sources. Preserve every failed attempt before repair.
