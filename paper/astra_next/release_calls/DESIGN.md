# When two defaults change together

16 December 2026 UTC. Supplementary study on released code. We designed this comparison after seeing the [original mechanical results](../mechanical/README.md) and a separate scout's description of six changed functions. No executions of these six cases for this study had been observed. The [larger source survey](../release_defaults/DESIGN.md) was running, with no syntax outcomes available. The two samples answer different questions. Several package names overlap. These are exploratory comparisons and have no effect on the registered rosters.

## Case selection

An independent AI scout used public release notes, definitions and tests to look for small data transformations in Python packages that changed an optional parameter's default, with priority to Boolean changes. The scout did not consult the tool, observed answers or earlier results. Take **all six recommendations**, including unsupported signatures. Two come from the same change. The number of upstream events is five. Familiarity, ease of finding examples and release documentation influenced selection. This is a convenience sample. A third context derives expectations from sources without executing these versions.

| Task | Project | Older and newer tags | Function | Option | Old to new |
|---|---|---|---|---|---|
| D1 | jsons | v1.4.2 and v1.5.0 | default_datetime_serializer | strip_microseconds | True to False |
| D2 | dycw-utilities | 0.106.4 and 0.107.0 | one_str | case_sensitive | True to False |
| D3 | dycw-utilities | same two versions | merge_str_mappings | case_sensitive | True to False |
| D4 | RapidFuzz | v2.15.1 and v3.0.0 | QRatio | processor | default_process to None |
| D5 | ftfy | v3.4.0 and v4.0.0 | fix_text | normalization | NFKC to NFC |
| D6 | PyYAML | 3.13 and 5.1 | dump_all | default_flow_style | None to False |

The scout had identified several confounds. D3's helper uses the omitted D2 default only on the newer release. D4 changes more than the default. D5 reorders or adds options. D6 adds an option. Use common named calls, pure Python variants and simple data. Keep these limitations even if outputs happen to agree.

## Comparisons

Give the operator a binding switch order in either direction. There is no ambiguous log or language model input in this test. A direction is a function and an installed version, giving 12 directions and five project clusters. A target is the other published release on a fixed set of calls to that function. Preserve behavior for explicit old and new option values relative to the installation. Compare error classes as well as typed values. Any special output normalization must be documented and applied to all methods. Report the installation and target outputs separately even when a trial cannot be run. No silently substituting a patch when the tool declines it.

1. **Original tool, best proposal.** Use the unmodified [proposer](../mechanical/rule.py), with recursion preservation, allowing every default candidate. Use its best candidate under the tests as an upper bound within this family. Include a count of cases with none. No parameter name reaches this proposal generator. Its inability to handle keyword-only arguments is already known.
2. **Change the default globally.** Give a different procedure the parameter name and required value. Modify that default and nothing else. If a value denotes an imported routine, bind the installed version of that routine explicitly and record how. Inspect all cases where only the parameter changes. A documented default alone need not specify the behavior of the next release.
3. **Pass the option locally.** Use exactly the same information when calling the unchanged installed function. Only the migrating client supplies the new value, and only in the absence of an explicit setting. Unchanged clients keep their original calls. Compare with installing the target release and doing nothing.

For each direction show omitted-argument migration, explicit-argument preservation and the number of previously working legacy calls disturbed. The primary diagnostic is the number of directions reproducing all target default calls and retaining all installed explicit calls. Require an observed difference between releases. Refusal or unsupported execution does not establish success. Preserve the original expectations and explain any disagreement against actual released behavior. Use observed reference calls for scoring. Treat input counts as tests within directions.

## Check the unedited caller

For the two functions in the same project, run both suites under each edit one at a time. Reversing the newer D2 default alone could change D3's case-insensitive behavior. In the old installation, D3's helper may instead protect itself with an explicit argument. Also switch both defaults together. Retaining or breaking the other API's calls cannot be determined from D2's direct tests. Report an explicit witness if this happens. We anticipated the direction after seeing the scout's notes. It is not a blind prediction.

Use pinned source files and one isolated process per source variant, no installation into the host runtime, no package builds, no live personal data and no network while executing a case. If a released package requires compatibility work, list it and distinguish any reduced reproduction. Store digests and input/output receipts for offline review, with source retrieval separate. No performance-based stopping or dropping of functions.
