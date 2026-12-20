# Choosing Python defaults from noisy examples with compact language models

An author-review draft of a controlled study. The central comparison separates following a named instruction from interpreting an example generated under a known reliability rule. The second question asks whether the chosen default actually changes the program's result.

[Illustrated article](output/pdf/Study.pdf) · [Article text](manuscript/article.md) · [Supporting data and code](output/S1_File.zip) · [Offline verification](REPRODUCE.md)

## Read an individual case

* [Inspect the release prompts and choices](output/inspect.html). Select one of the 60 installations. Exchange the letters assigned to the defaults or change the reliability while keeping the observed default fixed.
* [Trace the measured programs](output/callers.html). Compare two releases and two candidate files on a specific input. The viewer displays recorded outputs including exceptions and can enumerate the ten possible draws.
* Both files open locally in a browser. Neither uses a model service.

## Evidence

The [initial specification](PROTOCOL.md) and [sealed input manifest](lock.json) fix the assignment addresses and scoring rules. The [operations record](OPERATIONS.md) documents interruptions. The Mac series stopped early at 127 responses. A [separate Linux experiment](kaggle/PROTOCOL.md) uses the original 15,384-item roster on two Tesla T4 GPUs in a private Kaggle notebook. The experiments retain separate records. The 110-response checkpoint overlaps the Mac series. It has no weight in the analysis.

The 828 program measurements include 336 new package calls, 192 standard-library evaluations and 300 additional calls using literal arguments taken from upstream tests. The latter comparison is exploratory. The historical baseline is recorded at [the earlier project revision](https://github.com/Imranqsl212/AiResearch/tree/8b1358ec0385cbb4c14917580d6ef56a5a478e24/paper/astra_tse).

The [results index](results/summary.json), [stage counts](results/coverage.csv) and [matched comparisons](results/transitions.csv) are derived from the retained receipts. The offline command from the repository root is

~~~sh
python3.11 -B -S -m paper.caller_study.verify
~~~

## Files for the two editorial routes

| Intended use | Files |
| --- | --- |
| PLOS One | [Editable manuscript](output/Manuscript.docx), [individual figures](output/figures), [draft cover letter](submission/cover-PLOS.md) |
| Vector | [Editable manuscript with collected legends](output/Vector/Manuscript_Vector.docx), [graphical entry](output/Vector/Graphical_entry.docx), [50 × 60 mm illustration](output/Vector/Graphical_abstract.tif), [draft cover letter](submission/cover-Vector.md) |
| Both routes | [Supplement](output/S1_File.zip), [provenance and rights](NOTICE.md), [author review](submission/author-review.md) |
| Optional technical recount | [Caller data packet](audit/check-new-calls.zip) and [blinded release packet](audit/check-replication.zip) |

The two manuscripts contain the same science. Author approval, credit for previous contributions, rights and financial eligibility remain open. No independent human verification is claimed. Read the [submission and fee checklist in Russian](submission/README.ru.md) before choosing one journal. No public release or submission is implied.
