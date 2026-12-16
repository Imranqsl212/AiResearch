# What the selected tests actually called

Of 670 pytest nodes across ten revisions, 88 reached the selected function. They called it **148 times in the released installation and 153 times with the alternative implementation**. No call repeated even the first argument of a displayed sample or literal docstring call in the same project as the same typed value. The other two revisions use original documentation examples. Nine of those ten nodes call the function, and all nine appear with answers in the released excerpts.

[Scope before tracing](DESIGN.md) · [Original node table](../trees/README.md) · [Static analysis](../exposure/PYTEST.md) · [Receipt archive](calls.json.gz) · [Counts](results.json) · [Independent reader](verify.py)

## What a node can hide

The earlier source reading recovered 65 complete triples of arguments, options and expected value from 60 nodes. All 65 occurred with the expected results on the corresponding release. An inflection test at rank 4 also made a recursive call. This gives 66 calls from those 60 nodes. The other 28 nodes made 82 calls. A wrapper can produce many calls and a single test can pass an iterator to the target repeatedly on different inputs.

| Source of invocation | Nodes | Released | Alternative |
|---|---:|---:|---:|
| Direct | 52 | 53 | 58 |
| Click marker cases | 7 | 7 | 7 |
| Markdown helper | 1 | 6 | 6 |
| Wrappers | 14 | 31 | 31 |
| Templates | 9 | 9 | 9 |
| Command line | 3 | 7 | 7 |
| Iterator | 1 | 34 | 34 |
| Exception | 1 | 1 | 1 |
| All selected calling pytest nodes | 88 | 148 | 153 |

The last two columns count invocations. Each of the twelve selected revisions receives its own function and the other function for that project. The five additional calls in the right column are recursive calls in `camelize` under the changed default. The overlap calculation counts nested calls on both sides. Counts describe two executions per node. They are neither independent test inputs nor additional model answers.

## Exact matches, weaker matches and controls

We pool the two displays for each task. We compare the sample and literal docstring examples, preserving argument types and distinguishing positional from keyword arguments. Across the ten projects these give 27 distinct project and argument combinations (ten samples and 17 documentation calls). A second comparison binds the parameters of the implementation under test and fills in omitted defaults. The latter can unite two differently written calls.

| Source | Calls | Literal calls with returns | Exceptions | Nonliteral input | Visible triple | With defaults filled |
|---|---:|---:|---:|---:|---:|---:|
| pytest, released | 148 | 112 | 1 | 35 | 0 | 0 |
| pytest, alternative | 153 | 117 | 1 | 35 | 0 | 0 |
| doctest, released | 9 | 7 | 0 | 2 | 7 | 7 |
| doctest, alternative | 9 | 7 | 0 | 2 | 4 | 6 |

* A complete match requires both the call and its return value. A failing test can still yield a return value. The expected exception from Markdown is recorded separately. No pytest call repeated the **input alone** from the visible examples, 120 hidden calls, 208 overrides or 240 independent calls in its own project, with or without defaults filled. Two first arguments matched private evaluation inputs in each behavior. The empty string in Click was supplied alongside an explicit width. Markdown’s `none` had an extra positional argument.
* The 35 nonliteral pytest calls have a list iterator (34 calls) or an instance of a class with an integer conversion method (one Jinja call) as first argument. Neither type appears among those literal first arguments. We did not consume the iterators. A separate check after inspection compares the underlying public lists where recoverable. Of 33 literal lists two empty lists match a hidden first argument. None matches a displayed one. The [remaining source row](../exposure/public_facts.json) at line 4333 of `tests/test_more.py` contains a nonfinite value.
* The doctest controls are calls taken from visible documentation. Two use `str.lower` as a key in boltons. Their list arguments match the corresponding written examples. The literal comparison excludes the callable. The [docstring audit](../doc_examples/README.md) handles these through a specific adapter. The additional first-argument check also covers the helper in inflection and a callable in more-itertools.

This audit addresses literal overlap with the selected checks. For example, a list and an iterator over that list are different typed arguments but can pose essentially the same task. Familiarity from training, informative comments and similar inputs remain possible. Calls made by the two references cannot characterize every path an edited program might take.

## Verification

For each of 24 reference and revision combinations we ran the original [disposable package harness](../trees/README.md) twice. One process profiled the unmodified reference. Another added a [single decorator](child.py) that records hashes of positional and keyword arguments and results. The profiler sees values after binding and cannot independently recover positional syntax. Both methods agreed on the node, call sequence, bound fingerprints, return values and exception locations. All test outcomes and target-call flags matched the original receipts. Repeating in reverse order reproduced the same compressed archive.

Ranks are zero-based within the sorted node IDs of the revision and sequences are zero-based in call order. Nonliteral fingerprints encode only types for unsupported values. Source digests and selected test outcomes tie the records to [the original references](../trees/references.json). No model completions are executed. The following checks require only Python 3.11 or later.

~~~sh
python3 -B -S -m paper.astra_next.call_trace.study
python3 -I -B -S paper/astra_next/call_trace/verify.py
python3 -B -S -m paper.astra_next.call_trace.reconcile
python3 -B -S -m unittest -q paper.astra_next.call_trace.test_calls
~~~

The [independent reader](verify.py) extracts examples and signatures separately and matches all 65 earlier triples. The reconciliation checks 240 counts by node and invocation. To repeat the actual instrumented runs on macOS, use the prepared [reference environment](../trees/README.md) and fresh receipt paths.

~~~sh
python3.11 -B -S -m paper.astra_next.call_trace.study --cache "$ENVIRONMENT"
python3.11 -B -S -m paper.astra_next.call_trace.record --cache "$ENVIRONMENT" --execute "$ENVIRONMENT/first.gz"
python3.11 -B -S -m paper.astra_next.call_trace.record --cache "$ENVIRONMENT" --reverse --execute "$ENVIRONMENT/second.gz"
cmp "$ENVIRONMENT/first.gz" "$ENVIRONMENT/second.gz"
python3.11 -I -B -S paper/astra_next/call_trace/verify.py --path "$ENVIRONMENT/first.gz"
~~~

If the system compression library differs, compare the uncompressed JSON. Keep any disagreement separate from the archived study.
