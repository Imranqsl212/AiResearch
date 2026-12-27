# What can a caller still distinguish after equal results?

**SYNTHETIC DATA ONLY · developmental experiment proposed on 27 December 2026 UTC.** This is an AI-assisted engineering check outside the A-KG draft. It authorizes no real cases, collection, inference, execution or filing. It changes neither the existing procedure nor the 59 earlier synthetic checks.

## Question before running the fixtures

The [first observer](evidence.py) retains a typed value and the post-call argument. This can detect an append. It cannot always distinguish returning a list from returning a copy. A caller that changes the result can see a difference through an earlier reference, even when both implementations returned equal values and left the argument looking the same. The [proposed procedure](../v2/ORACLES.md) requires the observation convention to be fixed before B.

Use only invented functions, with equalities, truth tests and a deliberate double failure. Keep the same selection, physical-file order, decision rules and isolated local fixture driver as in the [first exercise](README.md). No third-party project. Observe the return and the reachable content of the same input at function exit. Compare three views.

1. Typed values of the result and argument after return, as before.
2. Those values plus the pattern of references to built-in lists and dictionaries at return. Immutable tuples may contain such references. Do not count shared immutable leaves.
3. Also preserve which mutable objects were present on entry and their final values, even when the function removed them from the input. No process address may be an output.

Require different answers to **direct, fixed caller operations** for the designed counterexamples. Examples include a write to the result that propagates into an input, a write visible at a second output position and an input whose removed child changed. Include controls where allocations, code or a scalar value differ. Check the actual caller on the original objects only **after** pytest finishes. Do not use that readout to decide the test verdict. Compare the recorded relationship with a separate interpreter of the synthetic snapshots. Check that the base terminal and repeated verdicts stay identical under both observation conventions for the invented examples. Report disagreements, including cases where the method is too coarse.

Restrict the exercise to small acyclic graphs of built-in supported values, rejecting cyclic, large and unsupported inputs. Preserve dict iteration order, types and float signs. Holding references can affect lifetimes, observers can perturb execution and no finite set of probes proves general interchangeability. No claim about frequency in GitHub, latent model behavior, severity, safety, the correct contract or results of the registered XQ6EU panel follows. Do not automatically add this convention to a registration.
