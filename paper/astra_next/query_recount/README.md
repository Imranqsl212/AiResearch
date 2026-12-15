# Independent recount of the clarification policies

This checks the [policy replay](../query_value/README.md) conditional on the
[ticket audit](../ticket_audit/README.md). It uses only the CPython 3.11+
standard library. Run either command from the repository root. Both are
offline and read-only.

~~~sh
python3 -I -B -S paper/astra_next/query_recount/verify.py
python3 -I -B -S paper/astra_next/query_recount/verify.py --sealed
~~~

The first command reads no study data. It checks the [five offers](../clarify/README.md),
the [published design bounds](../query_audit/README.md) and synthetic tickets.
The second also rebuilds both empirical profiles, then opens
`query_value/results.json` and compares every key, array position, type and
value. The first discrepancy causes a nonzero exit.

## Evidence and scope

The empirical inputs are the project names in `upstream/provenance.json` and
the `profiles[p].tickets` records in `ticket_audit/results.json`. The checker
also requires a clean audit and compares the two reports' clarification digests.
It trusts the supplied strict grades and the audit's link to the sealed runs.
It never loads response archives, executes submitted functions, imports a
study module or contacts a model.

For each profile the roster must contain all four start and order combinations
for each of ten projects. An invalid delivery retains the start. A valid delivery
takes its strict grade, including failure on both suites. Each reconstructed
grade must match its guarded field. Only the 20 change orders enter the replay.
They give three states, repair R, retain K and fail both F.

Each GitHub account is the lowercased owner of its repository. Calibration omits
all projects of one owner, then averages the eight remaining owners' repair and
damage fractions. Damage counts R and F. The checker integrates both possible
goals and both reply timings for every action. Silence retains the installation
and the client query still incurs the fee. Expected loss determines the action
with ties settled in favor of ASK, then KEEP. A separate check verifies the
strict ASK interval for every estimate used. Each posterior occurs twice per
ticket because the two producers give the same five values in opposite orders.

## Independent minimax calculation

For a fixed probability `t` of R and `1 − t` of F, a deterministic plan chooses
the cheapest action in each row. Its regret is a line in `t`. Start with the
plans optimal at zero and one. At their intersection, compute a new best plan.
If it lies below the intersection, replace the line of the same slope sign
and repeat. A horizontal best line already gives equal regret against R and F.

Once the intersection is optimal, mix the two complete plans to make the
combined slope zero. The resulting worst regret across **all three** states
must equal the best pure plan's expected regret at the chosen `t`. These
matching upper and lower bounds certify the value using exact fractions.
For the empirical lotteries the checker also requires unique action masses
at each posterior. It stops on an unresolved tie. The pooled game across all
offers uses only the bound.

The report lists each shared lottery as `[KEEP, SWITCH, ASK]` in ascending
posterior order and each calibration pair as `[repair, damage]`. The bound
is in failures per decision. Excess is total loss above the ticket oracle
in failure units. The oracle knows the ticket state and still faces the
same uncertainty over goals and deadlines.

## Checks and observations

Synthetic tests cover both fee boundaries, a direct tie, the maximum fee with
a fallible ticket, all three states, guarded fallback, exclusion of controls
and a two-project owner. They also reject missing or duplicate orders and a
wrong guarded grade. The synthetic roster has four repairs, two failures and
fourteen retentions. Its Standard oracle averages 44.4 points over decisions
and 422/9 points with equal owner weights.

The sealed comparison covers six policies, five offers and two profiles.
All 60 totals, 540 owner-specific means, 60 equal-owner means, 18 calibration
pairs and ten shared-ticket certificates agree. The table gives the guarded
change orders and Standard mean losses in points.

| Profile | R | K | F | Keep | Ideal rule | Other owners | Separate minimax | Shared minimax | Oracle |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 4B | 1 | 16 | 3 | 50 | 60.3 | 50.3 | 4931/90 | 53.2 | 48.6 |
| Granite 4.0 Micro | 0 | 14 | 6 | 50 | 62.6 | 50 | 1691/30 | 54.8 | 50 |

The only repair belongs to Pallets. Excluding that owner gives a Qwen3
repair estimate of zero. The other folds estimate 1/32. Even the largest
expected repair benefit from a timely question is then 2.25 points,
below the cheapest fee of five. In each offer the calibrated rule
orders 32 direct switches with Qwen3, all outside Pallets, and none with
Granite. These comparisons reuse the fixed tickets and describe this roster.
