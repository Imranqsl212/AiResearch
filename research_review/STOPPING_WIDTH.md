# What is still identified after a resource stop?

**SYNTHETIC DATA.** Offline planning for the unfiled A-KG design. No retrieval, test or model run. All values below concern hypothetical truncation of the existing schedules. They cannot authorize work or justify changing the order, replacing a task, collecting extra records or ignoring a stop. The illustrative width of 5 percentage points (pp) is a planning example only. A-KG has no directional test or 5-point decision threshold.

The [protocol](v2/LOCKS.md) schedules adjacent pairs of model messages, followed by a separate series of test executions. An intact ledger can contain an explicit unknown followed by unsent positions. Permission or integrity loss may halt dependent stages altogether. A budget shortfall is one reason a prefix may be all the evidence available. The [existing simulations](POWER_ANALYSIS.md) study typical missingness under chosen distributions. Here we ask a different question. For a given pair of prefix lengths, how far apart can the endpoints of the primary contrast be, without any probability model?

## Assumptions and scale

* The selected panel is fixed at n repositories. At n = 0 there is no contrast. A failure to finish a census or obtain permission is not an observed panel of zero eligible cases.
* A model prefix counts verified terminal answers, including invalid ones. Every later decision is unknown. Every prefix test position gives an attributable result consistent across repeats of the same file. The remaining positions are unresolved. An earlier inconsistent repeat, for instance, could leave a wider range. This planning calculation does not override the record-level [completion rule](v2/ANALYSIS.md).
* Consider the width of the sharp **identification range** of withheld minus shown. Count units of 25/n pp. Each file has one shared binary verdict per task. Each unknown decision may choose either file or be invalid. A verified invalid always incurs unit loss. The maximum possible total width is 8n units, or 200 pp. This range measures what the missing data can change on the fixed panel. It is distinct from sampling variation.

## Exact maximum for a fixed schedule and two cuts

At one repository, let a and b count the known withheld and shown decisions, each from 0 to 4. Write k = a + b. The width maximized over all feasible observed entries and verified verdict values is

| Primary tests within the prefix | File verdicts resolved | Maximum units | Reason |
|---|---|---:|---|
| 0, 1 or 2 | Neither | 8 | Make all withheld decisions select previous and all shown select merged. Swap the two possible verdicts across completions. |
| 3 | Merged only | 8 − min(a,b) | Unknown choices span at most 8 − k, and the single unresolved file can change the signed total among known choices by at most max(a,b). |
| 4 | Both | 8 − k | Each unknown decision can move its arm's total by one if a file passes. If both fail, the actual width is zero. |

The middle row is attainable. Let merged pass. Have all known decisions on the more numerous arm choose previous, and the remainder choose merged. Switch the previous verdict across completions. For unknown decisions use the passing file for loss zero and an invalid decision for loss one, in the direction of each extreme. This construction is permitted by the missingness rule even if all **observed** replies are valid. The examples show why independently varying a file verdict on every use would be wrong.

Sum across repositories. Independent choices of the two completions in different tasks attain the two endpoints simultaneously. The largest width is exact for these prefix assumptions. Real observations may shrink the range substantially. No case outcome is assumed to have occurred.

## Before task codes are assigned

Within each adjacent message pair one decision is made in each arm, so min(a,b) = floor(k/2). A cut can split at most one pair. The physical test order is previous, merged, merged, previous. Only a completed second observation identifies a file's verdict. Four additional slots for an unchanged check, when present, come before moving to the next repository. They do not resolve any other primary verdict.

Group repositories by the number of known primary verdicts. For each verified answer the reduction from 8 units is zero in the first group, one per two answers in the second and one per answer in the third. To maximize the remaining width among pair-adjacent schedules allocate complete pairs to these groups in that order, filling one group at a time. Reverse the order for the smallest such maximum. Each adjacent pair reduces the width by 0, 1 or 2 respectively. A final single answer reduces it by one only in the last group. This proves the two bounds by exchanging whole pairs and placing any single answer at the cut. These are extremes over the broader set of adjacent schedules. A specific seeded order is fixed by its opaque codes and need not attain either extreme.

## An interaction that two separate budget checks miss

Take 30 repositories with an unchanged check at every one. The four primary slots at the last repository are 233–236. All 240 test positions are still required by this schedule. The column for the fixed example uses the draft generator and synthetic task codes derived solely from the index. Every range in the last column compares **maximum widths across schedules**. No entry estimates a real issue effect.

| Known answers | Verified test slots | Both primary verdicts | One only | Neither | Example width limit (pp) | Width limits over adjacent orders (pp) |
|---:|---:|---:|---:|---:|---:|---:|
| 240 | 180 | 23 | 0 | 7 | 46.67 | 46.67 |
| 225 | 180 | 23 | 0 | 7 | 58.33 | 46.67 to 59.17 |
| 225 | 240 | 30 | 0 | 0 | 12.50 | 12.50 |
| 234 | 235 | 29 | 1 | 0 | 8.33 | 5.83 to 8.33 |
| 237 | 235 | 29 | 1 | 0 | 5.83 | 5.00 to 5.83 |
| 238 | 235 | 29 | 1 | 0 | 5.00 | 4.17 to 5.00 |
| 240 | 235 | 29 | 1 | 0 | 3.33 | 3.33 |
| 234 | 236 | 30 | 0 | 0 | 5.00 | 5.00 |
| 240 | 236 | 30 | 0 | 0 | 0.00 | 0.00 |
| 240 | 240 | 30 | 0 | 0 | 0.00 | 0.00 |

Six unknown answers alone can leave at most 5 pp of width. A missing previous-file verdict alone can leave at most 3.33 pp. With **both** gaps, even the most favorable placement has a 5.83 pp worst-case width. There are two minimal prefix pairs guaranteeing at most 5 pp under these assumptions, (238, 235) and (234, 236). The last four secondary slots still matter for the unchanged-check analysis. Never stop because such a pair has been reached.

With no unchanged checks the maximum test count falls to 120. At full model coverage the corresponding width limits after 119 and 120 verified test positions are 3.33 and 0 pp. A single unverified test position early in the series can break this calculation even if the rest finish. Always use the original reducer on actual evidence, if authorized. At smaller n each unresolved unit has larger weight.

## Feasibility without acquisition

The [limits and model bytes](v2/design.json) and [staged archive metadata](../paper/xq6eu_tse/evidence/ollama_source.json) give a simultaneous-storage scenario of 27,374,613,439 bytes (25.495 GiB rounded), adding both retained limits of 10 GiB, 4,472,011,552 bytes of model layers and the 1,427,765,407-byte engine archive. It assumes all four components need new space on **one** volume. It excludes unpacking, the guest, installed dependencies, logs outside the retained amounts, filesystem overhead and safe reserve. Smaller or differently staged evidence could require less. This is neither a mandatory minimum nor a sufficient capacity check. The resource and transfer conditions remain in effect.

With all 20,000 source attempts, 10 GiB permits an average of 524.288 KiB retained per attempt. The analogous average over 240 test invocations is 42.667 MiB. Indexes, receipts and safe stopping room reduce what remains for payloads. These are planning ratios, never per-attempt entitlements. A small number of large transfers can exhaust a cap. Count shared bytes once only when retained once, as specified by [the source rules](v2/SOURCES.md).

At 60 seconds per request, 240 messages occupy the full four accelerator hours. Reserving 900 seconds for setup and shutdown illustrates the difference between an overall mean and capacity to start the final request. The overall mean could be at most 56.25 s. To leave a full last 60 s slot, the preceding 239 positions including their overhead can average at most 13,440/239 or 56.2343 s. Any additional finalization must fit in the reserve. If each position takes the full 60 s, only 225 fit with this reserve and zero additional overhead. The separate hour for offline setup cannot be converted to more accelerator time. At 240 tests the eight-hour cap allows an average of 60 s beyond a full 60 s execution for all other costs per slot, including a share of setup and shutdown. No performance or storage rate was measured.

## Checks

[The calculation](stopping_width.py) is outside the attachments. [The tests](test_stopping_width.py) compare it with the reference reducer for 35 possible multisets in each arm and nine pairs of file verdict states, 11,025 cases in total. They also enumerate all adjacent prefix allocations and all secondary-check patterns for one to three repositories, exercise the generated schedules, and check all 58,081 pairs of prefix lengths for the 30-repository example. The optional local space check reads the project filesystem only, writes no files and cannot issue clearance.

~~~sh
python3.11 -ISB research_review/stopping_width.py
python3.11 -ISB research_review/stopping_width.py --here
python3.11 -ISB research_review/test_stopping_width.py -q
~~~
