# Rnj loader comparison for author review

**Unfiled draft. Collection is blocked.** No new registration ID, reserved machine, installation, model load, probe, study request or provider submission accompanies these files. The proposed six-hour window on **1 February 2027** lapses if any prerequisite is missing by 00:00 UTC. Nothing runs automatically. The closed [XQ6EU](https://osf.io/xq6eu/overview) record and its analyses stand separately.

Read [the proposed registration](REGISTRATION.txt) for the full design. The [field values](osf_answers.json) preserve the local OSF Preregistration transcription's 29 response keys, types and option strings. The six empty arrays remain empty. The title and substantive free-text responses belong to a separate study. The top-level ID is deliberately null. The plain-text headings are editorial aids. The JSON preserves an original trailing space in the causal-scope choice. Neither file is an API submission. The [manifest](manifest.json) separates historical evidence, proposed settings and missing approvals.

## Decisions and evidence still needed

1. **Before filing**, the authors must confirm the prior-access declaration, contributors, roles, permission to share materials and licensing. Check the live form against the local 29-field transcription. The historical selections describe a simulation of requests with unblinded operators and no causal inference. Reconcile any changed options before submission. This document cannot certify an author's knowledge or approval.
2. **Freeze a feasible host and implementation.** An independent operator must identify one permitted free machine, its device, driver, environment, clock accuracy, concrete stop thresholds, timeouts, quota unit and proof of the one-accelerator-hour reserve. Include proposed U and A launcher configurations, scheduler, collector, response and launcher schemas, analysis implementation and ordered payload with hashes. Verify the prompt and request hashes offline. Preserve a dated manifest of the final attachments and enter its SHA-256 in field 344-86. Hash the attachment independently of the form containing its digest. The historical worker, driver, launcher and prompts supply comparison targets only. There is no live host or future implementation here.
3. **Register separately.** Preserve the proposed draft unchanged and finalize a new version outside this archive. Require a distinct public, approved, timestamped registration and check all filed answers and attachments against the freeze. Archive the new ID, public URL, UTC evidence and version comparison separately. A draft, pending submission, update to XQ6EU or plain Git commit cannot satisfy the proposed gate.
4. **Before the window**, require documented platform permission, explicit author authorization for this precise resource and run, confirmed host identity and verified free balance. Even an approved registration alone leaves collection blocked. A missed window requires a fresh prospective decision. No transfer of observations into the original H1 is allowed.
5. **Only within an authorized window**, the planned sequence would start with unrelated U and A equipment probes in that order. On failure or uncertainty stop immediately, retain evidence and report feasibility only. After two successes the maximum would be four fresh processes in order U1, A1, A2, U2. Every study position has one possible attempt. Neither an uncertain launch nor an interrupted response can be retried.

## Changes to the unfiled draft · 27 December 2026

* Added the known six-project adjusted-loader repeat to field 344-14. The archive shows 0/404 file changes, including 308 inference pairs and 96 controls. These earlier comparisons cannot populate any new lane. The authors must consider that overlap when confirming field 344-4. If they cannot certify the selected statement for the new analyses, they must choose the appropriate more conservative declaration in the final form.
* Made the order of commitments explicit. In the separately finalized version, use `design_bytes` in [verify.py](verify.py) for the historical bindings and proposal, with a separate operator freeze and supporting attachments. The local `draft_design_sha256` covers only those two design fields. Keep the full gate ledger, form, transcription and draft checksums outside the attachment index. After freezing the attachments, serialize a map of unique public attachment names to lowercase SHA-256 hex digests with the `canonical` serializer in verify.py. Exclude the index itself. Attach the index, insert its digest into field 344-86 and preserve the form digest and subsequent receipts separately. This avoids a circular reference through `final_freeze_sha256`.

No change to the window, equipment gate, lane sequence, inputs, outcomes or estimands.

## Offline checks

From the repository or extracted package root with the historical S8 archive in its original relative location, use CPython 3.11 and its standard library.

```sh
python3.11 -ISB author_review/rnj/verify.py
python3.11 -ISB author_review/rnj/test_verify.py
python3.11 -ISB author_review/rnj/verify.py --text | cmp - author_review/rnj/REGISTRATION.txt
(cd author_review/rnj && env LC_ALL=C LANG=C LC_CTYPE=C shasum -a 256 -c SHA256SUMS)
```

A successful check establishes consistency of the draft and reports **BLOCKED**. The validator rejects any filled gate, new ID or changed authorization state in this draft. It has no launch or network functionality. Tests exercise integrity and malformed-input cases without collecting any responses. Final live-form compatibility, execution on a new host and a future scoring implementation remain unverified.

The source is `paper/caller_study/output/Intent/S8_File.zip`. The validator verifies its digest, checks the five registered commitments, matches 30 pinned project versions, compares archived executions in both orders and reconstructs the factorial identifiers. It compares the stored prompt digests and request sequence to the archived ledger and checks request digests against the chained launch records in c22m2. It never imports an archived program, regenerates a model response or places an old response in a proposed slot. This draft check does not independently reproduce prompt text or authenticate any future operator.

For the historical schedule digest, serialize ordered arrays of one-based position, UID, prompt SHA-256 and request SHA-256. For the proposal digest, iterate lanes first, then the original within-lane order. Each item contains lane plus a full stop plus UID, within-lane position, prompt SHA-256 and request SHA-256. The execution digest binds a map from the 60 archival paths to their SHA-256 strings. These three digests use compact sorted-key UTF-8 JSON with no trailing newline.

## Interpretation check

Suppose a single inference position gave file 0 in U1, invalid in A1, file 1 in A2 and no terminal in U2. The first cross-configuration pair disagrees, while the second contributes [0,1]. This position contributes [0.5,1] before arm and project weighting. There is no valid cross-configuration file pair for comparing program outputs at this position. If both responses were invalid, category disagreement would be zero with no successful selection. Equal category counts cannot establish model equivalence.

These design choices implement the local `paper/xq6eu_tse/FOLLOWUP_DRAFT.md` proposal. The technical history is recorded in `paper/caller_study/revision/intent/LOADER.md`. The authors can review the current article without undertaking this future experiment.
