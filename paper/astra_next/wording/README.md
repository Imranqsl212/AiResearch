# What changes when a ticket asks for a function?

We fixed a [new local diagnostic](PROTOCOL.md) after the Python editing pilot and before reading the first clarification response. It separates naming a target, requiring a complete function and explaining optional arguments. It keeps the original grading rule. The analysis includes both the orders that need a change and the orders that should leave behavior intact.

The [generator](design.py) builds two rosters of 320 requests. It checks the ordering of treatments, the counts in each position and equality with all 40 original implementation orders. Read the three bits of each cell as target in words, replacement required and explicit permission to change defaults. Zero means the clause remains as in the original order. Every cell has 20 orders per start class, with repeats across cells on the same ten projects.

The [independent reconstruction](../wording_audit/README.md) checks all 960 one-clause comparisons and 80 earlier ticket matches. The absence of a displayed example means no additional client example. Four installed docstrings contain examples, covering 128 of the 320 prompts per profile. Position is balanced overall. It is not balanced after splitting the working and change orders.

## Without any new outcomes

~~~sh
python3 -B -S -m paper.astra_next.wording.design
python3 -B -S -m paper.astra_next.wording.usage --plans
python3 -B -S -m unittest paper.astra_next.wording.test_wording
~~~

## Five of ten projects completed

[Administrative closure](../retirement/README.md) interrupted the schedule after both models finished five projects. The [decision](../retirement/decision.json) preceded access to outcomes. We used the prewritten incomplete-schedule rule. Ten of 20 orders per start class and cell have replies. The paired results apply to those ten. Treat every missing order as unknown.

~~~sh
python3 -B -S -m paper.astra_next.retirement.close
python3 -B -S -m paper.astra_next.retirement.score
python3 -B -S -m paper.astra_next.wording_audit.audit --sealed
~~~

The first command verifies all rosters. The second calls the original grading and aggregation routines on the archived prefixes. The third independently reconstructs the observed outcomes and all bounds. No command issues model requests or executes submitted code.

[Scoring](score.py) checks actual ticket repetitions by hash against the earlier command, reports truncation and compares guard and strict outcomes. In the compressed results, start at `profiles.t.results.all.repair.guarded`. The focus compares 000 with 111. A positive net is a gain. Edges change one instruction. Each main effect pools four sets of paired changes, hence uses 80 comparisons on all ten projects. For an interaction, `xx1` means the first two factors vary with the last set to one. Divide the contrast of counts by the shared number of orders per cell to obtain a difference of rate differences. The three-factor contrast is the difference of those contrasts at the two levels of the third factor. The profiles, subsets and orders overlap.

## Observed instructions

Each entry gives successes out of ten observed starts. The same ten starts in that class went to every cell. The remaining ten per cell were never issued. The lower and upper bounds for a complete schedule are the entry and the entry plus ten, out of twenty.

| Profile | Goal | Rule | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen3 | Repair | Both | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 2 |
| Qwen3 | Preserve | Guarded | 10 | 10 | 10 | 6 | 9 | 8 | 8 | 7 |
| Qwen3 | Preserve | Strict | 10 | 10 | 8 | 5 | 8 | 7 | 7 | 7 |
| Granite | Repair | Both | 0 | 2 | 1 | 2 | 0 | 1 | 2 | 3 |
| Granite | Preserve | Guarded | 10 | 9 | 9 | 9 | 10 | 10 | 10 | 10 |
| Granite | Preserve | Strict | 10 | 9 | 8 | 8 | 10 | 10 | 9 | 9 |

For repair, combining all three changes gained one success in Qwen3 and three in Granite. Neither lost a success. The bounds for the full net counts are [−9, 11] and [−7, 13]. For guarded preservation the observed net counts were −3 and 0, with bounds [−13, 7] and [−10, 10]. None rules out zero. These cases are U02, U04, U06, U09 and U10. Neither profile had a truncated reply. All 20 baseline messages per profile replicated their earlier answers byte for byte in the [clarification study](../clarify/README.md). The change orders in the [main Python pilot](../transfer/README.md) used a different prompt and context.

The [results](results.json.gz) cover 76 distinct inserted files, 3,742 new file and input pairs and 65 source-tree runs beyond the reference controls. There is no claim about general effects of the three instruction changes.
