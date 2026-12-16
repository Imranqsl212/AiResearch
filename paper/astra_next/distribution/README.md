# Distribution and replay

**The named and byline-free packages are alternative research drafts for offline review.** Both include archived evidence receipts. The repository connects these materials with their authors. Removing names from a copy cannot prevent identification by content. This inventory records upstream terms and provenance. It grants no license for study materials or generated answers and makes no legal determination.

## Before journal submission, deposit or reuse

1. Have the rights holder specify terms for the study's code, prompts, authored fixtures, text and data. Keep the [notice index](NOTICES.md), [ten license files](../upstream/notices/) and [commit records](../upstream/provenance.json) with the excerpts in either edition. Keep required upstream credits visible when blinding. Check the venue's anonymity rules separately.
2. Inspect the actual staged files, including decompressed content, exports, attachments and document metadata. Check for identifying paths, personal information, secrets, third-party quotations and code in responses that needs separate clearance. Withhold unresolved items. Keep completed human forms, reviewer identities, raw service logs, caches, weights, dependencies, toolchains and third-party papers outside both packages. Link to publications.
3. Keep original frozen files byte-identical. Keep private service logs and local working data separate. The [record format](../record.py) binds plans, prompts, requests, responses and event order by hashes. A change inside a prompt or response breaks the chain. Put notices alongside the files. If something must be withheld, publish only a separately identified, reviewed derivative with its own manifest and a list of unavailable replay steps. Never present such a derivative as the original sealed record.

## What carries third-party material

| Material | Treatment |
|---|---|
| [U01–U10](../upstream/cases.json) | Ten Python functions drawn from twelve revisions, plus eight edits to existing defaults. Preserve all ten notices and the supplemental U05 credit in [NOTICES.md](NOTICES.md). Check test IDs, parameter values, mutations and any copied docstring examples alongside their sources. |
| [M01–M04](../migrations/spec.json) | Four supplementary release pairs from another eight revisions. Keep their [notices](../migrations/notices/), including credits in both review editions, and the [source index](../migration_scout/README.md). The second review packets, plans under migrations/rosters, tests and any delivery records can contain the same excerpts. |
| [Six default changes](../release_calls/SOURCES.md) | Ten source trees from five projects and three dependency wheels. The archives contain digests, independent inputs, observed results and commands for obtaining the upstream code. Source packages, wheels and Git metadata stay outside. Check the linked license notices before redistributing. |
| [Calendar comparison](../release_defaults/README.md) | Selection metadata, hashes, counts and directional syntax checks. Obtain the 234 source distributions directly from PyPI using the pinned names and SHA-256 values. The packages and source excerpts are omitted. |
| Prompts and receipts | Transfer, clarification, instruction variants including [partial journals](../wording/README.md), forecasts, priors and code-bearing authority prompts can contain excerpts in `runs/*/plan.jsonl.gz` or [lab exports](../lab/README.md). Answers in `events.jsonl.gz` can repeat code. Review compressed grading receipts too. Keep the same credits with these copies. A digest alone cannot establish authorship or permission. |
| [C07–C34](../cases/js/README.md) and [C35–C50](../cases/go_java/README.md) | The study supplies 28 JavaScript, four Go and twelve Java adapter pairs. They call external APIs. The case license labels describe those libraries. The [six earlier adapters](../cases/initial.json) likewise reference CPython, SQLite, NumPy and pandas. Their version labels lack binary pins. |
| Models | [Qwen2.5-Coder](https://ollama.com/library/qwen2.5-coder:1.5b/blobs/832dd9e00a68), [Granite 4 Micro](https://ollama.com/library/granite4:micro/blobs/cfc7749b96f6) and [Qwen3](https://ollama.com/library/qwen3:4b-instruct-2507-q4_K_M/blobs/d18a5cc71b84) list Apache 2.0 license layers. The public listings matched the first 12 hex digits of the recorded manifest IDs. Use the full digests in the [inventory](inventory.json) for local matching. Tags can move. Evaluate output rights separately. |

## Check locally

From the package root, use Python 3.11+ with the standard library. The first command checks the inventory against the static reference files. The second prints an expanded JSON inventory with case IDs, commit and release links, notice paths, dependency URLs and digests.

```sh
python3 -I -B -S paper/astra_next/distribution/check.py
python3 -I -B -S paper/astra_next/distribution/check.py --json
```

The [check](check.py) reads no model responses or running logs. It never calls a service, executes a candidate, installs a package or writes files. It does not certify the sanitization of receipts, authenticate a signer or verify completion of the study. The inventory uses paths relative to `paper/astra_next/`. Its expanded form joins the existing locks, source records and receipts without copying dependency code.

## Reacquire separately

Use fresh external directories. Stop on any mismatch. The optional flags below take paths to existing files or directories and may be combined.

| Source and pins | Optional offline check |
|---|---|
| [Upstream trees](../trees/README.md) and [evidence spans](../independent/sources.json) | `--archives DIR` checks 12 commit-named archives against [regular-file tree hashes](../trees/tree_index.json), module bytes, functions, licenses and 22 evidence spans. [Source-only retrieval](../upstream/README.md) also works with the study fixtures. Upstream downloads alone cannot reconstruct study edits, prompts or answers. |
| [Python environment](../trees/README.md) | Use hash-enforced wheel installation for the [16 shared pins](../trees/requirements-macos-arm64.txt) and the [older](../trees/pydantic-2.5.3.txt) and [newer](../trees/pydantic-2.6.4.txt) Pydantic Core builds. `--wheel-env DIR` verifies installed notice bytes in the documented layout. Verification of the wheel archives belongs to the installer. [text-unidecode 1.3](https://pypi.org/project/text-unidecode/1.3/) offers alternative terms. Leave it and its data in the external environment. |
| [npm lock](../cases/js/package-lock.json) | `--npm-cache DIR` checks SHA-512, package identity and notice filenames for seven direct and 24 transitive packages. Rebuild [V8 graphs](../js_grading/README.md) locally against [their digests](../js_grading/bundles.json). Keep Prettier's third-party notices in its distribution. |
| [Maven classpath](../cases/go_java/jars.lock.json) and [Go release](https://go.dev/dl/?mode=json&include=all) | `--jars DIR` checks seven exact JARs and their license and notice entries, including Jackson Core's bundled components. `--go-archive FILE` checks the pinned Go 1.27.5 macOS arm64 archive. For other platforms consult Go's published hashes. |

The inventory records observed tool versions and links to upstream terms. Host tools generally lack binary hashes. Package labels describe primary licenses and can omit bundled components. Reassess all embedded notices and platform terms before any change to the exclusion policy.
