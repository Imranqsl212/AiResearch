# How many positions can a shortcut ignore?

The earlier panel used decks with one, five or nine agreements. **Any seven positions identify all three rates exactly.** A different question is whether the response tracks a change from four agreements to six when the surrounding prompt stays fixed.

The smallest test of every fixed three-position rule needs **five prompts**. A stronger test uses **30 prompts** and limits even an adaptive three-query rule to **20 correct**. With **60 prompts**, the same two-thirds ceiling holds for four queries. Both larger tests also defeat every fixed choice of eight positions if the respondent makes no mistakes. Nine positions always suffice. These are finite tests of dependence on the log. They cannot establish that a respondent kept a running tally.

This note contains a mathematical design and a retrospective analysis of the original V2 panel. It uses no responses from the follow-up experiment.

## What is held fixed

Let x be a ten-bit string. A one means the executed label equals the requested label in that position. For the current runner only, set the executed label to the request when the bit is one and its opposite otherwise. Reuse the same requested labels, other runner, candidate programs, producer, installed program, input, display, instructions, costs, priors and formatting in a block. A fixed relabeling or permutation of the positions for the entire block preserves all the bounds. A permutation chosen separately for each row need not do so.

Use fresh conversations, hide the row IDs and expected answers, and shuffle the order independently of the responses. No feedback is given. Under equal prior odds, an uninformative start, symmetric loss and a uniform draw from the stated deck, the immediate minimum-loss decision follows the producer at six and inverts it at four. The score below is agreement with this decision. Even the ideal policy succeeds on the hidden request only with probability 0.6 under those assumptions.

All bytes outside the active executed field can stay fixed. Properties **of** that field, including runs of identical letters and tokenization, can vary. On path5, path6 and pair12, choosing one A and one B per adjacent pair of requests keeps the executed histogram at five of each. Holding that histogram constant is incompatible with the eight-position test. For example, that test requires a two-position flip at any two positions with the same requested label. Equal byte length alone does not guarantee equal token length.

## Reading the scores

A fixed rule chooses a set K of at most k positions, once per block. It may apply **any** function to those values and the fixed context. This includes memorized truth tables. An adaptive rule chooses each next position from the values read so far. Its budget k is the maximum number read on any row. Both classes may know the schedule in advance. Neither receives the row number or other information correlated with the unobserved bits.

Each cell gives the **fewest mistakes** against the count policy, in the order **fixed / adaptive**. For example, a fixed eight-position rule can achieve 58 of 60 on quad60. The first five rows describe executable schedules. The last gives the exhaustive comparison.

| Schedule | Rows | k = 3 | k = 4 | k = 5 | k = 6 | k = 7 | k = 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| path5 | 5 | 1 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| path6 | 6 | 1 / 0 | 1 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pair12 | 12 | 3 / 3 | 2 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| half30 | 30 | 10 / 10 | 7 / 6 | 7 / 4 | 3 / 0 | 3 / 0 | 1 / 0 |
| quad60 | 60 | 20 / 20 | 20 / 20 | 14 / 14 | 12 / 0 | 6 / 0 | 2 / 0 |
| full420 | 420 | 140 / 140 | 140 / 140 | 110 / 110 | 110 / 110 | 70 / 70 | 70 / 70 |

**Fixed positions.** Group the rows by their values on K. In each cell a single prediction has to serve all rows. Pair a four with a six until one type runs out. These disjoint pairs force exactly min(number of fours, number of sixes) mistakes, attainable by predicting the more common label. Sum over cells and minimize over every K of size k. Including a spare position never forces a rule to use it. This covers all smaller budgets too.

**Adaptive positions.** At a leaf predict the more common label. At an internal node try every position that splits the remaining rows into two nonempty sets and minimize the sum of their optimal losses at depth k − 1. Include the leaf option. Every deterministic tree has one of these first moves. Recursion proves the optimum. The supplied six-query tree gets all of quad60 right, although any fixed six positions force at least twelve mistakes.

### Missing decisions, noisy choices and repeated blocks

The primary score counts matches on all scheduled rows. A missing or invalid answer earns zero credit. If a class must make at least e errors on n rows and the observed respondent matches m targets, **at least max(0, m − (n − e)) valid actions** differ from every member of the class. For instance, 47 matches on quad60 require at least seven departures from every four-query strategy. A separate diagnostic fits the valid actions directly, replacing the target labels in the optimization with the observed actions and dropping unscored rows. This can detect contradictions even for a respondent with low target agreement. Inconsistent responses can also reflect noise.

These are deterministic distances. A mixture of allowed strategies chosen independently of the row has the same ceiling **in expectation**, by averaging. This also covers fresh random choices within a query tree by fixing the random tape before the row. An observed count above the ceiling can occur under random responses. A single shuffled block supplies no automatic significance test. Drift, previous calls, prompt length or clues about order can change what a rule knows. With multiple blocks, sum the per-block ceilings when the rule can depend on fixed context. Do not count overlapping subsets of the same responses as fresh evidence.

## Two different notions of minimality

### Forcing at least one error

On path6 the five adjacent transitions flip disjoint position pairs, alternating between four and six agreements. Every correct fixed rule must inspect a position in each pair. The first five rows already need four positions. Conversely, among m distinct strings, repeatedly add a column splitting a still-indistinguishable pair. Each step increases the number of distinguishable groups. At most m − 1 columns identify all strings. Thus path5 and path6 have minimum size for defeating fixed budgets three and four respectively.

To defeat **every fixed eight** one must cover all 45 omitted pairs. An opposite-label collision on eight observed positions requires the low and high row to differ exactly on the omitted pair, since their weights differ by two. This condition is also sufficient. The incidence check finds one such pair of rows per omission in half30 and two in quad60.

A simple size bound for this objective alone is 15 prompts. With a low and b high rows, ab must be at least 45. Fourteen rows would require the smaller family to have size 5, 6 or 7. Represent a high row by its four zeros. A usable cross-family pair consists of disjoint four-sets. In the 5 by 9 case all pairs would have to be disjoint. The five distinct smaller-family sets use at least five positions, leaving room for at most five disjoint-from-all choices. In the 6 by 8 and 7 by 7 cases at most three and four pairs respectively can be unusable. At least five and three larger-family sets respectively would have to avoid the entire smaller family, whose union has size at least six. At most one four-set can do this. Duplicates cannot improve coverage. We do not claim half30 is smallest for this objective.

With nine observed positions a low row shows at most four ones and a high row at least five. No set of 4-vs-6 interventions can separate that shortcut from the count policy.

### Maximizing the forced fraction of errors

For any given row, majority on a uniformly chosen triple is correct on 80 of 120 triples. There are six positions supporting the right answer, so the favorable triples number C(6,3) + C(6,2)C(4,1). Consequently some fixed triple achieves at least two thirds on **any** distribution of rows. No design can force more than one third errors for a budget of three or four. The constructions below attain one third even for adaptive queries.

Label positions 0 through 8 by a 3 by 3 grid in row-major order, doing arithmetic modulo three. Position 9 is an extra point. Form two families of four-sets.

* **L** has the nine rectangles obtained by selecting two rows and two columns, plus the six diagonal lines of slopes +1 or −1 with point 9 added.
* **H** has the nine crosses consisting of the other two points in a chosen point's row and the other two in its column, plus the six horizontal or vertical lines with point 9 added.

In **half30**, each L set is a low row's ones and each H set is a high row's zeros. In **quad60**, add the complements of all those rows. The generator lists all lines, the four axial neighbors of each center and its four diagonal neighbors. The latter are the rectangles.

Every triple occurs in exactly one four-set in L ∪ H. Indeed, any two lines meet in at most one grid point. A line meets any rectangle or cross in at most two. Two distinct rectangles, two distinct crosses, or a rectangle and a cross share at most two points. Thus no triple repeats, and 30 × 4 = 120 accounts for every triple. Each point occurs 12 times and each pair four times by counting contained triples. In L the corresponding counts are six and two. A grid point belongs to four rectangles and two diagonals. Two points on an axis share two rectangles, while a diagonal pair shares one rectangle and one diagonal. Point 9 belongs to all six diagonals, two through each grid point. Subtract to obtain the same counts for H.

**Why adaptive queries do not improve the two-thirds ceiling.** For half30, fix a triple and let t be one if it lies in L, zero otherwise. For any exact observed word of weight 0, 1, 2 or 3, the respective low counts by inclusion and exclusion are (3 − t, 2 + t, 2 − t, t). The high counts are (1 − t, 1 + t, 3 − t, 2 + t). The low minus high differences are therefore (2, 1, −1, −2) independently of which triple was queried. In quad60, on four positions let t indicate that the four-set is one of the 30 blocks. The low counts per word are (2 + t, 3 − t, 2 + t, 1 − t, t). The high counts reverse that list. The differences are (2, 2, 0, −2, −2).

Pad any shorter tree with unused queries to full depth. Each binary answer path specifies a fixed set of queried positions and their values. Its leaf therefore has the difference above for its word weight, even when different paths query different positions. The sum of absolute differences over all answer paths is 10 for half30 and 20 for quad60. Subtract that sum from the number of rows and divide by two to obtain 10 and 20 unavoidable mistakes. This also proves that the associated majorities with arbitrary tie breaking are optimal.

### Why 30 and 60 are necessary for these optimal margins

The following proof allows positive real weights as well as equally weighted prompts. Write N for the total weight. Replace every high row with its zero-set, retaining a flag for its original label. Let d(S) be the weight of the resulting four-sets containing S, abbreviated d(i), d(ij) and d(ijk).

If no triple can improve on two-thirds accuracy, all 120 majorities must make exactly N/3 errors since their average is N/3. A mistake means at least two positions of the triple are in the canonical four-set. For T = {i,j,k} this gives

    d(ij) + d(ik) + d(jk) − 2d(ijk) = N/3.

Sum over k outside a fixed pair to get 2d(ij) + 3d(i) + 3d(j) = 8N/3. Summing over j outside i gives 30d(i) + 12N = 24N. Hence d(i) = 2N/5, d(ij) = 2N/15 and d(ijk) = N/30. Every triple must be covered, requiring at least 30 distinct canonical four-sets. This proves the three-query lower bound.

This argument also settles the smaller 12-row budget. Four forced errors would attain the impossible one-third margin with only 12 rows. Since error counts are integers, three is the best possible. The pair12 schedule attains it for both fixed and adaptive rules using three positions.

For four positions, majority with a fair tie has the same average error as majority on a uniformly chosen three of the four. If the optimal margin is attained, every deterministic way to break every tie must be equally good. Otherwise some deterministic rule would beat the average. Thus the total low and high weights agree within each tied word on each four-set K.

Write s(B) for low weight minus high weight in canonical four-set B, using zero for missing rows. Summing the ties on K gives

    sum of s(B) over B with |B ∩ K| = 2 equals zero for each K.

These equations imply s(B) = 0 for every B. To see this, let z(S) be the sum of s(B) for B containing S. Induct on t = |S| from 0 to 4. For fixed S let n(r) sum s(B) over |B ∩ S| = r. The binomial moments of n(r) of orders below t vanish by the induction hypothesis, since the moment of order j sums z(U) over all j-subsets U of S. Its moment of order t is z(S). Binomial inversion gives n(r) = (−1)^(t−r) C(t,r) z(S).

Sum the tie equations over K containing S. For each intersection size r a given B appears C(4−r,2−r) C(6−t+r,2−t+r) times, treating out-of-range binomial coefficients as zero. Substitution yields a coefficient times z(S) equal to zero. The five coefficients in order are 90, 15, −9, −6 and 6. Each is nonzero, proving the induction. At t = 4 this yields the claimed sign balance. Every supported canonical four-set must therefore occur in both orientations. At least **60 distinct prompts** are necessary. The same lower bounds apply to adaptive tests because the adaptive class contains every fixed rule.

### The price of a strong eight-position test

The exhaustive distribution has 210 low and 210 high rows. Under equal weights every projection of a given length and weight has the same low and high multiplicities. A majority decision with arbitrary ties is optimal by counting completions. Each adaptive path has those same multiplicities, so adaptivity cannot help. Uniformly choosing the positions and using majority with a fair tie gives the same accuracy for each possible row, certifying the minimax values in the last table row.

For eight positions, a tie occurs for 15 of 45 omissions on any row. The best possible forced error fraction is therefore 1/6. Attaining it requires equal mass for both rows in every tied projection, since an unequal tie admits an improvement. Each tied cell consists of one low four-set and one high six-set containing it. All four-sets are connected through single-element exchanges, and two consecutive four-sets lie together in a six-set. Thus equality propagates to all 420 rows. The 30- and 60-prompt designs give a much smaller margin at eight positions.

## What the V2 prompts allow

The analysis in [v2.py](v2.py) is retrospective and in sample. It recovers the active runner and producer from the eight literal displays in the original Astra plan, extracts the start and visible agreement bits, and checks the V2 roster and ledger digests. Neither the request nor the sampled card is a classifier input. All four settings use the same 768 prompts with repetitions.

At one agreement, any seven columns show at most one match. At five they show two through five. At nine they show six or seven. Thus all 120 choices of seven columns recover every rate without relying on this sample. Six cannot guarantee that result. An observed six-bit pattern with one match can be extended to a total of one or five by changing just the omitted positions.

For a given six-column subset, classify zero or one match as the low rate, five or six as high and all other cases as fair. This threshold rule recovers all three rates on the recorded rows for **seven of 210** subsets. An example is {0,1,2,4,5,7}, indexed from zero. **Nineteen** subsets recover every count-then-KEEP action using this rule, since an erroneous rate can still prescribe KEEP.

The earlier three-column baseline used majority even on fair logs. An alternative uses positions {3,5,9}, follows on three matches, inverts on none and otherwise keeps the installed program. It agrees with the count-then-KEEP rule on 722/768. This example was chosen after examining the data. It need not attain the earlier perfect endpoint contrast.

The table reports **maximum action agreements out of 768**, fitted separately per column of the table. The first three rows allow the selected agreement bits and the single indicator that the producer equals the installed program. Each input pattern can choose its own action. The fourth row also allows an arbitrary lookup keyed by all prompt bytes except the current runner's executed field, leaving 436 distinct contexts. The last row allows a separate prediction for each of the 640 distinct full prompts.

| Allowed features | Count then KEEP | Luna low | Luna high | Sol low | Sol high |
| --- | ---: | ---: | ---: | ---: | ---: |
| Best three positions and start relation | 722 | 459 | 696 | 715 | 717 |
| Best five positions and start relation | 756 | 483 | 725 | 749 | 751 |
| Best six positions and start relation | 768 | 494 | 736 | 761 | 763 |
| Best three positions and other visible bytes | 760 | 708 | 753 | 758 | 757 |
| All prompt bytes | 768 | 710 | 759 | 766 | 764 |

A restricted rule can fit actions closely because V2 often changes the display, the start or the context alongside the active log. Unrestricted dictionaries can memorize these differences. The ceiling even with the full prompt falls below 768 for each recorded setting because identical prompts sometimes receive different choices. No claim about a model's internal algorithm, held-out accuracy or service behavior follows from the fitted tables.

## Reproduction and use

Run from the repository root with Python 3.10 or later. The standard library suffices. The commands use local inputs only and make no requests.

~~~sh
python3 -B -S -m paper.astra_next.identification.decks
python3 -B -S -m paper.astra_next.identification.certify
python3 -B -S -m paper.astra_next.identification.v2
python3 -B -S -m unittest paper.astra_next.identification.test_identification -v
python3 -B -S -m paper.astra_next.identification.score half30 --rows
python3 -B -S -m paper.astra_next.identification.score quad60 < choices.jsonl
~~~

The first three commands check the saved outputs. Pass `--write` to the corresponding command to regenerate them. [decks.json](decks.json) supplies four schedules and [score.py](score.py) selects half30 by geometry from quad60, retaining the original IDs. [certificates.json](certificates.json) gives every fixed-budget error histogram, one optimal column set per budget, all adaptive minima and a six-query counterexample tree. [v2.json](v2.json) records the earlier panel hashes and fits. The tests recompute the projections and tree optima by different implementations and check visible changes using the earlier Astra prompt templates.

For one block, supply one JSON object per line like `{"id":"quad60-001","follow":false}`. Set follow to true if the chosen program is the displayed producer. For KEEP or SWITCH, this is equivalent to comparing whether the action is KEEP with whether the start is the producer. Use null for an invalid reply. Omitted IDs are absent. Unknown or duplicate IDs and malformed records fail validation. Preselect one schedule, keep its denominator fixed and run the scorer separately per block. The arrays are indexed by k starting at zero.

Even perfect classification across all 420 rows would leave many mechanisms possible. For example, the parity of the number of pairs of matching positions separates four from six because C(4,2) is even and C(6,2) is odd. The score cannot distinguish global patterns, a lookup or this parity function from online counting. It also says nothing by itself about producer recognition, cost sensitivity, hidden deployment outcomes or independent editing.
