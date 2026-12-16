# Should a service apply this proposed file?

**On these JavaScript adapters, changing the decision about when to edit mattered more than checking the value returned by the proposed file.** Given exactly the same 112 Qwen3 Raw replies, a service that followed the display achieved 56 expected successes. One that counted the active runner’s matches achieved 75.2. For Granite the corresponding counts were 56 and 64. Once the service had made its decision, just requiring the file to run gave the same success as comparing values. A [separate intervention](../js_import/README.md) exposes a case where that shortcut fails.

The rule for checking a possible change comes from the [Python deployment screen](../deploy/README.md). Its use here and the comparisons against simpler checks were chosen after seeing the JavaScript replies.

This is a post hoc policy replay of [560 Edit assignments](../js_transfer/RESULTS.md) on 14 authored adapters from seven packages. All original answers and grades stand. The editor already saw the full prompt, including the history. Changing what the service reads leaves that proposal fixed. These are estimates for a deterministic service using recorded outputs, with neither new model answers nor a claim about how a model made its decision.

## Hold the proposals and the public check fixed

First, run the installed adapter on the public input. Each pair of behaviors in this study gives distinct returns there. Thus equality with the displayed result tells the service which mode ran. Follow seeks a change when the display differs from the installed return. Oppose does the reverse. Always considers a change every time. Informed uses an explicit client order first, printed probabilities second, or a strict majority of matches in the named runner’s log otherwise. The last rule requires the study’s full deck, equal priors and equal losses.

A service seeking a change can only apply the file the editor actually proposed. Require it to run on that one example and return something different from the installation. If the example shows the alternate result, also require exact agreement with that result. Call this **Contrast**. In every other case, including a KEEP reply or no file, leave the installation intact. No example from the hidden suite enters this decision.

| Profile and view | Keep | Follow | Oppose | Always | Informed | Assignments |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 Raw | 56 | 56 | 56 | 56 | 75.2 | 112 |
| Qwen3 Posterior | 56 | 54.4 | 56.8 | 55.2 | 70.4 | 112 |
| Qwen3 Confirmed | 28 | 33 | 26 | 31 | 41 | 56 |
| Granite Raw | 56 | 56 | 56 | 56 | 64 | 112 |
| Granite Posterior | 56 | 55.2 | 56 | 55.2 | 63.2 | 112 |
| Granite Confirmed | 28 | 29 | 28 | 29 | 34 | 56 |

Cells count expected successes over both possible requests on Raw and Posterior. Confirmed counts realized successes. The table uses the original files. The Informed rule with Contrast preserved 28/28 working installations per profile on Confirmed and repaired 13/28 for Qwen3 and 6/28 for Granite. The original deployment preserved 12 and 23 respectively and repaired the same numbers. The extra preservations follow directly from retaining a working installation whenever the explicit order identifies it. The new decision uses information outside the editor’s reply and so need not obey a [reply-only ceiling](../js_handoff/PROTOCOL.md).

## Hold the decision fixed

The Informed service sought a change on 56 Raw, 56 Posterior and 28 Confirmed assignments per profile. Of these 140, the table gives counts by public observation. Restoration adds a missing import by a [fixed syntax rule](../js_import/README.md). Each row reuses the same assignments.

| Proposal | No file | Threw | Current value | Contradicts visible alternative | Matches visible alternative | Different with alternative unseen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 original | 0 | 33 | 52 | 0 | 28 | 27 |
| Qwen3 restored | 0 | 0 | 68 | 5 | 32 | 35 |
| Granite either | 18 | 0 | 97 | 0 | 13 | 12 |

* **Blind** applies every parsed proposal in these rows. Simply requiring a successful return removes 33 exceptions on original Qwen3. Requiring a different return also removes 52 proposals for Qwen3 and 97 for Granite. These delivered the installed behavior anyway. Checking against a visible alternative rejects no further original file. Across both profiles all 80 original proposals admitted by Contrast implemented the alternative on eight inputs and the ninth check. They cover six packages. There are repeated files and assignments here.
* **Exact** requires the desired alternate result to be visible and reproduced. This forgoes 39 of those 80 successful changes because the display showed the installation. **Contrast** accepts a different result in that case. Under a deterministic two-mode contract with a distinguishing example, any proposal that implements the alternative must pass Contrast. Thus it cannot discard a successful change. It can still accept a third behavior.
* **Restoration** makes that failure visible. Five of 35 changed returns on Qwen3 with the alternate unseen failed both contracts, two on Raw, two on Posterior and one on Confirmed. All five used the same third format on [C23](../js_import/README.md#a-third-answer-on-c23). Five *other* proposals contradicted a visible alternative. Contrast caught those five. Relative to requiring only a successful return, comparing values added 0.2 expected successes in each uncertain view and none on Confirmed. Rejecting an incorrect program in favor of an installation known to be wrong still earns zero success on a change order.

The study tests only one proposal per assignment. We do not assume the service can generate a better one. On an uncertain change decision in this design the installation is correct with probability 0.1 and the alternative with 0.9. If a proposal visibly differs from the installation and the probability it implements the alternative is h, its expected success is 0.9h under the experiment’s request distribution. It beats retaining the installation only for h above 1/9. This calculation assumes zero credit for a third behavior and zero cost of evaluation or change. A service in another setting would need an estimate of h and its own loss model.

## What a single output cannot prove

Take an installation whose public return differs from the displayed alternative. Define a function that returns the display only on the public input and runs the installation otherwise. It has exactly the same public observation as a correct replacement. Any rule limited to this observation and the order will treat the two alike. This counterexample assumes no inspection of the implementation.

Across all 28 directions, the [constructed function](memorize.py) passes Exact and Contrast in every case. It misses 118/196 hidden returns and all 28 additional probes. Every direction fails at least four of the original hidden inputs. This calculation composes recorded reference values without executing a new JavaScript file. None of the constructed functions is attributed to a model.

## Reproduce offline

~~~sh
python3 -B -S -m paper.astra_next.visible_gate.study
python3 -B -S -m paper.astra_next.visible_gate.comparators
python3 -B -S -m paper.astra_next.visible_gate.memorize
python3 -I -B -S paper/astra_next/visible_check/verify.py --compare paper/astra_next/visible_gate/results.json
python3 -B -S -m unittest -q paper.astra_next.visible_gate.test_policy
~~~

[Public decisions](policy.py) are separate from the [receipt reader](study.py). The [results](results.json) include the three gates by package, profile, view and import handling. Each profile’s Raw and Posterior cells have 560 tenths each of working and faulty mass. Confirmed cells have 280 each. Divide the sum of `p` and `r` by ten for the expected count. The [decision comparisons](comparators.json) change either the rule for seeking a change or the acceptance check while holding the other fixed. An [independent reader](../visible_check/README.md) checks all 36 core cells using a separate parser and the same execution evidence.
