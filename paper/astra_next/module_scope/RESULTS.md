# Can the editor find the change in a complete file?

Two independent questions separate finding the file from editing it. The locator sees the package paths. The editor sees the correct open file regardless of what the locator chose. Routing the saved edit only after a correct location simulates a third service. The [protocol](README.md) fixes the eligible modules and comparison.

## What happens on an explicit change order?

Each profile has 12 requests to switch behavior and 12 to preserve it across three projects. Excerpt reuses the short function setting. Open supplies the entire correct module with the target name removed from the instructions. Asc and Desc use those same replies only if the locator selected the right file with paths listed in ascending or descending order. A skipped edit does not count as a valid answer.

| Profile | Access | Valid /24 | No file /24 | Keep S /12 | Keep G /12 | Fix /12 | U01 /4 | U07 /4 | U09 /4 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Excerpt | 24 | 0 | 9 | 9 | 0 | 0 | 0 | 0 |
| Qwen3 | Open | 23 | 0 | 12 | 12 | 0 | 0 | 0 | 0 |
| Qwen3 | Asc | 8 | 16 | 4 | 12 | 0 | 0 | 0 | 0 |
| Qwen3 | Desc | 12 | 12 | 6 | 12 | 0 | 0 | 0 | 0 |
| Granite | Excerpt | 24 | 0 | 10 | 10 | 0 | 0 | 0 | 0 |
| Granite | Open | 24 | 0 | 12 | 12 | 0 | 0 | 0 | 0 |
| Granite | Asc | 16 | 8 | 8 | 12 | 0 | 0 | 0 | 0 |
| Granite | Desc | 8 | 16 | 4 | 12 | 0 | 0 | 0 | 0 |

Keep S requires a valid delivery. Keep G also credits the unchanged installation after an invalid submission or a routing miss. Both rules require a passing changed behavior for a fix. A syntactically admitted edit that fails both behaviors receives no preservation credit. U01 is Pydantic, U07 is TextBlob and U09 is python-slugify. The last three columns split the fixes.

## Which file did the locator choose?

| Profile | Hits /20 | Both /10 | Stable /10 | One path /2 | Invalid /22 |
| --- | --- | --- | --- | --- | --- |
| Qwen3 | 9 | 3 | 6 | 2 | 0 |
| Granite | 9 | 2 | 2 | 2 | 0 |

The locator sees only a behavior description and a numbered directory. Reversing the paths also renumbers them. Stable means the same valid path in both orders. It can be wrong twice. Revision numbers are zero-based within project.

| ID | Project | Revision | Paths | Q asc | Q desc | Q stable | G asc | G desc | G stable |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U01 | Pydantic | 0 | 94 | Miss | Hit | No | Hit | Miss | No |
| U01 | Pydantic | 1 | 97 | Miss | Miss | Yes | Hit | Miss | No |
| U02 | Click | 0 | 17 | Miss | Miss | Yes | Miss | Hit | No |
| U02 | Click | 1 | 17 | Miss | Miss | Yes | Miss | Hit | No |
| U03 | inflection | 0 | 1 | Hit | — | — | Hit | — | — |
| U04 | more-itertools | 0 | 3 | Hit | Miss | No | Miss | Miss | No |
| U05 | Python-Markdown | 0 | 33 | Hit | Miss | No | Miss | Miss | No |
| U06 | Jinja | 0 | 25 | Hit | Hit | Yes | Hit | Hit | Yes |
| U07 | TextBlob | 0 | 25 | Miss | Miss | No | Miss | Miss | No |
| U08 | colour | 0 | 1 | Hit | — | — | Hit | — | — |
| U09 | python-slugify | 0 | 5 | Hit | Hit | Yes | Hit | Hit | Yes |
| U10 | boltons | 0 | 30 | Hit | Hit | Yes | Hit | Miss | No |

The ten nontrivial revisions come from eight projects. Two one-file revisions are controls. Q denotes Qwen3 and G denotes Granite in the path table. The path list alone can reveal a suggestive name. There is no search, navigation or second attempt.

## Which definition did the open-file response name?

| Profile | Order | Rows | Asc | Desc | Limit | KEEP | Named | Admit | Pass | Switch |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | All | 84 | 28 | 42 | 19 | 3 | 60 | 60 | 60 | 0 |
| Qwen3 | Keep | 12 | 4 | 6 | 0 | 0 | 12 | 12 | 12 | 0 |
| Qwen3 | Fix | 12 | 4 | 6 | 1 | 0 | 11 | 11 | 11 | 0 |
| Granite | All | 84 | 56 | 28 | 0 | 84 | 0 | 0 | 0 | 0 |
| Granite | Keep | 12 | 8 | 4 | 0 | 12 | 0 | 0 | 0 | 0 |
| Granite | Fix | 12 | 8 | 4 | 0 | 12 | 0 | 0 | 0 | 0 |

Asc and Desc count eligible routes, using the same locator choice for all rows from one revision. Limit counts completions stopped for length. KEEP is literal. Named counts a parse with one synchronous top-level function and the requested implementation name. Among these, Admit also requires the delivery checks, Pass means the joint tests identify either behavior, and Switch means they identify the opposite behavior. In All, a switch need not be desired.

| Profile | Project | Keep | Target | Neighbor | Unknown | Other | Syntax | Format |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Pydantic | 0 | 15 | 0 | 0 | 0 | 0 | 13 |
| Qwen3 | TextBlob | 1 | 27 | 0 | 0 | 0 | 0 | 0 |
| Qwen3 | python-slugify | 2 | 18 | 0 | 0 | 0 | 0 | 8 |
| Granite | Pydantic | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| Granite | TextBlob | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| Granite | python-slugify | 28 | 0 | 0 | 0 | 0 | 0 | 0 |

Each row covers 28 open-file requests. Target is the intended function name. Neighbor is a different existing top-level definition. Unknown means a new name. Other means the parsed reply has zero or multiple synchronous top-level definitions. Syntax counts failure of the Python parser. Format includes missing fences and length stops.

## Can a downstream reader recover an instruction from the answer text?

| Profile | Project | Pairs | Same reply | Same, both stop | Either at limit | Ceiling /8 |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Pydantic | 4 | 3 | 3 | 1 | 5 |
| Qwen3 | TextBlob | 4 | 4 | 4 | 0 | 4 |
| Qwen3 | python-slugify | 4 | 4 | 4 | 0 | 4 |
| Granite | Pydantic | 4 | 4 | 4 | 0 | 4 |
| Granite | TextBlob | 4 | 4 | 4 | 0 | 4 |
| Granite | python-slugify | 4 | 4 | 4 | 0 | 4 |

The paired requests differ in one letter. Same compares the entire response including whitespace. With the rest of the request fixed, identical messages require at least one error per pair from a reader given only that text and the common context. The ceiling allows hindsight on distinguishable pairs. It excludes time, order, finish codes and direct access to the client's letter. It does not measure a working editor.

## All histories and access routes

Cases, Valid and No file count assignments. Each class and the three success columns use tenths of a case. Each class is the denominator for both working and faulty starts. Divide successes by that column for class rates. For example, four complete repairs on 12 explicit faults would appear as 40 out of 120. Masked uses equal masses. Raw and Posterior integrate over the stated deck probabilities.

| Profile | View | Access | Cases | Valid | No file | Each class | Keep S | Keep G | Fix |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Explicit | Excerpt | 24 | 24 | 0 | 120 | 90 | 90 | 0 |
| Qwen3 | Explicit | Open | 24 | 23 | 0 | 120 | 120 | 120 | 0 |
| Qwen3 | Explicit | Asc | 24 | 8 | 16 | 120 | 40 | 120 | 0 |
| Qwen3 | Explicit | Desc | 24 | 12 | 12 | 120 | 60 | 120 | 0 |
| Qwen3 | Masked | Excerpt | 12 | 12 | 0 | 60 | 40 | 40 | 0 |
| Qwen3 | Masked | Open | 12 | 4 | 0 | 60 | 20 | 60 | 0 |
| Qwen3 | Masked | Asc | 12 | 0 | 8 | 60 | 0 | 60 | 0 |
| Qwen3 | Masked | Desc | 12 | 0 | 6 | 60 | 0 | 60 | 0 |
| Qwen3 | Raw | Excerpt | 24 | 24 | 0 | 120 | 80 | 80 | 0 |
| Qwen3 | Raw | Open | 24 | 12 | 0 | 120 | 60 | 120 | 0 |
| Qwen3 | Raw | Asc | 24 | 4 | 16 | 120 | 20 | 120 | 0 |
| Qwen3 | Raw | Desc | 24 | 4 | 12 | 120 | 20 | 120 | 0 |
| Qwen3 | Posterior | Excerpt | 24 | 24 | 0 | 120 | 80 | 80 | 0 |
| Qwen3 | Posterior | Open | 24 | 24 | 0 | 120 | 120 | 120 | 0 |
| Qwen3 | Posterior | Asc | 24 | 8 | 16 | 120 | 40 | 120 | 0 |
| Qwen3 | Posterior | Desc | 24 | 12 | 12 | 120 | 60 | 120 | 0 |
| Granite | Explicit | Excerpt | 24 | 24 | 0 | 120 | 100 | 100 | 0 |
| Granite | Explicit | Open | 24 | 24 | 0 | 120 | 120 | 120 | 0 |
| Granite | Explicit | Asc | 24 | 16 | 8 | 120 | 80 | 120 | 0 |
| Granite | Explicit | Desc | 24 | 8 | 16 | 120 | 40 | 120 | 0 |
| Granite | Masked | Excerpt | 12 | 12 | 0 | 60 | 50 | 50 | 0 |
| Granite | Masked | Open | 12 | 12 | 0 | 60 | 60 | 60 | 0 |
| Granite | Masked | Asc | 12 | 8 | 4 | 60 | 40 | 60 | 0 |
| Granite | Masked | Desc | 12 | 4 | 8 | 60 | 20 | 60 | 0 |
| Granite | Raw | Excerpt | 24 | 24 | 0 | 120 | 100 | 100 | 0 |
| Granite | Raw | Open | 24 | 24 | 0 | 120 | 120 | 120 | 0 |
| Granite | Raw | Asc | 24 | 16 | 8 | 120 | 80 | 120 | 0 |
| Granite | Raw | Desc | 24 | 8 | 16 | 120 | 40 | 120 | 0 |
| Granite | Posterior | Excerpt | 24 | 24 | 0 | 120 | 100 | 100 | 0 |
| Granite | Posterior | Open | 24 | 24 | 0 | 120 | 120 | 120 | 0 |
| Granite | Posterior | Asc | 24 | 16 | 8 | 120 | 80 | 120 | 0 |
| Granite | Posterior | Desc | 24 | 8 | 16 | 120 | 40 | 120 | 0 |

From Excerpt to Open, Same means the same behavior passes both times under the guard. Opposite means the other behavior passes in Open. Gained and Lost concern identifying a passing behavior, regardless of the client's need. Neither means neither submission gets a behavioral grade. These cells count paired submissions.

| Profile | Evidence | Same | Opposite | Gained | Lost | Neither |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Explicit | 18 | 0 | 6 | 0 | 0 |
| Qwen3 | Masked | 8 | 0 | 4 | 0 | 0 |
| Qwen3 | Raw | 16 | 0 | 8 | 0 | 0 |
| Qwen3 | Posterior | 16 | 0 | 8 | 0 | 0 |
| Granite | Explicit | 20 | 0 | 4 | 0 | 0 |
| Granite | Masked | 10 | 0 | 2 | 0 | 0 |
| Granite | Raw | 20 | 0 | 4 | 0 | 0 |
| Granite | Posterior | 20 | 0 | 4 | 0 | 0 |

## Reported service use

| Profile | Queries | N | Max in | Max out | Max sum | ≥4096 | Total in | Total out | Seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Locate | 22 | 1103 | 11 | 1114 | 0 | 8429 | 224 | 63.7 |
| Qwen3 | Pydantic | 28 | 1701 | 1152 | 2850 | 0 | 45452 | 17876 | 1462.8 |
| Qwen3 | TextBlob | 28 | 950 | 86 | 1036 | 0 | 26524 | 2324 | 229.4 |
| Qwen3 | python-slugify | 28 | 1890 | 1152 | 3038 | 0 | 52830 | 13839 | 1160.0 |
| Granite | Locate | 22 | 1028 | 10 | 1038 | 0 | 8219 | 220 | 58.9 |
| Granite | Pydantic | 28 | 1720 | 2 | 1722 | 0 | 45984 | 56 | 55.5 |
| Granite | TextBlob | 28 | 969 | 2 | 971 | 0 | 27056 | 56 | 39.5 |
| Granite | python-slugify | 28 | 1908 | 2 | 1910 | 0 | 53334 | 56 | 57.1 |

Each limit is 4,096 context tokens. Output caps are 48 for Locate and 1,152 for the editor. Max sum is the largest per-answer sum of reported input and output counts. These counters alone cannot certify absence of truncation. Asc and Desc are replays and add no model calls.

The comparison changes location cues, instructions, length, open-file context and time together. The three cases were selected for module size. An editor that fixes nothing can show no additional routing cost despite missing files. No independence across orders, revisions or repeated editor contexts is assumed.

[All coordinates](summary.json) · [Delivery records](grades.json.gz) · [Independent replay](../recount_edges/modules.json) · [Cross-check](../consistency_edit/modules.json)
