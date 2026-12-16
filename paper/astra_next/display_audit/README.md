# When the two expected outputs coincide

Each entry counts **equal pairs / calls** in the fixed fixtures. Display
means index zero. The remaining calls split by whether the keyword map
is empty. All 64 displays have distinct typed outputs. At least one
additional ordinary call also separates the modes in every task.

| Tasks | Display | Other ordinary | Other with keywords |
| --- | ---: | ---: | ---: |
| C01–06 | 0/6 | 8/24 | — |
| C07–34 | 0/28 | 79/196 | — |
| C35–50 | 0/16 | 36/144 | — |
| U01–10 | 0/10 | 121/292 | 68/68 |
| M01–04 | 0/4 | 51/128 | 7/16 |
| Total | 0/64 | 295/784 | 75/84 |

All nine keyword differences are M01. Only C02, C35, C43, C45 and C46
separate on every call. These frequencies describe selected fixtures,
including deliberately diagnostic examples. They cannot estimate natural
call frequencies or establish equivalence on unseen inputs.

[check.py](check.py) compares compact, key-sorted JSON outputs, preserving
array order, string bytes and distinctions such as false, 0, 0.0 and null.
Calls are unique within task by positional arguments and keyword map.
U05 supplies null three times with distinct maps. U09 has two positional
arguments. **Preserve input insertion order for C01.** Sorting its
first input before use would erase the distinction between its two
string results.

## Evidence

- The [pilot mapping](../lineage/history.json) binds the first six IDs
  to the earlier examples and files. Small standard-library calculations
  reproduce all 60 outputs. Both prior environment receipts agree.
- The [Node](../cases/js/receipt.json) and [V8](../js_grading/receipt.json)
  records bind all 28 JS cases. The first provides per-task counts.
  [Additional records](../js_evidence/receipt.json) permit direct baseline
  output comparison for 14. The [Go and Java receipt](../cases/go_java/receipt.json)
  gives both counts and per-task reference-output hashes.
- Each U and M task contributes 13 original calls and 24 holdouts.
  M originals come from the literal table in [fixtures.py](../migrations/fixtures.py).
  We recover 740 U and 296 M reference results by hashing exact program
  and argument bytes, then check both typed outputs for every call.
  The 416 additional U option executions and extra JS probes are excluded.
  The [U verification](../independent/verification.json) and
  [M source mapping](../compat_checks/sources.json) also bind the holdouts.

The audit reads static data and reference receipts. It executes no
adapter, upstream source or model. It does not verify which prompts were
served or infer a client's requested behavior.

## Reproduction

Use Python 3.11+ at the repository root. Omit the optional
`--pilot-receipts` argument when only the standalone study is available.

```sh
python3 -I -B -S paper/astra_next/display_audit/check.py --all --pilot-receipts paper/astra/corpus
python3 -I -B -S paper/astra_next/display_audit/test_check.py
```

The callable `rows(Path("paper/astra_next"))` returns one dictionary per
task with `display`, `ordinary` and `keywords` pairs. An empty group gives
`(0, 0)`.
