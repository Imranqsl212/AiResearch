# Replay the migration decision on new caller inputs

The [protocol](protocol.md), [caller](one_call.py), [calibration decisions](calibration.json), [scoring code](score.py) and [input digests](design.json) were fixed at local commit `d14f55e4`. The study uses seven previously inspected packages, two earlier calibration calls per package and four additional test inputs per package. An action selects a real file. An observation is the recorded output projection of a caller or a traced exception class. The runner and the client preference are stipulated. No model received these observations.

## Offline verification

From the repository or unpacked companion use CPython 3.11 with the standard library.

~~~sh
python3.11 -B -S -m paper.astra_tse.holdout.plan
python3.11 -B -S -m paper.astra_tse.holdout.audit
python3.11 -B -S -m paper.astra_tse.checks.holdout
python3.11 -B -S -m unittest paper.astra_tse.checks.test_holdout
~~~

The plan reconstructs all 336 addresses and 28 tables of decisions using only earlier calls. The audit checks the plan, chain and observations in [calls.jsonl.gz](calls.jsonl.gz). Each line stores a launch and its response, in order. Digests cover compact JSON sorted by key in UTF-8 without a final newline. The first predecessor is the digest of the design. An independent program reconstructs the choices by enumerating all ten runner draws and grouping them by the actual reference result. Use the hash of the delivered archive as a separate integrity check. No internal timestamp independently certifies when the inputs were fixed.

* [Each recorded call](../results/holdout_calls.csv) gives the project, file, probe, setting, entry count and result. The suffix `_patch` denotes the chosen edit on that release. Never treat its entire code as the opposite release.
* [Consistency checks](../results/holdout_checks.csv) compare omitted and explicit settings and examine both overrides before and after each transfer.
* [Input-level losses](../results/holdout.csv) use source and base indices 0 for old and 1 for new. The source defines the contract. The base receives the action. The columns ending in keep or switch have a 1 on mismatch. Each policy column sums mismatches over 40 equally weighted cases per input. Each of two regimes contributes two client preferences times ten runner draws. The columns for an individual regime have denominator 20. Question and switch counts also have denominator 40. The three attainability counts sum to two client preferences. A preference with no matching file contributes to neither.
* [Aggregates](../results/holdout.json) use rational strings. Positive gain means fewer mismatches with the signal. Only the between-release group contributes to the main estimate. The normal-return subset keeps the original calibration. Test-fitted bounds use all four inputs when available. They are comparisons against hindsight and cannot be deployed from calibration alone.

## Optional fresh execution

This section executes historical third-party source. The four verification commands above work without it. Use a dedicated macOS environment with CPython 3.11.18, sandbox support, memory monitoring and the [pinned local archives](../distribution/SOURCES.md). All code runs from the verified source trees. The experiment uses a fresh process for each call and the [earlier worker](../replay/worker.py) with a fixed replacement caller. No live database is required. The PyMySQL cases use deferred connections.

~~~sh
python3.11 -B -S -m paper.astra_tse.holdout.collect --check-trees "$cache"
python3.11 -B -S -m paper.astra_tse.holdout.collect --preflight
out="$(mktemp -d)"
python3.11 -B -S -m paper.astra_tse.holdout.collect --folder "$out" --count 3 --execute "$cache"
python3.11 -B -S -m paper.astra_tse.holdout.audit --folder "$out"
~~~

Repeat the last two commands on the same directory to advance by at most three addresses per batch. Pause on pressure and keep the entire prefix on interruption. The collector refuses to resume through an unresolved start. A new run has its own time and resource measurements. Compare target sightings and projected values by address, keeping missing calls separate. The independent report for the delivered series expects complete coverage. The general audit also supports a prefix with incomplete inputs.

Each worker requests a macOS sandbox with no network access and writes only to scratch space. In addition to the worker limits, the recorded run used a host-specific outer monitor checking power, memory pressure, thermal state and load before dispatch. Those extra checks belong to the collection machine. On another system use equivalent local resource controls. Do not attempt to bypass a failed isolation check.
