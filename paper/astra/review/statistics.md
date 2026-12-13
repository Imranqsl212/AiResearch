# Internal AI review of statistical evidence

**Verdict — major revision for a descriptive study.** I reproduced the reported counts. The strongest reason to reject a broader claim is that the planned primary measure can change dramatically with little change in selected programs, and the informative comparison at fixed display is retrospective. No critical arithmetic error surfaced. All paths refer to the extracted anonymous ZIP.

## Critical for causal or practical claims

- **What reversed?** In `paper/astra/stat.json` under `planned.movements`, Sol low changes following on 128/128 current pairs but changes programs on just 18/128. The producer changes on 110/128. This accounts for much of the discrepancy. It cannot explain the 76/76 actual program changes for Sol low in `producer_rematch.movements` at the same start and display, versus 3/76 under the control. The comparison is persuasive for behavior. The request changes in 58/76 sets. Only nine histories support the same request and display, all with an atypical draw against the request. A claim of better outcomes for the same caller would fail.
- **Effort and selection.** The most suspect inferential reading is the +96.1 pp interaction in Table 5 as a causal effect of effort. V1 singled out Luna low among 20 settings with scores. Seven others had no scores. V2 reuses the same APIs, and each setting occupies a separate time window, with the two Luna runs at opposite ends (`supplement.md`, S1–S2). History resampling cannot separate an effort effect from unrestricted time effects or include the screen's selection uncertainty. Keep the present caveats. An effort claim requires randomized interleaving within repeated blocks.

## Major for statistical interpretation

- **Most suspect precision.** Table 2's Sol high interval [+100, +100] is mechanically correct. All 38 history contrasts equal +100. Resampling the observed histories cannot generate a failure. Label these as conditional bootstrap percentiles and present the history counts beside them. Luna low's near-zero mean also conceals 37/76 current program changes and 38/76 controls. It gives no equivalence result. See `paper/astra/stat.py` functions `bootstrap` and `movements`.
- **Independent sensitivity check.** I joined `analysis/runner_history_panel_20261208_v2/{plan.json,responses.jsonl}` by ID, decoded KEEP/SWITCH, intersected (start, producer) keys within each API and replicate across the four endpoints, then averaged the two contrasts per retained history. The following are percentage points. The same-start subset is eligible for every possible card, so it avoids conditioning on the particular card drawn.

| Weighting or restriction | Luna low | Luna high | Sol low | Sol high |
| --- | ---: | ---: | ---: | ---: |
| All 38 histories equally | −1.32 | 100.00 | 98.68 | 100.00 |
| Four APIs equally | −2.24 | 101.18 | 98.86 | 100.00 |
| 32 same-start histories | −6.25 | 103.13 | 98.44 | 100.00 |
| Six different-start histories | 25.00 | 83.33 | 100.00 | 100.00 |

The subset result strengthens the behavioral reading. I would add it as an explicitly exploratory sensitivity. The history is the repeated unit. There is one CPython project, so no estimate of between-project variance. The 3,072 calls include repeated prompts and shared draws.

- **Removal checks.** Drop Sol high, the largest planned D, and Textwrap, the strongest remaining planned API for Luna high. The original contrasts become +1.0, +95.8, +96.9 for Luna low, Luna high, Sol low. The corresponding fixed-display estimates are −1.7, +94.8, +98.3. Dropping Sol low instead, the realized accuracy leader, leaves Luna high and Sol high. Dropping Statistics, Luna low's strongest API, gives −9.4 planned and −13.0 rematched for that setting. See `stat.json` under each method's `conditional_bootstrap.omit_*`. Remove all retrospective contrasts and the planned V2 comparison remains a following result. Direct fixed-display support then rests on the small original Astra and migration panels. V2 itself was targeted after screening, per its `protocol.md`.
- **Deployment and KEEP.** A fair-deck KEEP preference accounts for apparent stability. Sol low's two midpoint disagreements compare with 1.98 predicted from the marginal rates. Always keeping cannot reverse a fixed start. The 499/768 versus 494/768 advantage over majority disappears on the deck score, both 63.33%. C1 had zero agreements in 64 histories. Under independent uniform draws the probability of this particular event is 0.9 to the 64th power, about 0.00118. This retrospective observation motivates reporting both scores. The seed-based card checks in `audit.py` passed.
- **Closest work and shortcut.** From `paper/astra/related/README.md`, Zhang, Jiang and Lu [6] already exchange source histories. Pu et al. [5] use example selection to rank programs. Here a single truthful execution has a selected producer, and the sealed target enables repair and preservation scores. Four literal output mappings plus a counter suffice. Reading the programs is unnecessary for that rule. These observations cannot establish whether models read the code.

## Smallest verdict-changing test

For evidence beyond counting, freeze mirrored A/B choices with identical start, display and log within each pair. At q = 0.6 and display A, changing the prior for A from 0.5 to 0.2 shifts its posterior from 0.6 to 3/11. Equal-cost choices should reverse. Majority stays with A. With a guaranteed perfect answer in the second case, ASK should win at cost 0.1 and lose at 0.4. Interleave conditions and prespecify valid-response coverage and paired scoring. A consistent reversal in both label directions would change my view on simple counting. It would still leave independent editing open. Table 6 has zero valid strict file responses and no jointly valid current pair. First-fence extraction yielding 6/12 correct is exploratory. A practical claim needs a validated file interface, unseen projects and a neutral control with paired repair and preservation.

## Minor for replication

From a fresh extraction I ran `python3 -B -S -m paper.astra.replay --full` with Python 3.14.7. All 100 archive hashes and 11 tests passed. This reproduces reported tables and saved receipts. It cannot verify service identity, recover overwritten attempts, rerun the original service, or rebuild the historical environment. The original protocol's generator command is outside the ZIP. Point readers first to the root README for the supported recount.
