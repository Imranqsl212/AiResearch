# Presentation and execution order

The models saw each matched prompt at a different time. This retrospective check asks how many changes in a shared state would suffice to explain all discordant pairs, allowing a separate response rule for every pair. It can rule out a restricted account of the sequence. It cannot distinguish prompt sensitivity from unrestricted variability. See the [analysis plan](SEQUENCE_PLAN.md), saved locally in `f40ac1bf` on 27 December 2026 after the main findings were known.

## Recorded positions

Within each profile the 2,076 main calls were serial and projects occupied contiguous blocks. The three profiles shared the same ordering. The code-omitted version had the same order. The repeat kept the relative order of the six retained projects and all their prompts. A repeated switch at the same relative positions cannot rule out a systematic position effect.

[The pairs](results/sequence_pairs.csv) use one-based positions in the main lane of each named profile. A gap of one denotes successive calls. All positions, including intervening controls, count. For every pair the two messages differed only by exchanging the probability lines or by replacing the line stating the rate. In the first two rows below the earlier message named the indicated file first in the probability list. In the remaining rows the earlier message supplied the indicated rate. The directions for the rate pairs count two optimal responses and two reversed responses. Neither direction applies to a common observation.

| Earlier prompt | Pairs | Gap min / median / max | Switches | First / second row | Optimal / reversed | Both pass among switches | Changed calls / comparisons |
|---|---:|---|---:|---:|---:|---:|---:|
| Probability list, file 0 first | 642 | 1 / 22 / 64 | 122 | 89 / 33 | — | 84 | 655 / 5,136 |
| Probability list, file 1 first | 726 | 1 / 20 / 69 | 149 | 121 / 28 | — | 107 | 812 / 5,808 |
| Unique observation, 0.1 | 351 | 1 / 23 / 66 | 34 | — | 11 / 23 | 30 | 186 / 2,808 |
| Unique observation, 0.9 | 297 | 2 / 22 / 68 | 38 | — | 17 / 21 | 30 | 204 / 2,376 |
| Shared observation, 0.1 | 15 | 5 / 16 / 29 | 3 | — | — | 0 | 15 / 120 |
| Shared observation, 0.9 | 21 | 2 / 5 / 38 | 5 | — | — | 0 | 25 / 168 |

The tendency among switches to choose the first listed probability was present in both chronological strata. Reversed switches also outnumbered optimal switches in both distinct-observation strata. Different tasks fell in each stratum. No inference uses the raw stratum counts as independent replicates.

## Explanation by changes during a run

For each project and profile separately, allow the response to every pair to be any deterministic physical file while the state is fixed. It must ignore the one factor that varies within that pair. After a state boundary the same pair can favor a different file. A boundary may affect one or many pairs in either direction, and other pairs can stay unchanged. We fit the row and rate comparisons separately.

A switch at positions $a < b$ requires a boundary after a call $j$ with $a \le j < b$. This condition is sufficient too. Assign the observed responses to each pair in the segments where it occurs. A segment containing both endpoints of a pair has no conflict if every switching interval contains a boundary. There are no further constraints because each prompt belongs to a single pair within its comparison and the states may all be distinct.

To cover all switches, take the uncovered interval ending earliest and place a boundary just before its end. Continue with the intervals starting beyond that gap. The intervals that forced those choices are disjoint. Each requires a separate boundary, and the construction attains that lower bound. To allow just one or two boundaries, enumerate cuts immediately before interval ends. Shifting any useful cut to the right until the earliest end it covers cannot lose a covered pair. A separate enumeration over every possible gap gives the same maxima. Within a project all switches change the same number of typed outputs. Minimizing uncovered switches also minimizes the number of changed calls left uncovered.

| Comparison | Project and profile blocks | Switches / pairs | Minimum boundaries in total | Blocks needing more than one / two | Uncovered with one per block | Uncovered with two per block |
|---|---:|---:|---:|---:|---:|---:|
| Probability order | 90 | 271 / 1,368 | 139 | 47 / 13 | 73 switches, 384 calls | 15 switches, 79 calls |
| Rate, unique observation | 81 | 72 / 648 | 45 | 8 / 1 | 9 switches, 50 calls | 1 switch, 6 calls |
| Rate, shared observation | 9 | 8 / 36 | 6 | 0 / 0 | 0 | 0 |

These are coverage limits. For example, with one change per block a particular choice of boundary locations can cover 198 of 271 row-order switches. This does not mean 198 were caused by drift. The smallest possible number left over is 73. Their identities can vary between equally good placements. No measured rate of state changes justifies either illustrative budget. Allowing finer variability can fit every pair. The H1 contrast and its interval use all original decisions.

## A check by hand

In OLMo on P26, nine of 16 probability-order pairs switched. Inspect main positions 1506 and 1517, 1530 and 1540, 1543 and 1546, 1552 and 1554 in the offline reader. These four switching intervals are disjoint. Changes after calls 1516, 1539, 1545 and 1553 cover every switch in this block. A single boundary can cover at most four switches. Two can cover seven. Each switch changes all eight typed text outputs. Text precision need not matter to every recipient.

[All block certificates](results/sequence_boundaries.csv) give the one-based cuts and disjoint witnesses. [The summary](results/sequence_summary.csv) retains every profile and both chronology strata. The budget columns apply to full blocks only. The [checker](sequence.py) reconstructs call positions and messages from S8. The [tests](test_sequence.py) examine all 1,024 interval families on five positions and every saved witness.

```sh
python3.11 -ISB paper/xq6eu_tse/sequence.py
python3.11 -ISB paper/xq6eu_tse/test_sequence.py
```
