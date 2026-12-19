# LEARN-pair · A simultaneous comparison measure

## DESIGN CHECK · December 19 · exploratory

[LEARN-tail](../../../exchange/r48/W13-LEARN-tail.md) and [LEARN-clock](../../../exchange/r48/W13-LEARN-clock.md) motivated this distinct synthetic test. Removing days can discard the response of interest. Would a second reading exposed to the same disruption preserve that information? This measures the assumptions a future design would need. No paired human record is assumed.

Use the 13-day window and noise in [the preceding design](TAIL_CLOCK.md) at 300 and 1,678 people, 75% observation. Two simultaneous measures have independent noise. Both experience the parent's five .10 permanent shifts, the ramp, stable case and a .10 plateau from −1 through +4, one at a time. Use three fixed comparison conditions on common draws. The second measure reflects the whole disruption, 80% of it, or all of it one day late. Only the first carries an event-day exponential with width three at amplitudes .025, .05 and .10 in the planted cases. No separate cost constraint on measuring the second channel is assumed. An identical first-channel reporting artifact cannot be distinguished from a real response.

Subtract the comparison measure, then match the pulse after removing an intercept and linear drift. No jump term. Test the same fixed contrast on the first measure alone. Predict that full common exposure protects against shared jumps and any timing or scale mismatch risks false positives. Calibrate each statistic once on 200 independent stable pairs at the higher 95th percentile. The three subtraction rules coincide on stable observations. Keep 20 timed pilots and 200 fresh audits per arm, exact binomial intervals and the original oracle, twin, reversal and 20/160/180 criteria. Report all regimes separately. A clean cell licenses only a prospective measurement requirement. No transfer to observed data, further matching search or human conclusion.

One replayable Gear 1 shard, 1 GiB, 600 CPU-seconds cap, 15 seconds forecast, no budget increase. Publish aggregate counts, limits and design only. Stop this branch pending an independently established comparison measure.
