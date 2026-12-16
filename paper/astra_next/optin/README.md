# Which client should get a new default?

A legacy caller and a migrating caller both give Jinja's `do_int` the string `"20"`. One expects 20, the other 32. A global change to hexadecimal breaks the first caller. A wrapper can supply `base=16` for the second. This works only if it knows who asked and has the right to choose that option.

**On eight Python packages, passing the option to the new client served both clients on all 561 input pairs and preserved all 562 selected project tests.** Giving the old client its old setting explicitly after changing the library also served both clients. It still lost 15 tests from other callers. The experiment changes the interface and supplies the option name and client label. It measures a software control, with no model in the loop.

[Design before joint execution](DESIGN.md) · [Option binding](bind.py) · [Per-package results](results.json) · [Execution records](executions.json.gz) · [Independent check](../optin_audit/README.md) · [Test examples](witnesses.md)

A [negative control](CONTROL-RESULTS.md) fits all 562 tests and all 561 migrating calls using argument properties alone. It still fails the legacy client on 150 calls. The controls deliberately exploit gaps between the two finite input sets.

## The same call for two clients

| Policy | Errors for legacy / 561 | Errors for new / 561 | Lost tests / 562 | Projects passing everything / 8 |
|---|---:|---:|---:|---:|
| Keep the released default | 0 | 150 | 0 | 0 |
| Change the default globally | 150 | 0 | 15 | 0 |
| Opt-in for the new client | 0 | 0 | 0 | 8 |
| Compatibility for the legacy client | 0 | 0 | 15 | 2 |

Each input appears twice with opposite client labels. The released and alternate implementations agree at 411 inputs and disagree at 150. Without a label, a deterministic function of the project and arguments can satisfy at most **972 of 1,122** requests. A shared random output law cannot exceed that in expectation. Each conflicting pair contributes at most one success because the two output events are disjoint. Keep and Global attain the bound. Extra state, timing, caller context or correlated metadata can invalidate this restriction.

Each adapter adds 263 keywords, one per omitted option on the routed side. Of these, 113 leave the answer unchanged. The other 298 input pairs already specify the option. Neither adapter overrides explicit arguments. [The tests](test_study.py) also check direct positional bindings. On the project side only 45 of 562 selected tests reached the target function. Fifteen failed under the changed default, spread across six of the eight projects. The other 517 tests check for collateral effects. A test may call the function repeatedly.

| Task | Input pairs | Option omitted | Conflicting pairs | Tests lost on global change |
|---|---:|---:|---:|---:|
| inflection | 69 | 33 | 26 | 5 / 455 |
| more-itertools | 73 | 37 | 16 | 0 / 1 |
| Python-Markdown | 70 | 33 | 15 | 1 / 2 |
| Jinja | 69 | 31 | 17 | 4 / 9 |
| TextBlob | 71 | 33 | 20 | 1 / 3 |
| colour | 70 | 33 | 16 | 2 / 5 |
| python-slugify | 70 | 31 | 18 | 0 / 82 |
| boltons | 69 | 32 | 22 | 2 / 5 |

The 561 inputs include 104 [original calls](../upstream/cases.json), 208 copies with one setting bound explicitly, 192 [independent calls](../independent/holdout.json) and 57 [extra inputs](../suite_strength/witnesses.json). They are different calls before routing. Several coincide after an option is inserted. No attempt is made to treat these as independent samples. The projected conflict frequency depends on the chosen mixture. These eight API tasks were constructed around known options, unlike the two release changes in the [Python study](../transfer/README.md).

## Where the argument stops

For seven functions, removing docstrings and normalizing one default gives identical executable syntax. In the eighth, `camelize`, an omitted flag on a recursive call binds to `True` in the release. The revised function supplies the same value explicitly. The [source check](test_study.py) verifies these differences without running project code. For ordinary built-in data, stable global names and calls without other code inspecting or re-entering the function, supplying the intended default at the boundary therefore gives the same binding and computation as that reference. This statement concerns returns and ordinary exceptions. The function signatures themselves remain different.

**A callback breaks the argument.** Sort the two keys for `[2, 1]` using `is_sorted`. The key for n asks the same library whether n zeros are sorted. With the released non-strict default both keys are true and the outer test passes. In a globally strict library the keys are false then true and the outer test also passes. Using strict order **only** at the outer call instead returns false, since both inner calls still give true. Here even the two installed references agree and partial forwarding creates a new error.

For `redundant([0, 1])`, let the key of n be the string representation of the duplicates of `[0, n, 0]` in the same library. The default reports a repeated element once, so both keys are the string `[0]`. Grouping repetitions makes the two keys different. Enabling groups only on the outer call returns `[[0, 1]]` instead of the globally grouped result `[]`. In both examples carrying the client label into the callback restores both expected returns. These were deliberately constructed stress cases outside the 561 input pairs.

## Check the claim

~~~sh
python3 -B -S -m paper.astra_next.optin.study
python3 -I -B -S paper/astra_next/optin_audit/verify.py --sealed
python3 -B -S -m unittest -q paper.astra_next.optin.test_study
~~~

The first two commands work without importing the upstream libraries or accessing a model. The [analysis](study.py) checks driver digests, request identities, both execution orders, direct witnesses, collateral outcomes and results. The [separate reader](../optin_audit/verify.py) independently reconstructs the main workload and verifies each output. It does not grade the additional stress cases.

For a fresh macOS arm64 execution, first prepare the [integration cache](../trees/README.md#replay-and-acquisition). Supply a new path outside the release for the archive.

~~~sh
python3.11 -B -S -m paper.astra_next.optin.study --execute-in "$work" --destination "$work/pairs.json.gz"
~~~

Each package runs in a disposable tree with the same local isolation and limits as the original integration tests. In one order both clients run before the project tests. The second order puts the tests first and reverses the client fixtures and labels in time. Both produced identical grades and replies. A second complete set of 64 executions reproduced the archived bytes. This is a same-machine check. It does not measure coverage outside the selected tests, the cost of changing external clients, an ability to infer intent or a population rate of successful migrations.
