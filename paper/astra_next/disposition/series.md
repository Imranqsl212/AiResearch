# Study schedules and subsequent diagnostics

The **51 rosters** list 50,060 assignments and at most 5,086,528 generated tokens. These sum to 4,576 Coder, 22,777 Granite and 22,707 Qwen3 assignments. The last experiment requires both bridge rosters to have expired without dispatch. That removes 3,648 requests, leaving at most **46,412 calls and 4,969,792 generated tokens** here even before accounting for other omissions. No limit was increased on an existing roster. A reservation says nothing about which calls have finished.

## Follow-ups to the Python edits, histories and clarification choices

| Series | Rosters | New calls | New output cap | Total calls through this series | Start before | Stop before |
|---|---:|---:|---:|---:|---|---|
| [Wording](../wording/PROTOCOL.md) | 2 | 640 | 737,280 | 39,678 | 09:30 | 14:15 |
| [Complete histories](../full_rows/PROTOCOL.md) | 2 | 4,094 | 131,008 | 43,772 | 14:50 | 17:05 |
| [Literal patches](../compact/PROTOCOL.md) | 4 | 656 | 251,904 | 44,428 | 17:15 | 18:55 |
| [Action order](../menu_order/PROTOCOL.md) | 2 | 1,280 | 40,960 | 45,708 | 17:40 | 19:10 |
| [Equivalent counts](../dual_tally/PROTOCOL.md) | 2 | 1,280 | 40,960 | 46,988 | 18:15 | 19:45 |
| [Three records](../three_cards/PROTOCOL.md) | 2 | 3,072 | 98,304 | 50,060 | 17:50 | 19:40 |

All times are UTC on 16 December 2026. Start applies to the first assignment and stop applies to every new dispatch. A reply may finish later. The cumulative column counts planned assignments, including any closed without dispatch. A late finish for Equivalent counts rules out Three records. The literal-patch series starts with 16 toy transports. Both toy archives must close before the remaining 640 edits. Transport completion alone decides readiness. No model answer receives a retry for accuracy.

These additional designs were motivated by observations on the earlier studies. The tests use fresh replies to fixed prompts but reuse familiar tasks. They are local exploratory tests. None is a public registration, a test on independent projects or a substitute for the [confirmation plan](../registration/README.md).

Each series may start only after its predecessor ledger closes with zero unresolved requests. That includes a documented absence or shortfall without an ambiguous send. The [wording ledger](../wording/usage.py) extends the 37-roster account. Next come the [complete history ledger](../full_rows/usage.py) followed by the [compact edit ledger](../compact/usage.py), [action order ledger](../menu_order/usage.py), [equivalent counts ledger](../dual_tally/usage.py) and [three-record ledger](../three_cards/usage.py). Each one checks its predecessor and all new delivery records, including the interleaved order across the two profiles. The last ledger contains the cumulative totals. Do not sum successive ledgers.

## External close before the original deadlines

After collection had reached the fifth project, we received an external request to end experimentation and complete the paper. We [recorded the decision](../retirement/decision.json) at 07:19:40 UTC, after Qwen3 began project five and before Granite began that project. We had inspected progress counts only. We retained the active pair of project blocks and denied collection of the next block before its first dispatch. We did not change a delivery record, a frozen plan or a deadline. The earlier close is an explicit deviation from the schedule above.

**31,398 replies, 18,662 assignments without dispatch, zero unresolved requests.** The [37-roster account](../identity/final.json) closed with 31,078 replies and 7,960 unissued assignments. Both [instruction lists](../wording/final.json) stopped at 160/320. We withdrew the remaining 320 instructions and the five later series (10,382 assignments). The 51 rosters therefore include 29 complete, two partial and 20 unused. Unissued observations are missing. Nobody scored them as invalid replies.

Use the [external-close verification](../retirement/README.md) for this release. The original deadline programs remain available for checking designs with `--plans`. They do not accept an externally shortened window as an elapsed one.

~~~sh
python3 -B -S -m paper.astra_next.retirement.close
python3 -B -S -m paper.astra_next.retirement.score
python3 -B -S -m paper.astra_next.wording_audit.audit --sealed
~~~

## First 37 rosters

The initial program has 37 rosters. The largest possible total across the independent launch conditions is **39,038 assignments with 3,786,112 output tokens**. Individual model limits sum to 4,576 Coder, 17,266 Granite and 17,196 Qwen3 assignments. These figures reserve capacity. Only received records count as measured use.

| Series | Rosters | Assigned | Token ceiling | Earliest prerequisite for a conditional launch |
|---|---:|---:|---:|---|
| Core, through crossover | 25 | 30,736 | 3,044,864 | [First 25 of 27](../usage/plans.md), excluding module scope |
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
