# A rule can pass without reading a run

**460 of 480** decisions in the [earlier parameter experiment](../priors/PROTOCOL.md) can be answered optimally without reading a line of code, the requirements, the match history, the match count, the example input or the displayed value. This is a measurement on the assigned questions. It attributes no strategy to either model.

## Try the shortcut

Read the installed letter, the prior's named letter and probability, the two prices, the rule, k and h. Use the following rule in order.

1. If breaking a working installation is expensive, keep at a price of eight and switch at two.
2. If missing a repair is expensive, switch at eight and keep at two.
3. At equal prior odds, keep the installation.
4. Otherwise choose the less probable mode under rule D with k = 5 or under rule S with k = 1 and h = 4. In every other case choose the prior favorite.

The fourth step deliberately uses a cue that can be irrelevant. Rule D ignores k in the decision model. In the earlier assignments k = 5 under D signals a particular comparison. The [public-field calculation](leakage.py) has no rule for a library or programming language.

| Parameter varied | Decisions correct | All four correct before and after relabeling |
|---|---:|---:|
| Prior | 60/80 | 10/20 |
| Regression price | 80/80 | 20/20 |
| Miss price | 80/80 | 20/20 |
| Source rule | 80/80 | 20/20 |
| Prior concentration | 80/80 | 20/20 |
| Persistence | 80/80 | 20/20 |
| Pooled | 460/480 | 110/120 |

Each profile has the same complete prompt set. These counts apply separately. Group prompts by the eight fields. Of 76 distinct tuples, 72 determine a unique correct answer. Each of the four remaining tuples occurs ten times, with five correct answers of each letter. No rule on these eight fields alone can exceed 460 correct. This upper bound does not restrict rules with additional information, such as the project name.

If a reader can see the entire unlabeled menu and the lengths of the two contract lines, a [batch rule](LENGTH.md) even reaches **480/480**. No respondent in these experiments gets the full menu.

## Make each cue matter

In the [new design](PROTOCOL.md) there are two possible displays for each history, two histories for each display and two settings of the decision parameter for each combination. Consider the regression-price example. Before seeing the display, the chance the installation is correct is 30%.

| Cost of a regression | Four matches, run installed | Four, run other | Six, run installed | Six, run other |
|---:|---|---|---|---|
| 2 | Switch | Keep | Keep | Switch |
| 8 | Keep | Keep | Keep | Keep |

Changing only the output reverses the preferred decision in the first row. In the second row the evidence changes but the decision stays the same. Checking just the first row misses the second failure mode. Checking only the second rewards inertia.

All 120 eight-cell comparisons per profile have this structure up to row, column and label changes. Even if the next factor can depend on the first, consulting at most two of the three factors gives at most **6/8** correct within a block. The earlier field-only rule reaches 720/960. A fixed strategy that always deploys the favored mode of the constant arm reaches the same total. Neither can produce a single correct block of eight. Seeing every factor can still support a lookup table or another shortcut. A perfect cube alone does not establish understanding, arithmetic or reading the implementation.

The new assignments manipulate the complete visible factors. A changed output may change several bytes. Changing history changes both the digits and their stated sum. Only the price, prior or source intervention is a one-byte change. This study concerns choosing ready behaviors. Its counts do not measure free editing.

Give a separately calibrated two-factor reader the total text length for free and the bound rises from 720 to **912** with bytes or **816** with user-message tokens. A size cue can be a proxy for the producer. The [length analysis](LENGTH.md) separates U03 and U06 where both lengths stay fixed.

## Reproduction and stopping

~~~sh
python3 -B -S -m paper.astra_next.pivots.leakage
python3 -B -S -m paper.astra_next.pivots.design
python3 -B -S -m paper.astra_next.pivots.usage --plans
python3 -B -S -m unittest paper.astra_next.pivots.test_pivots paper.astra_next.pivots.test_usage
~~~

These commands read only frozen requests and fixtures. See [old.json](old.json) for all four ambiguous field tuples. The tests enumerate all 256 full binary action patterns on one cube. The [scorer](score.py) compares all three factors, invalid assignments, label swaps and distances from short trees on valid choices. The [timing gate](run.py) checks earlier completion with no score dependency. The new schedule does not alter the [previous accounting](../migration_usage/README.md).

| Local reservation | Schedules | Assignments | Maximum generated tokens |
|---|---:|---:|---:|
| Earlier studies including conditional schedules | 33 | 35,494 | 3,672,704 |
| New conditional comparison | 2 | 1,920 | 61,440 |
| Total reserved | 35 | 37,414 | 3,734,144 |

Only after both new profiles seal, run python3 -B -S -m paper.astra_next.pivots.score to check complete outcomes. In a working checkout use --write once to save them. After the preceding ledgers have closed and this study has sealed or its window has closed, use python3 -B -S -m paper.astra_next.pivots.usage --write once. Then omit --write for verification. Unavailable assignments and unresolved sends remain separate. The ledger reports possible perfect-block counts for an incomplete collection.

This diagnostic was specified during the earlier Python edit collection after a design audit and before observing decisions on either parameter study. There are ten purposively selected projects. No independent confirmatory sample or human validation is implied.
