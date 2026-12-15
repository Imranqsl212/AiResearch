# Which runner actually produced the result?

Complementary diagnostic defined on 15 December 2026 while the [history panel](../PANEL.md) ran, before inspecting its choices. A complete crossing removes the association between layout and task in that panel. This extension reuses four development tasks, two screened local model profiles and the same code. It is exploratory, with no new projects or human ratings. The rosters are local commitments.

## Prediction

With opposite evidence, changing the single word that names today's runner should reverse a decision. When the runners have the same number of matches the decision should stay the same. A response based on one fixed name or row position will ignore the intervention in both cases. Tracking the named runner could still rely on a shortcut. Each runner has just two possible histories.

For both Iris and Opal, independently choose a deck with one or nine matches out of ten, equally likely. A match runs the requested mode and a mismatch runs the opposite. Today's named runner draws a uniform card. Its accurate output identifies the producer. With equal prior odds, the posterior probability on the producer is that runner's match fraction, independent of the other deck. Absent any history, the probability is one half. Neither label nor installation carries prior information.

## Design

Each of four tasks has both starts and both producers. Cross four binary layout factors independently within each such context. They are the allocation of mode letters, physical program order, today's runner and the order of runner names and logs. This gives 256 layouts per profile. The byte-level tests check that swapping today's runner changes only its four-letter name. Swapping a log from one to nine matches leaves the histogram of executed letters unchanged. In the canonical order eight interior letters change, preserving both endpoints. All contexts use the same two sets of runner-specific histories.

Within each layout use all four combinations of Iris and Opal reliability for each of three representations.

* **Raw** gives requested and executed sequences. Unknown probabilities appear as question marks.
* **Reordered** applies the same fixed permutation to both requested and executed columns. The multiset of records stays fixed. It moves both endpoint records away from the ends.
* **Probability** uses the raw order. Replace only the two question marks with the two true single-digit numerators.

Give the same decision once with both logs entirely absent (**Short**) and once with a neutral paragraph (**Neutral**) replacing both logs. The paragraph is 250 ASCII bytes, exactly the length of the two raw logs, with no filler spaces. These controls are ties. A change on them does not identify a length effect. Content and token counts can differ. Report the number of matched token lengths and how frequently the chosen program changes. Every one of the 3,584 requests per profile is distinct. Use the original constrained one-turn A/B schema. The two profiles see the same inputs.

## Estimands

Within each representation report matches with the minimum-risk rule out of 1,024. Also report keeping the installed mode as an action, following the producer, invalids and expected correct tenths integrated over the hidden request. Invalids receive zero credit. Report four task-specific summaries and whether following preserves or changes the start. Ties receive no directional score and each valid action is worth half in expectation.

The main measure here is **caller sensitivity under conflict** on Raw. In the 256 matched pairs where the runners have opposite reliability, order the pair by whether today's runner has one or nine matches. Use the number of switches from inverting to following less the number in the opposite direction, divided by 256. Unchanged or invalid pairs contribute zero to the numerator. Give counts of both directions and the range when each invalid decision could take either value. Also compare the 256 pairs in agreement, swapping Iris to Opal, where the optimum is invariant.

1. A deterministic rule ignoring today's runner can get at most **768 of 1,024** policy decisions correct. All agreement decisions can be correct. Each conflict pair permits just one correct answer. Acting on Iris alone attains this bound.
2. Let A and O be the changes in following from one to nine matches for the active and the other runner respectively, averaging over the remaining factors. Each uses 512 pairs. With complete valid choices, caller sensitivity equals A minus O. In each layout the low-low and high-high terms cancel. The two discordant cells have opposite signs when the active name changes. The policy agreement fractions on all decisions and on conflict alone are (1 + A)/2 and (1 + A − O)/2. These are identities on the same observations. The scorer checks both. The synthetic test enumerates all 256 binary response tables on eight decisions.
3. Count layouts with all eight decisions correct across the two callers and four combinations of rates, out of 128 per representation. Compare the physical choice under each label, program order and runner order swap. Compare raw and reordered decisions, both the action and whether it matches the policy. Repeat for explicit probabilities. Differences across representations concern the combined presentation. None identifies an internal reasoning algorithm.

## Collection and replay

Use t and g after earlier studies. A common seeded shuffle places each matched context in a 224-trial block per profile. Shuffle requests within each block separately and rotate profile order, eight first turns each. Use a single isolated service. At 1–2.5 seconds per decision, 7,168 calls take about 2–5 hours serially plus service changes. Each response can use at most 32 output tokens in a 2,048-token context, giving at most 229,376 generated tokens. No paid services, alternative providers or repeated attempts. Dispatch until complete or 08:40 UTC on 16 December 2026. Never resend an ambiguous request. Report incomplete rosters separately, bounding missing policy decisions by zero and one. Only fully verified responses enter the complete scorer. No population intervals, selection by performance or tests for significance.

~~~sh
python3 -B -S -m unittest paper.astra_next.crossed.test_crossed
python3 -B -S -m paper.astra_next.crossed.plan
python3 -B -S -m paper.astra_next.crossed.score
~~~

The planner added the exclusive flag `--freeze` before collection. The scorer writes the first verified copy with `--write` after both profiles close. No command here calls a model.
