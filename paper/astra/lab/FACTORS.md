# Offline factorial experiment

`factorial.py` builds two private evaluator schedules, checks prompt invariants, integrates synthetic decision policies and scores registered paired patch outcomes. It reads the authored cases and renderer from `corpus.py` and `trials.py`. It neither contacts a model nor reads any earlier session. The full sensitivity grid is an offline enumeration. The six adapter tasks are development cases from four library families, with three using CPython. They provide no independent confirmation of project transfer.

## Reproduce

Run from the repository root with the standard library.

```bash
python3 -B -S -m unittest paper.astra.lab.test_factorial
python3 -B -S -m paper.astra.lab.factorial --check
```

Omitting `--check` regenerates `factorial.json`. It records source hashes, the seed, schedule SHA256 digests, counts of distinct prompts, invariant checks and exact policy expectations. The checksum covers canonical compact JSON with sorted keys and one LF after every assignment in delivery order. Use the same Python version when validating a locally frozen manifest. The host renderer uses seeded Python shuffles.

## Assignment designs

| Design | Initial assignments | Unique prompt bytes | Sealed target pairs | Largest block | Possible ASK replies |
|---|---:|---:|---:|---:|---:|
| B, current and neutral | 480 | 144 | 240 | 16 | 0 |
| Full diagnostic grid | 145,920 | 57,600 | 69,120 | 16 | 36,480 |

The two schedules serve different purposes. The first implements the 80-call design per task in [the registration draft](../design/PREREGISTRATION.md), using one presentation for each task. The second crosses six tasks, four branches, sixteen presentation patterns, two starts, two producers, five displayed rates and all eight original arms. Both sealed targets receive fresh independent assignments, yielding 122,880 base rows. A separate authority contrast adds 15,360 observer and 7,680 binding rows. Binding requirements always designate the displayed producer, so the other target is a structural impossibility. No such cell is scored as missing.

A displays both programs. N explicitly maps labels to outputs without code. B shows the installed adapter and permits replacement or KEEP. C adds one priced question to A. The adapters are small, single-file tasks. A future project-tree evaluation requires separate audited project inputs, independent tests, a frozen roster and a separate authorized collector. Generated patch text never enters this scorer.

Each h from 0 through 15 controls four binary choices through its bits, in order from least significant. They swap labels, reverse runner names, select the active runner position and reverse program order. Each task in the full grid receives all 16 combinations. The renderer also regenerates the shuffled requests and card positions when h changes. Consequently a difference across h alone cannot isolate an order effect. The primary schedule rotates a seeded sequence of presentations across tasks, flipping labels, runner name and program placement within successive task pairs. Only the full grid balances all interactions.

Blocks are shuffled before any outcome is available. Each fixes task, branch, presentation, rate and arm pair. Within the block, shuffle all eight start–producer–target combinations and place the two arms adjacently with four pairs in each direction. The authority comparison omits four impossible binding cells. This gives 7,680 full blocks and 1,920 shorter blocks. Order balance applies to complete 16-row blocks. The primary schedule has thirty 16-row blocks. All randomization treats sealed targets as design indices, never as data for selecting a response.

## Information and action

| Arm | Visible change | Probability that producer matches target in scoring |
|---|---|---|
| current | Active runner's log varies | q/10 |
| other | Unrelated runner's log varies | .5 |
| neutral | Administrative padding of matching byte length | q/10, hidden from the agent |
| absent | Log removed | q/10, hidden from the agent |
| permuted | Both paired histories reversed within runner | q/10 |
| explicit | Probability stated directly | q/10 |
| sample | Independent runs and a uniform prior | (q+1)/12 |
| stale | Both sources reset after calibration | .5 |
| observer | Same execution, explicitly observational | q/10 |
| binding | Same execution, now mandated by the client | 1 |

Here q is the integer number of agreements in {1,4,5,6,9}. With an equal mixture of rates, neutral and absent agents see effective agreement .5. Scoring keeps the same latent q as the matched informative counterpart. This schedule enumerates targets and weights them explicitly. It does not use the smaller pilot's single sampled target. The sample arm uses posterior predictive weights conditional on the displayed counts. The balanced presentation strings are constructed examples, not draws from a measured process. The authority comparison varies a separate matched-byte instruction. Neutral padding controls byte count only. Token count, readability and rhetorical force can still differ.

The first-turn input is **only** `visible(row)`. Keep the entire manifest, sequence numbers, trial IDs, selection seed, test fixtures and file paths outside the session. Public deterministic names do not provide secrecy. The test suite masks one designated executed row at a time and checks that all other bytes stay fixed. It checks 15,360 active and unrelated comparisons, 1,536 midpoint and neutral-length comparisons, label reversal, equal-length authority statements, paired ordering and first-turn equality across all target twins. No prompt field asks for a numeric confidence estimate. Conditional on a valid ASK, `followup` uses a common seeded availability draw across paired conditions. Only an available answer reveals the client's label. The receipt must match the precise reply prompt. No second ASK is accepted.

## Policy checks

The synthetic comparison integrates all target and producer combinations at fixed start and rate. With prior p for label A, assign each combination the prior of its target times the arm's agreement probability for a match, or its complement otherwise. Label assignment follows h. Presentation is fixed for analytical comparisons because an ideal decision maker identifies the producer exactly. This is a two-action benchmark with error-free implementation, including for the interpretation of branch B. It cannot measure generated patch quality.

The immediate rule minimizes expected miss versus regression loss. The count heuristic ignores the prior, prices, authority and stale-history reset. All immediate rules keep a tie. A perfect available reply removes residual error. Ask if availability times avoidable expected loss exceeds the fee. The matched random rule asks independently at the threshold rule's weighted frequency. This matches expected query cost, with no promise of exact finite-run equality. `brier_before_ask` scores the policy's probability for physical implementation zero against its binary target. Deterministic KEEP, copy and invert baselines place all probability on their choice. No model confidence is inferred from an action.

At equal priors, unit losses, availability .8 and cost .2, the active-log threshold rule has loss .212 and query frequency .6. Budget-matched random asking has loss .276. Always asking gives .26 and never asking with optimal immediate choice gives .30. The immediate forecast has Brier score .182. Under binding authority its loss is zero. At q=6 with A displayed and installed and prior .2, the posterior for A is 3/11. The immediate decision switches while raw majority keeps. A regression price of three reverses that choice. The saved sensitivity runs also cover prior .8, costly missed changes, unavailable answers and expensive questions. [Decision theory and independent simulation](../design/DECISIONS.md) give the derivation.

## Private manifest and scoring interface

```bash
python3 -B -S -m paper.astra.lab.factorial --manifest primary > private-plan.jsonl
python3 -B -S -m paper.astra.lab.factorial --score-primary < receipts.jsonl
python3 -B -S -m paper.astra.lab.factorial --score-primary --registry frozen.jsonl --sha256 "$REGISTERED_SHA256" < receipts.jsonl
```

Use `--manifest expanded` only for the diagnostic schedule. Protect both files from model sessions. No command above launches a collection. The external roster interface accepts the same primary schema with new task and project identifiers, a complete 80-row matrix per task, frozen prompt hashes, one presentation per task, unit losses and equal target priors. Obtain the canonical SHA256 from a prior independent freeze. Checking a hash cannot establish the date of commitment, isolation, project eligibility or the correctness of a private grader.

Use one receipt per assignment after reconciling attempts. Each receipt contains `trial_id`, `prompt_sha256`, and `status`. An `ok` B receipt requires Boolean `passed` from isolated behavioral grading. An applied patch that cannot build receives false. `invalid` and `abstain` require that no edit was deployed, so the installed code determines the outcome. `missing`, `infrastructure`, `unstarted` and absent receipts remain unresolved. A separate single-row `grade` interface validates A, N and C actions and checks `reply_sha256` and `final` after an ASK. The primary CLI accepts only B. Duplicate identifiers, incompatible assignments, changed prompts and bad roster hashes fail validation.

Raw counts accompany observed paired changes in preservation and repair. Preservation gain equals regression reduction. In each task and start class the denominator for complete data is ten weighted units per arm, comprising two starts and five rates. Each matching producer gets weight q/10 and the other gets its complement. Average within project and then equally across projects. The score also returns task-weighted means, an unweighted-cell comparison, project omission estimates and t intervals where defined. A missing pair is removed from the observed estimate with within-task renormalization. Empty tasks make that estimate unavailable. Adverse completion treats missing informative outcomes as failures and missing controls as successes. Favorable completion reverses these assignments. These are descriptive scoring tools. A confirmatory decision still requires the independent pilot, sample-size gate, registered eligibility checks, project-level sensitivity analyses and both components of the predeclared joint criterion.

## Post-review shortcut challenge

Run `python3 -B -S -m paper.astra.lab.conflicts --check`. For every one of 120 triples, the generator retains that triple and changes exactly two other execution letters. The ten-column action conditional on deciding now flips between agreement rates 4/10 and 6/10. A rule restricted to those fixed columns must choose the same action. The check covers six adapters, four formats, two starts, two producers and all triples, totaling 11,520 pairs. For C, ASK can dominate both immediate choices. The generated pairs are inputs only. This grid is separate from the main matrix and has zero model calls. Freeze tested triples before fresh collection. Vary orders separately and record any reuse of identical prompts. Evaluation of a three-column shortcut concerns the specified triple. Other partial-reading rules may still pass.
