# Independent C35 reader

Run from the repository root with Python 3.11. This package uses only the standard library and its own modules. It writes no artifacts, starts no services and has no live journal reader.

~~~sh
python3.11 -B -S -m paper.astra_next.rows_check --plans
python3.11 -B -S -m unittest paper.astra_next.rows_check.test_check
~~~

The plan check reads the 41 plan archives, their freeze headers and [preflight](../full_rows/preflight.json). It recovers the two Go output labels from the displayed line endings, the executed histories from the runner logs, and the fixed masks and original support from the earlier panel. It checks every message, metadata field, request hash, order, prediction count, prior overlap and preflight field. The intersection position is one-based within the profile. The optional `--preview` mode reconstructs the candidate in memory using only the 39 earlier plans and preflight. Tests fabricate both profiles and all archives in memory.

After **both** C35 seals and creation of the main result, run

~~~sh
python3.11 -B -S -m paper.astra_next.rows_check --sealed
~~~

This mode requires both new seals and six earlier seals for the panel, cycle and reissue comparisons before it opens any response archive. It checks receipt chains, timing and serial order, parses choices independently and compares every field in `full_rows/results.json.gz`, including the reused tie, controls, paired agreements, repeats and usage. A mismatch exits nonzero. The [protocol](../full_rows/PROTOCOL.md) defines the interpretation and the limits of the comparisons.

For a resolved partial run, `counts.bounds(histories, ends)` takes one verified profile from `plans.verify().histories` and 2,047 corresponding terminal records padded with `None`. Only missing disagreements widen a paired difference. The caller must verify global disposition and order first. If no calls started, report absence only.

The checker does not attest to timestamps, replay predecessor admission, verify earlier source trees or assess projection diagnostics. Those have separate checks. It never treats a good prediction as evidence of an internal procedure.
