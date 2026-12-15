# Agreement for the Python edit studies

This offline comparison joins the original grade archives to the independent
ledgers by trial ID. It requires complete waves and uses the Python standard
library. It reads neither live logs nor answer text. It never runs a supplied
function. The comparison itself imports neither scoring implementation.

## Reproduce

From the repository root, first run the synthetic fixtures on Python 3.11 or
later. These tests call both sets of scoring routines on artificial data and
check corruption, missing responses, all-invalid groups and divergent fields.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.consistency_edit.test_agreement
~~~

After the transfer runs and execution archive are sealed, replay the original
scores and save the [independent recount](../recount_transfer/README.md).
The recount command creates new files. Skip it if both outputs already exist.

~~~sh
python3 -B -S -m paper.astra_next.transfer.grade
python3 -B -S -m paper.astra_next.transfer.score
python3 -I -B -S paper/astra_next/recount_transfer/recount.py \
  --output paper/astra_next/recount_transfer/counts.json \
  --ledger paper/astra_next/recount_transfer/ledger.jsonl.gz
python3 -B -S -m paper.astra_next.consistency_edit transfer
~~~

Only after the conditional module study and its grades are complete, add the
[edge recount](../recount_edges/README.md). The second comparison repeats the
transfer check and uses its 168 matched excerpt deliveries.

~~~sh
python3 -B -S -m paper.astra_next.module_scope.score
python3 -B -S -m paper.astra_next.recount_edges --modules \
  --output paper/astra_next/recount_edges/modules.json \
  --ledger paper/astra_next/recount_edges/modules.jsonl.gz
python3 -B -S -m paper.astra_next.consistency_edit modules
~~~

Both comparisons print JSON by default. Use `--output NEW_PATH` to save the
report and `--check PATH` to compare against a saved report. Exit status 2
reports the first disagreement with its trial or table path. Successful output
includes SHA-256 hashes of logical input bytes after decompression.

## What is compared

* **Assignment and delivery.** Check keys, roster coverage, seal and model
  identity, displayed labels, physical sides, confirmation and goal masses.
  Reconcile choice, KEEP, identical function, accepted change, rejected
  replacement, invalid transport and finish reason for every transfer trial.
  Check each accepted file digest, all five stage assignments and both
  upstream pass bits. An ambiguous upstream suite can support both sides.
  Invalid delivery retains the installation under guarded scoring. A valid
  file that fails the tests receives no such fallback.
* **Transfer.** Rebuild all 1,518 overlapping independent count cells from
  original grades across two profiles, ten projects plus the overall panel,
  three interfaces and 23 overlapping rows per interface. Each of the
  4,320 assignments enters the ledger once. Rebuild the original guarded
  and strict rates, all grading layers, conditional pairs, interface transitions,
  decomposition, project and owner sensitivity, leave-outs and invalid bounds
  from the independent ledger. Compare integer masses and exact stored
  numerical values. The paired contrasts use physical modes.
* **Conditional modules.** Check 44 path choices and 168 file assignments,
  including file placement, destination, available module digests, and both
  selected-path orders. Reconstruct every project and pooled outcome under
  excerpt, forced-open and routed delivery, plus excerpt-to-module transitions.
  A wrong path makes the implementation unavailable on that route.

## Limits

The local file hashes bind the comparison to the saved inputs. Replay the
original and independent routines as well to verify the inputs against the
response and execution archives. Both implementations depend on the same
recorded executions and pinned fixtures. Agreement cannot authenticate the
service, validate test completeness or establish software quality beyond
those observations.

The independent transfer ledger lacks token and timing measurements. Only
the call and length-finish counts are cross-checked in the usage section.
Integration status counts use the original grade details because the independent
ledger records upstream pass sets. Individual failed-test lists are outside
this comparison. The original path summary omits the terminal finish reason,
so path verification uses the independent finish record and the original
choice or lack of a choice. A missing module execution archive or an
incomplete wave cannot yield an agreement report.
