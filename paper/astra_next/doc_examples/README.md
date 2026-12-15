# What happens to examples when only a default changes?

**Eight of sixteen edit directions leave a documented example or an explicit statement of the default inconsistent with the edited function.** This holds for both controls. Five affected directions start with the published upstream function. Three start with the study's counterfactual function. Each control keeps the installed docstring untouched.

The first control switches one Boolean default or changes the base between 10 and 16. The second also makes the old value explicit in the omitted recursive argument of U03. This check covers the eight option tasks in the [Python transfer corpus](../upstream/README.md). U01 and U02 compare releases and have no designated option. The analysis uses public source and its paired study references. No model output enters the analysis.

## Results

Each fraction counts failing return-value examples over documented calls in that starting function. A dash means no such example. The last column records an explicit statement about the designated default that would become wrong **in both directions**.

| Project and pinned function | From upstream, literal change | From upstream, preserve recursion | From counterfactual, either edit | Stale statement |
|---|---:|---:|---:|---|
| U03 inflection [camelize](https://github.com/jpvanhal/inflection/blob/b00d4d348b32ef5823221b20ee4cbd1d2d924462/inflection/__init__.py#L144-L168) | 3/3 | 2/3 | 0/3 | First-letter capitalization |
| U04 more-itertools [is_sorted](https://github.com/more-itertools/more-itertools/blob/4998a257373f36e91edef7324572ed8df10f39d1/more_itertools/more.py#L3804-L3832) | 1/4 | 1/4 | 0/4 | — |
| U05 Python-Markdown [parseBoolValue](https://github.com/Python-Markdown/markdown/blob/da03cd646d00a77786ae1e0bc79b01a5539852bc/markdown/util.py#L138-L154) | — | — | — | — |
| U06 Jinja [do_int](https://github.com/pallets/jinja/blob/dd4a8b5466d8790540c181590b14db4d4d889d57/src/jinja2/filters.py#L972-L991) | — | — | — | Integer base |
| U07 TextBlob [strip_punc](https://github.com/sloria/TextBlob/blob/146eed9dd59f948392770bd573ef705e5141114c/src/textblob/utils.py#L7-L17) | — | — | — | — |
| U08 colour [rgb2hex](https://github.com/vaab/colour/blob/11f138eb7841d2045160b378a2eec0c2321144c0/colour.py#L495-L530) | 2/4 | 2/4 | 0/4 | — |
| U09 python-slugify [smart_truncate](https://github.com/un33k/python-slugify/blob/f85f9488520148d5f6899b5639199882b605e30a/slugify/slugify.py#L27-L72) | — | — | — | — |
| U10 boltons [redundant](https://github.com/mahmoud/boltons/blob/992a58c1036fcf4d52cbf3313b6217b7c07b11d9/boltons/iterutils.py#L826-L886) | 2/5 | 2/5 | 0/5 | Duplicate grouping |
| **Total** | **8/16** | **7/16** | **0/16** | **6 claims across 3 projects** |

The literal change produces **five different values and three statically identified recursive failures**. Preserving recursion produces **seven different values**. All 32 calls agree with the documented output before the edit. In the published functions, 5 of 16 calls supply the option explicitly. In the counterfactual functions, 12 of 16 do. The study authors had already made several examples explicit when creating the counterfactuals. This asymmetry explains why the reverse edit preserves all displayed values while still contradicting three default statements.

The example and prose checks overlap. U03 and U10 each have stale examples and a stale statement in the forward direction. U06 has only a statement. U05, U07 and U09 contain neither return-value examples nor unconditional statements of the relevant default. Their six directions remain unclassified. The two remaining directions, reverse U04 and reverse U08, have passing examples and no identified stale statement. The analysis covers the selected docstrings only. It supplies no repository-wide guarantee, model performance estimate or population rate.

## How a maintainer can use the result

For U04, the documented call `is_sorted([1, 2, 2])` displays `True`. After switching to strict ordering, it returns `False`. If the example teaches the new default, update the expected value. If it teaches how to accept ties, supply `strict=False`. A separate call with the argument omitted can still check the new default. For U06 the base is stated in prose, so a doctest run alone will miss the inconsistency.

For U03, changing the public default to false also changes a call inside the function. Its false branch calls `camelize(string)` again on the same nonempty string. The three published examples all enter that branch after the switch, including one that explicitly requests false. The recursive call never selects the uppercase branch. Spelling the inner argument as true restores termination and preserves the explicit example. Two examples that omit the public argument now display obsolete values. In the reverse direction the already explicit inner true has the same effect as omitting an argument whose default is true.

## Evidence and limits

* [Extraction](extract.py) reads each installed docstring with the Python AST and doctest parser. It retains the two setup lines importing the colour function and excludes them from call counts. A closed set of literal shapes and two fixed key adapters handle `int` and `str.lower`. A third adapter restores the RGB tuple from JSON. Docstring code is never executed.
* One call per direction uses `underscore("IOError")`. The [pinned companion](https://github.com/jpvanhal/inflection/blob/b00d4d348b32ef5823221b20ee4cbd1d2d924462/inflection/__init__.py#L397-L416) splits the acronym as `IO_Error`. The remaining replacements leave that string unchanged before lowercasing to `io_error`. We supplied this manually resolved argument to the isolated target. The helper itself was outside the excerpt. Excluding this example gives **7/15** and **6/15** failures from upstream, and **0/15** in reverse.
* [Execution](audit.py) uses only the two pinned reference files for each function with examples. The [existing isolated evaluator](../sandbox.py) ran 46 distinct file and input pairs in fresh macOS CPython 3.11 processes. The 64 comparisons reuse 18 evaluations. A second isolated run reproduced every result. The checker compares the AST after the local edit to the opposite reference, ignoring the docstring and expanding the one recursive default for comparison. Every edit except the literal forward U03 agrees. That one cycle follows from the branch and argument structure. We did not run the looping variant.
* The prose inventory is a manual classification checked against exact phrases. It distinguishes unconditional default claims from descriptions of an option's behavior when supplied. The [report](report.json) retains the examples, line numbers in the supplied excerpts, arguments, displayed values, opposite outputs, individual decisions and source links. The [bindings](bindings.json) cover the source, [new receipts](executions.json.gz), report and [license notices](../upstream/notices/).

## Reproduce

Run from the repository root. The default check uses only the standard library and supplied files. It regenerates the report, verifies the exact execution keys and rejects extra or missing results. The tests independently count prompt lines and cross-check the seven changed return values.

~~~sh
python3 -B -S -m paper.astra_next.doc_examples
python3 -B -S -m unittest -q paper.astra_next.doc_examples.test_examples
~~~

For the optional source check, use the cache from [upstream acquisition](../upstream/README.md#reconstruct-and-check-the-original-source-layout). The last command also reruns all 46 reference evaluations in a new temporary cache on macOS CPython 3.11. It leaves the supplied receipts unchanged.

~~~sh
python3 -B -S -m paper.astra_next.doc_examples --cache "$cache"
python3.11 -B -S -m paper.astra_next.doc_examples --execute-isolated
~~~
