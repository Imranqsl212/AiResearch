# Which conditional studies ran?

This page covers the original 31 rosters. See [all scheduled collections](series.md) for the three later additions and the final verification command.

Use this check once the 25 required waves have all sealed. It never sends a request, executes a candidate or changes a roster. It verifies the archived records and saved accounting. The full replay checks the scoring of each completed study separately.

| Scope | Rosters | Planned calls | Maximum output tokens |
|---|---:|---:|---:|
| Required through the source crossover | 25 | 30,736 | 3,044,864 |
| [Whole modules](../module_scope/README.md) | 2 | 212 | 195,648 |
| Original total including the module option | 27 | 30,948 | 3,240,512 |
| [Reissued choices](../reissue/PROTOCOL.md) | 2 | 130 | 4,160 |
| [Original question bridge](../bridge/README.md) | 2 | 3,648 | 116,736 |
| Maximum across all plans | 31 | 34,726 | 3,361,408 |

A roster reserves work. Counts of requests with receipts come from the journals. The combined maximum includes 4,576 Coder, 15,110 Granite and 15,040 Qwen3 assignments. The deployment profiles use different tokenizers.

## Decision rules

All deadlines below are UTC on 16 December 2026. Each first start must precede launch cutoff. Each subsequent start must precede collection cutoff. A reply may finish later.

| Study | Last prerequisite | Launch cutoff | Collection cutoff |
|---|---|---|---|
| Reissued choices | Both transfer waves closed | 04:20 | 04:30 |
| Whole modules | All 25 required waves closed | 05:15 | 07:00 |
| Bridge | All 27 original waves closed | 04:25 | 06:35 |

* **complete** requires both seals, all recorded attempts in the planned order, correct assignments and hashes, no overlapping request intervals, valid timing and the complete study products. Run the full study scorers and independent checks.
* **absent** requires zero recorded starts and a closed launch window or an unmet prerequisite that has already failed. Keep the plans. No efficacy estimate is available.
* **partial** requires a contiguous prefix across both profiles and the collection cutoff or an explicit terminal uncertainty. A bare final start can be recorded as unresolved only once the cutoff has passed and collection has stopped. No decision or output tokens are imputed. Keep any individually sealed profile and a byte-exact copy of each nonempty open journal. Report coverage only for the module and reissue studies. For an interrupted bridge, the ledger also retains the registered endpoint bounds for each instrument over all 76 quartets. Do not run a complete-case analysis.

A broken line, different start metadata, extra terminal event, missing internal assignment, detached compressed archive, complete journal lacking its seal, or a mixed live and sealed record fails verification. An ambiguous last send can never be retried here. Counts distinguish missing receipts from assignments with no recorded start. The release clock records a local declaration. Hashes and timestamps cannot prove dispatch, the nonexistence of hidden records or the time a seal was created.

## Offline commands

From the repository root, the first command tests synthetic complete and damaged records. The second verifies a finished release byte for byte. The third checks all scores, including completed optional studies.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.disposition.test_disposition
python3 -B -S -m paper.astra_next.disposition
python3 -B -S -m paper.astra_next.replay
~~~

For an initial release, finish the scoring and independent recounts of each complete study first. Generate the [usage audit](../usage/README.md) with the appropriate command. Run the third command once, with collection stopped and the original journals in place.

~~~sh
python3 -B -S -m paper.astra_next.usage --write             # 27 original seals
python3 -B -S -m paper.astra_next.usage --partial --write   # 25 or 26 original seals
python3 -B -S -m paper.astra_next.disposition --write
~~~

The two usage commands are alternatives. Partial usage covers only sealed profiles. The disposition independently adds every verified receipt from interrupted journals and both additional designs. The output file **final.json** stores subgroup counts, release time, per-wave hashes, coverage and eligibility. Its **core**, **original** and **combined** totals are nested. Input tokens, output tokens and client microseconds are summed over received replies only. The **missing** count equals **unresolved** plus **no_record**. Conditional journal snapshots, if any, live beside it as **wave-name.jsonl**. The original journals remain untouched.

The package uses the returned set from **required()** for the final packet. The verifier reads each local snapshot again, compares against any original still present and recomputes the saved ledger. The **verify()** function returns the three study states. Interrupted bridge ranges live in this ledger so a separate incomplete bridge report is unnecessary. Complete products for an interrupted or unstarted study, or competing reports, block packaging.
