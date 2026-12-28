# Why did the stated rate have higher risk?

**Exploratory accounting, 27 December 2026.** These analyses were chosen with the results visible. They describe the implemented profiles, including adjusted Rnj at one third weight. They identify which recorded choices account for the difference. A switch could reflect order, generation variability, instruction compliance or a different response to the example. The design cannot identify a cognitive mechanism. See [Transparent Changes](TRANSPARENT_CHANGES.md) for the loader and execution deviations.

## Follow the same decision under each condition

Use H for hidden reliability, S for stated reliability and P for the separate arm showing a posterior. H1 uses H minus S in expected mismatch on the eight withheld calls. The [paired estimate](results/contrasts.csv) is −0.75 percentage points (pp) with project bootstrap interval −1.3125 to −0.1944. The interval favors H for this fixed mix. Its magnitude falls short of the registered target for an improvement under S.

Each of 684 H replies is aligned with two S replies at the same project, profile, observed result, assignment and menu, once for each rate. Each comparison scores both files with the **same** probabilities of the two true requests for that observation and rate. Each hidden decision is reused. Each of the 90 project–profile blocks has equal weight and splits it uniformly over 16 comparisons for a distinct observation or 8 for a shared one. Thus H and S use 2,052 replies, all valid. The 1,368 alignments and 10,944 comparisons of calls reuse evidence. The analysis unit remains the project.

The [direction rows](results/h1_decomposition.csv) show the arithmetic behind the sign. In 1,210 comparisons the selected file stayed the same. The 158 switches comprised 66 improvements, 82 deteriorations and 10 equal-risk changes. Among the 1,296 informative comparisons both choices were modal in 566, only H in 82, only S in 66, and neither in 582. On the other 72 the two requests were equally likely. “Modal” here uses the rate for scoring, even when the rate was hidden from the model.

* The 66 improvements changed 341 withheld outcomes, contributing +2.3681 pp.
* The 82 deteriorations changed 449 outcomes, contributing −3.1181 pp.
* The 10 equal-risk switches changed 50 outcomes and contributed zero. The requests have equal probability at a shared observation.

On each informative comparison the more likely request has mass 0.9 and its alternative has mass 0.1. A changed call therefore shifts expected mismatch by 0.8 in one direction or the other. All informative comparisons have the same weight. The exact identity is

$$H-S=\frac{(341-449)\,0.8}{30\cdot 3\cdot 16\cdot 8}=-\frac{3}{400}.$$

There were both more deteriorations and more differing calls per deterioration. Let $b=66$, $w=82$, $x=341/b$ and $y=449/w$. A symmetric expansion of $bx-wy$ gives $(b-w)(x+y)/2+(b+w)(x-y)/2$. The first term holds the average number of changed calls fixed. The second holds the average number of switches fixed. In [percentage points](results/mechanism.json), these terms are −0.5912 and −0.1588. This division is an arithmetic convention. It cannot identify an effect of manipulating one factor in isolation.

The separate check accepts both files in 118 switches, covering 586 of the 840 changed calls. Thus each of these 118 changes would pass the check under either request. The [registered false-pass event](results/risks.csv) additionally depends on the selected file and true request. An equal-risk switch alone need not escape a check.

## What information was worth under the design

For project $j$, let $d_j$ be the fraction of eight withheld inputs with distinct typed outcomes. Each candidate matches its own explicit reference on every input. Hence the conditional expected mismatch of file $a$ is $d_j\Pr(T\ne a\mid I)$, where $T$ is the simulated request and $I$ is the available information. The optimal risk is $d_j$ times the smaller request probability.

A fixed file, independent fair choice, or any other valid selection with the rate hidden has expected mismatch $d_j/2$ under this balanced law. At an informative observation, stating the rate reduces the mathematical minimum to $d_j/10$. At a shared observation it remains $d_j/2$. The expected value of this additional information in loss units is $0.4d_j$ for distinct observations and zero otherwise. Menu position, labels and randomization add no information about the request.

The [per-project table](results/theoretical_headroom.csv) uses the same weights for every policy. All projects have $d_j>0$. P05, P10 and P25 give shared calibration results. The other 27 allow an expected improvement. For each of the 648 H replies on these projects, exactly one of the two possible rates would make the other file preferable. At the remaining 36 H replies neither rate makes a difference. The minimum attainable H risk is 34.1667% overall and the minimum S risk is 9.3333%, leaving 24.8333 pp of available improvement. S achieved 34.9167% and missed the optimum by 25.5833 pp. In 664 of the 1,296 informative S decisions the rule strictly lowers expected mismatch. The separate P arm reached 30.8924%, still 21.5590 pp above the same minimum. P changes the representation of known probabilities without changing the information-theoretic minimum.

A feasible rule compares the displayed calibration results to the observation, follows the unique match at 0.9, and selects its opposite at 0.1. On shared results it chooses file 0. It needs the visible options, observation and specified rate. No hidden result enters selection. The distance $d_j$ is used only to evaluate the cost. The [counterfactuals](results/counterfactual_results.csv) retain physical menu order even under letter reassignment. Always choosing the first or second menu item, A or B, file 0 or file 1, the observed file or the other file all yield 34.1667% on average. For the last two policies a shared output falls back to file 0. Following the observation alone incurs 59% at rate 0.1 and 9.3333% at 0.9.

With an oracle that supplies $T$, the available candidates can eliminate all 34.9167 pp of S mismatch. Zero is the unavoidable mismatch due to missing candidate coverage **for these constructed references**. Under the stated information alone 9.3333 pp remains unavoidable in expectation. Neither percentage measures a count of real production defects.

## Check alternative explanations separately

[Each partition](results/h1_decomposition.csv) reconstructs both arm means and hence H1 exactly. Contributions are the stratum contrast times its original design mass. Add rows within **one** axis only. A given switch can contribute to multiple views.

* **Profiles.** OLMo, adjusted Rnj and Gemma contribute −0.8542, −0.1458 and +0.2500 pp respectively. Removing OLMo yields +0.15625 pp. Removing Rnj gives −0.90625 pp. Each omission changes the target.
* **Rate.** At 0.1, risk moves from 43.2917% to 43.2639%. At 0.9 it moves from 25.0417% to 26.5694%. The half-weight contributions are +0.0139 and −0.7639 pp. These H risks condition on the latent rate when evaluating an unchanged H reply. At the high rate OLMo contributes −0.9306 pp, Rnj −0.1667 pp and Gemma +0.3333 pp to the total contrast. The negative high-rate term does not hold across all profiles.
* **Assignment.** With A mapped to file 0 the conditional contrast is −1.8333 pp. With the reverse assignment it is +0.3333 pp. The four assignment by physical-menu cells range from −2.3611 to +0.6944 pp. A sign in a single layout cannot replace the balanced contrast.
* **Invalid responses.** There are no invalid or missing H or S replies. Unit loss for invalid terminals therefore contributes zero. The valid-only result and the bounds treating invalid answers as missing both collapse to −0.75 pp. Under an unchanged-loader requirement the missing Rnj profile leaves bounds of −33.9375 to +32.7292 pp. The [failed control](results/controls.csv) concerns whether some valid letters correctly express the target.
* **Program behavior.** On the 3,432 call comparisons where both candidates agree, either selection incurs zero mismatch. They contribute zero even when the two choices differ. The 528 comparisons with at least one exception contribute −0.0208 pp. Comparing only outcomes where the selected files give different results conditions on a consequence of the decision and cannot define H1.

The exploratory operation grouping reads the primary transformation from the [wrapper specifications](../caller_study/output/Intent/Statistics/Panel/panel.json). “Encode” means writing or translating a structured document, markup, coordinate stream or query (P03–P08, P11, P20, P22, P29). “Display” means rendering for human reading or pronunciation (P02, P15, P23–P26). “Normalize” means transforming a name, filename or URL (P09, P10, P13, P28). “Interpret” means resolving a token, syntax or configuration into a value (P14, P16–P18, P27, P30). “Compute” covers ordering, numerical calculation and container operations (P01, P12, P19, P21). Edge cases such as parsing followed by serialization admit other classifications. These assignments were made after viewing outcomes. They offer no independent evidence for a domain effect. The ten encoding projects contribute −0.7361 pp. Excluding them leaves −0.0208 pp among the other 20. Giving each of the five groups equal weight yields −0.4347 pp.

### If related operations travel together

Equal family weights and sampling intact families answer different questions. The former changes the point estimate. The [whole-family calculation](results/operation_stress.csv) leaves the project estimate unchanged and varies which projects are represented together. Draw five families independently and uniformly with replacement, each carrying all its projects. Divide the total contrast by the number of project occurrences, which varies from 20 to 50. The exact 2.5th and 97.5th percentiles are −1.7105 and +0.2083 pp. These post hoc groups overlap the dependency components and are used separately. Five editorial groupings cannot provide reliable population coverage.

Here is a check by hand. The family totals in the order above are −106, −14, 0, 6 and 6 in units of 1/480 of loss. Any draw containing encoding is negative, even with four positive draws. Excluding encoding and display gives $3^5$ nonnegative sequences, including one all-normalization tie. With a single display, at least three of the other four picks must be positive. That adds $5(4\times 2^3+2^4)$ sequences. Two displays already outweigh any three positives. Thus 483 of the 3,125 ordered resamples are nonnegative. Merely removing encoding need not give a nonnegative mean, since the other four families together still sum to −2 units. The numerical checker reconstructs these counts and both quantiles by multinomial weighting of the 126 unordered outcomes.

## How much reweighting would change the sign?

The [sensitivity table](results/sensitivity_results.csv) retains all project omissions, all connected owner or dependency group omissions and all operation omissions. Removing any one project leaves −0.8621 to −0.6322 pp. Omitting the linked five-project group gives −0.6250 pp. Omitting P09 and P28 together gives −0.8036 pp. Equal weight per dependency component yields −0.68 pp. All recorded owners are distinct.

Two additional checks vary project membership or influence while keeping all three profiles and every within-project pairing fixed.

1. **Deletion.** The [exact enumeration](results/mechanism.json) accumulates counts of subsets by number deleted and remaining signed total in integer units. Every subset of a given size appears once. At least eight deletions are needed for a nonnegative result. Among 5,852,925 ways to omit eight projects, five yield a positive mean and four yield zero. The three largest negative contributions (P06, P29 and P22) account for 36.99% of the sum of negative project contributions. This denominator excludes gains.
2. **Positive weights.** If the largest project weight is at most twice the smallest, the sharp possible mean ranges from −1.2195 to −0.3170 pp. By rescaling, all weights lie in $[1,2]$. Holding the other weights fixed makes the weighted mean monotone or constant in each weight, so an extreme occurs at a vertex. At each count of large weights it suffices to give them to the largest or smallest contrasts. More generally, zero first becomes possible at a maximum-to-minimum ratio of $73/19$ by giving the largest weight to every positive contrast and the smallest to every negative one. This is the ratio of the total magnitude of negative contrasts to the sum of positive contrasts.

### Can two small changes jointly reverse the sign?

This additional stress test was chosen after seeing the estimates. It preserves all 90 blocks and the within-block schedule. We use the same twofold constraint as above, first for the three profiles alone, then for both margins. The weight of a block is proportional to $a_j b_m$, with a common project mix across profiles and a common profile mix across projects. Both $a_j$ and $b_m$ lie in $[1,2]$. This allows up to a fourfold ratio between individual blocks. The registered weights stay equal.

| Variable margin | Lowest H minus S (pp) | Highest (pp) |
|---|---:|---:|
| Project | −1.2195 | −0.3170 |
| Profile | −1.2031 | −0.3750 |
| Product of project and profile | −1.7422 | +0.0288 |

The separate analyses rule out a sign change under their respective constraints. The joint analysis permits a small positive mean. To attain it, double Gemma and double P01, P09, P16, P17, P20, P21, P24 and P30, leaving the other weights at one on each margin. The exact result is $7/24320$ in loss units. For the lower endpoint, double OLMo and P03, P04, P06, P07, P08, P11, P12, P22, P26 and P29. This gives $-223/12800$. These are outcome-selected extremes. They provide no evidence about the prevalence of either mix. Even the most favorable value falls short of the five-point benchmark.

For each fixed profile mix apply the project argument above. With project weights held fixed the same argument applies to the profiles. It therefore suffices to try eight profile vertices and sort projects within each. A separate certificate starts with each reported endpoint $t$. For an upper bound, subtract $t$ from every project–profile contrast, multiply by profile weights and sum within project. For each residual $r_j$, the largest contribution over project weights is $\max(r_j,2r_j)$. The maximum sum over profile vertices is exactly zero. Every denominator is positive, so no larger mean exists and the bound is attained. Reverse signs to check the lower endpoint. [The statement checks](statements.py) also recover both explicit mixtures directly from [the project rows](results/projects.csv).

These are finite sensitivity limits, independent of a sampling model. They do not address selection into the panel, a different candidate set, an unobserved runtime or a deployment population.

## Reproduction and column meanings

Run from the repository or reviewer archive root after [recount.py](recount.py).

```sh
python3.11 -ISB paper/xq6eu_tse/mechanism.py
python3.11 -ISB paper/xq6eu_tse/transitions.py
python3.11 -ISB paper/xq6eu_tse/check_mechanism.py
python3.11 -ISB paper/xq6eu_tse/test_mechanism.py -q
```

[An independent checker](check_mechanism.py) imports no project modules. It uses the archived ledger coordinates, validates raw records and typed outputs, enumerates latent states, recomputes the intervals and directly visits all eight-project omissions. It independently verifies the four joint false-pass cells by outcome in each latent state. Reusing the input ledger, conventions and classification limits independence. It is a second implementation generated with AI assistance.

[The calculation](mechanism.py) validates S8 and reconstructs schedules and typed calls. Its forward calculation enumerates the request, rate and actual runner, groups the resulting losses by visible observation and minimizes over the two files. The conditional calculation uses the common probability weights directly. The [tests](test_mechanism.py) also enumerate every deterministic rule on synthetic observation grids, all nine possible numbers of distinguishing inputs, unknown and invalid outcomes, and small exhaustive deletion and weighting problems. A separate check starts from the archived H and S letters in S8 `Statistics/Prospective/main_ledger.csv`, decodes them using the original assignments and counts outcome differences directly from the saved `Inputs/Executions` records. It recovers the 158 switches and all three counts of changed calls. This is a second derivation from the same experiment. The exact paired decomposition requires fully observed binary decisions. [The primary scorer](recount.py) retains its separate rules for partial data.

* In the decomposition, `mass_pct` uses design weights, `delta_pp` conditions on that stratum, and `contribution_pp` is additive within an axis. Exact fields are fractions in risk units. An empty stratum has zero mass and no conditional estimate. For the four call-level axes (`input`, `candidates`, `behavior`, `call_type`) a pair and its switch can appear in multiple rows. Add calls and weighted contributions there. Input positions run from 1 through 8. All other axes partition the pairs.
* In headroom, `all` and `panel` are aggregates. The contribution column uses the original project and profile mass. Sum either all individual profile-by-project rows or the 30 project rows with profile `panel`. The latter use a single 1/30 weight each. `improvable` counts S decisions whose expected loss strictly exceeds the minimum.
* The counterfactual column `stated_pct` scores the specified policy on the common rate grid. Rows for H, S (panel) and P use the corresponding recorded replies, averaging the two probability-row layouts for P. Positive `vs_stated_pp` denotes lower risk than S. Profile rows refer to S. The low-rate and high-rate columns condition on each rate separately.
* Sensitivity bounds are deterministic ranges in pp. A blank estimate denotes an interval without a point result. The [registered project interval](results/contrasts.csv) is the sampling summary for H1.
