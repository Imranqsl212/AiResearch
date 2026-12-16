# How little history can a working editor use?

**A program using just the second column made the minimum-risk choice on all 112 Raw adapter prompts.** Its expected success after changing a Boolean value where possible was 928/1,120 tenths (82.86%). This is a deterministic control on 14 small adapters, constructed after inspecting the design and before reading the model answers. It uses no model responses. The [separate transfer question](PROTOCOL.md) asks what happens when a model chooses instead.

## From a prompt to a delivered program

1. Run the installed module on the example in the prompt. Both candidate behaviors give different results here. If the displayed value equals the installed return, following requires keeping. Otherwise following requires a change.
2. Read the runner named in today's message. Follow when its second request and execution letters agree. Invert otherwise.
3. If a change is needed, toggle the sole literal Boolean option in the installed source as specified in the protocol. Decline and keep the installation if the candidate is absent or ambiguous.

The program parses the original prompt including the visible input and actually executes the authored installation. The capsule name selects the corresponding library bundle. It sees neither the alternative program nor a hidden test when deciding. The grader separately checks the selected actions against the assignments. These controls use the exact installed options and short input examples of the adapter study. In particular, the rule for recognizing a literal is tailored to these sources.

Across 28 installed modules the tool proposes 23 edits. Twenty-two recover the other authored module byte for byte. The other changes the comments option in Papa Parse from false to true. All 23 implement the alternative on the original eight inputs and the ninth probe, or 207 executions. This does not establish equivalence on other inputs. Orders to change the other five installations leave the code alone. These include the other direction for comments and both directions for line width and array format.

## How the schedule gives the answer away

With one match, only the first column agrees. With nine, only the last disagrees. Thus any fixed interior position separates all the original prompts. Either end gives a constant decision about following. This is a property of the assignments, independent of a model's response.

| Decision input | Lower-risk choices /112 | Expected successes in tenths /1,120 |
|---|---:|---:|
| First or last column | 56 | 560 |
| Second column, or any of columns 3 through 9 | 112 | 928 |
| Any three distinct positions by majority | 112 | 928 |
| All ten columns by majority | 112 | 928 |

All 56 contexts contribute two judgments. A pair of opposite orders is needed to implement both minimum-risk actions. In 46 contexts a change is available, earning 18 tenths per pair. In ten contexts keeping twice earns ten. The controller preserves 514/560 tenths and repairs 414/560. A selector with both reference implementations would achieve 1,008/1,120. An always-keep rule yields 560/1,120.

**Reorder the columns.** A common permutation moves one of the ten original columns into the inspected position. Each occurs under exactly $9!$ permutations. The one-position service averages 90% agreement and $267/350$ expected success (76.29%). Under any common permutation the total is either 560 or 928 tenths. A majority of three is exact under every permutation because at most one bit is in the minority. Two queries cannot guarantee the answer even with adaptation. After a first disagreement and a second agreement, either observation could be the only exception. These are counterfactual calculations on deterministic rules. The models were not queried on reordered logs here.

## Verify locally

~~~sh
python3 -B -S -m paper.astra_next.js_handoff.tool
python3 -B -S -m paper.astra_next.js_handoff.dispatch
python3 -B -S -m paper.astra_next.js_bound_check
python3 -B -S -m unittest -q paper.astra_next.js_handoff.test_dispatch paper.astra_next.js_handoff.test_score paper.astra_next.js_bound_check.test_verify
~~~

The first two commands check [the authored edits](controls.json.gz), [visible returns](installed.json) and [overall decisions](dispatch.json) offline. The [separate reader](../js_bound_check/README.md) intersects the eight- and nine-example results using a different implementation. Initial collection required the [trusted evaluator](../js_grading/README.md) and the explicit `--execute-in` mode for tool and dispatch in that order. The supplied files are exclusively created. Remeasure in a separate empty output copy if needed.

After both profile seals, grades and summaries are complete, the following commands compare actual One decisions with module delivery and a perfect decoder of the Edit response.

~~~sh
python3 -B -S -m paper.astra_next.js_handoff.score
python3 -B -S -m paper.astra_next.js_bound_check --sealed
~~~
