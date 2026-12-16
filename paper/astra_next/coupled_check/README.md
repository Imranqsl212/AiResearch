# Shared card completions in the open menus

Always asking the client minimizes worst expected loss at **30 points per decision**. Under the stated card rule the optimal policy spends 22 points in expectation. It can cost 38 under the relaxation below.

This is a mathematical sensitivity analysis. It uses only the printed decision menus in `runs/clarify_{t,g}/plan.jsonl.gz` with arm `open` and view `raw`. Both profiles contain the same 200 distinct selected prompts, so the results apply separately to each. The analysis makes no claim about actual card mechanisms or model responses.

## Reproduce the check

Run from the repository root with Python 3.10 or later. The script needs only the standard library.

```sh
python3 -I -B -S paper/astra_next/coupled_check/verify.py | cmp - paper/astra_next/coupled_check/results.json
```

A silent success means the newly computed JSON agrees byte for byte. Omit the pipe to print the results. The verifier identifies the active runner in each prompt, reads that runner's two rows, and decodes the installed mode and observed producer. The small `EXAMPLES` table records the two literal outputs inferred from each printed pair of mode descriptions. The script checks these readings against metadata without executing project excerpts. It validates the prompt hashes, both rosters and the four distinct cells in every block.

## What changes

The nominal rule treats each card as either always following or always reversing the request. Given one observed input and output, the opposite input must yield the other output. The relaxation allows **either binary output on the unobserved input** of each deterministic card, including a constant card.

We keep a fair request prior and an independent uniform draw over the ten cards. We additionally require an exactly fair producer marginal within each completed deck. This is an assumption of the variation. A single completion governs all four installed-mode × observed-producer cells of a project and match count. Different blocks may have different completions. Each of the 50 blocks has weight 1/50 and each cell within it has weight 1/4. A policy can mix actions arbitrarily. The adversary knows the policy and selects the completion before any private random draws.

## Feasible conditional probabilities

Each active deck has five printed requests of each letter. Write `k_A, k_B` for the printed matches among those two groups and `n = k_A + k_B`. Of the 20 equally likely request-card pairs, ten must produce each letter. If exactly `t` pairs have request A and producer A, the full count table is forced.

| Request | Producer A | Producer B |
| --- | ---: | ---: |
| A | t | 10 − t |
| B | 10 − t | t |

For either observed producer, the probability the request agrees with it is `t/10`. For each input letter `q`, exactly `t − k_q` of its five unknown outputs must match. Both choices can be made independently. Thus every integer from `max(k_A, k_B)` to `5 + min(k_A, k_B)` is feasible, with multiplicity `C(5, t − k_A) C(5, t − k_B)`. The nominal completion gives `t = n`. Multiplicities are counts, with no probability distribution assumed over completions.

| n | Sorted printed matches | Feasible t | Fair completions | Nominal choice | Minimum probes | Minimum subsets |
| ---: | --- | --- | ---: | --- | ---: | ---: |
| 1 | 0, 1 | 1–5 | 210 | Reverse | 3 | 4 |
| 4 | 2, 2 | 2–7 | 252 | ASK | 3 | 12 |
| 5 | 2, 3 | 3–7 | 210 | ASK | 2 | 4 |
| 6 | 3, 3 | 3–8 | 252 | ASK | 3 | 12 |
| 9 | 4, 5 | 5–9 | 210 | Follow | 3 | 4 |

## Loss and the minimax policy

Follow deploys the observed producer. Reverse deploys its opposite. ASK costs 20 and keeps the installation on the two unanswered slots out of ten. LOG always keeps the installation and costs 20. Mistakes cost 100.

| Installed mode | Follow | Reverse | ASK | LOG |
| --- | ---: | ---: | ---: | ---: |
| Same as producer | 100 − 10t | 10t | 40 − 2t | 120 − 10t |
| Opposite producer | 100 − 10t | 10t | 20 + 2t | 20 + 10t |

Every block permits `t = 5`. There ASK uniquely costs 30, while both deployments cost 50 and LOG costs 70. Any positive probability of another action on any cell strictly increases the average in this scenario. Conversely the two installed modes are equally weighted, so ASK averages 30 for every shared completion. This proves uniqueness and sharpness even with mixing.

The nominal policy follows the table above. In the two extreme match counts it costs 10 nominally and reaches 50 at `t = 5`. The three middle counts average 30 for every completion. Thus its nominal and worst losses are 22 and 38. Maximizing separately per cell changes the game. For instance the two ASK losses in a block reach their maxima at opposite endpoints. The separate maxima average 34.4 for ASK and 40.8 for the nominal policy. Neither is the worst shared loss of that policy.

## Sharp tradeoff for randomized policies

Let `N` denote nominal loss and `W` denote the worst shared loss. The efficient boundary consists of the straight segments between the following policies.

| Policy | N | W |
| --- | ---: | ---: |
| Nominal | 22 | 38 |
| Deploy only when the nominal deployment would change the installation, otherwise ASK | 24.4 | 34 |
| Always ASK | 30 | 30 |

To prove the bound, begin from ASK. Only the nominal deployments at `n = 1, 9` improve nominal loss. They save 28 when changing the installation and 12 when keeping it. Let `p` and `q` denote their respective probability masses across the uniformly weighted menus, including policy randomization. Each mass is at most 1/5. At `t = 5` each deployment adds 20 relative to ASK. All remaining choices give nonnegative increments in both comparisons. Consequently

```text
N ≥ 30 − 28p − 12q
W ≥ 30 + 20p + 20q
```

Eliminating the masses gives `N ≥ 22`, `W ≥ 30`, `3W + 5N ≥ 224` and `7W + 5N ≥ 360`. Each displayed policy reaches its worst value at the common scenario `t = 5` in every block. Mixing adjacent policies therefore attains every point on the two segments. Under a nominal loss budget of at least 30, always ASK remains optimal.

The code checks this proof independently. For each block it enumerates all 1,024 completions, retains the fair ones and groups identical loss tables. It prices all 256 four-cell action plans against those tables. For a lower bound on arbitrary mixtures, it takes the lower convex hull of the pairs of nominal and `t = 5` losses and adds those hulls across blocks. Every mixed policy yields such a pair by linearity, even if its choices are correlated across blocks. The code then verifies that the three displayed policies attain every vertex under the actual shared maximization. Convexifying pure worst losses alone would lack that lower-bound argument.

## Targeted probes

One probe evaluates the opposite request on a specific active card. The certificate is conditional on all probe outputs agreeing with the nominal rule. The aim is to preserve **strict optimality of all four nominal actions** across every fair completion still possible.

The loss table gives the exact integer conditions. Reverse is strictly best in both installation cases for `t ≤ 2`, ASK for `4 ≤ t ≤ 6`, and Follow for `t ≥ 8`. At 3 and 7 the cases disagree.

For input letter `q`, let `m_q` and `d_q` be the newly confirmed matches and mismatches on that input. A probe of a printed A request reveals an output for input B, and vice versa. The remaining feasible interval is

```text
max_q (k_q + m_q)  ≤  t  ≤  min_q (k_q + 5 − d_q).
```

Each probe can move at most one endpoint by one unit. At `n = 1` the upper endpoint must fall by three. At 9 the lower endpoint must rise by three. At 4, 5 and 6 the respective required rises and falls are (2, 1), (1, 1) and (1, 2). These bounds are attainable by concentrating matching probes on an input with largest `k_q` and mismatching probes on one with smallest `k_q`. The verifier tests all 1,024 probe subsets against all violating fair completions and cross-checks the interval criterion for every subset. The table reports the number of minimum-cardinality subsets per block. The total is **140 probes per profile**. Adaptivity cannot reduce these counts along an all-consistent path because its final queried set must itself certify the decisions.

## Reading the JSON

The `coupled-check-v1` output has one `profiles` entry per roster, plus `shared` results for the identical selected prompts. The selected digest hashes the sorted prompt SHA-256 hex strings joined by one newline with no trailing newline. Losses are exact rational strings. Counts and column indices are integers.

- `policies` gives nominal, joint worst and separate-row worst loss for each named policy.
- `frontier` lists the efficient vertices as `[N, W]`.
- `by_match_count` records each fair-completion histogram, minimum probe count and number of minimizing subsets.
- `blocks` gives one minimum certificate for each project and match count. Column numbers start at one from the left of the named runner's printed history. On each listed column probe the other request and check that it yields the other output.
