# Does asking adaptively shorten the Click test?

Consider only the six remaining settings for one release after 37 calls. The two different [stopping rules](README.md) are A, stop at any word-final period, and B, stop only at a single final period. Both permit W = 45, 46 or 47, with the retained prefix budget fixed at 45 for the older release and 42 for the newer. A test knows the release family and can query any text at the default length. It must recover the stop rule and width **without error** from exact output strings.

## All informative partitions

Let a and b be the normalized sentence lengths for A and B respectively. Either the sentences coincide or B extends A with at least a separator and one word. In the latter case a ≥ 2 and b ≥ a + 2. Two different sentences that fit give distinct outputs. All truncating settings give a common output on a given input. Indeed, if A also truncates, the entire prefix budget lies within A, so extensions cannot change that prefix. A truncation and a returned sentence cannot coincide here. A shorter prefix followed by three dots differs at the first space from an uncut sentence, and a prefix at least as long as the latter produces a longer output. An empty prefix yields three dots and could match a literal three-dot sentence, but such a word fits within either retained budget, even when followed by more words.

Write **A45** for setting A with W = 45. The table omits the last group of each partition, which contains all settings outside the listed groups.

| Probe | Shortest representative | One group | Another group | Length |
|---|---|---|---|---:|
| stop | two dots, space, x | All A | | 4 |
| w46 | one 46-letter word | A45, B45 | | 46 |
| w47 | one 47-letter word | A47, B47 | | 47 |
| early46 | two dots, space, 43 letters | All A | B45 | 46 |
| early47 | two dots, space, 44 letters | All A | B47 | 47 |
| late46 | 44 letters, two dots, space, x | A46, A47 | | 48 |
| late47 | 45 letters, two dots, space, x | A47 | | 49 |

To see completeness, equal sentences separate settings only for lengths 46 or 47. For a ≤ 45 and b > a the partition depends only on whether b equals 46 or 47 or neither. For a = 46 or 47 and b > a, B always truncates. For a ≥ 48 all truncate. Normalization never increases character count. The seven representatives therefore attain the least input lengths for their partitions.

## Decision cost

At a residual set of settings, split it by one of those seven partitions. Ignore tests with only one nonempty child. An optimal tree needs no such test. Combine each choice of child trees by summing paths over settings and taking maxima over paths. A child weakly worse in all four costs and strictly worse in at least one can be dropped, since replacing it cannot worsen any cost. For either family the deterministic frontier is

| First probe | Worst calls | Worst characters | Calls summed over six | Characters summed over six |
|---|---:|---:|---:|---:|
| stop | 3 | 97 | 16 | 488 |
| w47 | 3 | 139 | 14 | 566 |
| early46 | 3 | 139 | 13 | 602 |

The [fixed-list minima](../test_sources/README.md) of three calls and 97 characters thus also hold in the worst case with feedback. Under a uniform prior the fewest expected calls is 13/6. Start with early46. If A, use w46 and, unless W = 45, w47. B45 is identified immediately. For the other two B settings one w47 settles the choice. For minimum expected input length, first identify the stopping rule and then test w46, adding w47 only when needed. Its mean input length is 488/6 characters. This is a cost illustration under a chosen prior. The width has no measured frequency in a population.

Run the independent finite comparison from the repository root with

~~~sh
python3 -B -S -m paper.astra_next.version_space.queries
~~~

The output gives the four costs, first query and surviving index sets for each subtree. The indices 0 to 5 order the A settings and then the B settings by increasing width. The verifier reconstructs each complete path from the actual string predictions of the two families. None of these calculations consults or changes model scores.
