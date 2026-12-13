# Internal AI review from a software engineering perspective

**Verdict — major revision for a measurement paper.** I would reject a claim of improved software repair. The abstract and conclusion already limit the empirical claim appropriately. The strongest contribution is showing exactly when a change in producer following corresponds to a different installed program.

## Critical for a repair claim

**The winning behavior can bypass both the programs and the statement naming today's runner.** I joined `analysis/runner_history_panel_20261208_v2/{plan.json,responses.jsonl}` by ID and tested an intentionally task-specific rule. Parse the literal after “Its actual output was”. Select Jade for the numbers 2 and 3 or the two string lists, and Mica otherwise. Assign A to 2, the split word, “iris bins” and the quartiles starting at 2. Assign B to the other four literals. Count matches in the selected log, copy above five, invert below five and retain the installed label on ties. Compare this action with the recorded response.

| Setting | Same action out of 768 | Disagreements at 1, 5, 9 active matches |
| --- | ---: | --- |
| Luna low | 432 | 65, 213, 58 |
| Luna high | 736 | 3, 27, 2 |
| Sol low | 761 | 0, 7, 0 |
| Sol high | 763 | 0, 5, 0 |

The rule scores 494/768. Both Sol configurations agree on all 256 informative assignments. Sol low's apparent advantage of five correct deployments comes entirely from seven tie decisions. This retrospective construction establishes observational ambiguity. It gives no evidence that the models used this shortcut. The fixed runner and candidate order within each API make the ambiguity avoidable in a new design.

**Smallest verdict-changing check.** On fresh tasks from independent projects, freeze one setting and the file parser after a separate feasibility check. Randomly swap which runner is active and which program each label denotes within task, retaining the literal output. Cross both starts with both producers. Pair the informative and matched neutral conditions on identical hidden requests, interleave calls and score executable replacement files against independent hidden cases. Report invalids and unresolved pairs. A positive fixed-display effect on executed behavior at adequate coverage would change my view of transfer. A practical benefit additionally requires fewer regressions and repair within a justified margin across projects. The planned B comparison in `paper/astra/lab/FACTORS.md` is a useful starting point. Its generated assignments are design checks.

## Major concerns

**Most suspect number — the apparent +100.0 pp equivalence in Table 2.** In `paper/astra/stat.json`, inspect `producer_rematch.movements`. Luna high changes the installed program on 72/76 current and 14/76 control pairs. The control's net movement is −4, bringing D to 100. Sol high changes on 76/76 and 0/76 respectively. The same D hides different responsiveness. Report gross changes alongside net direction. The degenerate Sol high interval describes conditional resampling only.

The display changes on 110/128 planned pairs. Sol low changes its program on just 18/128 despite 128 changes in following. Display changes cannot explain the 18/18 current reversals and 0/18 control reversals for each Sol setting when both request and display stay fixed. Those 18 sets share nine histories, all with an incorrect producer at both extremes. The broader rematch changes request in 58/76 sets. It also overrepresents same-start histories. As `stat.py::selection` verifies, reordering assignments within a retained history preserves the cell sums. The rematch adds information about *which* actions reverse, while its aggregate D simply restricts the original estimate to retained histories.

**KEEP and unit of analysis.** Constant KEEP preserves 384/384 and repairs 0/384. Sol low's two midpoint disagreements are close to the 1.98 expected from its margins. KEEP cannot explain fixed-start reversals. Luna low's small net rematched D coexists with 37 current and 38 control changes. Use 64 planned histories, 38 rematched or nine doubly fixed, then four APIs and one project for transfer. The 3,072 decisions and extra test inputs do not supply that many independent replications.

**Selection, timing and deletion checks.** V1 selected an unusual Luna gap and a stable comparator. V2 used disjoint time windows with no returned model identifiers (`supplement.md`, S1–S2). A saturated block adjustment absorbs setting. A causal effort effect is unidentified. Drop Sol high, the largest planned D, and Luna high and Sol low retain +99.2 and +97.7 pp. Drop Sol low instead as best by realized correctness and Sol high and Luna high remain. Textwrap has the largest single planned task contrast, +109.4 for Luna high. Removing it leaves +1.0, +95.8, +96.9 and +101.0 in table order. Removing Statistics, Luna low's strongest task, gives −9.4 for that setting (S3). Removing all retrospective contrasts leaves the protocol-defined V2 following metric on selected configurations. Removing the post-hoc targeted panel itself leaves the small original Astra and pandas fixed-display comparisons, 16 and four pairs. Neither supports broad repair claims.

**Free edits, priors and clarification.** The pilot has zero valid strict file replies in 12 and no jointly valid current pair in any format. First-fence extraction gets 6/12 correct versus 9/12 for KEEP. The two ASK follow-ups both abandon correct starts. The pilot uses another model and cannot resolve the main mechanism. At prior 0.2, agreement 0.6 and A displayed, posterior 3/11 favors B while majority chooses A. With unit losses and a guaranteed perfect answer, ASK at 0.1 and act at 0.4. Mirror labels and vary these prices on otherwise identical prompts to discriminate policies. The simulations in `lab/FACTORS.md` do not establish model behavior.

**Closest competing work.** In the packet's `paper/astra/related/README.md`, Jinchang Zhang et al. already exchange source histories, Pu et al. rank programs using example selection, and Gloaguen et al. examine edits on resolved tasks. The distinction worth defending is the pairing audit for one truthful execution with a separate nonexecuting source and two behavioral outcomes. I assessed these comparisons from the supplied material only.

## Minor reproducibility clarification

In a fresh extraction, `python3 -B -S -m paper.astra.replay --full` on Python 3.14.7 exited successfully, verifying 100 hashes and passing 11 tests. It reproduced the three sets of contrasts. This is a successful offline recount. The ZIP omits original experiment scripts referenced in the V2 protocol, the full checkout's binding checker and historical environments. File outcomes rely on cached execution receipts. Distinguish the available recount from regeneration of original calls, hidden grading and server identity verification in the availability statement.
