# Sensitivity checks for one-literal edits

This offline analysis uses the [literal design](../binding/protocol.md), [structured switch](../binding/switch.md) and [bounded recovery rule](../binding/recovery.md). It never dispatches prompts. The original analysis required all six sealed rosters. After a workload stop, we changed the reporting rule to describe the four complete rosters covering both interfaces for Qwen3 and Ministral. All their assigned calls are included. The [closure record](../binding/closure.json) preserves the interrupted Coder prefix separately and records no Granite release replies. We withhold inference about missing runs.

## Reproduce

Run from the repository root with Python 3.11 or later and its standard library. The tests use only artificial examples. The final command rebuilds and checks both reports. To generate the first local reports after collection, add `--write` to that command.

```sh
python3 -B -S -m unittest paper.astra_next.binding_sensitivity.test_analysis
python3 -B -S -m paper.astra_next.binding_sensitivity
```

The comparison validates every roster design, model fingerprint, order, response digest and receipt chain. Both interfaces must agree on the exact installation, parameter, candidate order, displayed value, history, ticket and generation options. They differ in the response instruction and grammar. This script scores the sealed replies independently of the main results table. It uses the same typed scalar parser, frozen [recovery implementation](../binding/recover_value.py) and receipt verifier. It cannot verify independent model execution.

The two output files are `results.md` and `results.json`. The JSON includes the input digests, model manifests, project membership, counts for each project, eligibility under each restriction, direction-specific totals, pairwise tables and resampling summaries. The label before the underscore identifies the grading rule. The suffix is the profile key from the [roster builder](../binding/plan.py).

## What changes between comparisons

* **Strict** accepts a Python scalar matching one available literal in type and value. **Recovered** reuses each literal reply, passing only the candidate values, label mapping, callable and parameter to the bounded decoder. Bare letters and some wrappers, assignments or named calls can identify a value. A recovered selection establishes neither an executable edit nor the effect of a second prompt.
* **Structured** accepts the prescribed JSON letter from a separate matched roster and maps it to a visible literal. The switch comparison changes the output instruction and the sampling constraint together. A direct ticket parser with the mapping could solve every explicit order. Comparisons with recovery are descriptive extensions of the strict comparison.
* For every label assignment, count successful preservation, change, both orders and exact text collisions. The ceiling of four minus the collision count per installation assumes no order or metadata reaches the implementer beyond the fixed context and response. A structured comparison may change that response. Physical direction means the installed default comes from one release and the requested replacement from the other. The library itself is never run.
* Each installation supplies four explicit orders across both labelings. Four requires all four. Reversal requires selecting the producer at nine matches and the other value at one match under **both** labelings. These are separate endpoints. In each paired table, gains and losses are discordant projects and the sign is first minus second.
* For a hidden order the two target weights sum to ten. At nine matches the producer receives nine units and the other value one. At one match the weights swap. Counting both labelings gives 20 units for preservation and 20 for repair per project. The one masked answer per labeling scores at both rates. A response matching neither literal receives no credit. Accuracy is the mean of the two conditional rates. Gap denotes Raw minus Masked in points. A favorable change in explicit performance need not imply a larger gap.

## Sampling and limits

The analysis takes the same first 60 [release pairs](../release_expansion/cases.json) as the model series. The four overlapping names are Click, Jinja2 (Jinja), Pydantic and Rich. The first three appear in the [Python pilot](../upstream/cases.json) and Rich in the [migration sample](../migrations/spec.json). This comparison tracks distribution names. It cannot establish that any API, training example or maintainer was unseen. The unchanged-layout restriction matches parameter names, order, kinds and optionality. Other defaults and bodies can still differ.

The [namespace table](../release_expansion/owner_groups.json) uses the host and account recorded in newer release metadata, falling back to the older one when necessary. Of 54 labels, three recur. Pallets contributes five packages, PyPA and Textualize two each. A repeated namespace can encompass different teams, and one team may use several namespaces. Neither the label nor the package is proof of independence.

The individual exclusions leave 56 packages after removing the four names, 37 with the same layout and 51 with a unique namespace. Compute multiplicities on the original frame and remove **every** member of a repeated group. All three restrictions together leave 29 projects. These restrictions can change project mix as well as dependence. The combined view and equal-namespace weighting are additional descriptive checks. No exclusion changes the primary sample.

For the full frame, resample entire projects and separately entire namespace groups with replacement 10,000 times using seed 20261215. Each draw preserves pairing across grading rules, interfaces and criteria. Group resampling retains all projects within each drawn group. The main grouped estimate weights projects equally, dividing by the actual number of projects drawn. An alternative weights the 54 within-group means equally. Deletion ranges remove one whole unit at each step. The interval endpoints are sorted draws 250 and 9,750, counting from one. These exploratory percentile intervals quantify sensitivity to the observed frame. They do not establish confidence coverage for a broader population, correct for multiple comparisons or measure variation across model seeds.
