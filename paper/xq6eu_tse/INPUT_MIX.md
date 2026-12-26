# How much can changing the frequencies of the eight calls change the result?

This [locally planned](INPUT_MIX_PLAN.md) retrospective analysis holds the registered 30 projects, three implemented profiles, all choices, true-request weights, checks and executed inputs fixed. Within each project, give the eight withheld calls a common distribution in every condition. We ask how large the **mean** can be under different limits on that distribution. These are deterministic bounds on fixed data. They are separate from the registration and its project bootstrap.

## Findings

Dropping **any one** of the eight withheld calls per project and giving the remaining seven equal weight leaves hidden minus stated risk between **−0.897 and −0.659 percentage points**. Each project can omit a different call. No such omission reverses the sign. More concentrated frequency shifts can reverse it.

| Change allowed within the observed support | Hidden minus stated, pp | Hidden minus posterior, pp |
|---|---:|---:|
| No change | −0.750 | +3.274 |
| Omit one per project, redistribute evenly | [−0.897, −0.659] | [+3.032, +3.667] |
| Move at most 1/8 in each project | [−0.958, −0.542] | [+2.719, +3.830] |
| Move at most 1/8 on average | [−1.188, −0.188] | [+2.250, +4.278] |
| Arbitrary frequencies on these calls | [−1.389, +0.278] | [+0.528, +4.972] |

A positive difference favors the arm with more information. Each column and endpoint is optimized separately. The second contrast, hidden minus posterior, differs from the paper's stated minus posterior comparison.

The smallest common **cap** per project that permits an average of zero for the first contrast is **23/48** (47.92% of probability mass). The smallest **mean** distance is **3/16** (18.75%). These are different restrictions. In one certificate of the latter, nine projects change, with one moving 7/8 of its mass. This is an extreme construction chosen using the recorded outcomes. It does not estimate actual call frequencies. Neither restriction allows the hidden minus posterior contrast to reach zero on these inputs. None addresses a new argument, a different caller or profile, unmodified Rnj, or the equivalence of output strings to user harm.

## Calculation

Let $v_{ji}$ be hidden minus comparison-arm loss on call $i$ in project $j$, averaged over the same request distribution, presentations and profiles as in the balanced experiment. The script first compares each selected-file execution with each explicit execution using its typed record, including exception classes. It verifies both stored execution orders, agreement of both files with their own explicit settings, and complete valid choices.

As a cross-check, $v_{ji}$ also equals $c_j$ on distinguishing calls and zero otherwise. For a unique observation $c_j=0.4(u_j-v_j)/m_j$, with $u_j,v_j$ the numbers of correct and contrary switches across rates. The pair count $m_j$ is 24 for stated or 48 for posterior with both row orders. A shared calibration has $c_j=0$. The script checks both representations for all calls. Every balanced project contrast agrees with the independent score.

For a distribution $w_j$ over these calls,

$$D_j(w_j)=\frac12\sum_i|w_{ji}-1/8|,\qquad
G(w)=\frac1{30}\sum_{j,i}w_{ji}v_{ji}.$$

The greatest distance is 7/8, attained by placing all mass on one call. To maximize $G$, take mass from the smallest values first and send it to a largest one. Proof by exchange: switching a recipient to a larger value or a donor to a smaller available value cannot reduce the objective or increase the moved mass. Each donor has only 1/8. With a common cap $b$ on each $D_j$, these moves can be optimized independently. To minimize, maximize the negated values.

For a constraint on the **mean** $D_j$, rank all feasible increments by their marginal gains across projects. The same exchange argument rules out using a lower gain while a higher one remains available. Higher gains in a given project are already first. No recipient needs more space than the 7/8 it has. The sharp curves are piecewise linear. Their possible breakpoints have spacing 1/8 in the common-cap case and 1/240 in the pooled case. Interpolate at that finer resolution for a pooled crossing. The [display grid](results/mix_bounds.csv) reports 1/8 spacing for both.

A second certificate uses only the two distinct levels possible in each project. For an upper endpoint, write $s_j$ for the difference between the maximum and minimum, and $p_j$ for the original mass strictly below the maximum. The gain in that project is at most $s_j\min(p_j,D_j)$. The cap gives the corresponding bound with $b$ in place of $D_j$. For a mean limit $b$, any nonnegative price $\lambda$ bounds mean gain by

$$\lambda b+\frac1{30}\sum_j p_j\max(0,s_j-\lambda).$$

This follows by splitting the reward for each transported unit into at most its price plus the positive excess over the price. Minimizing over zero and the finitely many slopes suffices because this bound is linear between slopes. Both analytical bounds agree with every attaining distribution saved here, including the zero crossings.

## Reproduction

Run from the repository root, with Python 3.11 and no network.

```sh
python3.11 -ISB paper/xq6eu_tse/input_mix.py
python3.11 -ISB paper/xq6eu_tse/test_input_mix.py
```

The independent integer check enumerates all 6,435 nonnegative eight-tuples summing to eight per distinct sorted value pattern, reusing equivalent tuples. One unit weighs 1/8. A dynamic program maximizes over all allocations of the pooled budget, including unused mass. The endpoints agree exactly at every integer breakpoint. Fraction arithmetic is used through comparison and interpolation. Output decimals are rounded for presentation.

- [Call contributions](results/mix_calls.csv) use execution indices 2–9, corresponding in order to withheld positions 1–8. Indices 0 and 1 remain calibration and check.
- [Block totals](results/mix_blocks.csv) include every arm and distinguish the shared case, where directional counts are inapplicable and set to zero.
- [Thresholds and omission ranges](results/mix_zero.csv) distinguish impossible zero crossings by an empty value.
- [Attaining distributions](results/mix_witnesses.csv) give 66 certificates covering both ends of all 32 reported ranges and both feasible zero crossings. Each certificate has 30 rows. The tests recompute the distances and means from the raw per-arm losses, without calling the optimizer.
- [Metadata](results/mix.json) bind the local plan. [Release-test arguments](results/upstream.json) address a separate issue, the behavior of the same clients beyond the eight inputs.
