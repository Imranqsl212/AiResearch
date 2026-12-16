# Two-reader review of four Python release changes

**Human review is pending.** These are blank forms for an independent review of four pairs of real releases. No participant has been recruited or rated anything through this packet. A later review cannot establish prior human approval of an earlier experiment.

## Verify the materials offline

Use Python 3.10 or later and the standard library. From the repository root run

~~~sh
python3 -I -B -S paper/astra_next/migration_review/review.py --check
python3 -I -B -S paper/astra_next/migration_review/test_review.py
~~~

From this directory, `python3 -I -B -S review.py --build DIR` writes the same blank packet tree to a new directory. The [manifest](packets/manifest.json) binds the inputs, instructions, generator and every other packet file. The generator reuses the [earlier protocol's](../human/review.py) CSV, receipt and adjudication functions. It reads the original call table as a literal and never runs upstream programs or opens model records.

The [release specifications](../migrations/spec.json) give both revisions, contract wordings, source hashes and license hashes. See the [function snapshots](../migrations/snapshots.json), [original calls](../migrations/fixtures.py) and [additional calls](../compat_checks/holdout.json). The four local notices cover [Django](../migrations/notices/M01.txt), [packaging](../migrations/notices/M02.txt), [Rich](../migrations/notices/M03.txt) and [tabulate](../migrations/notices/M04.txt). The upstream Rich notice has one extra terminal newline, restored for its hash check. Round 2 links directly to the pinned sources and licenses. The offline verifier checks local hashes and packet alignment. Readers must assess the actual release behavior themselves.

## Distribute one folder at a time

Appoint two independent Python practitioners who have seen neither study materials nor results. Keep the coordinator and any adjudicator unaware of results. Preserve the [key](packets/key.csv) and manifest privately. Codes and task orders are SHA-256 rankings or prefixes with distinct inputs for each reader. Each reader sees two earlier releases on X and two on Y. Every task swaps sides between readers. Codes, order and side assignments remain fixed across rounds. The key maps X and Y to zero-based release indices and source keys S1 and S2.

1. Give each reader only [blind/r1](packets/blind/r1/README.md) or [blind/r2](packets/blind/r2/README.md). They rate each requirement and propose a distinguishing call before seeing examples or sources. Keep both returned CSVs unchanged under `blind/r1.csv` and `blind/r2.csv` in a fresh private directory outside the repository. Seal round 1.
2. Only after sealing, release the matching [audit/r1](packets/audit/r1/README.md) or [audit/r2](packets/audit/r2/README.md). Provide pinned source copies with notices if needed. Each reader checks four displayed calls, 48 other original calls and 96 additional calls. That is 148 calls and 296 expected values. Store their copies under `audit/` as `r1.csv`, `r1-calls.csv`, `r2.csv` and `r2-calls.csv`. Seal round 2.
3. Compare only after both rounds are closed. Consult the original rationales and enter evidence and resolutions in the private `decisions.csv` created by the comparison. Then summarize.

Use these commands from this directory at the corresponding steps. Set `private` to the private return directory.

~~~sh
python3 -I -B -S review.py --seal-blind "$private"
python3 -I -B -S review.py --seal-audit "$private"
python3 -I -B -S review.py --compare "$private"
python3 -I -B -S review.py --summarize "$private"
~~~

Archive each receipt and the returned bytes separately. The checks enforce fixed cells, complete judgments and sequential receipts. They cannot establish actual timing, independence or adequate reasoning. Check these manually. The public files permit reconstruction of the key. Never distribute the full archive to readers. Recognition from ordinary work is descriptive. If prohibited exposure occurs, stop, record the phase and item in a private copy of [incidents.csv](packets/incidents.csv), preserve the files and replace the affected reader for both rounds. Use fresh receipts. Collect no personal identifiers. Leave missing responses pending.

## Decide at the task level

Both readers must rate **each side** at least 3 of 4, propose a valid distinguishing call, support both release mappings, accept the witness, domain and coverage, report no further material issue and verify every expected result. Any negative or uncertain inclusion judgment blocks the task. Check free text and predictions before sealing.

Comparison restores the release order. A difference or a shared failure generates a decision row. Record `consensus`, `third` or `unresolved` as the method. A third reader should assess the disputed point independently before seeing earlier rationales. Use `retain`, `revise` or `exclude` with evidence. Only a nonblocking difference can be retained. Unresolved issues require exclusion. Exclusion takes precedence over revision, and revised items need fresh review.

The private summary counts exact agreement and joint passes before adjudication, recognition, resolutions and task dispositions. Paired calls are grouped by visibility, option setting and whether the two releases agree. A joint pass on a call needs four affirmative judgments. Report counts with denominators. The four tasks are the units of review. Calls and output labels are nested checks.
