# What survives the loss of 26 histories?

**Post hoc sensitivity analysis of V2, 15 December 2026.** The complete comparison uses 76 quartets from 38 histories. We can say something about all 64 histories if we specify which displays to hold fixed. On the displays observed under a fair current runner, three settings retain a positive source contrast even with unrestricted binary responses at every unmeasured endpoint. On the full factorial grid the sign is open for all four. Even on the first set, the sign of improved service to the client remains open.

[Integer tables](table.md) · [Slot-level evidence index](cells.jsonl) · [All settings and subgroups](results.json) · [Public-text audit](../anchor_audit/README.md) · [Independent joint enumeration](../slot_audit/README.md)

## A finite question

A context fixes an API, a historical request log (replicate), an installed program and a producer of the displayed result. A **slot** fixes the API, replicate, installation and client requirement instead. For each of four historical settings there were two original slots per history. At each extreme exactly one runner's executed line shows one or nine matches. The other has five. Write C for the current runner and O for the other one. Write Y = 1 for selecting the producer. For each context use the signed sum

    D = Y(C9) − Y(C1) + Y(O1) − Y(O9).

Tables use integer totals with the stated denominator. A difference of changes can exceed one. Each of the 512 observed extreme questions is unique per setting. The original assignments all have responses. A **gap** is a user message absent from an expanded comparison, never a failed call.

We apply the logic of [partial identification under missing observations](https://doi.org/10.1016/j.ijar.2004.10.006). Keep every observed binary decision in the specified comparison. Allow the missing decisions to equal either zero or one. For the lowest total, set gaps with positive signs to zero and gaps with negative signs to one. Reverse this assignment for the highest total. With one free bit per unique missing cell these extrema are attainable. The discrete set between them can be enumerated. No missing-at-random assumption, confidence coverage, repeat-sampling forecast or population claim is involved.

## Changing the set of contexts

1. **Complete.** All four texts were asked. The original analysis rematched 76 contexts. It discarded 26 histories that lacked a complete quartet.
2. **Neutral.** In each original slot fix the producer from the fair-deck question. This is the same producer as in both O questions. The complete contexts contribute 76 quartets and the other 52 contexts each contribute both O endpoints and one C endpoint. There are 460 observed cells out of 512. The 52 remaining C endpoints split evenly. Summing the observed contributions and adding −26 or +26 gives the bounds.
3. **C1 or C9.** Instead keep the contexts observed at a given active endpoint. Each has 104 gaps. The sign remains positive for the same three settings.
4. **Union.** Take all 180 contexts ever observed at any extreme. Equal weights overrepresent histories with four contexts relative to those with two. Equal history weights address this by giving weight two to each of two contexts and one to each of four. Both results retain a positive sign in three settings.
5. **Factorial.** All four installation-by-producer combinations in every history give 256 contexts. The extra 76 contexts have no extreme observations. Each adds a possible contribution anywhere from −2 to 2. All signs are possible for every setting.

These choices of population answer different questions. No row receives the evidential status of a prospective test. The eight-output dictionary and a task-to-runner lookup still suffice for a majority rule. A source contrast need not imply reading today's runner name.

## What if the same user message gets a different answer?

Fix the hidden request as well as the installation and neutral display in each of the 128 planned slots. Changing only the current execution line preserves the neutral question except for four letters at each extreme. The untouched O questions already have the required display and request. Of 256 C endpoints, 146 were observed in their own slot. Among the rest, 58 exact messages were asked in a different slot with the opposite hidden requirement. Another 52 messages never appeared as V2 questions.

To interpret these alternatives the drawn card may have to change. Each one- or nine-match deck has cards of both kinds. A compatible draw always exists, as checked in [study.py](study.py). The original common draw still controls the measurements in the original plan. Fixing the display and request across decks changes what we condition on. It does not recreate the original sampling distribution.

Assign a budget b to disagreements between the 58 reused answers and possible new replies to those same texts. At b = 0 the producer bounds equal the neutral result. At b = 58 use none of the responses observed on the opposite target to restrict a new reply. All 110 missing slot endpoints are then arbitrary. For each unit of b the lower bound can fall by one and the upper bound can rise by one, until the useful disagreements in that direction run out. Disagreements on the repeated neutral questions show why exact repeatability needs to be stated. They supply no estimate of b for these endpoints. Even with unrestricted replies and removal of any one API, the three positive lower bounds are at least 8/96. The historical model, effort and collection time remain entangled.

## A direct counterexample

Hold the answers to observed texts fixed. Complete all 52 absent texts with the action **invert**, or complete them all with **follow**. The two completions fit every measured extreme. For Luna high and both Sol settings neither completion has a C1-to-C9 decrease in following within any slot. The effect on ordering through the fair question is a stronger assumption considered below.

Exactly 26 missing cells belong to C1 and 26 to C9. Moving from invert to follow adds the same number to both follow counts. Their difference, and hence D, cannot change. But the neutral producer satisfies the original request in every missing C1 cell and violates it in every missing C9 cell. The agreement sets for one, five and nine matches are nested. A slot missing at C1 must have gained the matching card on reaching five. A slot missing at C9 must have lacked the match at five. The very same substitution thus reduces the C9-minus-C1 change in request satisfaction by **52/128**, or 40.625 percentage points. Twenty-six gaps belong to each start class, so preservation and repair each shift by 26/64.

Consider Sol low. Both completions increase following by 102/128 on the current runner and by 3/128 on the other. Inversion on unseen messages would raise preservation by 2/64 and repair by 8/64. Copying on the unseen messages would lower them by 24/64 and 18/64. The corresponding changes after control subtraction also reverse sign. These are hypothetical completions of binary program selections. The completion rules apply only at the absent cells and may depend on the observed schedule. They do not describe two global constant policies or measured file edits.

## Joint identification and stronger assumptions

Let P and N be producer-following subtotals where the neutral display is respectively desired and undesired. The corresponding sum Z for satisfying the fixed request is P − N, while D = P + N. Thus D and Z must have the same parity. For each subtotal, attainable values span its no-disagreement interval and then extend one unit per useful changed answer. The least disagreement count for a proposed pair is the sum of the distances of (D+Z)/2 and (D−Z)/2 to their no-disagreement intervals. Reject values outside the unrestricted intervals. This integer test uses a shared budget. The independent checker instead adds the two possible answers per slot, retaining the minimum budget at each reachable pair. It compares all 19,868 points across 36 groups. The same observation can enter several groups.

Another restriction would require a nondecreasing response through both observed fair-log choices, placing each between C1 and C9. We allow their two outcomes to differ. With exact reuse of extreme texts, 63 Luna-low slots and one Luna-high slot make this restriction impossible. It is compatible with Sol. Under it the Sol repair change on C9 minus C1 is exactly −2/64 for both effort settings. This restriction needs more than ordered endpoints. It can fail with variation between calls and is not an empirical assumption about all models.

## Reproduce

Run at the project root, with no account or model service.

~~~sh
python3 -B -S -m paper.astra_next.anchors.study
python3 -B -S -m unittest -q paper.astra_next.anchors.test_study paper.astra_next.anchor_audit.test_audit paper.astra_next.slot_audit.test_check
~~~

The primary calculation uses the earlier roster reader and reconstructs the missing current-runner questions by inserting an execution row into the neutral prompt. The public-text audit independently rebuilds 1,024 distinct extreme prompts per setting. A separate slot audit inserts the neutral display into each extreme and matches the result against the archived questions. The comparison checks public grid bounds, supported pairs and disagreement costs and compares the released tables. Only the local flag `--write` regenerates the derived files.
