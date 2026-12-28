# When a different file changes the result

**Proposed supplemental analysis. No measurements.** The primary quantity remains the equally weighted repository mean of loss with the issue withheld (W) minus loss with it shown (S). These descriptions introduce no new hypothesis, test of significance or selection criterion. They measure conformance to a particular regression check. Neither conformance nor a difference in a recorded return establishes a user's intention, a field defect or its severity.

## Which comparisons count?

A repository supplies four matched W-to-S comparisons. Each holds the assignment of letters and physical display order fixed. Each arm also supplies two order pairs (00 with 01, 10 with 11) and two relabeling pairs (00 with 11, 01 with 10). Compare the lower layout number to the higher one for presentation pairs. A response enters several tables. Never add the axes together or treat them as independent replications.

A valid choice uses the previous or merged file's verified primary loss, 0 for pass and 1 for failure. An attributable invalid terminal costs 1 without selecting a file. An unknown response is neither an invalid nor a file. A failed observation leaves its verdict unknown. Maintain original failure causes even when a difference follows logically, as when two selections of the same file tie despite an unknown verdict.

The following table defines the displays for complete data. Always show counts and eligible denominators. For incomplete records distinguish observed subsets from ranges over the full planned positions.

| Quantity | Count and reference set |
|---|---|
| Beneficial switch | Different physical files, left fails and right passes. Report over switches with both primary verdicts. |
| Harmful switch | Different physical files, left passes and right fails. Same denominator. |
| Stable passing choice | Same selected file passes, among same-file pairs with a known verdict. Also report constant passing selections across all four layouts per arm. |
| Stable failing choice | Same definition for failure. Both supplied files may fail. A repeated failure need not be avoidable. |
| Order sensitivity | File changes among valid order pairs in each arm. Show the corresponding relabeling counts separately. Letter or position changes alone do not count. |
| Behavioral change | Different typed primary observations among switches with verified traces. Compare the canonical returns, exceptions and required state through their frozen digests. |
| Test equivalence | Equal primary verdicts among resolved switches. Separate two passes from two failures. Cross verdict equality with observation equality. This is equivalence on that check alone. |
| Improvement opportunity | W loss in excess of the better supplied file, including any avoidable invalid penalty. Report per planned position and separately count opportunities starting from a valid W selection. |
| Improvement achieved | Pool reductions before dividing by total opportunity. Give both gross recoveries and the signed net contrast relative to opportunity. Show the valid-start recovery fraction separately. |
| Instability with the issue shown | File changes among valid W-to-S pairs. Separately count repositories with a constant W selection but variable S selections, among those with eight valid choices and constant W. Report the reverse count too. |
| Unchanged-test blind spot | Both versions pass the available unchanged test but differ in primary verdict. Count helpful and harmful switches separately over checked switches and over switches with two unchanged passes. |
| Net benefit and gross churn | Report signed loss reduction, number of file switches, changes of primary verdict and all changes of scored loss, each divided by the four planned comparisons per repository. |

The issue comparison also changes length, content and context. A switch does not identify a causal effect of a particular phrase or a model's reasoning. A constant W selection can become a different constant S selection with no new variation across layouts. The unchanged check may exercise a different input. A structurally absent check supplies no evidence for or against a blind spot.

## Accounting identity

Write H and D for beneficial and harmful **valid file switches**. Let J be the count of invalid-to-passing transitions and K the count of passing-to-invalid transitions. Other pairs involving invalids contribute zero. With n repositories and N = 4n comparisons, the signed primary gain in loss units is

$$G=(H-D+J-K)/N.$$

The signed invalid contribution is (J − K)/N. The gross fraction of changed losses is (H + D + J + K)/N. The valid verdict change fraction is (H + D)/N. The physical switch fraction on the same planned denominator additionally includes switches with equal verdicts. A digest change may occur within an equal-verdict switch. These are overlapping descriptions of the same comparisons. Multiply fractions by 100 for percentages and signed differences by 100 for percentage points.

For each position j in repository i, let w be the W loss and let p and m be the two primary file losses. Sum w − min(p,m) over all N positions to obtain opportunity O. O/N is a retrospective upper bound on possible improvement with these candidates. It assumes knowledge of the held-out verdicts and is unavailable as an actual model strategy. Gross recovery is (H + J)/O. Net realization is (H − D + J − K)/O and may be negative, even below −1. Valid-start recovery divides H by opportunity restricted to valid W selections, retaining invalid S replies as missed opportunities. Use the ratio of totals. A mean of repository ratios would change weights and omit zero-opportunity cases.

**SYNTHETIC DATA.** Suppose the previous file P fails and the merged file M passes. Write I for invalid. The rows below are separate one-repository examples.

| W | S | H | D | J − K | O | Net gain | Gross recovery | Net realization |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| P P M M | M M P P | 2 | 2 | 0 | 2 | 0 pp | 1 | 0 |
| P M I I | M P M I | 1 | 1 | 1 | 3 | +25 pp | 2/3 | 1/3 |
| M M M M | P P P P | 0 | 4 | 0 | 0 | −100 pp | undefined | undefined |

In the first row every choice changes the verdict, yet the mean contrast vanishes. If both files also pass an unchanged check, all four switches escape that check. In the second row the invalid contribution accounts for the entire net gain. In the third row the baseline already reaches the best available loss. A zero denominator never implies a zero ratio.

## Missing data and sharp bounds

Preserve the two physical verdicts per test jointly across every use within a repository. For each feasible primary pair, an unknown choice may select either file or be invalid. Compress partial completions with the same event counts after each matched pair. Preserve the shared unchanged verdicts and one shared typed observation relation per task. When a primary trace is unavailable, allow either equality or difference in the bounds. Assume no additional deterministic link between a digest comparison and a test verdict. Inspect unexpected combinations, including equal observed records with different verdicts, against the protected evidence before interpreting them. A digest alone cannot validate provenance.

Each count has a sharp marginal range under these completion rules. Sum the per-task extrema for the requested count. Compute net extrema directly from the joint counts, never by subtracting unrelated endpoints. For a ratio, retain attainable numerator and denominator pairs for each repository. At each cumulative denominator only the smallest and largest cumulative numerator matter. All continuations add the same available pairs to either endpoint. Induction over repositories therefore preserves sharp ratio extrema over positive denominators without assuming independent displays. Different metrics can attain their limits under different completions. Endpoints do not imply every intermediate value is possible.

Report when zero is a possible denominator, even if a conditional range exists. If all denominators are zero the ratio is undefined. Unknown observations are possible completions for bounding only. They cannot count as measured switches. With no selected repository report screening and feasibility only.

## Offline reference

Run `python3.11 -ISB test_switches.py -q` in this directory or in the extracted package. The suite uses **SYNTHETIC DATA** only. It compares compressed counts with enumerated eight-position assignments for all four file-verdict pairs, checks every ordered four-position pattern against nine partial verdict pairs, and enumerates a two-repository example with shared unknowns and conditional ratios.

Call `switches.reduce_panel(locked, outcomes, choices, secondary, traces, reasons=...)`. Use the exact input dictionaries of `diagnostics.reduce_panel` and additionally supply each primary `oracles.reduce_test` result's `traces` pair in previous, merged order. Supply each verified digest as 64 lowercase hexadecimal characters and each missing observation as `None`, consistent with its verdict. The optional reasons map preserves file-level blockers. Structural absence of an unchanged test uses `secondary[key] = None`. A present but wholly unresolved test uses `(None, None)`.

* `primary` and `diagnostics` preserve the original reductions. The latter's `switch_bounds` conditions on observed switches. Its switch table distinguishes missing checks, unresolved outcomes and known results.
* `observed` crosses typed change and verdict change for actual file switches by axis. `coverage` gives observed numerators, denominators and exact rates. `patterns` crosses W and S layout stability by repository, with unknown taking precedence over invalid.
* `tasks` and `panel` give completion bounds. Each report includes `planned`, `gain` and the matched counts divided by N in `per_planned`. Under `matched`, `withheld`, `shown` and `stability`, inspect `counts` and `rates`. Each rate has denominator limits, a `zero_possible` flag and exact `bounds` or `None`. In particular, these blind-spot bounds allow missing choices to vary. The measured-switch table never fills a missing choice.
