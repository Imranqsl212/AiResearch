# When one error is enough

The [original mode](README.md) looks for a large error rate. A smaller experiment suffices to falsify perfect fit by a **single deterministic tree with at most d adaptive reads per row**. It answers a weaker question. Each query says whether two labels in one column agree. The rules may know the entire support, including modes, labels, programs and every other field. These other fields must be constant on that support. The tree cannot also observe a trial ID, order information or a further feature of the log. It must use the same decision rule across assignments.

## Try the five-read test

Run in a fresh directory from the repository root, using Python 3.11 or later. No model is called.

~~~sh
work="$(mktemp -d)"
python3 -B -S -m paper.astra_next.depth_lab export 5 "$work/block" --one-error --task C35 --producer 1
python3 -B -S -m paper.astra_next.depth_lab demo "$work/block"
python3 -B -S -m paper.astra_next.depth_lab score "$work/block"
~~~

The scripted KEEP respondent agrees with the lower-risk rule on 6 of 19 calls. The best tree with five queries agrees on 18 of 19. For 10 histories of each label, add --balanced to export and use a new directory. KEEP then agrees on 10 of 20, and the best tree on 19. The [collection instructions](README.md#collect-new-answers) are unchanged. The manifest binds the choice of objective and verifies old exports without rewriting them. Each row receives unit weight.

## Available tests

Each entry in the first two numeric columns gives a support size. A balanced set contains the same number of four- and six-match rows. The last two columns give the smallest sizes that force the **largest possible error fraction** under equal row weights, with or without class balance. Be careful interpreting high scores on the smaller sets.

| Reads | One error | One, balanced | Largest fraction | Largest, balanced |
|---:|---:|---:|---:|---:|
| 1 | 3 | 4 | 5 | 10 |
| 2 | 4 | 6 | 10 | 10 |
| 3 | 7 | 8 | 30 | 30 |
| 4 | 10 | 10 | 60 | 60 |
| 5 | 19 | 20 | 210 | 420 |
| 6 | 30 | 30 | 420 | 420 |
| 7 | 50 | 50 | 210 | 420 |
| 8 | 98 | 98 | 420 | 420 |

The first two columns are minimal at all eight depths. See the [small-case reductions](../adaptive_once/README.md), proofs at [five](../adaptive_middle/README.md), [six](../adaptive_middle/six.md) and [seven](../adaptive_middle/seven.md), their audits at [five](../middle_audit/README.md), [six](../middle_audit/six.md) and [seven](../middle_audit/seven.md), and the [eight-query bound](../adaptive_verify/README.md). For one common set of positions, [the minima differ](fixed.md).

Balance forces the odd minima up by at least one. At depth two, the four-row exception requires a center and three opposite rows. A balanced support then takes at least six. At depths one to three, start from a word with five ones. Flip one of the first d+1 ones or one of the first d+1 zeros to give 2(d+1) distinct rows. Along the path of center answers, at least one word of either class survives through d reads. The [balanced constructions](../adaptive_once/README.md#constructions) supply the other depths.

## Why the distinction matters

On every listed one-error set, for any chosen row a tree can be correct everywhere except that row. A randomized reader can sample its exceptional row uniformly. For example, on the balanced five-query support its probability of agreement is 19/20 on **each** row. An observed perfect score does not rule out this randomized procedure. Use a [private experiment](../challenge/README.md) for a statistical test against a fresh draw. The supplied interventions say nothing about what a neural model actually computes.

A test with all possible single mistakes is a hollow star. The minimum for the fixed target is a target-specific strong specifying set size. See the [definitions and comparison with fractional tests](../related_update/obstructions.md).

The [data](compact.json) give the ten-bit histories, weights by class, optimal losses at every depth and number of possible sole errors at the requested depth. The numbered bits are reversed for export to keep bit zero in the first column. The export then uses the same fixed within-context permutation as the panel. The verifier constructs the supports and solves all split subproblems. Lower bounds for minimum sizes use the separate proof files above.

~~~sh
python3 -B -S -m paper.astra_next.depth_lab.compact
python3 -B -S -m unittest paper.astra_next.depth_lab.test_compact
~~~
