# Round 2 · Do the sources and expected results support the requirements?

Start only after the coordinator has closed round 1 for both readers. Keep the original answers unchanged. Work independently without study findings, model assistance or other ratings. If you have seen any of those materials, stop and report the affected item. Use copies of both CSV files. Keep all supplied cells, headers and row order. Import every column as UTF-8 text and save as comma-separated CSV. Return both copies privately without personal details.

## Check the evidence

For each item, read the linked source lines, release information, license notice and supporting evidence. Use the pinned snapshots if a live page differs. A coordinator can supply a local source cache. Do not run downloaded code. Prioritize the actual version and callable over an example for a related wrapper. A counterfactual changes the default of a documented mode. No historical release of that default is asserted.

In the shorter form, enter `no` for `exposed` only if the conditions above hold. Use `yes`, `no` or `unsure` for each other judgment.

- For each `supported` field, check whether the proposed mapping to a release or explicit option and the requirement itself are justified. In each `basis` field, cite the source key such as `S1`, lines and reasoning. Explain missing or contradictory evidence. For a yes, begin with the matching source key followed by a space.
- `witness` asks whether V01 is admissible and actually separates X from Y. `domain` asks whether the scope and exclusions make sense for the caller. `coverage` asks whether the checks adequately test differences, shared behavior, boundaries and applicable overrides. Use `clear` to indicate that you found no other material issue, such as a mismatched license, misleading wording, duplicated task or disclosure of a preferred answer.
- In `notes`, discuss semantic overlap between the original and additional checks and whether to present named options separately. Include any concern, a reason for each no or unsure, and a possible correction. Revisit your own distinguishing example if the source changes your interpretation.

## Check each call in the longer form

Work through both expected results for every row. `V01` is the example that may be shown. `H01`–`H12` are original hidden calls. `I01`–`I24` are additional calls with the indicated input family. A repeated input with different keyword arguments is a separate call. Family descriptions explain why an input was chosen and may themselves be challenged.

Read the JSON after each equals sign. Call the named function with the positional array unpacked once and the keyword object unpacked by name. Explicit options take priority over the proposed default. Preserve list order, all whitespace, escapes and types. In particular, `null`, `false` and `0` differ. Compare the two sides even when their expected results coincide.

Enter `yes`, `no` or `unsure` in both `x_ok` and `y_ok`. Yes requires an admissible input and the exact expected result for that side. If either judgment is no or unsure, use `note` to give the reason and a corrected value if known. Flag an inadmissible input on both sides. Trace at least one separating call and one shared boundary by hand per task, plus an explicit override where available. Record those call IDs and reasoning in the shorter form's notes.
