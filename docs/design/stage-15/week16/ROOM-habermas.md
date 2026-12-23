# W16-ROOM-habermas · How well does the group rank match one member?

Use the [Habermas Machine tables](https://github.com/google-deepmind/habermas_machine/tree/7923b71966c14136077c78d7841bc9e1a182dfe0) from DeepMind Technologies Limited (2024), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The aggregates here are derived from rankings and closed survey answers. Read no statements or opinions in free text.

Keep intact round and iteration groups of three to five distinct workers with real keys, one question, the same two to five candidates, complete strict rankings and no mock ratings. Order eligible rooms by a fixed digest of round and iteration keys. Take the first available room for each round, skipping any that reuse even one worker. Match by candidate ID. For each member and candidate pair, score agreement with the other members’ mean ranks, giving half credit to a tie. Subtract mean agreement with each peer singly. Compare within member, average members within room and weight rooms equally. Check against direct counting. Observations count people in the selected rooms.

Separately, average complete responses first within worker and then across workers. Count the final consensus as best expression, the same answer together with no reported pressure, self-reported change and influence. Do not link this survey to the selected rooms.

Follow the [common checks](R46.md). Rank agreement describes shared preferences in complete rooms. The separate survey cannot establish that mediation caused consensus, prevented pressure or changed later behavior.

## DESIGN CHECK (2026-12-23)

Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.

Gates, null/alternative/direction: Including the focal voter in the average can manufacture agreement under a null. A reversed or unmatched slate can hide a real correspondence. Require peer exclusion, permutation checks, a majority example and a tied slate.

Verdict bands per arm, exhaustive: reject identity changes, withhold failed or unsupported arms and report the other eligible estimates descriptively.
