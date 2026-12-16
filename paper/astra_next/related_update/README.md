# Prior work on optimal history tests

15 December 2026 · [Earlier design comparisons](../related/design.md) · [Earlier search](../related/search.md) · [Additional references](sources.bib) · [One error and strong specifying sets](obstructions.md) · [Five-read result and check](five.md)

Fix a target vector $y$ on a finite list of histories and let $H$ contain the prediction vectors of allowed trees with all other context fixed. The auditor chooses a distribution $w$ on histories. The best guaranteed mismatch probability is

$$
t=\max_{w\in\Delta}\min_{h\in H}\sum_i w_i\,\mathbf{1}\{y_i\ne h_i\}.
$$

The [design problem](../identification/README.md) uses a prescribed policy on 420 possible histories. The [repeat audit](../noise_floor/README.md) uses a frozen vector of earlier decisions. The mathematics of choosing $w$ is the same.

| Primary source | What carries over | What remains specific here |
|---|---|---|
| [Radziszowski (1992), §2](https://www.cs.rit.edu/~spr/PUBL/paper23.pdf#page=2) | Reports 27 simple $3$-$(10,4,2)$ designs up to isomorphism. Only one splits into two Steiner systems. Each has 60 **blocks**, hence 120 oriented histories. | The local minimum of 60 **histories** uses 30 blocks. The [five-read proof](five.md) characterizes when a larger optimal distribution admits perfect parity classification. |
| [Chikalov, Hussain & Moshkov (2012), §§2, 4](https://ceur-ws.org/Vol-928/0160.pdf) | Their subtable recurrence minimizes errors under a total path-length budget. Splitting costs one read per surviving row. | The [60-history frontier](../stopping/README.md), its integer inequalities and the particular optimal lottery specialize this established optimization. |
| [Mogalle et al. (2024), Def. 1 and Eqs. 1, 6–7](https://link.springer.com/article/10.1007/s00180-023-01370-4) | For binary outputs in $\{0,1\}$, squared difference equals mismatch. The classical T-optimal discrimination criterion is exactly $t$. Their discretized program becomes exact on the full finite class. | The tree search computes the weighted best rival. Regression assumptions and statistical inference from fitted models play no role in this algebra. |
| [Demiriz, Bennett & Shawe-Taylor (2002), author version §3.1, p. 8](https://eprints.soton.ac.uk/259005/1/mlj.pdf#page=8) | The LPBoost dual following Eq. 4 with $D=1$ minimizes the maximum weighted correlation. Encoding labels and outputs as signs gives $\beta=1-2t$. | The responding strategy samples a tree. Taking the majority vote of the ensemble would change the allowed class. |
| [Chakraborty et al. (2023), Def. 12, p. 32:12](https://drops.dagstuhl.de/storage/00lipics/lipics-vol251-itcs2023/LIPIcs.ITCS.2023.32/LIPIcs.ITCS.2023.32.pdf#page=12) | The fixed-input fractional certificate has value $1/t$ when $y\notin H$. The exact change of variables appears below. | One certificate coordinate is a **history**. Each tree can still read four bits inside that history. |
| [Yan & Zhang (2022), Defs. D.7–8, PDF p. 19](https://proceedings.mlr.press/v162/yan22c/yan22c.pdf#page=19) | A specifying set bounds variation of a functional among hypotheses matching a given labeling on the set. Taking the functional to test equality to $y$ on $H\cup\{y\}$ and tolerance below $1/2$ gives the integral hitting problem. | A static set can rule out every single fixed rival. A responder choosing a new rule before each private draw requires a conditional probability argument. |

**Certificate reduction.** For $y\notin H$, define a partial Boolean function $F$ with $F(y)=1$ and $F(h)=0$ for $h\in H$. Its fractional certificate at $y$ minimizes $\sum_i v_i$ subject to $v_i\ge0$ and $\sum_{i:h_i\ne y_i}v_i\ge1$ for every rival. Scale optimal $w$ by $1/t$ in one direction and normalize feasible $v$ to unit mass in the other. Thus the policy problem has certificate cost three, with minimum optimal support 60. If $y\in H$, then $t=0$ and this partial function would assign conflicting labels.

**Scope of repetition.** Conditional on the past, a tree selected before a fresh private draw from optimal $w$ matches with probability at most $1-t$. Iteration gives at most $(1-t)^m$ for matching all $m$ draws with replacement. The dual mixture attains that bound by sampling a tree independently each time. This statement assumes the four-bit information restriction and complete scoring. It cannot establish which information a full-prompt model actually used.

**Search limits.** Public web and arXiv searches paired Steiner quadruple systems, support sizes and weighted designs with hard distributions, Hamming-weight queries and parity. Other searches covered average-depth misclassification, T-optimal design, LPBoost, fractional certificates, active auditing, distillation and property testing. I found no source deriving the specific weighted 60-history minimum or the five-read characterization in this model. This is a bounded search with no priority claim.
