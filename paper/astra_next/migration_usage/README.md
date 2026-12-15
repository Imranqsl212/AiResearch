# Accounting for the conditional release-pair study

This ledger adds the two migration schedules to the verified [31-roster disposition](../disposition/README.md). The earlier ledger and its reports stay unchanged. The new ledger covers reservations, timing, recorded usage and missing evidence. The scoring pipeline handles outcomes separately.

| Scope | Rosters | Assigned calls | Maximum output tokens |
|---|---:|---:|---:|
| Earlier disposition | 31 | 34,726 | 3,361,408 |
| Migration profile g | 1 | 384 | 155,648 |
| Migration profile t | 1 | 384 | 155,648 |
| **All registered schedules** | **33** | **35,494** | **3,672,704** |

Each additional profile reserves 256 choices at 32 tokens and 128 edits at 1,152 tokens. Each of four projects contributes 96 assignments per profile. Combined assignment counts are 4,576 for q, 15,494 for g and 15,424 for t. These are ceilings on scheduled work. The observed counts use verified receipts only.

## Eligibility and ordering

The [collector schedule](../migrations/run.py) requires the original 27 seals and both reissue seals. The prior disposition verifies that the two module waves follow all 25 required waves, so the later module end also closes the original 27. The bridge must have both seals or no recorded start on either profile when its launch window expires at 04:25 UTC on 16 December 2026. An interrupted bridge blocks the migration study.

The earliest migration start is the latest applicable prerequisite time. Both migration plans must already be frozen. The first start must precede 05:45 UTC and every start must precede 07:45 UTC on the same date. A reply may finish later. The declaration time of the earlier ledger can follow migration collection. The check uses the preceding studies' final receipt times for ordering and verifies that the new ledger is declared after or at the earlier declaration time.

The registered profile order is **gt, tg, tg, gt**, with 96 consecutive requests per block. The verifier checks a single contiguous prefix of that order across both profiles. It checks the per-profile request hashes, attempt chains, token bounds, timestamps and seals. It rejects overlapping intervals and any record after an unresolved send.

* **Complete** requires both sealed archives and all 768 receipts.
* **Absent** requires zero recorded starts and either a closed launch window or a failed prerequisite.
* **Partial** requires an interrupted prefix and a closed collection window or an explicit terminal uncertainty. A final start without a terminal event remains unresolved until the cutoff. Each sealed profile keeps its archive. Each unsealed nonempty journal needs a byte-exact snapshot. Neither type of interruption permits replaying an ambiguous request.

Missing assignments are split into unresolved sends and assignments with no recorded start. Only completed receipts contribute input tokens, output tokens and client microseconds. No estimate of effectiveness follows from this accounting. Local timestamps and hashes cannot establish an external time of dispatch or rule out unrecorded work.

## Offline reproduction

Run from the repository root. The tests make temporary synthetic schedules and journals. The preflight regenerates both migration plans and checks their saved hashes without opening any receipt.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.migration_usage.test_migration_usage
python3 -B -S -m paper.astra_next.migration_usage --plans
~~~

The default command verifies a finished packet. It first replays the complete earlier disposition. It then reconstructs the new ledger, including the digest of the exact earlier ledger, and checks the saved bytes.

~~~sh
python3 -B -S -m paper.astra_next.migration_usage
~~~

The [two freeze hashes](rosters.sha256) are bound by an independent digest in the [auditor](audit.py). Create the ledger once after collection stops and the earlier `disposition/final.json` is complete. If both migration profiles sealed, prepare the three migration products first. The following command never launches a model, scores a response, changes a roster or overwrites a final ledger.

~~~sh
python3 -B -S -m paper.astra_next.migration_usage --write
~~~

## Replay and inventory

* `migration_usage.plans()` verifies the pair of plans. `PLAN_PATHS` identifies the two freeze files, two compressed plans and `migration_usage/rosters.sha256`.
* `migration_usage.verify()` returns the existing `modules`, `bridge`, `reissue` states plus `migrations`. It can replace the earlier disposition gate. Only a complete migration state qualifies for downstream scoring.
* `migration_usage.required()` returns all earlier evidence paths plus the five plan paths, `migration_usage/final.json` and the migration evidence indicated by each journal. Paths are relative to `paper/astra_next`. Only a complete delivery permits and requires `grades.json.gz`, `executions.json.gz` and `results.json` under `migrations/`. The ledger checks their presence. The scoring replay verifies their contents separately.

For each sealed roster under `migrations/rosters/migrate_g` or `migrations/rosters/migrate_t`, retain `events.jsonl.gz` and `seal.json`. For each interrupted open roster, retain `migration_usage/migrate_g.jsonl` or `migration_usage/migrate_t.jsonl`. The original `events.jsonl` stays outside the packet. Offline replay accepts a saved prefix on its own and checks byte equality if the original is still present. Prefix snapshots and sealed archives retain the corresponding receipt bodies. The accounting tables do not include prompts or response text.
