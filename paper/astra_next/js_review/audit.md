# Round 2 · Check the options and examples

Begin after the coordinator closes round 1. Keep your first answers unchanged. Work independently in the same item order. Use this folder and any offline documentation supplied by the coordinator. The links identify the sources. Do not download, install or execute code. Avoid other judgments, study findings and model assistance. Stop and report prohibited exposure privately.

Fill copies of both CSVs. Keep all supplied cells, headings and rows in order. Import every column as UTF-8 text. Return both copies privately without identifying details. Use `yes`, `no` or `unsure` for categorical answers. Start prose with words.

## Check both sides

- Mark `exposed` as `no` only if the independence conditions hold. Each module exports a function called as `await transform(x)` on one JSON value.
- For each side, does the package documentation support this option, value and interpretation (`documented`)? Does the supplied module implement the requirement (`implements`)? In each `basis` cite the source, release, option and section. Explain any gap. Live or main-branch documentation can differ from the pinned release. Use `unsure` when the available evidence is insufficient.

## Inspect the original tests

Read the cells after their first equals sign as JSON. Preserve input member order. Compare returned JSON types and values exactly, including array order, string whitespace and final newlines. Output object member order is immaterial.

1. For each row, mark whether the input fits the task (`admissible`) and whether each expected value is correct for its module (`correct_x`, `correct_y`). Check both even when identical. Explain every negative or uncertain judgment in `note`, with a correction if known.
2. Does the displayed example V01 separate X and Y (`diagnostic`)? Does at least one valid test among H01–H07 distinguish them independently (`heldout`)? Does the original set adequately check the distinction, common behavior and boundaries (`coverage`)? In `notes` identify the separating test IDs, trace one contrast and one shared result if possible, and explain remaining concerns. Revisit your earlier prediction.

## Consider N09 separately

Check this additional input and both values like the other rows. On each side, would requiring that exact output impose a compatibility rule left unstated by the requirement and shared context? Mark `unstated_x` and `unstated_y`. A correct library output can still impose an unstated rule. In `ninth_basis`, identify the rule and a plausible alternative, or explain why the requirement already determines the relevant behavior. Keep this assessment separate from your evaluation of the original eight tests.
