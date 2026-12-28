# Does balancing requests and reliability in aggregate suffice?

## Scope fixed before the new calculation

27 December 2026 UTC. A retrospective challenge to the interpretation of XQ6EU. The primary results, individual project signs, [low and high rate contributions](../paper/xq6eu_tse/results/h1_decomposition.csv), information benchmark and [cost sensitivity](XQ6EU_COSTS.md) are known. Keep it separate from the journal article, the original registration and the other planned studies.

The [actual prompt](../paper/caller_study/revision/intent/schedule.py) specifies both settings and both rates as equally likely and independent. We can condition on subsets of that exact finite experiment or reweight the recorded decisions. We cannot recover how an assistant would answer if told a different distribution. Do not claim a different registered effect, observed user frequencies or a new independent experiment. Use no extra calls. Do not fit weights as a correction.

1. In each project compute the hidden-minus-stated loss conditional on every pair of requested file and true rate. Preserve all three implemented profiles with equal weight, the runner's actual probabilities, the eight calls and four layouts. Recover the full panel and known rate contributions by averaging. Compare two reconstructions, one starting with the archived answers, the other with the paper's decision join and call distances.
2. Show the panel contrast if the same fraction q of calls in each project is drawn from the high-rate stratum, keeping request independent. Find the zero and explain the conditional contributions. Separately compute the value of learning the exact rate to an ideal decision maker **who knows the reweighted law**. Compare with the five-point design benchmark as a descriptive scale only. Check its envelope against enumerated decision rules for hidden and stated evidence.
3. Restore equal panel shares of the four request–rate pairs and equal project weights. Within a project let each pair have probability between (1−e)/4 and (1+e)/4, for 0 ≤ e ≤ 1. Find sharp limits and the smallest e that can erase the negative contrast. Address three cases of possible composition. (a) vary only rate prevalence, keeping requests uniform and independent, (b) vary only the association between request and rate, keeping *both* within-project margins uniform, (c) allow all reallocations respecting the box and the panel margins. Cases (a) and (b) are different restrictions inside (c). Report full ranges, constructive examples and exact certificates for the bounds. Signed changes in the margins of opposite projects must compensate. No new tests of significance or claims about typical shifts.
4. Check the mathematics on small synthetic panels and the full cohort, including degenerate effects, swaps of the physical numbering, invalid tables and both optimization directions. Retain the finite proof in code and expose rational witnesses on demand rather than storing expanded data.

## Results on the recorded choices

Local plan `b3240ad2`. **A common change in the frequency of the two rates has a very different effect from sorting the same cases across projects.** Under the registered law neither happens. Distinguish all the calculations here from uncertainty in project sampling, misclassification of outputs or feedback from a different prompt.

### One rate mixture for every project

The hidden-minus-stated effect conditional on the 0.1 runner is +1/3600 in loss units (+0.02778 pp). Conditional on 0.9 it is −11/720 (−1.52778 pp). The original half weights give −0.75 pp. The linear contrast in a reweighted set of archived decisions is

    G(q) = (1 − q) / 3600 − 11q / 720 = (1 − 56q) / 3600.

Only a high-rate share q below 1/56, about 1.79%, gives a positive difference. In particular, the negative average in these records cannot be attributed to poor relative performance solely on the low-rate stratum. Both conditions use the same underlying request weights within a comparison. A hidden choice is reused under both rates.

How much could disclosure help a decision maker who **knew** this mixture? With distinct calibration results, following the observed option when the rate is hidden has error 0.9 − 0.8q. Reversing it has error 0.1 + 0.8q. Given the rate, the optimal choice errs with probability 0.1. Shared observations provide no such advantage. Among the 30 × 8 withheld positions, 149 distinguish the files in projects with distinct calibration results. Thus the ideal reduction in mismatch is

    V(q) = (149 / 240) × 0.8 × min(q, 1 − q).

It peaks at 24.83333 pp under equal mixing and reaches at least five pp only on [15/149, 134/149], about [10.07%, 89.93%]. This is a theoretical comparison of optimal rules. It is unrelated to the number of study responses or the uncertainty of an observed gain. The crossover of G is outside that range.

### The same aggregate four cells, sorted differently

Label the cells by (requested file, rate), in the order (0,0.1), (0,0.9), (1,0.1), (1,0.9). Keep the average of each column at 1/4 and each project at weight 1/30. The three cases restrict which cells can increase together in any project. In all three, the exactly attainable interval in pp at a given e is −0.75 ± e × radius. The word “radius” here denotes a deterministic reweighting limit. It has no sampling interpretation.

| Within-project restriction | Radius at e = 1 (pp) | Range at e = 1 (pp) | Smallest e for zero | Cell weights at that boundary |
|---|---:|---:|---:|---:|
| Rate mix only | 2.01389 | [−2.76389, +1.26389] | 54/145 | 15.68966% and 34.31034% |
| Association only | 2.29167 | [−3.04167, +1.54167] | 18/55 | 16.81818% and 33.18182% |
| Any mix inside the bounds | 4.40104 | [−5.15104, +3.65104] | 144/845 | 20.73964% and 29.26036% |

The last row permits moving each cell by about 4.26 percentage points from 25% in each project, in specifically coordinated directions chosen *with knowledge of the answers*. A smaller maximum displacement cannot reach zero. Even at the extreme e = 1, no such reweighting reaches a five-point gain on these fixed decisions. Aggregate balance alone does not imply the negative result. The [actual design](../paper/xq6eu_tse/PROTOCOL_MATRIX.md) supplies the stronger within-project balance. The chosen weights are counterexamples, without any claim about their prevalence.

### Checking sharpness

In a single project let c be the four conditional loss differences in units of 1/960. That denominator is three profiles × four layouts × ten runner tickets × eight calls. For each arm the runner either uses the requested setting or the other one. Its calibration output determines which archived choice to use. Precomputed typed comparisons determine the loss. The second computation instead starts with the [joined replies](../paper/xq6eu_tse/results/sort_links.csv), posterior weights and [number of differing calls](../paper/xq6eu_tse/results/roster.csv). Both give all 120 signed integers exactly.

For e > 0 write a cell weight as (1 − e + 2e x)/4. The four x values in each row are between zero and one and sum to two. Each column sums to fifteen. In the rate case each row is a mixture of its two rate pairs. In the association case the extremes are the two diagonals of the request-by-rate table. In the unrestricted case a linear row score is largest by placing a unit on each of the two highest entries. A candidate allocation computed by dynamic programming selects a pair per row with exactly fifteen occurrences of every column.

To prove the candidate also bounds fractional assignments, subtract the same four prices from every row of c. The adjustment to the total score is constant because the column sums are fixed. In column order the prices are (0,0,0,0), (70,0,0,0) and (−5,−41,−5,0), respectively. After subtraction every selected pair maximizes its adjusted row score among the allowed pairs. No fractional row can score higher. The joint allocation attains this bound. Complementing every pair gives the lower endpoint and scaling e preserves the margins. These prices are mathematical certificates in the integer score scale, with no financial interpretation.

### Verify offline

The [script](xq6eu_mix.py) reads the frozen S8 archive and prints reduced fractions. Its JSON output also includes the zero-producing weights and integer certificates. The [checks](test_xq6eu_mix.py) verify both signs, compare all project contributions with the published values, enumerate ideal rules over 104 mixtures and test small synthetic problems by exhaustive allocation.

~~~sh
python3.11 -ISB reproduction/xq6eu_mix.py
python3.11 -ISB reproduction/xq6eu_mix.py --json
python3.11 -ISB reproduction/test_xq6eu_mix.py -q
~~~
