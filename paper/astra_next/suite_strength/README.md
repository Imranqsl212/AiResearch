# What can pass the ten Python suites and still be wrong?

**Twenty-one of 100 deliberately faulty implementations passed every frozen check for their requested behavior.** They span nine projects. For example, both Pydantic references map `phase2go` to `phase_2go`. Inserting a separator between a digit and a lowercase letter produces `phase_2_go` and passes on both checkouts. The Click variants that continue past a word ending in three dots also pass. On `Loading... Please wait.` both references stop after the first word.

This is a targeted falsification exercise. We inspected the existing tests before choosing [five changes per function](edits.py), applied each to both target implementations and sought examples the tests missed. Of 50 paired changes, 12 escaped for at least one target and nine for both. The edits are correlated and purposive. The counts cannot estimate an error rate for model submissions, developers or other repositories. No model responses informed this exercise. The original grading and test data remain unchanged.

## Which layers rejected these implementations?

Each column gives the number still accepted, out of ten per function. Start with the shown example, add the 12 hidden defaults, add both original option settings on the 13 examples where applicable, add the 24 independent calls, then require every selected source test passed by the target reference. All final survivors passed on every applicable checkout.

| Function | Shown | + hidden | + options | + independent | + source tests |
| --- | ---: | ---: | ---: | ---: | ---: |
| U01 Pydantic | 10 | 6 | 6 | 2 | 2 |
| U02 Click | 7 | 4 | 4 | 2 | 2 |
| U03 inflection | 10 | 8 | 6 | 0 | 0 |
| U04 more-itertools | 10 | 9 | 6 | 4 | 4 |
| U05 Python-Markdown | 9 | 6 | 2 | 2 | 2 |
| U06 Jinja | 10 | 8 | 6 | 2 | 1 |
| U07 TextBlob | 10 | 7 | 4 | 3 | 3 |
| U08 colour | 8 | 6 | 4 | 3 | 3 |
| U09 python-slugify | 10 | 9 | 6 | 3 | 2 |
| U10 boltons | 9 | 7 | 4 | 2 | 2 |
| **Total** | **93** | **70** | **48** | **23** | **21** |

All 16 implementations that forced a default regardless of the caller's explicit choice passed the default calls. Both sets of option checks caught all 16. Source tests alone missed five.

On this panel the independent calls alone rejected the same 77 as all input checks together. The selected source tests then exposed decimal integer precision loss in Jinja and byte counting in python-slugify. Source tests alone accepted 60 faulty files from a start matching the requested behavior and 61 from the other start. Only 24 and 29 respectively passed uniquely for the requested side. Both sides can satisfy the [required-test rule](../trees/README.md). Across starts 59 passed on all applicable revisions and 62 on at least one.

Two controls per target stay outside the 100. All 20 constant implementations returning the shown answer passed that call. All failed the hidden defaults. All 20 opposite references also failed the hidden defaults, although 14 met the requested source-test rule starting from the opposite side.

## A separate regression fixture

The [68 new calls](witnesses.json) are disjoint from the 578 frozen argument and keyword combinations within tasks. Their paired labels agree with both pinned reference files per task and [independent calculations](../independent/properties.py). On these calls all 14 programs per function have distinct response vectors, preserving JSON types and exceptions. Agreement on a finite set still leaves untested behavior open.

The [supplement](supplement.json) contains 13 of those calls. Each survivor fails exactly one call in the larger pool. Their union is a unique minimum cover **within that pool**, also verified by enumeration. Eleven defaults expose 19 survivors. Explicit TextBlob and colour options expose the remaining two. This selection uses the observed faults and requires separate reporting after frozen grading. U03 has no selected call. Only U06 distinguishes targets in the supplement.

Use each row as `[row['args'], row['kwargs']]` with the existing wrapped function. Require a successful typed JSON result equal to `row['outputs'][target]`. An empty list of additional checks imposes no restriction. Keep exact Python integers for U04 and U06, including values beyond binary64 integer precision and signed 64-bit range. Preserve the escaped CRLF, tabs and backslash. Keep the added tests outside generation prompts. No upstream source archive or installed environment is redistributed here.

## Offline replay

Run these standard-library commands from the repository root. The tests passed on CPython 3.10.18, 3.11.18, 3.12.2 and 3.14.7.

~~~sh
python3 -B -S -m paper.astra_next.suite_strength.audit
python3 -B -S -m unittest paper.astra_next.suite_strength.test_suite_strength
~~~

[Audit rows](audit.json) identify each target, failed zero-based call positions in frozen order, new witness names, first counterexample, source acceptance by checkout and layer decisions. The [tree receipt](integration.json) indexes failed nodes and measured calls against sorted node names in [the reference matrix](../trees/references.json). The portable audit executes only fixed, trusted excerpts in process and reconstructs the 168 source-test results. It accepts no submitted program. Actual project executions used the existing macOS driver, with 24 opposite-reference replays matching the archived controls.

Optional live checks use the existing isolated evaluator and an already populated [macOS arm64 tree environment](../trees/README.md) at `$work`. The first command reproduced all 26 reference labels and 21 counterexamples under CPython 3.11.18 and 3.14.7. The second repeated the 25 surviving edit and revision combinations. Every node result and call indicator matched. Omit `--survivors` to rerun all 168.

~~~sh
python3 -B -S -m paper.astra_next.suite_strength.check_supplement
python3 -B -S -m paper.astra_next.suite_strength.integration "$work" --survivors
~~~
