# A fresh GitHub sample for the Python defaults study

Version 1, 22 December 2026. This plan covers new source measurements only. The [first protocol](https://github.com/Imranqsl212/AiResearch/blob/6226ccc06ffdd97dc2cae9f2222056385eee4631/paper/caller_study/revision/extension/PROTOCOL.md) and its results, including a failed prediction based on very few projects, and the earlier model results are already known. This is a replication with new repositories and additional descriptive analyses. The first sample stays separate. No new model inference, users, private source or paid computing.

## Fixed questions

1. In new repositories, can other tests in the same project predict the byte layout of an expected JSON value better than always using compact JSON? Repeat the original direction and scoring unchanged. The primary contrast is defined below for the assertion-enriched frame E. The topic frame R checks selection sensitivity.
2. How often do two real request encoders produce different bytes on literal request examples? Repeat the first descriptive comparison separately by frame.
3. What happens to the expected loss of previously recorded choices if we replace constructed inputs with literals from public Python code? This is a transport calculation under the old assumptions. It cannot measure how models would respond to new prompts. Separately describe observable options at real JSON call sites.

## Acquisition and frozen frames

Use GitHub REST search, default ranking for code and descending stars for repositories, 100 records per page. Keep public non-fork repositories only. Exclude the 14 original repositories (including the Starlette rename), the study repository, and duplicates across frames by repository ID and case-insensitive name. Keep the first assigned frame in order R, E, T. Do not use the earlier outcome labels to rank projects. Work serially and obey service limits. Log requests, ranks, truncated searches and failures. Save selection metadata, never snippets. The search engine changes over time. The saved manifests and exact source commits define the reproducible sample.

* **R, topic reference.** Take page one of repository search for each of django, flask, fastapi, starlette, aiohttp, django-rest-framework, web-framework, rest-api, in that order. Use topic, language Python, public, archived false, at least 50 stars and GitHub size 10 through 32,768 KiB. Take up to 15 new repositories per topic by smallest SHA-256 of the UTF-8 string formed by joining github-v2, topic and lowercase owner/name with vertical bars. This selection does not depend on a test match.
* **E, assertion enrichment.** Search Python .py files for the quoted phrases below using code search. Request up to five pages per phrase. Apply the first protocol's test-path rule to returned paths. Use the presence of plausible literal assertions to improve yield, without testing either encoder. Rank candidate repositories by the number of distinct returned test-file blobs with an output accessor near a JSON-like literal comparison (cap at three), then the number with either a comparison and an opening brace or square bracket or a JSON-like string (cap at three), then the number of distinct test blobs (cap at three), all descending. Break ties with the same hash rule using E in place of topic. Take up to 420. A screening flag is not eligibility. Re-evaluate full snapshots under the original criteria.
* **T, operation enrichment.** Search the ten quoted API phrases below, up to three pages each, without a test-path restriction. In list order take up to 16 new projects per phrase. Prefer a search excerpt with a plausible literal first input (for normalize, the form and string), then more distinct matching file blobs, capped at three, then the same hash using the phrase. Do not select by the value of an option, whether two policies agree, or observed scores.

E phrases in order, each a separate query:

    assert response.content
    assert response.text
    assert response.data
    assert response.body
    assert response.get_data
    assertEqual(response.content
    assertEqual(response.text
    assertEqual(response.data
    assertEqual(response.body
    assertEqual(response.get_data
    assert resp.content
    assert resp.text
    assert resp.data
    assert resp.body
    assert res.data
    assert res.text
    assert r.content
    assert r.text

T phrases in order:

    json.dumps
    html.escape
    base64.b64encode
    shlex.split
    parse_qsl
    StringIO
    sorted
    unicodedata.normalize
    itertools.accumulate
    statistics.quantiles

Use qualifiers language:Python extension:py, in:file, size:300..524288 and public visibility. Where the legacy search API cannot parse a qualifier or punctuation, use its supported equivalent and record the change. Stop pagination when exhausted. Missing excerpts get no excerpt flags. If a request returns incomplete results retain them and flag this. Retry transient failures, do not change the search to seek a favorable result. Freeze the selected list before retrieving or scoring project archives. Record executable screening rules before first search.

For each selected repository use one public default branch snapshot, recording the Git commit from its archive. Redownload by commit for replay. A snapshot may differ from the search index. No replacement for an unavailable, duplicate, oversize or uninformative repository. Limit compressed archives to 32 MiB and eligible source files to 512 KiB each. Apply the original 64 MiB limit for test source. Use tests first. For other source, include up to a separate 64 MiB per repository, omitting that stratum in full if exceeded. Exclude an identical repeat snapshot after its first appearance. Log parse failures, resource stops and any deviations. Never run repository code. On resource pressure pause and resume, never stop on the basis of scores.

## A. Primary JSON comparison

Use the original protocol's CPython 3.11 test file, assertion, literal, validation, length and grouping rules. Keep one of each distinct expected byte string per repository. Hold out every fixture in a normalized payload group together. Require at least two such groups in the project. Within the remainder of the same project choose legacy L only if its byte mismatch count is strictly lower. Otherwise choose compact C. Score on the omitted group. The policies are those of HTTPX 0.27.2 and 0.28.0 in their shared finite domain. The expected content including key order is supplied. No input or HTTPX dependency is inferred.

The prediction succeeds only if the equally project-weighted mean of the compact error rate minus the selected error rate is positive in E. Require at least two eligible E projects for a direction. Flag fewer than 20 eligible projects or fewer than 10 projects with a nonzero difference as sparse regardless of the sign. No migration incidence or population inference. Report each frame separately, including empty projects, the legacy comparator, the best of the two choices per fixture, paired gains, losses, both right, neither right and informative projects. Do not combine the first sample with the new one to decide the prediction.

Keep the original sensitivity checks (fixture weighting, tie to L, deleting each project, 10,000 whole-project draws with replacement in sorted order using Python Random(20261222).choices and ranks 250 and 9,750). Separately check projects with at least five groups, equal weight for owner namespaces, deleting all cross-project repeated test-file blobs and holding out whole test files. For the last check include projects with at least two contributing paths and test each distinct path/expectation pair only where at least one different payload remains in other files after removing the test payload group. Deduplicate training bytes. Also compare against the better constant chosen on all *other projects* by mean project error, ties to compact. Report empty analyses explicitly. These checks cannot replace the primary contrast.

## B. Literal request examples

Reuse the original literal call filter and rotating selection in full. Take up to 200 per frame for comparability. Also enumerate all eligible within-project distinct inputs and report the effects of changing spaces, ASCII escaping, both and neither on bytes, lengths and decoded equality. Report distinct normalized payloads, project concentration and equal-project results. Byte changes alone cannot establish that a test would break.

## C. Input sensitivity of existing decisions

Use static syntax only. Look for unambiguous imports or unshadowed built-in sorted, including simple aliases. Reject rebinding, star imports, unpacking and unsupported syntax. For the ten operations in T use only the common literal domain of the existing standard-library experiment. Limit the source expression to 4,096 UTF-8 bytes, impose conservative type, depth and size checks, exclude the calibration example and the four original constructed inputs for that operation, and omit calls with extra behavior-changing arguments outside the two options. Restrict sorted and accumulate to short homogeneous literal sequences (finite numeric inputs for accumulate), quantiles to small numeric sequences at the default four intervals, normalize to NFC or NFD on text, and the remaining operations to their supported string, byte or finite JSON types. Use the original two settings per operation. No arbitrary function or expression evaluation. Record exact implementation restrictions. Separate test paths and other source, which may include examples.

Deduplicate by operation and typed input within each project. Report counts and the proportion distinguishing the settings for each operation. The model inputs and probabilities are unchanged. For each of the 15 profiles recover the original numerical prior and supplied posterior choices by operation. On an input with distinct outputs, a correct decision has mismatch probability 0.1 and an incorrect decision 0.9. With identical outputs both choices score zero. An unusable reply scores one. Check this calculation against the old constructed input results. For each frame average equally over unique inputs within project and operation, then over contributing projects per operation, then equally over represented operations. Compare to the original four inputs on exactly those operations. Report alternative pooling over individual inputs, leave-one-operation-out ranges, and the original direct-control screen without reselection. This reweights known decisions. The direction for some models is constrained by earlier results. No new claim of reasoning performance follows.

As a separate diagnostic, look at explicit literal ensure_ascii choices in directly attributable json.dumps calls in different files, including nonliteral first arguments. Hold out one file at a time and use the other files' unweighted call majority to predict the boolean, ties to the documented default True. Compare to both constants and a leave-one-project-out majority, with projects equally weighted. Repeat including omitted options as True. Omit flexible keyword unpacking. These are written settings, not labels of programmer intent. This analysis and all C results are descriptive.

## Reporting

Keep negative and sparse outcomes. Publish no third-party test contents in the analysis tables. Provide paths, line numbers, source digests, eligibility counts, revisions, derived scores and replay code for audit. Separate search selection, extraction and scoring. The earlier manuscript and its decision criteria remain available. Report publication status of this protocol truthfully. A local plan or Git record is not an independently registered study.
