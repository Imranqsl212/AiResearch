# Recount of the posterior panel

[The recount](panel.py) reconstructs both profiles from the primary
clarification results and the frozen trial rosters. It imports the
[independent completion sets](verify.py) and uses no code or lookup from
the main coherence analysis.

For each profile the only primary fields used are `trial_id` and `action`
from `models[p].arms[arm].paths` in `../clarify/results.json.gz`. The action
was selected before any simulated reply. The recount does not use client
targets, arrival draws, ticket results or reported totals. It relies on the
upstream audit of the primary paths for the parsed choices.

The script joins each choice by trial ID to the corresponding
`../runs/clarify_{t,g}/plan.jsonl.gz` roster. It checks for duplicate,
unmatched and missing trials, offer terms, consistent labels and a complete
grid of ten projects by two starts, two producers and five match rates.
The raw panel and implementation tickets are outside this grid. For a
producer with probability n/10 of being required, the other mode has
probability (10 − n)/10. The ledger's b is the mass in tenths on the mode
opposite the installed one. The four actions are encoded in cheap, standard,
expensive, unavailable order. The installed label maps to K, the opposite
label to S, ASK to A, LOG to L and a null action to ?.

For every sorted ledger row, the completion sets give maximum agreement
under each of the four assumptions. Histograms run from zero to four
agreements. The fixed count per offer is also computed from expected
losses in points. For fee c and arrival rate a in tenths, keeping costs
10b, switching 100 − 10b, ASK c + (10 − a)b and LOG c + 10b. Ties count.
The sum across offers must equal the fixed agreement total.

The descriptive higher-price count checks whether the ASK indicators for
the first three offers ever increase. This includes an invalid or LOG choice
at a lower price. The disjoint flexible distance instead counts each ?,
each L, each expensive or unavailable ASK, and each cheap direct choice
paired with a standard ASK. The filtered panel removes a context if it
contains ? or L or an unavailable ASK. An expensive ASK alone remains.
An empty filtered panel has no component keys and zero-filled histograms.

From `paper/astra_next`, run the synthetic checks without any run data.

~~~sh
python3 -B -S -m unittest coherence_audit.test_panel
~~~

After both clarification seals and both reports exist, compare the full
reconstruction with `../coherence/results.json`.

~~~sh
python3 -B -S -m coherence_audit.panel
~~~

The comparison ignores whitespace and object key order. It checks every
field, numeric type and array position, including all 400 ledger entries.
Duplicate JSON keys fail. The command writes no files and prints only a
confirmation on success. Seal presence is a prerequisite. Validation of
the seals and underlying receipts belongs to the primary audit.
