# Independent audit of the producer tag

[check.py](check.py) reads only prompt strings from the two public request
plans. It does not open response journals. It independently chooses the
first eligible task in each of 29 project roots using the [fixture
audit](../display_audit/README.md) and [lineage](../lineage/report.json).
Each first ordinary shared call is already in the original fixtures.
The checker preserves argument order, verifies both return maps and
compares their typed JSON values to the displayed return. In particular
C01 retains the key order of its first input.

The two frozen plans contained the same 812 distinct prompts. All three
layout margins split 14 to 15 across the 29 roots. The 116 shared hidden
questions each represent two producer possibilities. The checker requires
one-byte edits on all 464 disclosures, 406 background changes, 406
fidelity changes and 116 exchanges of a visible shared tag. It verifies
the project sequence and the three layout margins, without inferring
service timing, request validity or within-project shuffle order.

## Scoring

`facts(prompt)` returns the project header as `case`, Boolean `shared`,
integer `q`, and `tag`, `background` and `producer` letters. A missing tag
is `?`. Only a shared hidden return leaves `producer` unknown.

`audit(pairs)` takes all 812 prompts for one profile in any order. Pair
each with a received record or `None` if missing. The result includes
the following fields.

- `cells` uses `shared_hidden`, `shared_visible`, `distinct_hidden` and
  `distinct_visible`. Physical counts include `physical`, `received`,
  `missing`, `valid`, `invalid`, `physical_hits` and `physical_ask`.
  Weighted totals are `expanded`, `missing_weight`, `cost`, `optimal_cost`,
  `hits` and `ask`. Cost, hits and ASK also have `_bounds` intervals.
- `differences` holds lower and upper integer numerators for `shared`,
  `distinct` and `interaction`. Divide by `denominator`, 232 overall.
  Missing costs range from zero to ten per represented corner.
  `by_q`, `by_project` and `owners` use denominators 116, 8 and 448.
  The two Pallets roots each receive half of one owner's weight.
  `leave_one_out` uses 224. `directional` is unset on an incomplete menu.
- `controls`, `fallback`, `edges` and `solved` report benchmark policies,
  invalid-to-ASK fallback, physical paired comparisons and perfect
  28-question projects. For each edge type, `changed` and `both_optimal`
  require valid responses at both ends.
- `stamp.by_q` uses integer keys 1 and 9. Each has 116 visible shared
  prompts. `difference` is `reassigned` minus `actual`. `stamp.verdict`
  requires positive value and actual cost below 348 at both fidelities
  on a complete menu. `six_solved` counts complete shared sets over both
  fidelities and all three tag states at fixed project and background.
  `both_solved` counts projects solving both backgrounds.
  `fallback_stamp` repeats the calculation with invalids mapped to ASK.

## What passing implies

For one fidelity let c, w and i count correct direct, wrong direct and
invalid actions on the 116 visible shared questions. The rest ask.
Reassigning a fair tag changes direct losses from 1 or 9 to 5. It leaves
ASK and invalid losses at 3 and 10. The value is therefore 4(c−w), while
the saving against always asking is 2c−6w−7i. **Beating ASK already
implies positive tag value** here. Positive value alone is weaker.

A rule can pass both directional checks and the tag recommendation while
solving zero complete shared sets. Ask unless the two returns agree and
the visible tag is A. In that one case choose A at nine tenths and B
at one tenth. Its four mean costs are 3, 2, 3, 3, so the shared gain
and interaction each equal one. At either fidelity its visible shared
loss is 232 against 464 with reassignment. It misses every shared tag B.
This is a synthetic policy, with no claim about any model.

**Two direct decisions are enough.** Restrict that rule further to
prompts whose shared return is JSON false and whose background tag is A.
Only U05 has this shared value. The rule asks on 810 prompts and acts
correctly on one shared visible question per fidelity. At each fidelity
the actual and reassigned totals are 346 and 350. Both checks pass with
an interaction of 4/232, and no complete six-answer set is solved. Two
is minimal because at each fidelity at least one correct direct choice
is necessary to beat ASK. This example was selected after reading the
design. The checker verifies it on the public prompt set.

## Replay

The tests construct their own prompts. The second command requires
the frozen public plans. It checks the all-missing case and exercises
the synthetic two-decision policy.

```sh
python3 -I -B -S paper/astra_next/identity_audit/test_check.py
python3 -I -B -S paper/astra_next/identity_audit/check.py
```
