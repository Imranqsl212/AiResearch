# Independent check of decision costs

The [protocol](../forecast_value/PROTOCOL.md) fixes a hypothetical controller with a perfect switch. Its cost difference, KEEP minus SWITCH, is $b-t$ at fault probability $b$. The rule switches for $f>t$. Integrating over $[0,f)$ and $[f,1]$ gives twice the area as $(1-b)f^2+b(1-f)^2$. At $f=b$ this is $b(1-b)$. Complementing both probabilities preserves the score. An invalid forecast replayed as KEEP has loss $b$, whereas the forecast study's penalty is 1.

This describes a threshold policy. A direct One response came from another call with a different instruction. Its disagreement with the policy cannot establish what probability the model used. Neither geometric length nor the integrated score specifies a distribution of user costs.

## Check before collection closes

These commands inspect frozen prompts and run synthetic tests only.

```sh
python3 -I -B -S paper/astra_next/price_audit/audit.py
python3 -I -B -S paper/astra_next/price_audit/test_price.py -q
```

Each profile has 200 Raw and Count pairs and 400 matching One prompts after removing the equal-cost sentence. The verifier reconstructs the label permutation from the public contracts, checks the installed source and diagnostic output, then recounts matches in the active runner's two rows.

## Compare only after all four waves seal

The caller supplies four complete results from the repository's receipt validator. The audit has no event reader. Run from the repository root after sealing.

```python
import json
from paper.astra_next import record
from paper.astra_next.price_audit.audit import PINS, audit

sealed = {w: record.finished(record.RUNS / w) for w in PINS}
result = audit(sealed)
print(json.dumps(result, default=str, sort_keys=True))
```

- Profiles `g` and `t` have `pooled` and `projects` reports. Each weights admitted pairs equally. `balanced_common` averages curves across nonempty projects before computing signs.
- `own` gives each forecast's valid support, total expected Brier in hundredths, mean and penalized mean. `common` requires both forecasts. `fallback` retains all assignments. A support of size zero has only `n`.
- Each `curves` vector has ten pairs of endpoint costs, left included and right approached, then the actual cost at one. Index 10 is equal price. `gap` subtracts Count from Raw. `length` gives winning lengths by view and ties. `at_right` records each knot or interior crossing, the winner there and the winner just to its right.
- In `equal`, `table` rows are missing, below half, tied and above half. Columns are missing, KEEP and SWITCH for One. `valid_disagree` counts decisive disagreements, tied disagreements under KEEP and tied disagreements under SWITCH. `replay_disagree` counts all disagreements under the two tie rules with missing decisions kept.
- `strict`, `switch_tie`, `direct` and `direct_valid` give working, faulty, regressed and missed mass in tenths, then mean equal-price cost. Only `direct_valid` excludes unusable One responses. A missing delivery here means an unusable answer in a complete roster. Unsealed collections have no estimates.
