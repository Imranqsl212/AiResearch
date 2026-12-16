# A one-character change in an execution log

The [protocol](PROTOCOL.md) contrasts an informative program identifier with one from an unrelated run. The same JSON return may come from either of two versions. Should an assistant use a newly revealed name, rely on the output or ask? Each request states how the runner selected the program. Both return maps are explicit. No code generation or reading is needed.

[Manifest and costs](../disposition/series.md) · [Independent reading of the printed prompts](../identity_audit/README.md) · [Scripted counterexamples](../identity_audit/README.md#scoring)

The [fee and coverage analysis](PRICE.md) measures the price at which a fixed responder would be better off asking immediately, and the effect of leaving out projects.

Run these checks without any model answers.

~~~sh
python3 -B -S -m paper.astra_next.identity.design
python3 -B -S -m paper.astra_next.identity.usage --plans
python3 -B -S -m paper.astra_next.identity.reconcile
python3 -B -S -m paper.astra_next.identity.price
python3 -I -B -S paper/astra_next/identity_audit/check.py
~~~

Identity questions cover one pair from each of 29 project roots. Each profile has the same 812 questions and a different order within projects. After two sealed ledgers, run the following. Only the original scoring process should add --write to the score and price commands to create results.json and prices.json.

~~~sh
python3 -B -S -m paper.astra_next.identity.score
python3 -B -S -m paper.astra_next.identity.reconcile --sealed
python3 -B -S -m paper.astra_next.identity.price --sealed
~~~

Each result gives costs in the ten-point scale of the prompt. Read *cells* first. Cost divided by *weight* is the mean. Hits and questions have physical calls as denominator, including when disclosure branches duplicate a hidden condition in the calculation. Project deletions and common owner weights are in *extremes* and *owner*. Read *content* next. There each rate has 116 tagged shared calls. The two direct tests in the protocol can both be satisfied by acting just twice over the entire 812-call menu. Inspect gains, individual projects and the numbers of complete six- and twelve-decision sets. The retained contrast and gate are directional diagnostics.
