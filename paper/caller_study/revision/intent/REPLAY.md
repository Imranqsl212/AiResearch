# Recomputing the client experiment

This is the analysis supplement for *What a passing test can miss when language models choose Python defaults*. The [OSF registration](https://doi.org/10.17605/OSF.IO/XQ6EU) covers the new panel only. This local review copy is pending rights and author checks. It contains neither model weights nor installable distributions of the client libraries.

## Four examples in one minute

Use CPython 3.11 after extracting the archive. The following example uses the standard library, opens only local files and requires no installation.

```sh
python3.11 -ISB walkthrough.py
```

The script follows two Olmo 3 answers to their exact TOML documents, checks both request hashes and parses the documents again. It also compares two recorded MessagePack decoding options and checks two saved HTTPX releases against the same two public JSON payloads from three [Starlette test changes](https://github.com/Kludex/starlette/commit/24de2bfc8aa99a084a9b4fcfab1e52d7a6747cd9). See S5 for the original source hashes, line numbers and encoder checks. The walkthrough reads the saved in-process WSGI responses. See HTTPX.md in the source folder for the optional wheel experiment. No application or third-party repository test runs in this offline demonstration. A fourth check follows the two choices through the Kombu 5.6.0 reader. See KOMBU.md in the source folder for the upstream test reference and optional isolated replay. We selected these examples retrospectively.

## Recalculate the principal numbers directly

Run `python3.11 -ISB verify_counts.py` in the extracted S8 directory. This short standard-library script reads the original reply streams, maps letters and Boolean values to the two files and checks the ledger pointers and selected files. It then prints the primary estimate, the two percentile endpoints, and repeated file switches with and without the code. For the repeat, compare the switch totals within each run with the changes across runs at fixed row order. Each set contains two different word orders, so it contributes two opportunities for a change at fixed order. It uses exact rational arithmetic and checks selected outputs against the recorded references. It assumes the recorded prompt coordinates and this edition's coverage. It does not recalculate the full prompt text. The longer check below addresses those details. This is another internal calculation, separate from the request for a human recount.

For Olmo 3 Think the same script counts exact empty strings separately from malformed nonempty answers, groups them by finish code and verifies the reported token count at each length stop. In this edition 374 final fields were empty at the 768-token limit and another 20 were empty with a stop code. The ten usable choices include nine controls. None of the 44 hidden or 88 stated prompts produced a file choice. These two 100% losses reflect the scoring convention. The one valid decision in 176 posterior prompts cannot support a comparative performance claim. See Diagnostics/format_checks.csv, FORMATS.md and Table S7.10d.

## Offline replay

Extract this archive into an empty directory. From the directory containing this file, use CPython 3.11 on Linux or macOS. The analysis uses the standard library and reads archived measurements. Run one command at a time.

```sh
python3.11 -B -S -m paper.caller_study.revision.intent.offline all
python3.11 -B -S -m unittest discover -s paper/caller_study/revision/intent -t . -q
```

Use a specific stage in place of `all` to split work into smaller jobs. The output states which files match the provided tables. No installation or model inference is performed. The tests use simulated choices in memory only. They are excluded from every analysis. CPython 3.11 is required for the registered random draws and reproducible numeric formatting. Archives record exact bytes with LF line endings.

| Stage | What it checks |
|---|---|
| integrity | File hashes against SHA256SUMS.txt. Consistency does not authenticate the authors. |
| clients | OSF commitments, generated source code, two independent process records per client and agreement with explicit calls. |
| readers | Stored parser outcomes and key-order sensitivity. Native equality was recorded before JSON serialization. |
| legacy | Masked packet, five model tag groups with alternative weights, fixed release tasks, historical call chains, reader links, numerical margins, original and alternative groupings, paired intervals and the MessagePack example. |
| models | Launch order and hashes, model metadata, missing or invalid responses, controls, primary result, project contrasts and supplementary schedules. |
| extras | Direct enumeration, bootstrap ranks and full empirical distributions, unadapted-loader bounds, directional paired transitions, readback, alternative endpoints, a future planning simulation, secondary controls, repeated layout pairs with and without source code, the Starlette, public HTTPX, external TOML string and Kombu comparisons from retained transcripts and the offline explorer. |

The table in `Statistics/Diagnostics/planning.csv` is an exploratory design calculation. It draws whole paired project contrasts with replacement from the pilot, preserving the fixed profile mean when all three are available. It omits profiles with missing primary-arm results. The simulations use seed 133782 and the same nested sample sizes for each profile. The reported 95th percentile is order statistic 9,500 among 10,000 absolute deviations from the pilot mean. The 2.5-point precision goal is half the original design benchmark. This calculation neither expands the observed sample nor measures the power of the completed experiment.

The following descriptive tables were added after inspecting the completed primary result. All refer to the original panel.

* `position_cells.csv` contains all combinations of assignment, first menu letter and first probability row. Its 27 informative projects contribute the same number of observations to every cell. A value of −1 means there are no probability lines.
* `matched_presentations.csv` pairs the same task under each row order with the rate-only prompt. A group of two holds the assignment fixed and requires both menus. A group of four crosses both menus and assignments. For 0 or 1 the posterior group has the same size as the original. The row marked both combines the two posterior groups, doubling the number of required correct answers.
* `source_overview.csv` compares each change of file under the same probability row exchange with and without source code. It counts pairs rather than individual prompts. SOURCE_CHECK.md documents when this analysis was selected.
* In `repeat_overview.csv` and `repeat_presentations.csv`, columns ending in `_row` apply only to the posterior line exchange. The exploratory split by row position distinguishes choosing the first row twice from choosing the second twice. Each comparison requires valid pairs in both runs. The `same_` columns count the intersection with the same two choices. Zeroes on the other axes are structural.
* `order_by_project.csv` counts file changes under a swap of the two posterior rows. First and second count switches in which the chosen file always appeared on the corresponding row. Stable files appear once on each row. In `order_intervals.csv`, net10 is the change in the expected false-pass rate, presented in percentage points. The underlying integer count in order_by_project.csv is in tenths of an event. Each interval resamples intact projects or dependency groups. This examination of row direction and uncertainty is exploratory.
* `profile_sensitivity.csv` shows the effect of dropping each of the three fixed profiles in turn, and of restricting the mean to those meeting all control thresholds. The controls row can duplicate an omission. The interval always resamples projects, keeping the specified models fixed. No subset forms an alternative primary test.

The earlier 60-installation check can also be replayed with `python3.11 -B -S Inputs/headline.zip --json`. Its original source is [available separately](https://github.com/Imranqsl212/AiResearch/tree/8b1358ec0385cbb4c14917580d6ef56a5a478e24/paper/astra_tse). `Inputs/check-7b.zip` contains the 5,760 masked responses. `Inputs/provided-result.json` is the output of the supplied exploratory script, never the source of the tabulated estimates. `layout_recount.py` reconstructs a second calculation directly from the recovered sequence. The two programs share inputs and research assistance.

For additional verification, place the original S2_File.zip and S3_File.zip together in a directory named previous outside the extraction. The standard replay uses compact answer streams from those archives and both full MessagePack source streams. This optional command instead rechecks all 30 relevant streams, including request digests and terminal chains.

```sh
python3.11 -B -S -m paper.caller_study.revision.intent.offline deep --archive-dir ../previous
```

For a short check, append `--lane c7-aid`. Stream names are the basenames in `Statistics/Legacy/cells` that contain a hyphen, without the .json suffix. The original archive is larger than the subset. This reconstruction selects the exact scheduled historical cells. It never samples responses.

## Reading the files

* `Statistics/Panel/public_frames.json` preserves public identifiers and the checksums of the source lists used to check project reuse. The normalized-name and pinned dependency check is in history.py. Match the fixed_700 digest to S9 inputs/roster.csv. An absence of target overlap is no guarantee about training data, related owners or code ancestry.
* The local notes CONSEQUENCES.md and REPEATS.md record the scope and timing of two descriptive extensions to the reporting of paired changes. The latter was written after examining the first two primary profiles and before submitting repeat prompts.
* `Benchmark.zip` contains a second, standalone scoring implementation and all primary messages with a separate key. The extras step regenerates the messages, verifies the benchmark and compares losses, controls and missing outcome bounds. Only the original three tested profiles enter the registered contrast.
* `Inputs/Executions` contains both client passes and a minimal record of technical exceptions. The study counts the complete passes once. `Statistics/Receipts` links those outcomes to the source, argument list and driver. `Statistics/Readback` holds the extra parsing results.
* A job with a `bundle` field in local.json is one of three schedules on a shared allocation. The parent submission time, bundle fingerprint and notebook hash stay the same in the three records. A suffix t, r or v denotes code removal, repeat or Boolean response. series_set.py reconstructs all three manifests and the source, and checks the parent hash. Each schedule starts a fresh service with a separate ledger. There is no shared chat history. Reasoning uses a separate allocation.
* `Inputs/Runs` contains the machine and profile information, raw final replies in compressed JSON lines, and timing and manifest records. Each launch is followed by its terminal result if one exists. The final reply is the only text used for scoring. No private reasoning text or account credentials are needed. Hardware and time reports come from the execution environment. Local hashes cannot independently certify them.
* `Statistics/Prospective/main_ledger.csv` uses file indices 0 and 1. A denotes `flip`, B the opposite. The first printed letter is A at `menu=0`. `first` is the first posterior row by file. Values 1 and 9 in `rate` denote tenths. `obs=2` denotes a shared calibration. A factor of −1 is inapplicable. X marks a received invalid answer, ? an unknown result. Only the hidden-minus-stated panel row in `contrasts.csv` is primary. Loss columns ending in pct use percentages, differences ending in pp use percentage points. Blank cells indicate unavailable or inapplicable statistics. Boolean answers in the separate value task map back to the equivalent source letter. Raw answers remain unchanged.
* `Statistics/Diagnostics` holds pair, consistency, check-size and decomposition tables. The value −1 in the summary's shared column includes all projects. In the layout table, first=−1 denotes the stated rate, 0 and 1 the two posterior orders, and 2 success across both orders. `mask_possible` describes the offered files. An actual false pass requires choosing the wrong output for the same request. Simulated placement of checks uses different inputs from the single registered check.
* `Statistics/Diagnostics/passing.csv` separates expected mismatches on files passing and failing the fixed check. The two conditional columns use different denominators. `passing_order.csv` measures how this joint probability changes when exchanging the posterior lines. See `PASSING.md` for the exploratory plan.
* `Statistics/Diagnostics/format_checks.csv` verifies the additional schedules directly from physical file choices, using integer loss units. Base means the matched primary prompt. Alt means the comparison. Length counts terminal length stops. Retained percentage is the planned weight with two valid answers. The conditional percentages use that weight as denominator. Upper and lower columns let invalid or absent responses take any loss from zero to one. See `FORMATS.md` in the source directory.
* `Statistics/Legacy` uses the separate older design. `numbers` gives the rate. `aligned` adds posterior probabilities in menu order. `literal_posterior` varies the order independently. The panel called `original` groups both rates and both assignments at fixed menu. `presentations` groups both menus and assignments at a fixed rate. `Witness` links real recorded answers to the two executed files and the downstream decoder. The full S1–S6 materials remain separate.
* `Explorer.html` opens locally. It has no external dependencies or data submission. Changing a control looks up a stored choice or computes a simple rule. In the library view, Compare matched runs aligns one original pair of prompts with available supplementary conditions by design coordinates. The Boolean reply is reconstructed from the physical setting. Invalid and missing answers remain distinct. The viewer never sends a new request to a model. The button **Open all five schedules on natsort** shows the different interfaces for the same pair. The reasoning profile seldom provided a usable final answer. For that comparison, inspect the counts before interpreting the losses.

An optional test uses Node.js and its built-in modules to exercise the interactive display without a web server. It instantiates the viewer with a small simulated document tree and visits all model, library and prompt combinations for the primary inference arms. It also checks the 15 historical profiles against the three receivers, validates the probability-line swaps and tests the linked supplementary messages. It checks display logic, not pixel layout. No part of the statistical replay requires Node.js.

~~~sh
node paper/caller_study/revision/intent/test_viewer.cjs Explorer.html
~~~

## Do the supplements refer to the same records?

For an optional check across the study, keep all the supporting ZIP files for one edition together in a directory, with names such as S1_File.zip. Leave S8_File.zip there as well. Extract its cross_files.py and invoke it on that directory, substituting its path for FILES.

~~~sh
python3.11 -ISB cross_files.py FILES
~~~

The script reads compressed data without writing to disk or importing archived programs. It recognizes the edition with S10 through S12 automatically. It checks 47 response streams against S4, the original summary digests used in S5 and the measurement records carried into S8. Across S6 and S9 it compares all 373 original repository records byte for byte, all 128 search pages, the 17 files of earlier choices and the complete ordered list of 700 positions. It checks that S9 continues with the next position. It links the 504 expectations and 79 requests used in the additional HTTPX comparison to four S9 tables. HTTPX_PUBLIC.md in the source directory describes that check. It does not inspect the S7 PDF or rerun any experiments. A match is evidence of consistency across these files. It does not establish when the records were produced.

## Re-execution versus recalculation

For the TOML comparison, see `paper/caller_study/revision/intent/TOML_FIXTURES.md`. The offline stage recalculates both the preservation results and the effect of the recorded switches without downloading any fixtures or importing a third-party reader.

The programs under `paper/caller_study/revision/intent` preserve the inputs, manifests, client and prompt generators, scoring and worker source. To materialize only the input files, run `python3.11 -B -S -m paper.caller_study.revision.intent.panel NEW_DIRECTORY` with a new, empty destination. The frozen `panel.json` is the ordered project record. `packages.json` and `models.json` pin releases and weights. The isolated measurement driver is specific to macOS. Execution of third-party code requires an appropriate isolated environment and review of the source licenses. The default replay imports none of those packages.

`PROTOCOL.md` describes the design. `osf_answers.json` and `publication.json` record the OSF submission and its status. `LOADER.md` describes the Rnj-1 technical issue and the compatibility check. Rerunning model inference would create new observations outside the registered window. The offline commands reproduce the analysis of the recorded answers, without claiming identical new generations.
