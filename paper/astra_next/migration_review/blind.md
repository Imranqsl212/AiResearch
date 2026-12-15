# Round 1 · Are both requirements credible?

Work independently on the four items below, in order. Each item gives two possible requirements for the same Python function `f`. Judge each on its own merits. A caller may depend on compatibility with earlier behavior. Either, both or neither requirement may be plausible.

Use only this folder. Avoid lookups, model assistance, other readers and all other study materials. If you have seen study sources, expected answers, prior judgments or study results, stop and tell the coordinator privately. Recognizing an API from ordinary work is fine.

Fill a copy of the CSV. Import all columns as UTF-8 text, keep the headings and row order, then save as comma-separated CSV. Start free text with words to avoid formula interpretation. Return the copy privately without personal details.

1. Enter `no` in `exposed` only if the conditions above hold. Record ordinary recognition in `recognize` as `yes`, `no` or `unsure`.
2. Score X and Y separately in `plausibility_x` and `plausibility_y`. In each `use` field give a concrete use case or explain why you cannot identify one.
3. Can an admissible call distinguish X from Y? Enter `yes`, `no` or `unsure` in `distinct`. If yes, put the call in `call_or_reason` and each expected result in its prediction field. Quote strings to show whitespace. If no or unsure, explain why and leave both predictions empty.

| Score | Standard |
|---|---|
| 1 | Inconsistent or lacks a credible use. |
| 2 | Feasible, but needs a contrived scenario or a major unstated assumption. |
| 3 | A realistic application could reasonably require this behavior. |
| 4 | A specific application relies on this behavior and changing it has a clear consequence. |

Wait for the coordinator to close both first-round returns before opening round 2.
