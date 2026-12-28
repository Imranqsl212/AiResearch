# What was recorded before registration?

The [time ledger](results/timeline.csv) joins clocks from different sources. The primary registration is [XQ6EU](https://osf.io/xq6eu/overview), [DOI 10.17605/OSF.IO/XQ6EU](https://doi.org/10.17605/OSF.IO/XQ6EU). Times are UTC on 22 December 2026 unless noted. A timestamp indicates when a record says an event occurred. It cannot establish when a person opened the file. Differences between machines can include clock skew.

## Registered boundary

OSF field 344-4 declares prior observation of data. Field 344-14 discloses knowledge of earlier studies, public API material and release metadata, and reports no prior access to the new task responses or contrasts. The [corresponding local note](../caller_study/revision/intent/PROTOCOL.md) says the design was tested on dummy observations. Field 344-32 disclaims blinding. We therefore treat the design as informed by earlier outcomes. The evidence supports a prospective cutoff for the *new inference schedule*. We cannot date all reading of public code, earlier data or local drafts.

The form contains 29 answer slots. Twenty have nonempty string values, three have nonempty lists and six have empty lists. The old [submission note](../caller_study/revision/intent/publication.json) labels 21 items as verified text fields without enumerating the items. That label cannot be equated to a count of populated API answers. We compared all 29 key-value pairs plus title, description, tags and identifier with the public API. No answer differed. [Summary and field digest](results/chronology.json).

The latest of the five local modification times is 13:48:11. Two equipment markers at 14:02 carry empty study payloads and lack acceptance receipts. The registration timestamp is 14:24:45.901938. The administrative state was still recorded as pending at 14:25:14. A client attempt at 14:25:30 thus falls between submission and the first retained report of public approval by 14:30. No exact approval instant is inferred. Field 344-55 specifies timestamped submission before new inference. The earliest retained main launch is at 15:20:12.343.

## Which earlier data could already have existed?

* The [S5 protocol commit](https://github.com/Imranqsl212/AiResearch/commit/6226ccc06ffdd97dc2cae9f2222056385eee4631) records 06:19:04. Its SHA-256 agrees with the S5 and S9 copies. Local capture markers give 06:19:34 through 06:20:39 for the 14-release study. These clocks support the reported order. Git commit time alone cannot establish when a branch became publicly visible.
* The separate S9 study records a local plan at 07:01:35, its first search response at 07:02:21, an extraction lock at 07:44:21 and first attempt at 07:44:22. The [S9 protocol commit](https://github.com/Imranqsl212/AiResearch/commit/b8ad3d1191c6d64736d56aad60cfa73fb192c6ce) is timestamped 12:33:52. All 373 interim positions had already finished. This study does not have an external pre-collection registration.
* At OSF submission the separate S9 collection had progressed beyond that interim prefix. Comparing [recorded start and finish times](results/parallel_work.csv) to XQ6EU boundaries gives the following counts. A finished position includes recorded failures and exclusions. A successful scan need not yield any usable expectation.

| Recorded boundary | Finished positions | Successful scans | Other terminal records | Open | Future |
|---|---:|---:|---:|---:|---:|
| S9 Git commit | 373 | 302 | 71 | 0 | 327 |
| XQ6EU submission | 411 | 328 | 83 | 1 | 288 |
| First main launch | 426 | 336 | 90 | 1 | 273 |
| Last main terminal | 564 | 422 | 142 | 1 | 135 |
| First supplementary launch | 700 | 523 | 177 | 0 | 0 |

The 700-position study ended at 17:20:31, after the last main terminal. Treating the entire 700-position **result** as prior knowledge at registration would be inaccurate. The 700-position roster was already fixed, and an interim sample was available. The [target check](results/context.json) finds no overlap in the normalized target names, two recurring support dependencies, and no earlier repository owner shared with a target under the stated screening rule. Neither the roster screen nor the clock comparison certifies independence of ideas, developers or training text.

## Analysis access during collection

Times in notes are given to the minute. In the ledger a zero second on a note means the beginning of its reported minute. These are self-reports in local documents, outside the five commitments. They do not establish preregistration of any new analysis.

- The loading note reports an equipment failure and no new results as of 15:15. Its local modification time, 15:16:02, follows startup of the first main worker at 15:15:32 and precedes the first request. The change affects the later Rnj job. Runtime equivalence is unknown.
- The 15:41 consequences note reports prior access to client behavior, including P03 and P20, and no local scoring of the new replies yet. At 16:22 the repeat note reports knowledge of Gemma and OLMo outcomes while Rnj was queued. Rnj's first retained study launch is at 16:35:04.993.
- The format note reports access to primary results by 17:37. Its addition at 18:03 follows inspection of some supplementary data. The Kombu, code-removal comparison, HTTPX and TOML notes are exploratory. The TOML extension was motivated by the observed line-ending behavior.
- The last main terminal was 16:43:08.897 and the last supplementary terminal 20:48:02.107. The latter leaves 2,517.893 seconds before the time ceiling. The resource rule also applied. Full provider quota history is unavailable.

## File identities

On 26 December the nine [GitHub file projections](evidence/revisions.json) matched the exact local Git blobs. They cover both historical protocols at their individual commits and the five XQ6EU commitments, registration answers and submission note at [the pre-audit revision](https://github.com/Imranqsl212/AiResearch/tree/48eb3ccb3b54fa21c7ca86402fc55c5bf54f8b90). The seven XQ6EU files were first added on this history in [e70481f0](https://github.com/Imranqsl212/AiResearch/commit/e70481f00d9a53ee1332f8fc4e466245ce69edd3) on 23 December at 03:30:25. None of those later Git timestamps proves the original freeze date. The OSF fields supply the byte commitments.

Run `python3.11 -ISB paper/xq6eu_tse/chronology.py` to compare the registered and archived evidence. Add `--git` in a complete local history to check all Git objects and any retained original S5 markers. Network verification on the audit date used file contents at explicit commit IDs. A second network observation is not necessary for the offline replay.
