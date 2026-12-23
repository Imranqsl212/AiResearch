# S9 File. Repository sample and continuation

Start in this extracted directory. Use CPython 3.11 (3.11.18 for the tables) with standard library only. All six commands below are offline. They do not execute repository code, query models or download files.

```sh
python3.11 -BS check_files.py
python3.11 -BS -m paper.caller_study.revision.intent.continuation calculate inputs rebuilt
python3.11 -BS -m paper.caller_study.revision.intent.continuation validate inputs rebuilt
python3.11 -BS check_files.py rebuilt
python3.11 -BS -m unittest discover -s paper/caller_study/revision/github_sample -t . -q
python3.11 -BS -m unittest paper.caller_study.revision.intent.test_cpu_stage -q
```

The continuation module runs the original selector, extraction checks and scorer with an updated reporting function. Invoking the historical report module directly produces prose about the earlier cutoff. It is preserved to document the original study. Compare results/FINDINGS.md, continuation.csv, timeline.json and summary.json. The original 373 records and interpretation remain in S6. The search index can change. Replaying the saved screening decisions, calculating statistics from facts and fetching sources again are three different operations.

## Where to look

* inputs/pages contains filtered search metadata. inputs/roster.csv is in the fixed retrieval order. Ranks 1–120 are web-topic projects, 121–540 are assertion-enriched projects and 541–700 are operation-enriched projects. Each gzip file under inputs/facts contains one attempt history, snapshot identifiers where available and derived measurements for a successful extraction. Search matches alone do not confer eligibility.
* inputs/interim-373.json and continuation.utc delimit the interim computation. The first 373 acquisition records predate the public posting of the second GitHub plan. The continuation was specified after that analysis. The OSF registration concerns the separate library panel. The files lock.utc, screen.json, search.csv, extraction.json and the per-project records provide the times in results/timeline.json. The first saved search page is a record of retrieval, not the time the query was sent.
* The local file-system creation and modification times of the S6 summary.json both read 12:47:12 UTC on 22 December 2026 (SHA-256 200f11a5d9a8af24dd1e757744ce7de1d2e4cfeee6d9c703d00160968ec3c788). This local evidence cannot establish when an investigator first read the estimates. Eligibility counts were visible before aggregate scoring. The recorded continuation assumes full knowledge of the interim results.
* Local collection ran through rank 428. The private CPU worker received only code, public repository names and numeric IDs. The two services used CPython 3.11 and the same bounded scanner. The worker had a 1.5 GiB process address-space limit. It used an empty file for the unused release roster and the same two name validators. inputs/transfer-* binds the ordered suffix to the full local list. inputs/receipt-* records the hashes of the compressed two-field records before the original local search metadata was restored. That step and duplicate handling in original rank order change the serialized wrapper. The per-snapshot fact digest is checked separately. inputs/provenance gives the notebook privacy and hardware settings. No account credential or notebook handle is needed.
* A uses grouped JSON byte expectations. The direction rule uses E only. Positive differences favor the within-project rule over compact. Inspect A_projects, A_fixtures, A_links, A_other_projects, A_attrition and A_deletion. The additional filters in continuation.csv apply only to the descriptive later E ranks. Samples of files, projects and owners are not interchangeable.
* During import the initial validator passed a two-section coverage object directly to a function expecting flat occurrence counts. It stopped before committing any transferred records. The corrected importer checks each section against the recorded sites and also checks their sum, all feature keys and parse errors. Tests cover omitted sections and inconsistent counts. The same checksummed notebook output was imported without another retrieval, selection change or edit to the extracted facts.
* B compares encodings of literal request data. C uses earlier numerical-rate and posterior decisions from the archived experiment. New source inputs affect only how much a wrong decision costs. C_profiles and C_by_operation use the same operation sets for the constructed and source inputs. D predicts explicit JSON arguments across files. See the stored program rules, PROTOCOL.md and EXTRA.md in paper/caller_study/revision/github_sample.
* sites.csv records source coordinates. inventory.csv and the individual JSON records give revisions, transport errors, byte caps, parse failures and omitted data. The projects are external works. Neither a public repository nor inclusion in this sample implies permission to republish its contents. No third-party source archives are included.

## Exploratory file and dependency checks

The file holdout was in the original plan. We added the following comparisons after seeing the full breakdown. They cannot validate the earlier prediction on a fresh sample.

* In matched_file_projects.csv, score the payload and file holdouts on exactly the same eligible path–fixture pairs in E. The former can use other payloads within the same file. The latter first drops that file, then excludes every example with the evaluated normalized payload in all other files. A repeated fixture is represented once for each qualifying path. Each row in matched_file.csv subtracts the right-hand error from the left-hand error. Each project counts equally. The 10,000 project draws follow the original GitHub sampling rule.
* In shared_groups.csv, connect contributing projects sharing an identical test file that supplies an assertion, and take the transitive closure within each comparison. Projects without an edge form their own group. The first project name in each component orders the groups. We used the same seed and Python choices rule for a further 10,000 resamples of whole components. Each draw uses the total of member project effects divided by its number of projects. The table shared_sensitivity.csv also includes an equal-component mean and the range after dropping one component. No custom list of projects or classifications based on project names entered the graph.
* In shared_projects.csv, unshared removes files with repeated test digests across the sampled repositories, recomputes eligibility and refits both rules before scoring. The payload comparison checks against the planned noncopied sensitivity. The other rows use only the matched cases. These filters cannot detect every common origin or near-copy. A small change in source text can separate two otherwise related files.

## Optional network verification

The primary replay above reproduces audit_targets.csv without GitHub. The observed audit_commits.csv records a separate one-time retrieval. It is included in the integrity check and excluded from byte-comparison of regenerated statistics because its timestamps and network availability can change. To attempt the same public commits in a fresh directory with no authentication, use the following command on a supported machine with curl, network access and sufficient disk space.

```sh
python3.11 -BS -m paper.caller_study.revision.github_sample.audit_snapshots inputs rebuilt replay-work
```

Targets are chosen by the two smallest stored tie hashes among successful projects and among eligible assertion projects in each frame, with overlap counted once. The comparison uses the complete extracted object, including source digests. No replacement is allowed for an unavailable revision. A matching audit checks extraction reproducibility. It is not an independent assessment of the scientific hypothesis.
