# Round 1 · What would a client ask for?

Work through all 14 items independently, in order. Each gives two possible requirements for one JavaScript function. The caller supplies a single JSON value and awaits a JSON value in return. Either, both or neither requirement may be credible.

Use only this folder. Avoid lookups, other study materials, other readers and model assistance. If you have already seen study materials or findings, stop and inform the coordinator privately. Recognizing an API from ordinary work is fine.

Fill a copy of the CSV. Import all columns as UTF-8 text. Keep the headings, item codes and row order, and return the copy privately without identifying details. Begin free text with words. Use `yes`, `no` or `unsure` for categorical answers.

1. Enter `no` in `exposed` if you meet the independence conditions. Record ordinary recognition in `recognize`.
2. Score `plausibility_x` and `plausibility_y` separately using the scale below. For `explicit_x` and `explicit_y`, does the wording state the requested behavior clearly enough to implement the distinction without guessing a material rule?
3. In each `rationale`, describe a concrete use or explain why one is hard to find. Identify any ambiguity or assumption that affects your answer.
4. Can a valid input distinguish X and Y? In `distinct`, answer for the pair. If yes, give that input in `call_or_reason` and the two different predicted outputs in the corresponding fields. Use JSON with visible escapes for whitespace. Otherwise explain the obstacle and leave the predictions empty.

| Score | Plausibility |
|---|---|
| 1 | Inconsistent or no credible use comes to mind. |
| 2 | Feasible only with a contrived use or major unstated assumption. |
| 3 | A realistic application could reasonably require this behavior. |
| 4 | A specific application depends on it and changing the behavior has a clear consequence. |

Wait for the coordinator to close both independent returns before starting round 2.
