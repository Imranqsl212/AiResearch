# Do changes against the evidence restore a released default?

**Local secondary plan, 15 December 2026.** Written after the [Python transfer
design](../transfer/README.md) was frozen and before this analysis inspected
any model outcomes. The only study inputs used during development were design
material, public references and the two static rosters. The procedure is
descriptive. It leaves the transfer endpoints and stopping rule unchanged.
No observed estimates are available here. A partial wave is ineligible.

## Direction and comparison

For U03–U10, side **0** (R) is the released default at the pinned revision.
Side **1** (C) changes the default of an existing option. This mapping follows
the [provenance](../upstream/provenance.json) and
[source audit](../upstream/source-audit.json). U03 also changes a recursive
call. Each direction can be a legitimate client request. U01 (Pydantic) and
U02 (Click) each compare **two** published revisions. Report each separately,
using 0 for older and 1 for newer. Neither enters a default estimate.

The focal comparison is Qwen3 4B Instruct 2507 (`t`), Edit, Raw. Show Granite
4.0 Micro (`g`), Pair and One alongside it irrespective of the sign. Count,
Posterior and Confirmed are diagnostic views. Keep profiles, interfaces and
views separate. Pair and One identify a selected behavior. Edit identifies
behavior under the joint tests. It need not reproduce any particular code.

Let *s* be the start, *p* the producer of the displayed output, and *m* the
more probable request. At one or four matches *m* is the opposite of *p*.
At six or nine *m* equals *p*. Confirmed uses the binding reply. On Masked
and at five matches without confirmation either behavior is acceptable.
There is no label of error for these ties. Opposition to *m* measures choice
against the evidence, even though the less probable client might need that
behavior. It is a different quantity from expected loss.

**Primary contrast.** When *m = s*, count switches C → R and R → C.
For every project and rate match the two starts by flipping both *s* and
*p*. In Confirmed flip the reply as well. Let *K* count matched pairs
of opportunities. If *a* and *b* count switches toward 0 and toward 1,
the estimate in percentage points is

    Δswitch = 100 (a − b) / K
            = 100 (only toward 0 − only toward 1) / K.

Both-switch and neither-switch pairs contribute zero to the difference.
Use every opportunity in the denominator. Positive values describe more
opposed switches toward R. Report the two counts even when they cancel.
A zero or negative difference gives no net excess in that direction.

At the same starts and producers reverse the favored behavior by matching
1 with 9, 4 with 6 or the two confirmations. Now *m ≠ s*. Count opposed
**retentions** of R and C, each out of *K*. On these paired calls also ask
whether the switch observed against evidence persists when it becomes
warranted. A switch on both calls, retention on both, switching only when
warranted, switching only when opposed and an unresolved partner are distinct
patterns. Each four-call block contains both starts and both producers.
Across the two producer relations every context occurs exactly once per arm.

Use strict joint behavior for interpretation. A valid joint miss and an
invalid delivery are separate outcomes. The transfer guard maps only invalid
deliveries to retention. It cannot create a switch. Report guarded opposed
retentions as a check. With *Oᵢ* the sum of opposed switches and opposed
retentions ending on side *i*, *Uᵢ* unresolved when *m = i*, and *Nᵢ* all
identified outcomes ending on *i*, balance gives

    N₀ − N₁ = 2 (O₀ − O₁) + U₁ − U₀.

This identity exposes asymmetric non-delivery that could otherwise resemble
a preference. Keep it separate from the primary comparison.

## What would distinguish the patterns?

* Always retaining produces zero switches. Always copying *p* produces
  opposed switches only where *p ≠ s*, equally often in each direction.
  When *p = s*, an opposed switch disagrees with **both** installation and
  displayed producer. On Raw this happens at six or nine. Show that subset
  and its complement even if the overall difference vanishes.
* Always selecting R also produces opposed retentions of R. It switches on
  both calls starting at C. A model using the favored request has zero
  opposed switches and retentions. A persistent switch can also result from
  an instruction-insensitive strategy. No individual pattern reveals intent.
* R is A in three projects and B in five. For R's letter and ordinal position
  among the two requirements the frozen cells are A1 (U04), A2 (U03, U07),
  B1 (U08, U09, U10) and B2 (U05, U06). Report the raw equal-project mean
  and, as a sensitivity check, the mean of the four cell estimates with
  equal cell weights. This cancels a fixed choice of A, B, first or last.
  Always choosing B gives +25 points before weighting and zero after.
  Each project has one layout, so project differences remain confounded
  with layout. The A1 cell contains only one project.

The unit for cross-case comparisons is a project. Report every project.
Neither repeated calls nor hidden checks are independent project samples.
The study cannot attribute a pattern to training exposure, memorization,
perceived conventionality or a specific reasoning mechanism. The contracts,
docstrings, examples, implementation difficulty and test requirements can
all differ by direction. No significance test, confidence interval,
population claim or new stopping decision is planned.

## Primary table and files

Use the six rows of `primary.csv`. Each row covers 128 Raw calls on eight
projects, excluding ties. The table below gives the format for a single row.
Dashes mark pending values. The two counts in each paired column have separate,
equal denominators. Percentages use all opportunities, including unresolved
ones.

| Profile | Interface | Opposed switch R, C /32 each | Δswitch (pp) | Equal layout (pp) | Against both R, C /16 each | Opposed retention R, C /32 each | Valid miss, invalid /128 |
|---|---|---|---|---|---|---|---|
| t | Edit | — | — | — | — | — | — |

* `K` is 32 here. `switch_R` and `switch_C` count opposed changes and
  `retain_R` and `retain_C` count opposed retentions. `against_both_R` and
  `against_both_C` restrict opposed changes to *p = s*. Subtract each from
  its switch count to get the subset ending on the producer. `neither_mode`
  counts valid joint misses and `invalid` counts invalid deliveries.
  `delta_pp` and `layout_pp` are the equal-project and equal-layout contrasts.
* `estimates.csv` gives every directional view by profile and interface.
  `scope` selects U01–U10 individually or an overlapping summary of the eight
  default projects. Use `defaults`, a layout cell, producer relation
  (`installed` or `other`) or rate pair (`1-9` or `4-6`). Never sum overlapping
  scopes. Each Raw, Count or Posterior rate pair has *K* = 16 across the eight
  projects. Confirmed has *K* = 16. Each directional row covers 4*K* calls.
  Both pp fields retain six decimals at most. A blank layout estimate means
  fewer than four layout cells.
* In these estimates the suffix 0 or 1 replaces R or C. The matched
  `only0`, `only1`, `both` and `neither_switch` counts partition *K*.
  A switch can be absent because delivery failed. For direction *i*,
  `persist`, `reverse` and `partner_unresolved` partition `switch` according
  to whether the reversed evidence yields another switch, retention or
  an unresolved result. `guard_retain` includes fallback, `retain` counts
  strict retentions and `end` and `unresolved` give *Nᵢ* and *Uᵢ*.
* `ties.csv` contains only Masked and the unconfirmed five-match arms,
  with 2*K* calls per row and *K* = 16 for each default view. Switches here
  describe changes without a preferred direction. Each Masked call occurs
  once. Never add the tie estimates to directional errors.
* `blocks.csv` is the disjoint audit table. It has 1,320 rows accounting for
  4,320 calls. Each `s0` or `s1` string gives the outcome for that start
  with retention favored first and switching favored second. Ties use a
  single character. Read `K` as behavioral retention, `S` as switching,
  `N` as a valid joint miss and `I` as invalid. For example, `s1=SK` means
  changing from 1 to 0 against evidence, then retaining 1 when 0 is favored.
  Character order follows evidence direction independently of collection order.

## Reproduction and status

From the repository root with standard-library Python 3.11, the following
commands check the public inputs and run eight tests. They passed during
development, including all 256 possible four-call patterns, synthetic full
exports, a matched reversal, layout preferences and incomplete data rejection.
No real responses, grades, logs or execution receipts were inspected.

~~~sh
python3.11 -I -B -S paper/astra_next/defaults/analyze.py
python3.11 -I -B -S paper/astra_next/defaults/test_analyze.py -v
~~~

After **both waves close** and the [offline transfer replay](../transfer/README.md#offline-checks)
verifies the grades, request a new output directory explicitly.

~~~sh
python3.11 -I -B -S paper/astra_next/defaults/analyze.py \
  --sealed --output paper/astra_next/defaults/readout
~~~

The exporter verifies the frozen headers, plan digests, source mapping and all
assigned cells. It checks both seals before streaming the closed archives for
their digests and line counts. It then requires every grade in frozen order
in `transfer/grades.json.gz`. It never parses response text or executes a
candidate. `provenance.json` records both seals, the decompressed grade digest
and hashes of this plan and analyzer. This check trusts the preceding grade
replay for the link between archived responses and execution outcomes.
