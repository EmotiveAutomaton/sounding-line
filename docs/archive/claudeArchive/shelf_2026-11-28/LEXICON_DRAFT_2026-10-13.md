# Lexicon draft: value, attention, credibility

*Draft for the curator's edit, 13 October 2026. Tightened by Claude from Abraham's walkthrough of the same day. Not adopted into either theory store.*

**The one fix.** "Value" had been used for two objects: the heuristic (how you get somewhere) and the state you keep returning to (where). This draft keeps the curator's stated definition, value = heuristic, and names the other object "set point".

## Terms

| Term | Working definition | Formal home |
|---|---|---|
| Set point | A state the maker works to keep or return to: bodily, social or epistemic | Preferred outcomes, C |
| Drive | How far the maker currently is from a set point | Distance from the set point (homeostatic RL) |
| Preference vector | Direction and strength of an observed action relative to a set point; strength is the effort the maker paid. The thing extracted | Revealed willingness to pay |
| Attention policy | The rule that decides where processing goes; the stream in which preference vectors show up | Precision |
| Proximal focus | What attention is on right now (formerly called "goal" in walkthroughs) | Current precision allocation |
| Wanting to want | Attention spent now to change what one will want, or be able to do, later | Second-order desire; epistemic value |
| Expertise | The lossy record of past attention and choice in a domain; the model that makes some routes cheap | Learned model A, B; habits E |
| Habit | What the record predicts the maker will do when nothing pushes otherwise | E |
| Value | A high-level heuristic that solves a broad class of inference and planning problems in service of set points; expertise about wanting | Deep priors over policies |
| Goal | The top of the currently active process hierarchy, chosen partly by attention scanning expertise for outcome chains that serve set points | Top level of a hierarchical plan |
| Process | The hierarchy of subgoals and operations that realize the goal | Policy π |
| Credibility | The reader's inference about a source, read as a maker: competence and intent to inform | Cue reliability |
| Trust | The reader's belief that the source's message and the reader's own model concern the same thing | Probability of a common cause |
| Uptake | Change to the reader's own model: attention times divergence, gated by trust | Precision-weighted prediction error |

## Variable briefing

For P(π) ∝ exp(ln E_π − γ G_π):

- **π**: a policy, a planned sequence of actions. **P(π)**: the probability of choosing it.
- **∝**: "proportional to". The right side is rescaled so probabilities sum to one; the rescaling is the softmax, **σ**.
- **exp, ln**: turn added scores into multiplied probabilities and back.
- **E_π**: habit; how often π has been chosen before.
- **G_π**: expected free energy; the predicted cost of π, meaning how far it should land from preferred outcomes plus how much uncertainty it leaves unresolved. Lower is better, hence the minus sign.
- **γ**: confidence in that prediction. High γ: deliberate choice wins. Low γ: habit wins.
- **C**: preferences over outcomes; set points live here.
- **A**: how hidden states produce observations. **B**: how actions change states. Expertise lives in A and B.
- **D**: the initial belief about states. **F**: variational free energy, the current surprise of the model at what it sees.
- **Precision (Π)**: the weight on a stream of prediction errors; attention. **Prediction error (ε)**: observed minus expected; divergence.

## Uptake and credibility as one mechanism

Δ(D) = P(inform | D) × σ_r² / (σ_r² + σ_s²) × D

- **D**: divergence between the source's claim and the reader's own reading.
- **σ_r**: the reader's own uncertainty (small for an expert reader).
- **σ_s**: the source's noise (small for a competent source), inferred by reading the source as a maker.
- **P(inform | D)**: trust. It falls when D is too large for claim and reading to plausibly share a cause, faster when the source's inferred goal is to steer rather than inform.

In plain words: how far you move = how much you trust the source × how much you think they know relative to you × how different their claim is. Every term except D is a maker inference, about the reader or about the source. With illustrative parameters it reproduces the direction of Aronson, Turner & Carlsmith (1963): credible sources keep moving novices over a wide range of divergence; low-credibility sources move them little; expert readers move at small divergences and stop at large ones.

## Sources

- Keramati & Gutkin 2014, homeostatic reinforcement learning: https://elifesciences.org/articles/04811
- Körding et al. 2007, causal inference in multisensory perception: https://www.cns.nyu.edu/malab/static/files/publications/2007%20Kording%20Shams.pdf
- Itti & Baldi 2009, Bayesian surprise attracts human attention: http://ilab.usc.edu/publications/doc/Itti_Baldi09vr.pdf
- Klingefjord, Lowe & Edelman 2024, values as attentional policies: https://arxiv.org/abs/2404.10636
- Aronson, Turner & Carlsmith 1963: https://doi.org/10.1037/h0045513
