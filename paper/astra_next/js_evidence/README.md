# Which settings can a passing adapter still change?

**The seven scoring inputs distinguish both target modes in all 14 [JavaScript tasks](../js_transfer/README.md). When a second, observable option changes, 19 of 26 variants still pass all eight examples.** A claim about the requested mode can therefore be much stronger than a claim about maintaining surrounding behavior.

For example, C08 asks for CSV field typing. Adding a hash-comment option changes nothing on its eight inputs. On a new input comprising the two lines `#batch` and `true,8`, both original settings preserve the first line. Both altered settings drop it. The numeric and Boolean fields still have the requested types.

## A controlled change in each package

Use both target implementations per task. Vary the setting studied by the other task from the same package while keeping the requested setting fixed. Each comparison changes only that second option. Test all four combinations, including the two where the primary mode is wrong for a given target. The setting remains unspecified in some client descriptions. We treat retaining the shipped option as an **additional compatibility condition**. An observed change need not violate the explicit request.

| Tasks | Options under study | Minimum inputs per four configurations | Example from held-out pools |
|---|---|---:|---|
| Papa Parse C08/09 | Dynamic typing, comments | 2 | C08/1 and C09/1 |
| Prettier C11/12 | Semicolons, object spacing | 1 | C12/1 |
| js-yaml C15/16 | Key sorting, line width | Different input types | See below |
| markdown-it C19/20 | Soft breaks, automatic links | 2 | C19/1 and C20/1 |
| qs C23/24 | Array format, nested names | 1 | C23/4 |
| yargs-parser C27/28 | Camel aliases, dotted keys | 2 | C27/1 and C28/1 |
| semver C31/32 | Tuple direction, prerelease | 2 | C31/1 and C32/1 |

Indices start at zero in [the original data](../cases/js/cases.json). Zero is displayed. For six packages both tasks can receive the same inputs. We enumerated subsets of their 14 hidden inputs to find the smallest sets separating all four combinations. The nested array in C23/4 is the only single qs input that does this.

## How many variants escape?

Among 98 held-out inputs, 59 distinguish the requested modes and 39 give the same return. Sorting keys cannot affect a YAML scalar. Keep both C16 settings as negative controls outside the 26 observable comparisons. The eight [new inputs](probes.json) contain one shared example per compatible pair and two YAML examples. A single new input for each of 13 tasks distinguishes its four combinations.

| Checks per task | Opposite target missed | Both changed, missed | Second setting missed | Joint states recoverable |
|---|---:|---:|---:|---:|
| Display alone | 0/28 | 0/28 | 21/26 | 31/52 |
| Seven hidden | 0/28 | 0/28 | 21/26 | 31/52 |
| All eight | 0/28 | 0/28 | 19/26 | 33/52 |
| All eight plus one new | 0/28 | 0/28 | 0/26 | 52/52 |

The final column is the exact maximum number of correct identifications given the task and returned values alone, counting each configuration once per task. Identical output vectors require one common guess. Picking one representative per vector attains the bound. The displayed example alone detects both C09 typing changes that its hidden inputs miss. The opposite occurs for C23’s nested fields.

## A budget of seven scoring inputs

A separate width sweep on C16 compared 1 through 80 and unlimited. Width 19 mimics width 18 on all eight original examples. All 35 widths from 46 through 80 mimic unlimited. One new 81-character phrase separates both target widths from every other tested width.

The [candidate substitutions](extensions.json) keep seven scoring inputs per task. When the hidden suite leaves two settings indistinguishable, replace its last shared input with the first hidden example from its companion task. For C15 and C16 use their new examples. This changes 12 of 98 positions, borrowing ten existing inputs and adding two. The new set has 62 focal contrasts and 36 shared checks. It identifies all four combinations in each of 13 tasks and both target widths within the finite C16 sweep. Twelve substitutions are necessary for this objective because twelve tasks each lack at least one required distinction.

Replacing a shared check can lose coverage elsewhere. For example, C08 would drop a quoted comma. The ten borrowed inputs also repeat across tasks, so the 98 positions no longer represent 98 distinct inputs. Appending the new examples preserves the old checks.

The substitutions were designed after inspecting the fixtures and first comparing the companions’ displayed examples. The original grading remains unchanged. These are constructed possibilities on pinned releases. They estimate no error rate for generated edits or other clients. No model output entered this audit.

## Reproduction

~~~sh
python3 -I -B -S paper/astra_next/js_evidence/audit.py
python3 -B -S -m unittest -q paper.astra_next.js_evidence.test_evidence
~~~

These commands check [recorded returns](receipt.json), input hashes, [finite-domain predictions](rules.py), [counts](results.json) and substitutions. The predictions for new examples use simple separate rules. For the original formatting and Markdown cases the Python check reuses the original labels and checks the effect of changing the companion option. The two YAML widths, folding and all 81 width-sweep hashes are recomputed. Offline checks cannot authenticate an execution.

To remeasure, use the [pinned Node installation](../cases/js/README.md). Set ROOT to its directory with package-lock.json and node_modules. Only the fixed library calls in [measure.mjs](measure.mjs) are used. No submitted file is loaded.

~~~sh
node paper/astra_next/js_evidence/measure.mjs "$ROOT" | cmp - paper/astra_next/js_evidence/receipt.json
~~~

The reference run used Node 26.10.0. It checked 888 setting and input combinations plus 729 width and phrase combinations, then repeated them in reverse input order. Sorted object comparisons ignore member order. The bytewise replay also requires matching serialization order.
