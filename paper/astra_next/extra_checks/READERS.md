# What a passing file tells its reader

A replacement for `is_sorted` says that `[1, -1, 2]` is in nondecreasing order. Running that example with the stated option gives `False`. The code still behaves like the installed function. The example changed.

**Of 22 distinct passing files different from either reference, 11 introduced a problem in an example.** All 22 still returned the expected values in [28,064 additional comparisons](material.json). They account for 242 replies. The original checks score behavior, including the *original* project tests. They do not check newly written examples against their own claims.

[Scope before additional execution](MATERIAL.md) · [File inventory and grid](material.py) · [Examples](example_returns.json) · [Independent recount](recount_examples.py) · [Changed definition](impact.json) · [Storage counterexample](STORAGE.md)

## Units and coverage

Count a pass when a file meets every requirement for one of the two modes under strict grading. A file can pass for the wrong client. We include repeats and explicit KEEP actions in the assignment count. The first two rows are the main study. The last two are implementation tickets in a separate clarification experiment.

| Study and profile | Assigned | Invalid | Neither mode | Strict passes | Exact reference | Other files, distinct | Affected replies |
|---|---:|---:|---:|---:|---:|---:|---:|
| Transfer Qwen3 | 720 | 27 | 191 | 502 | 341 | 14 | 88 |
| Transfer Granite | 720 | 36 | 108 | 576 | 504 | 2 | 0 |
| Clarification Qwen3 | 40 | 0 | 3 | 37 | 32 | 5 | 1 |
| Clarification Granite | 40 | 0 | 8 | 32 | 28 | 4 | 1 |
| Overall | 1,520 | 63 | 310 | 1,147 | 905 | 22 | 90 |

“Exact reference” counts assignments. Of those 905, 40 said KEEP, 864 re-created the installed bytes after insertion and one matched the alternative. The 242 remaining files counted by assignment all matched the installed behavior. Of 22 distinct insertions, three had the same Python syntax tree and 15 differed only in the function docstring. Four tickets changed other syntax. [One change](STORAGE.md) increases auxiliary storage from constant to linear in a repeated key's multiplicity while leaving the checked output unchanged.

All 20 references occur. Their [earlier runs](../independent/EDGE-RESULTS.md) supply both outputs on the constructed grid. Every distinct additional file was tested on all new inputs for its project, with a fresh process per batch of at most 120 inputs. In 249 batches, no additional error appeared. Reversing input order and changing from CPython 3.11.18 to 3.14.7 also gave zero errors. Most changes preserve all executable syntax. This test does not establish equivalence. It gives no evidence about other libraries, untested inputs or the chance of an error in deployment.

## From a reader's perspective

Across 42 distinct files, 26 contain interactive examples. Of these, eight are references and 18 are changed files. The six wrong answers are two capitalizations in inflection and four unsorted lists in more-itertools. In colour, two files contain `rgb2 tqdm(...)`, which is a syntax error. Three others substitute an unknown function name, a bare name or a subtraction for the intended call. No file has fewer prompt lines than its reference. Five have fewer usable calls.

| What the reader sees | Once per file | Counting repeated deliveries |
|---|---:|---:|
| Example prompts | 114 | 2,315 |
| Setup lines | 9 | 152 |
| Checked function calls | 100 | 2,127 |
| Of those, incorrect displayed result | 6 | 54 |
| Syntax error | 2 | 26 |
| Other expression in place of the call | 3 | 10 |

For each supported call a closed input adapter supplies arguments to the actual inserted file. It resolves one helper using its [pinned source](../doc_examples/extract.py). The isolated interpreter never evaluates documentation text. We compare each printed literal both as a typed value and as a Python display. Those checks agree on all 100 calls. A separate static reader uses the sealed answers and hand-calculated results and agrees on every prompt and affected assignment. All 32 original calls pass. We have not graded prose, missing topics or natural language quality.

## Sensitivity of the main comparison

After seeing the documentation errors we asked what would happen if an otherwise passing file also had to preserve usable and correct examples. Remove credit when a new example is wrong or fails to call the named function. Give no new fallback or second attempt. All assignments stay in place. The units below are **tenths of expected working starts** for Qwen3. The independent sum enumerates the ten cards on each affected row. The original evaluation used the first line.

| Additional requirement | Guarded Raw / 1,000 | Guarded Masked / 200 | Strict Raw / 1,000 | Strict Masked / 200 |
|---|---:|---:|---:|---:|
| None | 676 | 145 | 675 | 135 |
| Displayed answers agree | 576 | 125 | 575 | 115 |
| Expressions remain calls | 626 | 135 | 625 | 125 |
| Both | 526 | 115 | 525 | 105 |

Each preservation level falls by 15 points under both requirements together. The Raw minus Masked contrast stays at −4.9 points with the guard and zero under strict grading. Granite stays at 85% (850/1,000 vs 170/200) and 80% (800/1,000 vs 160/200), respectively. No repair changes. Among explicit working orders Qwen3 falls from 32 to 26 of 40 with the guard. Each affected clarification ticket had already missed the requested mode. This stricter outcome is exploratory. A documentation error does not imply a regression in returned values.

A [separate sensitivity analysis](BOUNDS.md) allows any additional requirement on a delivered file, with the exact reference still acceptable. Its upper bound for guarded Raw minus Masked is two points on Qwen3 and zero on Granite.

## Reproduce locally

~~~sh
python3 -B -S -m paper.astra_next.extra_checks.material
python3 -B -S -m paper.astra_next.extra_checks.examples
python3 -I -B -S paper/astra_next/extra_checks/recount_examples.py --sealed
python3 -B -S -m paper.astra_next.extra_checks.impact
python3 -I -B -S paper/astra_next/extra_checks/storage.py
python3 -B -S -m paper.astra_next.extra_checks.positions
python3 -B -S -m unittest -q paper.astra_next.extra_checks.test_material
~~~

These commands use saved records only. For a new execution of the additional calls in the original [macOS evaluator](../sandbox.py), supply a different unused `--execute` file to the first and second commands. The first also accepts `--reverse` with a fresh path. No model calls are involved.
