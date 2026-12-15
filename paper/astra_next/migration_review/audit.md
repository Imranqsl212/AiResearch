# Round 2 · Do the releases support these requirements?

Begin after both first-round returns have been sealed. Keep them unchanged. Review the same four items independently, using this folder and the linked public sources or their pinned copies. Do not run downloaded code. Avoid model assistance, other judgments and study results. Report any such exposure privately and stop.

Fill copies of both CSV files. Import all columns as UTF-8 text, preserve every supplied cell, heading and row position, and return the copies privately as comma-separated CSV without personal details.

## Check each item

Read the linked function, surrounding helpers, release information and notice. The scope is a direct call on ordinary Python strings. A helper may be private. Consider whether the cited behavior is a credible standalone requirement even if the enclosing application accepts fewer inputs.

In the four-row form mark `exposed` as `no` only if the conditions above hold. Use `yes`, `no` or `unsure` for the following judgments.

- Does each release support the requirement on its assigned side? Fill both `supported` fields. Start each `basis` with the matching source key (`S1` or `S2`) and a space, then cite lines and explain your reasoning.
- Does `V01` distinguish the sides on a valid input (`witness`)? Is the stated `domain` appropriate? Is `coverage` adequate for changed behavior, shared cases, boundaries and optional arguments?
- Use `clear` for absence of other material concerns. In `notes` explain every negative or uncertain judgment and suggest corrections. Trace one separating call and one shared boundary by ID, plus an explicit keyword when available. Note repeated semantics across the two call sets and revisit your earlier prediction.

## Check each call

The longer form has 37 calls per item. `V01` is the displayed example, `H01`–`H12` are the remaining original checks, and `I01`–`I24` are additional checks. The family identifies the input group. Check the actual call even if its family name suggests an answer.

Read each value after the first equals sign as JSON. Unpack `args` once as positional arguments and `kwargs` by name. Preserve whitespace, Unicode, backslashes and result types. A Boolean differs from a string. An explicit option can still leave a difference between releases.

Enter `yes`, `no` or `unsure` in both `x_ok` and `y_ok`. Yes requires an admissible input and the exact expected value. Check both values even if identical. For any no or unsure, explain the reason in `note` and give a correction if known. Flag inadmissible inputs on both sides.
