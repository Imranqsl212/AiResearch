# Reconcile the three later studies

From the archive root, Python 3.11 or newer can run the synthetic comparisons
before any study closes. Tests use frozen designs, artificial choices and abstract
file outcomes. They neither run a model nor execute submitted code.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.consistency_other.test_compare
~~~

For the final comparison, first run the original offline score replays and
verify the [independent recount](../recount_other/README.md). The comparison
reads five saved JSON files only. It requires the complete set of seven waves,
covering 10,592 assignments.

~~~sh
python3 -B -S -m paper.astra_next.balanced_history.study
python3 -B -S -m paper.astra_next.crossed.score
python3 -B -S -m paper.astra_next.js_transfer.score
python3 -B -S -m paper.astra_next.consistency_other
~~~

The inputs are balanced_history/results.json, crossed/results.json,
js_transfer/results_g.json, js_transfer/results_t.json and recount_other/results.json
under paper/astra_next. Use --root to point at a separate astra_next directory.
The default prints deterministic JSON. Use --output FILE once to save it
exclusively and --compare FILE to check it later, including the five file hashes.
Exit 2 indicates missing evidence, malformed data or the first disagreement.
A timing or order deviation from the recount is carried forward with exit 1.
Counts of checks include consistency identities and denominator checks.

## Scope

* **Cycle.** Compare 640 new decisions per profile across four tasks, both
  rates, both starting relations and all 16 contexts. Check the ceiling of
  28/40 and the number of contexts above it. Compare 128 repeat pairs overall,
  by presentation and by task, including joint validity, disagreements, reply
  identity, input token differences and changes in Bishkek start date.
  The task grouping uses the eight repeats per context in roster order.
  Only the recount reports finish-date changes.
* **Crossed.** Compare overall, task and starting-relation counts, the two
  runner effects, caller changes under conflict and agreement, presentation
  pairs, layout changes, missing-action bounds and complete eight-cell groups.
  For an A/B label swap, a change of physical program leaves the chosen letter
  unchanged. The script accounts for this reversal. The full eight-cell score
  histogram has a separate check on its size, perfect groups and total score.
  The recount lacks the individual histogram bins and some subgroup pairs.
* **JavaScript.** Compare strict and guarded delivery counts, masses, rates,
  execution status and reuse, archive digest, transition cells, contrasts,
  and package and leave-one-package-out effects. Match library identifiers
  papaparse, prettier and semver to the project names Papa Parse, Prettier
  and node-semver. The original net_follow counts all pairs. The independent
  net_toward_follow uses only pairs with a mode at both ends. To compare,
  add unavailable-to-follow and subtract follow-to-unavailable transitions
  from the complete-pair net. A parsed file satisfying neither reference
  never triggers guarded retention. Rate marginals are reconstructed from
  transitions. Their separate repair and preservation splits can only be
  reconciled in the aggregate.

Integer comparisons are exact. Only differences of floating-point rates use
absolute tolerance 1e-15 to accommodate division before or after subtraction.
The narrowest single-unit change here is 1/1,120. This comparison checks
common reported quantities. It cannot establish that the original service,
execution receipts or labels were authentic. Full archive replay remains
necessary for fields available from only one scorer.
