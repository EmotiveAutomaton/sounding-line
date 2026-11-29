# Errata: bibliography quotations on abrahamhaskins.org/art

Checked 2026-10-02 against the live page, https://abrahamhaskins.org/art/ (bibliography: 166 numbered sources plus one author's footnote). Prepared for a coding agent to apply. Every replacement quote below was matched verbatim against the source text and kept under 15 words.

## Summary

| Finding | Entries |
|---|---|
| Verified as quoted | 8 |
| Genuine, with wording or splicing errors | 11 |
| Partly genuine (part of the quote is not in the source) | 9 |
| Not in the source | 86 |
| Genuine words, wrong source | 6 |
| Citation details wrong | 4 |
| Could not verify (no accessible full text) | 42 |
| Total | 166 |

Separately, 39 entries cite a source that does not support, or overstates, the sentence it is attached to; those carry a **Support** note below.

How each source was checked (entries): full text: 98; none: 40; abstract only: 16; secondary reproduction: 9; full text of the true source: 1; intro only: 1; metadata only: 1. "Not in the source" means the quote was searched for in the full text or abstract (exact match after normalizing punctuation, plus fuzzy alignment) and nothing close was found. Where only an abstract was available, a quote could still exist in the body; those entries get a quote from the abstract instead.

## How to apply

1. Find the bibliography data in the site repo. Each entry renders as `div#bib-N.art-bib-entry` with `.art-bib-source` and `.art-bib-quote`. Search the repo for a distinctive current string, such as `statistically dominant manifolds`, to locate the data file.
2. Add a quote type to each entry: `verbatim` or `summary`. Render `summary` entries without curly quotes and with a visible label, for example `Summary:` in the quote line. Entries marked "Remove the quote" render the citation only.
3. Apply the per-entry actions below. "Find → Replace" edits are exact substrings of the current quote text.
4. Apply citation fixes. The in-text citation buttons repeat the citation string in their `aria-label`, so update those too.
5. Apply the body text fixes (B1 to B4).
6. Keep the existing Ghost Scale classes on entries unless the author decides to re-tier them.
7. Optional: apply the same changes to the copy at `EmotiveAutomaton/sounding-line/docs/theory/essays/Personal Essay for Context - Art a unifying model.md` (166 references, same text).
8. Check: the entry count is unchanged, and none of the strings under "Sentinels" remain anywhere on the page.

## Per-entry actions

### [1] Haskins (2026), Zenodo preprint
- **Status:** Verified as quoted (evidence: full text)
- **Action:** Keep as is
- **Current quote begins:** “We must cease building models that only predict…”
- **Note:** Matches the preprint (only a PDF line-break hyphen differs). Optional: the link uses the concept DOI 10.5281/zenodo.19407789 while the text shows the version DOI 10.5281/zenodo.19418827; both resolve, pick one for consistency.

### [2] Dutton (2009), The Art Instinct
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Works of art are the product of human…”
- **New text (summary):** Dutton argues that making and enjoying art is an evolved human universal, and offers recognition criteria for art that include skill, style, and expressive individuality.

### [3] Birkhoff (1933), Aesthetic Measure
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “The aesthetic measure of an object is determined…”
- **New text (summary):** Birkhoff defines aesthetic measure as M = O/C, the ratio of order to complexity, with complexity tied to the effort of attention.

### [4] Levinson (1996), Intention and Interpretation in Literature
- **Status:** Could not verify (no accessible full text) (evidence: none (book chapter))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “The core of a work of art is…”
- **New text (summary):** Levinson defends hypothetical intentionalism: a literary work's meaning is the intention an ideal, informed reader would best attribute to the author, rather than the author's actual intention.
- **Support:** The current quote attributes actual intentionalism to Levinson, which is the position his chapter argues against.

### [5] Gaut (1998), The Ethical Criticism of Art
- **Status:** Could not verify (no accessible full text) (evidence: none (book chapter))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “A work's manifesting ethically reprehensible attitudes is a…”
- **New text (summary):** Gaut defends ethicism: a work that manifests ethically reprehensible attitudes is to that extent aesthetically defective, a pro tanto flaw that other merits can outweigh.

### [6] Danto (1964), The Artworld
- **Status:** Genuine, with wording or splicing errors (evidence: full text)
- **Action:** Edit the quote
- **Current quote begins:** “To see something as art requires something the…”
- **Edit:** `an artworld. It is the theory` → `an artworld. … It is the theory`
- **Edit:** `the real object which it is.` → `the real object which it is …`
- **Note:** Both sentences are verbatim, but they come from different pages (580 and 581) and the second is cut mid-sentence. The ellipses mark both.

### [7] Beardsley (1958), Aesthetics
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “A work can possess high aesthetic value through…”
- **New quote (verbatim):** “the three general critical standards, unity, complexity, and intensity”
- **Support:** No passage found saying aesthetic value is independent of a message's moral worth.

### [8] [35] Wimsatt & Beardsley (1946), The Intentional Fallacy
- **Status:** Partly genuine (part of the quote is not in the source) (evidence: full text)
- **Action:** Edit the quote
- **Current quote begins:** “The design or intention of the author is…”
- **Edit:** `literary art... the work belongs to the public, and its meaning must be discovered through its objective structure, which may reveal unconscious choices the author themselves would disavow.` → `literary art … The poem belongs to the public.`
- **Note:** The first sentence is verbatim. The added clause about unconscious choices inverts the essay: Wimsatt and Beardsley reject appeals to the author's psychology.

### [9] Bloom (1996), Intention, history, and artifact concepts
- **Status:** Not in the source (evidence: abstract only)
- **Action:** Replace with a verified quote
- **Current quote begins:** “We conceptualize artifacts not just by their physical…”
- **New quote (verbatim):** “inferring that it was successfully created with the intention to belong to that kind”

### [10] [17] [43] Anderson (1982), Acquisition of cognitive skill
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Through knowledge compilation, declarative knowledge is converted into…”
- **New quote (verbatim):** “With practice the knowledge is converted into a procedural form”
- **Note:** Gist supported (knowledge compilation is the paper's term); the wording and the 'macro-productions that execute automatically' detail are not in the paper.

### [11] Szarkowski (1966), The Photographer's Eye
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “The act of photography is an act of…”
- **New text (summary):** Szarkowski organizes photographic seeing around five issues: the thing itself, the detail, the frame, time, and vantage point.

### [12] Chase & Simon (1973), Perception in chess
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Expertise is characterized by the acquisition of a…”
- **New quote (verbatim):** “their ability to perceive structure in such positions and encode them in chunks”
- **Support:** In the body, [12] follows scare-quoted expert talk about art; the paper is about chess memory, not art criticism.

### [13] Keele (1968), Movement control in skilled motor performance
- **Status:** Could not verify (no accessible full text) (evidence: none (paywalled))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “A motor program may be viewed as a…”
- **New text (summary):** Keele defines a motor program as muscle commands organized before a movement sequence starts, letting the sequence unfold without depending on sensory feedback.
- **Note:** The current text resembles Keele's widely cited definition but adds 'hierarchically'. If you can check p. 387, restoring the exact sentence is better than a summary.

### [14] [37] Fitts & Posner (1967), Human Performance
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “In the autonomous stage of skill acquisition, the…”
- **New text (summary):** Fitts and Posner describe skill learning in three phases (cognitive, associative, autonomous); in the autonomous phase, performance needs little conscious attention.

### [15] Anderson (1986), Knowledge compilation
- **Status:** Could not verify (no accessible full text) (evidence: none (book chapter))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Knowledge compilation accelerates performance by collapsing sequences of…”
- **New text (summary):** Anderson presents knowledge compilation, the conversion of declarative knowledge into efficient procedures through proceduralization and composition, as a general learning mechanism.

### [16] [52] [56] [107] [131] Friston (2010), The free-energy principle: a unified brain theory?
- **Status:** Genuine words, wrong source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “The free-energy principle states that all quantities that…”
- **New quote (verbatim):** “A free-energy principle has been proposed recently that accounts for action, perception and learning.”
- **Note:** The 'all quantities that can change' line is adapted from Friston, Kilner & Harrison (2006), 'A free energy principle for the brain,' J. Physiol. Paris 100:70-87, where it reads 'owned by the system' and 'minimise'. The 'namely, surprise' clause was not found in either paper. To keep that line, cite the 2006 paper and copy its wording exactly.

### [18] Krach et al. (2008), Can machines think?
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Cortical regions associated with mentalizing and Theory of…”
- **New quote (verbatim):** “tendency to build a model of another's mind linearly increases with its perceived human-likeness”
- **Citation fix:** Use one author list for [18], [110], and [147].
- **Support:** Overstated: activity rose linearly across computer, functional robot, anthropomorphic robot, and human partners; the paper does not report the network 'remaining largely inactive' for computers.

### [19] Kirk et al. (2009), Modulation of aesthetic value by semantic context
- **Status:** Not in the source (evidence: abstract only)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Labeling identical paintings as being computer-generated, as opposed…”
- **New quote (verbatim):** “aesthetic ratings were significantly higher for stimuli viewed in the 'gallery' than 'computer' contexts”
- **Support:** The abstract reports medial orbitofrontal and prefrontal modulation; it does not describe these as mentalizing regions.

### [20] [68] [134] Tomasello (1999), The Cultural Origins of Human Cognition
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “True imitative learning fundamentally relies on the ability…”
- **New text (summary):** Tomasello argues that human cultural learning rests on understanding others as intentional agents like oneself, which enables imitative learning and cumulative culture.
- **Note:** The second half of the current quote ('cognitive affordance', 'simulating the creator's mental state') uses the essay's own vocabulary, so it cannot be Tomasello's wording.

### [21] [133] Blackmore (1999), The Meme Machine
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Memes are instructions for carrying out behaviour, stored…”
- **New text (summary):** Blackmore treats memes as behavioral instructions copied by imitation, and argues that selection among memes drove the evolution of the large human brain.
- **Note:** The first clause resembles Blackmore's widely cited definition and may be genuine; the second clause could not be traced. Check your copy if you want to keep the first clause as a quote.

### [22] [27] [28] [74] [87] Dawkins (1976), The Selfish Gene
- **Status:** Genuine, with wording or splicing errors (evidence: secondary reproduction)
- **Action:** Edit the quote
- **Current quote begins:** “We need a name for the new replicator,…”
- **Edit:** `I shall abbreviate mimeme to meme. Just as` → `I abbreviate mimeme to meme. … Just as`
- **Edit:** `leaping from brain to brain.` → `leaping from brain to brain …`
- **Note:** Dawkins wrote 'forgive me if I abbreviate mimeme to meme' (no 'shall'); the 'Just as genes' sentence comes after intervening text; the last sentence continues past 'brain to brain'.

### [23] Ramachandran & Hirstein (1999), The Science of Art
- **Status:** Partly genuine (part of the quote is not in the source) (evidence: full text)
- **Action:** Edit the quote
- **Current quote begins:** “Artists either consciously or unconsciously deploy certain rules…”
- **Edit:** `(we call them laws of aesthetics)` → `(we call them laws)`
- **Edit:** `tapping into evolutionary predispositions and creating a hyper-stimulus that captures attention more effectively than natural reality.` → `abstract art may employ 'supernormal' stimuli to excite form areas in the brain …`
- **Note:** The first sentence is verbatim apart from 'of aesthetics'. The second segment is not in the paper; the replacement is a verbatim fragment on the same idea.

### [24] [61] [66] Gallese & Goldman (1998)
- **Status:** Citation details wrong (evidence: abstract only)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Action understanding is achieved by a mechanism of…”
- **New quote (verbatim):** “by tracking or matching their states with resonant states of one's own”
- **Citation fix:** Title is 'Mirror neurons and the simulation theory of mind-reading', Trends in Cognitive Sciences 2(12), pp. 493-501. 'Motor intention and its role in motor cognition' is not this paper.

### [25] [69] Horner & Whiten (2005), Causal knowledge and imitation/emulation switching
- **Status:** Not in the source (evidence: abstract only)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Children showed a striking tendency to copy all…”
- **New quote (verbatim):** “children employed imitation to solve the task in both conditions”
- **Support:** Chimpanzees copied the irrelevant actions when the box was opaque and dropped them only when it was clear. 'Overimitation' is a later term (2007), so it cannot be in a 2005 quote.

### [26] [70] Henrich & Gil-White (2001), The evolution of prestige
- **Status:** Not in the source (evidence: abstract only)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Social learners preferentially observe and copy the behaviors,…”
- **New quote (verbatim):** “social learners who could evaluate potential models and copy the most successful among them”

### [29] [104] Corbetta & Shulman (2002), Control of goal-directed and stimulus-driven attention
- **Status:** Not in the source (evidence: abstract only)
- **Action:** Replace with a verified quote
- **Current quote begins:** “The human brain contains two partially independent attention…”
- **New quote (verbatim):** “partially segregated networks of brain areas that carry out different attentional functions”
- **Note:** Gist supported (dorsal goal-directed and ventral stimulus-driven systems).

### [30] [36] Ericsson, Krampe & Tesch-Romer (1993), Deliberate practice
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Expert performance is viewed as the result of…”
- **New quote (verbatim):** “a life-long period of deliberate effort to improve performance in a specific domain”
- **Support:** Nothing in the paper about experts perceiving 'decisions invisible to novices'.

### [31] Hutchins (1995), Cognition in the Wild
- **Status:** Genuine words, wrong source (evidence: full text of the true source)
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Cognitive processes may be distributed across the members…”
- **New text (summary):** Hutchins studies navigation teams to argue that cognition is distributed across people, tools, and representations rather than confined to individual minds.
- **Note:** The first sentence is verbatim from Hollan, Hutchins & Kirsh (2000), 'Distributed cognition: Toward a new foundation for human-computer interaction research,' ACM TOCHI 7(2):174-196, not from Cognition in the Wild. The 'node in a larger network' sentence was not found. Alternative fix: re-cite to Hollan et al. (2000) and keep only that first sentence.

### [32] [46] Nisbett & Wilson (1977), Telling more than we can know
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “We are often completely unaware of the cognitive…”
- **New quote (verbatim):** “there may be little or no direct introspective access to higher order cognitive processes”

### [33] de Duve (1996), Kant after Duchamp
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “The readymade reduces the act of making to…”
- **New text (summary):** De Duve reads Duchamp's readymades as recasting the artistic act as one of choosing and naming ('this is art') rather than making.

### [34] Dickie (1974), Art and the Aesthetic
- **Status:** Verified as quoted (evidence: secondary reproduction)
- **Action:** Keep as is
- **Current quote begins:** “A work of art in the classificatory sense…”
- **Note:** Dickie's classificatory definition, consistent with standard reproductions.

### [38] Kolmogorov (1965), Three approaches
- **Status:** Could not verify (no accessible full text) (evidence: none (paywalled))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “The algorithmic complexity of an object is the…”
- **New text (summary):** Kolmogorov proposes measuring the information in an object by the length of the shortest program that can produce it, the basis of algorithmic complexity.
- **Note:** 'Deep structural rules' versus 'simple replication' is the essay's framing, not Kolmogorov's.

### [39] Barthes (1977), The Death of the Author
- **Status:** Genuine, with wording or splicing errors (evidence: secondary reproduction)
- **Action:** Edit the quote
- **Current quote begins:** “To give a text an Author is to…”
- **Edit:** Swap the two sentences so they appear in Barthes' order: the 'tissue of quotations' sentence first, then '… To give a text an Author …'. Adjust capitalization; keep the ellipsis between them.
- **Note:** Both sentences are genuine (Heath translation, pp. 146-147) but quoted in reverse order.

### [40] Norman (1988), The Psychology of Everyday Things
- **Status:** Genuine, with wording or splicing errors (evidence: secondary reproduction)
- **Action:** Edit the quote
- **Current quote begins:** “Affordances provide strong clues to the operations of…”
- **Edit:** `no picture, label, or instruction is required.` → `no picture, label, or instruction needed.`

### [41] Taylor, Micolich & Jonas (1999), Fractal analysis of Pollock's drip paintings
- **Status:** Could not verify (no accessible full text) (evidence: none (paywalled))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Pollock's paintings evolved towards states of higher fractal…”
- **New text (summary):** Taylor and colleagues report that Pollock's drip paintings are fractal and that their fractal dimension rose as his technique matured.

### [42] Berlyne (1971), Aesthetics and Psychobiology
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “High arousal potential, induced by extreme novelty or…”
- **New text (summary):** Berlyne explains aesthetic response through arousal potential driven by collative variables such as novelty, complexity, and surprise, with preference highest at intermediate levels.

### [44] [102] Shumailov et al. (2023), The Curse of Recursion
- **Status:** Partly genuine (part of the quote is not in the source) (evidence: full text)
- **Action:** Edit the quote
- **Current quote begins:** “We find that use of model-generated content in…”
- **Edit:** `We refer to this effect as Model Collapse, wherein the generated data forces a regression to the statistical mean.` → `We refer to this effect as model collapse …`
- **Note:** The first two segments are verbatim. 'Regression to the statistical mean' is not in the paper. Optional: cite the peer-reviewed version, 'AI models collapse when trained on recursively generated data,' Nature 631:755-759 (2024).

### [45] Kellman & Garrigan (2009), Perceptual learning and human expertise
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Through perceptual learning, experts undergo structural changes in…”
- **New quote (verbatim):** “the effect of learning is to change the capacity to extract”

### [47] [89] Tomasello (1999), The Human Adaptation for Culture
- **Status:** Could not verify (no accessible full text) (evidence: none (paywalled))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Human cultural traditions show cumulative evolution... accumulating modifications…”
- **New text (summary):** Tomasello argues that human cultural traditions accumulate modifications over time, a 'ratchet effect' that depends on unusually faithful social learning.

### [48] Boyd & Richerson (1985), Culture and the Evolutionary Process
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Culture operates as a parallel system of inheritance...…”
- **New text (summary):** Boyd and Richerson model culture as a second system of inheritance, transmitted by social learning and evolving alongside genes.

### [49] Csikszentmihalyi (1990), Flow
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “In a state of flow, the boundary between…”
- **New text (summary):** Csikszentmihalyi describes flow as deep absorption in a challenging activity, where action and awareness merge and self-consciousness fades.

### [50] Beaty et al. (2016), Creative cognition and brain network dynamics
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Creative thought involves dynamic interactions between the default…”
- **New quote (verbatim):** “the default network influences the generation of candidate ideas”
- **Note:** Gist supported.

### [51] Gigerenzer & Gaissmaier (2011), Heuristic decision making
- **Status:** Not in the source (evidence: abstract only)
- **Action:** Replace with a verified quote
- **Current quote begins:** “In environments characterized by high noise and intractable…”
- **New quote (verbatim):** “Heuristics are efficient cognitive processes, conscious or unconscious, that ignore part of the information.”
- **Support:** 'Metabolic conservation' and 'the brain abandons complex optimization' are not in the abstract.

### [53] [85] Hadfield-Menell et al. (2016), Cooperative Inverse Reinforcement Learning
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “We formulate the human-robot interaction as a cooperative…”
- **New quote (verbatim):** “A CIRL problem is a cooperative, partial-information game with two agents, human and robot”
- **Note:** Gist supported.

### [54] [108] Hawkins (2021), A Thousand Brains
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “The neocortex is composed of tens of thousands…”
- **New text (summary):** Hawkins argues that each of the neocortex's roughly 150,000 cortical columns learns complete models of objects, and that the columns vote to reach a shared perception.
- **Support:** Factual error in the current quote and in the essay body: Hawkins puts the count at about 150,000 columns, not 'tens of thousands'.

### [55] Rao & Ballard (1999), Predictive coding in the visual cortex
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “The visual cortex uses a predictive coding strategy...…”
- **New quote (verbatim):** “feedforward connections carry the residual errors between the predictions and the actual lower-level activities”
- **Citation fix:** Full title: 'Predictive coding in the visual cortex: a functional interpretation of some extra-classical receptive-field effects'.

### [57] [91] [92] [94] Peters, McEwen & Friston (2017), Uncertainty and stress
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Uncertainty translates directly into neuroenergetic costs... unresolved prediction…”
- **New quote (verbatim):** “Because of the high degree of uncertainty or entropy, a stress response is initiated.”
- **Citation fix:** Use the full title for [141] as well.

### [58] [67] Rizzolatti & Craighero (2004), The mirror-neuron system
- **Status:** Partly genuine (part of the quote is not in the source) (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “The mirror-neuron system appears to play a fundamental…”
- **New quote (verbatim):** “appears to play a fundamental role in both action understanding and imitation”
- **Note:** The emotions and visceral-representation clause is not in this paper.

### [59] [120] [138] Gallese (2001), The 'Shared Manifold' Hypothesis
- **Status:** Could not verify (no accessible full text) (evidence: none (paywalled))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Embodied simulation is a crucial functional mechanism of…”
- **New text (summary):** Gallese proposes the 'shared manifold' hypothesis: mirror-matching mechanisms let us map others' actions, sensations, and emotions onto our own, grounding empathy.

### [60] [126] Shamay-Tsoory et al. (2009), Two systems for empathy
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Empathy involves two interacting but anatomically distinct systems:…”
- **New quote (verbatim):** “double dissociation between deficits in cognitive empathy (VM) and emotional empathy (IFG)”
- **Note:** Gist supported.

### [62] [64] [109] [128] [129] [146] [153] Saygin et al. (2012), The thing that should not be
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “When the visual appearance of an agent lacks…”
- **New quote (verbatim):** “In a predictive coding account of action perception, the android is not predictable”
- **Support:** The finding concerns a mismatch between human-like appearance and mechanical motion (the android condition). The paper does not show the theory-of-mind network switching off when people learn something is AI, which is what [62] and [64] are cited for.

### [63] Gallagher & Frith (2003), Functional imaging of 'theory of mind'
- **Status:** Not in the source (evidence: abstract only)
- **Action:** Replace with a verified quote
- **Current quote begins:** “The paracingulate cortex is reliably activated when subjects…”
- **New quote (verbatim):** “Three areas are consistently activated in association with theory of mind.”
- **Note:** The human-versus-computer opponent result comes from Gallagher, Jack, Roepstorff & Frith (2002), 'Imaging the intentional stance in a competitive game,' NeuroImage 16:814-821. Cite that paper if the claim stays.

### [65] [135] Tomasello (2008), Origins of Human Communication
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Human cooperative communication rests on a psychological infrastructure…”
- **New text (summary):** Tomasello argues that human cooperative communication rests on shared intentionality: skills and motives for sharing attention, goals, and intentions with others.

### [71] Sperber et al. (2010), Epistemic vigilance
- **Status:** Partly genuine (part of the quote is not in the source) (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Humans are equipped with a suite of cognitive…”
- **New quote (verbatim):** “humans have a suite of cognitive mechanisms for epistemic vigilance”
- **Note:** The paper does discuss calibrating trust by competence and benevolence, so the gist holds; the wording does not.

### [72] [140] [144] Kennedy, Redcay & Courchesne (2006), Failing to deactivate
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Autism spectrum conditions are characterized by a failure…”
- **New quote (verbatim):** “abnormal functioning of the midline resting network in autism during rest and emotion processing”
- **Support:** Nothing in the paper about 'compensatory cognitive empathy', disgust, or AI content. It does not support [72] (disgust shutting down theory of mind) or [140] (deactivation of mentalizing networks by synthetic media).

### [73] Barrett (2000), Exploring the natural foundations of religion
- **Status:** Could not verify (no accessible full text) (evidence: abstract only)
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Humans possess a Hyperactive Agency Detection Device (HADD),…”
- **New text (summary):** Barrett argues that religious concepts are supported by ordinary cognition, including a hair-trigger tendency to detect agents (the hyperactive agent detection device, HADD).
- **Note:** The term is 'agent detection device', not 'agency detection device'.

### [75] [136] Friston & Frith (2015), A duet for one
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Understanding another agent's intentionality requires minimizing the prediction…”
- **New quote (verbatim):** “considers communication in terms of inference about the behaviour of others”
- **Citation fix:** Volume is 36, not 24 (Consciousness and Cognition 36:390-405).

### [76] [77] [79] [84] [137] Bengio, Courville & Vincent (2013), Representation learning
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Learning representations often forces models to discard high-frequency,…”
- **New text (summary):** Bengio, Courville, and Vincent review representation learning and argue that good representations disentangle the underlying explanatory factors of variation in data.
- **Support:** The review does not argue that models discard idiosyncratic variation; it recommends discarding as little information as practical. These five citations do not support the 'AI art averages away idiosyncrasy' claims. Re-cite them to [44] (Shumailov et al.: the tails of the distribution disappear) or soften the sentences.

### [78] Boden (2004), The Creative Mind
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Combinatorial creativity involves generating novel combinations of familiar…”
- **New text (summary):** Boden distinguishes combinational, exploratory, and transformational creativity; transformational creativity alters the conceptual space itself.
- **Note:** 'Training data' is anachronistic for this book, so that clause cannot be Boden's.

### [80] [118] Ho, Jain & Abbeel (2020), Denoising diffusion probabilistic models
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “The reverse process iteratively denoises data from a…”
- **New quote (verbatim):** “We present high quality image synthesis results using diffusion probabilistic models”
- **Support:** The paper says nothing about smoothing over idiosyncratic inputs or regression to the mean; [118]'s claim needs a different source or softening.

### [81] [156] Bostrom (2014), Superintelligence
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “A superintelligence whose goals are misaligned with human…”
- **New text (summary):** Bostrom argues that a superintelligence whose goals diverge from human values could pose an existential risk, which makes solving the control problem a priority.

### [82] [96] Russell (2019), Human Compatible
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “The primary difficulty in making safe AI is…”
- **New text (summary):** Russell argues that machines optimizing fixed, imperfectly specified objectives are dangerous, and proposes machines that are uncertain about human preferences and learn them from behavior.

### [83] Ouyang et al. (2022), InstructGPT
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “We fine-tune language models using reinforcement learning from…”
- **New quote (verbatim):** “to predict which model output our labelers would prefer”
- **Note:** Close paraphrase of two real sentences; gist supported.

### [86] [115] Zahavi (1975), Mate selection: a selection for a handicap
- **Status:** Could not verify (no accessible full text) (evidence: none (paywalled))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Signals are reliable only when they are costly...…”
- **New text (summary):** Zahavi proposes the handicap principle: costly traits can serve as honest signals of quality because only high-quality individuals can afford them.
- **Note:** 'Aesthetic display' and 'cognitive resources' are the essay's extension, not Zahavi's wording.

### [88] King (1968), Remaining Awake Through a Great Revolution
- **Status:** Verified as quoted (evidence: full text (transcript))
- **Action:** Keep as is
- **Current quote begins:** “We shall overcome because the arc of the…”
- **Note:** Bibliography quote is verbatim. The body misquotes the same line; see body fix B1.

### [90] Sterelny (2012), The Evolved Apprentice
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Human uniqueness is grounded in our capacity as…”
- **New text (summary):** Sterelny argues that distinctive human cognition arose through apprentice learning, with skills passed across generations in information-rich, adapted social environments.

### [93] Raichle & Gusnard (2002), Appraising the brain's energy budget
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “The brain consumes 20% of its resting energy...…”
- **New quote (verbatim):** “accounts for about 20% of the oxygen and, hence, calories consumed by the body”
- **Citation fix:** Title: 'Appraising the brain's energy budget'.
- **Support:** The current quote says the brain consumes '20% of its resting energy'; the paper says the brain accounts for about 20% of the body's oxygen and calories.

### [95] Levitin (2014), The Organized Mind
- **Status:** Could not verify (no accessible full text) (evidence: none (book))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Information overload causes a state of continuous cognitive…”
- **New text (summary):** Levitin argues that information overload strains attention and decision-making, and recommends externalizing and organizing information to free mental resources.

### [97] W3C (2018), WCAG 2.1, SC 1.4.3
- **Status:** Genuine, with wording or splicing errors (evidence: full text)
- **Action:** Edit the quote
- **Current quote begins:** “The visual presentation of text and images of…”
- **Edit:** `a picture containing significant` → `a picture that contains significant`

### [98] Amodei et al. (2016), Concrete problems in AI safety
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Reward hacking occurs when an agent discovers a…”
- **New quote (verbatim):** “How can we ensure that the cleaning robot won't game its reward function?”

### [99] Dafoe et al. (2020), Open problems in cooperative AI
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Agents must be designed to actively construct models…”
- **New quote (verbatim):** “agents seek ways to jointly improve their welfare”
- **Support:** The paper is about cooperation among agents; it does not address creators using AI 'correctly'.

### [100] Whorf (1940), Science and Linguistics
- **Status:** Genuine, with wording or splicing errors (evidence: full text)
- **Action:** Edit the quote
- **Current quote begins:** “We dissect nature along lines laid down by…”
- **Edit:** `our native language.` → `our native languages.`
- **Edit:** `kaleidoscope flux` → `kaleidoscopic flux`
- **Edit:** `linguistic systems of our minds` → `linguistic systems in our minds`

### [101] C2PA (2025), Content Credentials Explainer
- **Status:** Verified as quoted (evidence: full text)
- **Action:** Keep as is
- **Current quote begins:** “Each action that is performed on an asset…”
- **Note:** Verbatim, including the explainer's own 'it's'. Optional: add [sic].

### [103] Van Noorden & Perkel (2023), AI and science: what 1,600 researchers think
- **Status:** Could not verify (no accessible full text) (evidence: intro only (paywalled; archive copy blocked))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “Roughly 15% of researchers reported using generative AI…”
- **New text (summary):** A 2023 Nature survey of more than 1,600 researchers found AI tools becoming increasingly common in science, with many expecting them to become central to research.
- **Support:** The '15%' and 'above 50% in early-career cohorts' figures, and the body's '80% of academics', need checking against the article before they stay.

### [105] Shannon (1948), A mathematical theory of communication
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “If the noise power exceeds the signal power,…”
- **New quote (verbatim):** “the capacity of such a channel to transmit information”
- **Support:** Shannon does not say capacity 'drops precipitously' when noise exceeds signal, or that this leads to 'an inevitable state of maximum entropy'; capacity falls smoothly with signal-to-noise ratio.

### [106] [148] Baker, Saxe & Tenenbaum (2009), Action understanding as inverse planning
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Human observers automatically explain others' behavior by working…”
- **New quote (verbatim):** “working backwards to infer the desires and beliefs that caused the agent's behavior”
- **Note:** Gist supported, including the link to inverse reinforcement learning.

### [110] [147] Krach et al. (2008), Can machines think? (short author list)
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Engagement of the medial prefrontal cortex scales linearly…”
- **New quote (verbatim):** “tendency to build a model of another's mind linearly increases with its perceived human-likeness”
- **Support:** 'Completely failing to activate' is not in the paper; the effect is a graded linear increase.

### [111] Itti & Baldi (2009), Bayesian surprise attracts human attention
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Bayesian surprise mathematically quantifies the subjective magnitude of…”
- **New quote (verbatim):** “best done using the relative entropy or Kullback-Leibler (KL) divergence”
- **Note:** Gist supported.

### [112] Itti & Koch (2001), Computational modelling of visual attention
- **Status:** Verified as quoted (evidence: full text)
- **Action:** Keep as is
- **Current quote begins:** “A unique 'saliency map' that topographically encodes for…”

### [113] [119] Rissanen (1978), Modeling by shortest data description
- **Status:** Could not verify (no accessible full text) (evidence: none (paywalled))
- **Action:** Replace with a summary (no quotation marks)
- **Current quote begins:** “The Minimum Description Length (MDL) principle provides a…”
- **New text (summary):** Rissanen proposes selecting the model that yields the shortest total description of the data, the idea later formalized as the Minimum Description Length (MDL) principle.
- **Note:** The 'MDL principle' name and the 'computable substitute for Kolmogorov complexity' framing postdate this paper.

### [114] Fonagy & Allison (2014), Mentalizing and epistemic trust
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Epistemic trust functions as an evolutionary gating mechanism;…”
- **New quote (verbatim):** “an evolutionarily protected mechanism that signals readiness to acquire knowledge”

### [116] [142] Raichle & Gusnard (2002), variant quote
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “The brain operates on a remarkably constrained energy…”
- **New quote (verbatim):** “accounts for about 20% of the oxygen and, hence, calories consumed by the body”
- **Citation fix:** Title: 'Appraising the brain's energy budget'.
- **Support:** '20 watts' and 'strict autonomic regulation' are not in the paper.

### [117] [127] Rozin et al. (1999), The CAD triad hypothesis
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Disgust serves to protect the self from physical…”
- **New quote (verbatim):** “Core disgust is best described as a guardian of the mouth against potential contaminants.”
- **Citation fix:** Optional full title: 'The CAD triad hypothesis: A mapping between three moral emotions (contempt, anger, disgust) and three moral codes (community, autonomy, divinity)'.

### [121] Gallese (2005), Embodied simulation
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “The observer's understanding of others' intentional behavior is…”
- **New quote (verbatim):** “mediated by the activity of motor neurons coding the goal of the same action”

### [122] [139] Rizzolatti & Sinigaglia (2010), The functional role of the parieto-frontal mirror circuit
- **Status:** Not in the source (evidence: abstract only)
- **Action:** Replace with a verified quote
- **Current quote begins:** “The mirror-neuron system transforms visual information into knowledge…”
- **New quote (verbatim):** “a first-person grasp of the motor goals and intentions of other individuals”
- **Citation fix:** Optional full title adds ': interpretations and misinterpretations'.

### [123] Hawkins et al. (2019), A framework for intelligence and cortical function
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Individual cortical columns act as complete sensory-motor learning…”
- **New quote (verbatim):** “Cortical grid cells track the location of inputs to the neocortex”

### [124] Buckner, Andrews-Hanna & Schacter (2008), The brain's default network
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “The default mode network (DMN) is the core…”
- **New quote (verbatim):** “tasks that require mental simulation of alternative perspectives or imagined scenes”
- **Citation fix:** Title: 'The brain's default network: Anatomy, function, and relevance to disease'.

### [125] [143] Lombardo et al. (2010), Shared neural circuits for mentalizing
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “The medial prefrontal cortex and the broader DMN…”
- **New quote (verbatim):** “many examples exist for shared neural representations of self and other”

### [130] [151] Ng & Russell (2000), Algorithms for inverse reinforcement learning
- **Status:** Not in the source (evidence: full text (OCR))
- **Action:** Replace with a verified quote
- **Current quote begins:** “In Inverse Reinforcement Learning, the agent is tasked…”
- **New quote (verbatim):** “for ascertaining the reward function being optimized by a natural system”

### [132] Hebb (1949), The Organization of Behavior
- **Status:** Genuine, with wording or splicing errors (evidence: full text)
- **Action:** Edit the quote
- **Current quote begins:** “When an axon of cell A is near…”
- **Edit:** `to excite cell B` → `to excite a cell B`

### [141] Peters, McEwen & Friston (2017), short title
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “When prediction errors cannot be resolved, the continuous…”
- **New quote (verbatim):** “Because of the high degree of uncertainty or entropy, a stress response is initiated.”
- **Citation fix:** Title: 'Uncertainty and stress: Why it causes diseases and how it is mastered by the brain'.

### [145] [155] Jiang et al. (2017), Brain activity and functional connectivity associated with hypnosis
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “The induction of a hypnotic state is marked…”
- **New quote (verbatim):** “reduced connectivity between the ECN (DLPFC) and the DMN (PCC)”
- **Note:** Gist mostly supported.

### [149] Friston (2010), variant quote
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “The free-energy principle states that all quantities that…”
- **New quote (verbatim):** “A free-energy principle has been proposed recently that accounts for action, perception and learning.”

### [150] Hebb (1949), variant quote
- **Status:** Partly genuine (part of the quote is not in the source) (evidence: full text)
- **Action:** Edit the quote
- **Current quote begins:** “When an axon of cell A is near…”
- **Edit:** Replace the whole quote with the corrected [132] quote. The current ending ('… increasing the efficiency of the synaptic connection') is not Hebb's wording.
- **Citation fix:** Use one citation string for [132] and [150].

### [152] [154] Gao, Schulman & Hilton (2022), Scaling laws for reward model overoptimization
- **Status:** Verified as quoted (evidence: full text)
- **Action:** Keep as is
- **Current quote begins:** “Because the reward model is an imperfect proxy,…”

### [157] Kahneman (2011), Thinking, Fast and Slow
- **Status:** Verified as quoted (evidence: secondary reproduction (Scientific American excerpt))
- **Action:** Keep as is
- **Current quote begins:** “System 1 operates automatically and quickly, with little…”

### [158] Constantinescu, O'Reilly & Behrens (2016), gridlike code
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Entorhinal grid-like signals encode the positions of stimuli…”
- **New quote (verbatim):** “global relational codes may be used to organize non-spatial conceptual representations”
- **Note:** Gist supported.

### [159] Menon & Uddin (2010), Saliency, switching, attention and control
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “The salience network acts as a switch between…”
- **New quote (verbatim):** “serves to initiate dynamic switching between the central executive and default mode networks”
- **Note:** Gist supported.

### [160] Messingschlager & Appel (2024)
- **Status:** Citation details wrong (evidence: metadata only)
- **Action:** Remove the quote; keep the corrected citation
- **Current quote begins:** “When participants were informed that artworks were created…”
- **Citation fix:** This paper is in Psychology of Aesthetics, Creativity, and the Arts 18(5):848-857 (2024), doi:10.1037/aca0000495, titled 'Creative artificial intelligence and narrative transportation'. 'Computers in Human Behavior, vol. 160, 108344' belongs to an unrelated paper.
- **Support:** This study concerns stories and narrative transportation, not visual artworks. For the body claim about AI-labeled art, cite Messingschlager & Appel (2025), 'Mind ascribed to AI and the appreciation of AI-generated art,' New Media & Society, doi:10.1177/14614448231200248, which the Zenodo paper already uses.

### [161] Casper et al. (2023), Open problems in RLHF
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “RLHF is fundamentally limited by the quality and…”
- **New quote (verbatim):** “There is an inherent cost/quality tradeoff when collecting human feedback.”
- **Support:** 'Fatigued or inattentive raters' and 'structural bias toward sycophancy' are not stated in the paper in this form.

### [162] Bruce et al. (2024), Genie
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “GENIE is a foundation world model trained on…”
- **New quote (verbatim):** “At 11B parameters, Genie can be considered a foundation world model.”

### [163] LeCun (2022), A path towards autonomous machine intelligence
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “A Joint Embedding Predictive Architecture learns abstract representations…”
- **New quote (verbatim):** “it does not actually predict y, but predicts the representation of y”

### [164] Blei, Kucukelbir & McAuliffe (2017), Variational inference
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Variational inference approximates intractable posterior distributions by solving…”
- **New quote (verbatim):** “a method from machine learning that approximates probability densities through optimization”

### [165] Kirsch et al. (2005), Oxytocin modulates neural circuitry
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Oxytocin reduced amygdala activation to socially relevant stimuli,…”
- **New quote (verbatim):** “oxytocin potently reduced activation of the amygdala”

### [166] Baumgartner et al. (2008), Oxytocin shapes the neural circuitry of trust
- **Status:** Not in the source (evidence: full text)
- **Action:** Replace with a verified quote
- **Current quote begins:** “Oxytocin specifically reduces activation in the amygdala and…”
- **New quote (verbatim):** “reduction in activation in the amygdala, the midbrain regions, and the dorsal striatum”
- **Note:** Gist supported.

### [†] Author's footnote
- **Action:** Keep as is (the author's own words).

## Body text fixes

**B1. Body text near [88]**
- Find: `the arc of history is long, but it trends towards justice`
- Replace: `the arc of the moral universe is long, but it bends toward justice`
- Why: Verbatim from King's March 31, 1968 sermon, matching bibliography entry [88].

**B2. Body text in the appendix ('Under the Thousand Brains framework...')**
- Find: `tens of thousands of independent cortical columns`
- Replace: `roughly 150,000 independent cortical columns`
- Why: Hawkins's own estimate. One occurrence in the body; the two bibliography quotes that repeat the error ([54], [108]) are replaced above.

**B3. Body text near [103]**
- Find: `around 80% of academics heavily involve GenAI in their workflow and research, with 15% outright admitting to using it for writing even in 2023`
- Replace: (check against the article before keeping; otherwise remove the figures)
- Why: Could not verify these numbers; the article is paywalled.

**B4. Body text near [160]**
- Find: `[160]`
- Replace: Point this claim at Messingschlager & Appel (2025), New Media & Society
- Why: [160] is a stories study; the visual-art finding is in the 2025 paper.

## Sentinels

None of these strings should remain anywhere on the page after the fix:

- `statistically dominant manifolds`
- `regression to the statistical mean`
- `compensatory cognitive empathy`
- `Hyperactive Agency Detection Device`
- `tens of thousands`
- `arc of history`
- `I shall abbreviate`
- `Motor intention and its role in motor cognition`
- `Computers in Human Behavior, vol. 160`
- `laws of aesthetics`
- `vol. 24, pp. 390-405`
- `Appraising the brain energy budget`
- `increasing the efficiency of the synaptic connection`
- `remaining largely inactive`
- `completely failing to activate`
- `20 watts; sustaining`
- `drops precipitously`
- `overimitation`
- `unconscious choices the author themselves would disavow`
- `instruction is required`
- `kaleidoscope flux`
- `picture containing significant`
