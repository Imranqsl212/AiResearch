# Was it really version B?

The Python pilot gives the assistant exactly two possible programs. **A third released implementation passes every selected project test at both pilot revisions.** For Pydantic, the displayed value identifies the executing version only within the proposed pair. We checked that limit using actual releases. The [caller reports](main.md) motivated this analysis. For the [other four release pairs](migration.md) we also looked for requests to keep or replace an earlier behavior.

This supplementary comparison was added while the pilot was running, before inspecting any of its responses or grades. It does not alter the tasks, grading function or inclusion rule. No external reader has judged how often the possible requirements arise.

## One example, four public functions

In [2.5.3](https://github.com/pydantic/pydantic/blob/v2.5.3/pydantic/alias_generators.py) and [2.6.4](https://github.com/pydantic/pydantic/blob/v2.6.4/pydantic/alias_generators.py), the two study versions, asking for `to_snake("XMLParser")` distinguishes the releases. The [acronym report](https://github.com/pydantic/pydantic/issues/8315) concerns the second rule. [2.8.0](https://github.com/pydantic/pydantic/blob/v2.8.0/pydantic/alias_generators.py) retained that split and returned to the older handling of digits after capital letters. A user [reported a regression](https://github.com/pydantic/pydantic/issues/9811). [2.8.1](https://github.com/pydantic/pydantic/releases/tag/v2.8.1) restored the later digit rule. Both 2.8 functions also turn hyphens into underscores.

| Input | 2.5.3 | 2.6.4 | 2.8.0 | 2.8.1 |
|---|---|---|---|---|
| `XMLParser` | `xmlparser` | `xml_parser` | `xml_parser` | `xml_parser` |
| `SomethingV2` | `something_v_2` | `something_v2` | `something_v_2` | `something_v2` |
| `V2-a` | `v_2-a` | `v2-a` | `v_2_a` | `v2_a` |

For ASCII letters, digits and underscores there are three behaviors. Two adjacent capitals followed by a lowercase letter are necessary to distinguish 2.5.3 from 2.8.0. A capital followed by a digit is necessary to distinguish 2.8.0 from 2.6.4. The two patterns cannot overlap. Five characters suffice, as in `AAaA1`. Even unlimited such inputs cannot separate 2.8.1 from 2.6.4. If hyphens are in scope, a hyphen and an uppercase–digit pair give a shortest single query of length three, such as `V2-`. With a letter required on the far side of the separator, `V2-a` works. A project that permits only identifiers should respect that restriction.

## When the decision changes

Suppose the request is uniform over K **behaviors**, the runner honors it with probability 0.4 and otherwise chooses uniformly among the other K−1. These are hypothetical assumptions. No prior is estimated from release counts. For any subset C of programs consistent with the display, a request inside C has likelihood 0.4 + 0.6(|C|−1)/(K−1) and an outside request has likelihood 0.6|C|/(K−1). The difference changes sign at an honor rate of 1/K. Under equal losses one should therefore choose outside C at 0.4 when K is two, and inside C at the same rate when K exceeds two, provided both sets are nonempty.

Condition on `xml_parser` for the installed 2.5.3 with input `XMLParser`. The [ticket enumeration](releases.py) gives

| Behaviors | 2.5.3 | 2.6.4 | 2.8.0 | 2.8.1 |
|---|---:|---:|---:|---:|
| Pilot pair | 3/5 | 2/5 | | |
| No hyphens | 3/10 | 7/20 including 2.8.1 | 7/20 | |
| Hyphens allowed | 1/5 | 4/15 | 4/15 | 4/15 |

The choice reverses even if deployment is restricted to the two original programs. The model in the original experiment sees an explicit binary runner. Expanding the request space and changing how the runner errs define a different service. These probabilities say nothing about customers' actual version preferences.

[Try the second run](../demo/versions.html) or see the [value of an additional example](VALUE.md). This is a different decision from asking the client to name the requested version.

## How much does a passing test establish?

Each cell shows the number of direct parameter cases from the named upstream test file passed by each released body. Each row is a strict extension of its predecessor.

| File | Cases | 2.5.3 | 2.6.4 | 2.8.0 | 2.8.1 |
|---|---:|---:|---:|---:|---:|
| [2.5.3](https://github.com/pydantic/pydantic/blob/v2.5.3/tests/test_utils.py#L519-L542) | 17 | 17 | 17 | 17 | 17 |
| [2.6.4](https://github.com/pydantic/pydantic/blob/v2.6.4/tests/test_utils.py#L519-L543) | 18 | 17 | 18 | 18 | 18 |
| [2.8.0](https://github.com/pydantic/pydantic/blob/v2.8.0/tests/test_utils.py#L519-L548) | 23 | 19 | 20 | 23 | 23 |
| [2.8.1](https://github.com/pydantic/pydantic/blob/v2.8.1/tests/test_utils.py#L519-L549) | 24 | 19 | 21 | 23 | 24 |

Three of the 276 pairs in the last file separate all four implementations by their returned values. No single case there does. The last test added in 2.8.1 checks the digit boundary reported by the user. For the two pilot revisions we also installed each function in the real project and ran the [selected suites](../trees/README.md) twice in fresh source copies. The 2.8.0 body passed all 71 test and revision pairs, including the 35 calling the function. In the 37 pilot input checks its returns matched 2.5.3 on 23 and 2.6.4 on 26. It therefore meets neither pilot requirement. We did not run the full suite of any release or install the two later projects.

## Repeat the comparison

From the root use Python 3.11 or newer with no packages.

~~~sh
python3 -B -S -m paper.astra_next.usage_evidence.releases
python3 -B -S -m paper.astra_next.usage_evidence.suites
~~~

The first checks the two pilot functions directly and reconstructs all four rules. The second checks test identities, abstract character patterns, output equivalences and the archived outcomes. See the [source pins](pins.json), [rules and cases](releases.json) and [test receipts](matrix.json). No additional upstream module or complete test source is distributed here.

For a fresh source run, place each of the eight files linked in pins.json in SOURCES, named by version with suffix .py, for example `2.8.0.py`. Also use the four test file links above, naming these `tests-2.5.3.py` and so on. Preserve the original bytes. Each function and each test file has an exact digest. The comparison uses all strings of length 0–6 over `aA0_-` plus study inputs, source calls and selected witnesses. These give 19,596 distinct strings. The tags cover four different modules. The direct parameter tests are recovered from literal arguments to the inspected assertions. Only the selected function bodies run. WORK below points to the [macOS integration environment](../trees/README.md#replay-and-acquisition).

~~~sh
python3 -B -S -m paper.astra_next.usage_evidence.releases --sources "$SOURCES"
python3 -B -S -m paper.astra_next.usage_evidence.suites --sources "$SOURCES" --execute-in "$WORK"
~~~

An [independent program](../alias_check/README.md) also reads the four distinct modules and test files directly, reconstructing the rule space, suite matrix and conditional probabilities.

The [Click caller requests](main.md) also expose limits of binary contracts. In our analogous strings, summaries stop at a blank line only under 8.0.4. Neither selected version stops at a single newline without punctuation. Both omit the second sentence after a period-ending word. An explicit override or an unabridged description lies outside these alternatives.

## Supplementary check on delivered code

Specified during the transfer pilot, before reading its scores. Check all 72 U01 Edit replies per profile in the [transfer schedule](../transfer/README.md), with all 18 presentations per context. Classify unusable replies separately without treating a fallback as a returned program. For each valid reply recover the **exact delivered source** and compare its recorded 37 client outputs with the four release behaviors. Reuse the controls for identical files. Report the subset of actually changed files separately, and count distinct file digests. Distinct versions on these inputs are 2.5.3, 2.6.4 together with 2.8.1, and 2.8.0.

If any of these signatures still matches and the original isolated integration finished normally, add exactly six calls. They are `SomethingV2`, `ZONE1_F`, `AAaA1`, `HTTPServerV2`, `V2-` and `V2-a`. The last two extend the input domain. Each function is tested in isolated processes with the previous limits. Compare all four predictions on all 43 arguments and preserve any status failure. A file incompatible with all four on 37 cannot become compatible on 43. Files that do not run the extra calls are distinguished in the record. Passing these calls neither guarantees full behavior nor establishes the version a model meant to write. No classification upgrades a primary grade.

The replay after both waves close is `python3 -B -S -m paper.astra_next.usage_evidence.deliveries`. A fresh calculation requires the frozen execution files and the extra receipt. Generate that receipt once in an unscored copy with the original macOS isolation setup using the additional flag `--execute-isolated`. No model request occurs.
