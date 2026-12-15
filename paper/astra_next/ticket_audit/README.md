# Independent check of clarification tickets

The [selector recount](../recount_aux/README.md) assumes successful deployment.
This companion checks the 80 implementation tickets and then replays their use
across 2,000 decisions. Each profile supplies 20 preservation controls and 20
switch opportunities. Only the switch opportunities can receive routed work.

Run from the repository root with Python 3.11 or later.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.ticket_audit.test_audit
~~~

After both clarification waves close, the primary grade files must exist at
`clarify/ticket_checks.json.gz` and `clarify/results.json.gz`. Run the first
command once to create `ticket_audit/results.json`. The second checks it offline.

~~~sh
python3 -B -S -m paper.astra_next.ticket_audit --write
python3 -B -S -m paper.astra_next.ticket_audit
~~~

The audit reuses the independent auxiliary receipt reader and the independent
[transfer verifier](../recount_transfer/README.md). It checks the exact order
prompts, grade identities, file digests, probe groups and failures, upstream
test outcomes and joint grades. The historical field `shown` denotes the first
diagnostic probe. The implementation order contains no example input or output.
An invalid ticket preserves the installation under guarded delivery. A valid
file implementing neither goal receives zero credit.

The audit enumerates goal and arrival outcomes for every action. Under
`profiles.<profile>.arms.<offer>`, each expected decision contributes 100 mass
units. Each realized decision contributes one. Fees and mean loss are in points.
The observed policy's `expected_reuse` and `realized_reuse` separate recovered
preservation from lost repair. A switch that the selector ordered in error can
still leave a correct installation intact. A correctly ordered switch can fail.
Repeated assignment of one ticket contributes to demand and never to the number
of model calls.

Only after reconstructing these outcomes does the checker compare every field
of the original clarification summary, including all five policies, assignment
paths, project and rate cells, control counts, coverage and matched budgets.
A discrepancy stops the command at the first differing field. No partial result
is written. These are consistency checks on saved execution observations. The
checker cannot authenticate the model service or establish untested behavior.
It never executes a submitted function or contacts a model.
