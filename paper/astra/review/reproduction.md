# Internal AI review of reproducibility

**Verdict.** The recorded selection contrasts reproduce. I would request major revision for a software engineering claim. The strongest rejection reason is the gap between choosing one of two named programs and demonstrating a behavioral benefit in an independent edit. The packet also omits a check needed to verify the claimed hidden behavior of the two choices.

## What I ran

I extracted only the supplied anonymous ZIP into a fresh temporary directory. Its SHA-256 was `5576ddd7bd28225323da35283557be4b2480ad880d5f2752a063a46f982d7d0c`. Paths below are relative to that extraction. I ran the following at the root with CPython 3.12.2 and 3.14.7.

```sh
python3 -B -S -m paper.astra.replay
python3 -B -S -m paper.astra.replay --full
```

Both commands exited zero on both interpreters. Each verified 100 archive hashes. Each full run passed 11 tests. I separately ran `python3 -B -S -m unittest paper.astra.corpus.test_controls` on 3.14.7 and all three tests passed. No new model calls, historical binary rebuilds or generated file executions were involved.

**Critical.** I found no failure of the advertised offline recount. This verifies consistency with saved records. It cannot establish server identity, authenticate a prior freeze or independently repeat collection.

## Major findings

**The hidden grade cannot be replayed from the packet.** Compare `analysis/runner_history_panel_20261208_v2/protocol.md` under Outcomes with `paper/astra/audit.py` in `panel`. The protocol specifies six undisplayed inputs. The recount compares the chosen letter with the target. The diagnostic reconstruction checks the single visible example. Of ten sources in the V2 `freeze.json`, only the protocol is present. The missing files include `experiments/runner_history_tasks.py`. This matters most for Table 4. Its interpretation as hidden behavior assumes that each target uniquely identifies the passing program. The underlying choice counts are auditable.

**Smallest artifact check that would change my verdict.** Include the frozen four-task fixtures, expected results for both modes and the two reference implementations bound to prompt text. Verify all 4 × 2 × 2 × 6 comparisons offline and show that the resulting pass matrix yields the same repair and preservation totals as letter equality. Include a negative test that exchanges a target's expected outputs. This would close the grading gap without repeating collection.

**The most suspect number is the apparent certainty of Sol high's +100.0 [100.0, 100.0] in Table 2.** The point estimate replicates. Resampling the retained 38 histories within the same strata cannot create variation absent there. It gives no precision guarantee on new tasks. The V1 screen selected an unusual Luna split and a stable comparator. The four disjoint time windows in `paper/astra/supplement.md` S2 make unrestricted block effects indistinguishable from configuration effects. A causal effort claim would require interleaving within time blocks.

**The shortcut remains competitive.** The nearest design in the packet is Zhang et al. [6] on swaps of source histories, alongside Pu et al. [5] on ranking programs by how examples were chosen. See `paper/astra/related/README.md`. The distinctive feature here is a single true execution with an irrelevant runner control. A literal output dictionary such as `OUTPUT` in `paper/astra/stat.py` plus a match counter suffices. Reading the code is unnecessary for that policy. KEEP can explain strong preservation and midpoint stability. It cannot explain systematic switching at a fixed start and display.

**Smallest behavioral check.** On fresh counterbalanced tasks, pair the same display and history with code, an explicit mapping without code, and an unrestricted file. Include a matched neutral history and validate response transport before collection. At prior 0.2 and agreement 0.6 an A display gives posterior 3/11, so majority and equal-loss choice disagree. A guaranteed answer costing 0.10 versus 0.40 then separates ASK from immediate choice. Test both starts and grade executable behavior. The existing pilot has zero jointly valid current pairs under strict parsing and two after retrospective first-block extraction. Neither can settle transfer or a priced question's value.

## Independent recount and exclusions

I joined V2 `plan.json` to `responses.jsonl` by ID without importing study code. I decoded KEEP and SWITCH against the start, counted equality to the producer, then formed C9 minus C1 minus O9 plus O1 on complete groups keyed by setting, API, replicate, start and the fields below. Values are percentage points.

| Additional fields | Sets per setting | Luna low | Luna high | Sol low | Sol high |
|---|---:|---:|---:|---:|---:|
| Request | 128 | 0.00 | 99.22 | 97.66 | 100.78 |
| Request and producer | 18 | 16.67 | 100.00 | 100.00 | 100.00 |
| Producer | 76 | −1.32 | 100.00 | 98.68 | 100.00 |
| Producer, equal API weights | 76 | −2.24 | 101.18 | 98.86 | 100.00 |

The changing display explains why Sol low changed its selected program in only 18/128 planned current pairs. With display fixed, it changed in 76/76 current and 3/76 control pairs. The request changed in 58/76 current pairs. The remaining 18 fixed-both pairs share nine histories. The full sample has 64 histories, four APIs, one project. Equal API weights preserve the descriptive pattern. Project-level replication cannot be estimated.

Dropping Sol high, the largest planned D, and Textwrap, the largest mean planned D among the three responders, leaves planned estimates of +1.0, +95.8 and +96.9 for Luna low, Luna high and Sol low. The corresponding rematched results are −1.7, +94.8 and +98.3 on 58 sets. Dropping the realized accuracy leader Sol low instead also leaves two large planned contrasts. Excluding retrospective contrasts removes the V2 fixed-display results. Even V2's planned key was chosen in a targeted follow-up. The small December 1 panels remain descriptive evidence for fixed displays.

## Minor findings

The README says the tables command prints all source tables. In `paper/astra/tables.py` it writes both Markdown files and prints only matching and clock. Table 6 and S3 are literal in the source templates. The replay checks template agreement, while those two tables still require a separate comparison to regenerated data. The PDF files are hashed, with no rendering check. Clarify these limits and include `paper.astra.corpus.test_controls` in the full test invocation.
