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

## First local check

The [twelve synthetic pairs](state_cases.py) deliberately distinguish the three observations. In the first exercise all four positions of each pair completed. Eleven pairs passed under both files. In one pair the assertion failed under both files. This gives 44 passes and four false assertions across 48 invocations. Every repeated outcome and observation agreed within file. The physical-file verdicts were identical across all three conventions. The added caller readout differed between the files in ten pairs.

| Earliest distinction | Pairs | Direct extra observation |
|---|---:|---|
| Typed result and post-call value | 1 | The assertion accepts both nonempty lists, but the integer in the returned list differs. |
| Add sharing at return | 6 | A list or dict edit propagates to an input or output position in only one implementation. Includes paths through tuples and inside dictionaries. |
| Retain mutable objects from entry | 3 | A saved child can be replaced, mutated and removed, or returned by reference after removal. |
| None of these | 2 | Different implementations preserve the same sharing or make equivalent new allocations. The specified probe also agrees. |

For example, both of the following pass the fabricated assertion. The caller reads the input again after writing to the result.

~~~python
def first(x):
    return x

def second(x):
    return x.copy()

for implementation in (first, second):
    x = [1]
    y = implementation(x)
    assert y == [1]
    y.append(37)
    print(x)  # [1, 37] for first, [1] for second
~~~

A second example needs a reference held before the call. Start with `x = [[]]` and save its child. Both versions return a new empty list. One replaces the child by another empty list. On return, the two graphs rooted only at the result and the argument have the same structure. After appending to `x[0]`, the saved child shows that write in just one version.

The [snapshot](mutable_state.py) numbers mutable objects in order of first encounter. It retains typed leaves, dict order and edges through tuples, ignoring the identity of immutable containers and leaves. The last convention includes all mutable entry objects as extra roots at exit. The caller runs on the actual synthetic objects after pytest returns. The parent separately constructs the recorded graph, checks the initial and final projections, and applies the same caller to the reconstruction. Both readouts must also match the explicit expectations in the [driver](state_lab.py). The graph is developmental. It cannot do the job of an independent, protected collector. It does not capture global state, arbitrary object types, resources, timing or identity of every Python object.

## Why the distinction can affect the primary calculation

A-KG [specifies](../v2/LOCKS.md) tagged primitive results and post-call arguments. **Keep the extra graph distinct from the planned observation digest.** Enlarging that digest can turn a repeatable result into an unresolved verdict. No such disagreement occurred here. A separate unit test constructs a hypothetical pair of repeats where only sharing varies. Under the stricter digest, the previous file becomes unresolved while the merged file remains a pass. This would be a change in measurement rules. The demonstration confers no authority to make that change.

For completed replies, let $a_f$ count selections of file $f$ with the issue withheld minus selections with it shown. Each file has one unknown loss $L_f$ shared by all uses. Its contribution is $25a_f L_f/n$ percentage points in a panel of $n$ repositories. Invalid replies have fixed unit loss. Each unresolved file therefore adds exactly $25|a_f|/n$ points of width under the planned completion rules. For a single hypothetical repository selecting previous throughout W and merged throughout S, the range widens from [0,0] to [0,100] points. With identical file counts in both arms it stays [0,0], even if the absolute losses are unresolved. This formula assumes no missing decisions. The [tests](test_mutable.py) compare it with the existing A-KG contrast routine on all 59,049 combinations of terminal actions and binary or unknown file verdicts.

The finding is about observability in a purpose-built fixture set. There is no sampling distribution over genuine issues here. Equal typed observations cannot establish full interchangeability. A future analysis using an additional caller probe would need its own prospective specification and approvals before use. The real test budget contains no such probe.

## Reproduce offline

Run `python3.11 -ISB research_review/pytest_lab/test_mutable.py -q` from the repository root. These twelve tests use the standard library only. They cover all 256 assignments of four positions to four candidate objects separately for lists and dictionaries. They distinguish the 15 possible sharing patterns in each case. They also check unsupported graphs, altered references, direct readout disagreement and uncertainty from inconsistent synthetic repeats.

For the optional macOS exercise use the [temporary environment instructions](README.md#reproduce-from-the-repository-root) and run the following in the same subshell while the five staged dependencies exist.

~~~sh
/opt/homebrew/bin/python3.11 -ISB research_review/pytest_lab/state_lab.py --deps "$work/deps"
~~~

The acceptance plan is in local commit `302b598b`. Two clean four-position runs per fixture produced byte-identical JSON, including the final line feed, SHA-256 `0a943c68fad53e8147bad2e4a172150eea7eb48d6a5af1099dc796a1a332eb25` for the entire `--json` output. The canonical object without the line feed is pinned in the script. Rerunning the original 59 invocations after extending the worker preserved every byte of the earlier projection. Both development runs used local isolated CPython 3.11.18 and pytest 9.2.0 under the same limitations as the original lab. The graph reader accepts only these local synthetic projections. No general-purpose observer is being released.
