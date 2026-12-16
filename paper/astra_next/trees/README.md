# Does the edited function still work in the project?

Each of twelve immutable revisions contributes one set of selected tests. We installed **both** reference functions into the original module of **each** revision in a new directory, ran the tests and repeated the complete run. Per-test outcomes and target-call indicators agreed across runs. The project tree used for imports contains all regular Python source files and the license. No source distribution is installed. No test in this check is derived from model output.

| Project and revision | Selected tests or fixed examples | Calls the function | Both pass and call | Accepts one version only |
| --- | ---: | ---: | ---: | ---: |
| Pydantic 2.5.3 | 35 | 17 | 17 | 0 |
| Pydantic 2.6.4 | 36 | 18 | 17 | 1 |
| Click 7.1.2 | 16 | 1 | 1 | 0 |
| Click 8.0.4 | 31 | 16 | 6 | 10 |
| inflection | 455 | 6 | 1 | 5 |
| more-itertools | 1 | 1 | 1 | 0 |
| Python-Markdown | 2 | 2 | 1 | 1 |
| Jinja | 9 | 9 | 5 | 4 |
| TextBlob | 3 | 3 | 2 | 1 |
| colour | 5 | 4 | 2 | 2 |
| python-slugify | 82 | 15 | 15 | 0 |
| boltons | 5 | 5 | 3 | 2 |
| **Revision and node pairs** | **680** | **97** | **71** | **26** |

Each row counts distinct pytest nodes or individual doctest examples within one revision. A node can call a function many times. The 583 nodes without a measured call are collateral checks. The remaining 97 include 71 that pass under either implementation and 26 that detect the difference. In particular the maintained Click command help test invokes both implementations successfully on 7.1.2. Formatting tests alone did not reach this helper in our development run. We included the command help test on both revisions after checking coverage. All test choices preceded any model interventions on these edits.

For each possible client requirement, a submission must pass every selected node passed by the corresponding reference, including the passing collateral nodes. We do not require it to reproduce failures. A missing node, extra node, collection problem or process failure cannot pass. A change that reverts a documented default can intentionally disagree with existing tests. Conversely, even perfect performance on selected older tests could leave the new behavior unspecified. This is why we separately check concrete inputs, including [independently labeled cases](../independent/README.md). No repository-wide or test-completeness claim follows.

## Replay and acquisition

From the repository root, run the portable receipt audit without running any submitted code.

~~~sh
python3 -B -S -m paper.astra_next.trees.check
~~~

For a fresh execution on macOS arm64 with CPython 3.11.18, the commands below download upstream archives and hash-pinned wheels into a new local directory. No model is involved. Use a local drive and trust only reviewed, pinned source revisions. The larger archives and third-party dependencies stay outside the release.

~~~sh
ENVIRONMENT="$(mktemp -d)"
python3.11 -m venv "$ENVIRONMENT/verify-env"
t=paper/astra_next/trees
"$ENVIRONMENT/verify-env/bin/python" -m pip install --only-binary=:all: --require-hashes -r "$t/requirements-macos-arm64.txt"
"$ENVIRONMENT/verify-env/bin/python" -m pip install --only-binary=:all: --require-hashes --no-deps -r "$t/pydantic-2.5.3.txt" --target "$ENVIRONMENT/core-2.14.6"
"$ENVIRONMENT/verify-env/bin/python" -m pip install --only-binary=:all: --require-hashes --no-deps -r "$t/pydantic-2.6.4.txt" --target "$ENVIRONMENT/core-2.16.3"
python3 -I -B "$t/acquire.py" "$ENVIRONMENT/archives" --download
python3 -B -S -m paper.astra_next.trees.suite "$ENVIRONMENT" --check
~~~

Keep `ENVIRONMENT` for evaluation. It points to the directory containing the interpreter and archives. The [model collector](../lab_edit/README.md) uses a separate directory stored in `work`.

The [tree manifest](tree_index.json) authenticates regular files by a sorted digest of content hashes and relative paths. The acquisition code does not extract symlinks, execute build systems or run setup files. The driver checks exact parent module and function bytes. It splices only a public function with the original call shape. The [suite selectors](suite.py) include direct functions, caller tests and neighboring tests. For colour and boltons the examples are from the original function docstrings, even if a submission removes or changes them. Pydantic utility tests run without the project conftest. Plugin discovery, cache writing and assertion rewriting are disabled. The Python profiler records whether a node enters the named function in the expected file.

Each execution starts in an isolated interpreter, no inherited environment or user packages, no network or subprocess access, a read-only copy of the code, trusted Python and system libraries and a disposable writable scratch directory. Kernel resource limits include eight CPU seconds, a 128 KiB file limit and no core dumps. The parent monitors a 15-second clock and 384 MiB resident set size. It requires successful installation of the macOS sandbox. The runner supplies a constant host name for an unrelated module-level ID generator in boltons and loads the standard SQLite library before isolation for the TextBlob dependency chain. Test plugins and hooks can observe the process. This setup measures ordinary candidate behavior and does not certify resistance to adversarial submissions. Keep the portable, data-only audit as the default.
