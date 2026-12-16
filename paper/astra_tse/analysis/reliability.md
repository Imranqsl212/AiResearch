# When does the original rule stop helping?

The original comparison assumed equal demand for the two reference settings and a correctly identified sampling regime. This analysis, designed after the results were known, holds the [observed calls](../holdout/README.md) fixed and changes both assumptions. It supplies no estimate of client preferences or reporting errors.

## Two quantities a maintainer would have to assess

Write **a** for the probability that the client wants the reference release to run with the literal of the *alternative* file on the destination. The complement refers to the destination's installed literal. The settings describe values, even if neither file can reproduce the requested result. A client explicitly asking for the reference default has a = 1 because the two versions have opposite default values.

The true regime, equally likely to have q = 0.1 or 0.9, determines how often the reference probe uses the client's setting. Independently exchange the reported regime with probability **d**. The actual result remains unchanged. The two rates a and d are the same for both directions and every package. The client setting stays fixed across the four inputs. The selected file must also remain fixed across them.

First apply the two original rules **without changing any decision**. The two calibration inputs, observed result, reported regime and frozen actions have the same meaning as in the primary analysis. Next allow each comparison rule to know a and d and to fit a single action per information set to all four test inputs. These latter minima describe what is possible with hindsight.

## Why there is an exact answer on this panel

Order the settings by destination default, then alternative. In each row of the loss matrix order files by keep, then switch. An entry of one means mismatch. The [analysis](reliability.py) checks the following properties before using them.

* On 28 of 56 input-direction comparisons the settings require the same behavior. The original actions incur no loss there. If the two files differ on such an input, both rules select the matching file.
* On 14 comparisons the files agree but only one setting matches their result. In ten cases the installed setting misses and in four the other setting misses. The common contribution to mean loss is **b = [10(1 − a) + 4a]/56**.
* On the remaining 14 comparisons, the keep file matches only the installed setting and the switch file matches only the alternative. The loss matrix has zero diagonal and ones elsewhere. The probe identifies the producer, the fixed rule keeps and the informed rule follows the producer under a reported high rate and opposes it under a low rate. Every other test input in these directions accepts both actions under both settings.

The last check matters because the rule cannot change files across the four inputs. If different inputs required conflicting choices for the same setting, summing separate minima over inputs would be optimistic.

The inferred setting is wrong with probability **e = 0.1(1 − d) + 0.9d** under either request. With **w = 14/56**, the fixed rule loses **b + wa** and the informed rule loses **b + we**. Their difference, positive for an improvement, is **w(a − e)**. This simple form depends on the particular loss matrices and frozen actions.

Knowing the two rates gives the best fixed risk **b + w min(a, 1 − a)** and the best informed risk **b + w min(a, 1 − a, e, 1 − e)**. On the comparisons that matter, the reported regime and observed result reduce to a binary recommendation with symmetric error e. The regime alone is independent of the request. There are four mappings from the recommendation to the action. One can always keep, always switch, take the recommendation or invert it. Each works with a single file across the four inputs. For d above one half, inversion can help when the error rate is known.

For example, if only one client in twenty wants the other literal and d = 0, the unchanged rule loses 1.25 percentage points relative to the fixed file rule. The best rule knowing that prior ignores the result. At a = 1, the uniformly calibrated comparison can suggest a gain of 22.5 points even though the best fixed file already matches the best informed decision. The likelihood describes how the display was generated. Its value depends on which decision was possible without it.

## Reproduction

The [grid](../results/reliability.csv) enumerates a and d in steps of 0.05 from zero through one. Fractions retain the exact denominators. The [selected scenarios](../results/reliability.json) are labeled illustrations from that grid. The [independent calculation](../checks/reliability.py) reconstructs the earlier and test calls, draws each of the ten cards under each true regime, then either exchanges or preserves the reported regime. It minimizes the cost of one file over all four inputs for each observable information set. It does not read the loss grouping or the closed-form expression.

```sh
python3.11 -B -S -m paper.astra_tse.analysis.reliability
python3.11 -B -S -m paper.astra_tse.checks.reliability
```

The 441 rows are assumptions on one panel. There are still seven packages and 28 new inputs. Error rates correlated with the output or client preference and changes in the distribution of program inputs require a different analysis.
