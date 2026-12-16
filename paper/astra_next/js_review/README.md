# Two-reader review of JavaScript adapters

**Human review is pending.** These blank materials cover the 14 [transfer tasks](../js_transfer/README.md) from seven packages. Each task pairs two authored client requirements. This review concerns the wording, option mappings and examples. It cannot establish prior approval, upstream repair performance or client preferences.

## Verify or build offline

Use Python 3.11 or later with the standard library. From the repository root run

~~~sh
python3 -I -B -S paper/astra_next/js_review/review.py --check
python3 -I -B -S paper/astra_next/js_review/test_review.py
work="$(mktemp -d)"
python3 -I -B -S paper/astra_next/js_review/review.py --build "$work/packets"
~~~

`--check` reconstructs the blanks in memory and verifies [the manifest digest](manifest.sha256). `--build` also writes and checks a new directory outside the repository. Its parent must exist. The manifest binds the public inputs, instructions, generator and generated files. Neither command accepts filled forms, executes JavaScript, accesses the network or opens study records. Handle returns and adjudication manually in separate private storage.

The [cases](../cases/js/cases.json) supply both requirements, both complete modules and eight original examples per task. The [provenance table](../cases/js/README.md) supplies API and license links for the [package pins](../cases/js/package.json). N09 uses the [additional inputs](../js_evidence/probes.json) and only the paired `reference` values from the [public expectations](../js_evidence/extensions.json). The alternative settings and replacement examples are excluded.

## Distribute in two stages

Choose two JavaScript practitioners who did not prepare or see the study materials. Keep the readers, coordinator and any adjudicator unaware of study outcomes. Restrict the manifest, key, full archive and comparison sheets to the coordinator. Anyone with the public sources can reconstruct the assignments. SHA-256 determines reader-specific codes and order. Each reader sees each source side on X once per package, with every task reversed across readers. Codes and sides persist across rounds.

1. Give each reader only `blind/r1/` or `blind/r2/`. They assess plausibility and clarity separately for each requirement and propose a distinguishing example. Save each unchanged CSV under its phase. Check completeness, predictions and rationales. Record SHA-256 digests in a private copy of `coordinator/receipts.csv`. Archive both files and this first receipt before releasing anything else.
2. Release only the matching `audit/r1/` or `audit/r2/`. Supply the same available offline copies of the cited documentation to both. Record versions and provenance. Copies are not bundled. A reader lacking adequate documentation must record uncertainty. Each independently checks 14 displayed examples, 98 other original examples and 14 additional probes, for 126 inputs and 252 expected values. Archive both forms per reader and their digests. Verify all six returns against the receipts before comparison.
3. Check fixed cells, row order, completeness, citations and explanations manually. Preserve originals and record clarifications separately. Missing returns leave review pending. Log prohibited exposure privately in `incidents.csv`, stop review and replace the affected reader for both rounds with fresh receipts. Collect no personal details. Hashes cannot establish independence or the sequence of events.

## Compare and adjudicate

Use private copies of the coordinator files. The key maps X and Y to the zero-based source positions. Each `comparison.csv` row identifies the item, form, field and, where applicable, probe for both readers. Enter their independent values unchanged. Mark exact `agree` and `blocking` separately as `yes` or `no`. A row blocks if **either** reader fails its `pass_rule`, including an uncertain judgment. The unstated-rule question has reversed polarity. Review free text alongside these entries.

Address every disagreement and every blocking row, including shared concerns. Use `consensus`, `third` or `unresolved` for `method`. A third practitioner assesses the point independently before seeing prior rationales. Cite evidence and reasoning for each `decision`. Use `retain` only for nonblocking differences. Blocking rows require `revise` or `exclude`. Unresolved questions require exclusion. Exclusion takes precedence over revision. Revisions need fresh review.

Record two decisions and reasons per task in `disposition.csv`. Original eligibility depends on all first-round, documentation, implementation and original test checks. Decide the additional probe separately using only N09 and `unstated` rows. Attach it only if both decisions permit retention. Report exact agreement and joint passes before adjudication by criterion with denominators, then issue counts and dispositions. Calls and requirements are nested within tasks. These review decisions do not alter any existing study roster or scoring rule.
