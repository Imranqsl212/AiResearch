# Which size is being minimized?

Literature check, 15 December 2026 UTC. These are standard notions in learning theory. No priority claim is attached to the test objective.

List the 420 words of length ten and weight four or six. Put a 1 in a target vector $y$ for every weight-six word and a 0 for every weight-four word. For a reader class let $H$ consist of all distinct prediction vectors on this list. A coordinate of a prediction vector is **one entire history**. A coordinate queried by the reader is **one bit of that history**. The distinction matters when relating the results below to prior work.

## Size of a test forcing a mistake

[Bshouty and Makhoul, ISAAC 2018, §2.3, p. 34:4](https://drops.dagstuhl.de/storage/00lipics/lipics-vol123-isaac2018/LIPIcs.ISAAC.2018.34/LIPIcs.ISAAC.2018.34.pdf#page=4) define a strong specifying set for a vector relative to a finite set of candidate vectors. If the given vector is outside the set, the selected coordinates must rule out every candidate. Their target-specific size is SETD(H,y). This is exactly the [one-error objective](../depth_lab/compact.md) with no balance constraint. For depths one to eight, $y$ is outside $H$. At nine queries $y$ belongs to $H$ and no test can force an error. The member case of their definition then answers a different question.

[Bousquet, Hanneke, Moran and Zhivotovskiy, COLT 2020, Definition 3, pp. 5–6 in the linked PDF](https://proceedings.mlr.press/v125/bousquet20a/bousquet20a.pdf#page=5) call an inconsistent sample a hollow star if changing any one label makes it realizable. In this binary setting, take any minimum strong specifying set for an excluded target. Deleting any coordinate leaves a feasible prediction vector. That vector must fail on the deleted coordinate when restored. Thus the labeled test is a hollow star. The paper's hollow star number maximizes over such samples for a class. Our minimum for this one fixed target supplies a lower bound on that number. It cannot establish equality. Requiring balance could in principle force dispensable rows, so we also check this property directly on each supplied balanced set.

## Largest forced fraction

For the same vector define a set for each reader containing exactly the histories on which it makes a mistake. The minimum test intersects all these sets. In the fractional relaxation give each history nonnegative weight, require weight at least one in each reader's error set and minimize total weight. Normalizing by the total gives a history distribution. Reversing this normalization proves that minimum total weight is the reciprocal of the largest achievable forced error probability. See the [fractional certificate connection](README.md) and [exact table](../depth_lab/README.md#choose-a-block).

| Allowed reader | Smallest test forcing one error | Fractional optimum | Minimum support attaining the fractional optimum |
|---|---:|---:|---:|
| Adaptive four | 10 | 3 | 60 |
| Adaptive five | 19 | 42/11 | 210 |
| Adaptive six | 30 | 42/11 | 420 |
| Adaptive seven | 50 | 6 | 210 |
| Adaptive eight | 98 | 6 | 420 |

The [short fixed and adaptive tests](../depth_lab/fixed.md) separate common projections from adaptive queries and link to the reductions behind these finite values.

The last column allows unequal probabilities. For eight adaptive reads the integer optimum is more than sixteen times the fractional optimum. Six units of fractional weight do not correspond to a six-question test. For one particular practical guarantee, the [private sampling calculation](../challenge/README.md) uses 57 independent draws with replacement to control false rejection and power. This has its own assumptions and criterion.

## Scope of the search

Searches of public web indexes covered the terms below, then the linked definitions and their neighboring sections. The search did not establish that the finite numerical minima are new. The reductions place them in familiar frameworks.

- Decision tree depth and minimal inconsistent samples, classification obstructions and fixed weight promises
- Dual Helly number, consistency dimension, hollow star, coVC and bounded-depth decision trees
- Strong specifying sets, nonmembership certificates, extended teaching dimension, juntas and partial Boolean functions

Bibliographic records are in [sources.bib](sources.bib).
