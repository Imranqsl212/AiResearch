# A green project suite can still leave the old client behind

**Two deliberately fitted policies passed all 562 selected project tests and all 561 calls for the migrating client. On exactly the same inputs both broke 150 legacy requirements.** The test outcomes cannot certify that a migration serves both clients. Both controls preserve the identities and exposure flags of the old tests, including the 45 that reach the changed functions.

[Design and rule definitions](CONTROL.md) · [Raw-argument calculation](../optin_audit/FEATURES.md) · [Single-function construction](selector.py) · [Results](controls.json) · [Execution archive](controls.json.gz) · [Independent arithmetic and outcomes](../optin_audit/controls.json)

## What the checks admit

| Policy | Selected tests passed / 562 | New client / 561 | Legacy client / 561 |
|---|---:|---:|---:|
| Released default | 562 | 411 | 561 |
| Alternate default | 547 | 561 | 411 |
| Fitted rule A | 562 | 561 | 411 |
| Fitted rule B | 562 | 561 | 411 |
| Explicit option for the migrating client | 562 | 561 | 561 |

Only the last row knows which client called. The first two and last are [previously measured controls](README.md). Both fitted rules earn the alternate joint grade in all eight projects, even when requiring the full incumbent test set. This is stronger than the primary acceptance rule, which requires the tests the requested reference passes. It includes 15 tests the alternate itself fails.

The controls infer a mode from arbitrary argument properties chosen after inspecting the fixtures. They use no caller identity. Seven libraries have the same code in A and B. They differ only in Jinja's integer filter. The functions use Ellipsis as a default to detect omission. They meet the call-shape and insertion rules but change introspection, assume specific data types and perform needless work. No claim of compatibility beyond this interface or of meeting a model's token allowance is intended. No model generated these controls. Their purpose is to expose a limit of finite evaluation.

## What the controls miss

The new grid was already available before undertaking this exercise. These counts describe the given inputs. The eight row counts include the alternate and legacy mode for the same call. “Different” counts calls on which the two labels differ. The remaining columns show failures against one label at a time.

| Project | Calls | Different | A new | A legacy | B new | B legacy |
|---|---:|---:|---:|---:|---:|---:|
| inflection | 154 | 123 | 2 | 121 | 2 | 121 |
| more-itertools | 1,089 | 74 | 15 | 59 | 15 | 59 |
| Python-Markdown | 63 | 3 | 0 | 3 | 0 | 3 |
| Jinja | 1,707 | 185 | 18 | 167 | 23 | 162 |
| TextBlob | 779 | 136 | 8 | 128 | 8 | 128 |
| colour | 765 | 45 | 0 | 45 | 0 | 45 |
| python-slugify | 780 | 146 | 0 | 146 | 0 | 146 |
| boltons | 1,364 | 1,338 | 156 | 1,182 | 156 | 1,182 |
| Total | 6,701 | 2,050 | 199 | 1,851 | 204 | 1,846 |

Seven of the 1,707 Jinja returns differ between rules. Both rules always returned one of the two labeled values. With a client of each type on every input, all 2,050 disagreements cause one failure. In colour, no check restricted to an ordinary three-item RGB list can expose this selector's tuple behavior. Three identical items would violate its other condition that the first item occur just once. Two of the original regression examples are tuples.

## Two distinct questions for a test designer

[Try any pair of inputs](../demo/clients.html) using the actual returns for A and B. Change the client's requirement separately.

Use a string of two decimal digits with a nonzero first digit. The installed mode reads it in base 10 and the alternate in base 16. A selects the old mode for a multiple of six. B selects it for distinct digits with the second nonzero.

1. **Does either fitted rule violate a hexadecimal request?** One input suffices. On `"12"` both return 12, but the request requires 18. Of 15 multiples of six from 10 through 99, exactly 30, 60, 66 and 90 violate B's condition. That leaves 11 tests catching both.
2. **Which of four rules is running?** The old and new defaults are also possibilities. A single call has only two outputs. On `"13"` followed by `"60"`, the four return pairs are (13, 60), (19, 96), (19, 60) and (13, 96). Two calls suffice. Both fitted rules must take each value once to differ from the constant modes. They must do so in opposite order to differ from one another. B chooses decimal on 72 strings, including the 11 shared with A. Hence 4 × (72 − 11) = **244 of 4,005** distinct unordered pairs separate all four rules.

Across these 90 strings the rules disagree on 15 + 72 − 2 × 11 = 65. Four strings occur as direct inputs in the related fixtures, reconstructed witnesses or additional grid, namely `"10"`, `"11"`, `"20"` and `"42"`. Both rules agree on all four. Taking out those strings leaves 65 disagreements in 86 cases. These are counts from the finite domain. The two examples were known when the plan was written.

Even perfect identification of the installed rule leaves open what the old and new callers require. To test both clients, include their opposite requirements at the **same** input and make the intended routing mechanism part of the task.

## Check the result

~~~sh
python3 -B -S -m paper.astra_next.optin.control
python3 -I -B -S paper/astra_next/optin_audit/controls.py --sealed
python3 -I -B -S paper/astra_next/optin_audit/features.py
python3 -B -S -m unittest -q paper.astra_next.optin.test_control
~~~

These commands read data only. The [independent reader](../optin_audit/controls.py) uses just the standard library. It constructs program text to identify records, independently computes the intended selectors and checks all selected test IDs, outcomes and calling flags. It checks exact JSON, including signed zero. It uses recorded results for the reference functions. It cannot independently authenticate a running interpreter or an installed module solely from a receipt.

For a fresh execution in the original [macOS environment](../trees/README.md#replay-and-acquisition), use CPython 3.11.18 and a new private directory.

~~~sh
python3.11 -B -S -m paper.astra_next.optin.control --execute-in "$ENVIRONMENT" --destination "$work/fitted"
~~~

The second complete execution reproduced identical archive bytes. There are nine distinct submissions across the two policies. Deduplication gives nine full-package runs with 571 test items including the second Jinja function, plus 708 input receipts covering 630 individual calls and 78 batches (8,408 grid comparisons and 180 two-digit checks). The policy table uses eight projects and 562 items per row. Summing independent-looking policy rows would count most of the same executions twice.
