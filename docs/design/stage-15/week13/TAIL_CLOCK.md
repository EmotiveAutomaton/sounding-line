# Week 13 · Can later observations distinguish a short response from a permanent change?

## DESIGN CHECK · December 19 · exploratory follow-ups

[LEARN-shifts](../../../exchange/r48/W13-LEARN-shifts.md) found that moving a permanent change by a day or two could fool the original detector. These two separately counted, synthetic studies ask what evidence survives after allowing those changes. They cannot qualify the parent, date a real person's change or identify learning. No additional human records, model calls, devices or spending. The first 37 units retain their original records.

### LEARN-tail

Use fresh simulated group means matching the parent's 56-day diary, days −4 through +8 relative to the event, 75% coverage, 300 or 1,678 people. Retain the parent's binomial observation counts, Gaussian noise, baseline error and sinusoidal nuisance. Compare its nine-template maximum at the saved LEARN-lengths boundary with one fixed, signed three-day exponential contrast. Project the contrast off an intercept, linear trend and all permanent steps starting from −2 through +2. This removes the ambiguous days −2 through +1 and allows different levels on either side. We predict fewer false calls on shifted steps at the price of reduced recovery. Both methods see the same audit observations. The old detector is a reference only.

Audit stable means, a .10 ramp over three days ending at +2 and .10 permanent jumps at every integer from −2 to +2. Add a pulse of .025, .05 or .10 on day zero decaying exponentially with time constant three. Check that an oracle given the noiseless shape recovers its actual amplitude from held cases. Reassigning the very same observations to an unrelated cause must give identical calls.

### LEARN-clock

As a separate design, extend the window to −8 through +19. Use the same group sizes. Use 75% coverage with independent errors and, separately, 50% with lag-one correlation .55 in standardized noise. Retain the parent nuisance scale. Compare fixed step ranges ±2 and ±4 on identical sets. Test stable and ramp, linear drift, a temporary .10 plateau from day −1 through +4, and .10 jumps at each offset −5 through +5. Plant each exponential with onset −2, 0 and +2 in separate cells. The wider range should reject more displaced steps but may lose short responses. Report the largest contiguous tested symmetric range with all jump cells at or below the false-call limit, even on a failed layout. Outside-range jumps and the plateau still count as rivals. No post hoc selection of a winning clock.

### Common accounting and rule

Root zero. Separate streams by unit, size, coverage, noise, arm and stage. Time 20 excluded pilot sets per kind. For each new contrast use the 95th percentile (higher order statistic) of 200 independent stable calibration scores. Call strictly above it. For each arm count 200 fresh audit sets and give exact 95% binomial limits on the count scale. Every distinct rival must have at most 20 calls. Every onset must reach 160 at .05 (strict 180). Repeat all planted levels once on a reversal exceeding twice the combined binomial standard error. Retain the original failure. A missing arm, broken twin or oracle mismatch stops the unit. Give each layout separately. No passing layout licenses a human claim. The response shape itself could equally be a reporting effect.

Both run on the installed Week 13 CPU route, one at a time in Gear 1, 1 GiB and 600 CPU-seconds maximum each, forecast 15 and 30 seconds. Keep the Sunday stop, shared balance and protected check reserve. Each fits in one deterministic shard and preserves failed charges. Use a separate repair receipt only for an engineering interruption. Publish counts, intervals, limits, failures and simulation metadata under R48. Follow up only with an independent timing constraint or a materially different source of identification.
