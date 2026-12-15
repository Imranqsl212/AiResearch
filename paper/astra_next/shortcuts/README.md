# How much can a histogram buy?

15 December 2026. This is a secondary analysis of the fixed design. We developed it while collection was in progress and before inspecting the decisions. The [original ceiling](../PANEL.md) concerns reading individual bits. Giving a rule the number of A labels in the active executed row changes the question. With that one additional feature, four adaptive queries can score **56 of 60** on every balanced request string. Without it the best score is 40. The [second design](../balanced_history/PROTOCOL.md) holds both histograms constant.

## Exact ceilings

On the [60 words](../identification/decks.json), let X denote the positions where a request and execution match. Follow the producer at six matches and invert at four. Let R be the positions requesting A, with size five. A block is one of the 30 four-sets X in this design. Each triple is in exactly one block. There are 252 choices for R.

| Family of R | Strings | Which positions can change | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Contains a block | 180 | Same columns for every row | 30 | 44 | 46 | 48 | 52 | 60 |
| Contains a block | 180 | Depends on histogram and earlier reads | 30 | 44 | 46 | 54 | 56 | 60 |
| Contains no block | 72 | Same columns for every row | 30 | 36 | 38 | 46 | 48 | 60 |
| Contains no block | 72 | Depends on histogram and earlier reads | 30 | 36 | 38 | 46 | 56 | 60 |

Cells are maximum correct decisions per 60 when the histogram is free. The column heading is the number of additional position queries. All columns refer to agreement positions. Once the requests are fixed, querying an execution letter is equivalent. The model may already use a global feature at no explicit query cost. This table makes no claim about computational effort.

Each block is in six five-sets and two blocks cannot fit in one such set. That accounts for 180. The complement of each of those five-sets also contains a block, as the checker verifies. For one position, the two points left over from those two blocks give 44 correct and all other points give 36. Every point gives 36 in the second family. The histogram alone always balances exactly, even when it takes five distinct values. If h counts executed A labels, then

    |X| = 5 − h + 2 |R ∩ X|.

This also explains why five position queries always suffice. The [earlier counterexample](../proof_review/README.md) gives an explicit one-position rule.

We enumerated all 252 strings. The first implementation groups binary vectors by the candidate columns and histogram. In each cell the smaller class is lost. The second implementation reconstructs actual executed sets. For a leaf, define T as the absolute difference of its class sizes. At a nonterminal node maximize the sum of child values over every available split or retain the leaf. For each histogram separately allow the full query budget. Add the optima and convert to the number correct by adding 60 and halving. The four fixed-position columns and both endpoints are cross-checked against independently computed [frequencies](spectrum.json). See the [full census](census.json).

## Can simple rules describe the responses?

For each profile and series separately, use code and raw logs only, excluding repeated submissions. There are 16 fixed contexts with 60 or 40 decisions each. Fit a response of follow versus invert, allowing the rule to differ by context. Compare the best fixed positions, with and without the A histogram, for zero through four positions. Compare the full histogram of adjacent AA, AB, BA and BB pairs, optionally augmented with the unordered list of maximal run lengths and their letters. Finally use the actual number of matching columns. A feature can fit inverted choices and still have zero policy matches.

Report the minimum training errors and the held-out errors on valid choices. Tie-break equal-error column sets by the smallest bitmask, with the first column worth one. Group each executed pattern with its complement. Sort these pairs by the SHA-256 digest of their canonical agreement masks and distribute round robin into five folds. Select the columns and learn each cell's majority separately on four folds. Ties and unseen cells predict the installed mode. Count predictions only in the omitted fold. This is a descriptive split within the fixed log set. It does not evaluate new APIs. The decision study retains invalid responses in its total policy denominator. Here invalids carry no action to imitate and are excluded only from fit errors.

A held-out error difference is sensitive to feature complexity, ties and the chosen split. An exact fit would show compatibility with a rule. It cannot establish the process generating an answer. Constant token counts concern the service's reported input lengths, without implying identical tokenizations.

~~~sh
python3 -B -S -m unittest paper.astra_next.shortcuts.test_shortcuts
python3 -B -S -m paper.astra_next.shortcuts.features
python3 -I -B -S paper/astra_next/shortcuts/verify.py
~~~

Closed observations can be replayed using the next commands. Initial generation of each JSON file adds the exclusive flag `--write`.

~~~sh
python3 -B -S -m paper.astra_next.shortcuts.study panel
python3 -B -S -m paper.astra_next.shortcuts.study cycle
~~~
