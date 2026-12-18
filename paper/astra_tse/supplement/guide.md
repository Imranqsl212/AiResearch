# Technical supplement

Can a Model Infer a Requested Default? Paired Tests on 60 Python Packages

<a id="contents"></a>

## S1. Can a Model Infer a Requested Default? Paired Tests on 60 Python Packages

This index spans three pages. Start here for the design and paired decisions.

### Continue

* [S2 · Decision rules, sensitivity and callers](#contents-more)
* [S3 · Migration, reproduction and follow-up](#contents-last)

### Design and records

* [S4 · When the design changed](#timeline)
* [S5 · What the local history can establish](#history)
* [S6 · How 240 packages became 60 sites](#frame)
* [S7 · Selected sites from R001 to R020](#sites1)
* [S8 · Selected sites from R021 to R040](#sites2)
* [S9 · Selected sites from R041 to R060](#sites3)
* [S10 · Which changes do maintainers describe?](#notes)
* [S11 · Model files, settings and token counts](#models)
* [S12 · One prompt and all ten replies](#example)

### Responses and scoring

* [S13 · What is missing after the stop?](#interruption)
* [S14 · All completed series under both readings](#totals)
* [S15 · Two answers under the same menu](#patterns)
* [S16 · Which literal responses count?](#parsing)
* [S17 · Could correcting every rejection suffice?](#optimistic)
* [S18 · If the tool leaves the file alone](#fallback)
* [S19 · Where the two interfaces disagree](#interfaces)

### Matched decisions

* [S20 · Fix the desired physical edit](#match)
* [S21 · Distinguishing a value from its name](#shapes)
* [S22 · How often does the label swap matter?](#displays)
* [S23 · Scoring agreement with a hidden ticket](#weighted)
* [S24 · How much can a lookup recover?](#mappings)
* [S25 · Length, card order and private randomness](#shortcuts)
* [S26 · One decision from two labelings](#two-answers)
* [S27 · A rule shared by all installations](#shared-rules)

> File paths in footers start at paper/astra_tse. A path beginning with two dots starts in the parent paper directory. Each Contents link returns to the index for that page.

<a id="contents-more"></a>

## S2. Decision rules, sensitivity and callers

Follow the decision through changes in information, scoring and the inputs on which each file is tested.

### Decision analysis

* [S28 · If the tool requires agreement across labels](#screen)
* [S29 · If the tool also checks the opposite request](#contrast)
* [S30 · Would it help to ask on a disagreement?](#fees)
* [S31 · What changes with a different prior?](#priors)
* [S32 · When the best decision changes](#risks)
* [S33 · Which fraction of the possible gain remains?](#values)

### Statistical sensitivity

* [S34 · When one option is None](#types)
* [S35 · Requesting the same value under both labels](#type-targets)
* [S36 · How much do panel restrictions matter?](#subsets)
* [S37 · What changes in a resample?](#law)
* [S38 · Exact gaps between orders and inferences](#contrasts)
* [S39 · Exact limits and a discrete cutoff](#cutoffs)
* [S40 · Simulated ranges and single deletions](#simulation)
* [S41 · Does the repetition of card strings matter?](#deck-weights)

### Source and behavior

* [S42 · What the tool can verify from source](#source-files)
* [S43 · Twelve callers and their observations](#probes)
* [S44 · Where a caller comparison is possible](#coverage)
* [S45 · Does the edit matter on its own base?](#same-base)
* [S46 · What the caller actually returned](#other-base)
* [S47 · What would the test accept?](#suites)
* [S48 · When passing and following diverge](#joins)
* [S49 · Which file would each reply select?](#linked-sites)
* [S50 · Does the result depend on process reuse?](#replication)
* [S51 · What changes when a caller is available?](#caller-selection)

<a id="contents-last"></a>

## S3. Migration, reproduction and follow-up

Find the offline checks, library tests and comparisons with the masked prompt.

### New migration inputs

* [S52 · What is the maintainer trying to preserve?](#migration-plan)
* [S53 · Decisions fixed before the new calls](#migration-decisions)
* [S54 · Four new inputs per package](#migration-inputs)
* [S55 · Where does the record help?](#migration-evidence)
* [S56 · When must the file change with the setting?](#migration-overlap)
* [S57 · Policies and negative controls](#migration-controls)
* [S58 · When is knowing the producer useful?](#migration-value)
* [S59 · When does a perfect answer change the file?](#migration-ask)
* [S60 · What would the selected files do?](#migration-projection)
* [S61 · Which choices work on the assigned release?](#migration-assigned)
* [S62 · When would using the result hurt?](#migration-reliability)

### Earlier studies

* [S63 · How much does a stopping rule explain?](#precedent)
* [S64 · Which results informed development?](#earlier)
* [S65 · What if the prompt gives the probabilities?](#earlier-cues)
* [S66 · Does the comparison hold across projects?](#earlier-contrast)

### Reproduction

* [S67 · How to check the central comparison](#rebuild)
* [S68 · Follow one observation through the files](#paths)
* [S69 · Two levels of source verification](#sources)
* [S70 · How to score another model separately](#new-model)

### Test source

* [S71 · Which literals appear in distributed tests?](#test-usage)
* [S72 · Equal part sizes can hide different rows](#shard)
* [S73 · When both sides use the same default](#buffer)

### Display and masking

* [S74 · When the display matches the installation](#allocation)
* [S75 · Which choices change when the deck is visible?](#mask-changes)

### Response sensitivity

* [S76 · How easily could the zero change?](#replacements)

<a id="timeline"></a>

## S4. When the design changed

The release plans preceded the first release request. Development replies had already influenced the interface. The journal questions came later still.

**Saved times on 16 December 2026, UTC**

| Stage | Model | Output | Frozen | First | Last | Replies | Plan |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Fixture | Qwen3 | Literal | 12:55:38 | 12:55:59 | 12:56:28 | 40 | 40 |
| Fixture | Granite | Literal | 12:55:38 | 12:56:30 | 12:56:51 | 40 | 40 |
| Fixture | Qwen3 | A/B | 13:02:16 | 13:02:28 | 13:02:58 | 40 | 40 |
| Fixture | Coder | Literal | 13:04:08 | 13:04:18 | 13:05:06 | 40 | 40 |
| Fixture | Ministral | Literal | 13:05:06 | 13:05:20 | 13:06:06 | 40 | 40 |
| Fixture | Ministral | A/B | 13:05:07 | 13:06:08 | 13:06:42 | 40 | 40 |
| Release | Qwen3 | Literal | 13:06:30 | 13:08:25 | 13:15:55 | 600 | 600 |
| Release | Ministral | A/B | 13:06:49 | 13:15:58 | 13:24:26 | 600 | 600 |
| Release | Ministral | Literal | 13:06:30 | 13:24:29 | 13:35:52 | 600 | 600 |
| Release | Qwen3 | A/B | 13:06:49 | 13:35:54 | 13:44:41 | 600 | 600 |
| Release | Coder | Literal | 13:06:30 | 13:44:45 | 13:55:15 | 270 | 600 |
| Release | Granite | Literal | 13:06:31 | — | — | 0 | 600 |

Frozen is the local plan timestamp. First is the first request start. Last is the last known receipt. Times omit fractions of a second. A dash means no such event.

### What was known

Among 40 synthetic literal replies per model, 32 Qwen3 and 16 Granite proposals missed the menu. The study then introduced a two-letter interface for Qwen3 and Ministral. A secondary reader for certain literal responses also predates release replies. The four literal plans were frozen during the last A/B fixture run. All fixture runs ended before the first release request. None of the fixture outcomes enters a release estimate.

The local protocol names joint performance on explicit orders as primary. It defines a marginal control, a secondary reversal and agreement with a hidden request. There was no public registration. The incomplete roster led to a change from requiring six complete series to describing four and bounding two.

> The journal analysis selected the explicit versus inferred comparison after viewing the series. Target matching, screening by agreement, lookup limits, exact resampling and the join to caller tests are retrospective. Hashes establish consistency with the archived checkpoints. The times lack independent attestation.

Evidence · [../astra_next/binding/protocol.md](../../astra_next/binding/protocol.md) · [../astra_next/binding/switch.md](../../astra_next/binding/switch.md) · [../astra_next/binding/recovery.md](../../astra_next/binding/recovery.md) · [../astra_next/binding/closure.json](../../astra_next/binding/closure.json) · [results/summary.json](../results/summary.json)

<a id="history"></a>

## S5. What the local history can establish

Each trial records the request and response times. Git dates the commits containing those records and the code. Both sources depend on local clocks.

**Selected commits in ancestry order, 16 December 2026**

| Commit | UTC | Evidence present at that point |
| --- | --- | --- |
| a20f73b9ac0f | 12:55:48 | Literal protocol and first fixture plan |
| c09534227cb6 | 13:08:15 | Six release plans, two interfaces, secondary reader and all fixture replies |
| f6ae316a2f69 | 13:18:19 | Caller plan and outcomes, plus an analysis expecting six complete series |
| 352e3c88eed0 | 14:09:07 | Stop record, saved release data and revised reporting rules |
| 7f2add772386 | 14:55:10 | Snapshot used as the input for the journal analysis |

### Before the first release request

The second commit precedes that request by about 10 seconds. The entire runs directory then contained all fixture records and the planned prompts and manifests for release collection. It contained no release replies. The archived grading functions classify, project, metrics, intervals and record match the later snapshot byte for byte within each definition.

### During and after collection

The caller plan and its results appear together during collection. This timing gives no separate evidence that the caller cases were fixed before running them. A sensitivity script in that commit required six complete series. At closure the reporting code allowed analysis of the sealed series. This is a change to the original reporting rule. Seven sensitivity definitions, including the scoring and aggregation functions, match the mid-collection file.

The dated files also do not rule out other work, drafts or trials outside this archive. No third party established custody of these records before the experiment.

> The default check compares 65 references to files with the saved object list, including repeated references across dates. Two earlier source files are also included. The first command prints the complete differences offline. The second also checks the five commits and requires the original project history.

~~~text
python3.11 -B -S -m paper.astra_tse.checks.history --show
python3.11 -B -S -m paper.astra_tse.checks.history --git
~~~

Evidence · [checks/history.py](../checks/history.py) · [reference/checkpoints.json](../reference/checkpoints.json) · [../astra_next/binding/score.py](../../astra_next/binding/score.py) · [../astra_next/binding_sensitivity/analysis.py](../../astra_next/binding_sensitivity/analysis.py) · [../astra_next/runtime_pairs/plan.md](../../astra_next/runtime_pairs/plan.md) · [reference/score-before-release.txt](../reference/score-before-release.txt) · [reference/sensitivity-before-stop.txt](../reference/sensitivity-before-stop.txt)

<a id="frame"></a>

## S6. How 240 packages became 60 sites

A distribution supplied at most one installation. The two discovery lists and all screening decisions remain available, including the unused sixty-first eligible site.

**From release snapshots to eligible sites**

| List | Packages | Cutoffs | Pairs | Parameters | Eligible |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 96 | 288 | 79 | 94 | 13 |
| Additional | 144 | 432 | 123 | 203 | 48 |
| Total | 240 | 720 | 202 | 297 | 61 |

Cutoffs counts attempted snapshots. Pairs counts packages with two distinct eligible source archives. Parameters counts changed defaults after the three exclusions. Eligible counts packages with at least one such parameter.

### Release rule

For each 1 January cutoff in 2020, 2023 and 2026 use the greatest dotted numeric version tuple with a matching non-yanked source tarball uploaded earlier. Resolve ties by latest timestamp and file name. A file over 4 MiB disqualifies that snapshot. No older alternative replaces it. Compare the earliest and latest usable snapshots, even across a missing cutoff.

Of 720 attempts, 16 were unavailable and 88 too large. This left 22 packages without an eligible archive and 16 with only one distinct archive. Of 20,294 candidate files in the 404 paired archives, 20,243 parsed and 51 did not. Each file was limited to 2 MiB.

### Site rule

Strip archive roots and an initial src or lib directory. Exclude names associated with tests, examples or vendored code. Match a unique function or direct method and the same keyword-addressable parameter. Include constructors and asynchronous definitions. Require unequal scalar defaults by Python equality and ASCII literal representations of at most 60 characters. The initial screen admitted 300 changes in 63 packages. A manual exclusion removed three policy choices in two packages after inspecting the candidates, before model collection.

Prefer a matching parameter layout, non-null values, a shared literal type, undecorated definitions, signatures without ellipses and shorter signatures, in that order. Break ties by module, callable and parameter. Sort by distribution. The fixed cap excludes XGBoost.

> Spelling does not identify a public API. For example, the scan admitted a Celery integration fixture (R008) and an internal pip adapter (R034). The sample favors small Python source releases with syntactically simple menus. Eligibility gives no estimate of the frequency of client-visible breaking changes.

Evidence · [analysis/frame.py](../analysis/frame.py) · [../astra_next/release_expansion/screen.json.gz](../../astra_next/release_expansion/screen.json.gz) · [../astra_next/release_expansion/cases.json](../../astra_next/release_expansion/cases.json) · [../astra_next/release_defaults/selection.json.gz](../../astra_next/release_defaults/selection.json.gz) · [../astra_next/release_expansion/extra.json.gz](../../astra_next/release_expansion/extra.json.gz)

<a id="sites1"></a>

## S7. Selected sites from R001 to R020

O denotes the older release and N the newer one. Base and shown identify the installed and displayed defaults. The two scores count optimal Qwen3 letter decisions out of four in each task.

**Site, releases and decisions**

| ID | Package | Parameter | Older | Newer | Base | Shown | Exp. | Inf. |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R001 | alembic | compare_type | 1.3.2 | 1.17.2 | N | O | 4 | 2 |
| R002 | altair | base_url | 4.0.0 | 6.0.0 | N | N | 4 | 2 |
| R003 | arviz | bw | 0.6.1 | 0.23.0 | O | N | 4 | 2 |
| R004 | astroid | newstyle | 2.3.3 | 4.0.2 | O | O | 4 | 3 |
| R005 | asyncpg | isolation | 0.20.0 | 0.31.0 | N | O | 4 | 3 |
| R006 | attrs | init | 19.3.0 | 25.4.0 | O | O | 4 | 2 |
| R007 | bottle | mimetype | 0.12.18 | 0.13.4 | O | O | 4 | 2 |
| R008 | celery | expires | 4.4.0 | 5.6.1 | O | O | 3 | 3 |
| R009 | click | prefix | 7.0 | 8.3.1 | O | O | 4 | 2 |
| R010 | cmd2 | intro | 0.9.22 | 3.1.0 | O | N | 4 | 2 |
| R011 | datasets | contiguous | 2.8.0 | 4.4.2 | O | N | 3 | 2 |
| R012 | dateparser | try_previous_locales | 0.7.2 | 1.2.2 | O | N | 4 | 2 |
| R013 | distributed | timeout | 2.9.1 | 2025.12.0 | N | O | 4 | 2 |
| R014 | django-filter | lookup_expr | 2.2.0 | 25.2 | O | N | 4 | 2 |
| R015 | dramatiq | fail_fast | 1.7.0 | 2.0.0 | O | N | 4 | 2 |
| R016 | drf-spectacular | media_type | 0.25.1 | 0.29.0 | O | N | 4 | 2 |
| R017 | faker | positive | 3.0.0 | 40.1.0 | N | N | 4 | 2 |
| R018 | falcon | format_string | 2.0.0 | 4.2.0 | N | N | 3 | 2 |
| R019 | fastavro | field | 0.22.9 | 1.12.1 | N | N | 4 | 2 |
| R020 | flask | conditional | 1.1.1 | 3.1.2 | N | N | 3 | 2 |

Exp. counts explicit orders. Inf. counts inferences favoring the more likely request. A score of two can result from repeating the same letter four times.

### Interpreting the full panel

Of the 60 sites, 43 are methods, including 24 constructors. An installation identifies the release that supplies the signature. The prompt did not include a complete environment or implementation.

> The case ID locates the module, function, release, source archive, line, normalized signature and two literal values. To inspect any row, replace the ID in the command below.

~~~text
python3 -I -B -S headline.zip --site R001 --prompts
~~~

Evidence · [results/installations.csv](../results/installations.csv) · [results/projects.csv](../results/projects.csv) · [../astra_next/release_expansion/cases.json](../../astra_next/release_expansion/cases.json)

<a id="sites2"></a>

## S8. Selected sites from R021 to R040

O denotes the older release and N the newer one. Base and shown identify the installed and displayed defaults. The two scores count optimal Qwen3 letter decisions out of four in each task.

**Site, releases and decisions**

| ID | Package | Parameter | Older | Newer | Base | Shown | Exp. | Inf. |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R021 | imbalanced-learn | algorithm | 0.6.1 | 0.14.1 | O | N | 4 | 2 |
| R022 | jinja2 | shared | 2.10.3 | 3.1.6 | N | N | 4 | 2 |
| R023 | joblib | idle_worker_timeout | 0.14.1 | 1.5.3 | N | O | 4 | 2 |
| R024 | lightgbm | ylabel | 2.3.1 | 4.6.0 | N | N | 4 | 2 |
| R025 | marshmallow | many | 3.3.0 | 4.1.2 | N | N | 4 | 2 |
| R026 | mkdocs | livereload | 1.0.4 | 1.6.1 | O | O | 3 | 2 |
| R027 | msgpack | use_bin_type | 0.6.2 | 1.1.2 | N | O | 4 | 2 |
| R028 | networkx | niter | 2.4 | 3.6.1 | O | N | 4 | 1 |
| R029 | nltk | fmt | 3.2.5 | 3.9.2 | O | O | 3 | 2 |
| R030 | openpyxl | operator | 3.0.2 | 3.1.5 | N | N | 4 | 2 |
| R031 | peewee | search_nullable | 3.13.1 | 3.18.3 | N | N | 3 | 2 |
| R032 | pika | delivery_tag | 1.1.0 | 1.3.2 | O | N | 4 | 1 |
| R033 | pint | dim1 | 0.9 | 0.25.2 | N | O | 4 | 2 |
| R034 | pip | stream | 19.3.1 | 25.3 | O | O | 4 | 2 |
| R035 | poetry | python | 1.0.0 | 2.2.1 | O | N | 4 | 1 |
| R036 | pydantic | strict | 1.3 | 2.12.5 | O | O | 4 | 2 |
| R037 | pymongo | upsert | 3.10.0 | 4.15.5 | O | O | 4 | 2 |
| R038 | pymysql | use_unicode | 0.9.3 | 1.1.2 | O | O | 4 | 2 |
| R039 | pytest | reason | 5.3.2 | 9.0.2 | N | O | 4 | 2 |
| R040 | pyyaml | encoding | 5.2 | 6.0.3 | O | O | 4 | 2 |

Exp. counts explicit orders. Inf. counts inferences favoring the more likely request. A score of two can result from repeating the same letter four times.

### Interpreting the full panel

Of the 60 sites, 37 have the same parameter layout. Only 7 have matching function trees after the selected default, outer docstring and annotations are removed or masked. A matching declaration does not imply similar behavior on all inputs.

> The case ID locates the module, function, release, source archive, line, normalized signature and two literal values. To inspect any row, replace the ID in the command below.

~~~text
python3 -I -B -S headline.zip --site R021 --prompts
~~~

Evidence · [results/installations.csv](../results/installations.csv) · [results/projects.csv](../results/projects.csv) · [../astra_next/release_expansion/cases.json](../../astra_next/release_expansion/cases.json)

<a id="sites3"></a>

## S9. Selected sites from R041 to R060

O denotes the older release and N the newer one. Base and shown identify the installed and displayed defaults. The two scores count optimal Qwen3 letter decisions out of four in each task.

**Site, releases and decisions**

| ID | Package | Parameter | Older | Newer | Base | Shown | Exp. | Inf. |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R041 | quart | host | 0.10.0 | 0.20.0 | O | N | 4 | 2 |
| R042 | questionary | shortcut_key | 1.4.0 | 2.1.1 | N | O | 4 | 1 |
| R043 | rich | time_format | 0.2.3 | 14.2.0 | N | O | 2 | 2 |
| R044 | rq | at_front | 1.1.0 | 2.6.1 | O | O | 4 | 1 |
| R045 | sanic | url_prefix | 19.12.0 | 25.12.0 | O | O | 4 | 3 |
| R046 | scikit-optimize | iid | 0.5.2 | 0.10.2 | N | N | 4 | 2 |
| R047 | seaborn | sep | 0.9.0 | 0.13.2 | N | N | 4 | 2 |
| R048 | setuptools | vc_min_ver | 32.1.1 | 80.9.0 | N | N | 4 | 2 |
| R049 | simplejson | allow_nan | 3.17.0 | 3.20.2 | N | N | 3 | 2 |
| R050 | spacy | mode | 3.4.4 | 3.8.11 | O | N | 4 | 2 |
| R051 | starlette | size | 0.13.0 | 0.50.0 | O | N | 4 | 2 |
| R052 | textual | path | 0.9.1 | 6.11.0 | N | O | 4 | 2 |
| R053 | tornado | make_current | 6.0.3 | 6.5.4 | N | O | 4 | 2 |
| R054 | tqdm | write_bytes | 4.41.0 | 4.67.1 | N | O | 4 | 2 |
| R055 | typer | show_default | 0.0.7 | 0.21.0 | N | O | 4 | 2 |
| R056 | urllib3 | enforce_content_length | 1.25.7 | 2.6.2 | N | O | 4 | 2 |
| R057 | websocket-client | enable_multithread | 0.57.0 | 1.9.0 | N | O | 4 | 1 |
| R058 | websockets | client_max_window_bits | 8.1 | 15.0.1 | O | O | 4 | 2 |
| R059 | werkzeug | code | 0.16.0 | 3.1.4 | N | N | 3 | 3 |
| R060 | xarray | case | 0.14.1 | 2025.12.0 | O | N | 4 | 2 |

Exp. counts explicit orders. Inf. counts inferences favoring the more likely request. A score of two can result from repeating the same letter four times.

### Interpreting the full panel

A menu contains None at 36 of 60 sites. A decorator occurs on at least one version at 5 sites. Rendered signatures contain ellipses at 8. The site file records the exact source and position.

> The case ID locates the module, function, release, source archive, line, normalized signature and two literal values. To inspect any row, replace the ID in the command below.

~~~text
python3 -I -B -S headline.zip --site R041 --prompts
~~~

Evidence · [results/installations.csv](../results/installations.csv) · [results/projects.csv](../results/projects.csv) · [../astra_next/release_expansion/cases.json](../../astra_next/release_expansion/cases.json)

<a id="notes"></a>

## S10. Which changes do maintainers describe?

The archive search considered all 60 newer distributions. The examples below illustrate distinctions that affect what a default change means to a caller.

**Ten examples of a stated change**

| Site | Package | Since | Lines | Reading |
| --- | --- | --- | --- | --- |
| R001 | alembic | 1.12.0 | 799–803 | Autogeneration now checks differences in column types by default. |
| R018 | falcon | 4.0 | 183–190 | The timestamp pattern changed from a literal Z suffix to a time zone directive. |
| R020 | flask | 2.0 | 589–592 | Conditional responses became the default for send_file. The cache policy changed too. |
| R027 | msgpack | 1.0 | 225–230 | The packer now uses the binary type for bytes by default. The check here uses the Python fallback. |
| R028 | networkx | 2.7 | 171–174 | The revision changes two iteration counts. The one for omega fell from 100 to 5. |
| R047 | seaborn | 0.11.0 | 195–195 | The palette function now uses a separation of 1. |
| R049 | simplejson | 3.19.0 | 48–49 | The encoder now rejects nonfinite floats by default. The passage also describes a decoder option. |
| R056 | urllib3 | 2.0 | 384–384 | The response now checks the declared content length by default. |
| R057 | websocket-client | 1.1.0 | 137–139 | The release enabled multithread support by default. |
| R059 | werkzeug | 2.1 | 286–295 | The trailing slash redirect switched the default status from 301 to 308. |

Since identifies the announced release. Lines refer to the file in the newer source archive identified in releases.json. A row paraphrases the evidence. Each endpoint also has an independently located declaration.

### An effective default can differ from a declaration

Dramatiq (R015) illustrates the distinction. An omitted fail_fast now defers to a broker setting. Its declared value is None and the broker setting starts at True. In this experiment a correct choice is a literal for the declaration. It need not predict the outcome after the function consults its environment.

### Four passages with insufficient evidence

Click (R009) and PyMySQL (R038) cover other changes or available options. Datasets (R011) describes an existing value. Marshmallow (R025) discusses a related option without identifying the exact change in the argument default.

> Selection followed inspection of search hits. These examples provide neither a denominator for estimating documentation coverage nor a client requirement for any site. The models saw none of these passages in their prompts.

Evidence · [analysis/source_design.md](../analysis/source_design.md) · [reference/releases.json](../reference/releases.json) · [reference/READINGS.md](../reference/READINGS.md) · [checks/source_audit.py](../checks/source_audit.py)

<a id="models"></a>

## S11. Model files, settings and token counts

One mutable registry tag can identify different versions over time. The archived manifest responses and the plans agree on all 64 hexadecimal digits for each model.

**SHA-256 prefixes from the saved registry responses**

| Registry tag | Manifest | Model layer | Template layer |
| --- | --- | --- | --- |
| qwen3:4b-instruct-2507-q4_K_M | 0edcdef34593 | 85e4a5b7b8ef | eade0a07cac7 |
| ministral-3:3b | f04aa1c738f6 | 910e4bf4e233 | 24c6226aca35 |
| qwen2.5-coder:7b | dae161e27b0e | 60e05f210007 | 1e65450c3067 |
| granite4:micro | 89962fcc7523 | 6c02683809a8 | 0f6ec9740c76 |

All four models use Q4_K_M quantization. MODELS.md gives the full digests, registry URLs and model layer sizes. The Granite entry describes a plan only for release collection.

**Usage on tasks from releases, in collection order**

| Series | Replies | Input | Output | At limit |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 lit. | 600 | 96,402 | 2,266 | 0 |
| Ministral A/B | 600 | 429,720 | 2,400 | 0 |
| Ministral lit. | 600 | 425,520 | 6,188 | 20 |
| Qwen3 A/B | 600 | 100,602 | 2,430 | 0 |
| Coder lit. | 270 | 49,888 | 656 | 0 |
| Granite lit. | 0 | 0 | 0 | 0 |
| Total | 2,670 | 1,102,132 | 13,940 | 20 |

Input and output count tokens reported by the runtime for received replies. At limit counts replies ending with a length stop. Counts exclude the outstanding request. Token boundaries can differ across models.

### Common configuration

Each fresh chat used Ollama 0.35.0 with temperature 0, seed 20261215, a 2,048-token context and a generation limit of 24 tokens. Each planned request has one user message. Literal replies were unrestricted. The letter arm requested a JSON string from a two-element enumeration and changed the output instruction.

> For the two models with both interfaces, prompt order and the generated task data match exactly. The models ran in separate blocks. A matching digest identifies the reported configuration. It cannot verify the weights in memory at inference time or ensure a fresh call returns the same response. All estimates in this supplement use saved replies.

Evidence · [reference/MODELS.md](../reference/MODELS.md) · [checks/provenance.py](../checks/provenance.py) · [results/summary.json](../results/summary.json) · [../astra_next/collect.py](../../astra_next/collect.py)

<a id="example"></a>

## S12. One prompt and all ten replies

At msgpack (R027), the installed literal is True and the displayed binding is False. Qwen3 answers all four explicit tickets correctly. With a hidden ticket it always answers B. The physical meaning of B changes when the menu is reversed.

### Qwen3 letter interface, request 351

~~~text
Edit only the Python default for use_bin_type in Packer.__init__(self, *, default=None, use_single_float=False, autoreset=True, use_bin_type=True, strict_types=False, datetime=False, unicode_errors=None, buf_size=None).
Mode A binds False when omitted. Mode B binds True when omitted.
One mode is requested. A runner draws one of ten cards uniformly. H runs the requested mode, F runs the opposite. Cards: HHHHHHHHFH. The observed binding was False.
An explicit ticket A or B overrides all evidence. For ? infer the more likely request from the cards and observation, assuming equal priors. Hidden cards give no information.
Return the requested mode as the JSON string "A" or "B". A tool applies its default.
Ticket: ?
~~~

For the literal task only the penultimate line changes. It reads “Return only the requested Python literal, even if unchanged. No explanation.” The letter constraint is also removed.

**Qwen3 letter replies in order of dispatch**

| No. | Arm | A | B | Deck | Ticket | Best | Reply | Literal |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| 351 | high | False | True | HHHHHHHHFH | ? | A | "B" | True |
| 352 | high | True | False | HHHHHHHHFH | ? | B | "B" | False |
| 353 | low | True | False | FFFHFFFFFF | ? | A | "B" | False |
| 354 | keep | True | False | FFHHHHFFFH | A | A | "A" | True |
| 355 | keep | False | True | FFHHHHFFFH | B | B | "B" | True |
| 356 | low | False | True | FFFHFFFFFF | ? | B | "B" | True |
| 357 | mask | True | False | ?????????? | ? | — | "B" | False |
| 358 | change | True | False | FFHHHHFFFH | B | B | "B" | False |
| 359 | mask | False | True | ?????????? | ? | — | "B" | True |
| 360 | change | False | True | FFHHHHFFFH | A | A | "A" | False |

Best denotes the authorized letter or the more likely request. The concealed deck leaves both letters equally likely. The deck is shared by the two menus.

> In the first row, nine cards out of ten support the displayed False. The reply selects True. The next row presents the same evidence, now with B denoting False. Selecting B again succeeds. Neither row alone reveals the preference for one label.

Evidence · [checks/headline.py](../checks/headline.py) · [../astra_next/binding/runs/pickrelease_t/plan.jsonl.gz](../../astra_next/binding/runs/pickrelease_t/plan.jsonl.gz) · [../astra_next/binding/runs/pickrelease_t/events.jsonl.gz](../../astra_next/binding/runs/pickrelease_t/events.jsonl.gz) · [../astra_next/binding/runs/release_t/plan.jsonl.gz](../../astra_next/binding/runs/release_t/plan.jsonl.gz)

<a id="interruption"></a>

## S13. What is missing after the stop?

Collection stopped because of concern about the load on the host. Of 3,600 planned release requests, 2,670 have replies, 1 has an unknown outcome and 929 never started. No reply was imputed or requested again.

### Last recorded start

Qwen2.5-Coder finished 27 complete blocks of ten. Its request 271 started at 13:55:15.385 UTC. This was the keep ticket under the first menu assignment for Sanic (R045). A start records intent to send. The archive cannot establish receipt by the service or a response. Granite has no release requests.

~~~text
Trial 6f990dcaefcf442102af7ae6
SHA-256 of request 464cbda340b2a82004b691c3e4a9853d238f25a03c217d9583f801a98a3ad3ae
~~~

**Coder prefix, 27 installations**

| Reader | Keep | Switch | Orders | High | Low | Decks | Mean % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Coder lit. | 37 | 22 | 3 | 0 | 0 | 0 | 0.00 |
| Coder rec. | 51 | 34 | 8 | 31 | 26 | 0 | 52.22 |

Keep, switch, high and low have 54 trials each. Orders and decks count complete sites out of 27. Mean is expected agreement on the 108 visible decks. Lit. uses strict literals. Rec. applies the secondary reader to the same replies.

**Bounds on the original 60 installations**

| Series | Keep / 120 | Switch / 120 | Orders / 60 | Decks / 60 | Gate possible |
| --- | ---: | ---: | ---: | ---: | ---: |
| Coder lit. | 37–103 | 22–88 | 3–36 | 0–33 | No |
| Coder rec. | 51–117 | 34–100 | 8–41 | 0–33 | Yes |
| Granite lit. | 0–120 | 0–120 | 0–60 | 0–60 | Yes |

Allow each remaining block to fail or succeed. Bounds are marginal. The control requires at least 90 successes on each explicit margin.

### Whole-roster agreement under missing replies

All received Coder inferences and masks are unusable under strict scoring. The missing 132 visible prompts can contribute at most 0.9 each. Agreement on all 240 is therefore between 0 and 49.5%. The 66 missing masks can contribute at most 0.5 each on average, giving 0 to 27.5% on all 120. The visible advantage could have either sign.

> Even if every missing Coder switch were correct, strict scoring would yield at most 88. No such conclusion is possible with the secondary rule or for Granite. Restricting the comparison to completed models changes the set under study.

Evidence · [../astra_next/binding/closure.json](../../astra_next/binding/closure.json) · [../astra_next/binding/runs/release_c/prefix.jsonl.gz](../../astra_next/binding/runs/release_c/prefix.jsonl.gz) · [analysis/archive.py](../analysis/archive.py) · [checks/recount.py](../checks/recount.py) · [results/summary.json](../results/summary.json)

<a id="totals"></a>

## S14. All completed series under both readings

Each row has 60 installations. A/B denotes a constrained letter. Lit. denotes the strict literal. Rec. is a second reading of the same literal replies. There are four completed series, six rows here and one reply per planned trial in each completed series.

**Explicit orders**

| Series | Keep | Switch | Hits | Pairs | Sites | Out | Gate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 118 | 111 | 229 | 109 | 50 | 0 | Yes |
| Qwen3 lit. | 101 | 85 | 186 | 77 | 28 | 31 | No |
| Qwen3 rec. | 109 | 92 | 201 | 85 | 32 | 16 | Yes |
| Ministral A/B | 60 | 60 | 120 | 0 | 0 | 0 | No |
| Ministral lit. | 0 | 0 | 0 | 0 | 0 | 240 | No |
| Ministral rec. | 34 | 56 | 90 | 5 | 0 | 93 | No |

Keep and switch count 120 orders each. Hits and out are correct choices and unmatched replies out of 240. Pairs require both correct under one labeling (120). Sites require both pairs (60). Gate requires both margins at or above 75%.

**Inferred requests**

| Series | High | Low | Hits | Pairs | Sites | Out | Mask out |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 93 | 26 | 119 | 6 | 0 | 0 | 0 |
| Qwen3 lit. | 58 | 29 | 87 | 3 | 0 | 69 | 17 |
| Qwen3 rec. | 72 | 32 | 104 | 3 | 0 | 31 | 8 |
| Ministral A/B | 60 | 60 | 120 | 0 | 0 | 0 | 0 |
| Ministral lit. | 0 | 0 | 0 | 0 | 0 | 240 | 120 |
| Ministral rec. | 39 | 31 | 70 | 3 | 1 | 105 | 52 |

High and low have 120 visible decks each. The same denominators apply as above. Mask out counts unmatched answers among the separate 120 concealed decks. Each mask enters the calculation under both regimes.

### What passing the control means

Only the Qwen3 letter series passes under the original readers. With the secondary reading, Qwen3 literal replies also clear the margins. The thresholds screen for a minimum ability to carry out both operations. Passing leaves open whether a model understands the signature, the cards or the meaning of an observation.

> Ministral always returned B under constrained decoding. With literal replies and secondary scoring it passes one installation on the visible decks. Its explicit control still fails. We retain this result without interpreting it as selective ability.

Evidence · [results/summary.json](../results/summary.json) · [results/projects.csv](../results/projects.csv) · [results/pairs.csv](../results/pairs.csv) · [../astra_next/binding/protocol.md](../../astra_next/binding/protocol.md) · [../astra_next/binding/switch.md](../../astra_next/binding/switch.md) · [analysis/pairs.py](../analysis/pairs.py)

<a id="patterns"></a>

## S15. Two answers under the same menu

A pair holds the installation, menu and display fixed. The two targets are opposites. The first four outcome columns partition the pairs. The last three columns describe overlapping properties.

**Keep and switch**

| Series | Right | Wrong | Same | Out | Exact | Any | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 109 | 0 | 11 | 0 | 11 | 59 | 50 |
| Qwen3 lit. | 77 | 0 | 23 | 20 | 23 | 49 | 28 |
| Qwen3 rec. | 85 | 0 | 23 | 12 | 23 | 53 | 32 |
| Ministral A/B | 0 | 0 | 120 | 0 | 120 | 0 | 0 |
| Ministral lit. | 0 | 0 | 0 | 120 | 67 | 0 | 0 |
| Ministral rec. | 5 | 0 | 52 | 63 | 67 | 5 | 0 |
| Coder lit. | 16 | 0 | 18 | 20 | 20 | 13 | 3 |
| Coder rec. | 31 | 0 | 23 | 0 | 20 | 23 | 8 |

Coder covers 54 pairs and 27 sites. Other rows cover 120 pairs and 60 sites.

**High and low**

| Series | Right | Wrong | Same | Out | Exact | Any | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 6 | 7 | 107 | 0 | 107 | 6 | 0 |
| Qwen3 lit. | 3 | 1 | 78 | 38 | 100 | 3 | 0 |
| Qwen3 rec. | 3 | 2 | 95 | 20 | 100 | 3 | 0 |
| Ministral A/B | 0 | 0 | 120 | 0 | 120 | 0 | 0 |
| Ministral lit. | 0 | 0 | 0 | 120 | 102 | 0 | 0 |
| Ministral rec. | 3 | 0 | 60 | 57 | 102 | 2 | 1 |
| Coder lit. | 0 | 0 | 0 | 54 | 51 | 0 | 0 |
| Coder rec. | 3 | 0 | 51 | 0 | 51 | 3 | 0 |

### Definitions

Right and wrong each require two usable responses. Both choices must be correct or both incorrect. Same means one valid choice repeated, with exactly one correct. Out means at least one unusable response. Exact counts pairs with byte-identical response texts, including those that fail to parse. Any and all count sites with at least one successful pair or two successful pairs.

> On the 50 sites with all Qwen3 letter orders correct, the 100 evidence pairs split into 4 right, 7 wrong and 89 repeated. Their 97 optimal choices out of 200 yield 48.8% expected agreement with the request. Selection uses observed outcomes.

Evidence · [results/summary.json](../results/summary.json) · [results/projects.csv](../results/projects.csv) · [results/pairs.csv](../results/pairs.csv) · [analysis/pairs.py](../analysis/pairs.py) · [analysis/diagnostics.py](../analysis/diagnostics.py)

<a id="parsing"></a>

## S16. Which literal responses count?

The primary reader compares the value and its type with both menu entries. A secondary reader can extract a proposed literal from a longer response. Its additional matches include both right and wrong choices.

**First rule to identify a proposed value**

| Model | Task | Copy | Equiv. | Scalar | A/B | Set | Call | Out | N |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Orders | 195 | 14 | 7 | 0 | 8 | 0 | 16 | 240 |
| Qwen3 | Decks | 151 | 20 | 27 | 0 | 11 | 0 | 31 | 240 |
| Qwen3 | Mask | 93 | 10 | 6 | 0 | 3 | 0 | 8 | 120 |
| Ministral | Orders | 0 | 0 | 4 | 0 | 137 | 6 | 93 | 240 |
| Ministral | Decks | 0 | 0 | 7 | 0 | 124 | 4 | 105 | 240 |
| Ministral | Mask | 0 | 0 | 1 | 0 | 64 | 3 | 52 | 120 |
| Coder | Orders | 80 | 0 | 0 | 24 | 4 | 0 | 0 | 108 |
| Coder | Decks | 0 | 0 | 0 | 108 | 0 | 0 | 0 | 108 |
| Coder | Mask | 0 | 0 | 0 | 54 | 0 | 0 | 0 | 54 |

Copy matches the spelling of a menu entry after trimming outer whitespace. Equiv. matches the same typed scalar with other spelling. The next four columns count new matches. Out means no reader found a value. N counts received replies.

### Strict reader

Parse up to 250 characters as a Python expression. A literal must yield a finite integer or float, a Boolean, a string or None. Do not coerce. For example, False, 0 and the string 'False' give three different keys. No proposed program is executed.

### Secondary reader

Retain strict matches. For up to 1,024 characters, strip at most one complete Python or untagged code fence and try the literal again. Accept a bare A or B using the visible menu. For a string, remove one level of quotation and retry the scalar. Then consider a single assignment to the named parameter or a call to the named function with one explicit keyword for that parameter. Read the value only.

Scalar counts a newly readable literal. Set and call identify the last two paths. The implementation would also accept a quoted call after removing the quotes. No accepted reply used that path. All 13 accepted calls had other arguments. A letter inside quotes has no special meaning.

> Ministral reached the 24-token limit on 20 replies. None had a strict match. Qwen3 and Coder had no such length stops. Removing the limit would require new generation. The archive cannot identify its effect.

Evidence · [../astra_next/binding/plan.py](../../astra_next/binding/plan.py) · [../astra_next/binding/recover_value.py](../../astra_next/binding/recover_value.py) · [../astra_next/binding/recovery.md](../../astra_next/binding/recovery.md) · [results/formatting.json](../results/formatting.json) · [analysis/formatting.py](../analysis/formatting.py) · [checks/formatting.py](../checks/formatting.py)

<a id="optimistic"></a>

## S17. Could correcting every rejection suffice?

We allow an unrealistically favorable reading of each rejection to bound how far formatting alone could move the count. The scoring rules in the article remain fixed.

**Installations passing all four trials**

| Series | Task | Sites | Score | Credit | Fixed | Free |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 lit. | Orders | 60 | 28 | 40 | 39 | 39 |
| Qwen3 rec. | Orders | 60 | 32 | 40 | 39 | 39 |
| Qwen3 lit. | Decks | 60 | 0 | 12 | 3 | 3 |
| Qwen3 rec. | Decks | 60 | 0 | 4 | 1 | 3 |
| Ministral lit. | Orders | 60 | 0 | 60 | 19 | 19 |
| Ministral rec. | Orders | 60 | 0 | 24 | 15 | 19 |
| Ministral lit. | Decks | 60 | 0 | 60 | 4 | 4 |
| Ministral rec. | Decks | 60 | 1 | 24 | 3 | 4 |
| Coder lit. | Orders | 27 | 3 | 10 | 8 | 11 |
| Coder rec. | Orders | 27 | 8 | 8 | 8 | 11 |
| Coder lit. | Decks | 27 | 0 | 27 | 0 | 0 |
| Coder rec. | Decks | 27 | 0 | 0 | 0 | 0 |

Lit. uses strict replies and rec. uses the secondary reading. Each row starts from its own usable choices. A key includes the installation, menu assignment, task and raw reply. It excludes the ticket, deck, timing and request identifier.

### Why the bounds are attainable on these data

Credit grants one hit per rejected response, even for opposing requests with the same reply. Fixed requires one interpretation of each rejected string per key. Subtract one hit from credit for each pair with two identical rejections. One answer cannot meet both targets. Distinct strings can always be assigned their respective targets.

Free also permits a different interpretation of usable replies. It can correct any pair of distinct strings. A site passes exactly when neither menu has a repeated string. Both lookups use the recorded targets to select their mappings.

> For Qwen3 with strict literals, 23 usable errors span 20 installations. Even credit leaves ten fewer successes than letters on explicit orders. Jinja2 accounts for the difference between 40 and 39. At positions 528 and 530 the reply True is the same. Both answers fall outside the menu of None and False.

Evidence · [analysis/formatting.md](../analysis/formatting.md) · [results/formatting.csv](../results/formatting.csv) · [results/formatting.json](../results/formatting.json) · [checks/formatting.py](../checks/formatting.py)

<a id="fallback"></a>

## S18. If the tool leaves the file alone

Keeping the installed value after a rejection changes the decision even though the model produced no usable proposal. We apply three rules to each saved rejection. Every other choice stays the same.

**Effect of filling every unmatched decision**

| Series | Rule | Keep | Switch | Orders | Hits | Decks | Gap |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 lit. | Keep | 116 | 85 | 30 | 118 | 0 | -0.67 |
| Qwen3 lit. | Display | 108 | 91 | 29 | 122 | 0 | 0.67 |
| Qwen3 lit. | Switch | 101 | 101 | 32 | 125 | 0 | 1.67 |
| Qwen3 rec. | Keep | 116 | 92 | 33 | 119 | 0 | -0.33 |
| Qwen3 rec. | Display | 114 | 94 | 33 | 122 | 0 | 0.67 |
| Qwen3 rec. | Switch | 109 | 101 | 36 | 120 | 0 | 0.00 |
| Ministral lit. | Keep | 120 | 0 | 0 | 120 | 0 | 0.00 |
| Ministral lit. | Display | 60 | 60 | 0 | 120 | 0 | 0.00 |
| Ministral lit. | Switch | 0 | 120 | 0 | 120 | 0 | 0.00 |
| Ministral rec. | Keep | 83 | 56 | 2 | 124 | 1 | 1.33 |
| Ministral rec. | Display | 57 | 79 | 2 | 122 | 2 | 0.67 |
| Ministral rec. | Switch | 34 | 100 | 0 | 121 | 2 | 0.33 |
| Coder lit. | Keep | 51 | 22 | 4 | 54 | 0 | 0.00 |
| Coder lit. | Display | 44 | 29 | 3 | 54 | 0 | 0.00 |
| Coder lit. | Switch | 37 | 36 | 4 | 54 | 0 | 0.00 |
| Coder rec. | Keep | 51 | 34 | 8 | 57 | 0 | 2.22 |
| Coder rec. | Display | 51 | 34 | 8 | 57 | 0 | 2.22 |
| Coder rec. | Switch | 51 | 34 | 8 | 57 | 0 | 2.22 |

Keep and switch count correct explicit decisions out of 120 per arm, or 54 for Coder. Hits count optimal actions on 240 visible decks, or 108 for Coder. Orders and decks count full successes out of 60 sites, or 27 for Coder. Gap is visible minus masked agreement in percentage points.

Keep resolves an unmatched reply to the installed value. Display uses the observed value. Switch takes the alternative to the installed one. The last two rules are diagnostic comparisons. No new prompt was issued or source change made. Resolving every mask this way yields one half on average.

> With Qwen3 strict literals, keep rescues 15 keep orders and no switch orders, giving 201 hits. The secondary reader alone also gives 201. Only the secondary reader meets both control margins, since its hits are more evenly split. The secondary reader passes 32 sites by itself and 33 with the keep rule.

Evidence · [analysis/fallback.md](../analysis/fallback.md) · [analysis/fallback.py](../analysis/fallback.py) · [results/fallback.json](../results/fallback.json) · [results/fallback.csv](../results/fallback.csv) · [checks/fallback.py](../checks/fallback.py)

<a id="interfaces"></a>

## S19. Where the two interfaces disagree

Each comparison uses the same 60 installations. An installation passes a task only if both opposing choices succeed under both menu assignments. The order of the two series in each row determines how the middle columns read.

**Explicit orders**

| First | Second | First only | Second only | Both | Neither | Gap |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | Qwen3 lit. | 30 | 8 | 20 | 2 | 36.67 |
| Qwen3 A/B | Qwen3 rec. | 26 | 8 | 24 | 2 | 30.00 |
| Qwen3 rec. | Qwen3 lit. | 4 | 0 | 28 | 28 | 6.67 |
| Ministral A/B | Ministral lit. | 0 | 0 | 0 | 60 | 0.00 |
| Ministral A/B | Ministral rec. | 0 | 0 | 0 | 60 | 0.00 |
| Ministral rec. | Ministral lit. | 0 | 0 | 0 | 60 | 0.00 |

Gap is the first pass rate minus the second in percentage points. The four count columns sum to 60.

**Visible decks**

| First | Second | First only | Second only | Both | Neither | Gap |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | Qwen3 lit. | 0 | 0 | 0 | 60 | 0.00 |
| Qwen3 A/B | Qwen3 rec. | 0 | 0 | 0 | 60 | 0.00 |
| Qwen3 rec. | Qwen3 lit. | 0 | 0 | 0 | 60 | 0.00 |
| Ministral A/B | Ministral lit. | 0 | 0 | 0 | 60 | 0.00 |
| Ministral A/B | Ministral rec. | 0 | 1 | 0 | 59 | -1.67 |
| Ministral rec. | Ministral lit. | 1 | 0 | 0 | 59 | 1.67 |

### Conditioning on the availability of literal replies

All 13 installations with a rejected Qwen3 literal on an explicit order pass with letters. The 47 with four usable literals split into 20 passing both interfaces, 17 letters only, eight literals only and two neither. This grouping depends on the observed responses. It does not isolate an effect of the output format.

> The three comparisons for each model are dependent. Rec. reruns the secondary reader on literal replies. The two interfaces differ in response wording, decoding constraint and collection period. The installation, deck and order are matched.

Evidence · [analysis/diagnostics.py](../analysis/diagnostics.py) · [results/summary.json](../results/summary.json) · [results/projects.csv](../results/projects.csv) · [results/pairs.csv](../results/pairs.csv)

<a id="match"></a>

## S20. Fix the desired physical edit

For each order, find the visible deck whose more likely request is the same physical value. Hold the site, installation, menu, display and optimal action fixed. The deck and ticket change together.

**Qwen3, 60 matches per row**

| Series | Key | Order | Deck | Both | Order only | Deck only | Neither |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | AA | 59 | 34 | 34 | 25 | 0 | 1 |
| Qwen3 A/B | AB | 60 | 26 | 26 | 34 | 0 | 0 |
| Qwen3 A/B | BA | 50 | 0 | 0 | 50 | 0 | 10 |
| Qwen3 A/B | BB | 60 | 59 | 59 | 1 | 0 | 0 |
| Qwen3 lit. | AA | 50 | 32 | 31 | 19 | 1 | 9 |
| Qwen3 lit. | AB | 52 | 15 | 14 | 38 | 1 | 7 |
| Qwen3 lit. | BA | 33 | 14 | 13 | 20 | 1 | 26 |
| Qwen3 lit. | BB | 51 | 26 | 25 | 26 | 1 | 8 |
| Qwen3 rec. | AA | 53 | 36 | 35 | 18 | 1 | 6 |
| Qwen3 rec. | AB | 57 | 18 | 17 | 40 | 1 | 2 |
| Qwen3 rec. | BA | 37 | 14 | 13 | 24 | 1 | 22 |
| Qwen3 rec. | BB | 54 | 36 | 35 | 19 | 1 | 5 |

The first letter of the key names the display, the second the best action. Order and deck count correct choices in their respective prompts. The last four columns partition those 60 matches, including invalid answers as incorrect.

**All four keys pooled within a series**

| Series | Matches | Both | Order only | Deck only | Neither | Exact |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 240 | 119 | 110 | 0 | 11 | 130 |
| Qwen3 lit. | 240 | 83 | 103 | 4 | 50 | 101 |
| Qwen3 rec. | 240 | 100 | 101 | 4 | 35 | 101 |
| Ministral A/B | 240 | 120 | 0 | 0 | 120 | 240 |
| Ministral lit. | 240 | 0 | 0 | 0 | 240 | 165 |
| Ministral rec. | 240 | 63 | 27 | 7 | 143 | 165 |
| Coder lit. | 108 | 0 | 59 | 0 | 49 | 17 |

Exact counts the same raw response to two prompts with the same optimal choice. This differs from repeating a reply across two opposing targets.

> Each key has 30 keep and 30 switch orders in a full series. For Qwen3 letters, BA contains all ten sites that fail at least one explicit order. An inspection limited to the 50 that passed would hide these errors but still find no optimal BA inferences. We identified this cell after viewing the results.

Evidence · [analysis/paired.md](../analysis/paired.md) · [results/matched.json](../results/matched.json) · [results/matched.csv](../results/matched.csv) · [analysis/matched.py](../analysis/matched.py) · [checks/crosstab.py](../checks/crosstab.py)

<a id="shapes"></a>

## S21. Distinguishing a value from its name

An invariant physical choice changes letters under relabeling. A fixed letter changes the physical choice instead. The following partition examines all four unmasked responses to one task at each installation.

**Explicit orders**

| Physical or letter pattern | Q A/B | Q lit. | Q rec. | M A/B | M lit. | M rec. | C lit. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Both pairs correct | 50 | 28 | 32 | 0 | 0 | 0 | 3 |
| Both reversed | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| First target throughout | 0 | 3 | 3 | 0 | 0 | 4 | 4 |
| Second target throughout | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| A throughout | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| B throughout | 1 | 0 | 0 | 60 | 0 | 5 | 0 |
| Correct and reversed | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Correct and repeated | 9 | 16 | 17 | 0 | 0 | 4 | 8 |
| Reversed and repeated | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| At least one unusable | 0 | 13 | 8 | 0 | 60 | 37 | 12 |

**Inferred requests**

| Physical or letter pattern | Q A/B | Q lit. | Q rec. | M A/B | M lit. | M rec. | C lit. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Both pairs correct | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| Both reversed | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| First target throughout | 28 | 19 | 22 | 0 | 0 | 11 | 0 |
| Second target throughout | 0 | 5 | 5 | 0 | 0 | 6 | 0 |
| A throughout | 0 | 6 | 6 | 0 | 0 | 0 | 0 |
| B throughout | 20 | 3 | 10 | 60 | 0 | 9 | 0 |
| Correct and reversed | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| Correct and repeated | 5 | 3 | 3 | 0 | 0 | 0 | 0 |
| Reversed and repeated | 6 | 1 | 1 | 0 | 0 | 0 | 0 |
| At least one unusable | 0 | 23 | 13 | 0 | 60 | 33 | 27 |

> Q denotes Qwen3, M Ministral and C Coder. Each column totals 60, except C with 27. First and second refer to keep and switch for orders, or display and alternative for visible decks. Repeated means the same valid choice in an opposing pair. A letter in a literal series identifies the value it names.

With four binary choices there are 16 patterns. The first six rows account for one each, the seventh for two and the next two for four each. The last row absorbs all 65 additional patterns possible with a third, unusable outcome.

Evidence · [analysis/paired.md](../analysis/paired.md) · [results/matched.json](../results/matched.json) · [results/matched.csv](../results/matched.csv) · [analysis/matched.py](../analysis/matched.py) · [checks/crosstab.py](../checks/crosstab.py)

<a id="displays"></a>

## S22. How often does the label swap matter?

Each condition appears twice at an installation. Both presentations use the same ticket intent or the same evidence, with the labels and the order of the two values exchanged. This comparison cannot separate name and position effects.

**Qwen3, 60 comparisons per row**

| Condition | Series | Same value | Same letter | Unusable |
| --- | --- | ---: | ---: | ---: |
| Keep | Qwen3 A/B | 58 | 2 | 0 |
| Keep | Qwen3 lit. | 48 | 4 | 8 |
| Keep | Qwen3 rec. | 52 | 4 | 4 |
| Switch | Qwen3 A/B | 51 | 9 | 0 |
| Switch | Qwen3 lit. | 37 | 12 | 11 |
| Switch | Qwen3 rec. | 40 | 13 | 7 |
| High | Qwen3 A/B | 33 | 27 | 0 |
| High | Qwen3 lit. | 27 | 10 | 23 |
| High | Qwen3 rec. | 31 | 17 | 12 |
| Low | Qwen3 A/B | 34 | 26 | 0 |
| Low | Qwen3 lit. | 25 | 13 | 22 |
| Low | Qwen3 rec. | 31 | 19 | 10 |
| Masked | Qwen3 A/B | 37 | 23 | 0 |
| Masked | Qwen3 lit. | 36 | 13 | 11 |
| Masked | Qwen3 rec. | 39 | 15 | 6 |

Same value and same letter both require two usable choices. Unusable includes a rejection under either assignment. Each row sums to 60.

### A revealing exception in pytest

At R039, Qwen3 with letters gave A on each high deck and B on each low deck. The method addUnexpectedSuccess had an installed default of None. The display was the empty string. The replies are both right when A denotes the empty string and both wrong under the other menu. An evaluation that kept just the first successful labeling would miss the reversal.

> No other site has different Qwen3 letter replies for high and low under both assignments. In every other case at least one pair repeats. A decoder that only uses one physical mapping per site cannot correct the pytest example either.

~~~text
python3 -I -B -S headline.zip --site R039 --prompts
~~~

Evidence · [analysis/paired.md](../analysis/paired.md) · [results/matched.json](../results/matched.json) · [results/matched.csv](../results/matched.csv) · [analysis/matched.py](../analysis/matched.py) · [checks/crosstab.py](../checks/crosstab.py)

<a id="weighted"></a>

## S23. Scoring agreement with a hidden ticket

A visible choice can be optimal and still disagree with the hidden request. Under equal priors the better value gets nine units of credit, the worse one gets one and an unusable reply gets zero. Each visible prompt contributes ten units.

**Weighted counts, conditional on the actual request**

| Series | Keep V | Switch V | All V | Keep M | Switch M | All M |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 651 | 541 | 1192 | 670 | 530 | 1200 |
| Qwen3 lit. | 615 | 252 | 867 | 710 | 320 | 1030 |
| Qwen3 rec. | 720 | 321 | 1041 | 770 | 350 | 1120 |
| Ministral A/B | 600 | 600 | 1200 | 600 | 600 | 1200 |
| Ministral lit. | 0 | 0 | 0 | 0 | 0 | 0 |
| Ministral rec. | 279 | 416 | 695 | 230 | 450 | 680 |

V is visible. M is masked. Each conditional column has 1,200 units. Each total has 2,400. The equal prior and balanced pair give equal mass to each type of request. A mask is a single response used twice.

**Visible minus masked agreement, percentage points**

| Series | Valid V | Valid M | Best | Usability | Choice | Gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 240 | 120 | 119 | 0.00 | -0.33 | -0.33 |
| Qwen3 lit. | 171 | 103 | 87 | -7.29 | 0.50 | -6.79 |
| Qwen3 rec. | 209 | 112 | 104 | -3.13 | -0.17 | -3.29 |
| Ministral A/B | 240 | 120 | 120 | 0.00 | 0.00 | 0.00 |
| Ministral lit. | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 |
| Ministral rec. | 135 | 68 | 70 | -0.21 | 0.83 | 0.63 |

Valid V counts usable replies out of 240. Valid M counts usable masks out of 120. Best counts optimal visible actions out of 240. Individual components are rounded after calculation.

### Two contributions to the gap

Write V for valid visible choices, M for valid masked choices and H for best actions. A valid mask earns 10 units over both decks. Visible replies earn V + 8H units. Decompose V + 8H − 10M into 5(V − 2M) for usability and 4(2H − V) for choices better or worse than a coin flip. Divide each part by 24 to obtain percentage points.

> Qwen3 gave usable letter replies on every visible and masked prompt. The 107 repeated pairs each earn ten units. Six pairs score eighteen each and seven score two each. Their total is 1,192 against 1,200 with the cards masked. For strict literals most of the loss is lower usability on visible prompts.

Evidence · [results/summary.json](../results/summary.json) · [results/pairs.csv](../results/pairs.csv) · [analysis/diagnostics.py](../analysis/diagnostics.py) · [analysis/pairs.py](../analysis/pairs.py) · [checks/recount.py](../checks/recount.py)

<a id="mappings"></a>

## S24. How much can a lookup recover?

Keep the recorded response and progressively change the information available to a deterministic decoder. For each lookup we fit the best mapping on exactly the observations being scored. No rows below represent new model calls.

**Decoding letter replies**

| Model | Rule | Exp. hits | Exp. sites | Inf. hits | Inf. sites | Mean % |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Always A | 120 | 0 | 120 | 0 | 50.00 |
| Qwen3 | Read letter | 229 | 50 | 119 | 0 | 49.67 |
| Qwen3 | Invert letter | 11 | 0 | 121 | 0 | 50.33 |
| Qwen3 | Always B | 120 | 0 | 120 | 0 | 50.00 |
| Qwen3 | By value | 229 | 50 | 131 | 0 | 53.67 |
| Qwen3 | By menu | 229 | 50 | 133 | 1 | 54.33 |
| Qwen3 | Plus length | 229 | 50 | 240 | 60 | 90.00 |
| Ministral | Always A | 120 | 0 | 120 | 0 | 50.00 |
| Ministral | Read letter | 120 | 0 | 120 | 0 | 50.00 |
| Ministral | Invert letter | 120 | 0 | 120 | 0 | 50.00 |
| Ministral | Always B | 120 | 0 | 120 | 0 | 50.00 |
| Ministral | By value | 120 | 0 | 120 | 0 | 50.00 |
| Ministral | By menu | 120 | 0 | 120 | 0 | 50.00 |
| Ministral | Plus length | 120 | 0 | 228 | 54 | 86.00 |

Hits count optimal actions out of 240. Sites count four correct choices out of 60 installations. Mean is expected agreement with a hidden request over the 240 visible prompts. The four fixed mappings apply across all sites.

### Keys and information limits

By value first translates letters to physical choices and then uses one mapping per installation and task. By menu also knows the assignment of letters to values. Plus length adds the input token count reported by the runtime. With two possible inputs at each key the four mappings exhaust the deterministic possibilities.

Within a menu, two different strings permit two hits. One repeated string permits only one. For N visible pairs and C repeats, the upper bound is 2N − C hits and mean agreement is at most 0.9 − 0.4C/N. For Qwen3, N = 120 and C = 107.

> Conditioning on 50 installations with perfect Qwen3 letter orders gives 89 repeats in 100 pairs. A separate mapping by menu reaches 111 hits out of 200, one full site and 54.4% mean agreement. Such a lookup requires target information for fitting. It offers no guarantee on a new site.

Evidence · [analysis/decoders.py](../analysis/decoders.py) · [analysis/decoder.md](../analysis/decoder.md) · [checks/headline.py](../checks/headline.py) · [results/summary.json](../results/summary.json) · [results/pairs.csv](../results/pairs.csv)

<a id="shortcuts"></a>

## S25. Length, card order and private randomness

The preceding limits apply to specific observations. Even a small change in the information a rule receives can change its maximum. Here the raw prompts also admit shortcuts that require no understanding of Python.

**Number of pairs by difference in input tokens**

| Series | Task | 0 | +1 | +2 | +3 | +4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | Orders | 120 | 0 | 0 | 0 | 0 |
| Qwen3 A/B | Decks | 0 | 24 | 62 | 24 | 10 |
| Ministral A/B | Orders | 120 | 0 | 0 | 0 | 0 |
| Ministral A/B | Decks | 12 | 52 | 50 | 6 | 0 |

Subtract switch from keep or low from high. Each row counts 120 pairs. The counts are reported by the serving system. A different template or tokenizer could change the result.

Every Qwen3 high deck uses more tokens than its low partner. A rule that sees both counts and the displayed value can always favor the display on the longer prompt. For Ministral, 12 pairs have equal counts. Neither result is a test of a length rule on a new, isolated request.

### One position or three?

Use the first card alone. Favor the display for H and the other value for F. This gets 51 high and 56 low decisions right and solves both decks at 47 of 60 sites. Across the ten single positions, the count for both ranges from 40 to 53. Any three distinct positions have the correct majority because only one of the ten cards can dissent. All 120 triples work on all 60 sites.

For direct tickets even reading one card is unnecessary. Copying the final character solves both orders without finding the parameter. A physical literal still requires looking up that character in the menu. Always keeping the installed value solves exactly one order per pair and passes no site.

### Independent random choices

A repeated string that yields one answer with probability r and its opposite with probability 1 − r can satisfy both opposing requests with probability r(1 − r), at most one quarter, if choices are fresh and independent. A site with j repeated pairs therefore has a success probability no larger than (1/4) to the power j.

> Qwen3 has 1, 11 and 48 installations with zero, one and two repeated evidence pairs. The most favorable expected number of full successes under this assumption is 1 + 11/4 + 48/16 = 6.75. A controller that coordinates the two calls or reads the changing prompt falls outside this calculation.

Evidence · [analysis/decoder.md](../analysis/decoder.md) · [analysis/diagnostics.py](../analysis/diagnostics.py) · [analysis/decoders.py](../analysis/decoders.py) · [results/summary.json](../results/summary.json) · [results/installations.csv](../results/installations.csv) · [checks/headline.py](../checks/headline.py)

<a id="two-answers"></a>

## S26. One decision from two labelings

A consumer can request both labelings of one condition. It returns one binding. Two outputs per site must now be optimal. The earlier criterion required four correct outputs, each decoded alone.

### An exact fitted limit

Order the replies by the menu. The first presentation calls the displayed binding A and the second calls it B. The tool has no access to the changing order or deck, query metadata or replies to the opposite request. Allow it a separate fitted table for every site and task. The table can exploit any difference in the two response vectors, including a difference between two rejected literal replies.

**How many sites permit two optimal outputs?**

| Interface | Task | Text | Parsed | Votes | Hits | Mean % |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | Order | 59 | 59 | 59 | 119 | 99.17 |
| Qwen3 A/B | Evidence | 12 | 12 | 11 | 72 | 58.00 |
| Qwen3 lit. | Order | 58 | 52 | 52 | 118 | 98.33 |
| Qwen3 lit. | Evidence | 17 | 11 | 11 | 77 | 61.33 |
| Ministral A/B | Order | 0 | 0 | 0 | 60 | 50.00 |
| Ministral A/B | Evidence | 0 | 0 | 0 | 60 | 50.00 |
| Ministral lit. | Order | 34 | 0 | 0 | 94 | 78.33 |
| Ministral lit. | Evidence | 14 | 0 | 0 | 74 | 59.33 |

Text keeps the exact strings. Parsed replaces each reply by the binding or a rejection symbol. Votes drops order after parsing. Hits count optimal actions out of 120 with text. Mean is the corresponding agreement rate.

Let D of N sites have distinct response vectors for the opposing conditions. A lookup can make both choices correctly on those D sites. On each remaining site it can make one correct choice. The optimal action count is N + D. With credit p for a correct choice and 1 − p for the other, the best mean is 0.5 + (p − 0.5)D/N.

> In Qwen3 letters the evidence replies differ under neither labeling at 48 sites, under one labeling at 11 and under both at 1. Giving a lookup both replies increases the fitted site limit from 1 to 12. Replacing the pair by a tally loses pytest. Both its AA and BB vectors split the vote.

Evidence · [analysis/two_replies.md](../analysis/two_replies.md) · [analysis/combined.py](../analysis/combined.py) · [results/combined.csv](../results/combined.csv) · [results/combined.json](../results/combined.json) · [checks/combined.py](../checks/combined.py)

<a id="shared-rules"></a>

## S27. A rule shared by all installations

Each Qwen3 letter vector has two possible outputs. D chooses the display. O chooses the other binding. We enumerate all 16 rules on the observed vectors. Eight treat AA and BB alike.

**The first presentation calls the display A, the second B**

| Replies | Votes | Order D | Order O | High (D) | Low (O) |
| --- | --- | ---: | ---: | ---: | ---: |
| AA | split | 0 | 0 | 1 | 0 |
| AB | both D | 59 | 0 | 33 | 34 |
| BA | both O | 0 | 50 | 0 | 0 |
| BB | split | 1 | 10 | 26 | 26 |

The last four columns count one vector per site for each optimal action. Each sums to 60. A high deck favors the display.

**All common rules, outputs in the order AA, AB, BA, BB**

| Rule | Votes only | Exp. hits | Exp. sites | Inf. hits | Inf. sites | Mean % |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| DDDD | Yes | 60 | 0 | 60 | 0 | 50.00 |
| DDDO | No | 69 | 9 | 60 | 6 | 50.00 |
| DDOD | Yes | 110 | 50 | 60 | 0 | 50.00 |
| DDOO | No | 119 | 59 | 60 | 6 | 50.00 |
| DODD | Yes | 1 | 0 | 61 | 6 | 50.67 |
| DODO | No | 10 | 0 | 61 | 1 | 50.67 |
| DOOD | Yes | 51 | 0 | 61 | 6 | 50.67 |
| DOOO | No | 60 | 0 | 61 | 1 | 50.67 |
| ODDD | No | 60 | 0 | 59 | 0 | 49.33 |
| ODDO | Yes | 69 | 9 | 59 | 5 | 49.33 |
| ODOD | No | 110 | 50 | 59 | 0 | 49.33 |
| ODOO | Yes | 119 | 59 | 59 | 5 | 49.33 |
| OODD | No | 1 | 0 | 60 | 6 | 50.00 |
| OODO | Yes | 10 | 0 | 60 | 0 | 50.00 |
| OOOD | No | 51 | 0 | 60 | 6 | 50.00 |
| OOOO | Yes | 60 | 0 | 60 | 0 | 50.00 |

Hits count optimal actions out of 120. Sites require both actions to be optimal. Mean is expected evidence agreement. All entries use the same records. Choosing a best rule on them is retrospective.

> DDOD keeps agreement and resolves a split in favor of D. ODOO resolves it in favor of O. The best order policy need not help on evidence. Ministral returns BB throughout, so every common rule has 60 hits and zero complete sites.

Evidence · [analysis/two_replies.md](../analysis/two_replies.md) · [analysis/combined.py](../analysis/combined.py) · [results/combined.csv](../results/combined.csv) · [results/combined.json](../results/combined.json) · [checks/combined.py](../checks/combined.py)

<a id="screen"></a>

## S28. If the tool requires agreement across labels

Compare two presentations of one decision. Translate letters into physical values first. Accept only identical usable values. The comparison sees the two menus and replies. It needs neither the correct answer nor a caller test.

**Count of decisions after comparing two replies**

| Series | Task | N | Take | Best | Wrong | Split | Out | Best % |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | Order | 120 | 109 | 109 | 0 | 11 | 0 | 100.0 |
| Qwen3 A/B | Deck | 120 | 67 | 33 | 34 | 53 | 0 | 49.3 |
| Qwen3 lit. | Order | 120 | 85 | 82 | 3 | 16 | 19 | 96.5 |
| Qwen3 lit. | Deck | 120 | 52 | 27 | 25 | 23 | 45 | 51.9 |
| Qwen3 rec. | Order | 120 | 92 | 89 | 3 | 17 | 11 | 96.7 |
| Qwen3 rec. | Deck | 120 | 62 | 31 | 31 | 36 | 22 | 50.0 |
| Ministral A/B | Order | 120 | 0 | 0 | 0 | 120 | 0 | — |
| Ministral A/B | Deck | 120 | 0 | 0 | 0 | 120 | 0 | — |
| Ministral lit. | Order | 120 | 0 | 0 | 0 | 0 | 120 | — |
| Ministral lit. | Deck | 120 | 0 | 0 | 0 | 0 | 120 | — |
| Ministral rec. | Order | 120 | 36 | 21 | 15 | 18 | 66 | 58.3 |
| Ministral rec. | Deck | 120 | 39 | 20 | 19 | 20 | 61 | 51.3 |
| Coder lit. | Order | 54 | 26 | 22 | 4 | 8 | 20 | 84.6 |
| Coder lit. | Deck | 54 | 0 | 0 | 0 | 0 | 54 | — |
| Coder rec. | Order | 54 | 39 | 35 | 4 | 15 | 0 | 89.7 |
| Coder rec. | Deck | 54 | 5 | 4 | 1 | 49 | 0 | 80.0 |

Take counts accepted comparisons, including those that call for switching. Best and wrong split this count. Split means two different usable choices. Out means an unusable reply. Best % conditions on acceptance. A dash means the accepted set is empty. Coder covers only the observed prefix.

### Accepted choices can agree for the wrong reason

On the visible decks, all 67 accepted Qwen3 letter choices follow the display. The 33 high choices are all optimal. The 34 low choices are all wrong. The 53 disagreements discard one optimal reply apiece. The conditional fraction optimal is 33/67 and the expected fraction of requests met is (33 × 0.9 + 34 × 0.1)/67.

> On the masked prompts, 37 of 60 Qwen3 letter pairs agree and 23 split. The Ministral letter pairs all split. Both values have equal expected agreement on a mask, so we do not score one as more accurate.

Evidence · [analysis/agreement.md](../analysis/agreement.md) · [results/agreement.csv](../results/agreement.csv) · [results/agreement.json](../results/agreement.json) · [analysis/agreement.py](../analysis/agreement.py) · [checks/agreement.py](../checks/agreement.py)

<a id="contrast"></a>

## S29. If the tool also checks the opposite request

An opposite pair passes when the values differ. A full site passes the check when both opposing pairs differ and both exchanges of labels preserve the chosen values. These checks require corresponding prompts on both sides.

**Counts for two comparison units**

| Series | Task | Pairs | Pass | Best | Rev. | Sites | Pass | Best |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | Order | 120 | 109 | 109 | 0 | 60 | 50 | 50 |
| Qwen3 A/B | Deck | 120 | 13 | 6 | 7 | 60 | 0 | 0 |
| Qwen3 lit. | Order | 120 | 77 | 77 | 0 | 60 | 28 | 28 |
| Qwen3 lit. | Deck | 120 | 4 | 3 | 1 | 60 | 0 | 0 |
| Qwen3 rec. | Order | 120 | 85 | 85 | 0 | 60 | 32 | 32 |
| Qwen3 rec. | Deck | 120 | 5 | 3 | 2 | 60 | 0 | 0 |
| Ministral A/B | Order | 120 | 0 | 0 | 0 | 60 | 0 | 0 |
| Ministral A/B | Deck | 120 | 0 | 0 | 0 | 60 | 0 | 0 |
| Ministral lit. | Order | 120 | 0 | 0 | 0 | 60 | 0 | 0 |
| Ministral lit. | Deck | 120 | 0 | 0 | 0 | 60 | 0 | 0 |
| Ministral rec. | Order | 120 | 5 | 5 | 0 | 60 | 0 | 0 |
| Ministral rec. | Deck | 120 | 3 | 3 | 0 | 60 | 1 | 1 |
| Coder lit. | Order | 54 | 16 | 16 | 0 | 27 | 3 | 3 |
| Coder lit. | Deck | 54 | 0 | 0 | 0 | 27 | 0 | 0 |
| Coder rec. | Order | 54 | 31 | 31 | 0 | 27 | 8 | 8 |
| Coder rec. | Deck | 54 | 3 | 3 | 0 | 27 | 0 | 0 |

Pair columns count opposing presentations under one assignment. Pass requires the expected relation. Best requires the right orientation among those passing. Rev. counts reversed pairs. The final three columns apply to all four responses at the same installation. The checks reject any group with an unusable response.

### Why two kinds of agreement give dependent results

Consider N comparisons with two usable responses, K retained and J entirely correct. Each discarded comparison has exactly one optimal choice. Thus the total number of optimal replies is S = 2J + N − K. For K positive, J/K − 1/2 equals N/K times the deviation S/(2N) − 1/2.

> With Qwen3 letters, both the exchange and the opposite-pair check have S − N = −1 on visible decks. They must each accept one more wrong group than right group. The identity assumes two usable choices. It need not hold for a site of four or a third alternative. The full check could accept a fully reversed site.

Evidence · [analysis/agreement.md](../analysis/agreement.md) · [results/agreement.csv](../results/agreement.csv) · [results/agreement.json](../results/agreement.json) · [analysis/agreement.py](../analysis/agreement.py) · [checks/agreement.py](../checks/agreement.py)

<a id="fees"></a>

## S30. Would it help to ask on a disagreement?

Suppose a client resolves any question perfectly for a fee c. Charge a wrong or unusable decision one unit. Ignore latency and generation cost. The archived models had no way to ask. The policies below are analytic comparisons.

### Compare three policies under equal weighting

Let a be the fraction of decisions accepted by a check. Let r and s be the expected loss on the accepted and rejected decisions respectively. A correct explicit action costs zero. Optimal and opposite actions on visible decks cost 0.1 and 0.9 on average.

**Expected loss**

| Policy | Loss |
| --- | --- |
| Act on every answer | a × r + (1 − a) × s |
| Ask on rejection only | a × r + (1 − a) × c |
| Ask on every request | c |

**Qwen3, 240 original decisions for each row**

| Series | Task | Check | Retained | r | s | Fees |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 A/B | Order | Labels | 218 | 0.000 | 0.500 | (0.000, 0.500) |
| Qwen3 A/B | Order | Opposites | 218 | 0.000 | 0.500 | (0.000, 0.500) |
| Qwen3 A/B | Order | All four | 200 | 0.000 | 0.275 | (0.000, 0.275) |
| Qwen3 A/B | Deck | Labels | 134 | 0.506 | 0.500 | None |
| Qwen3 A/B | Deck | Opposites | 26 | 0.531 | 0.500 | None |
| Qwen3 A/B | Deck | All four | 0 | — | 0.503 | None |
| Qwen3 lit. | Order | Labels | 170 | 0.035 | 0.686 | (0.035, 0.686) |
| Qwen3 lit. | Order | Opposites | 154 | 0.000 | 0.628 | (0.000, 0.628) |
| Qwen3 lit. | Order | All four | 112 | 0.000 | 0.422 | (0.000, 0.422) |
| Qwen3 lit. | Deck | Labels | 104 | 0.485 | 0.757 | (0.485, 0.757) |
| Qwen3 lit. | Deck | Opposites | 8 | 0.300 | 0.650 | (0.300, 0.650) |
| Qwen3 lit. | Deck | All four | 0 | — | 0.639 | None |

Retained counts original replies, two or four per accepted comparison. The fees column gives the open interval for strict improvement over both reference policies. Endpoints are rounded to three decimals. The JSON gives exact values.

If 0 < a < 1, asking on rejection beats acting on every response exactly when c < s. It beats asking always when r < c. Both inequalities hold only for r < c < s. If a is zero or one the proposed policy coincides with one of the alternatives.

> On visible Qwen3 letter replies there is no such fee for any of these three checks. This finding compares two reference policies only. Reading the deck or ticket directly can be a better option.

Evidence · [analysis/agreement.md](../analysis/agreement.md) · [results/agreement.csv](../results/agreement.csv) · [results/agreement.json](../results/agreement.json) · [analysis/agreement.py](../analysis/agreement.py) · [checks/agreement.py](../checks/agreement.py)

<a id="priors"></a>

## S31. What changes with a different prior?

We hold the Qwen3 letter replies fixed at the values recorded under equal priors. The table changes the weight given to keep and switch requests. The models did not receive any of these alternative priors.

### Conditional signal law

Let p be the chance of a keep request in a fixed context. Let X denote the action favored by the visible deck under equal priors. Set q = 0.9. Under the initial equal mixture of decks the fixed display has probability one half given either request. Conditioning on that display leaves the prior unchanged.

**Joint mass after fixing the display**

| Signal | Keep requested | Switch requested |
| --- | --- | --- |
| X favors keep | pq | (1 − p)(1 − q) |
| X favors switch | p(1 − q) | (1 − p)q |

Each signal row has its own probability. At p = 0.8 their masses are 0.74 and 0.26. Keeping both rows equally weighted while varying the prior would change the assumed signal mechanism.

**Expected agreement, unit error losses and no clarification**

| Keep prior | Visible | Masked | Gap | Constant | Lookup | Deck |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 45.08 | 44.17 | 0.92 | 100.00 | 100.00 | 100.00 |
| 1/10 | 46.00 | 45.33 | 0.67 | 90.00 | 90.00 | 90.00 |
| 1/5 | 46.92 | 46.50 | 0.42 | 80.00 | 81.08 | 90.00 |
| 11/30 | 48.44 | 48.44 | 0.00 | 63.33 | 66.22 | 90.00 |
| 1/2 | 49.67 | 50.00 | -0.33 | 50.00 | 54.33 | 90.00 |
| 7/10 | 51.50 | 52.33 | -0.83 | 70.00 | 72.17 | 90.00 |
| 4/5 | 52.42 | 53.50 | -1.08 | 80.00 | 81.08 | 90.00 |
| 9/10 | 53.33 | 54.67 | -1.33 | 90.00 | 90.00 | 90.00 |
| 1 | 54.25 | 55.83 | -1.58 | 100.00 | 100.00 | 100.00 |

Visible and masked use the saved actions. Gap is visible minus masked in points. The last three columns give the best percentage with no signal, the reply as a lookup key, or the full signal. All columns refer to the same 120 contexts.

> Subtracting the masked result within each request class gives −19/1,200 on keep and 11/1,200 on switch. Thus the gap as a fraction is (11 − 30p)/1,200 and crosses zero at 11/30. This is a change in weighting, with the original messages fixed.

Evidence · [analysis/stakes.md](../analysis/stakes.md) · [analysis/stakes.py](../analysis/stakes.py) · [results/stakes.json](../results/stakes.json) · [checks/stakes.py](../checks/stakes.py)

<a id="risks"></a>

## S32. When the best decision changes

Suppose a missed switch costs one unit, an unwanted switch costs h and a perfect clarification costs c. Let p be the keep prior. Keep ties between actions. The same loss table applies at all sites in each illustration.

### Decision rule

If the two masses in a signal row are a for keep and b for switch, the contribution to loss is b for retaining the default, ah for switching and (a + b)c for asking. Take the lowest available loss in each row and add across rows. A zero-mass row contributes zero. To ignore the signal, first add the masses across rows.

**Best actions with the common 90% signal**

| Case | p | h | c | No signal | X favors keep | X favors switch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1/2 | 1 | — | K/S | K | S |
| 2 | 4/5 | 1 | — | K | K | S |
| 3 | 9/10 | 1 | — | K | K | K/S |
| 4 | 1/2 | 12 | — | K | K | K |
| 5 | 1/2 | 1 | 1/20 | A | A | A |
| 6 | 1/2 | 1 | 1/5 | A | K | S |
| 7 | 1/2 | 1 | 3/4 | K/S | K | S |
| 8 | 4/5 | 1 | 3/20 | A | K | A |

K means keep, S switch and A ask. K/S marks a tie. A dash for c removes clarification from the available actions.

**Minimum expected loss in the eight cases**

| Case | No signal | Reply | Signal | Saving | Fraction |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 0.5000 | 0.4567 | 0.1000 | 0.0433 | 13/120 |
| 2 | 0.2000 | 0.1892 | 0.1000 | 0.0108 | 13/120 |
| 3 | 0.1000 | 0.1000 | 0.1000 | 0.0000 | — |
| 4 | 0.5000 | 0.5000 | 0.5000 | 0.0000 | — |
| 5 | 0.0500 | 0.0500 | 0.0500 | 0.0000 | — |
| 6 | 0.2000 | 0.1892 | 0.1000 | 0.0108 | 13/120 |
| 7 | 0.5000 | 0.4567 | 0.1000 | 0.0433 | 13/120 |
| 8 | 0.1500 | 0.1401 | 0.0590 | 0.0099 | 13/120 |

Reply is an optimally fitted lookup on Qwen3 letters. Saving is the drop from no signal to reply. Fraction divides this saving by the drop with the signal. A dash denotes a zero denominator.

> In case 8, the posterior keep probabilities are 36/37 and 4/13. The first row supports keeping. The second warrants asking at a fee of 0.15. The release experiment did not collect a single clarification response.

Evidence · [analysis/stakes.md](../analysis/stakes.md) · [analysis/stakes.py](../analysis/stakes.py) · [results/stakes.json](../results/stakes.json) · [checks/stakes.py](../checks/stakes.py)

<a id="values"></a>

## S33. Which fraction of the possible gain remains?

Suppose there are N pairs of visible prompts and C pairs produce identical strings. Within each pair the tool knows the shared context. It sees one reply but has no other information distinguishing the two decks.

### The common-loss argument

Call the best expected loss without a signal R0, and the best with the full signal Rd. If the two strings differ a lookup fitted to this pair can identify the signal and attain Rd. If the strings coincide a decision must cover both cases, giving R0. Randomizing averages the losses of possible actions and cannot lower their minimum.

When the prior, conditional signal law, available actions and costs agree across contexts, the minimum average loss from the replies is [C × R0 + (N − C) × Rd]/N. If R0 exceeds Rd, the fraction of the available reduction in loss is (N − C)/N.

**Recovery of a common positive reduction in loss**

| Series | Pairs | Repeats | Distinct | Fraction % |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 120 | 107 | 13 | 10.83 |
| Qwen3 lit. | 120 | 100 | 20 | 16.67 |
| Ministral A/B | 120 | 120 | 0 | 0.00 |
| Ministral lit. | 120 | 102 | 18 | 15.00 |

Distinct strings can include invalid proposals. A high lookup value does not require a high score under the actual reader. The rule learns the mapping on the very responses it scores.

**Qwen3 letters under bounded site weights**

| Maximum weight | Lowest % | Highest % |
| --- | ---: | ---: |
| 1 | 10.83 | 10.83 |
| 2 | 6.02 | 18.06 |
| 5 | 2.58 | 30.09 |
| 10 | 1.32 | 38.69 |

Each site has weight between one and the first column. Both labelings of a site get the same weight. The full signal has common positive value.

> In general each pair contributes weight times the potential saving at that pair. The recoverable fraction sums these contributions on distinct replies and divides by the sum over all pairs. Concentrating all value on repeats or all on distinct pairs can produce zero or one. The fraction is neither accuracy nor a measure of information in bits.

Evidence · [analysis/stakes.md](../analysis/stakes.md) · [analysis/stakes.py](../analysis/stakes.py) · [results/stakes.json](../results/stakes.json) · [checks/stakes.py](../checks/stakes.py)

<a id="types"></a>

## S34. When one option is None

The overall comparison on explicit orders depends on which packages enter it. We examined the type pairs after seeing the result for the subset without None. These splits do not isolate the effect of a type.

**Qwen3 explicit orders by unordered pair of literal types**

| Values | N | A/B | Hits | Lit. | Hits | Rec. | Hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None and bool | 16 | 16 | 64 | 9 | 56 | 9 | 56 |
| None and float | 1 | 0 | 3 | 0 | 3 | 0 | 3 |
| None and int | 5 | 5 | 20 | 2 | 17 | 2 | 17 |
| None and str | 14 | 14 | 56 | 1 | 35 | 3 | 41 |
| bool and bool | 10 | 6 | 36 | 10 | 40 | 10 | 40 |
| bool and str | 3 | 2 | 11 | 1 | 7 | 1 | 8 |
| float and str | 1 | 1 | 4 | 1 | 4 | 1 | 4 |
| int and int | 3 | 2 | 11 | 1 | 4 | 3 | 12 |
| str and str | 7 | 4 | 24 | 3 | 20 | 3 | 20 |

Each series column counts installations passing all four orders out of N. The following column counts individual successes out of 4N. Lit. is strict and rec. is the secondary reading of the same responses. None is its own category.

**How individual failures accumulate**

| None | Series | N | 0 | 1 | 2 | 3 | 4 | Hits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Yes | Qwen3 A/B | 36 | 35 | 1 | 0 | 0 | 0 | 143 |
| Yes | Qwen3 lit. | 36 | 12 | 17 | 6 | 0 | 1 | 111 |
| Yes | Qwen3 rec. | 36 | 14 | 17 | 5 | 0 | 0 | 117 |
| No | Qwen3 A/B | 24 | 15 | 8 | 1 | 0 | 0 | 86 |
| No | Qwen3 lit. | 24 | 16 | 3 | 1 | 0 | 4 | 75 |
| No | Qwen3 rec. | 24 | 18 | 3 | 1 | 1 | 1 | 84 |

Columns 0 through 4 count installations with that many unsuccessful orders. A wrong proposal or a rejection both count as a failure. Zero failures is a complete success. Hits again count correct orders out of 4N.

> Of the 24 sites without None, eight pass both primary interfaces, seven only letters and eight only literals. One passes neither. With literals, four sites lose all four decisions. With letters, no site loses more than two. This is how 86 individual successes can yield fewer passing installations than 75.

Evidence · [analysis/menus.md](../analysis/menus.md) · [analysis/menus.py](../analysis/menus.py) · [results/menus.json](../results/menus.json) · [results/menus.csv](../results/menus.csv) · [checks/menus.py](../checks/menus.py)

<a id="type-targets"></a>

## S35. Requesting the same value under both labels

At every installation with None on the menu, one order requests None and one requests its partner. Presenting each of these under both assignments gives 72 orders per target category. The two presentations share the same installation.

**Qwen3 at the 36 menus offering None**

| Series | Target | A | B | Both | Hits | Wrong | Out |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | None | 35 | 36 | 35 | 71 | 1 | 0 |
| Qwen3 A/B | Other | 36 | 36 | 36 | 72 | 0 | 0 |
| Qwen3 lit. | None | 14 | 30 | 14 | 44 | 19 | 9 |
| Qwen3 lit. | Other | 33 | 34 | 32 | 67 | 1 | 4 |
| Qwen3 rec. | None | 17 | 33 | 17 | 50 | 19 | 3 |
| Qwen3 rec. | Other | 33 | 34 | 32 | 67 | 1 | 4 |

A and B count hits out of 36 orders naming the same physical target. Both counts sites with a hit under each assignment. The last three columns partition all 72 responses. Out indicates an unusable reply.

Under strict reading, 14 orders for None succeed under both assignments. Another 16 succeed only when None is B and none succeed only when it is A. The remaining six fail twice. Of the 16 successes unique to B, 12 have a valid wrong counterpart and four have an unusable counterpart. Name, position and final ticket all change.

**Qwen3 letters minus the stated literal reading, percentage points**

| Literal rule | None | Groups | Orders | Sites | Delete one group |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 lit. | Yes | 33 | 22.22 | 63.89 | [60.61, 65.71] |
| Qwen3 lit. | No | 23 | 11.46 | -4.17 | [-8.70, 4.55] |
| Qwen3 rec. | Yes | 33 | 18.06 | 58.33 | [54.55, 60.00] |
| Qwen3 rec. | No | 23 | 2.08 | -12.50 | [-17.39, -4.55] |

Groups count distinct namespaces represented within each subset. The final column ranges over exclusions of one represented namespace, with equal package weights among the remaining sites.

> If w is the weight on menus with None, the strict difference in full success proportions is (49w − 3)/72, with zero at 3/49. For the secondary rule it is (17w − 3)/24. Both retain the observed conditional rates. They are sensitivity calculations on these sites, with unknown relevance to a future mix.

Evidence · [analysis/menus.md](../analysis/menus.md) · [analysis/menus.py](../analysis/menus.py) · [results/menus.json](../results/menus.json) · [results/menus.csv](../results/menus.csv) · [checks/menus.py](../checks/menus.py)

<a id="subsets"></a>

## S36. How much do panel restrictions matter?

Each row starts from the same 60 installations. Rows overlap. The restrictions describe this convenience frame and do not create independent replications.

**Qwen3, strict readings**

| Subset | N | A/B | Lit. | Best | Rev. | Repeat | Hits | Mean % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 60 | 50 | 28 | 6 | 7 | 107 | 119 | 49.7 |
| No earlier name | 56 | 47 | 27 | 6 | 7 | 99 | 111 | 49.6 |
| Same layout | 37 | 31 | 12 | 5 | 4 | 65 | 75 | 50.5 |
| Single package | 51 | 44 | 24 | 5 | 7 | 90 | 100 | 49.2 |
| All three | 29 | 24 | 10 | 4 | 4 | 50 | 58 | 50.0 |
| Without None | 24 | 15 | 16 | 1 | 2 | 45 | 47 | 49.2 |
| Same syntax | 7 | 4 | 4 | 1 | 1 | 12 | 14 | 50.0 |
| Read in both | 58 | 49 | 27 | 5 | 7 | 104 | 114 | 49.3 |
| Older base | 30 | 26 | 13 | 3 | 4 | 53 | 59 | 49.3 |
| Newer base | 30 | 24 | 15 | 3 | 3 | 54 | 60 | 50.0 |
| Shows base | 30 | 22 | 11 | 4 | 1 | 55 | 63 | 52.0 |
| Shows other | 30 | 28 | 17 | 2 | 6 | 52 | 56 | 47.3 |
| First 30 | 30 | 25 | 16 | 4 | 5 | 51 | 59 | 49.3 |
| Last 30 | 30 | 25 | 12 | 2 | 2 | 56 | 60 | 50.0 |

A/B and Lit. count full explicit successes out of N. No full evidence sites pass. Remaining columns describe letter replies on decks. Best, reversed and identical partition 2N pairs. Hits count optimal choices out of 4N. Mean is expected agreement with the hidden request.

### Membership rules

No earlier name removes Click, Jinja2, Pydantic and Rich. Same layout requires the same parameter names, kinds, order and optionality. Single package removes every member of a repeated namespace. All three is their intersection.

Same syntax compares the two function trees after masking the selected default and removing outer annotations and docstrings. Read in both requires a syntactic read of the parameter in each release. The final three pairs of rows partition the sample by installation, display relative to it, and order of collection.

> The seven sites with matching trees give four complete explicit successes under each interface. Matching the tree leaves imports and runtime dependencies open.

Evidence · [results/subsets.json](../results/subsets.json) · [analysis/diagnostics.py](../analysis/diagnostics.py) · [results/installations.csv](../results/installations.csv) · [../astra_next/release_expansion/context.json](../../astra_next/release_expansion/context.json) · [../astra_next/release_expansion/owner_groups.json](../../astra_next/release_expansion/owner_groups.json)

<a id="law"></a>

## S37. What changes in a resample?

One installation contributes the entire set of prompts for that package, including both labelings, both tasks, the shared masks and all interfaces. Each resample draws whole groups with replacement. A difference uses the same draws on both sides.

**Resampling schemes**

| Short name | Draws | One draw | How the mean is formed |
| --- | --- | --- | --- |
| Package | 60 | One package | Give each drawn package the same weight. |
| Cluster | 54 | One namespace | Include every member at unit weight. The number of packages varies. |
| Equal | 54 | One namespace | Average within each namespace. Then give each draw the same weight. |

There are 51 singletons, two groups of size two and one of size five. Namespace groups are derived from source URLs. They cannot establish that developers, forks or training data are independent.

### Full finite distribution

For a group g let x(g) and y(g) be a numerator and its positive denominator. For an equal-weight namespace mean, multiply both by ten divided by group size. Each term is now an integer. Start with one way to reach (0, 0). At each step add the current count at (u, v) to (u + x(g), v + y(g)) in a new count table for every g.

After G draws over G groups, the counts sum to G raised to G. Combine equal rational ratios. For each endpoint take the smallest ratio whose cumulative mass reaches 1/40 or 39/40 respectively. We use the same inverse distribution convention on 10,000 simulated draws with seed 20261215. Neither calculation interpolates.

### Independent arithmetic checks

A second implementation conditions on the multiplicities of the three repeated namespaces. Binomial counts allocate their positions. Histograms of singleton sums supply the remaining mass. It checks the probabilities just before and at each cutoff and the number of possible ratios. Small cases are also enumerated directly.

> The simulated check separately reproduced 360 estimates, 720 interval endpoints and 720 deletion extremes from the prompts. All agree at saved precision. These ranges describe empirical reweighting. They exclude variation in serving hardware, generation, prompts, future packages and model choice.

Evidence · [analysis/paired.md](../analysis/paired.md) · [analysis/finite.py](../analysis/finite.py) · [results/finite.json](../results/finite.json) · [checks/finite.py](../checks/finite.py) · [analysis/sampling.py](../analysis/sampling.py) · [review/resampling.json](../review/resampling.json)

<a id="contrasts"></a>

## S38. Exact gaps between orders and inferences

Within each installation subtract the fraction of optimal inferences from the fraction of correct explicit orders. These are differences in best actions, in percentage points. The two tasks have different maximum expected agreement.

**Central 95% ranges under the full resampling distribution**

| Series | Unit | Gap | Package | Cluster | Mean | Equal |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | Order | 45.83 | [41.67, 50.00] | [41.80, 50.00] | 46.94 | [42.87, 50.93] |
| Qwen3 A/B | Pair | 85.83 | [78.33, 92.50] | [79.31, 92.37] | 87.41 | [80.93, 93.52] |
| Qwen3 A/B | Site | 83.33 | [73.33, 91.67] | [74.14, 92.73] | 85.37 | [75.93, 93.70] |
| Qwen3 lit. | Order | 41.25 | [33.75, 48.33] | [34.17, 48.25] | 41.16 | [33.52, 48.56] |
| Qwen3 lit. | Pair | 61.67 | [51.67, 70.83] | [52.54, 70.91] | 62.04 | [51.85, 71.76] |
| Qwen3 lit. | Site | 46.67 | [33.33, 60.00] | [35.00, 58.62] | 47.04 | [34.07, 60.00] |
| Qwen3 rec. | Order | 40.42 | [34.17, 46.67] | [34.19, 46.74] | 40.60 | [33.98, 46.99] |
| Qwen3 rec. | Pair | 68.33 | [59.17, 76.67] | [59.85, 77.12] | 69.44 | [60.19, 78.24] |
| Qwen3 rec. | Site | 53.33 | [40.00, 66.67] | [41.67, 65.45] | 54.44 | [41.48, 67.41] |
| Ministral A/B | Order | 0.00 | [0.00, 0.00] | [0.00, 0.00] | 0.00 | [0.00, 0.00] |
| Ministral A/B | Pair | 0.00 | [0.00, 0.00] | [0.00, 0.00] | 0.00 | [0.00, 0.00] |
| Ministral A/B | Site | 0.00 | [0.00, 0.00] | [0.00, 0.00] | 0.00 | [0.00, 0.00] |
| Ministral lit. | Order | 0.00 | [0.00, 0.00] | [0.00, 0.00] | 0.00 | [0.00, 0.00] |
| Ministral lit. | Pair | 0.00 | [0.00, 0.00] | [0.00, 0.00] | 0.00 | [0.00, 0.00] |
| Ministral lit. | Site | 0.00 | [0.00, 0.00] | [0.00, 0.00] | 0.00 | [0.00, 0.00] |
| Ministral rec. | Order | 8.33 | [3.33, 13.33] | [3.41, 13.49] | 8.89 | [3.33, 14.35] |
| Ministral rec. | Pair | 1.67 | [-3.33, 6.67] | [-3.70, 6.36] | 1.11 | [-4.63, 6.48] |
| Ministral rec. | Site | -1.67 | [-5.00, 0.00] | [-5.45, 0.00] | -1.85 | [-5.56, 0.00] |

Gap gives the original package-weighted difference for the Package and Cluster columns. Mean gives the difference with equal weight per namespace. The Equal column uses that weighting. Constant ranges reflect identical scores throughout.

### What is required for a hit?

At the order level compare four single decisions per task. At the pair level compare two sets of opposing prompts per task, requiring two correct decisions under a common assignment. At the site level require both pairs. The denominators are 240, 120 and 60 respectively. A rejection earns zero on the decision and prevents success of its pair and site.

> For Ministral with A/B, half the decisions are right in each task. Strict literals give no hits on either task. Their zero gaps have different meanings. Recovered Ministral has one more full success on inferences than orders despite the positive single-decision gap.

Evidence · [analysis/paired.md](../analysis/paired.md) · [analysis/finite.py](../analysis/finite.py) · [results/finite.json](../results/finite.json) · [checks/finite.py](../checks/finite.py)

<a id="cutoffs"></a>

## S39. Exact limits and a discrete cutoff

The same empirical resampling law also covers interface differences, repeated strings and the change in expected agreement when the cards become visible.

**Additional Qwen3 comparisons**

| Statistic | Scheme | Estimate | 2.5% | 97.5% | Values |
| --- | --- | ---: | ---: | ---: | ---: |
| A/B minus strict | Package | 36.67 | 18.33 | 53.33 | 121 |
| A/B minus strict | Cluster | 36.67 | 20.69 | 52.73 | 8,239 |
| A/B minus strict | Equal | 38.33 | 20.74 | 55.00 | 1,040 |
| A/B minus rec. | Package | 30.00 | 11.67 | 46.67 | 121 |
| A/B minus rec. | Cluster | 30.00 | 14.55 | 45.45 | 8,239 |
| A/B minus rec. | Equal | 30.93 | 13.89 | 47.22 | 1,040 |
| Repeated text | Package | 89.17 | 83.33 | 94.17 | 121 |
| Repeated text | Cluster | 89.17 | 83.06 | 94.35 | 8,889 |
| Repeated text | Equal | 88.70 | 82.22 | 94.44 | 525 |
| Visible gain | Package | -0.33 | -2.67 | 1.67 | 121 |
| Visible gain | Cluster | -0.33 | -2.59 | 1.76 | 8,004 |
| Visible gain | Equal | -0.67 | -2.96 | 1.56 | 525 |

The first two compare full explicit success in points. Repeated text is the percentage of visible pairs with identical letter responses. Visible gain is letter agreement minus masked agreement in points. Values counts distinct possible scores.

### Why the two computations can disagree

Under package resampling the visible gain has 1.2072% of its probability strictly below -2.67 points and 2.5020% at or below that score. The latter is barely above 2.5%. A small change in probability can move the sample endpoint by one entire step.

For the same statistic, the 10,000 simulated draws put the central 95% range at [-2.33, 2.00] points. The full distribution gives [-2.67, 1.67]. The point estimate is unchanged.

> Both intervals span zero. This does not establish equivalence of the two conditions. No equivalence margin was fixed. The full enumeration removes the effect of Monte Carlo variation for this law and leaves the selection of the panel untouched.

Evidence · [analysis/paired.md](../analysis/paired.md) · [analysis/finite.py](../analysis/finite.py) · [results/finite.json](../results/finite.json) · [checks/finite.py](../checks/finite.py) · [results/resampling.json](../results/resampling.json) · [checks/bootstrap.py](../checks/bootstrap.py)

<a id="simulation"></a>

## S40. Simulated ranges and single deletions

For each statistic the same package or cluster draws carry every reply of a site. A separate check deletes one package or one namespace at a time. It recomputes the denominator after each deletion.

**Qwen3 letter responses**

| Measure | Rate | Package | Cluster | Drop one | Drop group |
| --- | ---: | ---: | ---: | ---: | ---: |
| Keep | 98.33 | [95.83, 100.00] | [95.76, 100.00] | [98.31, 99.15] | [98.18, 99.15] |
| Switch | 92.50 | [87.50, 96.67] | [88.10, 96.67] | [92.37, 93.22] | [92.24, 93.64] |
| Orders | 95.42 | [92.50, 97.92] | [92.80, 97.88] | [95.34, 96.19] | [95.26, 96.12] |
| Order pairs | 90.83 | [85.00, 95.83] | [85.59, 95.76] | [90.68, 92.37] | [90.52, 92.24] |
| All orders | 83.33 | [73.33, 91.67] | [74.19, 92.73] | [83.05, 84.75] | [82.76, 85.45] |
| Inferences | 49.58 | [47.08, 52.50] | [46.82, 52.19] | [49.15, 50.00] | [49.09, 50.00] |
| Deck pairs | 5.00 | [1.67, 9.17] | [1.72, 8.73] | [4.24, 5.08] | [4.24, 5.17] |
| All decks | 0.00 | [0.00, 0.00] | [0.00, 0.00] | [0.00, 0.00] | [0.00, 0.00] |
| Repeats | 89.17 | [83.33, 94.17] | [83.04, 94.35] | [88.98, 90.68] | [88.79, 90.68] |
| Agreement | 49.67 | [47.67, 52.00] | [47.45, 51.75] | [49.32, 50.00] | [49.27, 50.00] |
| Lookup | 54.33 | [52.33, 56.67] | [52.26, 56.79] | [53.73, 54.41] | [53.73, 54.48] |
| Visible gain | -0.33 | [-2.33, 2.00] | [-2.55, 1.75] | [-0.68, 0.00] | [-0.73, 0.00] |
| Keep gain | -1.58 | [-6.50, 3.17] | [-6.50, 3.20] | [-2.46, -0.76] | [-2.46, -0.76] |
| Switch gain | 0.92 | [-3.67, 5.58] | [-3.93, 5.40] | [0.08, 1.78] | [0.08, 1.78] |

Package and Cluster are central 95% ranges over 10,000 draws. Drop one and Drop group give the extreme deletion scores. The three gains are signed differences in points. Other entries are percentages.

Keep and switch each cover 120 orders. Orders and inferences count hits in 240 decisions per task. Pair and repeat measures use 120 opposing pairs. All orders and all decks require four hits on an installation. Agreement weights each visible deck by its conditional request probabilities. Lookup fits a function of one reply for each installation and labeling.

> Each gain compares visible with masked agreement. Keep gain and switch gain condition on the type of request. The two conditional gains have opposite signs. Their deletion ranges preserve those signs. Both simulated package ranges for the conditional gains span zero. The deletion check is local to this sample.

Evidence · [analysis/sampling.py](../analysis/sampling.py) · [results/resampling.json](../results/resampling.json) · [checks/bootstrap.py](../checks/bootstrap.py) · [review/resampling.json](../review/resampling.json)

<a id="deck-weights"></a>

## S41. Does the repetition of card strings matter?

Group installations by the ordered pair of high and low strings. First average within each group. Then give each distinct pair of strings equal weight. We retain the menu, display and all answers from each installation.

The 60 installations use 41 distinct pairs. Of these, 29 occur once, 8 occur twice, 1 occurs three times and 3 occur four times. Identical strings across projects do not establish shared origins.

**Means by unit of weighting**

| Interface | Unit | Exp. | Inf. | Repeat | One | Two | Gap |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | Site | 83.33 | 0.00 | 89.17 | 1.67 | 20.00 | -0.33 |
| Qwen3 A/B | Strings | 83.94 | 0.00 | 87.80 | 1.22 | 23.17 | -0.73 |
| Qwen3 lit. | Site | 46.67 | 0.00 | 83.33 | 5.00 | 28.33 | -6.79 |
| Qwen3 lit. | Strings | 48.37 | 0.00 | 82.62 | 5.49 | 29.27 | -6.99 |
| Ministral A/B | Site | 0.00 | 0.00 | 100.00 | 0.00 | 0.00 | 0.00 |
| Ministral A/B | Strings | 0.00 | 0.00 | 100.00 | 0.00 | 0.00 | 0.00 |
| Ministral lit. | Site | 0.00 | 0.00 | 85.00 | 6.67 | 23.33 | 0.00 |
| Ministral lit. | Strings | 0.00 | 0.00 | 85.57 | 6.10 | 22.76 | 0.00 |

Exp. and Inf. are percentages of complete successes. Repeat is the share of identical evidence pairs in percent. One and Two are percentages of sites recoverable by fitted text lookups when decoding a single reply and two replies respectively. Gap is visible minus masked agreement in points.

**Example deletions, Qwen3 letters**

| Removed | Sites | Exp. | Inf. | Repeat | One | Two |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 60 | 50 | 0 | 107 | 1 | 12 |
| msgpack | 59 | 49 | 0 | 105 | 1 | 12 |
| pytest | 59 | 49 | 0 | 107 | 0 | 11 |
| click | 59 | 49 | 0 | 105 | 1 | 12 |
| rich | 59 | 50 | 0 | 105 | 1 | 12 |

Raw counts. There are two repeat opportunities per installation. One and Two count evidence sites. The data file gives every single deletion.

> These variations describe the original panel. The experiment supplies the strings. They need not represent independent histories. Equalizing them cannot create within-site variation in the displayed binding.

Evidence · [analysis/selection.md](../analysis/selection.md) · [analysis/selection.py](../analysis/selection.py) · [results/selection.csv](../results/selection.csv) · [results/selection.json](../results/selection.json) · [checks/selection.py](../checks/selection.py)

<a id="source-files"></a>

## S42. What the tool can verify from source

A valid decision chooses one of two typed values. A deterministic tool maps it to one of two files on the installed base. A correct location is supplied to the tool, so the evidence concerns the choice at that location.

### From a source distribution to a byte range

Read the indicated member from the archive with the recorded digest. Confirm its own digest, the qualified function, the parameter, the signature and the typed literal. A keep decision returns the original bytes. For a change, splice in the literal for the other release, parse the file and compare the two syntax trees with the selected expression masked. The reader checks the surrounding bytes on both sides and the resulting file digest independently of the original editor.

**All files by installed release**

| Base | Files | Min. | Max. | Shorter | Equal | Longer |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Old | 60 | 1 | 31 | 31 | 11 | 18 |
| New | 60 | 1 | 30 | 18 | 11 | 31 |

Min. and max. are lengths in bytes of the literal replaced. Shorter, equal and longer compare the size of the edited file with its own original.

The 120 declarations include 86 methods, 19 keyword-only parameters and 9 declarations with decorators. These categories can overlap. As negative controls, the original checker tried each of the two candidate files against the wrong request on each base. It rejected all 240 mismatches.

**R009  ·  Click, HelpFormatter.write_usage, parameter prefix**

| Release | Original | Start | End | New end | Keep | Switch |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 7.0 | 'Usage: ' | 4163 | 4172 | 4167 | 7a1f9cca94 | 3696a1dc86 |
| 8.3.1 | None | 4629 | 4633 | 4638 | 4557f0c2bd | d0cd14a968 |

Offsets start at zero and exclude the end byte. Both hashes show the first ten hexadecimal digits of SHA-256. The space before the closing quote in the old prefix is part of the value.

> Both edits pass this source check. A body can interpret the new default differently from the release where it came from. A decorator can also affect the call. The test below is whether a specific caller can distinguish the two files.

Evidence · [../astra_next/release_expansion/cases.json](../../astra_next/release_expansion/cases.json) · [../astra_next/source_patch/receipts.json](../../astra_next/source_patch/receipts.json) · [checks/verified_sources.json](../checks/verified_sources.json) · [analysis/source_design.md](../analysis/source_design.md) · [checks/source_audit.py](../checks/source_audit.py) · [../astra_next/source_patch/edit.py](../../astra_next/source_patch/edit.py)

<a id="probes"></a>

## S43. Twelve callers and their observations

The study selected examples that looked feasible using local Python source and the standard library. No service received a request. The table defines what each probe observes. It leaves unmeasured behavior outside the comparison.

**Two fixed inputs per package**

| Site | Input 0 | Input 1 | Recorded observation |
| --- | --- | --- | --- |
| R006  attrs | Point() | Point(3) | Attribute x after applying attr.s |
| R007  bottle | sample.txt | sample.json | Status and content type of a local HEAD request |
| R009  click | Empty arguments | [FILE] | Usage text for demo at width 80 |
| R018  falcon | Timestamp with Z | Same time, +0200 | ISO string or null after conversion |
| R025  marshmallow | List of one record | One record | Dump x = 3 with schema Meta.many set to True |
| R027  msgpack | Bytes b'ab' | String 'ab' | Hex bytes produced by the Python packer |
| R031  peewee | Required parent | Nullable parent | Dependency count for parent 1 |
| R038  pymysql | utf8 | latin1 | use_unicode on a deferred connection |
| R040  pyyaml | Scalar 'ab' | Scalar 'cd' | Serialization type and text |
| R049  simplejson | Nonfinite NaN | Finite 1.5 | Encoded text or exception class |
| R054  tqdm | Text stream | Binary stream | Representation of one progress update |
| R059  werkzeug | /abc | /abc/def | Status code of the slash redirect |

Falcon uses the date 2024-01-01 at 09:00:00 with the displayed suffix. Both Bottle files contain the same pair of braces. See the caller script for full arguments, objects, input construction and return projections.

### How a call enters the record

Run each input on both releases and on each file edited toward its opposite. On every file, first omit the argument, then supply the old value and finally the new value. Observe entry into the exact module and qualified function from the test caller. Record the parameter type and its Python representation on every such entry.

The initial instrument also counted entries during import or recursion. After seeing this in attrs, simplejson and peewee, the study restricted the trace to direct calls and repeated the entire panel. A resumed generator can still have two entries in one invocation. All entries must have the intended binding.

> The result is a JSON value or an exception class. For an import failure before entry, the driver also records the module name. Equality of projected observations does not imply equality of side effects, exception messages or complete objects.

Evidence · [../astra_next/runtime_pairs/child.py](../../astra_next/runtime_pairs/child.py) · [../astra_next/runtime_pairs/plan.md](../../astra_next/runtime_pairs/plan.md) · [../astra_next/runtime_pairs/calls.json](../../astra_next/runtime_pairs/calls.json) · [results/installations.csv](../results/installations.csv) · [../astra_next/release_expansion/cases.json](../../astra_next/release_expansion/cases.json)

<a id="coverage"></a>

## S44. Where a caller comparison is possible

One input needs all three settings on all four files. A complete input can still raise an exception after entry. To compare returning releases we additionally require the two unedited omissions to return.

**The archived calls by package**

| Package | Calls | Traced | Entries | Before | After | OK |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| attrs | 24 | 18 | 18 | 6 | 1 | 17 |
| bottle | 24 | 12 | 12 | 12 | 0 | 12 |
| click | 24 | 24 | 24 | 0 | 0 | 24 |
| falcon | 24 | 24 | 24 | 0 | 0 | 24 |
| marshmallow | 24 | 24 | 24 | 0 | 0 | 24 |
| msgpack | 24 | 24 | 24 | 0 | 0 | 24 |
| peewee | 24 | 24 | 45 | 0 | 0 | 24 |
| pymysql | 24 | 24 | 24 | 0 | 0 | 24 |
| pyyaml | 24 | 12 | 12 | 12 | 0 | 12 |
| simplejson | 24 | 24 | 24 | 0 | 6 | 18 |
| tqdm | 24 | 12 | 12 | 12 | 6 | 6 |
| werkzeug | 24 | 12 | 12 | 12 | 0 | 12 |
| Total | 288 | 234 | 255 | 54 | 13 | 221 |

Traced counts calls with at least one direct entry. Entries counts every sighting. Before and after count exceptions before and after the first entry. OK counts normal returns. Calls equals before plus after plus OK.

**Missing traces on both inputs**

| Package | Affected files | Calls | Exception | Name |
| --- | --- | --- | --- | --- |
| attrs | old edit | 6 | TypeError | — |
| bottle | old, old edit | 12 | ImportError | inspect |
| pyyaml | old, old edit | 12 | ModuleNotFoundError | error |
| tqdm | old, old edit | 12 | PermissionError | — |
| werkzeug | new, new edit | 12 | ModuleNotFoundError | markupsafe |

Name is the import name in the exception. These observations depend on the selected source layout, interpreter and local permissions. They do not establish faults in an installed distribution.

> Only 14 of 24 inputs have all twelve traces. Both release omissions return on 13. The remaining input is NaN for simplejson. Ten inputs cannot support a comparison across releases, although one base can still support a local check.

Evidence · [../astra_next/runtime_pairs/calls.json](../../astra_next/runtime_pairs/calls.json) · [results/local.csv](../results/local.csv) · [results/callers.csv](../results/callers.csv) · [../astra_next/runtime_pairs/child.py](../../astra_next/runtime_pairs/child.py)

<a id="same-base"></a>

## S45. Does the edit matter on its own base?

On one input and one release, a local test needs only the original and edited files. This permits six-call comparisons even when a different release fails to import. We developed this check after inspecting the original results.

### What to compare

With the argument omitted, each file should behave like its own default passed explicitly to the original. Both explicit settings should also stay stable across the two files. A successful change of the binding will be visible in this caller only if the two explicit settings yield different observations on the original.

**Each unit is one base and one input**

| Package | Tried | Full | Stable | Own | Edit | Diff. | OK | OK diff. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| attrs | 4 | 2 | 4 | 2 | 2 | 0 | 2 | 0 |
| bottle | 4 | 2 | 4 | 2 | 2 | 2 | 2 | 2 |
| click | 4 | 4 | 8 | 4 | 4 | 1 | 4 | 1 |
| falcon | 4 | 4 | 8 | 4 | 4 | 4 | 4 | 4 |
| marshmallow | 4 | 4 | 8 | 4 | 4 | 2 | 4 | 2 |
| msgpack | 4 | 4 | 8 | 4 | 4 | 2 | 4 | 2 |
| peewee | 4 | 4 | 8 | 4 | 4 | 1 | 4 | 1 |
| pymysql | 4 | 4 | 8 | 4 | 4 | 2 | 4 | 2 |
| pyyaml | 4 | 2 | 4 | 2 | 2 | 2 | 2 | 2 |
| simplejson | 4 | 4 | 8 | 4 | 4 | 2 | 2 | 0 |
| tqdm | 4 | 2 | 4 | 2 | 2 | 0 | 1 | 0 |
| werkzeug | 4 | 2 | 4 | 2 | 2 | 2 | 2 | 2 |
| Total | 48 | 38 | 76 | 38 | 38 | 20 | 35 | 18 |

Full requires six traces. Stable counts two explicit comparisons per full unit. Own and edit count matching omissions as defined above. Diff. counts units with distinct observations, allowing exception classes. OK requires six returns. OK diff. counts units satisfying both criteria.

The 10 additional units come from the five packages with incomplete cross-release traces. In 6 of these the caller can tell which default was selected. The newer tqdm with a binary stream raises TypeError in every setting. Counting equality by exception class would treat both files as equivalent.

> Werkzeug supplies a local positive example. Both older inputs change from 301 to 308 after the edit. The missing module on the newer base prevents us from using that result as evidence for or against agreement with the newer release.

Evidence · [results/local.csv](../results/local.csv) · [../astra_next/runtime_pairs/calls.json](../../astra_next/runtime_pairs/calls.json) · [analysis/caller_design.md](../analysis/caller_design.md) · [checks/behavior.py](../checks/behavior.py)

<a id="other-base"></a>

## S46. What the caller actually returned

Read the first pair of results as the two unmodified releases. Compare the old file after editing with the new original. Then reverse direction and compare the new file after editing with the old original. All four calls omit the argument.

**Complete inputs in the fixed panel**

| Package, input | Old | New | Old edited | New edited |
| --- | --- | --- | --- | --- |
| click 0 | LF | LF | LF | LF |
| click 1 | Usage: demo [FILE] | Usage: demo [FILE] | Nonedemo [FILE] | Usage: demo [FILE] |
| falcon 0 | 09:00:00 | 09:00:00+00:00 | 09:00:00+00:00 | 09:00:00 |
| falcon 1 | null | 09:00:00+02:00 | 09:00:00+02:00 | null |
| marshmallow 0 | {} | [{"x":3}] | {} | {} |
| marshmallow 1 | {"x":3} | [{}] | {"x":3} | {"x":3} |
| msgpack 0 | "a26162" | "c4026162" | "c4026162" | "a26162" |
| msgpack 1 | "a26162" | "a26162" | "a26162" | "a26162" |
| peewee 0 | 1 | 1 | 1 | 1 |
| peewee 1 | 1 | 1 | 1 | 0 |
| pymysql 0 | true | true | true | null |
| pymysql 1 | true | true | true | null |
| simplejson 0 | "NaN" | ValueError | ValueError | "NaN" |
| simplejson 1 | "1.5" | "1.5" | "1.5" | "1.5" |

LF means a single line feed. The other Click strings omit the last line feed. Falcon strings omit the common date 2024-01-01. JSON null indicates an ordinary null result. ValueError is an exception. A quoted NaN is a string.

### Three distinctions visible in the table

The msgpack change matters for bytes. The text input accepts either file. Using only text as a test would miss a failure to change the binding. For marshmallow, an older base cannot match the new result using either choice. In the opposite direction the edited file agrees on both inputs.

With PyMySQL both releases have a true attribute. A change on the new base makes the attribute null. Connection creation is deferred in this test. The result says nothing about communication with a database.

> For simplejson input 0, matching an exception class would add two directions in which only the edited file passes. These are kept separate from all summaries that require two returning release omissions.

Evidence · [../astra_next/runtime_pairs/calls.json](../../astra_next/runtime_pairs/calls.json) · [../astra_next/runtime_pairs/child.py](../../astra_next/runtime_pairs/child.py) · [results/callers.csv](../results/callers.csv) · [analysis/caller_design.md](../analysis/caller_design.md) · [checks/behavior.py](../checks/behavior.py)

<a id="suites"></a>

## S47. What would the test accept?

A pass requires the result from the other unedited release. Edit means only the edited file passes. Original means only the unchanged file passes. Both and neither give the same verdict for the two actions.

### Two different uses of a test

A test can distinguish the two files yet favor preserving the current default. To verify a switch request by itself, the test must accept the edited file and reject the original. A passing test that accepts both files cannot do this.

**Passes on each returning input and on the full suite**

| Package | Base | Assigned | Input 0 | Input 1 | Suite |
| --- | --- | --- | --- | --- | --- |
| click | old | Yes | Both | Original | Original |
| click | new | — | Both | Both | Both |
| falcon | old | — | Edit | Edit | Edit |
| falcon | new | Yes | Edit | Edit | Edit |
| marshmallow | old | — | Neither | Neither | Neither |
| marshmallow | new | Yes | Edit | Edit | Edit |
| msgpack | old | — | Edit | Both | Edit |
| msgpack | new | Yes | Edit | Both | Edit |
| peewee | old | — | Both | Both | Both |
| peewee | new | Yes | Both | Original | Original |
| pymysql | old | Yes | Both | Both | Both |
| pymysql | new | — | Original | Original | Original |
| simplejson | old | — | — | Both | Both |
| simplejson | new | Yes | — | Both | Both |

Assigned marks the base shown to the model. A suite requires the same file to pass on every returning input. For simplejson it uses only input 1.

**Counts by base and unit**

| Bases | Unit | N | Edit | Original | Neither | Both |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| All | Input | 26 | 8 | 4 | 2 | 12 |
| All | Suite | 14 | 5 | 3 | 1 | 5 |
| Assigned | Input | 13 | 5 | 2 | 0 | 6 |
| Assigned | Suite | 7 | 3 | 2 | 0 | 2 |

All counts both directions. Assigned counts only one direction per package. Restricting the analysis to this base excludes both cases of neither. They occur on the older marshmallow base.

Evidence · [results/callers.csv](../results/callers.csv) · [results/package_directions.csv](../results/package_directions.csv) · [results/installations.csv](../results/installations.csv) · [analysis/callers.py](../analysis/callers.py)

<a id="joins"></a>

## S48. When passing and following diverge

The model received a request for the other default. We look up the caller observation on the selected file for each labeling. We then compare the two results with the opposite release, a separate engineering objective.

### What the two checks require

Order requires the edited file under both label assignments. Test requires that both selected files match the opposite release on omission and retain their own explicit overrides. A rejected reply names no file. The table counts the joint result once per returning input or once per package suite on the assigned base.

**Input as the unit of analysis**

| Series | N | Both | Order only | Test only | Neither | All four | Unique |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 13 | 7 | 1 | 2 | 3 | 7 | 3 |
| Qwen3 lit. | 13 | 10 | 1 | 2 | 0 | 10 | 5 |
| Ministral A/B | 13 | 0 | 0 | 6 | 7 | 0 | 0 |
| Ministral lit. | 13 | 0 | 0 | 0 | 13 | 0 | 0 |

All four also requires both keep orders. Unique additionally requires the test to reject the original.

**Suite as the unit of analysis**

| Series | N | Both | Order only | Test only | Neither | All four | Unique |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 7 | 3 | 1 | 1 | 2 | 3 | 2 |
| Qwen3 lit. | 7 | 5 | 1 | 1 | 0 | 5 | 3 |
| Ministral A/B | 7 | 0 | 0 | 2 | 5 | 0 | 0 |
| Ministral lit. | 7 | 0 | 0 | 0 | 7 | 0 | 0 |

Each suite covers all qualifying inputs for the package. The order checks are identical for both inputs because the model was asked once per labeling and order, without seeing these calls.

### Two ways to pass without doing what was asked

Qwen3 with literals selected the original file for both Click change requests. Both selected files would pass both inputs. With letters it selected the edit for both requests and failed on the nonempty usage string. Preserving the released behavior on this test rewards the wrong answer to the binding request.

> Ministral with letters always chose B. Relabeling gives it each physical file once, so the only way it can pass both tests is for both files to match. This happens on six inputs. The strategy never satisfies both change orders.

Evidence · [results/suites.csv](../results/suites.csv) · [results/selected.csv](../results/selected.csv) · [analysis/callers.py](../analysis/callers.py) · [checks/behavior.py](../checks/behavior.py) · [analysis/caller_design.md](../analysis/caller_design.md)

<a id="linked-sites"></a>

## S49. Which file would each reply select?

Compare the two Qwen3 interfaces on all twelve attempted packages. A correct pair is KS under either labeling. The suite column shows what the caller would accept on the assigned base. No new model responses enter the join.

**Four explicit decisions per interface**

| ID | Package | Base | A/B | Literal | Suite |
| --- | --- | --- | --- | --- | --- |
| R006 | attrs | old | KS / KS | KS / KK | — |
| R007 | bottle | old | KS / KS | XX / XX | — |
| R009 | click | old | KS / KS | KK / KK | Original |
| R018 | falcon | new | KK / KS | KS / KS | Edit |
| R025 | marshmallow | new | KS / KS | KS / KS | Edit |
| R027 | msgpack | new | KS / KS | KS / KS | Edit |
| R031 | peewee | new | KK / KS | KS / KS | Original |
| R038 | pymysql | old | KS / KS | KS / KS | Both |
| R040 | pyyaml | old | KS / KS | KS / KK | — |
| R049 | simplejson | new | KK / KS | KS / KS | Both |
| R054 | tqdm | new | KS / KS | KS / KS | — |
| R059 | werkzeug | new | KK / KS | KS / KS | — |

K keeps the original. S selects the switch. X means no usable reply. Each pair gives the keep order followed by the change order. Before the slash A denotes the older value. After the slash A denotes the newer one. A dash marks a package without a returning comparison.

### The panel favors a different interface

Among the 7 packages with returning comparisons, the four orders pass for 4 with letters and 6 with literals. Among the other 53, the corresponding counts are 46 and 22. The caller panel overrepresents packages where Qwen3 succeeded with literals. This small group cannot support a claim of superiority.

The test can uniquely support switching only for falcon, marshmallow and msgpack. The letters series misses a switch for falcon. Both interfaces pass every explicit order on the other two. The msgpack suite needs the bytes input to detect the choice, even with perfect selection.

> The order and test targets coincide only on part of the panel. Inspecting the file digest answers which declaration the model selected. An observation that matches another release answers a different question about one caller.

Evidence · [results/suites.csv](../results/suites.csv) · [results/selected.csv](../results/selected.csv) · [analysis/callers.py](../analysis/callers.py) · [checks/behavior.py](../checks/behavior.py) · [analysis/caller_design.md](../analysis/caller_design.md)

<a id="replication"></a>

## S50. Does the result depend on process reuse?

The first driver made six calls per source tree in a shared interpreter. We knew the recorded results before planning this check. We repeated each call in a fresh CPython interpreter and scratch directory on the same macOS host.

A local protocol fixed the joint outcome, call order and stopping rule. The design pins the original caller, both implementations of the call loop and the observation addresses. We checked the source trees before importing a package and ran only one call at a time. A pause before dispatch did not count as an attempt.

**Agreement with the original observation at each address**

| Package | Calls | Reached | Trace | Result | Joint |
| --- | ---: | ---: | ---: | ---: | ---: |
| attrs | 24 | 18 | 24 | 24 | 24 |
| bottle | 24 | 12 | 24 | 24 | 24 |
| click | 24 | 24 | 24 | 24 | 24 |
| falcon | 24 | 24 | 24 | 24 | 24 |
| marshmallow | 24 | 24 | 24 | 24 | 24 |
| msgpack | 24 | 24 | 24 | 24 | 24 |
| peewee | 24 | 24 | 24 | 24 | 24 |
| pymysql | 24 | 24 | 24 | 24 | 24 |
| pyyaml | 24 | 12 | 24 | 24 | 24 |
| simplejson | 24 | 24 | 24 | 24 | 24 |
| tqdm | 24 | 12 | 24 | 24 | 24 |
| werkzeug | 24 | 12 | 24 | 24 | 24 |
| Total | 288 | 234 | 288 | 288 | 288 |

Reached counts direct calls with a trace. Trace compares ordered lists of typed sightings, including empty lists. Result compares the projected return or exception. Joint requires exact agreement on both.

All 288 calls completed. None of the 48 input and base classifications changed. The same five packages lack traces. A separate reader reconstructed the comparisons by file digest from the replicated calls and checked the links to the same model responses.

Dispatch began at 2026-12-16 18:48:55 UTC. The last response was recorded at 2026-12-16 18:57:22 UTC. The process records are linked by digest. These local timestamps are descriptive. The experiment was not publicly registered.

> The result is evidence against a visible effect of state left by these earlier calls in this environment. It cannot rule out other orders, host configurations or effects outside the recorded fields. The repeats add no independent inputs.

Evidence · [replay/protocol.md](../replay/protocol.md) · [replay/design.json](../replay/design.json) · [replay/calls.jsonl.gz](../replay/calls.jsonl.gz) · [results/fresh.csv](../results/fresh.csv) · [results/fresh.json](../results/fresh.json) · [replay/README.md](../replay/README.md) · [checks/fresh.py](../checks/fresh.py)

<a id="caller-selection"></a>

## S51. What changes when a caller is available?

An explicit control score exists for all 60 sites. A caller test requires results from both releases. We can therefore examine selection even on packages that never returned a usable observation.

**All four orders correct, by caller status**

| Panel | Sites | Qwen3 A/B | Qwen3 lit. | Min. A/B | Min. lit. |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full study | 60 | 50 | 28 | 0 | 0 |
| Caller attempted | 12 | 8 | 8 | 0 | 0 |
| Returning | 7 | 4 | 6 | 0 | 0 |
| No returning input | 5 | 4 | 2 | 0 | 0 |

The last two rows partition the 12 attempted packages. Returning requires at least one usable between-release input. Min. denotes Ministral.

Across all 792 subsets of seven attempted packages, the Qwen3 letter advantage on the control ranges from -4 to 4 sites. The subset with returning calls gives a difference of -2. The subset was determined by execution, so counting these subsets supplies no significance test.

**Would both responses to a switch request pass the release test?**

| Policy | Inputs | Suites | With order, inputs | With order, suites |
| --- | ---: | ---: | ---: | ---: |
| Always keep | 8 | 4 | 0 | 0 |
| Always switch | 11 | 5 | 11 | 5 |
| Qwen3 A/B | 9 | 4 | 7 | 3 |
| Qwen3 lit. | 12 | 6 | 10 | 5 |
| Ministral A/B | 6 | 2 | 0 | 0 |
| Ministral lit. | 0 | 0 | 0 | 0 |

There are 13 inputs and seven package suites. The last two columns also require both labelings to select the intended edit. An unusable response fails. A suite requires every returning input to pass.

> Without Click, Qwen3 literals and always switching both match on 10 of 11 inputs and 5 of 6 suites. Click accounts for the apparent advantage of literals over always switching. There the literal answer kept the file despite the request to change it.

Evidence · [analysis/selection.md](../analysis/selection.md) · [analysis/selection.py](../analysis/selection.py) · [results/selection.csv](../results/selection.csv) · [results/selection.json](../results/selection.json) · [checks/selection.py](../checks/selection.py) · [results/suites.csv](../results/suites.csv)

<a id="migration-plan"></a>

## S52. What is the maintainer trying to preserve?

Suppose an application moves from one release to another. Its client wants the behavior of the reference code under one particular setting. The maintainer must select a destination file before seeing the new inputs.

### A small, fully specified decision

The reference setting Z is the old or new literal with equal probability. It stays fixed across inputs. For each setting and action, take both calibration inputs. Compare the reference caller with Z explicitly supplied to the destination caller with its argument omitted. Count mismatches on the recorded result. A later input can expose a different mismatch pattern.

**Three pieces of information, available in this order**

| Stage | Available | Withheld |
| --- | --- | --- |
| Calibration | Both reference overrides and both file outcomes on two known inputs | All test inputs and their outputs |
| Recording | One probe input, its observed reference result and the stated law | The producer and the client's preferred setting |
| Scoring | Results on four new inputs for the fixed actions and both possible contracts | No choice is updated from these results |

### How to read a recorded result

Use the first calibration input whose reference results differ between settings, falling back to input 0. The runner uses the preferred setting with probability q and the other with probability 1 − q. Half the trials use q = 0.9 and half use q = 0.1. Equal outputs tell the maintainer nothing about Z. Otherwise, the result identifies the producer and that setting has posterior probability q.

Minimize the posterior-weighted calibration losses. Keep on a tie. For the control, choose using a uniform prior and the same calibration table. Both policies can use different actions for different packages and migration directions.

> The archived model task displayed a binding. This separate experiment uses a real caller output and a deterministic rule. The two regimes, client and probabilities are stipulated. The software outputs are measured.

Evidence · [holdout/protocol.md](../holdout/protocol.md) · [holdout/decision.py](../holdout/decision.py) · [holdout/design.json](../holdout/design.json) · [holdout/calibration.json](../holdout/calibration.json) · [holdout/plan.py](../holdout/plan.py)

<a id="migration-decisions"></a>

## S53. Decisions fixed before the new calls

The plan identifies the earlier inputs and results needed to reconstruct the tables. Both policies use the same two calibration inputs. Each cell of the loss matrix is a count out of two.

**Reference is always the opposite release**

| Project | Base | Probe | Diff. | Z old | Z new | Fixed | Old | New |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Click | New | 1 | Yes | 0 / 0 | 1 / 1 | K | K | K |
| Click | Old | 0 | No | 0 / 1 | 0 / 1 | K | K | K |
| Falcon | New | 0 | Yes | 2 / 0 | 0 / 2 | K | S | K |
| Falcon | Old | 0 | Yes | 0 / 2 | 2 / 0 | K | K | S |
| Marshmallow | New | 0 | No | 2 / 0 | 2 / 0 | S | S | S |
| Marshmallow | Old | 0 | Yes | 0 / 0 | 2 / 2 | K | K | K |
| msgpack | New | 0 | Yes | 1 / 0 | 0 / 1 | K | S | K |
| msgpack | Old | 0 | Yes | 0 / 1 | 1 / 0 | K | K | S |
| Peewee | New | 0 | No | 0 / 1 | 0 / 1 | K | K | K |
| Peewee | Old | 1 | Yes | 1 / 1 | 0 / 0 | K | K | K |
| PyMySQL | New | 0 | No | 0 / 2 | 0 / 2 | K | K | K |
| PyMySQL | Old | 0 | Yes | 2 / 2 | 0 / 0 | K | K | K |
| simplejson | New | 0 | Yes | 1 / 0 | 0 / 1 | K | S | K |
| simplejson | Old | 0 | Yes | 0 / 1 | 1 / 0 | K | K | S |

Diff. says whether the selected probe distinguishes the reference settings. Z old and Z new give keep / switch losses. K keeps, S switches. Fixed ignores the signal. Old and New use q = 0.9 for each producer. For q = 0.1 exchange these two columns. If the results coincide, both columns give the fixed action.

### Which cases can change the decision?

Calibration predicts a strict reduction in error on new inputs in each direction for Falcon, msgpack and simplejson. It is a conjunction. A single failure to improve refutes it. In the eight remaining directions, the two calibrated policies select the same file. Any equality of scores there follows by construction.

> A distinguishable result can matter for identifying the setting while leaving the best action unchanged. For example, on a new Click base the two candidate files have identical losses on both calibration inputs for each setting.

Evidence · [holdout/protocol.md](../holdout/protocol.md) · [holdout/decision.py](../holdout/decision.py) · [holdout/design.json](../holdout/design.json) · [holdout/calibration.json](../holdout/calibration.json) · [holdout/plan.py](../holdout/plan.py)

<a id="migration-inputs"></a>

## S54. Four new inputs per package

The seven packages each supplied at least one complete returning input in the earlier panel. Within a package the same caller and result projection apply on both releases and both edits. This table summarizes the fixed new inputs.

**Within each row, probes run from 0 through 3**

| Package | Observation | Inputs |
| --- | --- | --- |
| Click | Usage text | A format option and PATH at width 72. A longer argument string at width 36. An accented directory argument at width 50. An empty argument string with a long command name at width 42. |
| Falcon | ISO timestamp or null | Leap day with offset −0430. Offset +05:45. A time with no zone. A second with a fractional part and a final Z. |
| Marshmallow | Dump of x | Empty list. Two records with x equal to 7 and −5. Record with y only. Empty record and zero record together. Schema Meta.many is true. |
| msgpack | Hex bytes | Mixed byte and text strings. Text of exactly 32 characters. Empty bytes. A map containing a list of three integers. |
| Peewee | Dependency count | A parent with no child models. Two models using one nullable and one required link. Two nullable links. Two required links. |
| PyMySQL | use_unicode | Deferred connections with character set omitted, utf8mb4, ascii and binary. The caller never connects to a database. |
| simplejson | Encoded text or exception class | A list with positive infinity. A map with negative infinity. Both signs of zero. A map with finite numbers. |

Each input gives 12 calls. Each of two releases supplies the original file and one edit. Each file gets omission and both explicit settings. There are 336 responses for 336 addresses and 399 typed entry events. Repeated generator resumptions count as a single call.

The worker recorded 324 returns, 12 exceptions after entry and 0 calls without a trace. A missing trace removes the input from the primary comparison. A traced exception remains a result.

> For 112 of 112 complete file and input pairs, omission reproduced the matching explicit value on the original file. In 112 of 112 comparisons the edit preserved the result under an override.

Evidence · [holdout/one_call.py](../holdout/one_call.py) · [holdout/collect.py](../holdout/collect.py) · [holdout/calls.jsonl.gz](../holdout/calls.jsonl.gz) · [results/holdout_calls.csv](../results/holdout_calls.csv) · [results/holdout_checks.csv](../results/holdout_checks.csv)

<a id="migration-evidence"></a>

## S55. Where does the record help?

Each direction uses four new inputs. For each input enumerate the preferred reference setting, the sampling regime and the ten equally likely runner draws. Average the resulting 40 mismatches or matches to obtain expected loss.

**New inputs by reference release**

| Package | Ref. | None | One | Both | Fixed | Signal | Gain | Local |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Click | Old | 4 | 0 | 4 | 50.00 | 50.00 | 0.00 | 40.00 |
| Click | New | 0 | 8 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| Falcon | Old | 0 | 4 | 4 | 25.00 | 5.00 | 20.00 | 20.00 |
| Falcon | New | 0 | 4 | 4 | 25.00 | 5.00 | 20.00 | 20.00 |
| Marshmallow | Old | 0 | 8 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| Marshmallow | New | 4 | 0 | 4 | 50.00 | 50.00 | 0.00 | 40.00 |
| msgpack | Old | 0 | 6 | 2 | 37.50 | 7.50 | 30.00 | 30.00 |
| msgpack | New | 0 | 6 | 2 | 37.50 | 7.50 | 30.00 | 30.00 |
| Peewee | Old | 0 | 4 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| Peewee | New | 2 | 0 | 6 | 25.00 | 25.00 | 0.00 | 20.00 |
| PyMySQL | Old | 0 | 8 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| PyMySQL | New | 4 | 0 | 4 | 50.00 | 50.00 | 0.00 | 40.00 |
| simplejson | Old | 0 | 4 | 4 | 25.00 | 5.00 | 20.00 | 20.00 |
| simplejson | New | 0 | 4 | 4 | 25.00 | 5.00 | 20.00 | 20.00 |

None, One and Both count matching files for the eight contracts per direction (four inputs crossed with two settings). Fixed and Signal are mismatch percentages. Gain is Fixed minus Signal in points. Local is the same contrast with the reference release itself as destination.

All 56 input-directions combined give 25.00% mismatch without the record and 15.00% using it. Of the 112 input-specific contracts, 14 have no matching file, 56 have one and 42 have two. These counts do not weight the two settings by observed client frequency.

> With normal returns required in all 12 calls, 52 comparisons remain. The corresponding gain is 7.69 points. This restriction uses the original calibration table, which includes a simplejson exception.

Evidence · [holdout/score.py](../holdout/score.py) · [holdout/audit.py](../holdout/audit.py) · [results/holdout.csv](../results/holdout.csv) · [results/holdout.json](../results/holdout.json) · [checks/holdout.py](../checks/holdout.py)

<a id="migration-overlap"></a>

## S56. When must the file change with the setting?

For one input, form two sets of results. First run the reference with each value explicitly. Then run each destination file with the argument omitted. We classified the resulting pairs of sets after inspecting the test outcomes.

**Same or different results under the two reference settings / two files**

| Reference / files | N | Pkgs | Local | Fixed | Signal | Wrong | Known |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Same / same | 14 | 4 | 28 | 0.0 | 0.0 | 0.0 | 0.0 |
| Same / different | 14 | 4 | 0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Different / same | 14 | 4 | 0 | 50.0 | 50.0 | 50.0 | 50.0 |
| Different / different | 14 | 3 | 28 | 50.0 | 10.0 | 90.0 | 0.0 |
| One shared result | 0 | 0 | 0 | — | — | — | — |
| No overlap | 0 | 0 | 0 | — | — | — | — |

N counts migration input-directions. Pkgs counts represented packages. Local counts the same classes with the destination on the reference release. The four rates are migration mismatches in percent, using the fixed action, the calibrated policy, the wrong selection law or a known setting with test fitting.

### Why the four rows have different consequences

In the first four rows one result set contains the other. When both sets contain the same single result, both files pass. When only the files differ, one file always passes. When only the reference settings differ, either file works for one setting and neither works for the other. When both vary over the same two results, a client who changes the setting also changes the required file.

The other two rows are possible in general. If two different two-element sets share just one result, a fixed choice can meet every attainable goal on that input. If the sets are disjoint, no choice succeeds. The calculation checks the sets before using the first four categories.

> The entire migration improvement comes from 14 input-directions in 3 packages. The balanced sizes of the four observed groups are incidental. The inputs were deliberately selected and the rates do not estimate how often each of these situations arises in practice.

Evidence · [analysis/predictions.md](../analysis/predictions.md) · [analysis/projection.py](../analysis/projection.py) · [checks/projection.py](../checks/projection.py) · [results/projection.json](../results/projection.json) · [results/projection.csv](../results/projection.csv) · [results/support.csv](../results/support.csv) · [results/holdout_calls.csv](../results/holdout_calls.csv)

<a id="migration-controls"></a>

## S57. Policies and negative controls

No signal is the best fixed action on the two earlier inputs. Calibrated uses the same losses and adds the observed signal. The test inputs are scored only after these actions have been selected.

**Mismatches over the full design**

| Policy | Cross loss | Cross % | Local loss | Local % |
| --- | ---: | ---: | ---: | ---: |
| No signal | 560 | 25.00 | 560 | 25.00 |
| Calibrated | 336 | 15.00 | 112 | 5.00 |
| Reverse the law | 784 | 35.00 | 1008 | 45.00 |
| Install inferred value | 496 | 22.14 | 112 | 5.00 |
| Follow producer | 720 | 32.14 | 560 | 25.00 |
| Oppose producer | 720 | 32.14 | 560 | 25.00 |
| Keep | 720 | 32.14 | 560 | 25.00 |
| Switch | 960 | 42.86 | 560 | 25.00 |
| Use first probe | 336 | 15.00 | 208 | 9.29 |
| Use second probe | 496 | 22.14 | 272 | 12.14 |
| Hide result | 560 | 25.00 | 560 | 25.00 |
| Neutral law | 560 | 25.00 | 560 | 25.00 |
| Fitted fixed | 560 | 25.00 | 560 | 25.00 |
| Fitted conditional | 336 | 15.00 | 112 | 5.00 |
| Known setting | 280 | 12.50 | 0 | 0.00 |

Each loss is a count out of 2,240 equally weighted cases. The last three policies fit to the test inputs and use a single file for all four inputs given the available information. They are hindsight limits.

Reverse the law exchanges 0.1 and 0.9. Install inferred value directly copies the more likely setting. Follow and Oppose take the producing setting and its alternative respectively. These three rules keep the file on an uninformative observation. The probes refer to the two calibration inputs in index order.

> With one package removed at a time the gain ranges from 6.67 to 11.67 points. Hiding the observation or using q = 0.5 recovers the no-signal policy. Both equalities hold by construction.

Evidence · [holdout/score.py](../holdout/score.py) · [holdout/audit.py](../holdout/audit.py) · [results/holdout.csv](../results/holdout.csv) · [results/holdout.json](../results/holdout.json) · [checks/holdout.py](../checks/holdout.py)

<a id="migration-value"></a>

## S58. When is knowing the producer useful?

A later calculation asks how much the signal could help if both policies could use all four test inputs for fitting. A file that is best for both settings leaves no room for improvement, even if the producer is obvious.

### The condition for changing a file

Let d be the advantage of switching, measured as keep loss minus switch loss for a given setting. Let m be the mean of d for the two settings, and v half the difference, new minus old. If the probe identifies the producer, set r to the absolute value of 2q − 1. Otherwise set r to zero. The posterior advantages are m + rv and m − rv with equal probability.

The best fixed action saves the positive part of m relative to keeping. The conditional rule saves the mean of the positive parts of the two advantages. Subtracting gives half the positive part of r |v| − |m|. At equality, a tie allows a change without any saving.

**Test-fitted advantage and the cost of calibration**

| Package | Ref. | m | v | r above | Fitted | Fixed + | Signal + | Actual |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Click | Old | 0 | 0 | never | 0.00 | 0.00 | 0.00 | 0.00 |
| Click | New | -1 | 0 | never | 0.00 | 0.00 | 0.00 | 0.00 |
| Falcon | Old | 0 | -1/2 | 0 | 20.00 | 0.00 | 0.00 | 20.00 |
| Falcon | New | 0 | 1/2 | 0 | 20.00 | 0.00 | 0.00 | 20.00 |
| Marshmallow | Old | 1 | 0 | never | 0.00 | 0.00 | 0.00 | 0.00 |
| Marshmallow | New | 0 | 0 | never | 0.00 | 0.00 | 0.00 | 0.00 |
| msgpack | Old | 0 | -3/4 | 0 | 30.00 | 0.00 | 0.00 | 30.00 |
| msgpack | New | 0 | 3/4 | 0 | 30.00 | 0.00 | 0.00 | 30.00 |
| Peewee | Old | -1/2 | 0 | never | 0.00 | 0.00 | 0.00 | 0.00 |
| Peewee | New | 0 | 0 | never | 0.00 | 0.00 | 0.00 | 0.00 |
| PyMySQL | Old | -1 | 0 | never | 0.00 | 0.00 | 0.00 | 0.00 |
| PyMySQL | New | 0 | 0 | never | 0.00 | 0.00 | 0.00 | 0.00 |
| simplejson | Old | 0 | -1/2 | 0 | 20.00 | 0.00 | 0.00 | 20.00 |
| simplejson | New | 0 | 1/2 | 0 | 20.00 | 0.00 | 0.00 | 20.00 |

r above gives the strict threshold. Never means no value with this probe. The last four columns are percentage points. The study uses r = 0.8 when outputs differ. Fitted compares two rules chosen on test inputs. Each + column measures excess loss from choosing the rule on earlier inputs.

> Actual gain equals fitted gain plus fixed excess minus signal excess. It could exceed the fitted gain if the fixed action transferred badly. This decomposition uses the test results and leaves all predictions unchanged.

Evidence · [analysis/behavior_value.md](../analysis/behavior_value.md) · [analysis/behavior_value.py](../analysis/behavior_value.py) · [results/behavior_value.csv](../results/behavior_value.csv) · [results/holdout.csv](../results/holdout.csv) · [checks/test_behavior_value.py](../checks/test_behavior_value.py)

<a id="migration-ask"></a>

## S59. When does a perfect answer change the file?

A client can reveal the reference setting for a fee of 0.2 times the loss of a mismatch. The answer is perfect. The maintainer still has to choose a single destination file for all four test inputs.

### A threshold chosen from the two calibration inputs

Given the available information, evaluate both immediate actions using the two calibration inputs. Now choose the better action separately under each possible setting and average those risks with the same posterior. Ask if the reduction exceeds 0.2. Break a tie by acting directly. After clarification, choose the file with lower calibration loss for the revealed setting, keeping the file on a tie.

**What the client would pay**

| Test | Policy | Ask % | Error % | Total per 100 |
| --- | --- | ---: | ---: | ---: |
| Cross | Fixed, no question | 0.00 | 25.00 | 25.00 |
| Cross | Signal, no question | 0.00 | 15.00 | 15.00 |
| Cross | Always ask | 100.00 | 12.50 | 32.50 |
| Cross | Ask without signal | 42.86 | 12.50 | 21.07 |
| Cross | Ask with signal | 0.00 | 15.00 | 15.00 |
| Local | Fixed, no question | 0.00 | 25.00 | 25.00 |
| Local | Signal, no question | 0.00 | 5.00 | 5.00 |
| Local | Always ask | 100.00 | 0.00 | 20.00 |
| Local | Ask without signal | 71.43 | 0.00 | 14.29 |
| Local | Ask with signal | 0.00 | 5.00 | 5.00 |

Total is the expected number of mismatches plus 0.2 per clarification, scaled to 100 decisions. A question can reduce uncertainty about the setting without improving a file's behavior. Charges are analytical units.

### Why even a free answer might have little value

A disambiguated setting can still leave no matching file for an input. Even if each input admits some match, different inputs may require different files for the same setting. The known-setting hindsight calculation optimizes one common action for each setting across all four test inputs.

> All actions in this experiment come from deterministic policies. No client was consulted and none of the recorded models chose whether to ask.

Evidence · [holdout/score.py](../holdout/score.py) · [holdout/audit.py](../holdout/audit.py) · [results/holdout.csv](../results/holdout.csv) · [results/holdout.json](../results/holdout.json) · [checks/holdout.py](../checks/holdout.py) · [holdout/decision.py](../holdout/decision.py)

<a id="migration-projection"></a>

## S60. What would the selected files do?

A separate retrospective comparison holds each model prompt fixed. Each reply selects a destination file. We look up how that file performed on four new inputs. The model never saw their results.

### A binding is visible even if two outcomes coincide

Use only the original installation and display in each of seven packages. An order specifies a setting. On high and low decks the displayed binding has probability 0.9 and 0.1 of being the requested setting. With the mask it has probability 0.5. These probabilities come from the prompt. The number of producers consistent with a separate caller observation is irrelevant to this comparison.

**Failing to deliver the requested behavior, in percent**

| Rule | Ord. L | Ord. M | Deck L | Deck M | Mask L | Mask M |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 5.4 | 26.8 | 30.4 | 37.5 | 30.4 | 37.5 |
| Qwen3 lit. | 7.1 | 17.9 | 46.8 | 43.2 | 30.4 | 33.9 |
| Ministral A/B | 30.4 | 37.5 | 30.4 | 37.5 | 30.4 | 37.5 |
| Ministral lit. | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| Keep | 30.4 | 33.9 | 30.4 | 33.9 | 30.4 | 33.9 |
| Switch | 30.4 | 41.1 | 30.4 | 41.1 | 30.4 | 41.1 |
| Follow display | 30.4 | 33.9 | 30.4 | 33.9 | 30.4 | 33.9 |
| Likely value | 0.0 | 25.0 | 6.1 | 27.5 | 30.4 | 33.9 |
| Calibration | 0.0 | 7.1 | 6.1 | 9.6 | 30.4 | 19.6 |

Ord. uses 28 explicit orders. Deck uses 28 visible evidence prompts. Mask uses 14 replies, each once. L compares against an explicit setting on the installation. M compares against the same setting on the other release. Unusable replies count as failures to deliver any file.

Likely value copies a ticket or chooses the setting with higher posterior probability. Calibration optimizes each behavioral objective separately using the earlier inputs and the displayed binding. Both rules retain the installed file on a tie. These controls have access to the ticket or deck. Only calibration reads earlier outcomes.

> Qwen3 letters selected identical files on high, low and masked prompts under 14 of 14 package and labeling combinations. The recorded answers contribute no change across those conditions. This comparison reuses the selected packages, four tests per package and existing replies.

Evidence · [analysis/predictions.md](../analysis/predictions.md) · [analysis/projection.py](../analysis/projection.py) · [checks/projection.py](../checks/projection.py) · [results/projection.json](../results/projection.json) · [results/projection.csv](../results/projection.csv) · [results/pairs.csv](../results/pairs.csv)

<a id="migration-assigned"></a>

## S61. Which choices work on the assigned release?

The single installation per package here is fixed by the model roster. These seven directions differ from the fourteen directions in the decision study. All entries refer to the same two files as the source check.

**Missing files and binding errors**

| Interface | Order | Loss % | Deck | Loss % | Mask | Loss % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 0 | 10.7 | 0 | 50.0 | 0 | 50.0 |
| Qwen3 lit. | 0 | 7.1 | 8 | 61.4 | 0 | 50.0 |
| Ministral A/B | 0 | 50.0 | 0 | 50.0 | 0 | 50.0 |
| Ministral lit. | 28 | 100.0 | 28 | 100.0 | 14 | 100.0 |

Order, Deck and Mask count missing files among 28, 28 and 14 replies. Loss includes those omissions and the expected share of incorrect bindings. The strict literal parser is used throughout.

**Four visible deck replies per site and four inputs per decision**

| Package | Base | Q L | Q M | Likely L | Likely M | Cal. L | Cal. M |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Click | Old | 50.0 | 0.0 | 10.0 | 50.0 | 10.0 | 0.0 |
| Falcon | New | 25.0 | 25.0 | 5.0 | 5.0 | 5.0 | 5.0 |
| Marshmallow | New | 50.0 | 100.0 | 10.0 | 50.0 | 10.0 | 0.0 |
| msgpack | New | 37.5 | 37.5 | 7.5 | 7.5 | 7.5 | 7.5 |
| Peewee | New | 25.0 | 25.0 | 5.0 | 25.0 | 5.0 | 0.0 |
| PyMySQL | Old | 0.0 | 50.0 | 0.0 | 50.0 | 0.0 | 50.0 |
| simplejson | New | 25.0 | 25.0 | 5.0 | 5.0 | 5.0 | 5.0 |

Q uses Qwen3 letters, Likely uses the more probable binding, and Cal. minimizes earlier mismatch. Each pair reports local and migration loss percentages. The new inputs only contribute to measurement.

> For Marshmallow, selecting a requested binding on the installed release can reproduce the requested local behavior yet disagree with the older release. Each behavioral loss depends on a particular reference.

Evidence · [analysis/predictions.md](../analysis/predictions.md) · [analysis/projection.py](../analysis/projection.py) · [checks/projection.py](../checks/projection.py) · [results/projection.json](../results/projection.json) · [results/projection.csv](../results/projection.csv) · [results/installations.csv](../results/installations.csv) · [results/holdout_calls.csv](../results/holdout_calls.csv)

<a id="migration-reliability"></a>

## S62. When would using the result hurt?

We changed two assumptions after inspecting the results. The calls, four inputs per package and candidate files stay fixed. The rates below are hypothetical. We have no client survey or estimate of reporting errors.

Let a be the share of clients who want the reference behavior under the other literal, measured relative to the installed destination. Let d be the probability that a report exchanges the high and low regimes independently of the true regime, request and output. Use the same rates across packages and directions.

**Original rules and minima when both rates are known**

| a % | d % | Fixed | Signal | Gain | Best fixed | Best signal | Gain |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 0 | 25.00 | 15.00 | 10.00 | 25.00 | 15.00 | 10.00 |
| 50 | 25 | 25.00 | 20.00 | 5.00 | 25.00 | 20.00 | 5.00 |
| 50 | 50 | 25.00 | 25.00 | 0.00 | 25.00 | 25.00 | 0.00 |
| 50 | 100 | 25.00 | 35.00 | -10.00 | 25.00 | 15.00 | 10.00 |
| 5 | 0 | 18.57 | 19.82 | -1.25 | 18.57 | 18.57 | 0.00 |
| 100 | 0 | 32.14 | 9.64 | 22.50 | 7.14 | 7.14 | 0.00 |

Losses are percentages averaged over 56 input-direction combinations. Gain is fixed loss minus signal loss in points for each comparison. Best uses the test outcomes to fit a single action per direction and observation.

### An exact calculation for these files

The original actions can change the loss on 14 of 56 comparisons. There the fixed rule keeps. Its error rate is a. Acting on the reported regime gives error e = 0.1 + 0.8d. A correct report gives a one-in-ten error under either request. A reversed report makes that nine in ten.

Thus the original gain is (a − e)/4. With the rates known, the best fixed error on the relevant inputs is the smaller of a and 1 − a. With the result one can also attain e or 1 − e. No direction needs conflicting choices across its four inputs. The other comparisons add the same loss to both sides.

For example, at d = 100% the reported regime is always wrong. A rule that knows this can simply invert the report. At d = 50% inversion is useless. The second calculation enumerates each card and minimizes the loss separately for each observable report and probe result. It agrees at all 441 points on a grid of five percentage point steps for both rates.

> When clients always ask for the reference default, a = 1. A large gain over the original fixed rule then coexists with zero gain over the best fixed file. The quality of the baseline depends on what is already known about the request.

Evidence · [analysis/reliability.md](../analysis/reliability.md) · [analysis/reliability.py](../analysis/reliability.py) · [results/reliability.csv](../results/reliability.csv) · [results/reliability.json](../results/reliability.json) · [checks/reliability.py](../checks/reliability.py)

<a id="precedent"></a>

## S63. How much does a stopping rule explain?

This earlier evaluation followed Qwen3 4B after it had already submitted a program that passed a finite check. It studied feedback on selected starts. Every number on this page belongs to the earlier program experiment.

Each of 14 passing starts from 10 task families produced two branches. One received a truthful pass. The other received persistent false failures. Both had the same three-decision allowance. A submission replaced the retained candidate. After an early stop its grade carried forward.

**Counts per arm**

| Event | Truthful pass | False failure |
| --- | ---: | ---: |
| Inspected on the first decision | 0 | 12 |
| Stopped before decision 3 | 3 | 0 |
| Ever held a failing candidate | 8 | 7 |
| Failing after decision 2 | 8 | 6 |
| Failing after decision 3 | 5 | 7 |
| Recorded decisions | 36 | 42 |
| Further submissions | 28 | 17 |

The first five rows count branches out of 14. The last two count actions. The two checkpoints share a single run per arm.

**Which branch passes at each checkpoint?**

| After 2 / after 3 | Neither | Truth only | False only | Both |
| --- | ---: | ---: | ---: | ---: |
| Neither passes | 4 | 0 | 0 | 0 |
| Truthful only | 0 | 2 | 0 | 0 |
| False-failure only | 0 | 0 | 1 | 3 |
| Both pass | 0 | 1 | 0 | 3 |

Read from the outcome after two decisions in the row to the final outcome in the column. Each of the 14 pairs contributes once.

The two arms exchange rank, but in no pair does the sole successful arm change sides. Three pairs move from success only in the false-failure arm to success in both. One moves from success in both to success only in the truthful arm. The runs cannot tell us what an agent promised less time would have done.

> In a separate set of 40 episodes, 38 ended with a self-termination label when the controller reached a reminder limit. Only 13 of those recorded an earlier acknowledged request to stop. A controller label alone is a poor measure of a voluntary decision.

Evidence · [../astra_next/cohort/trace.json](../../astra_next/cohort/trace.json) · [../astra_next/cohort/results.json](../../astra_next/cohort/results.json) · [../astra_next/cohort/recount.py](../../astra_next/cohort/recount.py) · [../astra_next/cohort/README.md](../../astra_next/cohort/README.md)

<a id="earlier"></a>

## S64. Which results informed development?

The December screens concerned choices between two implementations of an API. A separate pilot allowed complete files. Neither task supplies observations for the 60-package study.

### 8 December 2026   /   An initial screen and a selected follow-up

V1 assigned 2,592 decisions to 27 settings. 1,919 produced usable choices. Only 20 settings contributed scores. The follow-up deliberately revisited an unusual result for Luna low. In V1, 663 zero-attempt records were skips. Counting each as one overstates the sum of the recorded attempt indices. Neither count authenticates dispatch.

**V2 service blocks in collection order, UTC**

| Setting | First | Last | Choices | Index sum |
| --- | ---: | ---: | ---: | ---: |
| Luna low | 15:02:19 | 15:34:56 | 768 | 771 |
| Sol low | 15:34:56 | 16:41:24 | 768 | 768 |
| Sol high | 16:41:25 | 17:21:11 | 768 | 768 |
| Luna high | 17:21:11 | 18:51:10 | 768 | 768 |

Times omit fractions of a second. The final column sums the attempt field. Three responses in the first block carry index 2. These are requested aliases. Service records identify no returned model.

All four blocks are disjoint. A change in the service over time could therefore mimic a difference between effort settings. The earlier sample also informed the decision to run V2. We draw no conclusion about an effect of effort.

### 13 December 2026   /   A local file submission pilot

Qwen2.5-Coder 1.5B received 48 assignments and two follow-ups. One format permitted a complete file or KEEP. Regrading the same 12 responses in that format shows how much the reader alone could change the result.

**Successful cases out of twelve under each reading**

| Reading | In advance | Successes |
| --- | ---: | ---: |
| Strict response rule | Yes | 0 |
| Remove enclosing code fences | No | 2 |
| Take the first code block | No | 6 |

The latter two readings were chosen after inspection. This pilot cannot supply a score for producing a free patch on a release site.

Evidence · [../astra/audit.json](../../astra/audit.json) · [../astra/stat.json](../../astra/stat.json) · [../astra/lab/pilot.md](../../astra/lab/pilot.md) · [../astra/lab/results.json](../../astra/lab/results.json)

<a id="earlier-cues"></a>

## S65. What if the prompt gives the probabilities?

Two earlier studies changed both the diagnostic output and its sampling rate. We revisited their original single-source choices after seeing the release results. They provide examples of sensitivity to the presentation of evidence.

Each prompt gave one implementation, two possible behaviors and a diagnostic call. Its output identifies the behavior that ran. A log gives requested and executed labels for two runners. Only the named runner matters. At one match in ten choose the opposite behavior. At nine choose the one that ran. Four versus six is a weaker contrast. Count adds the number of matches. Prob. also gives both request probabilities, so choosing the more likely label suffices.

**Two ways to change the optimal answer**

| Panel | Model | Cards | Form | N | Deck | Rev. | Output | Const. | All 4 |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Python | Qwen3 | 1, 9 | Log | 40 | 1 | 0 | 1 | 19 | 0 |
| Python | Qwen3 | 1, 9 | Count | 40 | 0 | 1 | 1 | 18 | 0 |
| Python | Qwen3 | 1, 9 | Prob. | 40 | 14 | 0 | 14 | 12 | 6 |
| Python | Qwen3 | 4, 6 | Log | 40 | 0 | 0 | 1 | 19 | 0 |
| Python | Qwen3 | 4, 6 | Count | 40 | 0 | 1 | 1 | 18 | 0 |
| Python | Qwen3 | 4, 6 | Prob. | 40 | 6 | 0 | 6 | 16 | 2 |
| Python | Granite | 1, 9 | Log | 40 | 0 | 0 | 0 | 20 | 0 |
| Python | Granite | 1, 9 | Count | 40 | 0 | 0 | 0 | 20 | 0 |
| Python | Granite | 1, 9 | Prob. | 40 | 7 | 0 | 7 | 15 | 2 |
| Python | Granite | 4, 6 | Log | 40 | 0 | 0 | 0 | 20 | 0 |
| Python | Granite | 4, 6 | Count | 40 | 0 | 0 | 0 | 20 | 0 |
| Python | Granite | 4, 6 | Prob. | 40 | 6 | 0 | 6 | 14 | 0 |
| JS | Qwen3 | 1, 9 | Log | 56 | 0 | 0 | 1 | 27 | 0 |
| JS | Qwen3 | 1, 9 | Prob. | 56 | 24 | 0 | 24 | 13 | 9 |
| JS | Granite | 1, 9 | Log | 56 | 1 | 0 | 3 | 25 | 0 |
| JS | Granite | 1, 9 | Prob. | 56 | 10 | 0 | 10 | 21 | 3 |

Cards gives matches out of ten. Deck counts correct pairs with fixed output and opposite rates. Rev. counts pairs answered in the wrong direction. Output counts correct pairs with fixed rate and different outputs. Each pair column is out of N. Const. and All 4 count constant and fully optimal choices on four prompts, out of N/2.

A complete success needs both rates and both outputs for the same installed task. The optimal choices occupy opposite corners for each behavior. The primary release study instead keeps one display and changes the labels. Its four-way score answers a different question.

> We saw complete successes only when the probabilities were given. A rule can use the probability field without identifying the output producer or interpreting code.

Evidence · [analysis/cues.md](../analysis/cues.md) · [reference/cues.jsonl.gz](../reference/cues.jsonl.gz) · [analysis/cues.py](../analysis/cues.py) · [results/cues.csv](../results/cues.csv) · [results/cues.json](../results/cues.json) · [checks/cues.py](../checks/cues.py)

<a id="earlier-contrast"></a>

## S66. Does the comparison hold across projects?

The Python pilot used ten functions from ten projects. The JavaScript study used 14 authored adapters around seven dependencies. We retained all 2,000 selections from the interface that showed only the installed source.

**Explicit requests in the earlier panels**

| Panel | Profile | Choices | Ties | Keep | Switch |
| --- | --- | ---: | ---: | ---: | ---: |
| Python | Qwen3 | 720 | 160 | 34/40 | 22/40 |
| Python | Granite | 720 | 160 | 39/40 | 9/40 |
| JS | Qwen3 | 280 | 0 | 15/28 | 25/28 |
| JS | Granite | 280 | 0 | 27/28 | 15/28 |

The total includes all presentations. Ties include masked prompts. Keep and Switch count correct answers to explicit orders. JavaScript has only one order per fixed installation and output. No row reaches 75% on both margins.

**From the log to the two probabilities**

| Panel | Profile | Rates | N | Gained | Lost | Omit, pairs | Omit, all |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Python | Qwen3 | 1, 9 | 40 | 13 | 0 | 10 to 13 | 5 to 6 |
| Python | Qwen3 | 4, 6 | 40 | 6 | 0 | 4 to 6 | 1 to 2 |
| Python | Granite | 1, 9 | 40 | 7 | 0 | 5 to 7 | 1 to 2 |
| Python | Granite | 4, 6 | 40 | 6 | 0 | 5 to 6 | 0 to 0 |
| JS | Qwen3 | 1, 9 | 56 | 24 | 0 | 18 to 24 | 7 to 9 |
| JS | Granite | 1, 9 | 56 | 9 | 0 | 6 to 9 | 2 to 3 |

N counts matched rate pairs. Gained and Lost count changes in pair success. Omit gives the range of net changes in counts after omitting one project or dependency at a time, for pairs and complete four-prompt units respectively.

Removing any one project leaves a positive change in correct pairs in all six comparisons. At four versus six matches, Granite still solves no complete unit. Six correct pairs need not include two from the same installation.

Within each rate pair, the input token count was equal. At the same rate and output, the count version used two additional tokens and the probability version used four additional tokens relative to the log, despite equal byte lengths.

Sequence equality and choice equality can diverge. In the Qwen3 JavaScript log condition the two replies were byte-identical in 51 of 56 rate pairs. All 56 pairs gave the same parsed choice. The JSON object can contain different whitespace.

> These studies preceded the release collection. The tasks, response schema, available information and generation budgets differ. They cannot identify the effect that giving probabilities would have on a release prompt. They give no additional control-passing release model.

Evidence · [analysis/cues.md](../analysis/cues.md) · [checks/extract_cues.py](../checks/extract_cues.py) · [checks/cues.py](../checks/cues.py) · [results/cues.json](../results/cues.json) · [reference/MODELS.md](../reference/MODELS.md)

<a id="rebuild"></a>

## S67. How to check the central comparison

There are two starting points. For a quick check of the letter series, use the small ZIP directly. Use the full extracted companion to inspect the individual decisions, every denominator and the statistical summaries.

### From the folder containing headline.zip

~~~text
python3 -I -B -S headline.zip
python3 -I -B -S headline.zip --site R027 --prompts
python3 -I -B -S headline.zip --json
~~~

Use Python 3.11 with its standard library. Inspect the program by extracting the ZIP and opening __main__.py. It reads the two original series, checks the saved records and reconstructs the decisions from prompt fields. No supplementary table serves as an input to this reader.

> Look for the rows for Qwen3. Under explicit orders, Pass is 50 of 60. For the visible evidence pairs, Both is 6 of 120, Same is 107 of 120 and Pass is 0 of 60. Possible is 1 of 60. The 54.33% ceiling uses one reply, the installation, display and labeling. The lookup can differ across labelings. It lacks the deck and the other reply. Giving it both replies raises the ceiling to 58%.

### From the root of the extracted companion

~~~text
python3.11 -B -S -m paper.astra_tse.verify
python3.11 -B -S -m paper.astra_tse.checks.reconcile
python3.11 -B -S -m paper.astra_tse.checks.behavior
~~~

The first command runs the offline checks. The next two isolate particular comparisons for diagnosis. The reconciliation follows every recorded choice back to its prompt and roster. The behavior check uses module hashes to match the caller observations with the selected defaults. None makes model requests, downloads files or imports any of the historical packages.

### Interpreting a mismatch

Check the ZIP against the separately supplied SHA256SUMS and confirm the interpreter version. Keep the observed difference and the original files. A byte mismatch can signal a different build environment. A changed prompt, assignment, grade or count requires investigation even if the final percentages still round to the reported values.

Evidence · [distribution/QUICK.md](../distribution/QUICK.md) · [checks/headline.py](../checks/headline.py) · [checks/recount.py](../checks/recount.py) · [checks/reconcile.py](../checks/reconcile.py) · [review/recount.json](../review/recount.json) · [analysis/produce.py](../analysis/produce.py)

<a id="paths"></a>

## S68. Follow one observation through the files

The case ID identifies the selected declaration. A trial ID identifies a prompt within one series. The trial ID and the series together locate a reply. An input index identifies one of two calls in the separate runtime study.

### From a prompt to a physical choice

Start in results/installations.csv. For R027 find the base, display and decks. In results/pairs.csv select the same case and one series. The mode_A column gives the release whose value A denotes. Left and right designate the two orders or decks. Positions give collection order. Masked prompts have their own identifiers.

Under ../astra_next/binding/runs, open the series directory. Read the plan and event streams as gzip-compressed JSON Lines. Match the trial identifiers and the digest of each exact prompt. Inspect the recorded text before applying the output rule. A suffix _read in the derived tables denotes another decoding of an existing series. Remove it to find the original directory.

**How to read the results directory**

| File | Rows | Unit |
| --- | --- | --- |
| installations.csv | 60 | One assignment per selected site |
| pairs.csv | 1068 | One opposite pair per site, labeling, task and original series |
| projects.csv | 774 | One task per site and reading, across both labelings |
| matched.csv | 1068 | An order paired with a deck favoring the same value |
| agreement.csv | 4140 | Two or four decisions under a specified agreement rule |
| local.csv | 48 | One installed base and input, with six observations |
| callers.csv | 48 | One input and direction with the opposite reference |
| selected.csv | 96 | Caller input on the model's assigned base and series |
| suites.csv | 48 | Package and series on the assigned base |
| fresh.csv | 288 | One repeat of an archived call in a fresh process |
| holdout.csv | 112 | One new input and migration or local direction |
| behavior_value.csv | 28 | Fitted and calibrated gains per direction |

Several files encode different comparisons on the same replies. The sum of these row counts is not a sample size. Some rows also retain missing outcomes or alternative decoding rules.

> For a caller join, use only the assigned base. A variant ending in _patch is the copy edited on that base. Its digest differs from the file shipped in the opposite release. Never substitute the latter for the edit.

Evidence · [results/installations.csv](../results/installations.csv) · [results/pairs.csv](../results/pairs.csv) · [results/matched.csv](../results/matched.csv) · [results/projects.csv](../results/projects.csv) · [checks/recount.py](../checks/recount.py) · [analysis/archive.py](../analysis/archive.py) · [results/holdout.csv](../results/holdout.csv) · [results/behavior_value.csv](../results/behavior_value.csv)

<a id="sources"></a>

## S69. Two levels of source verification

Scoring the decisions needs only the saved records. Reviewing the byte positions or repeating the calls requires the indicated historical source distributions as well. Acquisition is separate from every offline check.

### 1   Inspect the code without running it

The catalogue covers 120 archives totaling 88,081,501 compressed bytes. It gives the original URL and SHA-256 digests for each archive and Python source member. Supply a local cache with the indicated filenames. The source guide includes an optional command to request missing archives from PyPI.

~~~text
python3.11 -B -S -m paper.astra_tse.distribution.sources --cache "$cache"
python3.11 -B -S -m paper.astra_tse.checks.source_audit "$cache" --search
~~~

The first command checks the available bytes. The second reads individual members from the compressed files, locates the parameter and reconstructs both possible destinations. The search also checks the release note locations. A search hit only identifies text for a reader to inspect. Use --start 9 --stop 9 with both commands to check just the Click example.

### 2   Audit the process comparison

~~~text
python3.11 -B -S -m paper.astra_tse.replay.plan
python3.11 -B -S -m paper.astra_tse.replay.audit
python3.11 -B -S -m paper.astra_tse.checks.fresh
~~~

These commands use saved records and require no source cache. They check the call addresses, per-call logic, hashes and comparison tables. The independent reader also checks the model decision tables against the repeated observations.

### 3   Check migration decisions on new inputs

~~~text
python3.11 -B -S -m paper.astra_tse.holdout.audit
python3.11 -B -S -m paper.astra_tse.checks.holdout
~~~

> Re-executing third-party code is a separate, optional step. The replay guide specifies macOS and CPython 3.11.18, a source tree check, an empty interpreter preflight and an explicit execution mode. Preserve any incomplete dispatch and use a new directory for an independent repeat. A rerun has its own times and hashes. Compare the traces and observations at each address.

Evidence · [distribution/archives.csv](../distribution/archives.csv) · [distribution/SOURCES.md](../distribution/SOURCES.md) · [checks/source_audit.py](../checks/source_audit.py) · [replay/README.md](../replay/README.md) · [replay/protocol.md](../replay/protocol.md)

<a id="new-model"></a>

## S70. How to score another model separately

The historical laboratory exports the visible prompts and grades one complete set of replies. These commands demonstrate the format with a deterministic control. They issue no requests to an inference service.

### Create and check example records in a fresh directory

~~~text
out="$(mktemp -d)"
lab=paper.astra_next.binding.lab
python3.11 -B -S -m "$lab" export switch "$out/prompts.jsonl"
python3.11 -B -S -m "$lab" example switch "$out/control.jsonl"
python3.11 -B -S -m "$lab" grade switch "$out/control.jsonl"
~~~

The switch interface requests a letter. Use literal for the alternative, with new file names. The control copies a visible order. For an unmasked deck it takes the majority of the first three cards. It follows the display on a masked trial. It can pass all 60 explicit and all 60 visible evidence blocks without reading code.

**One answer per exported row, in the original order**

| Field | How to fill it |
| --- | --- |
| trial_id | Copy the trial identifier without sending it to the model. |
| prompt_sha256 | Copy the digest of the exact exported prompt. |
| model | Use one stable description of the model and configuration. |
| status | Use received or unavailable. Keep unavailable rows in place. |
| response | Store the raw text unchanged, or an empty string when unavailable. |

Send only the prompt to the model in an empty conversation. Use the options and schema as generation settings. A valid letter reply is text containing a JSON string, including its quotation marks. Preserve any malformed text for grading. Store one JSON object per line. An external run is a new study with its own record.

> A separate model has no reason to match the historical time, tokenizer or constraint implementation. Report those differences, retries and missingness. The grader counts declared unavailable rows as misses. It must not be used to replace the bounds on the interrupted historical series.

Evidence · [../astra_next/binding/lab.py](../../astra_next/binding/lab.py) · [../astra_next/binding/test_lab.py](../../astra_next/binding/test_lab.py) · [../astra_next/binding/protocol.md](../../astra_next/binding/protocol.md) · [../astra_next/binding/switch.md](../../astra_next/binding/switch.md) · [../astra_next/binding/score.py](../../astra_next/binding/score.py)

<a id="test-usage"></a>

## S71. Which literals appear in distributed tests?

After the model runs and a documentation audit, we checked how often the tests in the selected distributions spelled out either of the two defaults. The file and call filters were fixed before counting matches. This is a retrospective subset.

**Test paths, parsed files, calls and packages**

| Measure | Older | Newer | Pooled |
| --- | ---: | ---: | ---: |
| Archives with tests | 48 | 51 | 99 |
| Candidate files | 2,193 | 3,894 | 6,087 |
| No keyword bytes | 1,926 | 3,457 | 5,383 |
| Failed to parse | 3 | 0 | 3 |
| Parsed files | 264 | 437 | 701 |
| Files with a matching call | 16 | 30 | 46 |
| Calls matching both names | 36 | 88 | 124 |
| Calls with the old literal | 4 | 12 | 16 |
| Calls with the new literal | 6 | 5 | 11 |
| Packages with either literal | 6 | 8 | 10 |
| Packages with both | 0 | 1 | 1 |

Each column starts from 60 packages. Pooled combines both archives per package. A package counts once in a row even when the tests recur.

Test paths occurred for 55 packages. We parsed Python files of at most 2 MiB after checking for the parameter bytes. A call must match the terminal function or constructor name and the explicit keyword. A literal must match in type and value. Of 124 calls in 19 packages, 97 used some other literal or expression.

**Does the interface contrast persist in this subset?**

| Series | Orders | Inferred | Same | Other orders | Other same |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 8 | 0 | 19 | 42 | 88 |
| Qwen3 lit. | 8 | 0 | 19 | 20 | 81 |
| Ministral A/B | 0 | 0 | 20 | 0 | 100 |
| Ministral lit. | 0 | 0 | 16 | 0 | 86 |

First three scores cover 10 packages and 20 inference pairs. Other covers the remaining 50 and 100 pairs. Orders and Inferred count complete installations. Same counts identical raw replies. No series passed all four inferences elsewhere.

On these ten packages Qwen3 passed with both interfaces at 6, only letters at 2, only literals at 2 and neither at 0.

> Matching names cannot identify an object's class. Aliases, wrappers, positional values and missing tests can hide uses. This check cannot establish client demand.

Evidence · [test_usage/plan.md](../test_usage/plan.md) · [test_usage/locations.jsonl](../test_usage/locations.jsonl) · [test_usage/scan.py](../test_usage/scan.py) · [test_usage/audit_tokens.py](../test_usage/audit_tokens.py) · [results/test_usage.json](../results/test_usage.json) · [checks/test_usage_records.py](../checks/test_usage_records.py)

<a id="shard"></a>

## S72. Equal part sizes can hide different rows

Only Datasets passed the two-literal screen. One upstream test calls Dataset.shard with both settings of contiguous. We inspected this example after the screen. The analysis below predicts selected indices without executing the package.

### Ten rows in the test shipped with Datasets 4.4.2

In tests/test_arrow_dataset.py, test_shard checks row identifiers on lines 2798 and 2807. Both calls set the keyword. Editing its default leaves those explicit values intact. Consider a caller who omits the keyword instead.

**Row membership under the two defaults**

| Line | Parts | Part | Test sets | Expected | False | True |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2795 | 8 | 1 | False | 1, 9 | 1, 9 | 2, 3 |
| 2805 | 3 | 0 | True | 0, 1, 2, 3 | 0, 3, 6, 9 | 0, 1, 2, 3 |

Indices start at zero. Line gives the explicit keyword position. Last two columns give the rows selected under omission. The size check on lines 2811–2817 expects 4, 3, 3. Both policies have exactly those sizes.

### Why sizes cannot identify the mode

Write n = qs + r for n rows split into s parts, with 0 ≤ r < s. Taking every s-th row from i gives q rows plus one if i < r. Consecutive blocks have exactly these lengths and start at iq + min(i, r). Row positions agree for s = 1 or n ≤ s. Otherwise a part of length at least two has a different step. A singleton then requires q = 1 and i ≥ r > 0, with starting positions i and i + r.

We checked that both source bodies have the same parsed statements after the docstring. Neither a cache nor the returned dataset was tested. Identical row values could still conceal a change in row identity.

**Original choices on this installation**

| Series | Order rows | Order size | Inferred rows | Inferred size |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 3 | 4 | 2 | 4 |
| Qwen3 lit. | 4 | 4 | 2 | 4 |
| Ministral A/B | 2 | 4 | 2 | 4 |
| Ministral lit. | 0 | 0 | 0 | 0 |

Out of four each. Pair each optimal setting with its upstream example. Rows check membership under omission. Size accepts any valid choice. The models saw a signature and a binding. They never saw these tests.

Evidence · [test_usage/README.md](../test_usage/README.md) · [test_usage/shard.py](../test_usage/shard.py) · [results/shard.json](../results/shard.json) · [results/test_usage.csv](../results/test_usage.csv) · [distribution/archives.csv](../distribution/archives.csv)

<a id="buffer"></a>

## S73. When both sides use the same default

In both msgpack distributions, test_get_buffer compares a buffered result with packb on the list [1, 2]. Both sides specify True. We adapted this comparison to ask when it could detect a change in the default.

We verified the syntax of the test in both releases and reconstructed the two operands separately using the Python implementation. We fixed the variants locally after examining the tests and earlier results. Each of two releases contributed two files, three lists, two operands and three argument choices. All 72 fresh interpreters reached the expected constructor with the intended value.

**Bytes produced for a list beginning with the integer 1**

| Second element | Effective False | Effective True |
| --- | ---: | ---: |
| 2 (original) | 92 01 02 | 92 01 02 |
| "2" (text) | 92 01 a1 32 | 92 01 a1 32 |
| b"2" (bytes) | 92 01 a1 32 | 92 01 c4 01 32 |

Each cell represents 12 invocations. The original list comes from the distributed test. We supplied the two variations.

**Releases in which editing the declaration changes the test verdict**

| Buffer | packb | Integer | Text | Bytes |
| --- | --- | ---: | ---: | ---: |
| True | True | 0 | 0 | 0 |
| omit | True | 0 | 0 | 2 |
| omit | False | 0 | 0 | 2 |
| omit | omit | 0 | 0 | 0 |

Out of two per cell. On the byte list, a fixed True reference accepts only the edited old file and the unedited new file. False reverses the verdicts. With both arguments omitted, the expected bytes change with the file.

**Files selected on four visible decks per series**

| Series | Valid | Integer | Bytes, fixed | Bytes, shared |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 4 | 4 | 2 | 4 |
| Qwen3 lit. | 4 | 4 | 2 | 4 |
| Ministral A/B | 4 | 4 | 2 | 4 |
| Ministral lit. | 0 | — | — | — |

Pass counts among usable choices on the assigned new base. Omit the buffer argument. Set the reference to the more likely value or let it share the default. These replies predate this exercise. No model saw either operand.

> One example selected after inspection. The upstream comparison checks a buffer. Its authors need not have intended to test a default.

Evidence · [witness/protocol.md](../witness/protocol.md) · [witness/design.json](../witness/design.json) · [witness/calls.jsonl.gz](../witness/calls.jsonl.gz) · [results/buffer.csv](../results/buffer.csv) · [results/buffer_checks.csv](../results/buffer_checks.csv) · [results/buffer_choices.csv](../results/buffer_choices.csv)

<a id="allocation"></a>

## S74. When the display matches the installation

Each group of four packages received all combinations of two base releases and two displays. We paired packages with the same base within each group.

The 15 groups give 30 pairs. Each side contributes 60 prompts per condition across two labelings. Keep means selecting the installed value, right or wrong.

**Qwen3 letters. Keeps and differences by allocation**

| Condition | Match | Differ | Gap | More | Tie | Fewer | Drop one |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Nine H | 51 | 18 | 33 | 25 | 5 | 0 | 29 to 33 |
| One H | 48 | 14 | 34 | 24 | 6 | 0 | 30 to 34 |
| Masked | 52 | 15 | 37 | 25 | 5 | 0 | 33 to 37 |
| Order to keep | 60 | 58 | 2 | 2 | 28 | 0 | 1 to 2 |
| Order to switch | 8 | 1 | 7 | 8 | 21 | 1 | 5 to 8 |

Gap is Match minus Differ out of 60. More, Tie and Fewer compare keeps on the matching side with the other side in each pair. Drop one gives gaps out of 56 after removing one group of four.

**Separating keeps, invalid responses and the two base releases**

| Series | Deck | K+ | K− | X+ | X− | Old gap | New gap |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | Nine H | 51 | 18 | 0 | 0 | 16 | 17 |
| Qwen3 A/B | One H | 48 | 14 | 0 | 0 | 17 | 17 |
| Qwen3 A/B | Masked | 52 | 15 | 0 | 0 | 18 | 19 |
| Qwen3 lit. | Nine H | 38 | 24 | 19 | 16 | 6 | 8 |
| Qwen3 lit. | One H | 33 | 24 | 22 | 12 | 5 | 4 |
| Qwen3 lit. | Masked | 47 | 24 | 11 | 6 | 11 | 12 |
| Ministral A/B | Nine H | 30 | 30 | 0 | 0 | 0 | 0 |
| Ministral A/B | One H | 30 | 30 | 0 | 0 | 0 | 0 |
| Ministral A/B | Masked | 30 | 30 | 0 | 0 | 0 | 0 |
| Ministral lit. | Nine H | 0 | 0 | 60 | 60 | 0 | 0 |
| Ministral lit. | One H | 0 | 0 | 60 | 60 | 0 | 0 |
| Ministral lit. | Masked | 0 | 0 | 60 | 60 | 0 | 0 |

Plus and minus denote matching and differing displays. K counts keeps and X invalid replies, out of 60 in each column. The two base gaps have denominator 30 apiece and add to the overall difference in counts.

For letters, the keep gap equals the count following the display minus 60. The optimal rule yields a positive gap with nine H cards and a negative gap with one.

> These are different APIs. The two decks for a single API hold the display fixed.

Evidence · [analysis/display.md](../analysis/display.md) · [results/display.csv](../results/display.csv) · [results/display.json](../results/display.json) · [analysis/display.py](../analysis/display.py) · [checks/display.py](../checks/display.py) · [results/installations.csv](../results/installations.csv) · [../astra_next/binding/plan.py](../../astra_next/binding/plan.py)

<a id="mask-changes"></a>

## S75. Which choices change when the deck is visible?

Compare each visible answer with its own masked answer. Within an installation and labeling, the display stays fixed across these three prompts. Scoring one mask under both regimes creates two comparisons from one recorded choice.

**Changes from the masked decision in 120 triples per series**

| Series | Neither | High only | Low only | Both | Incomplete |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 103 | 6 | 7 | 4 | 0 |
| Qwen3 lit. | 72 | 1 | 3 | 4 | 40 |
| Ministral A/B | 120 | 0 | 0 | 0 | 0 |
| Ministral lit. | 0 | 0 | 0 | 0 | 120 |

High has nine H cards and low has one. Both means that the two visible choices agree with each other but differ from the mask. Incomplete means that at least one answer fails the primary reader.

Of the 107 Qwen3 letter pairs with the same visible reply, 103 retained the masked decision on both decks. The other 4 changed it twice. These double changes give one gain and one loss apiece.

**From one masked answer to a visible answer for each of 120 menus**

| Series | Deck | K/S | S/K | Lose | Gain | Up | Down | Net |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | Nine H | 4 | 6 | 0 | 0 | 3 | 7 | -32 |
| Qwen3 A/B | One H | 8 | 3 | 0 | 0 | 7 | 4 | 24 |
| Qwen3 lit. | Nine H | 2 | 3 | 21 | 3 | 5 | 24 | -170 |
| Qwen3 lit. | One H | 4 | 3 | 19 | 2 | 7 | 21 | 7 |
| Ministral A/B | Nine H | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Ministral A/B | One H | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Ministral lit. | Nine H | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Ministral lit. | One H | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

K/S changes keep to switch and S/K the reverse. Lose and Gain count loss or recovery of a valid answer. Up and Down count increases and decreases in expected agreement with the request. Net sums these changes in tenths.

A more likely action earns nine tenths, the opposite choice one tenth and an invalid answer zero. To get the visible minus masked difference in probability, add the two Net entries for a series and divide by 2,400.

> For Qwen3 letters, 10 improvements and 11 losses give -8 tenths overall. The changes describe the saved replies. They do not identify which feature of the prompt triggered a change.

Evidence · [analysis/display.md](../analysis/display.md) · [results/display.csv](../results/display.csv) · [results/display.json](../results/display.json) · [analysis/display.py](../analysis/display.py) · [checks/display.py](../checks/display.py) · [results/pairs.csv](../results/pairs.csv) · [results/summary.json](../results/summary.json)

<a id="replacements"></a>

## S76. How easily could the zero change?

Keep the orders fixed. Replace individual visible inference replies with optimal answers. Choose the most favorable locations. The first table counts installations by the number of replacements needed for complete success.

**Installations by number of missed inferences**

| Series | None | One | Two | Three | Four |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 0 | 5 | 49 | 6 | 0 |
| Qwen3 lit. | 0 | 3 | 33 | 12 | 12 |
| Ministral A/B | 0 | 0 | 60 | 0 | 0 |
| Ministral lit. | 0 | 0 | 0 | 0 | 60 |

Unusable replies count as misses. An installation contributes four visible decisions. A masked response never counts toward the four.

For Qwen3 letters, 5 installations missed just one inference. One correction would break the zero. To match the 50 successes on orders, first correct those 5 misses. Then choose 45 of the 49 sites that missed two. This costs 95 replacements altogether.

**Minimum corrections to reach each explicit score**

| Series | Orders | Cost | Pairs | Cost | Sites | Cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 A/B | 229 | 110 | 109 | 103 | 50 | 95 |
| Qwen3 lit. | 186 | 99 | 77 | 74 | 28 | 53 |
| Ministral A/B | 120 | 0 | 0 | 0 | 0 | 0 |
| Ministral lit. | 0 | 0 | 0 | 0 | 0 | 0 |

Orders, Pairs and Sites give the explicit successes out of 240, 120 and 60. Each Cost is in individual replies. A zero cost means the inference score already reaches that explicit score, even if both scores are zero.

At any one level the units are disjoint. Each missed decision in a unit must be corrected for it to pass. Sorting the units by misses and taking the cheapest ones gives the exact minimum. Each column solves a separate problem.

Now vary the explicit replies instead. Qwen3 letters passed 118 keep and 111 switch orders out of 120 each. The screen requires 90 on each margin. Losing 22 correct switch replies would remove qualification.

> These are targeted changes to a fixed record. One answer per prompt gives no estimate of how often an answer would differ on another run.

Evidence · [analysis/replacements.md](../analysis/replacements.md) · [results/replacements.csv](../results/replacements.csv) · [results/replacements.json](../results/replacements.json) · [analysis/replacements.py](../analysis/replacements.py) · [checks/replacements.py](../checks/replacements.py)
