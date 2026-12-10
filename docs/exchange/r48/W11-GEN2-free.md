# W11-GEN2-free · How does the timing of rewards predict ratings in the phone game?

**Registered prediction.** The added term must increase held-out skill by at least 0.002 with a positive interval and passing shuffles.

**Source and sample.** Class P. The released Rutledge smartphone gambling game. Prior work: Rutledge, Skandali, Dayan and Dolan (2014) modeled momentary happiness using fading reward and expectation histories. 14,808 repeat players and 57,932 plays on the matched roster before any endpoint exclusions. Counts by fit appear below.

**Registered quantities.** Use the three registered event streams, hold apart play halves, and resample whole players 2,000 times. The fixed and chosen rates come from GEN1. The weights are descriptive. Where the sheet defines a shuffled comparison, its pass count and denominator appear together.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| free / free held-out skill | -0.292699 [-0.315581, -0.271725] | 14808 people | 579320 | Descriptive |
| free / free_sb held-out skill | -0.292467 [-0.315334, -0.271518] | 14808 people | 579320 | Descriptive |
| free / free_sb vs free held-out gain | 0.000232118 [0.000100599, 0.000362656] | 14808 people | 579320 | Descriptive |
| free / free_sb vs free shuffle passes | 0 | 14808 people | 200 | Control |

**Verdict — held-out prediction comparison.** free_sb versus free missed. For the slope-reference rows the sign is interpretable only where the gain is met.

**Limit.** Each play contains twelve ratings in a gambling game. The primary older-event contrast uses lags three through seven. Faster forgetting and tracking a rise can look alike here.

**Withholding and release condition.** Released aggregate fits only. Individual play histories are omitted. The Round 42 bundle contains the fixed-rate and two-rate simulation sign patterns.

[Released table](W11-GEN2-free.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/GEN2-free.json)
