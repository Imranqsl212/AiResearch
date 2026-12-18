# Can a Model Infer a Requested Default?

**Paired tests on 60 Python packages** · [Paper](output/article.pdf) · [Read online](text/article.md) · [Supplement](output/supplement.pdf) · [Study ZIP](output/study.zip) · [Review copies and editable sources](release/README.md)

A maintainer sees a library encode bytes as text. A customer may want that behavior preserved for an older reader. Another may have sent precisely the trace that needs fixing. Can an assistant use information about how a trace was selected to decide which default to install?

Qwen3 4B with letter replies followed all four explicit orders at **50 of 60 installations**. It made all four optimal inferences at **0 of 60**. In 107 of 120 pairs the same reply survived a change that should reverse the choice. The contrast was selected retrospectively. One complete primary series passed both control margins. The prompts supplied two candidate values and could be solved without understanding the library.

![In the MessagePack example, showing False under two different sampling laws favors different changes. The recorded answer stays B.](text/figures/decision.png)

Run from the checkout root with CPython 3.11. The first command independently reads the original prompts and replies of the two complete letter series. The second prints the prompts and decisions for one package. No project installation, weights, service account or network connection is needed.

~~~sh
python3.11 -I -B -S paper/astra_tse/output/headline.zip
python3.11 -I -B -S paper/astra_tse/output/headline.zip --site R027 --prompts
~~~

[Inspect all 2,400 prompts and replies from the complete series](demo/decisions.html). Filter by outcome, exchange the labels and trace any count to a trial. This browser file uses the primary scoring rules.

[Try the offline exercise](demo/index.html) to decide whether to keep, switch or ask. Open the downloaded HTML in a browser. The [exercise guide](demo/README.md) explains which settings have actual observations.

[Seven slides](talk/default-decisions.pptx) · [One-page guide for developers](talk/developer.pdf) · [Speaker notes, sources and checks](talk/README.md)

## What the scores count

Each installation has one release, one argument, two candidate defaults and a fixed displayed binding. Swapping the labels should preserve the chosen file. Reversing the request should change it. Under inference the scored choice maximizes agreement with a hidden request under the stipulated sampling rule. An optimal choice can still disagree with that particular request.

| Qwen3 4B, letter replies | Explicit request | Inferred request |
| --- | ---: | ---: |
| Individual prompts correct | 229 / 240 | 119 / 240 |
| Both answers correct under one labeling | 109 / 120 | 6 / 120 |
| All four answers correct across both labelings | 50 / 60 | 0 / 60 |

The 120 inference pairs comprise 6 correct reversals, 7 wrong reversals and 107 repeats. With B displayed and A preferred, the corresponding **single** decision was right in 50 of 60 orders and 0 of 60 inferences. That contrast does not depend on an all-four scoring rule. At five sites Qwen3 missed just one of the four inference prompts. A single correction at any of them would erase the zero. Even perfectly targeted corrections would need to change at least 95 of 240 visible replies to match the 50 explicit successes. The [sensitivity calculation](analysis/replacements.md) holds the orders fixed. It leaves the stability of a new run unknown. See the [paired design](analysis/paired.md), [installation records](results/projects.csv), [matched cells](results/matched.csv) and [alternatives](analysis/alternatives.md).

## Verify the full study

From the checkout root or the root of **one** extracted study ZIP, run the same command. It uses only the standard library, disables network operations in the Python verifier and runs stages in order. Leave assertions enabled. It reads saved execution logs without executing historical dependencies or model replies.

~~~sh
python3.11 -B -S -m paper.astra_tse.verify
~~~

To check the delivered copies independently, start at the checkout root and extract them into different empty directories. Consult the [digest list](output/SHA256SUMS) and the [verification notes](release/README.md). Avoid an installed copy on the import path.

~~~sh
work="$(mktemp -d)"
for name in study study-review
do
  python3.11 -I -B -S -m zipfile -e "paper/astra_tse/output/$name.zip" "$work/$name"
  (cd "$work/$name" && env -u PYTHONPATH -u PYTHONHOME python3.11 -B -S -m paper.astra_tse.verify)
done
~~~

Append `--only` followed by any of `records tables estimates independent article tests` to narrow the check. The full pass validates six stages, including 114 regression tests. The [saved verification records](review/verification/README.md) list each stage run on the two current ZIPs separately from the earlier replay. The [separate recount](review/RECOUNT.md) documents which calculations were written independently and which inputs and assumptions they share. Within-file consistency cannot establish provenance, infer missing responses or substitute for a new replication.

### Full checkout commands

The [Makefile](Makefile) runs jobs serially. It expects a Git checkout, CPython 3.11 and, for the exercise, Node.js. The [workflow](../../.github/workflows/verify-saved-study.yml) also extracts and checks both archives. A local run of the commands does not establish a hosted CI result.

~~~sh
make -f paper/astra_tse/Makefile quick
make -f paper/astra_tse/Makefile full
~~~

| Task | Target or guide |
| --- | --- |
| Read the original letter decisions, test receipt integrity and check the buffer example | `quick` |
| Reproduce all results, verify the publication and pilot kits, test the exercise and check links | `full` |
| Check an optional local collection of 120 source distributions without importing them | `cache-check CACHE="$cache"` and [archive instructions](distribution/SOURCES.md) |
| Check the [two blank forms](human/README.md) and the comparison code with synthetic responses | `forms` |
| Reconstruct scenarios for a future two-family study on independent projects | `planning` and [assumptions](planning/assumptions.md) |
| Check the preceding projects under their own environments | `history` and `history-c5` with `OLDPYTHON` set to the corresponding interpreter |
| Inspect the PDFs or compare the complete typeset files byte for byte | `check-pdf` and `compare-pdf` using the [rendering guide](release/README.md) |
| Replace derived files in a working revision | `tables`, `sources`, `figures`, `pdf`, `packets`, `metadata` in sequence, or `rebuild` with the rendering environment |

### Follow the evidence

| Question | Where to look |
| --- | --- |
| What was selected after collection? | [Decision history](analysis/decisions.md), [study boundaries](analysis/selection.md) and [earlier release collection](../astra_next/binding/README.md#collection-boundary) |
| Which observations support a number? | [Claim register](text/claims.json), [table and figure index](text/index.json), [supplement](supplement/guide.md) and [machine-readable supplement index](supplement/index.json) |
| Can downstream software recover the right choice from an answer? | [Single reply](analysis/decoder.md), [joint replies](analysis/two_replies.md) and [relabeling controls](analysis/agreement.md) |
| How fragile is the zero? | [Minimum corrections](analysis/replacements.md), [ranked installations](results/replacements.csv) and [an independent calculation](checks/replacements.py) |
| Do the choices track the displayed value or the deck? | [Assignment and interpretation](analysis/display.md), [within-site choices](results/display.csv) and [all four complete series](results/display.json) |
| Do the files actually differ for a caller? | [Caller design](analysis/caller_design.md), [fresh-interpreter replay](replay/README.md), [distributed tests](test_usage/README.md) and [MessagePack buffer comparison](witness/README.md) |
| When is an observation valuable? | [Locally fixed plan](holdout/README.md), [file losses](results/holdout.csv), [best achievable comparisons](analysis/behavior_value.md) and [sensitivity to client mix and reporting](analysis/reliability.md) |
| How does this relate to previous work? | [Novelty comparison](reference/COMPARISON.md), [literature checks](reference/READINGS.md), [model identity](reference/MODELS.md) and [bibliography](text/article.bib) |

The saved collection contains 2,670 responses from 3,600 planned attempts, one unresolved dispatch and 929 unstarted assignments. No additional model observations were collected for this edition. The deterministic migration experiment evaluated 336 new calls from seven packages. Its expected mismatch of 25% versus 15% depends on assumed request frequencies and sampling probabilities. Only 14 of 56 input and direction combinations required the two files to change places. All of the gain comes from those comparisons. The evaluated models never saw the new observations.

## Separate next experiment

[Two blank forms for a face validity check](human/README.md) · [Protocol](future/PROTOCOL.md) · [Offline kit](future/caller-pilot.zip) · [Worked instructions](future/README.md) · [Model and record schema](future/SCHEMA.md) · [Larger study and resource scenarios](planning/README.md)

The proposed two-family comparison has **no model results**. The instrument checks 2,968 prompts per profile, compares two implementations of the target logic and grades supplied logs. The primary comparison has only three informative packages. It is a pilot for a larger independent panel. Inspect the tasks with `python3.11 -I -B -S paper/astra_tse/future/caller-pilot.zip example --arm code`. Neither this command nor the verifier can call a model.

## Editorial status

This is a local journal draft. The [editorial assessment](author/DECISION.md), [empirical reporting review](author/REPORTING.md), [internal AI reviews](review/internal/round-one.md), [responses](review/internal/responses.md) and [last assessment](review/internal/final-reader.md) describe unresolved objections. The [author sheet](author/CONFIRMATIONS.md) holds all unconfirmed details. Read the [venue review](author/JOURNALS.md) and [rights inventory](release/RIGHTS.md) before any distribution. The [citation](CITATION.cff) describes this edition. The [earlier broader study](../astra_next/README.md) remains a separate archived project.
