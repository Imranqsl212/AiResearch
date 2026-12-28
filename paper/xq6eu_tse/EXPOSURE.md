# What reached the model

This is a retrospective integrity check on the recorded messages. The calibration table, its outcome representations and all estimates were known before this check. The primary observation unit, schedule, tests, estimand and weights are unchanged.

## Message construction

The check strips the independent generator's client objects down to the visible arguments, imports, function body, setting, option values and calibration input and results. It removes each project's separate check, eight withheld inputs, all nine pairs of outcomes, trace and file digests. It regenerates the explicit source solely from the visible fields. The timing and identity metadata needed to validate receipts stay outside the message. The procedure then compares both versions of the complete schedule and verifies request digests against the original compressed launch streams. It never uploads anything. The separate [provenance check](provenance.py) verifies the archived study payload hashes and, when the original records are available, notebook bytes.

* The 30 check inputs and 240 withheld inputs were absent in the reduced data.
* All 6,228 main requests and 8,306 supplementary requests were reconstructed. Their digests agreed with the launches. The supplementary Think and repeat schedules share ordered message texts. They do not share the complete model request or reply.
* All ten input representations are distinct within each project. The scorer needs the full split to compute risk. The prompt constructor needs only the calibration entry.
* This is evidence about reproducible request bytes. It does not cover what a provider did after accepting a request, model training, cross-call state, undocumented activity or the behavior of a deployed assistant.

## Overlap with permitted values

Independence of the request constructor from the withheld list does not imply that every withheld value is absent from the permitted text. We inspect the most informative **within-project main inference template**, which contains code, both settings, the calibration input, and the two displayed calibration outcomes. Controls and the version without code contain less material. We compare each whole input with those structured values and each constant or literal subexpression in the Python code. Displayed returns are taken as the JSON values shown in the message. We preserve Python type and mapping insertion order for the first comparison. The broader comparison projects to compact ordered JSON, which treats tuples and lists alike. We do not count substrings, components of the natural-language instructions, cross-project reuse, semantic paraphrases or combinations a model could derive. This is a defined screen with an interpretable denominator and no claim to detect all leakage.

Indices below are zero-based in the frozen panel. Position zero is calibration, position one is the check, and the remainder are withheld.

| Project | Position | Role | Permitted material matching the input | Difference between the two files |
|---|---:|---|---|---|
| P06 | 1 | Check | `p{}` is also one of the displayed calibration results | No |
| P12 | 2 | Withheld | Input `[0, 0]` projects to the same JSON as the code's fixed origin `(0, 0)`. Their Python types differ. | No |
| P13 | 4 | Withheld | `ab` is also a displayed result of sanitizing `a:b` | No |
| P19 | 2 | Withheld | Empty dictionary also appears in the wrapper | No |
| P26 | 3 | Withheld | Integer 2 is also a precision setting | Yes |

We also compare each explicit outcome with each allowed calibration outcome from the same project, using the actual prompt rendering of the return or exception. Matches occur for 33 of 480 individual withheld outcomes, in 26 of 240 pairs. The type-based check gives the same count. This includes repeated exception classes and constant results. A displayed result does not specify which hidden input would produce it, which requested setting is true, or the withheld scoring mask.

## Contributions under unchanged weights

This breakdown was chosen after the initial screen showed overlap. Let the project quantity be the average, over profiles, evidence and layouts, of the probability of a wrong file under the hidden condition minus the same probability under stated reliability. Compute it by enumerating both latent requests under the two true rates and using the original common hidden answer. For every withheld input multiply that quantity by its file-difference indicator and divide by 240. The four sums below keep the original denominator. They are additive contributions to the same contrast. They do not estimate a new result after filtering or the causal effect of exposure.

| Whole input overlaps after JSON projection | At least one displayed outcome recurs | Inputs | Differing pairs | Contribution (pp) |
|---|---|---:|---:|---:|
| Yes | Yes | 1 | 0 | 0.000000 |
| Yes | No | 3 | 1 | −0.006944 |
| No | Yes | 25 | 22 | −0.027778 |
| No | No | 211 | 141 | −0.715278 |
| All | All | 240 | 164 | −0.750000 |

[Per-input records](results/exposure.csv) provide a digest, overlap class, difference indicator and exact contribution. [Totals and message digests](results/exposure.json) can be rebuilt with `python3.11 -ISB paper/xq6eu_tse/exposure.py`. The [tests](test_exposure.py) distinguish Python types, reject altered code and retain overlaps when they are also legitimate evaluation cases.

## The order that did not change

The [frozen generator](../caller_study/revision/intent/schedule.py) lists physical file 0's calibration outcome before file 1's in every inference prompt. The menu, letter assignments and probability rows vary elsewhere. The [message check](exposure.py) isolates the calibration block, checks both option names and outcomes in that order and rejects an unexpected block on a control. The check includes ambiguous observations, where different names remain visible even when their outcomes coincide.

An observed preference for one file can also be a preference for its fixed position in this list. Swapping the menu need not change that preference. Comparisons within a project hold the calibration list fixed and cannot estimate the effect of reversing it. Nothing in this audit shows that any model actually used the list position.
