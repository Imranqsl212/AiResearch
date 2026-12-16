# A default change can break an explicit request

**A caller can name the right option and still get the wrong behavior after an edit.** In dycw-utilities 0.107.0, merge the two dictionaries `{"A": 1}` and `{"a": 2}` with `case_sensitive=False`. The result is `{"a": 2}`. Restore only the older default of the lookup routine `one_str`. The same explicit merge now keeps both keys. All 54 direct lookup tests still meet the migration order.

[Design](DESIGN.md) · [Frozen predictions](oracle.json) · [Observations](observations.json.gz) · [Comparison](comparison.json) · [Independent reader](../default_audit/README.md) · [Follow-up design](CALLER.md) · [Grid](caller.json) · [Sources and terms](SOURCES.md)

## What changed?

We asked an AI scout to find small Python functions with changed defaults in published releases. It selected six functions across five events without viewing the editor or its results. A second AI context used the source and tests to choose 12 predicted differences and six controls per function before any execution. No humans rated these examples. The [sources](SOURCES.md) document versions and other simultaneous changes. This purposive comparison is separate from the [ten-project model study](../transfer/README.md) and the [package frame](../release_defaults/DESIGN.md).

Each of the 108 inputs was tried with each release, omitting the option and passing each setting explicitly. **All 648 predictions matched**, including 72 pairs with different responses when the option was omitted. These include expected exceptions. Compare exception class, typed values or dictionary content. Equal integer and floating scores count as equal for the similarity task. A third context used the declared order of tasks, cases and keyword settings to predict every recorded outcome using separate Python code. It obtained 3,618 agreements in 55 batches. Reversing the call order in each batch gave the same observations. This is a deterministic software test.

## What would a single requested switch do?

Each version serves in turn as the installation. On calls with an omitted setting the migrating client wants the other release's result. With either explicit setting the installed behavior must remain available. A legacy client still expects all installed results. We know the option and target value for Global and Local. The [development tool](../mechanical/rule.py) has neither. No model selected or edited code here.

| Intervention | All direct checks /12 directions | New client's omitted calls | Explicit calls retained | Legacy returns disturbed |
|---|---:|---:|---:|---:|
| Keep installation | 0 | 72/216 | 432/432 | 0/191 |
| Switch the entire release | 12 | 216/216 | 432/432 | 127/191 |
| Global, edit the named default | 12 | 216/216 | 432/432 | 127/191 |
| Local, pass a keyword for this client | 12 | 216/216 | 432/432 | 0/191 |
| Development tool, best proposal | 0 | 25/54 | 108/108 | 15/54 |

The tool proposed 19 candidates in three directions, eight and nine for ftfy and two on newer PyYAML. Its tests for the other nine directions have no candidate. The last row counts these as unsuccessful directions and shows call fractions only where a proposal exists. Rank available proposals by complete pass, then total passes, then omitted passes, taking the first on a tie. This gives the tool the advantage of seeing all grades. It declines keyword-only signatures. Some new defaults are strings, None or a callable. The eight development tasks with altered defaults were built to put the intended change inside a narrow edit family.

Legacy returns count calls that returned a value with the option omitted in the installation. In Global and the release switch, 114/191 returned a different value and 13/191 raised an exception. Including all 25 initial exceptions gives 144/216 changed outcomes. These proportions reflect case selection and both directions of the same change. They cannot be interpreted as regression rates in a deployed system. For Local we use the unchanged reference on the unchanged client's input. This follows by construction. We verified the separate migrating path against the corresponding explicit call, covering 864 observations in total because two variants per release also ran the unedited function. There is no estimate of the difficulty of identifying the client, obtaining the setting or distributing it.

## Following the internal call

In [0.106.4](https://github.com/dycw/python-utilities/blob/568cbac831e118b5cd036c298682a1f03c558a50/src/utilities/iterables.py#L949-L972), a helper explicitly requested insensitive lookup. In [0.107.0](https://github.com/dycw/python-utilities/blob/39ad83485ceb575f080ceb681c5b3e63dee55823/src/utilities/iterables.py#L949-L972) it omitted the flag and relied on the new default. Reversing the lookup default alone changes 18/54 calls to the unedited merge, including 9/18 explicit False calls. Reversing both public defaults gives the right answers on 36/36 omitted calls, but only 63/72 explicit calls. In the forward direction both defaults can change with 72/72 explicit checks retained.

After viewing this outcome we [varied three sites](CALLER.md) in both source trees. Choose each of two public defaults freely, then omit the internal argument or pass either Boolean. For each of 24 programs, check the 108 earlier calls for the desired defaults, 432 calls on pairs of one-entry dictionaries, and two calls drawn from the [upstream test](https://github.com/dycw/python-utilities/blob/39ad83485ceb575f080ceb681c5b3e63dee55823/src/tests/test_iterables.py#L1012-L1024). All 13,008 outputs repeated under reversal. Of eight source files common to the earlier run and this grid, the 864 shared outcomes matched.

**Exactly 12 of 24 programs passed.** All 12 use an effective False inside the helper. Each failure loses the project's explicit False example. The six failing variants with a strict public merge default lose 9/108 direct and 10/432 pair checks each. The six with an insensitive merge default lose 18/108 and 20/432 respectively. A wrong inner setting reaches both the omitted and the explicit False calls in this last group.

| Desired defaults, lookup then merge | Sites to change from 0.106.4 | Sites to change from 0.107.0 |
|---|---:|---:|
| True, True | 0 | 3 |
| True, False | 1 | 2 |
| False, True | 1 | 1 |
| False, False | 2 | 0 |

Within this three-site family, the public lookup and merge orders force edits wherever their defaults differ. For the lookup, a lower-case query against a single upper-case key witnesses the need. For the merge, the explicit False example forces an insensitive inner call. With that part fixed the same inputs on an omitted merge require the intended public default. In 0.107.0 changing lookup to True also forces the third site to pass False. The table counts the edits that suffice on these tests. Other implementations can have other costs.

This is an intentionally narrow warning. When an edit changes an optional parameter, find callers that omit it, including those inside branches that have already been given a value for their own option. Run an example where the branches disagree.

## Replay without executing packages

From the project root or either review copy with Python 3.11+. This checks the saved receipts and independent reconstruction. The last test suite also changes values, order and row counts to verify the reader rejects corrupt input.

~~~sh
python3 -I -B -S paper/astra_next/release_calls/selfcheck.py
python3 -B -S -m paper.astra_next.release_calls.score
python3 -B -S -m paper.astra_next.release_calls.caller
python3 -I -B -S paper/astra_next/default_audit/verify.py
python3 -B -S -m unittest -q paper.astra_next.release_calls.test_release
~~~

The [input schema](schema.json) is JSON Schema 2020-12. A separate check using jsonschema 4.23.0 validated the schema and the prediction file. The offline adapter checks the prediction digest and bindings with the standard library.

## Obtain and check the ten releases

Optional, requires network. With Python 3.12, pip and a new empty directory, download the [three wheels](requirements.txt) without installation and the [source archives](SOURCES.md). The wheels supply typish for jsons, typing-extensions for utilities and setuptools for the data reader in ftfy. Consult each distribution's own terms before sharing it.

~~~sh
cache=$(mktemp -d)
python3.12 -m pip download --only-binary=:all: --require-hashes --no-deps --dest "$cache" -r paper/astra_next/release_calls/requirements.txt
python3.12 -B -S -m paper.astra_next.release_calls.material "$cache" --download
python3.12 -I -B -S paper/astra_next/default_audit/verify.py --archives "$cache"
~~~

The last command works offline once downloaded. It verifies all ten archive comments, file hashes and all 55 intervention module hashes separately. The [main driver](material.py) checks the wheels too.

## Run the examples from source

Optional execution on macOS, recorded with CPython 3.12.2. Obtain the sources above first. Use these pinned dependencies only. No input is taken from user files or services. The run checks the exact recorded runtime string. A different Python patch level can instead write a new file with `--save` and compare its `receipts` field separately. This driver was designed for these specific sources.

~~~sh
python3.12 -B -S -m paper.astra_next.release_calls.run --execute-in "$cache"
python3.12 -B -S -m paper.astra_next.release_calls.run --execute-in "$cache" --reverse
python3.12 -B -S -m paper.astra_next.release_calls.caller --execute-in "$cache"
python3.12 -B -S -m paper.astra_next.release_calls.caller --execute-in "$cache" --reverse
~~~

Each source variant runs in a new process with a temporary tree, resource limits and network access denied before import. The parent sends callables, arguments and keyword values. It withholds expected outcomes. The first integration attempts stopped while initializing dependencies, before producing complete receipts. The final driver prepares three standard time zones, the Python build tag and macOS version for package initialization. We included the resource reader's own text fixture and the original ftfy character table. These adjustments leave target behavior and tests unchanged. No failing recorded answer was replaced.

The original 55 batches are in [observations.json.gz](observations.json.gz). The 24 extra variants are in [grid.json.gz](grid.json.gz). Do not pool them. Files overlap and both runs reuse all study inputs for the two string functions. Neither set contributes model trials.
