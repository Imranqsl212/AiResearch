# What a passing test can miss when language models choose Python defaults

**Author edition · 22 December 2026**

[Read the paper](../../output/Intent/Study.pdf) · [Article source](article.md) · [Methods appendix](supplement.md) · [Results in Russian](../../output/Intent/README.md) · [Before submission](AUTHOR_CHECKS_RU.md)

The [public registration](https://doi.org/10.17605/OSF.IO/XQ6EU) covers the 30-library experiment. The analysis estimates disagreement with explicit reference behavior under a known sampling rule. No developer's intention was measured. The repository contains the evidence and working drafts for author review. The DOI identifies the plan only.

## Start with a concrete case

Open [Explorer.html](../../output/Intent/Explorer.html) in a browser. On tomli-w, swap the probability rows and inspect both prompts. Compare the check on a short string with the result after writing and reading a string containing a carriage return and a line feed. The last row gives the separate preservation check on 236 strings drawn from toml-test. Expand **Compare matched runs** to see whether removing the code changes the selected file. The button **Open all five schedules on natsort** shows the primary decision, a repeat, the table without code, the Boolean response and the additional reasoning profile for the same evidence. The two columns exchange probability lines or menu entries. The displayed percentages use exact outputs. Then open the MessagePack replay and select Kombu 5.6.0 as the receiver. Try the mapping as the second input to see what happens to the Python type. The page reads embedded data and makes no inference requests.

For a code check, extract [S8](../../output/Intent/S8_File.zip) into a new directory. Run the following inside it with CPython 3.11. The walkthrough uses only standard-library functions and archived measurements.

~~~sh
python3.11 -ISB walkthrough.py
python3.11 -ISB verify_counts.py
python3.11 -B -S -m paper.caller_study.revision.intent.offline all
~~~

[Full replication instructions](REPLAY.md) include the optional comparison against 30 original response streams. [S9](../../output/Intent/S9_File.zip) has a [separate offline workflow](REPOSITORIES.md). Do not extract S8 and S9 on top of each other. For new evaluations see [the benchmark](BENCHMARK.md) and its [local archive](../../output/Intent/Benchmark.zip). The scoring key is separate from the messages.

## Trace the evidence

All table paths in the next column start at [Statistics](../../output/Intent/Statistics). Study outcomes come from these records, never from the example answers in unit tests.

| Question | Where to check |
|---|---|
| What was fixed before collection? | [Submitted answers](osf_answers.json), [public receipt](publication.json), [local specification](PROTOCOL.md), Panel/panel.json, packages.json and models.json |
| Which projects and dependencies were new? | Panel/eligibility.csv, Panel/reuse.csv and Panel/public_frames.json |
| Which calls ran and what did they return? | Receipts/P01.json through P30.json and Diagnostics/call_index.csv |
| Were any choices missing or invalid? | Prospective/jobs.csv and each mode’s *_ledger.csv. The primary schedule has three profiles with 2,076 planned requests each. |
| What changed in the runtime? | [Rnj-1 compatibility record](LOADER.md), Prospective/fingerprints.json and Diagnostics/exact_bounds.csv |
| What happened to the primary hypothesis? | Prospective/contrasts.csv, Prospective/by_project.csv, Prospective/controls.csv and Diagnostics/exact_fractions.csv, Diagnostics/bootstrap_audit.csv |
| What could a simple rule do? | Prospective/risks.csv and Prospective/blocks.csv |
| Which changes could pass a check? | [Definitions](CONSEQUENCES.md), [severity](PASSING.md), Diagnostics/passing.csv, Diagnostics/transitions.csv, Diagnostics/order_by_project.csv, Diagnostics/order_intervals.csv and Diagnostics/toml_example.json |
| What happens when the output is read again? | Readback, Diagnostics/alternate_endpoints.csv and Diagnostics/readback_switches.csv |
| Do the P03 writers preserve text from an outside suite? | [TOML test strings](TOML_FIXTURES.md), TOML, Diagnostics/toml_summary.csv, Diagnostics/toml_strings.csv and Diagnostics/toml_effects.csv |
| Which checks matched public JSON bodies? | [HTTPX replay](HTTPX_PUBLIC.md), PublicBodies, Diagnostics/httpx_public_summary.csv and Diagnostics/httpx_public_pairs.csv |
| What happened in the extra runs? | Diagnostics/secondary_by_project.csv, Diagnostics/secondary.csv, [response limits](FORMATS.md) and [repeat analysis](REPEATS.md). These comparisons cannot replace the primary one. |
| Why are there two definitions of four correct? | Legacy/layout_groups.csv, Legacy/layout_matrix.csv, Legacy/layout_summary.csv and Legacy/robustness.csv |
| Can a client check accept both encodings? | [Kombu replay](KOMBU.md), Kombu, Legacy/Witness/consumers.csv and Diagnostics/kombu_receivers.csv |
| How much depends on the mix of the 15 older profiles? | [Tag weighting](FAMILY_WEIGHTS.md), Legacy/profile_weights.csv and Legacy/layout_groups.csv |
| What arrived in an isolated web application? | [HTTPX versions and inputs](HTTPX.md), HTTPX and Diagnostics/httpx_receivers.csv |
| What do public tests say? | Repositories/timeline.json, Repositories/FINDINGS.md, Repositories/continuation.csv, Repositories/inventory.csv and Repositories/audit_commits.csv |

All 14,534 scheduled calls ended with an execution record. The 6,228 main responses and 7,902 responses in the repeat, no-code and Boolean comparisons all parsed. In the separate Olmo 3 Think run, 394 of 404 final answer fields were empty. Nine of ten usable choices were controls. The one usable inference response does not support a quality comparison. [The response audit](../../output/Intent/Statistics/Diagnostics/format_checks.csv) separates the unit penalty from conditional loss on valid pairs. S8 includes the underlying finish codes.

The registration prespecified an improvement in **hidden minus stated** loss. The observed signed difference was −0.75 percentage points. The abstract reports the same result as an increase in disagreement after disclosure. The estimate includes the documented loader adjustment. The bounds for excluding all adapted replies keep the original three-profile target. The two-profile mean answers a separate question.

The earlier [14-release study](../extension/README.md) and [373-position interim study](../github_sample/README.md) retain their original cutoffs. The [public GitHub plan](https://github.com/Imranqsl212/AiResearch/blob/b8ad3d1191c6d64736d56aad60cfa73fb192c6ce/paper/caller_study/revision/github_sample/PROTOCOL.md) followed the first 373 acquisition records. The full position list, later positions and additional sensitivity filters are distinguishable in S9. No model was asked to edit the sampled repositories.

## Review the editorial files

[The PLOS ONE inventory](../../output/Intent/PLOS_ONE/upload_manifest.csv) refers to twelve supporting files. The [archive guide](PLOS_ARCHIVES.md) explains the split. [The Vector inventory](../../output/Intent/Vector/upload_manifest.csv) refers to nine supporting files, graphical material and a [blank corresponding-author profile](../../output/Intent/Vector/Corresponding_author_profile.docx). Complete that form privately. The Vector title page groups the disclosures for author confirmation. The PLOS ONE submission system takes funding information separately from the manuscript. Use one inventory at a time. The annotated reader PDF, private reviewer packets, instructions for authors and hash lists are separate from the submission drafts.

Run these checks offline at the root of a public checkout. The [public checksums](../../output/Intent/Public.sha256) cover the manuscripts, figures, full supplements and selected supporting materials. The [author inventory](../../output/Intent/Checksums.sha256) also covers the private review packets and five duplicate upload parts.

~~~sh
(cd paper/caller_study/output/Intent && shasum -a 256 -c Public.sha256)
python3.11 -B -S -m unittest discover -s paper/caller_study/revision/intent -t . -q
python3.11 -ISB paper/caller_study/revision/intent/verify_article.py
python3.11 -ISB paper/caller_study/revision/intent/cross_files.py paper/caller_study/output/Intent --local
~~~

To rebuild the five PLOS ONE upload parts from the published S2 and S3 archives, run the following commands. Only the full author workspace has the private packets required for `python3.11 -B -S -m paper.caller_study.revision.intent.guide --verify`.

~~~sh
mkdir -p .research-state/intent-20261222
python3.11 -B -S -m paper.caller_study.revision.intent.submission_files build
python3.11 -B -S -m paper.caller_study.revision.intent.submission_files verify
python3.11 -ISB paper/caller_study/revision/intent/cross_files.py paper/caller_study/output/Intent --local --split
~~~

The [manuscript check](verify_article.py) compares the five main-text tables, all numbers in the abstract and selected narrative claims against CSV files without importing the analysis or typesetting code. You can also pass three arguments, the path to article.md, the Statistics directory from extracted S8 and the results directory from extracted S9. The script checks the author edition before journal-specific editing.

For the masked arithmetic check, give only the privately held `Independent/recount.zip` to the independent analyst before they see the paper. Preserve the returned CSVs and script unmodified. The comparison below reads only the three forms and never runs the returned code. Replace both example paths with local paths outside the article folders.

~~~sh
python3.11 -B -S -m paper.caller_study.revision.intent.audit compare paper/caller_study/output/Intent/Statistics/Prospective /path/to/returned-forms /path/to/new-comparison.csv
~~~

A matched calculation cannot establish who performed it. The separate subjective rating materials require an appropriate process before recruitment. No developer ratings are included in this edition. The local evidence has no public data DOI. The OSF identifier belongs to the protocol alone.
