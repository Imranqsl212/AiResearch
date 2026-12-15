# Could a veto alone meet the repair and preservation targets?

Secondary method fixed locally on 15 December 2026 during collection and before inspecting any transfer answers or grades. It leaves the [exploratory comparison](../transfer/README.md) unchanged. Use only sealed, jointly graded Edit responses with the guarded fallback. The focal view is Qwen3 Raw. Repeat the calculations for Count, Posterior and Granite. Each view has 200 deliveries, compared with the same 40 Masked deliveries in its profile.

**Two different limits matter.** An operator can bound regression cost using the displayed input, even before knowing whether the files fix anything. A separate oracle bounds what any veto could accomplish with these very files. It knows each proposal's grades under both requirements. It never sees which requirement the client has.

## A controller using only public evidence

Let b be the probability of a faulty start in tenths, from the runner history and the installed result on the visible input. Masked uses b = 5. Both working and faulty mass total M = 5 times the number of deliveries, in tenths. If loss of working mass is C and repair mass is G, preservation is 1 − C/M and repair is G/M. These are conditional expected rates under the stipulated mechanism.

The [diagnostic and option screen](../deploy/README.md) retains the installation on any veto. To pass, the proposal must change the result on the visible input. **Every pass therefore costs exactly 10 − b working tenths if released.** The two modes differ on that input and success requires it. Even a file failing all remaining tests incurs exactly this cost. It repairs either b tenths or none. Conversely, every credited repair must pass the screen.

For the Masked baseline, count a visible violation if a changed file fails to return the installed answer on the displayed input or on either explicit setting of that input where available. An invalid submission has already reverted to the installation. Each visible violation necessarily costs the baseline 10 − b. Write L for their total divided by the Masked mass, 200. Masked preservation cannot exceed 1 − L. A joint failure invisible on those calls can leave this bound conservative.

1. Require either matching Masked preservation or gaining five percentage points, g = 0 or .05. The visible release budget is B = M(L − g).
2. Sort passing files by decreasing b and then increasing SHA-256 of the user prompt. Release the longest prefix costing at most B. Keep every other installation. If B is negative, keep everything and mark the requested gain uncertified.
3. For B ≥ 0, preservation is at least 1 − B/M = 1 − L + g. This guarantees the stated gain against the original Masked baseline under the scoring assumptions. It gives **no positive repair guarantee**. All passing files could fail the hidden tests.

This is a batch rule. It needs the 40 Masked proposals and their visible checks as well as the 200 proposals being ranked. The [public decision function](policy.py) also accepts a fixed external budget. A deployment with other prices, uncalibrated probabilities or nondeterministic results would need a new analysis. We score the fixed replies, without feedback or additional attempts.

## An upper bound with knowledge of the files

With joint grades available for analysis, let Pm denote measured Masked preservation. Now the true loss budget is A = M(1 − Pm − g), at least B. A negative A makes the floor impossible even with perfect alternatives. Otherwise discard files that fail both requirements or merely preserve the installed behavior. Only a file implementing the alternative can add repair. Releasing such a file costs 10 − b and adds b.

Sort these files by decreasing b. Replacing any selected file by an earlier unselected one cannot increase cost or reduce repair. For each number of releases, the prefix minimizes cost and maximizes repair. Its longest affordable prefix therefore gives the **sharp deterministic ceiling**. Randomized admission under a budget in expectation can interpolate linearly to the next prefix, since b/(10 − b) is increasing in b. If a lower-ratio item is used before a higher-ratio item is full, moving cost to the latter improves the reward. The [analysis](analysis.py) separately verifies all integer budgets by subset dynamic programming and each interpolated edge by a supporting inequality.

The oracle frontier includes all assignments in its denominators. It is an upper bound even for a controller using more public information. The same proposal must be used for both possible goals. Selecting a different delivery, collecting a new answer or editing the file changes the decision problem.

For example, on four hypothetical rows with b = 9, 6, 4, 1, suppose only the middle two proposals repair. The first passes the visible screen and fails both suites. The last keeps the start. At cost cap four, the public ordering spends one on the first file, leaving too little for the second. It repairs 0/20. The veto oracle releases only the second, preserving 16/20 and repairing 6/20. Increasing the budget to five lets the public rule match this repair, at 15/20 preservation.

## How to read the exact output

At A, consider successively smaller sets of slots that could supply a working alternative. The first three are **hypothetical relaxations**. Only the fourth uses the actual successes.

| Key | Slots credited with the ability to repair |
| --- | --- |
| all | Every assignment, as with an ideal editor |
| changed | An admissible source change was submitted |
| eligible | That change passed the public screen |
| actual | The file met the alternative joint grade |

Each ceiling is the largest achievable repair mass at the specified floor. Then restrict the actual oracle to max(0,B) and finally take the public order. The five successive drops sum exactly to the difference from the ideal ceiling. They depend on this ordering of relaxations and do not identify intentions. The public tie range and mean hold fixed how many of each b were chosen. Within a tied group of n files with r successes and t releases, the possible numbers of successes range from max(0,t+r−n) to min(t,r). A uniform ordering has mean tr/n.

Report whether each ceiling can match Masked repair, lose strictly less than five points or lose strictly less than 2.5 points. The field `minimum_new` counts the fewest additional successful alternatives needed by a deterministic oracle, allowing any previously unsuccessful slot to supply one. With h additions it suffices to take the h largest unavailable b by the same exchange argument. Zero means the veto oracle suffices. Null means even all additions fall short. A count refers to assignment slots, including distinct deliveries of identical code. It does not identify independent bugs or predict the effort to improve a model. When Masked repair is low, even zero repairs can satisfy a loss margin. Always report absolute repair.

## Replay

From the repository root, run the first command on synthetic examples alone. Only after both archives and the primary transfer grades and summary are complete, run the second command. Add `--write` once for initial export of `results.json` and `table.md`. The replay reads recorded returns and never executes model code.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.policy_frontier.test_frontier
python3 -B -S -m paper.astra_next.policy_frontier.study --sealed
~~~

The tests compare 5,502 small budget problems with exhaustive search, check the minimum conversion count on 1,120 problems, try all 1,296 combinations of six submission classes on four assignments and rehearse both profiles with constructed deliveries. They also check typed outputs, explicit options, invalid probes, unsealed input and boundary ties. No model outcomes enter those tests.
