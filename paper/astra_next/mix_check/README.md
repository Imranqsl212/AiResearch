# Paired owner resampling check

From the repository root, run the artificial examples with Python 3.11.

~~~sh
python3.11 -B -S paper/astra_next/mix_check/test_verify.py
~~~

Only after both transfer waves have sealed and the independent recount has
created `paper/astra_next/recount_transfer/ledger.jsonl.gz`, run the verifier.

~~~sh
python3.11 -B -S paper/astra_next/mix_check/verify.py --sealed
~~~

The flag acknowledges that the independent recount has verified both seals.
The verifier reads only that ledger. It checks the complete assignment roster,
reconstructs the goal weights and checks guarded joint outcomes for Edit Raw
and Masked. Each project contributes the Raw minus Masked changes in
preservation and repair, in that order, for both profiles.

Each of nine independent draws selects one of nine owners uniformly with
replacement. U02 and U06 always travel together. Each draw carries both
profiles and both endpoints. An integer dynamic program combines identical
sums while retaining the counts of all 387,420,489 ordered draws.
`project` weights each selected project occurrence equally across 9 to 18
occurrences. `owner` averages U02 and U06 first, then weights all nine owner
occurrences equally.

Standard output is JSON keyed by profile (`t`, `g`) and weighting. Values in
percentage points are exact fraction strings. Counts are integers.

| Field | Meaning |
| --- | --- |
| `estimate` | Full panel with every owner included once |
| `marginal` | Per endpoint, the smallest values reaching 2.5% and 97.5% cumulative mass |
| `radius` | Smallest maximum absolute deviation from the two full-panel estimates covering at least 95% of draws |
| `inside` | Draws within that radius on both endpoints, including ties |
| `pass` | Draws gaining at least 5 points of preservation and changing repair by strictly more than −5 points |
| `total` | Number of ordered draws |

This stress test describes sensitivity to project composition in a selected
panel. The counts and ranges have no population confidence interpretation.
