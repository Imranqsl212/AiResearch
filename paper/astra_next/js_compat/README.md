# Would one more example change the grade?

This prospective secondary check uses [one new input per task](../js_evidence/probes.json) after the original eight. We selected the examples by studying the authored cases and library settings. No responses were used to choose them. The [primary protocol](../js_transfer/README.md), prompts, grades and endpoints stay fixed. This local design does not establish public registration or a collection date.

## Decision rule

Wait for both complete response seals and both primary grade receipts. Reconstruct the original grades offline. Using the same trusted evaluator build, verify both authored modules on the new input in each task. All 28 returned values must match the [independent expectations](../js_evidence/rules.py) and each task must distinguish its two references.

Test every parsed file, including exact copies and files that failed the first eight checks. Compare its result with both references under the original JSON comparison. Retain a primary mode only if the new return agrees with that same mode. A mismatch, exception or resource failure can remove credit. No failure triggers a fallback. Infrastructure errors interrupt evaluation. KEEP and invalid delivery retain their original treatment. Label choices use the verified references and are excluded from the editing denominator.

## Reading the report

Each profile contributes 280 edit opportunities across 14 tasks. Per task the raw, posterior and confirmed cells contain eight, eight and four opportunities. Report each profile separately and pool descriptively with equal weights. Every level shows the full assignment count, valid files, original and extended file passes, status counts, and losses. The loss fraction divides losses by files matching a mode on the original eight, with null for an empty denominator. A new match to the opposite reference counts as a loss. The recorded outcome cannot identify the option a file changed.

Recompute expected preservation, repair and success on **all edit opportunities** using both delivery rules and the original request masses. Each cell has five tenths of working mass and five of faulty mass per assignment on average. Deltas are extended minus primary. A lost pass can cost zero expected success if its confirmed request already required the other behavior.

This is a finite compatibility check. Passing the C16 phrase alone does not recover the width setting. Its combined separation with the original examples applies only to the [tested widths](../js_evidence/README.md). Neither agreement nor disagreement proves general compliance with a client description.

## Reproduction

From the repository root, Python 3.11+ with the standard library suffices for these checks. Tests use temporary synthetic rosters and stubbed executions.

~~~sh
python3 -B -S -m paper.astra_next.js_compat.score --check-design
python3 -B -S -m unittest -q paper.astra_next.js_compat.test_compat
~~~

To remeasure just the authored controls with the [local evaluator](../js_grading/README.md), set `build` to the trusted build directory.

~~~sh
python3 -B -S -m paper.astra_next.js_compat.reference --verify-in "$build" | cmp - paper/astra_next/js_compat/reference.json
~~~

Only after both primary profiles have been sealed and graded, run the first command once to execute submissions. The second command replays the saved report without JavaScript. Both print the full grouped JSON.

~~~sh
python3 -B -S -m paper.astra_next.js_compat.score --execute-in "$build"
python3 -B -S -m paper.astra_next.js_compat.score
~~~

The exclusive `secondary.json.gz` stores unique raw returns, per-trial links, a summary and bindings to both primary receipts and the [local design](design.json). Keys cover the evaluator, binary, task, source and ordered input. Reuse never merges trial counts. Primary files and caches receive no writes. Checksums detect accidental changes and cannot authenticate execution.
