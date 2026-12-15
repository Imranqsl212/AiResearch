# Study schedules and subsequent diagnostics

The [instruction diagnostic](../wording/PROTOCOL.md) was designed after observing the Python edit results. Including its two rosters, the combined maximum is 39,678 assignments and 4,523,392 generated tokens. The [combined verification command](../wording/README.md) includes the accounting below and the conditional diagnostic. None of the original deadlines or allocations change.

## First 37 rosters

The initial program has 37 rosters. The largest possible total across the independent launch conditions is **39,038 assignments with 3,786,112 output tokens**. Individual model limits sum to 4,576 Coder, 17,266 Granite and 17,196 Qwen3 assignments. These figures reserve capacity. Only received records count as measured use.

| Series | Rosters | Assigned | Token ceiling | Earliest prerequisite for a conditional launch |
|---|---:|---:|---:|---|
| Core, through crossover | 25 | 30,736 | 3,044,864 | See the [25 plans](../usage/plans.md) |
| [Module scope](../module_scope/README.md) | 2 | 212 | 195,648 | Core sealed |
| [Private challenge](../reissue/PROTOCOL.md) | 2 | 130 | 4,160 | See [ordering](README.md) |
| [Bridge](../bridge/README.md) | 2 | 3,648 | 116,736 | All original 27 sealed |
| [Four release pairs](../migrations/PROTOCOL.md) | 2 | 768 | 311,296 | See [migration accounting](../migration_usage/README.md) |
| [Prior and cost interactions](../pivots/PROTOCOL.md) | 2 | 1,920 | 61,440 | Both release-pair ledgers sealed |
| [Producer identity](../identity/PROTOCOL.md) | 2 | 1,624 | 51,968 | Both interaction ledgers sealed |

The first pivot assignment must start before 06:50 UTC on 16 December 2026. Remaining starts must precede 08:35. The identity launch deadline is 07:25 and its last starts must precede 08:30. All cutoffs use the local study clock in UTC. Any response may finish later. No outcome can bring a study forward or replace an assignment.

## Verify the first 37 rosters

~~~sh
python3 -B -S -m paper.astra_next.identity.usage
~~~

The last ledger binds the previous ledger by hash and checks all earlier receipts recursively. Each layer has its own scope. The original [31-roster accounting](README.md) includes both the bridge and private challenge. Next come [33](../migration_usage/README.md), 35 and 37, in that order. Totals are cumulative. Do not add totals from adjacent ledgers. The independent score replays check study results separately.

After collection stops, produce every complete study's scores and checks first. Create the [initial ledgers](README.md#offline-commands), then run each command below once. A fresh ledger cannot replace an existing one.

~~~sh
python3 -B -S -m paper.astra_next.migration_usage --write
python3 -B -S -m paper.astra_next.pivots.usage --write
python3 -B -S -m paper.astra_next.identity.usage --write
~~~

The [two later gates](final.py) require complete profiles or an explained shortfall. Each partial study stores exact prefix copies for unsealed journals with receipts or an unanswered final dispatch. The pivot ledger reports achievable bounds on the number of perfect blocks. Identity uses cost bounds for missing decisions and an independent recount of all complete observations. A study with no starts is recorded as absent. In that case neither results nor partial estimates are supplied. The verification command above checks archive membership prerequisites, not a remote attestation of time or service identity.
