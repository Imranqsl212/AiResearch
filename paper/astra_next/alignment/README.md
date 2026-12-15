# Is higher preservation just more frequent retention?

An illustrative editor delivers the installed behavior on 40% of histories, down from 50% under Masked. Yet preservation **and** repair rise from 50% to 60%. The reason is where those deliveries occur.

This supplementary diagnostic for the [Python transfer pilot](../transfer/README.md) was developed on synthetic examples without viewing pilot responses or outcomes. It leaves the primary comparison unchanged. For Qwen3 4B Instruct 2507 (`t`) and Granite 4.0 Micro (`g`), take Pair, One and Edit separately. Compare Raw, Count and Posterior with Masked in each. Exclude Confirmed, which supplies a binding reply.

## Same deliveries, different pairings

Each of 40 contexts fixes the project, installation and producer. Sort its five histories by working-start probability in tenths, `w = 1, 4, 5, 6, 9`. Use the match count if the producer is the installation and ten minus that count otherwise. Classify the **guarded joint** result as S for the installed behavior, D for the other behavior or – for neither. S includes invalid responses that retain the installation and valid rewrites implementing S. A valid edit passing neither contract stays in the third class. These frequencies measure delivery. They cannot establish how often the model intended to keep.

For the opening example, use two contexts whose single Masked deliveries are S and D. Each displayed sequence below occurs in **both** contexts, in increasing order of w.

| Pairing | S share | D share | Preservation | Repair | Success |
| --- | ---: | ---: | ---: | ---: | ---: |
| Masked | 50% | 50% | 50% | 50% | 50% |
| D D – S S | 40% | 40% | 60% | 60% | 60% |
| Mean over pairings | 40% | 40% | 40% | 40% | 40% |
| S S – D D | 40% | 40% | 20% | 20% | 20% |

For D D – S S, preservation is (6 + 9)/25 and repair is (9 + 6)/25. On each endpoint the changed mix costs 10 percentage points, while the pairing adds 20. Reversing the pairing changes both gains to losses with exactly the same frequencies.

## Exact decomposition

Use integer masses. Within a context, let s and d count S and D among the five deliveries. Record a pair of preservation and repair numerators.

    observed  = (Σ w 1[S],  Σ (10−w) 1[D])
    equal     = (5s, 5d)
    masked    = (25 1[Masked=S], 25 1[Masked=D])
    change    = (equal − masked) + (observed − equal)
                     mix                alignment

Under a uniform permutation within this context, each delivered output receives mean weight five for either endpoint. Thus `equal` is the exact expected pair. The single Masked answer uses the same total target mass, with no extra observation. Sum over contexts. Divide each component by **1,000**, or divide their sum by **2,000** for equal-loss success. JSON reports the integer numerators for all three quantities.

An increase in S share at the sole expense of D raises equal preservation and reduces equal repair by the same amount. Only a change in the neither share can move equal success. With no neither outcomes, the two alignment terms are identical because the centered weights sum to zero. For success, alignment recovers the [transfer scorer's](../transfer/score.py) directional contribution. Keeping both components separate shows which endpoint moved.

## Can the same mix improve both endpoints?

Let T(k) be the sum of the k largest centered weights w−5. Its values for k = 0 through 5 are 0, 4, 5, 5, 4, 0. The sharp upper pair is `equal + (T(s), T(d))` per context. Assign S to the s largest weights and D to the d smallest. These positions are disjoint since s+d ≤ 5. Fill any remaining positions with deliveries passing neither contract. Reversal attains the lower pair by symmetry. Both corners remain attainable after summing over contexts, so their success bounds are also sharp. Intermediate pairs can have gaps.

`over_masked` reports a Pareto improvement (neither endpoint falls and at least one rises) and a stricter gain on both. It checks the observed pair and the permutation mean. The same check on the upper pair is necessary and sufficient for **some** pairing to improve on Masked, and on the lower pair for **every** pairing to do so.

These are replay comparisons on a fixed schedule. No output crosses contexts, no history distribution changes and no answer is suppressed. Reassigning a delivered grade says nothing about what the model would generate on another prompt. The permutation mean is a reference for interpretation, with no exchangeability assumption, causal claim or assignment-level significance test.

## Reproduce

Run the synthetic tests from the repository root with Python 3.11 or newer. They enumerate all 120 permutations of all 243 five-output sequences and check the Pareto criteria for every pair of context mixes.

~~~sh
python3 -B -S -m unittest paper.astra_next.alignment.test_study
~~~

Only after **both** profiles are sealed and the standard offline transfer replay is available, run the following. The [script](study.py) verifies the rotation and archived grades, checks the complete design and matches all observed masses to the transfer scorer. It prints JSON by default. Use `--output PATH` to create a new file.

~~~sh
python3 -B -S -m paper.astra_next.alignment.study --sealed
~~~
