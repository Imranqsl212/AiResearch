# Checking explicit setting calls in round 2

**Human review is pending.** This supplement extends the [two-reader review](../human/README.md) at disclosure only. It leaves the blind forms and earlier materials intact. No judgments or endorsements are supplied. The blank [manifest](packets/manifest.json) pins the evidence and review procedure. A review performed later cannot certify prior approval.

## What each reader checks

The main form covers 10 displayed examples, 120 hidden defaults and 240 independent inputs. Those 240 already include 68 named calls. Eight of the ten projects also have a documented option. For each of these eight, the supplemental form takes the 13 original inputs and explicitly requests both settings. The resulting **208 additional calls** use distinct argument and keyword combinations within each project. Both implementations must honor each explicit choice. Confirm both expected returns separately. Combined coverage is 578 calls and 1,156 return labels per reader. The unit of inclusion stays the task.

| Underlying input | Inputs | Explicit calls | Labels per reader |
|---|---:|---:|---:|
| Displayed | 8 | 16 | 32 |
| Hidden | 96 | 192 | 384 |
| Total | 104 | 208 | 416 |

For 58 of the 104 underlying inputs, changing the default changes the return. The other 46 test shared behavior. The explicit checks can detect a change that ignores a caller’s choice. They cover only the tested arguments. Selected project tests and later failure probes are outside these forms.

## Verify the blank materials

Run from the repository or review root using the standard library and Python 3.11 or later.

~~~sh
python3 -B -S -m paper.astra_next.option_review.review --check
python3 -B -S -m unittest -q paper.astra_next.option_review.test_options
~~~

For an independent copy pass `--build NEW_DIRECTORY` instead of `--check`. The checker rebuilds both sets of blank packets. It reconstructs each of the 1,156 reference keys from the exact source wrapper and arguments and compares typed results with the pinned [reference execution receipts](../transfer/controls.json.gz). No model output, human return or execution of program text enters the blank check. The [grading definition](../transfer/checks.py) uses the same settings. A technical match does not settle plausibility or test adequacy.

## Private workflow for the combined review

1. Use the main protocol’s two independent readers, incident handling and blind round unchanged. Keep all returns, receipts, and adjudication in a fresh private directory outside any release. Seal both blind forms before providing any source, test label or option sheet.
2. Give each person the main audit folder and only their matching [r1](packets/audit/r1/) or [r2](packets/audit/r2/) supplement. The [reader guide](guide.md) explains the rows. Keep the key private. Each person works through three forms before comparison, independently of the other. Store the extra returns in `audit/r1-options.csv` and `audit/r2-options.csv` in the same private directory as the main audit returns.
3. Seal the main audit with its original command. Use this supplement for sealing the extra returns and for **both** remaining combined commands. The main package’s standalone comparison omits these calls. Preserve each receipt independently when created. A receipt binds exact file bytes and the previous receipt. It cannot prove independent judgment, identity, or actual timing.
4. After comparison, apply the main protocol’s disposition rules to every row in the combined `decisions.csv`. Record evidence before summarizing. For example, `O.H03.1.0` concerns H03 with the setting from side 1 tested on side 0 in original corpus order. Restore both dimensions using the coordinator’s [key](../human/packets/key.csv). Each no or unsure blocks retention even when both readers agree. Keep unresolved items excluded. Revision needs new materials and a fresh review.

The following commands apply at separate milestones. Set `private` to the directory holding the two readers’ actual returns. The comparison requires all three receipts. No command replaces an existing lock, comparison or summary.

~~~sh
python3 -I -B -S paper/astra_next/human/review.py --seal-blind "$private"
python3 -I -B -S paper/astra_next/human/review.py --seal-audit "$private"
python3 -B -S -m paper.astra_next.option_review.review --seal-options "$private"
python3 -B -S -m paper.astra_next.option_review.review --compare "$private"
python3 -B -S -m paper.astra_next.option_review.review --summarize "$private"
~~~

In the combined private `summary.json`, `before_resolution.override_labels` counts 416 paired judgments. `paired_calls.overrides` counts 208 calls. Agreement on a call requires identical judgments on both sides. A joint pass requires all four judgments to be affirmative. Review source citations, notes, independent work and any incidents manually before drawing conclusions.
