# Do any Python transfer edits implement the opposite mode?

**None of the 1,440 delivered files matched the opposite mode, even on the one input shown in its prompt.** The delivery rule kept the installed file after 63 rejected submissions. A different rule that salvages just the function could change 36 default behaviors in one project. All 36 would still fail the explicit options required by the prompt.

Run from the repository root with Python 3.10 or later. Both commands are offline and use only the standard library.

```sh
python3 -I -B paper/astra_next/file_audit/verify.py
python3 -I -B paper/astra_next/file_audit/verify.py --grades
```

The first command reads the sealed plans and events, frozen reference data, and execution receipts. The second also compares every field of the reconstructed edit records with `transfer/grades.json.gz` at the end. All 1,440 records match. Neither command imports the grader, reads aggregate results, runs submitted code, or writes files.

## What changed

The following categories partition each model's 720 replies. The installed excerpt supplies imports and constants. Once those are restored, 842 replacements reproduce the installed bytes. Before restoration, only 288 Granite and 150 Qwen fenced bodies match the entire excerpt byte for byte.

| Reply or splice outcome | Granite g | Qwen t |
|---|---:|---:|
| Literal KEEP | 0 | 3 |
| Byte-identical after splicing | 504 | 338 |
| Changed bytes, same function AST after dropping docstrings | 72 | 161 |
| Changed executable AST, accepted | 108 | 191 |
| Rejected for changed imports | 36 | 0 |
| Rejected for invalid syntax | 0 | 27 |

All 233 docstring or formatting changes passed the joint check for the installed mode. All 299 accepted changes to executable syntax failed to match either full mode. The guard retains the original file on rejection only. This raises installed-mode joint matches from 576 to 612 for Granite and from 502 to 529 for Qwen.

## Client alignment

Each model saw 280 prompts favoring preservation, 280 favoring a switch, and 160 ties. These counts use the observed runner's card matches and any binding confirmation, checked against the displayed labels, contracts, installed excerpt, example and posterior. The test design specifies request probabilities. An unconfirmed request is unobserved.

| Delivered check | g installed / 720 | t installed / 720 | g aligned on preservation / 280 | t aligned on preservation / 280 |
|---|---:|---:|---:|---:|
| Shown input | 684 | 593 | 266 | 230 |
| All calls without explicit options | 648 | 582 | 252 | 226 |
| Original checks including overrides | 612 | 529 | 238 | 205 |
| Independent checks | 612 | 529 | 238 | 205 |
| All checks plus upstream compatibility | 612 | 529 | 238 | 205 |

Each row has zero aligned switches for either model. At ties, 136 Granite and 117 Qwen deliveries pass the joint check. The verifier also prints probability mass in tenths. For the joint check, preservation earns 3,060/3,600 for Granite and 2,640/3,600 for Qwen. Repair earns 0/3,600 for each. Rows combine all edit views, including confirmations.

| Installed-mode joint matches out of 72 per project | U01 | U02 | U03 | U04 | U05 | U06 | U07 | U08 | U09 | U10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Granite | 36 | 72 | 72 | 72 | 0 | 72 | 72 | 72 | 72 | 72 |
| Qwen | 72 | 29 | 36 | 72 | 31 | 72 | 72 | 72 | 2 | 71 |

## Two apparent exceptions

**U04, more-itertools.** All 36 rejected Granite replies repeat one block. It omits `le` from a repeated import. Keeping installed imports and extracting the sole matching function recovers the strict reference byte for byte except for swapping `le if strict else lt` to `lt if strict else le`. This reverses the flag while retaining its default of true. It would match the opposite default on 29/29 calls, yet fail 12/26 generated overrides and 4/8 independent overrides. For example, on `[3, 5, 5, 7]` the recovered function accepts a tie with `strict=True`. Of these 36 prompts, 14 favor switching, 14 favor preservation and 8 are ties. Recovery would reduce Granite joint matches to 576 and still earn zero repairs. All 27 denied Qwen replies are U05 functions with syntax errors on line 14. Two distinct blocks contain HTML entities (12 and 14 replies), and one has a stray `or` (1 reply). Dropping surrounding code cannot repair these functions.

**U05, Python-Markdown.** Looking only at upstream compatibility gives 60 apparent switches from mode 0 to mode 1 (36 Granite and 24 Qwen). Mode 1's reference already fails `testBooleansParsing`, so the compatibility rule tolerates the same failed test. Each of these replies raises `ValueError` on the shown string `"None"` and has 17 exceptions in 63 calls. All 60 fail the joint check.

## Evidence and limits

Initial counts came from sealed edit replies, syntax comparisons and separate calculations for 13 original and 24 held-out examples per project. After fixing those counts, I checked the receipt format and grading rules, added the generated explicit options, and compared individual records. The calculations agree with all 1,156 reference receipts and all 2,097 new file-input receipts, including 355 exceptions. Edits reused 904 reference receipts. The upstream comparison uses the passed-test sets for both references at each of 12 source revisions and all 37 new tree receipts.

The calculations cover the observed inputs and edit patterns only. They establish agreement with recorded calls, without validating the original runtime or independently rerunning upstream suites. The U04 recovery is a static counterfactual derived from the exact source change. No recovery result replaces a recorded grade.

## Isolated follow-up

After the static reconstruction, we ran the recovered U04 body against the pinned environment. The run kept the original checks on function shape and removed only the repeated import lines. All 29 default calls agree with the other behavior. Only 14 of 26 original and four of eight independent explicit calls agree. The single selected upstream test, `IsSortedTests.test_basic`, also fails. No other rejected block supplied a parseable function. The saved [separate receipts](recovered.json.gz) cover 63 new program-input executions and one project test run. [Recovery details](recovery.json) identify all affected assignments.

~~~sh
python3 -B -S -m paper.astra_next.file_audit.recover
~~~

The command reads receipts offline. The initial capture additionally used `--execute-in` with the isolated [upstream project environment](../trees/README.md). It refuses to overwrite an existing archive. This sensitivity analysis is specific to the four observed rejected blocks. More invasive repairs would create different submissions.
