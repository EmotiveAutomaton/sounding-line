# Sounding Line

A writer changes one sentence between drafts. Can a reader tell whether the change sharpened a claim, added evidence, or simply made the sentence easier to follow? Sounding Line tests how much of a maker’s decision survives in the work. It starts with choices someone recorded independently, gives a reader plausible alternatives, and measures what the work itself adds.

[Explore the theory](docs/theory/README.md) · [Read the study reports](docs/exchange/HELD_RESULTS_DIGEST.md) · [Try the experiment](#try-the-experiment)

[![Round 41 theory map. Learned habits, heuristics, values and identities guide actions. Feedback from the body and the social world informs estimates of respect, competence, belonging and meaning. Evidence pins mark the claims that studies have tested.](docs/assets/TheWholeShebang.png)](docs/assets/TheWholeShebang.png)

**How to read the map.** Start with the person in the middle. The left side asks how someone selects an action. The right side asks what they can sense about its consequences. At the far right, an artifact carries traces that another person might use to reconstruct those choices. A green dot marks a study in favor of a claim, a red dot a study against it, and an open green circle a result in a simulated world. Null and inconclusive studies are recorded in the reports and omitted from the pins. [Open the full-size map](docs/assets/TheWholeShebang.png) · [Read the Round 41 handoff](docs/design/stage-15/week6/THEORY_HANDOFF_R41.md).

## What can a reader actually recover?

In the ArgRewrite study, trained annotators recorded the purpose of sentence revisions in student essays. A model reader saw the change and chose among four candidate purposes. A second reader received the same alternatives with the change hidden.

| Comparison | Revisions | Change visible | Change hidden |
|---|---:|---:|---:|
| Balanced four-choice test | 616 | 47.7% correct | 23.2% correct |
| Follow-up matching revision size, rarity, position and difficulty | 674 | 48.4% correct | 40.2% correct |

The second row is the revealing one. With the edit hidden, the reader could already do surprisingly well because some labels occurred more often in the matched set. Seeing the edit still added **8.2 percentage points**. The study had set 10 points as the threshold for an advantage that survived matching and below 5 for one that collapsed. The observed gain fell between those thresholds. A writer’s private reasons can differ from an annotator’s account. [Visible and hidden runs](results/arg_recovery/) · [Analysis of the hidden baseline](results/arg_recovery/floor_decomp.json).

## From decisions to a theory of needs

The broader model asks how needs guide attention, how attention changes what a person does, and which of those choices someone else can recognize. Different parts can succeed or fail independently. Two Round 41 studies illustrate how the project tests them.

- **Attention during writing.** Across 657 writing sessions from 52 contributors, longer pauses tended to precede slightly larger topic changes. The correlation was 0.040, with a 95% interval of 0.013 to 0.063. The sample fell below the study’s support threshold, and planning the next sentence could explain the association. The report treats it as descriptive. [Writing-pause study](docs/exchange/r48/W10-BRS1-boundaries.md).
- **A prediction that missed.** The model predicted that feeling greater mastery would strengthen the link between generativity and purpose in life. In 805 MIDUS participants, the estimated interaction was −0.044 standard deviations of purpose, with a 95% interval of −0.093 to −0.003. Allowing curvature brought zero inside the interval. Both mastery measures missed the registered positive effect of 0.138. [MIDUS study and released comparisons](docs/exchange/r48/W10-MNP1-research.md).

Each report gives the prediction, the comparison that could defeat it, the observed result and the strongest remaining alternative explanation. The repository keeps failed controls and questions the data could not settle. Its intended use is research. A recovery score is unsuitable for deciding who authored a work or judging the person who made it.

## Try the experiment

From a fresh checkout with Python 3.11 or later and an active virtual environment, run the small CPU demonstration. It creates synthetic revisions with known answers and trains and tests the reader on different makers.

```sh
python -m pip install numpy
python runners/run_event_harness.py
```

Look for `HARNESS-VALID`. The reader should recover a planted choice when the passage carries a clue and fall back to chance when the clue is hidden or the labels are shuffled. Two further checks use unchanged passages and test whether any decoy is systematically easier to pick. To inspect a real study without installing dependencies, open the [matched revision result](results/arg_recovery/matched_k4_recovery.json) and its [blind comparison](results/arg_recovery/matched_k4_blind.json).

## Where to go next

| If you want to… | Start here |
|---|---|
| Follow a claim from hypothesis to test | [Theory index](docs/theory/README.md) · [What traces a decision leaves](docs/theory/DECISION_TRACES.md) |
| See what the reader was allowed to infer | [Reader heuristics](docs/theory/READER_HEURISTICS.md) · [Controls](docs/method/CONTROLS.md) |
| Audit a number or reproduce a study | [Study reports](docs/exchange/HELD_RESULTS_DIGEST.md) · [Method archive](FINDINGS.md) · [Preregistrations](prereg/) · [Experiment runners](runners/) |
| Follow the current round | [Week 10 research sheet](docs/design/stage-15/week10/SHEET_2026-12-05.md) · [Week 10 results and open questions](docs/exchange/WEEK10_RETURN.md) |

The companion [Ghost Scale Simulation](https://github.com/EmotiveAutomaton/ghost-scale-sim) tests mechanisms in constructed worlds where the hidden process is known. Abraham Haskins’s [Art: A Unifying Model](https://abrahamhaskins.org/art) sets out the motivation for trying to read decisions from what people make.

<details>
<summary>Earlier illustrations and project history</summary>

The [legacy model diagram](docs/assets/visual-map.jpg) shows an earlier account of how goals, expertise and habits might shape a choice. The [original sounding-line illustration](docs/assets/sounding-line.jpg) is the AI-generated image of a brass weight resting on a depth chart. The [previous README](https://github.com/EmotiveAutomaton/sounding-line/blob/c73118887f14c6485b6a3189b8ea414cf9686c3b/README.md) preserves the dated research notes and earlier project overview.

</details>

## Who did what

Abraham Haskins sets the research questions and criteria and takes responsibility for the interpretations. AI coding agents help implement experiments, check results and edit the documentation. Their reviews are internal to the project. The code is MIT licensed. The project’s prose, figures and reported results use CC BY 4.0. Source datasets retain their own terms. [Citation](CITATION.cff) · [License and attribution](LICENSE).

![A child holding a baseball bat faces a blazing comet. The caption reads “It may seem impossible to build something truly caring, but we can do it. Because at our core, what we are… is builders who care.”](docs/assets/ToTheBuilders.jpg)
