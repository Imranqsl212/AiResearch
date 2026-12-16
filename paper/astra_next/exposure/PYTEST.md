# Selected public pytest evidence

The [frozen reference inventory](../trees/references.json) contains 670
pytest nodes across 10 revisions of eight projects. The archive check maps
all of them to 154 class-qualified or top-level test bodies across 13
revision/file pairs. The reference monitor recorded the target in 88 nodes,
of which 22 distinguish the implementations. U08 and U10 use the separate
[doctest path](README.md).

**None of 65 reconstructed argument, option and return triples repeats a
displayed sample or literal doctest.** There are 52 direct nodes, seven
Click nodes with deterministically transformed text and six Boolean helper
cases in one node. No triple matches a standalone fixture either. The
comparison preserves types and the positional/keyword distinction. It pools
the two possible displayed snippets and sample values per project.

| Project | Calling nodes | Differing | Evidence in selected public files |
|---|---:|---:|---|
| U01 | 17 + 18 | 0 + 1 | All direct. Both `tests/test_utils.py` parameter tables begin at L519. L532 in revision 1 adds an acronym case. |
| U02 | 1 + 16 | 0 + 10 | Three CLI nodes across revisions. New `tests/test_utils.py` L473–506 has seven literal and seven marker-derived rows, respectively two and seven differing. L476 shares the empty string with hidden row 12 and the code, with explicit width 10. |
| U03 | 6 | 5 | Direct. `test_inflection.py` L114–119,342–352. The L352 answer `CamelCase` is a word in the visible docstring at excerpt L6. The corresponding argument is absent there. |
| U04 | 1 | 0 | `tests/test_more.py` L4326–4395 has 34 rows. Two start with empty lists also found in fixtures. The call receives an iterator with key, reverse and strict supplied explicitly. The node never tests the installed strict default. |
| U05 | 2 | 1 | `tests/test_apis.py` L736–745 passes a second positional `False` through a helper. L745 repeats the token `none` from the code and hidden input 3. L751–752 expects an exception. The nearby `testPreserveNone` at L747–749 is outside the selected nodes. |
| U06 | 9 | 4 | `tests/test_filters.py` L192–223 compares rendered template strings. Two `"0"` strings share a token with docstring L6. |
| U07 | 3 | 1 | `tests/test_utils.py` L11–21 has two direct rows using a setup string and one wrapper test. |
| U09 | 15 | 0 | `test.py` L533–541 has two direct calls. Thirteen wrapper nodes make 30 outer comparisons, including separator and ordering options. |

The remaining 28 calling nodes cover 14 wrapper, nine template, three CLI,
one iterator and one exception test. Outer assertions, iterator data and
exception inputs are separate partial evidence. No internal target values
are imputed from these paths. The 34 iterator expectations and four helper
results repeat a Boolean or null shown in some version of that project's
sample or doctests. Such output-only matches say little about input reuse.
These fixture counts cannot establish invocation frequency or training data.

All 28 partially reconstructed nodes have since been [profiled at runtime](../call_trace/README.md). Together they contributed 82 target invocations per implementation. The static inventory above is preserved for comparison.

## Portable replay

[public_facts.json](public_facts.json) stores file and span hashes, line
ranges, call-path categories and SHA-256 fingerprints of typed values. It
contains no test bodies. For each revision, node ranks index the sorted
reference node identifiers from zero. Lines are one-based, inclusive.
The [snapshot](snapshot.json) records weak matches and totals. Witness
locations like `1/6` mean source side 1, excerpt line 6.

The default [audit](README.md) uses these portable facts. To rebuild them
in memory, supply a directory of the pinned `<commit>.tar.gz` archives.
The first command verifies both the reconstructed facts and snapshot. The
second prints only the reconstructed facts.

```sh
python3 -B -S -m paper.astra_next.exposure --archives .research-state/followup/archives
python3 -B -S -m paper.astra_next.exposure.archive .research-state/followup/archives
```

The reader hashes every regular member against the full pinned tree
inventory before parsing the selected test files. It performs no downloads,
disk extraction, imports of upstream modules or evaluation of test code.
