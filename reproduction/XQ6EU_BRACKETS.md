# When the same prompt precedes and follows a display without code

## Retrospective plan before joining the three replies

28 December 2026 UTC. This is an exploratory diagnostic. The main results, the stored time windows, the pairwise format and repeat summaries, the Rnj loader deviation and the analyses of row order were known. The two existing margins do not by themselves say which choices in the middle differ from **both** full-code replies. Only use the stored XQ6EU measurements. No additional inference, benchmark execution or change to the registered contrast. Keep this check outside the article and the reviewer ZIP.

1. For each of the six originally repeated projects, join the early main choice, the intervening code-omitted choice and the later repeat by profile and complete schedule coordinate. Verify the actual order on the recorded clocks within each profile. Check prompt digests and physical files, model and run settings, and whether removing just the common code block reproduces the middle message. Confirm independently on retained uploads as data where available. A clock or digest cannot establish identity of all hidden service state.
2. Retain every scheduled item. Distinguish a common choice, a return to the first choice after a middle change, and either of the two trajectories with unequal outer choices. Report each arm and profile, the separate check, the number of differing outcomes across the eight held-out calls and helpful, harmful or neutral movements in expected loss. Record controls separately, without pooling them into inference. Confront the original pairwise summaries and show the full 30-project main versus omitted comparison only as context. No extrapolation of repeat agreement to 24 other projects.
3. Evaluate how much one can learn without assuming that repeated replies are identical. Consider an unobserved full-code choice at the time of each intervening prompt with other conditions fixed. Restrict this scenario to complete valid binary choices, holding weights and program outcomes fixed. First suppose a full-code choice for the same item could change at most once from the early through the late session. Equal outer choices then fix that hypothetical choice. Different outer choices leave it open. Separately allow up to k exceptions to this restriction among equal outer choices, through unrestricted choices. Count one exception per profile and prompt ID, once for hidden reuse. This is an assumption about item trajectories. It is not a bound on the number of shared runtime state changes.
4. Bound the number of physical switches, changed calls and change in each arm's expected mismatch (hypothetical code present minus observed code omitted), and the change in the hidden-minus-stated contrast. Give the identified ranges at zero exceptions and unrestricted, and the minimum exceptions needed to cover zero. Use the original losses and equal profile and project weights within the six. Keep control error distinct. Supply attaining assignments or an exact recurrence, check by a different finite algorithm and compare tiny synthetic panels by exhaustion. An interval spanning zero need not attain exactly zero in a discrete set. Check equality separately.
5. Attempt to falsify an alternative explanation by unobserved service state. Allow a separate deterministic response function of state for each profile and prompt identity, ignoring code presence. Ask how many common time boundaries are necessary and sufficient per profile for all observed trajectories. Contrast this with the restriction in step 3. Distinct server sessions, simultaneous changes in prompt length and contents and the nonrandomized order preclude estimating a causal code effect. No significance tests, population generalization or model reasoning claims.

## Observed trajectories

**Result after plan `e097c0c7`.** The decision can revert even when neither file fails the separate check. In 172 of 924 inference triplets the first and last file agreed and only the middle choice differed. This happened on 31 of 308 OLMo items, 113 of 308 adjusted Rnj items and 28 of 308 Gemma items. Both files passed the separate check for **133 of the 172**. Those 133 switches changed **644 of 1,064** comparisons on the eight withheld inputs, counting each use of a project input. These are neither independent test cases nor confirmed production defects.

The original repeat subset consists of P01, P05, P07, P17, P23 and P30. Let C be the main message with common code, O the subsequent message with that block omitted, and R the later repeat with the same code. Launch and completion records order C before O before R within each profile. C and R match on full request digests including options. O retains the calibration results on inference prompts and the menu on all prompts. The reported prompt token count fell by 31–54 on these matched items. Content, length and session changed together. The [main and repeat audit](../paper/xq6eu_tse/results/repeat_effects.csv) and [format comparison](../paper/xq6eu_tse/results/formats.csv) both reconcile exactly on their own denominators, subject to their display rounding.

Each unique profile and prompt coordinate contributes once. A column headed “only” names the one display whose physical choice differs from the other two. These four columns partition each row. The last four columns describe just the O-only cases. “Pass” requires that both files pass the check for either simulated request. Better and worse compare O with the common C and R choice. For controls they concern direct task error. For inference they concern expected mismatch, with the same simulated request law throughout.

| Arm | Triplets | Same | O only | C only | R only | Pass | Better | Worse | Equal risk |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hidden | 132 | 123 | 8 | 0 | 1 | 5 | 0 | 0 | 8 |
| Stated | 264 | 219 | 42 | 2 | 1 | 39 | 20 | 21 | 1 |
| Posterior | 528 | 403 | 122 | 1 | 2 | 89 | 52 | 54 | 16 |
| Inference total | 924 | 745 | 172 | 3 | 4 | 133 | 72 | 75 | 25 |
| Copy control | 144 | 131 | 13 | 0 | 0 | 10 | 4 | 9 | 0 |
| Named control | 144 | 122 | 20 | 2 | 0 | 13 | 4 | 16 | 0 |

The 172 O-only changes alter 902 of 1,376 output comparisons. The sum of helpful and harmful counts does not determine the direction of the weighted difference. Distinct clients have different numbers of affected inputs. Of the 1,212 triplets, 998 are constant, 205 differ only in O and nine have unequal outer responses. The last nine include two controls. Controls are never added to the primary contrast.

**An example with opposite consequences.** The first O-only switch in schedule order that increases expected loss while both files pass occurs on the `parse` task P17. For OLMo at positions 723, 723 and 75 in C, O and R, the choice sequence is file 0, file 1, file 0. The setting is `case_sensitive`. Five of eight calls change and the corresponding expected losses are 5/80, 45/80 and 5/80. For Rnj on the stated case at 725, 725 and 77 the direction reverses. The hidden OLMo case at 739, 739 and 91 changes five outputs with exactly 25/80 loss each time. These are three distinct observations with different displays or profiles. Each can be inspected by its own coordinate.

For context on all 30 projects, C and O differ in 67 of 684 hidden, 175 of 1,368 stated and 476 of 2,736 posterior choices. There is no restoring observation on 24 projects. Even the sign of the primary contrast on the six original repeat projects (+0.1736 pp in C) differs from that on all 30 (−0.75 pp in C). Neither population nor primary estimate changes here.

## What can be attributed to a change of display?

No full-code response was observed at the time of O. Suppose, for sensitivity only, that the missing choice would be a valid physical file. Let the early, omitted and late choices be $c_i,o_i,r_i$. For a hypothetical full-code choice $x_i$ at the middle time charge one exception exactly when $c_i=r_i$ and $x_i$ differs from them. With no exceptions, the path $(c_i,x_i,r_i)$ can change at most once for that item. If the endpoints differ either choice is free. An exception allows a temporary reversal. Nothing in the design establishes a bound on their number.

With **zero exceptions**, comparing $x$ to O allows 172–179 switches, 902–930 differing outcomes, 133–139 switches when both pass, and 644–664 changed outcomes in that last group. With **no restriction** the corresponding ranges are 0–924, 0–4,788, 0–672 and 0–3,024. Thus counts of changes require an explicit assumption if interpreted as caused by displaying code. The observed triplets above require no such assumption.

Each loss contrast below is hypothetical full code at the middle time **minus** observed omission, in percentage points. Positive means lower loss with omission. For H−S the row instead compares the two signed contrasts. Average within project and profile first, then equally across both. The exception count is specific to that row. Spanning zero concerns the interval between the sharp endpoints. Attaining it requires an actual assignment with total exactly zero.

| Quantity | C, % or pp | O | R | No exceptions, pp | Unrestricted, pp | Fewest to span zero | Fewest to attain zero |
|---|---:|---:|---:|---:|---:|---:|---:|
| Hidden loss | 32.292 | 32.292 | 32.292 | 0 | 0 | 0 | 0 |
| Stated loss | 32.118 | 31.875 | 32.292 | [0.208, 0.451] | [−21.250, 22.083] | 1 | 1 |
| Posterior loss | 29.115 | 28.802 | 28.976 | [0.069, 0.417] | [−18.177, 25.156] | 1 | 2 |
| H−S | 0.174 | 0.417 | 0.000 | [−0.451, −0.208] | [−22.083, 21.250] | 1 | 1 |
| Copy error | 4.861 | 8.333 | 4.861 | −3.472 | [−8.333, 91.667] | 5 | 5 |
| Named error | 6.944 | 13.889 | 5.556 | [−8.333, −6.944] | [−13.889, 86.111] | 10 | 10 |

These are sets of possible values for a finite archive under assumptions, without confidence or probability content. The hidden choices have equal loss under the balanced rates. This explains the exact sign reversal between the stated-loss and H−S rows. **One temporary reversal can suffice to eliminate the signed difference in H−S even though eliminating all 172 O-only physical differences would take 172 exceptions.** Many changes in program behavior coexist with a fragile difference in expected loss.

### A competing explanation that the data cannot exclude

Allow the response to depend arbitrarily on the item's identity and a common time regime within a profile, ignoring whether the code block was printed. Any O-only triplet forces one regime boundary in each of the two disjoint gaps between its three launches. Every profile has such a triplet. Conversely, two common boundaries suffice for every answer in a profile. Put one after its main lane and one after its omission lane. Within each of the three regimes, use the recorded response for that item. This construction makes no causal claim or prediction. It shows that **two session changes** can mimic all the middle differences when each item may react differently. A restriction on the number of items reversing temporarily is much stronger than the same numerical limit on shared regime changes.

A future study aiming at code visibility should vary condition order across comparable fresh sessions, include repeated unchanged prompts and separate content from extra tokens. Such a study would require separate authorization. These observations cannot distinguish code comprehension from timing, attention, length or variability.

## Computation and independent checks

For each objective, write the two integer-scaled contributions of item $i$ as $v_i(0),v_i(1)$. Each includes fixed subtraction of O where appropriate. At unequal endpoints take the better of the two at no cost. Otherwise start at $v_i(c_i)$. For a maximum, add the largest positive increments from switching at most $k$ equal-endpoint items. Reversing signs yields the minimum. Each construction uses a single assignment across all uses of an item. For the stated and hidden contrast the same hidden choice carries weight under both true rates. The algorithm separately maps each possible total to the least number of exceptions, taking the cheaper predecessor for each of two possible choices. This checks every budget and distinguishes exact attainment from spanning zero.

The [calculator](xq6eu_brackets.py) uses the paper's reconstruction and a separate archived-journal reader. It also enumerates latent runner states. Author readback found six upload paths containing four distinct notebooks. They cover 13,668 request hashes across these three schedules, excluding the Boolean and reasoning variants. The optional readback handles the notebooks as inert bytes. The [second program](check_xq6eu_brackets.py) reads only the S8 ledgers and execution records, derives losses again and propagates reachable sums as bit sets indexed by exact cost. It does not establish the authenticity of the original server. The [tests](test_xq6eu_brackets.py) compare the calculations against all eight binary trajectories in each of three small slots and enumerate every missing choice. This is an AI-assisted internal software check.

~~~sh
python3.11 -ISB reproduction/xq6eu_brackets.py
python3.11 -ISB reproduction/xq6eu_brackets.py --json | python3.11 -ISB reproduction/check_xq6eu_brackets.py
python3.11 -ISB reproduction/xq6eu_brackets.py --example olmo/P17.posterior.0.1.1.1.0.-1
python3.11 -ISB reproduction/test_xq6eu_brackets.py -q
# Optional retained author files only
python3.11 -ISB reproduction/xq6eu_brackets.py --author-records .research-state/intent-20261222
~~~

The JSON uses exact fractions, and the printed table here rounds independently. The scripts do not write replies or files.
