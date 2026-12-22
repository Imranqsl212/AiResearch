# Can other tests predict a project's expected JSON formatting?

Prospective extension to the Python defaults study, 22 December 2026. This document is to be made public before downloading the test corpora or measuring their outcomes. Earlier model and package results were known, including their sensitivity to input choice. We consulted the HTTPX release notes and encoder definitions to specify the intervention. This plan covers only the following new measurements. No new model inference, user data collection, or human subject study is planned.

## Question and fixed candidates

HTTPX changed its default JSON request representation in [0.28.0](https://github.com/encode/httpx/releases/tag/0.28.0). Evaluate two actual encoder policies on JSON objects and arrays. In CPython 3.11 encode the result of json.dumps as UTF-8 with (L) default options as in [0.27.2](https://github.com/encode/httpx/blob/0.27.2/httpx/_content.py) or (C) ensure_ascii=False, separators=(",", ":"), allow_nan=False as in [0.28.0](https://github.com/encode/httpx/blob/0.28.0/httpx/_content.py). Verify the encoder expressions against both releases. Consider only finite, serializable JSON in the common domain. The two styles are candidate policies even in projects that do not depend on HTTPX.

**Primary prediction.** In exact-output regression fixtures, choosing the style from the other payloads in the same project reduces mean exact byte mismatch relative to always choosing C. Test direction on all eligible projects, equally weighted. A zero or negative reduction fails the prediction. This is an external decision-rule test, not a new test of language models.

## Fixed convenience frame

Use the following release tags from the public repositories. Resolve each to a commit and record it, archive retrieval status and hashes. No case selection based on scores. No substitution for unavailable tags. Retry transient transfers or use another GitHub delivery method for the same source. Do not import or run repository code. Treat each test file as static source.

| Repository | Tag |
| --- | --- |
| encode/httpx | 0.28.0 |
| encode/starlette | 0.41.3 |
| fastapi/fastapi | 0.115.6 |
| litestar-org/litestar | v2.13.0 |
| django/django | 5.1.4 |
| encode/django-rest-framework | 3.15.2 |
| pallets/flask | 3.1.0 |
| sanic-org/sanic | v24.6.0 |
| aio-libs/aiohttp | v3.11.10 |
| tornadoweb/tornado | v6.4.2 |
| colin-b/pytest_httpx | v0.35.0 |
| lundberg/respx | 0.22.0 |
| vitalik/django-ninja | v1.3.0 |
| psf/requests | v2.32.3 |

Consider regular .py files up to 512 KiB with a path component test or tests, or a basename test_*.py or *_test.py. Skip parse failures with counts. Process archives sequentially. Reject compressed archives over 32 MiB, or projects whose eligible source files exceed 64 MiB in total. Supply file paths, lines and hashes for re-extraction. Use no credentials or private project inputs in this corpus.

## Panel A, literal expected JSON

Use simple equality comparisons inside a Python assert (one ==, no chain) or the first two positional arguments of assertEqual or assertEquals calls. Either side must be a direct attribute named content, body, data, text, or get_data() with no arguments. The other must be a literal Python str or bytes constant containing a UTF-8 JSON object or array. Accept adjacent literal concatenation. Reject duplicate object keys, nonfinite numbers, surrogates and payloads over 4,096 UTF-8 bytes. Exclude variables, f-strings, computed expectations and most framework-specific helpers. Keep whitespace and key order. Deduplicate identical expected bytes within a repository, preserving occurrence counts.

For each fixture decode its expected bytes once, then render the decoded value with both policies. Compare each output byte for byte with the original expectation. This measures the ability to reproduce a recorded representation given its decoded content. It does not assume a historical HTTPX migration, recover the original program input, or test whether a deployed application fails.

Group equivalent payloads by Python's compact, sorted-key, ASCII json.dumps representation of the decoded value (keep array order). For each group hold out **all** its fixtures. Among remaining unique fixtures of that repository choose L when it makes strictly fewer byte errors than C and choose C on ties. Score the chosen policy on the omitted group. Use every project with at least two distinct groups. Compute the reduction in mismatch (C minus chosen) within each project over unique fixtures and average over projects. Report gains and losses, both right, neither right, the L baseline and the best of L/C per fixture. Show coverage for smaller projects separately. With fewer than two eligible projects label the primary comparison inconclusive.

Report an item-weighted result, the result on reversing the training tie-break, and deletion of each project. For two or more projects resample whole project means 10,000 times with replacement using Python Random(20261222), sorted repository order, and report ranks 250 and 9,750 of the sorted means. These are composition diagnostics. No null-hypothesis test or population claim is planned.

## Panel B, literal request examples

Separately enumerate calls to attributes get, put, patch, post, delete, head, options or request with a json keyword that ast.literal_eval resolves to a list or dictionary of JSON-compatible literals with string keys. Reject duplicate object keys, unpacking, tuples, bytes, sets, nonfinite numbers and unencodable values. Require at most 4,096 bytes in compact UTF-8. Deduplicate by compact bytes within each project, preserving key order. Order unique examples by SHA-256 of compact bytes within each project and take one per project per round in lexicographic project order, stopping at 200 or exhaustion. This budget spreads manual audit across projects. Count distinct sorted-key payloads across projects as a further overlap check. A syntax match does not establish the callee or the real caller's intent.

Report the fraction differing in bytes, fraction differing after JSON decoding, lengths and exact differences when changing only whitespace or only ASCII escaping relative to L. Evaluate each project separately and the full selected set. Do not use B to train A. B has no observed target representation. It cannot rescue the primary prediction.

## Accountability

Freeze and publish this plan before reading new fixtures. Preserve the public commit, collection times, exclusions, deviations, per-case scores and a reproducible extraction script. Report all outcomes, including negative results. Keep the analyses of earlier model outputs, additional literature review and independent developer check separate from this plan.
