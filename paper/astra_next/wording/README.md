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

## Once the diagnostic closes

~~~sh
python3 -B -S -m paper.astra_next.wording.usage
python3 -B -S -m paper.astra_next.wording.score
~~~

If there are no starts, only the ledger command applies. The default commands are offline. During initial collection only, use the [launch gate](run.py) after the complete [predecessor accounting](../disposition/series.md), then `wording.usage --write` once to verify the schedule and record its disposition. For received orders the initial score command uses `--execute-in` with the pinned isolated [source-test environment](../trees/README.md) to create separate receipts. It refuses to overwrite them.

[Scoring](score.py) checks actual ticket repetitions by hash against the earlier command, reports truncation and compares guard and strict outcomes. In the compressed results, start at `profiles.t.results.all.repair.guarded`. The focus compares 000 with 111. A positive net is a gain. Edges change one instruction. Each main effect pools four sets of paired changes, hence uses 80 comparisons on all ten projects. For an interaction, `xx1` means the first two factors vary with the last set to one. Divide the contrast of counts by the shared number of orders per cell to obtain a difference of rate differences. The three-factor contrast is the difference of those contrasts at the two levels of the third factor. The profiles, subsets and orders overlap.
