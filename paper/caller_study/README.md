# What a passing test can miss when language models choose Python defaults

**Author edition · 22 December 2026.** [Illustrated article](output/Intent/Study.pdf) · [Read as text](revision/intent/article.md) · [Explore the measured choices](output/Intent/Explorer.html) · [Technical appendix](output/Intent/S7_File.pdf) · [Replication guide](revision/intent/README.md) · [Результаты на русском](output/Intent/README.md)

The [OSF registration](https://doi.org/10.17605/OSF.IO/XQ6EU) covers a controlled experiment on 30 Python libraries. Three profiles returned 6,228 primary responses, including controls. Telling the models how reliably an example represented a request increased expected disagreement from 34.17% to 34.92%. A simple rule given the same rate achieved 9.33%. One profile required a loader adjustment and missed one control threshold. The planned improvement did not occur.

In a separate comparison, swapping two probability lines changed the chosen file in 271 of 1,368 pairs. In 191 of those switches both files passed a fixed test but differed on other inputs. In a six-library repeat, 50 of 52 switches recurred in the same direction. On 236 additional strings from toml-test, the two TOML writers disagreed in the characters recovered from three strings. This was an exploratory check. The [repository study](output/Intent/Statistics/Repositories/FINDINGS.md) now accounts for all 700 selected positions. It completed 523 scans, of which 74 projects in the assertion-enriched group provided 466 eligible JSON expectations. These are tests of local conventions. No sampled repository was edited.

Download [S8 with the experiment and replay code](output/Intent/S8_File.zip), [S9 with the repository study](output/Intent/S9_File.zip) or the [standalone benchmark](output/Intent/Benchmark.zip). Check the files against the [public SHA-256 list](output/Intent/Public.sha256). The DOI identifies the plan only. The manuscripts for [PLOS ONE](output/Intent/PLOS_ONE/Manuscript.docx) and [Vector](output/Intent/Vector/Manuscript_Vector.docx) require [author approval and release checks](revision/intent/AUTHOR_CHECKS_RU.md). Earlier editions below preserve their original evidence and stopping points.

## Interim GitHub study on 373 positions

**Expanded GitHub study, author review.** [Illustrated paper](output/Expanded/Study.pdf) · [PLOS ONE](output/Expanded/PLOS_ONE/Manuscript.docx) · [Vector](output/Expanded/Vector/Manuscript_Vector.docx) · [Analysis](output/Expanded/Statistics/FINDINGS.md) · [S6](output/Expanded/S6_File.zip) · [Guide](revision/github_sample/README.md)

We scanned 302 additional repositories. Of these, 61 in the assertion sample supplied 392 eligible JSON expectations. Local selection reduced mean mismatch from 44.08% to 17.49%. Collection stopped after 373 of 700 planned attempts. The observed projects form a selected subset. The [protocol](https://github.com/Imranqsl212/AiResearch/blob/b8ad3d1191c6d64736d56aad60cfa73fb192c6ce/paper/caller_study/revision/github_sample/PROTOCOL.md) became public during collection, after those 373 records were saved.

## Earlier extended edition

**Extended review.** [Illustrated paper](output/Extended/Study.pdf) · [PLOS ONE](output/Extended/PLOS_ONE/Manuscript.docx) · [Vector](output/Extended/Vector/Manuscript_Vector.docx) · [Author guide](revision/extension/README.md) · [S5 replay](revision/extension/REPLAY.md)

The extended edition adds a prospectively specified comparison on public repository tests, five simple rules, sensitivity analyses and a targeted literature review. It retains S1–S4 from the earlier work. The external panels use static source analysis. A returned scoring table matched all 1,680 counts for the two designated 7B profiles. The comparison covers saved replies only.

## Previous combined edition

**Combined review, 22 December 2026.** [Illustrated paper](output/Combined/Study.pdf) · [Editable PLOS ONE manuscript](output/Combined/PLOS_ONE/Manuscript.docx) · [Editable Vector manuscript](output/Combined/Vector/Manuscript_Vector.docx) · [Tables](output/Combined/Statistics) · [Guide](revision/README.md)

The combined manuscript includes 15 configurations, the interrupted supplementary batch and the original study below. For the full release sequence, use [the combined replay instructions](revision/REPLAY.md). The two raw follow-up archives are local review copies pending clearance.

## Initial three-profile study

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
