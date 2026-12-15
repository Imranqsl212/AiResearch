# When a truthful output does not identify what ran

A caller passes the text "false" into the U05 converter. Either mode returns false. Rejecting an edit because this example did not change can discard the exact requested function. Pass the string "None" instead. One mode now returns false and the other null.

## Count the inputs before applying a rule

The first example in each task was selected to distinguish the reference programs. The [inventory](counts.json) counts identical returns in three groups. Each entry counts inputs, once per task, with a common comparison for the typed JSON returns. We retain input object order. For C01, sorting a dictionary before evaluating the unsorted variant would remove the distinction.

| Task set | First example | Other calls without keywords | Other calls with keywords |
|---|---:|---:|---:|
| Six earlier adapters | 0/6 | 8/24 | — |
| JavaScript | 0/28 | 79/196 | — |
| Go and Java | 0/16 | 36/144 | — |
| Python functions | 0/10 | 121/292 | 68/68 |
| Additional release pairs | 0/4 | 51/128 | 7/16 |
| **Total** | **0/64** | **295/784** | **75/84** |

The other 784 non-keyword calls form our sensitivity pool. At least one gives a shared result in 59 of 64 tasks. All tasks have a distinguishing call in the pool too. For U01–U10 adding the first examples recovers 121/302 from the [option study](../mechanical/README.md). The [source lineage count](../lineage/README.md) also includes 208 constructed explicit overrides. They were designed to preserve the same behavior and are outside all three columns. These targeted examples cannot estimate the prevalence of shared results in production.

## A gate with a missing premise

The [original gate](../deploy/README.md) assumes distinct reference values. In this pool it would reject the *correct alternative* on 295/784 inputs in either direction, for either producer. The replay uses the two exact reference returns, even when the study never asked a model to attempt an edit. No frozen grade changes.

For a public input with two possible programs, write u for the installed value, d for today's reported value and v for a proposed replacement. Assume successful deterministic returns and that d is truthful. Reject a known failure to return a required value before this comparison.

| What is known | The replacement could implement the other behavior exactly when |
|---|---|
| d differs from u | v equals d |
| d equals u, and distinctness is certified | v differs from u |
| d equals u, and equality is certified | v equals u |
| d equals u, and the relation is unknown | Any v remains possible |

Each condition concerns **this call only**. If d equals u, one consistent world assigns the observed run to the installation and the other reference return to v. This proves sharpness when no other restrictions are available. The unknown case can protect every correct alternative only by giving up a veto. The [function](rule.py) implements all four rows. It preserves every true alternative on 932 inputs, crossed with two directions and two producers, with and without certification. Passing a check cannot establish correctness elsewhere.

## What one bit buys

Draw one input uniformly from a task's sensitivity pool, independently of the customer and producer. Let both requirements be equally likely. The selected program matches the request with known probability q in either direction. Both return functions are known. Use the five equally weighted q values .1, .4, .5, .6 and .9. With symmetric error cost and a choice between ready programs, knowing the producer gives success max(q, 1−q), averaging .70. When returns coincide there is no selection information in the value and success falls to .50. The probability of a shared return times .20 is exactly the value of disclosing who ran, averaged over q. This identity has two possible values. It need not identify what the customer wants.

| Sampling weights | Shared display | Optimal success | Gain if producer disclosed | Shared on all four draws |
|---|---:|---:|---:|---:|
| 784 inputs equally | 37.63% | 62.47% | 7.53 points | 1.59% |
| 64 tasks equally | 36.00% | 62.80% | 7.20 points | 0.66% |
| 29 project roots equally | 38.76% | 62.25% | 7.75 points | 1.44% |

Choose the task once, then draw from it without replacement. The first row weights tasks by their input counts. The last gives each task in a project equal weight within that project. The four-draw column measures failure to distinguish the **same** producer. No observation is a model accuracy estimate.

## Ask, identify the program or try another input?

Suppose the first return was shared. The caller can ask the customer for a perfect answer, buy the identity of the original producer or request further returns from that exact program in a random order. Let r = min(q,1−q), c be the price per extra probe and L the question fee. The label costs B. All prices are nonnegative fractions of the cost of a wrong decision. Inputs are drawn uniformly without replacement. Their identities cannot be chosen. We know D of the remaining N inputs distinguish the versions, and recognize a distinguishing observation at once.

For D > 0 compare four losses.

* Guess at cost 1/2.
* Ask at cost L.
* Read the identity at cost B + min(r,L).
* Replay until the first distinction at cost c(N+1)/(D+1) + min(r,L).

If D is zero, omit replay. With k probes the chance of missing every distinction is $\binom{N-D}{k}/\binom{N}{k}$. The D successes split the failures into D+1 equally distributed gaps, so the first hit takes $(N+1)/(D+1)$ draws in expectation. Conditional on a miss the next chance of success increases. The incremental gain from trying once more conditional on reaching that step equals the remaining hit probability on the next draw times the value of identification, less c. This changes sign at most once, from negative to positive. Some endpoint of the allowed range must therefore maximize expected value. Randomizing a horizon cannot improve it. The [independent recursion and counterexamples](../retry_audit/README.md) cover history-dependent choices, advance payment and incomplete knowledge of D. See also the [literature and derivation](../display_sources/README.md).

Take c = .08, B = .13 and L = .26. After a shared result at q = .9, C07 has six distinguishing inputs left out of six. Replay costs .18 including residual error. U05 has 12 left out of 27. Replay now costs .2723. Read the identity for .23 instead. At q = .6, ask in both cases. Across 59 tasks that admit a shared result, at either extreme 53 favor replay and six favor reading the identity. At the three central rates all 59 favor asking. Over all 64 tasks and five rates, including distinguishing first calls, adding both options to immediate action and asking reduces expected cost from .21904 to .21210. Free identity reduces it to .196. These prices illustrate the thresholds. No client or service was charged.

If the number of distinguishing inputs is unknown, stopping after a miss can be optimal. With ten inputs, D equally likely to be 1 or 10, q = .9 and c = .14, remove both the label and question offers. Trying once costs .42 in expectation. Insisting on a distinction costs .555 and guessing costs .50.

## Run the calculation

~~~sh
python3 -B -S -m paper.astra_next.observability --task U05 --q .9 --probe .08 --identity .13 --client .26
python3 -B -S -m paper.astra_next.observability --pool 6 6 --q 3/5 --probe .08 --client .26
python3 -B -S -m paper.astra_next.observability.study
python3 -B -S -m unittest -q paper.astra_next.observability.test_study
python3 -I -B -S paper/astra_next/display_audit/check.py
python3 -I -B -S paper/astra_next/retry_audit/verify.py
~~~

These are offline reference and cost calculations developed during data collection without inspecting any Python transfer responses. The [independent reference audit](../display_audit/README.md) checks the underlying returns. The calculator accepts decimals or fractions and reports every tied minimizer. Supply prices in units of an error. Omit a price to remove the corresponding service. The custom pool option starts **after** a shared display. No new programs run.
