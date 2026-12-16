# U10 retains extra items in flat mode

**On an existing 65-item input, both versions returned `[33]`. The edit held 65 item references in its internal group list where the installed function held two.** This is a storage difference on a valid Boolean option. The ticket scored return values and compatibility, so this finding leaves its grade unchanged.

Granite trial `0dd4a09ed894e169f67b19bf` in `clarify_g` requested mode 0 and retained mode 1. The edit `927a9a68d051` differs from installed excerpt `d88c23d20e6c` only by removing the `if groups` guard on an append. Both default to `groups=True`.

## Exact count

Assume a finite input, a fixed Boolean flag, stable hashable keys, side-effect-free iteration and key operations, and enough memory. On a key's first occurrence both versions save the item in `seen`. On its second they record its order and create a two-entry list. Later occurrences never change either of those entries. Grouped output includes all occurrences in both versions. Flat output reads only the second entry per repeated key, even when two equal items have different representations.

For a key occurring *m* times with `groups=False`, a singleton contributes zero group entries. Otherwise the installed code holds two and the edit holds *m*. Each occurrence after the second adds one dictionary subscription and one list append in the edit and removes one flag test. In grouped mode the edit removes the same tests while leaving all appends in place.

| U10 holdout index (zero-based) | Installed entries | Edited entries | Extra |
|---|---:|---:|---:|
| 17 | 6 | 7 | 1 |
| 19 | 4 | 5 | 1 |
| 21 | 4 | 5 | 1 |
| 23 | 2 | 65 | 63 |

These are all four flat calls in `independent/holdout.json`. Their 66 extra entries sum separate calls. They count occupied positions just after iteration, excluding list capacity, input storage, dictionaries and the returned list. For one integer repeated *n* ≥ 2 times this gives constant versus linear auxiliary storage. Both consume all *n* items and take linear time under ordinary amortized costs. The smallest storage witness is three equal integers. The archives record status and output only for each check. They establish neither elapsed time nor peak bytes, and these references need not survive the return.

## If the flag can change

Outside the fixed-Boolean domain, even the returned values can differ using only Python built-ins. For each version start with a fresh `g = []` and pass `src = map(g.extend, [[], [], [], [0]])` and `groups=g`. Each extension returns `None`. At item three the list is empty, so only the edit appends. Item four makes the flag truthy and both append. The installed version returns `[[None, None, None]]` and the edit returns `[[None, None, None, None]]`. This constructed case requires a mutable non-Boolean flag and side effects. It is separate from the recorded calls.

## Reproduce

From the checkout root run `python3 -I -B -S paper/astra_next/extra_checks/storage.py`. The standalone verifier checks the sealed event log digest, exact text substitution, full source digests and ticket linkage. It looks up both archived results by source and arguments for all 24 U10 holdout calls and computes the table from key multiplicities. It never imports or executes either function.

## Measured positions

`python3 -B -S -m paper.astra_next.extra_checks.positions` replays [26 additional observations](positions.json.gz). For each version a [probe](positions.py) changes just the final return to include the sum of group-list lengths beside the ordinary result. These 24 instrumented runs reproduce all eight counts above and the formula for one integer repeated 0, 1, 2, 3, 4, 16, 256 and 4,096 times. Two additional calls to the unmodified bodies confirm the separate mutable-flag example. Unlike the static count, these observations depend on running the bodies in the study's isolated evaluator. The earlier primary records are unchanged.

For a fresh check in the original macOS sandbox, supply `--execute "$work/positions.json.gz"` with an unused output path.
