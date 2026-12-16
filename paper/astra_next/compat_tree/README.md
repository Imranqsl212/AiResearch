# Which historical tests distinguish a migration?

For each project, we ran both published function bodies inside **each** of two published revisions. Every one of the 16 combinations ran in a fresh source directory and interpreter. A complete rerun reproduced every integrated module digest, test result and target call flag in [references.json](references.json).

| Installation | Selected nodes | Call the target | Pass and call under both bodies | Distinguish the bodies |
|---|---:|---:|---:|---:|
| M01 Django 3.1 | 7 | 7 | 7 | 0 |
| M01 Django 3.2 | 7 | 7 | 6 | 1 |
| M02 packaging 23.0 | 1 | 1 | 1 | 0 |
| M02 packaging 23.1 | 3 | 3 | 1 | 2 |
| M03 Rich 4.0.0 | 3 | 1 | 0 | 1 |
| M03 Rich 5.0.0 | 3 | 1 | 0 | 1 |
| M04 tabulate 0.8.8 | 10 | 10 | 7 | 3 |
| M04 tabulate 0.8.9 | 8 | 8 | 7 | 1 |
| **Total** | **42** | **38** | **29** | **9** |

Each row counts pytest nodes and individual doctest examples in one revision. A node may contain several inputs or call the function repeatedly. The 42 revision and node pairs generated 84 outcomes per run. Every unmodified installation passed its entire selection. Six of eight selections rejected the other published function on at least one input. The earlier Django and packaging selections accepted both bodies. The selections are purposive, overlap across revisions and offer no estimate of repository-wide pass rates.

## What the tests exercise

* Django runs the utility test plus six template filter tests that include lazy input, Unicode, non-string values and rendering. The installed `@keep_lazy_text` decorator stays in place. The new utility test adds boundary punctuation cases.
* packaging runs the generic platform test in both releases. Version 23.1 also checks spaces via `platform_tags` and the generic platform helper. The source directory precedes the wheel directory before importing pytest. The worker verifies the imported module path.
* Rich runs the escape check plus two neighboring parser and renderer checks. The latter four revision and node pairs never entered `escape`. The single calling test in each release rejects the other body. The published 5.0.0 backslash escape is preserved exactly and can produce a warning on CPython 3.11.
* tabulate runs seven or five examples from the **installed** docstring, even when the replacement has a different docstring. Both installations run the two ANSI decimal regressions. Version 0.8.8 checks decimal alignment with comma grouping. Version 0.8.9 skips that test upstream and adds a regression for numeric text with a comma, which we run instead.

The profiler matches both the function name and the absolute module path during each node. Every differential failure included a measured call. The [selection and insertion code](source.py) admits one undecorated function with the expected argument names and default count. It verifies the inserted syntax tree and both surrounding byte ranges. A second check replaces the unique original byte string directly and compares the module hashes.

`suite.label(uid, start, result)` returns two booleans in old, new order. Each target requires every selected test passed by that target on this installation. A candidate may also pass tests that the target fails. Missing or extra nodes, malformed traces, skips and process errors fail both labels. The Rich targets from the opposite release have only the two noncalling controls in their required passing sets. A positive compatibility label alone therefore offers no evidence of the intended escaping behavior in those directions. Separate behavior checks are essential.

## Reproduce

Run from the repository root. The default audit reads the receipts, verifies bindings and recomputes counts without executing submitted or upstream code.

~~~sh
python3 -B -S -m paper.astra_next.compat_tree.suite
python3 -B -S -m unittest paper.astra_next.compat_tree.test_suite
~~~

To recheck archives and insertions, fetch the eight pinned archives into a new private directory. The second command can also use a populated offline cache.

~~~sh
work=$(mktemp -d)
python3.11 -B -S -m paper.astra_next.migrations.sources --cache "$work" --download
python3.11 -B -S -m paper.astra_next.compat_tree.suite --cache "$work"
~~~

For the full rerun we used macOS arm64, CPython 3.11.18 and pip with support for `--python`. Use an empty private environment and preserve the wheel directory. The runner compares installed Python sources to the pinned pure-Python wheels before starting the first worker. No upstream package setup file runs.

~~~sh
req=paper/astra_next/compat_tree/requirements.txt
python3.11 -I -B -m venv --without-pip "$work/runner/env"
python3.11 -I -B -m pip --isolated --disable-pip-version-check --no-cache-dir download \
  --only-binary=:all: --no-deps --require-hashes -r "$req" --dest "$work/runner/wheels"
python3.11 -I -B -m pip --isolated --disable-pip-version-check --no-cache-dir \
  --python "$work/runner/env/bin/python" install --only-binary=:all: --no-index \
  --no-deps --require-hashes --no-compile --find-links "$work/runner/wheels" -r "$req"
python3.11 -B -S -m paper.astra_next.compat_tree.suite --cache "$work" --execute-isolated
~~~

The execution command compares all 16 reference runs to the released matrix. It processes one function at a time. The [worker](child.py) enters the [existing macOS sandbox](../trees/child.py) before importing a project. The sandbox denies network and subprocess access. It allows reads of the disposable source tree, the private environment and interpreter, and selected system libraries. File writes are confined to scratch space and the null device. Each worker has eight CPU seconds, a 128 KiB file limit and no core dumps. The [parent](runner.py) polls resident memory against 384 MiB and wall time against 15 seconds. The runner stops if isolation or RSS monitoring is unavailable. Use this setup for reviewed source only. It does not establish resistance to adversarial code.

The worker disables pytest plugin discovery, conftest files, cache writes and assertion rewriting. Django uses minimal settings without translation. The sandbox denies host identification, so packaging gets a fixed `_PYTHON_HOST_PLATFORM=macosx-14.0-arm64` and Rich sees Darwin in its Windows check. The space tests still set their own values using their published fixtures.

## Provenance

The [revision manifest](../migrations/spec.json) gives repository, commit, module and license hashes. [Snapshots](../migrations/snapshots.json) bind all regular archive paths and bytes, function spans and decorator names. [Bindings](bindings.json) pin the evaluator, dependencies, receipts and the files staged before replacement. The latter contain the package Python files, selected tests and their helpers. The raw archives, third-party wheels and disposable environments stay outside the release. See the notices for [Django](../migrations/notices/M01.txt), [packaging](../migrations/notices/M02.txt), [Rich](../migrations/notices/M03.txt) and [tabulate](../migrations/notices/M04.txt).
