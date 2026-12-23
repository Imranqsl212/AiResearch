# S5. Scoring agreement, simple comparators and expected JSON representations

## Scope and timing

The [public protocol](https://github.com/Imranqsl212/AiResearch/blob/6226ccc06ffdd97dc2cae9f2222056385eee4631/paper/caller_study/revision/extension/PROTOCOL.md) applies only to panels A and B. The 7B recount, the earlier model results, the extra comparisons of those results, the historical Starlette patch and the literature review are outside its scope. Publication is a public GitHub commit on a project-controlled branch. There is no independent registration of these analyses.

| Record | Value |
| --- | --- |
| Public commit | 6226ccc06ffdd97dc2cae9f2222056385eee4631 |
| Protocol SHA-256 | f4f5f4a6f1ec6a8f1ceb4b3b26f63e166759467ee2d78352d9f9ec88da39d3a5 |
| GitHub commit time (UTC) | 2026-12-22 06:19:04 |
| Start of local archive collection (UTC) | 2026-12-22 06:19:34 |
| End of local archive collection (UTC) | 2026-12-22 06:20:39 |

The collection times are the local system log, not an independent timestamp. All 14 specified releases were retrieved by tag from GitHub. Commits come from the global PAX headers. The two encoder definitions were consulted to design the study. Their syntax was rechecked against pinned blobs. All selection and scoring rules in the plan were retained. Implementation details left open by the plan include use of Random.choices on sorted projects and one-based quantile ranks. Both plans and software should be inspected before reuse.

## Reproduce the tables

Extract S5_File.zip, change to S5 and use CPython 3.11 with its standard library. The examples use a fresh work directory and run serially. On macOS use shasum -a 256 -c SHA256SUMS. On Linux use sha256sum -c SHA256SUMS. No project source is imported or run. No inference, account or paid service is necessary.

The following steps use only the archive. The inputs directory contains the numerical projections used in the extra analyses, including control counts, block transitions and loss tables. The first and second inputs can also be replaced with the original S1 summary and S4 verified.json as described in extension/BASELINES.md. The original file hashes are in inputs/origins.json. Recalculation from these summaries does not independently reconstruct the underlying model replies.

~~~sh
python3.11 -B -S -m unittest extension.test_baselines extension.test_external -q
python3.11 -B -S extension/baselines.py inputs/initial.json inputs/followup.json work/earlier
diff -r Statistics/earlier work/earlier
~~~

Only the first command below needs network access if the sources are absent. It retrieves the fixed revisions as data from GitHub. It also accepts prior archives with the expected commit and text files with the expected Git blob IDs. If a download is unavailable, retain the frozen results, report the unavailable revision and avoid quietly substituting another release.

~~~sh
python3.11 -B -S extension/fetch_sources.py Statistics/external/inventory.csv work
python3.11 -B -S extension/case.py work/context work/case
diff -r Statistics/case work/case
python3.11 -B -S extension/external.py work/source work/external --verify Statistics/external/inventory.csv
diff -r Statistics/external work/external
python3.11 -B -S extension/crosscheck.py work/source > work/check.json
python3.11 -B -S -c 'import json,sys; sys.exit(json.load(open("work/check.json")) != json.load(open("Statistics/external/index.json")))'
~~~

Each diff and the final comparison should exit with status zero. The transport SHA-256 is for the first download. The replay compares the archive commit, eligible source digest and all counts, then keeps the original transport hash because GitHub compression and prefixes can change. Directory names for cached archives follow owner--repository.tar.gz. The score calculations require no network after collection.

## Scope of the 7B scoring check

Statistics/recount/agreement.json records the comparison with a separately returned table. Both direct control types and the numerical and posterior conditions at the strong rates were included. There were 48 responses per profile and installation, covering 2,880 distinct prompts answered by each of two profiles. The packet used masked profile and installation identifiers. It preserved prompt text but omitted the answer key and the original scores. A script and a note accompanied the table. The script was inspected as text. Only the CSV was used to compare counts.

The matching keys were masked profile and installation. The comparison required one row per key and checked 14 integer counts per row. These comprised two response totals (received and valid), four direct-control counts (two targets for each control), and four counts at each of two levels (correct under each display, gains and losses, for individual decisions and complete blocks). All 1,680 values matched. They are interdependent summaries. Agreement can mask compensating item differences and does not constitute a new sample or establish who performed the recount.

The aggregate file reports the comparison, not the original return. The separately supplied materials remain private. Recomputing scores from S1–S4 and checking the private return are distinct tasks. The latter also requires access to the returned table. The reported agreement does not cover weak evidence, the card display, the other profiles or independent model generation.

## Reading the records

* Statistics/earlier contains six CSV files documented in extension/BASELINES.md. The package comparisons use one assigned direction and an observed binding. The two-direction output experiment in S1 asks a different question. The estimates for the two rules with additional cost information do not represent the information available to the models.
* Statistics/external/inventory.csv gives the coverage of both panels by tag and revision. The source digest uses the sorted list of relative path and SHA-256 pairs serialized as compact JSON. exclusions.csv identifies the single parse failure. The columns A_excluded and B_excluded count syntactic candidates removed by the respective eligibility filters. Duplicate occurrences are preserved in sites.csv. Lines start at one and columns are zero-based UTF-8 offsets. Combine the repository, commit, path and line to locate each literal in GitHub.
* index.json lists SHA-256 identifiers per project for distinct eligible byte strings in A and for compact serializations in B. A second implementation written from the protocol matched every set. Both implementations were AI-assisted and use Python syntax trees. The agreement checks extraction only. It is separate from the 7B scoring comparison above.
* A_scores.csv records one row for each unique expectation. L, C, adaptive, tie_L and oracle are mismatch indicators. Zero is correct. A_projects.csv gives the eligibility flag, error counts, rates and paired changes. Groups use normalized JSON with sorted keys. The three singleton rows are descriptive and excluded from all primary comparisons. Aggregate results, deletion checks and resampling ranks are in summary.json.
* B_scores.csv and B_projects.csv distinguish whitespace, escaping, length and decoded equality. The 138 unique examples within projects exhaust the eligible frame. Here compact byte differences have no observed correctness label. Literal calls do not identify a client implementation.
* Statistics/case records a post hoc reconstruction of [a Starlette change](https://github.com/Kludex/starlette/commit/24de2bfc8aa99a084a9b4fcfab1e52d7a6747cd9) selected from [a public discussion](https://github.com/Kludex/starlette/discussions/2795). The suffix in patch.csv links a row to before- and after- entries in sources.csv. Here 1 means match. Three changed assertions represent two distinct requests. The WSGI assertion overlaps the release panel. In that panel the other Starlette expectation checks a WebSocket denial response in tests/test_applications.py, line 234. The two contexts need not share a formatter. The reconstruction tests the encoding of literal requests against edited strings, without executing either test suite.
* extension/sources.md and extension/newrefs.md document the targeted literature update. They are independent of the experimental script outputs.

No third-party source archives, private responses, developer materials or manuscript files are embedded in S5.
