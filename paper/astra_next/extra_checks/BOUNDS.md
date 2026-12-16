# Can stricter tests change the main conclusion?

On the ten Python projects, no additional requirement in the class below can give Qwen3 the planned five-point gain in guarded preservation. **The best possible gain is two points.** The sign of the estimate can change. If bad examples must fail, the most favorable contrast is a loss of 2.4 points. Granite stays at zero throughout.

This [question](BOUND.md) came after inspection of the results and examples. It is about stricter evaluation of fixed deliveries, with the original scores unchanged. The bounds are not confidence intervals or an assessment of future repairs. [Derivation](bounds.py) · [Exact file keys and witnesses](bounds.json) · [Independent enumeration](enumerate_rules.py)

## Which rules?

A tester may reject any otherwise passing non-reference file. It must give one answer for the same installed mode, task and resulting source bytes, regardless of evidence view, client, model, time or reply format. It cannot award a new pass, change a mode, disqualify an exact reference or change the handling of invalid deliveries. A newly rejected file loses credit without fallback. We allow arbitrary verdicts, including ones a practical functional test may never produce. Excluding a contrast under this larger class also excludes it under any subset.

Every Edit assignment stays in scope, 720 per profile. Of 1,440 assignments, 1,078 matched a mode. All matched the installed one. Of those, 845 were exact and 233 produced **15** distinct other files. Qwen3 produced 14 of these files in 161 assignments, Granite two in 72. They share one file. Two have exactly the reference syntax tree. The other 13 differ only in the docstring after parsing. Nine of the 15 have [incorrect or unusable examples](READERS.md). No additional rule here can affect repair. Both repair margins are met trivially at zero repairs.

## A hand calculation

Raw has 200 assignments and 1,000 tenths of expected working starts. Masked has 40 assignments and 200 tenths. Let R and M be the **passing** working mass on a particular file in those units, before the extra requirement. Rejecting this file adds `5M − R` to the Raw minus Masked numerator over 1,000. The seven nonzero terms for Qwen3 are below. Every Granite term is zero. SHA-256 prefixes identify the resulting source bytes.

| Project | Key | New example problem | Change per 1,000 on rejection |
|---|---|---:|---:|
| more-itertools | `c30064b` | Yes | +19 |
| more-itertools | `d8e7aa6` | Yes | −19 |
| colour | `07686d6` | Yes | −1 |
| colour | `299bf1f` | Yes | +25 |
| colour | `af7eca9` | Yes | −24 |
| boltons | `04aab6b` | No | +25 |
| boltons | `694d24e` | No | −34 |

Start at −49 for guarded scoring. Add every positive term for the maximum, every negative term for the minimum. The extrema are attainable since each chosen subset can be the list rejected by a single file rule. Forcing every bad example to fail locks both cancelling groups at zero. The two remaining terms are +25 and −34. Strict scoring starts at zero and uses exactly the same terms.

The table gives **endpoints in percentage points**. It does not imply that intermediate numbers are attainable. “Examples” forces all nine files with new example problems to fail but leaves the other verdicts free. Always accepting identical syntax trees leaves the endpoints in both columns unchanged. Allowing a fresh decision on each repeated delivery gives a larger, response-dependent class in the last column.

| Qwen3 contrast | Original | Common file rule | Examples | Per response |
|---|---:|---:|---:|---:|
| Guarded Raw − Masked | −4.9 | −12.7 to +2.0 | −8.3 to −2.4 | −28.3 to +17.6 |
| Strict Raw − Masked | 0 | −7.8 to +6.9 | −3.4 to +2.5 | −23.4 to +22.5 |
| Guarded Count − Masked | +5.0 | −10.0 to +20.1 | +5.0 to +10.1 | −17.4 to +27.5 |
| Strict Count − Masked | +1.6 | −13.4 to +16.7 | +1.6 to +6.7 | −20.8 to +24.1 |
| Guarded Posterior − Raw | +4.8 | −8.3 to +20.8 | +4.3 to +13.2 | −15.7 to +28.2 |
| Strict Posterior − Raw | +4.9 | −8.2 to +20.9 | +4.4 to +13.3 | −15.6 to +28.3 |

One common rule makes the Qwen3 minus Granite bounds on the primary contrast identical to the Qwen3 bounds. With a separate verdict per response Granite alone can range from −10 to +10 points. Choosing different verdicts for repeated copies permits a tester to favor a treatment directly. Under strict scoring, even one common rule can create an apparent five-point gain, with no repair. This counterexample is one reason to report absolute repair.

A rule rejecting **only** the nine problematic files gives −4.9 guarded and zero strict for Raw minus Masked. Requiring exact bytes gives −5.8 and −0.9 points respectively. Accepting only exact syntax trees gives the same contrasts as exact bytes. Levels can change even when contrasts do not.

## What if the project mix changes?

The owner omissions were in the question. The following extension to arbitrary project weighting came after seeing the extrema. Within each project keep the original balance of starts, producers and counts. Write `w4`, `w5`, `w8` and `w10` for the weights of more-itertools, Python-Markdown, colour and boltons. All ten project weights are nonnegative and sum to one. Let `p` be the same probability of keeping an installation after any invalid response, from zero (strict) to one (guarded). This interpolates the two scoring policies in expectation.

The extreme Qwen3 Raw minus Masked differences in **percentage points** are

~~~text
maximum   19 w4 − 49 p w5 + 25 w8 + 25 w10
minimum  −19 w4 − 49 p w5 − 25 w8 − 34 w10
~~~

When examples must be correct, delete the `w4` and `w8` terms. Project contributions add because no verdict straddles projects. Granite stays at zero. These formulae require the same fallback probability across views. A rule choosing fallback based on the response could move the contrasts further.

* Without Python-Markdown the guarded upper bound rises to 69/900, or 7.67 points. No other one-owner omission reaches five. If bad examples must fail the most favorable guarded omission gives 25/900. Even varying fallback and omitting any one owner gives at most 25/800, or 3.125 points. Pallets owns two of the ten projects.
* For the full guarded roster start at equal weights and ask how much weight must move to reach five under **some** common rule. Each unit of weight moved can gain at most 74 points, the range of the ten project maxima. The gap is three points. Shifting exactly 3/74 of total weight from Python-Markdown to colour attains five. This is the smallest total variation distance from equal weights that can do so.
* Requiring the examples raises that distance to 1/10. Transfer the entire Python-Markdown weight to boltons. Doubling the latter's share to 20% is necessary even under strict scoring.

These are deliberately favorable constructions. They neither measure project prevalence nor choose a preferred rule. With a distribution fixed in advance, the same calculation gives a bound for that distribution.

## Reproduce

~~~sh
python3 -B -S -m paper.astra_next.extra_checks.bounds
python3 -I -B -S paper/astra_next/extra_checks/enumerate_rules.py
python3 -B -S -m paper.astra_next.extra_checks.reconcile_bounds
python3 -B -S -m unittest -q paper.astra_next.extra_checks.test_material
~~~

The second command independently reconstructs file bytes from sealed replies without importing the study scorer. It checks all 32,768 verdict sets, 64 with required examples, 8,192 protecting identical syntax and 16 satisfying both restrictions. The third command compares all 256 endpoints, particular rules and relaxed bounds. These programs share the archived grades and example outcomes. They do not invoke a model or run a submitted file.
