# When Should a Model Put the Bug Back?

An execution log describes what ran. When should that change a working program?

[Read the paper](paper/astra_next/output/pdf/@edition.pdf) · [View the text](paper/astra_next/article/@edition.md) · [Inspect the LaTeX](paper/astra_next/article/@edition.tex) · [Try the decision](paper/astra_next/demo/index.html) · [Price a clarification](paper/astra_next/demo/ask.html) · [One-page guide](paper/astra_next/fieldguide/developer.pdf)

@notice

## Check the evidence

Use an empty directory so the manifest can check every file. On a machine with Python 3.11 or later, extract the ZIP, change to the directory containing SHA256SUMS and run

~~~sh
python3 -B -S -m paper.astra_next.replay@flag
~~~

@verification

The offline path needs no service account, network, package installation or model. It reads saved execution records for model submissions. For a brief check use --quick. For design certificates use --design. To exercise all regression tests use --tests. Extra historical replay and simulation are available in a complete copy with --full. Leave the distributed copy intact and write any new results elsewhere. The files prevent unnoticed changes only in conjunction with a trusted external digest. They do not authenticate a model provider or an independent registration date.

## Reconstruct the delivery table alone

In a complete edition run

~~~sh
python3 -I -B -S paper/astra_next/table_check/verify.py
~~~

The [independent reader](paper/astra_next/table_check/README.md) reconstructs 4,320 assignments from responses and saved execution receipts, calculates six rows and compares every cell with the article index, anonymous Markdown and LaTeX. It uses a temporary folder and leaves the distributed copy intact. It never executes a model's code.

## Trace a claim

The [full collection index](paper/astra_next/disposition/series.md) explains which results require both profiles to close. The [trace calculator](paper/astra_next/observability/README.md) covers executions that leave the program unidentified. The [tag experiment](paper/astra_next/identity/README.md) alters only one character in each matched pair.

Use the [research guide](paper/astra_next/README.md) to choose an experiment or run a new model. Search the [claim register](paper/astra_next/claims/index.html) for denominators, limits, commands and exact data keys.

- [Small pilot table](paper/astra_next/central/README.md) rebuilds the results from grades. The [release exercise](paper/astra_next/demo/versions.html) compares the value of more code execution with a direct client answer.
- [Table sources, captions and cells](paper/astra_next/article/index.json) identify tables by meaning. [Rendering instructions](paper/astra_next/article/README.md) cover the separate dependency stack.
- [Request integrity](paper/astra_next/integrity/README.md) records the assignment totals and corruption tests. [Frozen budgets](paper/astra_next/usage/plans.md) distinguish planned counts from delivered results.
- [Historical review](paper/astra/REVIEW.md) reconstructs the earlier choice experiment. The two complete technical screens have their own [first](paper/astra_next/CALIBRATION.md) and [second](paper/astra_next/SCREEN.md) reports.
- [Choice](paper/astra_next/PANEL.md), [function replacement](paper/astra_next/transfer/README.md) and [one clarification](paper/astra_next/clarify/README.md) have separate protocols. The [location study](paper/astra_next/module_scope/README.md) is conditional. The [panel recount](paper/astra_next/recount_panel/README.md) and [transfer recount](paper/astra_next/recount_transfer/README.md) give independent implementations.
- [Reference projects](paper/astra_next/upstream/README.md), [test selection](paper/astra_next/trees/README.md), [deliberately faulty implementations](paper/astra_next/suite_strength/README.md) and [attribution](paper/astra_next/distribution/README.md) describe the role of upstream material. Large source checkouts and weights are omitted.
- [From a choice to a working file](paper/astra_next/lab_edit/README.md) gives a portable 96-assignment worked example and the full 2,160-assignment export for another model. The [choice](paper/astra_next/lab/README.md) and [clarification and forecast](paper/astra_next/lab_more/README.md) tools cover shorter studies. Use fresh working directories.
- [Costs of acting on a forecast](paper/astra_next/forecast_value/README.md) include a counterexample and an independent calculation. A lower Brier score can raise the cost at a particular price.
- [Limits on reading a log](paper/astra_next/depth_lab/README.md) compare fixed test sets. The [private sampling procedure](paper/astra_next/challenge/README.md) tests one revision on fresh histories. Both include local examples. The [coverage check](paper/astra_next/option_census/README.md) measures where an automatic edit is available.
- [Two-reader review](paper/astra_next/human/README.md) and the [explicit option forms](paper/astra_next/option_review/README.md) are blank. [Economic model](paper/astra_next/decision/README.md), [future study planning](paper/astra_next/planning/README.md) and [related work](paper/astra_next/related/README.md) separate assumptions from observations.

This is a local review copy. No external distribution rights, human review or venue acceptance are claimed. Earlier public versions can be identifiable from the research question, figures, citations and numerical results.
