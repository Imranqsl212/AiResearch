# How to read the combined results

The 22 CSV tables are UTF-8 with one header row. Read IDs as strings and join on `id` or `model` using profiles.csv. Model IDs beginning with a or c indicate the Qwen2.5 and Qwen2.5-Coder series. The original Qwen2.5-Coder 1.5B profile is q. A profile is a particular configuration. Model tags are for readability. Check the recorded digests before comparing runs. Empty entries can indicate undefined ratios or fields absent from that type of record.

The study counts answers, including invalid ones. Repeated questions, masks, controls, alternative displays and overlapping analyses all appear. Do not sum outcomes across files to obtain a number of independent tests. The reference total of 535,505 is obtained by summing received in coverage.csv once.

## Files

| Tables | Unit and interpretation |
| --- | --- |
| profiles, coverage | One profile or one collection lane. Missing means never attempted. Valid means the requested standalone format with normal termination. Original receipts are identified in S1. The archive field for new lanes gives the receipt digest. |
| release | One row per profile. Keep and change are out of 120 each. Inference is out of 240. Gap is a count and gap_fraction estimates are proportions. A named response is easier to copy than to derive from a literal. Patterns count sites out of 60. Absent pattern columns in a row indicate zero. |
| transfer | Standard-library test. Direct controls are out of 96 per target. The raw and provided decision counts are out of 384. Changes compare the same prompts across conditions. Loss and loss reduction are proportions. Positive reduction favors assistance. |
| files, files_by_package | Code and table controls and the partition of 64 matched file-selection blocks. Model values are expected output losses as proportions on fresh inputs. Both and neither refer to success on all four choices under a presentation. |
| aid, aid_sites | Strong evidence. In aid the default unit is a block of four and item_ refers to matched decisions. In aid_sites the default is a decision and block_ refers to blocks. Each site supplies 16 decisions and four blocks. Positive changes favor the posterior display. Targets 0 and 1 index the physical alternatives before relabeling. |
| hit_transitions | Full 5 × 5 cross-tabulation per profile. Each block is classified by the number of correct answers with numerical and posterior displays. |
| namespace_signs | Exploratory conditional sign tests of namespace net change in perfect blocks. Ties are excluded. Entries with testable=False contribute 1 to the 15-comparison Holm adjustment only. |
| strength, strength_pairs | Counts by evidence type and strength and paired block contrasts. The stronger rate is 9 or 6 out of ten. Its complement defines the other rate. |
| order, order_profiles | Seven one-factor contrasts per profile. Physical change is desirable only for changes of rate or displayed setting. Consistency alone does not guarantee correctness. |
| both_orders, information, information_pairs, row_order | Eight-choice contrasts across row orders, four-choice blocks, paired contrasts and decisions that change when the probability rows move. Conditions beginning aid_ reuse earlier observations. |
| schema | Same prompt and cap with and without a decoding grammar. Positive differences favor the unconstrained version. |
| format | One row per profile, form, arm and scoring rule. Use form=all for the entire arm. Other rows subdivide the same observations. Accuracy and valid_accuracy are proportions. Only evidence items contribute to four-choice blocks. |
| format_assigned, format_matched | The first file retains all assigned cells. The second gives strict contrasts on jointly observed pairs and, separately, complete triplets. n is the intersection, n_plan is the roster within the selected subset. For overall completion bounds use subset=pairs. Triplet-only bounds apply just to observed triplets. Wrong-to-right fields refer to decision correctness, even on validity rows. |
| verified.json | Complete follow-up scores, by-site effects, procedure parameters, response transitions and ancillary task summaries. The initial study has its own results/summary.json in S1. |

## Conventions

Net changes are counts. A suffix of _pp means percentage points. A suffix of _pct means percent. Positive changes favor the second condition except for reductions, which are baseline loss minus assisted loss. Gained and lost refer to discordant pairs. Correctness transitions may include valid and invalid answers. The stricter wrong_to_right and right_to_wrong fields require a usable wrong choice. Conditional accuracy excludes unusable answers and can have a different denominator across arms.

Use the commands in REPLAY.md in S2. The expected output is verified.json and the 22 CSV files. Compare their contents against S4. The original S1 analysis and tests are verified separately. No generated response needs to be executed.
