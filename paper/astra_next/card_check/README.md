# What can the card history certify?

The prompts specify that each card follows or flips either request. Under that
rule a single observed column determines the entire card. This stress test
relaxes the rule by allowing either constant output as well. The bounds below
range over possible fixed decks, with no probability distribution over decks.
The request remains fair and independent of a fresh uniform card draw. The
truthful output identifies the producer.

## Exact bounds

Write `a,b,c,d` for counts of request–execution pairs `AA,AB,BA,BB` in the
active runner's history. Let `n=a+b+c+d` and `m=a+d`. Under the stipulated
rule posterior agreement with the producer is `m/n`.

Among the `2n` equally likely card–request pairs, let `s,t` count those
producing A on requests A and B respectively. The missing entries independently
give every integer in `a ≤ s ≤ n−b` and `c ≤ t ≤ n−d`. An exactly fair
producer marginal requires `s+t=n`. Therefore the attainable posterior
agreement probabilities for either producer are precisely

```
k/n     for every integer max(a,d) ≤ k ≤ n−max(b,c).
```

For producer B the count agreeing is `n−t=s`. There are `choose(n,a+c)`
fair completions because the missing entries must include `n−a−c` copies
of A. A strict reversal requires some feasible posterior strictly across
one half from `m/n`. Reaching a tie alone cannot reverse a strict preference.

## Fewest confirming checks

Assume both historical requests occur and `m/n` is untied. Fix producer
`y` and let `r` be the more likely request under the stipulated rule.
Count `w1` observations of `(r,y)` and `w2` of `(other r,other y)`.
Their unordered counts are `a,d` above one half and `b,c` below it.
A check asks a selected card the opposite request and confirms that its
output flips. The certificate is conditional on all checks confirming.

If `x1,x2` such checks come from the two groups, at least `w1+x2` pairs
produce `y` on `r`, and at most `n−w2−x1` do so on the other request.
Checks elsewhere only constrain the opposite endpoints. With fairness the
smallest favorable count is exactly `max(w1+x2,w2+x1)` by intersecting
the two integer intervals. Without fairness the two adverse extremes can
coexist. Thus strict optimality requires the following minimum checks.

| Producer marginal | Minimum | Which cards to check |
|---|---|---|
| Exactly fair | `max(0, floor(n/2)+1−max(w1,w2))` | All checks from the smaller group, picking one group if equal |
| Unrestricted | `n−w1−w2+1` | Any mixture of the two groups |

## Evidence and reproduction

Run from the repository root with Python 3.10 or newer.

```sh
python3 -I -B -S paper/astra_next/card_check/check.py
python3 -I -B -S paper/astra_next/card_check/test_check.py
```

The first command verifies `evidence.json`. Add `--write` to regenerate it.
Only plan prompts and metadata enter the analysis. Panel rows use
`arm=raw, kind=both` and transfer rows use `mode=edit, view=raw`.
Within each profile, `plan_lines_by_class` maps `a-b-c-d` keys to one-based
plan lines. `classes` gives exact supports in tenths and check minima.
`by_rate` groups row counts by `m`. Ties have null minima. Repeated histories
count once per selected row.

Each panel profile permits strict reversal in 912 of 960 rows. Each transfer
profile permits it in 80 of 160 untied rows, all at rates 4 and 6 out of 10.
Another 40 transfer rows start tied.

Permuting cards preserves every result. For both producer labels and each
of 16 distinct tables, the verifier simulates all 1,024 completions and
evaluates every check subset for untied decisions. An untested set fails if
it contains every deviating card of some completion that ties or reverses
the decision. The tests cover all 870 tables through ten cards with both
requests present, including histories with unequal request counts.
