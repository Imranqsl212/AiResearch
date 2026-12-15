# Why seven fixed positions can lose to four adaptive reads

A test makes it impossible to classify all 16 histories by reading any seven fixed positions. Yet a reader that chooses later positions according to earlier answers can classify all 16 with only four reads per history. Here a history is the ten-bit vector of agreement between the request and execution columns. Every test fixes the installation, output and all other information.

~~~sh
python3 -B -S -m paper.astra_next.depth_lab explain-fixed 7
~~~

For instance, reading the first seven positions gives 1001110 for both 1001110000 and 1001110110. The two rows have four and six ones. They require opposite answers. Across all 120 sets of seven positions, even the best classifier makes one error on 102 projections, two on 14 and three on four.

Try the adaptive rule on this pair. Number positions from zero. Read position 1 first. Because it says zero, read position 0 next. It says one, so read position 2. It says zero. Now read position 8. Zero means four matches and one means six. The two rows separate. The command gives the entire tree, a trace for every word, and the exact best error count at every depth. In the exported prompts the ten positions undergo a common permutation, which changes their names but preserves the result.

## A minimal test for each fixed budget

Each entry counts the fewest distinct rows forcing at least one mistake for a single deterministic rule with that read budget. A fixed reader uses the same positions across all histories. An adaptive reader can choose each position based on the values read so far. Balance requires equal numbers of four- and six-match histories. Every row has unit weight.

| Reads | Fixed | Fixed, balanced | Adaptive | Adaptive, balanced | Adaptive reads to solve the supplied fixed examples |
|---:|---:|---:|---:|---:|---:|
| 1 | 3 | 4 | 3 | 4 | 2 |
| 2 | 4 | 4 | 4 | 6 | 2 |
| 3 | 5 | 6 | 7 | 8 | 3 |
| 4 | 6 | 6 | 10 | 10 | 3 |
| 5 | 9 | 10 | 19 | 20 | 4 |
| 6 | 12 | 12 | 30 | 30 | 4 |
| 7 | 16 | 16 | 50 | 50 | 4 |
| 8 | 24 | 24 | 98 | 98 | 5 |

The last column applies to these specific examples with and without balance. It makes no assertion about other minimum tests. See [the fixed data](fixed.json), [adaptive data](compact.json), [adaptive arguments](compact.md) and [the larger tests for maximum error rates](README.md).

### Fixed budgets through four

With n distinct rows one can find at most n−1 fixed positions that distinguish every pair. Start with a single cell. If two rows in any cell differ, include one position separating them. The number of cells increases each time. Thus forcing a mistake at d fixed reads requires at least d+2 rows.

Start with ones at 0123. Flip pairs in order 45, 01, 67, 23, 89, retaining each successive word. The rows alternate between four and six ones. Stop after d+1 flips. Each adjacent pair of histories requires a different coordinate pair to be hit. These pairs are disjoint, hence d fixed positions cannot suffice. This meets the lower bound and already balances the even budgets.

When the minimum is odd, a balanced set must be at least one larger. Here are two constructions that realize this size and let every single row be a possible sole mistake. For one read use low rows with ones 0456 and 1456, and high rows 013456 and 012456. Each of the first four positions is wrong on exactly one different row if used as a predictor. Other positions are constant. At three reads append a high by adding 78 to the first low and a low by removing 45 from the first high. Both disjoint pairs must be hit to classify the resulting neighbors. Outside the first four positions the original rows agree, so one more read fails on them. The supplied enumerator checks all sole errors.

### Larger fixed budgets

The [five to seven proof](../fixed_short/README.md) and [eight-position proof](../eight_min/README.md) use covering calculations. Normal replay checks each construction and its actual error counts. The optional exhaustive target reruns the larger exclusions. The [construction code](fixed.py) uses low positions for weight four and the complement of zero positions for weight six.

## Export and evaluate

The following example uses a scripted respondent that keeps the installation. No model is called.

~~~sh
work="$(mktemp -d)"
python3 -B -S -m paper.astra_next.depth_lab export 7 "$work/block" --one-error --fixed --task C35 --producer 1
python3 -B -S -m paper.astra_next.depth_lab demo "$work/block"
python3 -B -S -m paper.astra_next.depth_lab score "$work/block"
~~~

Expect 8 policy matches. The fixed ceiling is 15 and the adaptive ceiling is 16. In this mode excess_matches compares with the fixed ceiling. The field excess_vs_adaptive compares with a reader allowed the same number of adaptive reads. Add --balanced at export to force equal counts. Omit --fixed to request the [adaptive test](compact.md). A score above the fixed ceiling cannot identify the strategy used. The comparison assumes no input other than the chosen bits and common information. It cannot exclude fresh randomized behavior on the basis of one perfect panel.
