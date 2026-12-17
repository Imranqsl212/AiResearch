# Materials and redistribution review

17 December 2026, Bishkek · [Author decisions](../author/CONFIRMATIONS.md) · [Source archive catalogue](../distribution/archives.csv)

**Local inventory.** No license for this edition has been selected by the authors. The presence of a file in a working copy does not establish permission to deposit it. Check the named deliverables and any derivative separately before sharing. The list below identifies evidence for a rights review. It is not a clearance decision.

## What is inside each package

| Item | Contents and origin | Review before sharing |
| --- | --- | --- |
| [Study](../output/study.zip) and [internal review copy](../output/study-review.zip) | Manuscript, supplement, plots, code, plans, rendered signatures, default values, model replies, selected public registry records, release identifiers, evidence ledgers and paths to tests. The [file lists](../distribution/contents.txt), [historical additions](../distribution/earlier.txt) and [bounded source history](../reference/checkpoints.json) define the contents. | Confirm ownership of text, programs, prompts and study data. Review any copied or generated fragments in requests and replies and any third-party paths. Inspect the decompressed records too. |
| [Letter reader](../output/headline.zip) | Two prompt rosters, recorded answers and a separate Python reader. Also embedded in each research archive. | Review the same rights as for the corresponding files in the parent archive. Extraction alone does not remove identifying information. |
| [Source files](sources.zip) and [byline-free sources](sources-review.zip) | A generated IEEEtran source, inline bibliography, three PDF illustrations, a [font notice](../artwork/VERA-NOTICE.txt) and SHA256SUMS. | Keep the figure notice. Review embedded fonts and the official [IEEE template](https://template-selector.ieee.org/) before production. No class, font package, format cache or TeX distribution is shipped as a build dependency. |
| [Earlier cues](../analysis/cues.md) | The checked derivative has 2,000 decision records from earlier Python and JavaScript studies. | It omits third-party function text. Returning to the complete older study requires its [separate notice inventory](../../astra_next/distribution/README.md). |
| [Blank reader forms](../human/README.md) | Each separate packet shows 60 normalized declarations, requests for two values, instructions and an empty CSV. Neither the packets nor the coordinator key enter the study archives. | Review permission to show the declarations, consent and the handling of any private returns before contacting readers. No recruitment has taken place. The item codes can be reconstructed from the public data. Keep personal details outside the project. |
| [Future instrument](../future/README.md) | Code, calibration data, outcome projections, grader, scenario calculations and synthetic test records. It resides outside the research archives. | Keep target files away from the model. Confirm terms for the chosen runner, profiles, templates and logging before obtaining new replies. No actual responses to that instrument exist. |

The research archives exclude installed dependencies, upstream source archives, wheels, weights, private execution logs, reader forms, Git history, author correspondence, DOI drafts and internal AI reviews. An excluded component may still be needed for a different question. For example, checking a library's historical behavior requires its code.

## Exact library versions

Join [upstream.csv](upstream.csv) to [archives.csv](../distribution/archives.csv) by archive SHA-256. The source URLs and module digests are in the latter file. [notices.json](notices.json) lists the top-level PKG-INFO digest, selected licensing fields and candidate notice names, sizes and hashes, with no license text or source tree. The [reader](upstream.py) checks the 120 compressed digests and examines bounded regular members in memory. The test screen and the license inventory have different file filters.

* All 120 distributions have top-level metadata. There are 25 license expressions, 87 free-text License fields and 91 releases with license classifiers. The fields overlap. Long or complex descriptions refer back to PKG-INFO.
* A name-based search found 257 files across 116 archives. It includes author lists and copyright notices. It does not establish which document applies to a given module. Search the package itself for nonstandard filenames, vendored components and notices in code.
* The file pattern missed bottle 0.12.18, quart 0.20.0, rich 0.2.3 and rq 1.1.0. ArviZ 0.6.1 reports UNKNOWN without a license classifier, and Typer 0.0.7 lacks all three declaration types. Review their actual materials and the notices for every other version used. Absence of a hit is inconclusive.
* For the [optional archive check](../distribution/SOURCES.md), obtain originals from the pinned links. Check each digest before inspection. Keep external files in a separate cache. Run `python3.11 -B -S -m paper.astra_tse.release.upstream --cache "$cache"` to compare the inventory without executing a library.

## Model records

The [manifest comparison](../reference/MODELS.md) identifies four released artifacts by full SHA-256. The linked license layers for [Qwen3](https://ollama.com/library/qwen3:4b-instruct-2507-q4_K_M/blobs/d18a5cc71b84), [Ministral](https://ollama.com/library/ministral-3:3b/blobs/43070e2d4e53), [Qwen2.5-Coder](https://ollama.com/library/qwen2.5-coder:7b/blobs/832dd9e00a68) and [Granite](https://ollama.com/library/granite4:micro/blobs/cfc7749b96f6) each display Apache License 2.0. We checked the layer prefixes against those links on 17 December. The latter two profiles have an incomplete or unstarted main release series. Check the terms and origin of any **outputs** separately. No model or runner is needed for offline analysis.

## Toolchain

The release uses a Python standard-library reader. For the optional renderers the local package metadata identified ReportLab as BSD, Pillow as MIT-CMU, pypdf as BSD-3-Clause, charset-normalizer as MIT and pypdfium2 as BSD-3-Clause plus Apache-2.0 and additional dependency terms. Those labels are pointers for review. See the [render pins](../requirements-render.txt), [Python licensing information](https://docs.python.org/3/license.html), [Tectonic](https://github.com/tectonic-typesetting/tectonic), [pypdfium2 redistribution notes](https://github.com/pypdfium2-team/pypdfium2#licensing) and [Node.js terms](https://github.com/nodejs/node/blob/main/LICENSE). The interactive file has no external script or font dependency. A Node runtime is needed only for the automated JavaScript checks.

If a record must be withheld, retain the frozen original privately. Prepare an explicitly different derivative with new hashes, a record of omissions and a list of checks it no longer supports. Removing the byline leaves the study recognizable from public materials.
