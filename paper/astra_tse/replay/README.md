# Does sharing a Python process affect the caller results?

A Python module can retain state between calls. The earlier [caller study](../../astra_next/runtime_pairs/plan.md) ran all six calls on each source tree in one interpreter. Here we repeat each call in its own interpreter, including unsuccessful calls. We keep the original results for the analysis. A repeated failure provides evidence about repeatability in this environment alone. It supplies no missing behavioral observation.

## Read the evidence without executing a package

From the root of the repository or the extracted companion, run the following with a Python 3.11 standard library.

```sh
python3.11 -B -S -m paper.astra_tse.replay.plan
python3.11 -B -S -m paper.astra_tse.replay.audit
python3.11 -B -S -m paper.astra_tse.checks.fresh
python3.11 -B -S -m unittest paper.astra_tse.checks.test_fresh
```

* The [protocol](protocol.md) gives the endpoint and stopping rule. The [design](design.json) pins the source files and the order of all requests. The original outcomes were known. The material was fixed locally before the first new dispatch.
* The [raw record](calls.jsonl.gz) has one JSON array per line. It pairs the start with the response. A start refers to the preceding response and the request digest, and a response refers to its start. The first predecessor is the digest of the design. Each digest uses SHA-256 of compact, sorted-key UTF-8 JSON with no trailing newline. The chain detects changes relative to the saved anchors. It provides no independent attestation of collection time.
* [One row per call](../results/fresh.csv) distinguishes reaching the target from repeating the same trace and from repeating the same normalized result. The trace contains all direct entries in order. A missing trace is an empty list. An exception is part of the result. See [counts, coverage and discrepancies](../results/fresh.json).
* The second reader reconstructs addresses by package, file and explicit argument from the earlier evidence. It also checks the comparison tables and model decisions against the new calls. Its checks for the published result assume a complete match. The general audit handles discrepancies and incomplete runs separately.

## Optional execution with the same local source

This section imports third-party code. The preceding commands do not. Use a macOS test environment with CPython 3.11.18, system sandbox support and permission to read the worker's resident memory. No network access, installed packages or model weights are required. Supply directories of [pinned source archives](../distribution/archives.csv). See the [cache instructions](../distribution/SOURCES.md). Each compressed source must have the filename `<sha256>.tar.gz`. The study used the historical source subtrees, even when the released distribution offered another implementation.

```sh
python3.11 -B -S -m paper.astra_tse.replay.collect "$cache" --check-trees
python3.11 -B -S -m paper.astra_tse.replay.worker
out="$(mktemp -d)"
python3.11 -B -S -m paper.astra_tse.replay.collect "$cache" --output "$out" --count 6 --execute
python3.11 -B -S -m paper.astra_tse.replay.audit --folder "$out"
```

The tree check reads and hashes the files without importing the packages. The worker preflight tests isolation in an empty directory. Repeat the last two commands with the **same** output directory to advance by at most six calls per batch. The first pending call follows the most recent completed response. Keep an unresolved start if execution failed. Do not delete it or reissue that call. The audit gives lower and upper bounds for an incomplete run. It compares normalized results, so different timing, resource measurements and timestamps will change the new receipt hashes without changing the findings.

The worker uses separate temporary storage for each call. It pauses between short periods of computation and checks a 128 MiB resident memory threshold at intervals. The per-call resource record includes CPU time for monitoring children. The peak is a high-water mark reported by the operating system for children of the batch parent. It need not be attributable to one particular call. During the reported replication an additional host monitor checked power, system pressure, memory and thermal state before each dispatch. A deferral before a dispatch created no observation.
