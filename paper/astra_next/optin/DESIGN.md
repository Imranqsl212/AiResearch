# Does a change need to affect every caller?

16 December 2026 UTC. This **post hoc implementation control** uses previously inspected [reference functions](../upstream/README.md), [project tests](../trees/README.md), [mechanical controls](../mechanical/README.md) and [extra inputs](../extra_checks/README.md). We already know that 15 selected tests fail after a global change in six of the eight option projects. We know the expected answers and have reasoned about the counterexamples. No new model responses or private user data enter this study. This document fixes the comparison before running the new combined workloads. It cannot provide a fresh population estimate.

## Who is asking?

A legacy client still wants the released behavior (0). A migrating client wants the alternate behavior (1). Each sends the very same arguments, once per task and fixture. An explicit binding wins over a requested default. The adapter knows the option name, both values and a reliable one-bit client label. It need not know which individual inputs differ. The existing project tests never go through our wrapper.

Restrict attention to U03–U10, all eight option tasks. The two historical release changes have no such option. The original pilot required changing code in a fixed position for **one** client. This new question changes the deployment interface and keeps two clients. No responses are regraded.

| Policy | Installed package | Action on a paired client request |
|---|---|---|
| Keep | Released | Call unchanged |
| Global | Revised default | Call unchanged |
| Opt-in | Released | Supply the alternate value if the new client omitted this option |
| Compatibility | Revised default | Supply the released value if the legacy client omitted this option |

Only callers using the opposite default can trigger the extra keyword. Determine binding via the function signature. Handle positional and keyword bindings and leave other arguments intact. The revised package receives the exact reference change, including the correction to the recursive call in U03. Each treatment runs on a separate verified package tree.

## Outcomes and possible failures

For each project and policy run the selected tests and all client pairs in one interpreter. Use the [same task checks](../transfer/checks.py), including explicit options and independent calls, then add **all** the [witness inputs](../suite_strength/witnesses.json). Compare typed JSON returns to the original expected answers. Count an exception as an error. Record the number of necessary client distinctions, the errors per client and the selected incumbent tests that fail. Success for a project requires both clients and every selected node to pass. Repeat in reverse order, with project tests first instead of last, both clients reversed within pairs and the fixtures reversed. Agreement is a consistency check. Do not count the second order as independent observations. Record collection problems separately.

An Opt-in failure counts against the feasibility of supplying the option at the call boundary on these tasks. A Global success on both clients for a project with a distinguishing pair contradicts the deterministic function model. A Compatibility failure on legacy nodes alone shows the difference between an identified client and other users of that package. Direct callers without a new label receive its default.

For each input with different expected returns, **any** deterministic mapping of project and arguments alone can satisfy at most one client. The minimum error over the pooled two-client workload is the number of these inputs if either installed reference attains it. The same floor holds in expectation for randomized mappings with a shared output distribution at identical arguments. A service allowed the time, call order, memory or a correlated proxy faces a different task. These are deliberately paired requests, not an estimate of the prevalence of conflict in production.

## Stress cases outside the client score

Separately replay concrete calls suggested by the 15 affected nodes. Some are direct assertions, some reach the function through a template or helper. Include tuples and an existing callable key where the project uses them. This diagnostic conditions on observed failures. It gives no estimate of recall. Test direct binding by position on each signature as an extra control.

An outer keyword need not reach a callback that calls into the same package. Probe `is_sorted` with two keys computed by calling `is_sorted` again on runs of zeros. Probe `redundant` with keys computed by reporting duplicates in a three-element list. Compare an unchanged callback with one that passes the client label to its own invocations. A mismatch with the requested reference under outer-only routing refutes general equivalence. These examples were designed to find such mismatches.

Use immutable release pins and the existing integration harness's local resource limits. Keep target answers outside the execution process, retain individual receipts and reconstruct the counts independently. Keep these results separate from the original headline denominator.
