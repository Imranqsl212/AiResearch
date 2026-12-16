# Independent check of the release comparisons

A separate AI context received the [design](../release_calls/DESIGN.md), tags, source digests, prediction table and ungraded outputs. It did not read the grading or runner code, study estimates or prior reviewer opinions. It implemented [a separate reader](verify.py) and short behavioral rules for the fixed input sets, including the merge helper, ISO dates, normalization, sequence formatting and string matching. This is a check of outputs after observation. Only the [648 prior predictions](../release_calls/oracle.json) were fixed before any executions.

The reader reproduced **3,618 of 3,618 outputs** across 55 batches. It checked all 864 outcomes in local intervention batches against explicit and unchanged calls in unmodified installations. [Method totals](totals.json) and the [detailed audit](verified.json.gz) record the directional comparisons and tie handling. See [interpretation](../release_calls/README.md) for the separate legacy-client assumption, proposals without full coverage and the two-function interaction. The later 24-program grid has separate tests.

~~~sh
python3 -I -B -S paper/astra_next/default_audit/verify.py
~~~

The ordinary replay uses the stored source inventory. It validates response counts, coverage, task and caller identities, settings, repeated batches and outputs. It relies on the supplied within-batch order of tasks, examples and keyword settings. The main grader independently reconstructs batch hashes. To rederive all ten tree hashes, original module blobs, default changes and proposal digests, use Python 3.12+ with `--archives` and the [ten source trees](../release_calls/README.md#obtain-and-check-the-ten-releases). This reader neither runs those packages nor verifies the remote references, wheel contents or execution environment.
