# Cohort sensitivity checks

Call `strata.reduce_panel(report, flags, relations)` once on the **entire** verified output of `ledger.project(...)`. Never recompute request order within a subgroup. Verify the static metadata, lengths and dependency evidence against the restricted commitments before joining outcomes. The function checks shapes and coverage. It cannot authenticate upstream claims.

## Inputs

Use one `flags[code]` dictionary per locked task with exactly these keys. The definitions are the two normalized strings returned by `oracles.view`, in previous then merged order.

| Keys | Source and allowed values |
|---|---|
| `text_proof`, `nonempty_body`, `default_status` | Candidate `history_flags` positions 0, 1 and 3. Use `unedited` or `archived_original`, a Boolean for nonblank original body, and `verified_default`, `other` or `unknown`. |
| `stratum` | Locked primary check tier `new`, `revised` or `parameter`. |
| `symbol_named`, `call_overlap`, `literal_overlap` | Original primary signals as Booleans, before masking. |
| `missing_push` | Boolean indicating any missing push in the candidate's recorded implementation history. |
| `owner` | Repository owner segment in the frozen roster. |
| `view_sizes`, `definition_hashes` | Ordered pairs of byte lengths and lowercase SHA-256 hex digests of the exact UTF-8 definitions before JSON escaping. |

Supply `relations` as a list of all $n(n-1)$ ordered triples `(source_code, target_code, state)`. Use `present` for a confirmed direct mandatory runtime dependency of source on target at the previous revision, `absent` for a confirmed absence and `unresolved` for insufficient or conflicting evidence. Require both directions. Use an empty list for fewer than two tasks.

### Freeze the dependency proxy before B

Use the previous tree's root `pyproject.toml` and its static PEP 621 `project.name` and `project.dependencies`. Canonicalize distribution names by lowercasing and replacing each run of ASCII hyphens, underscores and dots with one hyphen. Match the source and target names to the roster packages. A missing, mismatched, dynamic, ambiguous or malformed distribution or source dependency list yields `unresolved`. Record the parser, version, file digests, matches and reasons. Parse PEP 508 requirements, ignoring optional groups and build or test extras. An unconditional direct runtime requirement for the target gives `present` regardless of version or requested extras. A target mentioned only under environment markers gives `unresolved`. A complete static list without a match gives `absent`. Never infer installation, independence, transitive reuse or absence from a missing file. Freeze the complete ordered relation table before outcomes. The two graph extremes are sensitivity scenarios.

Call `strata.precommit(flags, relations)` without measurements. Bind the four partitions, all flags and ordered relations at B. Use the group name from `confirmed` for each task in the primary locked map. After the join compare all returned memberships with the commitments. Disagreement blocks analysis. The four scenarios change only the sensitivity summaries.

## Output and limits

* `slices[field][value]` reports every level including empty ones, task codes, repository count, planned pairs, raw counts, joint verdict cells, feasible sign triples and the equal-repository primary metric map in `panel`. Also report the verified-default indicator, original call **or** literal overlap, structural unchanged-test availability and polarity. The nonverified group includes unknowns. Each one-way breakdown covers the cohort once. Never pool across breakdowns.
* `shorter` always selects the shorter displayed definition, using uniform expected loss for equal lengths. Report its `loss`, `minus_shown`, task bounds and observed arm counts. Equal lengths, invalids and unknowns remain separate. Each comparison uses shared physical verdicts within a task and equal task weights.
* `first_file_arm[first_file][first_arm]` gives the matched withheld-minus-shown gain on all scheduled pairs for that physical menu leader and scheduled leading arm, including unsent positions. Each represented repository contributes two layouts. Polarity equals the merged-first indicator XOR the shown-first indicator. Thus these four cells combine two polarity groups with menu order. Their contrasts cannot isolate timing effects.
* `components` connects common owners ignoring case and direct dependencies in either direction. `confirmed` leaves unresolved edges out and `with_unresolved` adds all of them. Each corresponding `_plus_definitions` scenario also links identical unordered pairs of normalized definition hashes. Take transitive closure with isolates retained. The smallest code names each group. Report members, component means, their equal-weight mean and repository-weighted gains after each component omission. `omit_repo` separately removes each repository. These graph scenarios need not bound the results of every intermediate graph.

Bounds are exact lower and upper fractions in loss units. Multiply gains by 100 for percentage points. Empty estimands are undefined. All checks are descriptive, with no change to inclusion or the primary denominator. Run `python3.11 -ISB test_strata.py -q` here for **SYNTHETIC DATA** checks.
