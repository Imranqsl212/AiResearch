# Which parts of the log test are established?

15 December 2026 · [Evidence for the behavioral study](README.md) · [Source keys](sources.bib) · [Local proofs](../identification/README.md)

The test asks how well a rule that reads at most *k* of ten agreement bits per decision can imitate the action “invert at four, follow at six.” The question concerns **a rule predicting the response**, with surrounding information fixed. It does not count a researcher's calls to a model. This distinction determines which prior results apply.

## The 30 blocks and even their partition are known

[Brier and Bryant (2021), pp. 115, 118–121](https://bica.the-ica.org/Volumes/91/Reprints/BICA2020-20-Reprint.pdf) give a construction of the Steiner quadruple system S(3, 4, 10), also called SQS(10). They identify the two disjoint families of 15 blocks, each a balanced incomplete block design with parameters 2-(10, 4, 2). The paper also identifies the graph on blocks that joins disjoint pairs as the Tutte–Coxeter graph. Its introduction records uniqueness up to isomorphism. An explicit match suffices here, so the argument need not assume uniqueness.

Here is a source-to-code check. Represent a point by a partition of the six vertices of the complete graph into two triangles. The 15 edges each select four points containing that edge. The 15 perfect matchings each select four points whose triangles avoid that matching. Relabel the grid indices as follows, using the paper's letters on p. 118.

| Local position | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Published point | a | b | c | d | f | i | g | j | e | h |

Under this relabeling, the low rows' one-sets in `half30` are exactly the edge family. The high rows' zero-sets are exactly the matching family. In `quad60`, both families occur in both orientations. We checked each set, including the assignment to a family, against [the implemented schedules](../identification/score.py). The bijection is our calculation. The citation supports the incidence structures, without attributing this decision task or the following loss bounds to those authors.

## The baseline problems

| Question | Precedent and location | Application and boundary |
|---|---|---|
| How well can any fixed *k* positions predict a label? | [Iyer, Tal and Whitmeyer, CCC 2021](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CCC.2021.24), [author text, Claim 2.7](https://arxiv.org/pdf/2106.00287v1#page=8) | A Boolean function of at most *k* specified coordinates is a *k*-junta. For those coordinates, the sign of the conditional mean optimizes correlation for ±1 labels. Their claim uses the uniform cube. Here the same cellwise argument on the chosen rows gives the smaller class count as each cell's loss. Minimize over the coordinate sets. |
| Is this a new junta tester? | [Liu et al., STOC 2018, pp. 749–750](https://www.cs.columbia.edu/~rocco/Public/stoc18.pdf) | They test an unknown function for membership versus being far from every junta under an unknown distribution. Their adaptive tester chooses which **inputs** to query. We know the whole schedule and calculate exact errors. Our adaptive comparator chooses which **coordinates of one input** to read. |
| Can later coordinates depend on earlier answers? | [Demirović et al., JMLR 2022](https://www.jmlr.org/papers/v23/20-520.html), [p. 9, Eq. 1](https://jmlr.org/papers/volume23/20-520/20-520.pdf#page=9) | Optimal classification trees already minimize the sum of child losses with a majority leaf and cached subproblems. The local recurrence needs a maximum depth and no further node cap. A depth-*k* tree can consult many more than *k* distinct positions across its paths. |
| What if all 420 admissible strings are used? | [Podder, Yao and Ye, ISAAC 2023](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ISAAC.2023.55), [extended version, §1.1](https://arxiv.org/pdf/2309.11279v2#page=4). [Xu et al., preprint v1, §4, Eq. 6](https://arxiv.org/html/2611.38909v1) | The promise to distinguish two Hamming weights is standard. Xu et al. show how symmetry, padding and sampling without replacement reduce even adaptive queries to a hypergeometric count. The 420-row comparison has that symmetry. A chosen subset of 60 can lose it. On this subset an adaptive six-query tree is perfect, whereas the best fixed six incur 12 errors. |
| Has combinatorial design already been used on language models? | [Chandrasekaran et al., IWCT 2025](https://conf.researchr.org/details/icst-2025/iwct-2025/6/Evaluating-Large-Language-Model-Robustness-Using-Combinatorial-Testing), [author text, §III, Table I and §IV.F](https://cjaganmohan.github.io/files/Evaluating_Large_Language_Model_Robustness_using_Combinatorial_Testing-preprint.pdf#page=3) | They use sequence covering arrays for ordering three options within four-way questions and assess changes under reordered choices. Here the treatment changes agreement bits with a known target action. Coverage alone cannot determine a classifier's best achievable accuracy. |

For example, a binary covering array of strength four includes every four-bit word on any four columns. On each of the 210 projections of `quad60`, all 16 words occur. On 72 of the 252 five-column projections, only 30 of 32 occur. The corresponding strength for `half30` is three. These are our enumeration results. A covering array need not have equal multiplicities. Even perfectly balanced *unlabeled* coverage could allow one bit to predict the label exactly. The important quantities here are the two **labeled counts for each word**.

## An independent check of the 60-row lower bound

The [minimum-support proof](../identification/README.md) first requires every triple to appear with equal canonical weight. Then four-way ties at the optimum require the following matrix to annihilate the difference between the two orientations' weights. Its rows and columns index the 210 four-subsets of ten positions, and its entry is one exactly when the two subsets share two positions.

This is a relation of the Johnson association scheme. [Ghareghani, Ghorbani and Mohammad-Noori (2012)](https://doi.org/10.1002/jcd.21308) give its standard spectrum via the Eberlein polynomials in [the author version, §5.2, first display](https://arxiv.org/pdf/0902.4367v4#page=11). Substituting *v* = 10, block size 4 and distance 2 gives the following values.

| Index *j* | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Eigenvalue | 90 | 15 | −9 | −6 | 6 |
| Multiplicity | 1 | 9 | 35 | 75 | 90 |

All eigenvalues are nonzero. Thus each supported canonical four-set must occur in both orientations with equal weight. Since each four-set covers four triples, covering all 120 triples requires at least 30 canonical sets and hence at least 60 oriented rows. The spectral step checks the independently derived binomial inversion coefficients. The preceding reduction from optimal classification to equal triple weights and tie balance is essential. The spectrum on its own gives no such lower bound.

Reproduce the block match, spectrum and covering strengths locally from the checkout root with Python 3.10 or newer.

~~~sh
python3 -B -m paper.astra_next.related.check_design
~~~

[The check](check_design.py) uses no model outputs. It is independent of the tree optimization but shares the schedule reader and checks consistency against the saved coefficients. [The full certificates](../identification/certificates.json) cover the other budgets.

**Scope of the result.** Minimality concerns the support needed to force the largest possible one-third error for the specified query class on these two weights. A much smaller design can force a single error. Model attention, random guessing, global string features, changing prompts, an explicit tally and an instruction naming the action fall outside the deterministic coordinate argument. A mixture independent of the row obeys the ceiling in expectation. A realized score above it is not automatically significant.
