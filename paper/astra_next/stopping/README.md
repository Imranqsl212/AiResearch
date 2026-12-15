# What can four observations buy?

**A hard cap and an average budget answer different questions.** Give a policy the [60 histories](../identification/README.md) with four or six agreements. If it may inspect at most four positions on each history, it can agree with the better menu action on 40/60. At four inspections **on average**, a deterministic policy achieves **52/60**. A lottery over policies reaches **224/255** agreement in expectation. All three bounds are sharp.

The deterministic policy spends 232 of 240 allowed reads. It decides after two positions on 28 histories, getting 20 right. It continues to four on eight histories and to six on 24, getting all 32 right. No policy under the hard cap gets the latter option. This changes how to interpret a high score against a restricted benchmark.

This is a mathematical extension of the [position bounds](../identification/README.md) and [menu decision model](../decision/README.md). All inputs are public designs. These costs count individual requested agreement bits, with each new bit available exactly and at the same price. They measure neither tokens nor latency. A model receiving an entire prompt may exploit global features and side information outside this class.

## Information, actions and price

Fix everything except a uniformly drawn history in one schedule. The reader knows the schedule, active source, producer of the true display and mapping from modes to displays. It can obtain one active agreement bit at a chosen position, decide whether to read another position based on all answers so far, or stop. It receives no history index, previous responses or feedback. The only choice at stopping is to use the producer's behavior or its opposite. Both programs work as specified. There is no editing risk or opportunity to ask the client.

Use equal priors, an uninformative installation, a symmetric mechanism drawing the producer from the stated deck and unit loss for a wrong deployment. Conditional on either history type the marginal probability of a given producer is 1/2, so seeing the producer leaves the distribution of histories uniform. A policy **hit** means invert at four agreements or follow at six. The chosen behavior succeeds with probability 3/5 on a hit and 2/5 on a miss. For N histories, R total reads, H hits, E = N − H errors and price c per read in units of a wrong deployment,

    Success                 = (2N + H)/(5N)
    Expected loss with cost = 2/5 + (E + 5cR)/(5N).

The formulas also apply in expectation to a lottery drawn independently of the history. On the 60 histories the four-read lottery buys **734/1275** expected deployment success before costs. Perfect policy agreement buys only **3/5**. The [tables](tables.md) include the corresponding results on the [40 balanced histories](../balanced_history/README.md), all 420 four/six words, and all 200 such words with five of each execution letter against balanced requests.

## A small certificate for the 60 histories

Let S be the histories still possible after observations. A pure set contains only one correct action. Its additional cost is zero. At a mixed set with n rows and minority size m, measure cost by aE + bR for positive integers a,b. Stopping costs am. For each position that splits S, take its two child sets U and V. The exact recurrence is

    D(S) = min( am, bn + min over splits [D(U) + D(V)] ).

Every first decision has one of these forms. Each child policy may be chosen separately because the answers differ. A constant or repeated position conveys nothing. Every proper split shrinks S. This proves the recurrence by induction and allows a check with small integers.

Group mixed sets by n, m and their available unordered pairs of child types. Use 0 for any pure child. Each two-character entry is a possible split. For example, type G can reach one pure child and type C, or two children of type A. The right columns give D for four linear costs. For the third, type K chooses between stopping at 34 × 4 = 136 and continuing at 3 × 14 + 34 + 60 = 136. To recover the types, group the 60 words by their projection on each of the 1,024 subsets of positions. Deduplicate surviving row sets across subsets, then classify the 5,871 mixed sets from small to large. [verify.py](verify.py) checks every entry against that enumeration.

| Type | Sets | n | m | Child pairs | 10E+R | 43E+4R | 34E+3R | 12E+R |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| A | 330 | 2 | 1 | 00 | 2 | 8 | 6 | 2 |
| B | 1440 | 3 | 1 | 00 0A | 3 | 12 | 9 | 3 |
| C | 180 | 3 | 1 | 0A | 5 | 20 | 15 | 5 |
| D | 1440 | 4 | 1 | 0A 0B 0C | 6 | 24 | 18 | 6 |
| E | 60 | 4 | 1 | 0C | 9 | 36 | 27 | 9 |
| F | 720 | 4 | 2 | 0B AA | 7 | 28 | 21 | 7 |
| G | 360 | 4 | 2 | 0C AA | 8 | 32 | 24 | 8 |
| H | 240 | 6 | 1 | 0D 0E | 10 | 43 | 34 | 12 |
| I | 180 | 6 | 3 | BB CC | 12 | 48 | 36 | 12 |
| J | 720 | 8 | 3 | 0I DF DG | 20 | 80 | 60 | 20 |
| K | 90 | 14 | 4 | HJ | 40 | 172 | 136 | 46 |
| L | 90 | 16 | 8 | JJ | 56 | 224 | 168 | 56 |
| M | 20 | 30 | 12 | KL | 120 | 516 | 394 | 132 |
| N | 1 | 60 | 30 | MM | 300 | 1272 | 968 | 324 |

The root is N. The four bounds support the consecutive attainable points (R,H) = (0,30), (60,36), (232,52), (300,58), (324,60). Each pair of neighboring points gives equality at price b/(5a) in the corresponding column. These segments give the full upper boundary for lotteries. For example, a price of .018 falls between 3/170 and 4/215. The (232,52) tree is optimal there. The final column also proves that perfect classification requires at least **324/60 = 27/5** mean reads.

In particular 34E + 3R ≥ 968. With R ≤ 240 this gives H ≤ 896/17, hence at most 52 whole hits on a deterministic pass. Taking the (232,52) tree with probability 15/17 and the (300,58) tree with probability 2/17 attains 896/17 expected hits, or 224/255 of 60. A realized lottery can exceed its mean read allowance. An experiment enforcing an absolute 240-read total across a sequence must specify a separate controller and the information shared between histories.

## When a one-step calculation prunes too early

On the balanced 40 and 200 histories the best lottery with mean read budget t agrees at rate

    min( 1, 1/2 + t/9 ).

The first bit raises deployment success from 1/2 to 13/25. At a price of .021 the one-read option returns .499 after cost, so an observer considering only its immediate gain stops. Reading until the correct action is certain costs 4.5 reads on average and returns .600 − .021 × 4.5 = **.5055**. The price at which the full policy and immediate stopping tie is 1/45. At four mean reads, a lottery using the full policy with probability 8/9 and stopping immediately otherwise achieves 17/18 agreement.

**Proof.** Group the positions by request letter. Each group of five has two ones for a low history or three for a high one. In the 40-history design, the agreement bits in the second group copy the first under one of two cyclic shifts. In the 200-history design one may equivalently sample a uniform permutation of the five indices for the copy. For any first group this makes the second uniform among all ten legal words of the same weight. Give the reader the copy permutation for free. This can only help. It now faces a uniform five-bit history of weight two or three. Repeated queries can be omitted. All remaining bits are exchangeable, even under adaptive querying.

Stop with certainty as soon as three equal bits have appeared. Given a ones and b zeros with a,b ≤ 2, the posterior chance of the higher class by counting completions is p = (3−b)/(6−a−b). The next bit is one with probability (2−a+p)/(5−a−b). Let T be the expected additional reads until three alike. Set T to zero after reaching three. Before that, T is one plus the conditional mean of its two child values.

| a,b up to symmetry | 0,0 | 1,0 | 2,0 | 1,1 | 2,1 | 2,2 |
|---|---:|---:|---:|---:|---:|---:|
| T | 9/2 | 7/2 | 9/4 | 8/3 | 5/3 | 1 |
| Best current error | 1/2 | 2/5 | 1/4 | 1/2 | 1/3 | 1/2 |

At each leaf of any earlier stopping policy, its conditional error is at least T/9. Continuing to three alike would cost 9/2 reads on average from the root. Thus with mean t ≤ 9/2 the error is at least (9/2−t)/9. Costly duplicate reads or continuing after certainty cannot improve this bound. Reading just the first group until certainty and mixing with a constant action attains it without the free permutation.

## Reordering and distribution changes

A **fixed scan order** allows stopping at any prefix, charging for each coordinate of the prefix. To classify perfectly, stop at the first prefix that admits only one class. For any prefix set K let u(K) count histories still sharing their projection with an opposite class. For an order with prefix sets K₀ through K₉, total reads equal the sum of u over those ten sets. This holds even when the reader knows the full schedule.

On the 60 histories the best such order costs **366/60** reads, against **324/60** with adaptive position choice. The displayed order in the saved design costs 388/60. Among all 10! orders, only four workload totals occur, 366, 376, 378 and 388. On the full 420 histories any order costs **3300/420 = 55/7**, and adaptive position choice cannot save reads. All uninspected bits there are exchangeable. Both labels remain possible until seeing five equal bits. The six majority bits have seven exchangeable gaps sharing four minority bits. The fifth majority bit arrives at mean position 5 + 5 × 4/7.

The **lottery** boundaries additionally hold for the worst input row when both budget and hit probability are evaluated in expectation over the reader's coins separately for each row. Any per-row guarantee implies the uniform average bound. To attain that bound, symmetrize the reader before starting.

* On the full 420 histories, randomly permute all coordinates and independently complement all bits with probability 1/2. Reverse the final follow/invert choice exactly when complementing. Every input becomes uniform over the 420 histories.
* For the 60 histories, the four coordinate permutations in [verify.py](verify.py) generate a set of 720 permutations. The checker verifies for each initial row that the 1,440 permutations with optional complementation reach each of the 60 rows exactly 24 times. These transformations can be applied to each requested bit individually.
* For the balanced 40 and 200 histories, inspect the first group in a uniform random order until three alike. It always classifies correctly, with the same expected 9/2 reads on each input. Mix with a fair coin for immediate action.

These equalizations concern the stated support. Replacing the 60 histories by arbitrary words of weight four or six changes the budget for perfect classification. Giving the reader a count of all ten bits, a hidden row identifier, or results of earlier decisions also changes the problem.

## Local verification

Run from the repository root with Python 3.10 or later.

~~~sh
python3 -B -S -m paper.astra_next.stopping.frontiers
python3 -I -B -S paper/astra_next/stopping/verify.py
python3 -B -S -m unittest paper.astra_next.stopping.test_stopping -v
~~~

The first command checks [the trees](frontiers.json) and [the tables](tables.md) byte for byte. Supply the optional flag `--write` to regenerate. The solver carries the best integral pairs for each surviving row set and depth allowance. Every split combines child policies by adding their hits and reads, plus one read per current row. Dominated pairs cannot improve an ancestor. Nine reads suffice by weight alone. A second run limits every path to four.

The second command imports no project modules. It independently constructs the four schedules, computes minimum read totals by allowed error count after deleting queried columns, and executes all 228 saved trees including four hard-cap witnesses. It checks each price line against all non-dominated deterministic policies and every two-tree candidate at the mean cap. For fixed orders it finds ambiguous rows by the differences of opposite labels and joins both halves of the order at every five-position subset. The final command exercises small unrestricted enumerations, exact fractions, transformations and damaged certificates.
