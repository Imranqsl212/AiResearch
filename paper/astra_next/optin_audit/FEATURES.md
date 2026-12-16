# A finite control for legacy compatibility, U03–U10

**A single predicate on Python arguments separates all 561 ordinary calls from
the 15 reconstructed legacy witnesses.** It sees no project, API, client,
fixture ID, expected answer, test name or execution history. We chose the
features after inspecting both sets. This is an existence result on these
calls. It gives no estimate of performance on future calls.

## What is being separated?

For each ordinary fixture take **only the migrating client's** requirement.
For each reconstructed witness take the released requirement. Of the 561
ordinary fixtures, 150 distinguish the two defaults and 411 agree. All 15
witnesses distinguish them. The 165 unequal requirements determine the scoring
problem. Even the 411 indifferent fixtures fall on the ordinary side of the
predicate.

| API | Total ordinary | Explicit option | Omitted option | Unequal ordinary | Legacy witnesses |
|---|---:|---:|---:|---:|---:|
| U03 camelize | 69 | 36 | 33 | 26 | 5 |
| U04 is_sorted | 73 | 36 | 37 | 16 | 0 |
| U05 parseBoolValue | 70 | 37 | 33 | 15 | 1 |
| U06 do_int | 69 | 38 | 31 | 17 | 4 |
| U07 strip_punc | 71 | 38 | 33 | 20 | 1 |
| U08 rgb2hex | 70 | 37 | 33 | 16 | 2 |
| U09 smart_truncate | 70 | 39 | 31 | 18 | 0 |
| U10 redundant | 69 | 37 | 32 | 22 | 2 |
| **Total** | **561** | **298** | **263** | **150** | **15** |

## Construction

Preserve an explicitly bound option. For omitted options select the released
reference whenever any condition below holds. Otherwise select the alternate
reference. Let `x` be the first positional input.

- `x` is a tuple, an extra positional argument is a Boolean, or a keyword
  value is callable.
- `x` is a list whose first item occurs once and some item occurs at least
  three times.
- `x` is a decimal string of at least two digits whose integer is divisible
  by six.
- `x` is a string with trailing whitespace and no leading whitespace.
- `x` is a Python identifier in title case containing an underscore.
- `x` is a lowercase Python identifier. At least one underscore-delimited
  token has seven or more distinct characters, or the whole identifier has
  at least two letters, contains only letters and is strictly increasing in
  Unicode code point order.

The implementation in [features.py](features.py) uses `str.isidentifier`,
`str.istitle`, `str.islower` and Python equality for counting. It inspects
raw positional and keyword form before defaults are filled. The construction
covers these finite, nonempty argument lists with hashable sequence items.
It makes no promise about equivalent argument spellings, arbitrary iterables,
callbacks or re-entry.

The decimal rule is deliberately arbitrary. Replacing divisibility with
“the first two digits differ and the second is nonzero” gives the same
decisions on **all 576** inputs, including the explicit calls inspected as
a check. On two absent U06 inputs the rules choose opposite defaults.

| Decimal string | Divisibility rule | Digit pattern rule |
|---|---|---|
| `"13"` | Alternate | Released |
| `"60"` | Released | Alternate |

These are predictions of the selectors. Neither example was added to the
archive or run through a project.

## Limits of coarser features

For each observed feature tuple, let `a` count unequal ordinary calls and
`b` count witnesses. A selector constant on that tuple incurs at least
`min(a,b)` errors. Choosing the more frequent direction attains the bound.
Summing over tuples gives the exact minimum for that feature set. The two
columns below allow separate selectors per API or require a single selector
across APIs. Rows add information cumulatively, using the 165 unequal calls.

| Available information | Per API | Pooled |
|---|---:|---:|
| No argument information | 15 | 15 |
| Positional types, keyword names and types | 10 | 10 |
| First argument's sequence of Unicode categories or sequence item types | 3 | 3 |
| Number of distinct characters or sequence items | 1 | 2 |
| Multi-digit decimal divisible by six | 0 | 1 |
| Maximum list item multiplicity | 0 | 0 |

The three within-API collisions after adding categories are two seven-letter
lowercase strings in U03, two two-digit strings in U06 and two seven-integer
lists in U10. Distinct counts separate the first and third. Pooling brings
in an additional U04 list with the same length and distinct count as the
U10 witness. Its maximum multiplicity is two, versus three for that witness.
The explicit predicate above is a separate construction. It uses no lookup
table of observed feature tuples.

## Reproduction and interpretation

From the workspace root run

```sh
python3.11 -I -B -S paper/astra_next/optin_audit/features.py
```

The calculator uses only the standard library. Under `paper/astra_next`, it
parses the two embedded function signatures as syntax in `upstream/cases.json`
and infers the single changed default. It reconstructs 104 original calls (58
unequal), two explicit keyword copies of each (208, zero unequal), 192 calls
from `independent/holdout.json` (79 unequal) and 57 from
`suite_strength/witnesses.json` (13 unequal). It reads `optin/nodes.json`
using the tuple and callable conventions documented in `optin/witnesses.md`.

For each of 64 entries in `optin/executions.json.gz`, the calculator checks
the complete set of ordinary call hashes, both client outputs and option
insertion flags for the 561 ordinary and 15 direct calls across packages.
It compares both orders, verifies the selected failure sets against the
ledger and checks typed outputs by canonical JSON. The direct witness
receipts are keyed by node name, so their argument reconstruction relies
on the ledger. The calculator then selects the archived Keep or Global
direct return for each call. No project code or model is executed.

The projection matches **561/561** migrating requirements and **15/15**
legacy witness requirements. The witnesses are reconstructions of calls
associated with failures. A test can issue several calls and indirect
paths can depend on other behavior. This projection alone cannot establish that a new function would preserve the selected tests. A [separate execution](../optin/CONTROL.md) uses bound values and adopts the same predicates for the first argument. It distinguishes omitted options with an Ellipsis sentinel. The two selectors differ in how they handle other arguments. For example, the executed rule sees the bound error flag instead of inspecting positional form.

Reintroducing the legacy client at each of the same 561 ordinary inputs
restores all 150 disagreements. Both selectors then make 150 errors on
1,122 requests, exactly the deterministic lower bound. A feature of a
shared input cannot distinguish two clients sending that input.
