# Checking the checkers outside their original inputs

This record was opened after the [two-client replay](../optin/README.md). All 646 existing inputs and their outputs were available. The [original independent rules](properties.py) were written for 240 of these pairs. We had checked that they agreed on 645 pairs and declined an empty alias. Two new Jinja strings suggested a problem with underscore placement. Another concern was retaining the sign of a repeated zero in a serialized list. We chose the [finite grid](boundary_cases.py) and a [separate calculator](extended.py) before comparing this grid to fresh executions of both pinned references.

## Test scope

Keep the original 646 input pairs separate. Remove any of these pairs from the new grid, deduplicate within project by compact sorted JSON and compare both reference programs on **12,953 additional inputs**. Hold the generated arguments fixed. Inspect all mismatches between the original independent rules, the separate calculator and the pinned returns. Report out-of-scope refusals separately. Evaluate exact serialized JSON and the original independent comparison separately, because signed zero matters to the former. New checks cannot retrospectively change the trial records.

The grid covers short alias names, help-text length and paragraph boundaries, alphanumeric name components, homogeneous lists, Boolean spelling, base prefixes and decimal separators, punctuation and spaces, byte rounding, word limits and repetitions including signed zero. Include all nonempty strings up to length six on `aA1_` for U01 and up to length four on `01xF_.` for U06, followed by targeted examples for U06. For U10 include arrays up to length five over −1.0, −0.0, 0.0 and 1.0. The generator defines the remaining finite sets exactly. These are designed stress cases with no natural input weights or statistical population claim.

For integer parsing, check [Python 3.11's int and float grammar](https://docs.python.org/3.11/library/functions.html#int) and [PEP 515](https://peps.python.org/pep-0515/). Decimal conversion [removes underscores](https://docs.python.org/3.11/library/decimal.html#decimal.Decimal) before processing the text. Using it before validating the spelling can silently change a failure to a number. The separate calculator restricts decimal truncation to finite cases where conversion to a binary float leaves the truncated value unchanged.

## Execution

Use fresh isolated interpreters and unmodified [pinned function files](../upstream/cases.json) with a common batch adapter. Check both modes per task without running submitted code, and retain the batch outputs. Any mismatch on the original 646 calls requires investigation before relying on those grades. Mismatches found only on new inputs constrain reuse of the rules. No paid or model calls.
