# Internal AI review of the anonymous packet

Reviewed 13 December 2026. SHA-256 `2446170258f96460b83b42ccf4ea77b378ff48766ea5c875fe062d829916e5da`. I used only the extracted packet in a fresh temporary directory. I made no model calls. This is a computational and methodological review, with no independent human assessment, live service authentication, external source verification or fresh execution of model-generated files.

## Verdict

The narrow descriptive result survives. In the saved menu choices, three selected settings change which program they choose when the active log changes at fixed display. The fourth has little **net** change. A perfect endpoint contrast can come from a simple decision rule. There is no credible estimate here of an effect of effort or of safer independent editing. I would correct one artifact error before circulating this version. The human verification and declarations listed in the manuscript remain open.

## Reproduction and attempts to falsify

- The advertised `python3 -B -S -m paper.astra.replay` and `--full` passed on Python 3.14.7. Full replay also passed on Python 3.12. Each full run verified 111 hashes and passed 17 tests. The pilot recount uses cached execution receipts. Rerunning the same code on the same records can preserve an aggregation error.
- The eight frozen programs have six distinct undisplayed inputs each, all separate from their diagnostic input. I ran the fixture validator as well as the packaged replay. The 96 comparisons represent 24 task-input pairs, two programs and two target columns. Only 3, 3, 4 and 4 cases respectively distinguish the two contracts for Decimal, Textwrap, Statistics and ConfigParser. That suffices for the exact menu and gives no evidence about arbitrary replacements.
- The V1 screen produced 1,919 scorable responses and 20 settings with any score among 27 requested. Both requested GPT-6.2 Astra efforts also scored +100 points. Sol was one of several available comparisons. V1 reused visible logs and V2 followed outcome inspection. The four nonoverlapping time blocks and empty reported-model fields limit interpretation to the requested settings and recorded windows.
- Of 128 planned endpoint sets per setting, 18 keep both request and display. Matching on start and display retains 76 sets from 38 histories and changes 58 requests. Within retained histories this is a permutation of the same cell totals. The additional evidence lies in *which choices change*. For Luna low, 37 current versus 38 control changes among 76 pairs preclude reading near-zero D as individual stability. Restricting to all 32 histories eligible regardless of card still gives −6.25, +103.125, +98.4375 and +100 points in Table 2 order. This addresses card selection within that restricted population.
- I independently enumerated all 120 triples against the prompt logs. Each gives +100 points on all three matching rules. Full-schedule successes range from 414 to 566 with mean 494. The first triple gets 542, including 76 successes in each fair cell, where it **copies** only 56 times. The values of 56 in the sensitivity output are action counts. Clarifying the output field names would help readers verify this distinction.
- I also compared each triple's action on every assignment with the recorded action. Even the best-fitting triple agrees with Sol low on only 565/768 and Sol high on 565/768. The first triple agrees on 491 and 493 respectively. The ten-column rule with KEEP on ties agrees on 761 and 763. Thus the triple demonstrates a weakness of D. It gives a poor account of behavior across the whole schedule. The manuscript could include this quantitative distinction.

## Reproducible defect in the archived pilot summary

In `paper/astra/lab/score.py`, `report` indexes transitions by task and arm, omitting branch. In `posthoc_first_block.total` this reports 1 complete current pair and 0 complete other pairs. The branches sum to 2 and 2, both from B. Reversing the row order produces 0 and 0. Placing B last gives 2 and 2. The published branch-specific counts, Table 6 and V2 results survive. The combined transition fields in `lab/results.json` should be corrected or removed.

Run this from the extracted root to demonstrate the problem.

```python
import json
from paper.astra.lab.score import report

rows = json.load(open("paper/astra/lab/results.json"))["posthoc_first_block"]["rows"]
for sample in (rows, rows[::-1], sorted(rows, key=lambda x: x["branch"] == "B")):
    counts = report(sample)
    print(counts["current_complete"], counts["other_complete"])
```

Include branch in the transition key and reject duplicate endpoints. For each parser, assert that combined counts equal the sum across branches and survive row reversal. Regenerate the affected JSON and archive manifest, then replay the fresh ZIP. This is the smallest check that would clear my artifact objection.

## What would change the scientific assessment

For a mechanism test, freeze the literal dictionary and candidate triples before new responses. Swap labels and the active runner independently of task. Use paired 4/10 and 6/10 logs, preserving display and start, with the tested three positions held constant while the full majority flips. Counterbalance positions across pairs and measure producer identification separately. Systematic correct reversals on those conflicts would rule out the specified fixed shortcut. The current extremes cannot do that.

For a practical claim, require valid independent edits in both arms on held-out projects with matched history and neutral text, randomized order, hidden behavioral checks, and reported coverage. Require evidence for reduced regression and preserved repair under the prespecified margin. The pilot has zero jointly valid strict current pairs and cannot establish either benefit or absence of transfer.
