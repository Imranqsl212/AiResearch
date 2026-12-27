# From a sentence to an observation

This is an AI-generated verification index for the accompanying English draft. No human approval is implied. The unit of inference is a project. A request, return value, paired comparison, check and study are different units even when some numbers coincide.

## How to inspect a statement

1. Find its line in [manuscript.tex](manuscript.tex) or [appendix.tex](appendix.tex). The [statement register](results/statements.csv) maps every source line to a claim, its status, direct evidence and a limit on its interpretation. The classifications in [the source map](review/claims.tsv) distinguish results, methods, examples, interpretations and disclosures.
2. For a marked value, [claims.csv](results/claims.csv) identifies its document, section, line, column, JSON path or CSV row, stored value, display transformation, file digest, producer and underlying data. This edition contains 2,129 insertions and 1,898 distinct formatting keys. The generated 30-row project table accounts for 360 insertions. Display values can recur in multiple places or with different precision. The original research archives use their own rounding conventions.
3. For literal numbers in the prose, headings, formulas and labels use [literal_numbers.csv](results/literal_numbers.csv). The 1,058 occurrences include numerals, written small numbers, ordinals, mathematical arguments and digits inside identifiers. The index masks TeX layout commands, citation keys, link addresses and generated insertions. It indexes numeric tokens, including the two arguments in a short TeX fraction. An occurrence need not be a measurement. For instance, the 3 in P03 identifies a project and a 1 in an indicator function specifies an operation.
4. Consult [137 checks](results/statement_checks.csv) for the programmatically testable conditions. They check the protocol, raw client positions and worker reports, panel membership, threshold arithmetic, all allowed distances in the rate-pair result, each plotted project contrast, check subsets, conditional risks, named reader examples, history, release assertions, the uncapped release sample, downstream operations, frequency bounds, prompt lengths, direct client calls, driver sensitivity, hypothetical designs, whole-family resampling, repeat effects, [execution order](SEQUENCE.md), file holdouts and GitHub selection. The calculations complement the [comparison to the original summaries](results/agreement.csv), [integer-mass analysis](UNCERTAINTY.md) and [actual file-level evidence](review/data_manifest.csv). The last uses only public inputs.
5. For a figure, the numerical source is [design.csv](figures/design.csv), [contributions.csv](figures/contributions.csv), [policies.csv](figures/policies.csv), [layout.csv](figures/layout.csv), [intervals.csv](figures/intervals.csv), [projects.csv](figures/projects.csv), [suites.csv](figures/suites.csv) or [receiver.csv](figures/receiver.csv). [The plot-data check](plotdata.py) and [vector renderer](figures.py) work from the verified results. For a citation use the [literature comparison](RELATED_WORK.md), [reference metadata](evidence/publications.json), [link audit](LINK_AUDIT.md) and [BibTeX](references.bib). The checks for publication years, pages and identifiers are separate from the numeric text scan.

## From a printed value back to the source

Use [printed.csv](results/printed.csv) to find a specific value, page, baseline and horizontal extent. The one-based occurrence number selects the corresponding data record in [claims.csv](results/claims.csv), excluding the header. The group ID also retrieves the stated limitation. The first two percentages for the primary comparison are occurrences 3 and 4 on manuscript page 1. Each number has its own position and condition. The map covers 367 fields in the article and 1,762 in the appendix, including the 360 generated project cells. The separately counted literal tokens and figure labels have different checks.

[The position audit](print_map.py) writes an additional TeX command into a temporary copy at each field. Delayed writes record both endpoints when the page is placed, including floated tables. Both resulting PDFs had the same bytes as the two supplied documents. The [evidence](evidence/printed.json) contains the original scaled-point positions, the project table's scaling transformation and input hashes. The map uses PDF points from the lower left, with baseline height measured upwards. The optional PDF step reads every individual value from a narrow strip in the original page. An earlier manual negative test on in-memory copies exchanged the two primary arm percentages, the effect and its lower limit, then a project and version. Each swap was detected. These checks concern where text appeared. They cannot establish whether an estimand or a statement is justified.

## Find a printed result offline

The [standalone lookup](trace_value.py) imports no project modules. It checks all 2,129 source anchors, reads the 91 underlying files by stored row or JSON path, compares hashes and redoes the display rounding using fractions and integer division. The position audit above supplies the coordinates. The lookup alone cannot validate the underlying experiment or the appearance of the PDF.

```sh
python3.11 -ISB paper/xq6eu_tse/trace_value.py --value=-0.75
python3.11 -ISB paper/xq6eu_tse/trace_value.py --pdf manuscript --page 1 --value=-0.75
python3.11 -ISB paper/xq6eu_tse/trace_value.py --occurrence 1375 --json
python3.11 -ISB paper/xq6eu_tse/trace_value.py --key projects/P03/
```

Five fields display −0.75. The first is the primary estimate on page 1. The last, on appendix page 10, is a lower interval endpoint of −0.74546485 points for a historical file split. Its population, estimate and interpretation are different. Use the command's returned source, statement and limitation together. For a count with commas use the printed punctuation, for example `--value=6,228`. A PDF search can also find numbers outside the set of marked fields.

## Examples with different denominators

The current edition retains all 1,970 insertions from commit `6ca4c697`. The [regression test](test_trace_value.py) checks their ordered source keys, line numbers, locators, raw values and evidence digests against that edition. The next 78 insertions trace three retrospective comparisons. All 2,048 at `dafdd033` retain their exact source records. The 46 additions trace 43 keys for the [matched referral comparison](REVIEW_BUDGET.md). All 2,094 anchors at `5d061e3c` remain traceable. The next 13 insertions refer to 12 keys in the [fixed response analysis](RESPONSE_MAPS.md). All 2,107 positions at `cf5d49f8` keep the same ordered source records. Fourteen new fields cover 13 keys in the [comparison of requests and literal matches](results/cap_targets.csv). The 2,121 positions at `2db4a0e7` retain their exact source records. Eight insertions cover seven keys for [operation resampling](results/operation_stress.csv) and equal weighting. Page and occurrence numbers can change between editions.

| Statement | Verification path | What it leaves unresolved |
|---|---|---|
| The percentile range spans zero with intact operation families | [Membership](results/theoretical_headroom.csv) → [family totals](results/operation_stress.csv) → [draw counts by hand](H1_MECHANISM_ANALYSIS.md) | The five labels are retrospective. No measured within-group dependence. |
| Simulated request matching and agreement with historical strings can move in opposite directions | [All five covered projects](results/cap_targets.csv) → [P29 example](CAP.md) → [site matches](results/assertion_sites.csv) | The input sets differ and release literals can reflect a single convention. |
| At equal referral mass, probability ranking leaves fewer mismatches among accepted choices | [Matched volumes and conditional risks](results/review_budget.csv) → [project and profile contributions](results/review_strata.csv) → [independent enumeration](check_budget.py) | The direction follows from the two-file law. No reviewer outcome was measured. |
| Risk differs by 5.1875 points between the two posterior orders | [Paired positions](results/sort_links.csv) → [changed calls](results/sort_switches.csv) → [weighted spread](results/sort_intervals.csv) | Ordering uses the observed choices. A new schedule could give different replies. |
| A common reader can erase the primary contrast | [Feasible classifications](results/observer_masks.csv) → [limits by cost](results/observer_frontier.csv) → [attaining choices](results/observer_witnesses.csv) | Worst cases under hypothetical contracts cannot establish which differences a caller needs. |
| The historical replay rarely links an assertion to a literal argument | [Site ledger](results/body_sites.csv) → [funnel](results/body_funnel.csv) → [reconstruction limits](BODY_CONTRACTS.md) | A syntactic connection cannot establish a real echo service. |
| The implemented contrast is −0.75 percentage points | [Project fractions](results/projects.csv) → [contrasts](results/contrasts.csv) → [resampling check](results/exact_bootstrap.csv) | A changed Rnj loader can change responses. Check [bounds](results/bounds.csv). |
| More and larger harmful switches explain the negative sign | [Direction and changed calls](results/h1_decomposition.csv) → [accounting](H1_MECHANISM_ANALYSIS.md) → [second implementation](check_mechanism.py) | The split is an identity. It does not identify how a model used a number. |
| The value of the disclosed rate was 24.83 pp under optimal action | [Headroom](results/theoretical_headroom.csv) → [fixed rules](results/counterfactual_results.csv) → [sensitivity](results/sensitivity_results.csv) | This comparison assumes calibrated probabilities. Knowing the true request is a different oracle. |
| A small net change hides opposing transitions | [Presentation](PRESENTATION.md) → [joint distribution](results/false_pass_flows.csv) → [net interval](results/order.csv) | Keep the same request on both sides. Reversing the comparison swaps additions and removals. |
| Some selected files pass the check but disagree elsewhere | [Call-by-call masks](results/roster.csv) → [risks](results/risks.csv) → [conditional denominators](results/denominators.csv) | Passing and later differing is a joint event. Conditioning on passing changes the denominator. |
| The selected-file lookup reproduces direct execution | [Earlier plan](DECISION_REPLAY_PLAN.md) → [batch receipts](evidence/dispatch.jsonl) → [270 summaries](results/dispatch.csv) | The program runs were repeated after seeing the model results. They use the original explicit calls as a reference. |
| Swapping rows changes execution even at equal risk | [P10 decisions](results/assertion_links.csv) → [paired source expectations](results/assertion_pairs.csv) → [site outcomes](results/assertion_sites.csv) → [later join for all three URLs](results/cap_pairs.csv) | The URLs are reused across decisions. Matching a typed value does not authenticate a real caller request. |
| One TOML value changes after reading | [P03 raw pair](results/casebook.json) → [per-input reader hashes](results/reader_cases.csv) → [same-project endpoints](results/endpoints.csv) | Reader equality depends on the consumer. Historical studies remain separate. |
| Reader coordination eliminates measured disagreement yet can miss the input | [P11 plot](figures/receiver.csv) → [readback counts](results/consumer_totals.csv) → [recovery and comparison risks](results/consumer_risks.csv) | Six failures on ten P11 release paths and none on two P19 arguments yield 30% under equal project weights. This is a separate intervention. |
| One omission per project cannot reverse the sign | [Individual effects](results/mix_calls.csv) → [bounds](results/mix_zero.csv) → [attaining distributions for frequency shifts](results/mix_witnesses.csv) | The extremes assign mass to measured calls. A new input can behave differently. |
| The historical E segments have little support in common | [Selection by rank](results/selection_join.csv) → [strata](results/selection_strata.csv) → [overlap](results/selection_overlap.csv) | The sample changes with priority. The date split does not isolate a time effect. |

## Verification and limits

```sh
python3.11 -ISB paper/xq6eu_tse/claims.py
python3.11 -ISB paper/xq6eu_tse/statements.py
python3.11 -ISB paper/xq6eu_tse/print_map.py
python3.11 -ISB paper/xq6eu_tse/verify.py --rebuild --ledger
```

The statement check binds the exact source lines and the editorial description to [reviewed fingerprints](review/reviewed.json). A changed passage fails until its claims, ranges and sources are rechecked. This control detects drift. A hash cannot establish truth, assess interpretation or replace human examination of the research. The reproducibility command creates derived results from empty destinations and checks the resulting bytes. Optional PDF and primary-source checks are documented in [REPRODUCE.md](REPRODUCE.md).

## Numerical tables in the supporting notes

For selected manually typeset tables outside the two PDFs, [supplement_tables.csv](results/supplement_tables.csv) identifies the Markdown file, line, table, row, one-based columns and numerical sources. The [checker](supplement_tables.py) verifies 1,101 cells across 187 data rows in 44 tables in 23 notes. Checks include the order of the underlying projects, which denominator belongs to each scope, signs, rounding and conditional ratios. The omission diagnostic is recomputed from the per-call contributions. The column list excludes uninterpreted wording. The [field index](results/protocol_fields.csv) and [protocol summary](PROTOCOL_MATRIX.md) cover the registration. They do not replace the research form.
