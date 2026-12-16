# Independent wording audit

This reader checks the [frozen diagnostic](../wording/PROTOCOL.md) with the Python 3.11+ standard library. It imports no study modules, calls no models or network services, and never runs submitted Python. The design checks use the two wording plans, the two earlier clarify plans, their headers and public reference data. The reply reader was developed on synthetic ledgers and frozen reference controls. The numbers below describe assignments only.

## Reproduce the checks

From the repository root, run the following commands. The default invocation reads plans only. Tests build temporary, synthetic archives inside this directory.

```sh
cd paper/astra_next
python3 -B -m wording_audit.audit
python3 -B -m unittest -v wording_audit.test_audit
```

After the experiment has closed, run the following commands from `paper/astra_next`. The first prints the primary comparisons and usage. The second adds all subgroup contrasts and the trial IDs used for drift checks. Both commands compare the entire report.

```sh
python3 -B -m wording_audit.audit --sealed
python3 -B -m wording_audit.audit --sealed --details
```

## Findings from the frozen schedules

| Check | Qwen `t` | Granite `g` |
| --- | ---: | ---: |
| Distinct assigned prompts | 320 | 320 |
| Earlier implementation orders matched exactly at 000 | 40 | 40 |
| Requests absent from the earlier roster | 280 | 280 |
| Earlier decision trials excluded | 1,000 | 1,000 |
| One-bit edges checked across 40 orders | 480 | 480 |
| Complete eight-block squares | 5 | 5 |
| Projects with this profile scheduled first | 5 | 5 |

Both profiles receive the same 320 texts. Each has 20 change and 20 working orders per cell. The 80 repeats of earlier orders are drift checks. They contribute no new independent tasks.

* The reader recovers mode letters by matching printed contracts to the case data. It reconstructs the installed excerpt, path list, required letter or behavior and both response and parameter clauses. Every prompt matches exactly. The single-user request digest also matches, without the private assignment metadata. There is no extra client example, log, feedback or alternate implementation in the reconstructed prompt.
* **Installed docstrings retain examples.** U03, U04, U08 and U10 include `>>>` examples, visible in 128 of 320 prompts per profile. Describe the exclusion as no additional client example. The existing documentation stays fixed within each order.
* Each treatment occupies every position five times and immediately precedes each other treatment five times within blocks. Across the 252 possible five-project lead sets, exactly one interleaving matches the frozen schedule digest. Qwen leads U10, U09, U06, U07 and U05. Granite leads U04, U02, U01, U08 and U03.
* Position balance holds overall. Within each profile, three of the 64 cell-by-position combinations have zero appearances among change orders and two have zero appearances among working orders. The design cannot rule out order effects within these subsets.

## What the sealed reader compares

1. `archive.py` requires `wording/final.json`, the frozen roster digests, final counts and the committed joint schedule. It accepts full `wording/rosters/wording_*/` archives or final `wording/wording_*.jsonl` snapshots. It never reads the live journal inside a roster. It checks event hashes, identities, issuance order, limits, timestamps and one possible unresolved final dispatch. Missing assignments receive no score. A final absence is reported separately.
2. `receipts.py` checks all 1,156 reference input pairs and the two source-test references for each revision. It parses fences, verifies function signatures and splices source with Python's AST and line boundaries. It looks up client and independent probe outputs by exact program and argument bytes. It also checks every source test passed by the relevant reference. Success requires agreement on the requested mode across all three checks. Missing or unused execution receipts fail the audit.
3. Strict delivery gives an invalid reply no credit. Guarded delivery retains the installation for malformed, truncated or rejected replies and prohibited KEEP. An admitted change can serve neither mode. The reader retains its failed outcome under both policies. It reconstructs earlier ticket behavior separately from `runs/clarify_*/` and `clarify/ticket_checks.json.gz` to compare text, validity and delivery for 000.
4. `contrasts.py` pairs by project, installed side and requested side. It counts gains, losses, two successes and two failures for 000 to 111 and all 12 single-bit edges. Each main effect pools the four equally weighted edges, giving 80 pairs per profile and start class for the full set. Interaction signs are positive at the all-high corner, reversing with each low free bit. Counts use the common class denominator. Missing data give intervals, including known halves of incomplete pairs. Partial designs suppress point interpretations of interactions. The reader repeats these checks for each project, each deletion and the ordinary, recursive and release strata.
5. Only after reconstruction from `wording/executions.json.gz` does `audit.py` open `wording/results.json.gz`. `reconcile.py` compares the raw grade and delivery per trial ID, then every reported usage count, drift count, cell, contrast, stratum and execution total. A disagreement raises an error with the affected key.

The prompt checks were completed before consulting the study's format and behavior definitions. The independent reader shares the frozen cases, probes, test receipts and parser specification. It checks consistency of the archived evidence. It cannot establish that a service saw every token, authenticate external execution, rerun source tests, verify the full predecessor chain or rule out errors shared by the reference data. For exact parsing of newer Python syntax, use the interpreter version recorded by the execution bank.
