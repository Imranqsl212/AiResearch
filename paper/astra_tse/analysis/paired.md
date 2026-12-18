# Paired decisions and finite resampling

These analyses use all completed blocks in the archive. We chose the display by target comparison and the exact resampling check after inspecting the original results. Multiplicity and selection preclude a confirmatory interpretation. Each question compares the recorded replies on the same packages. No repeat was collected.

## Which orders and observations agree on the best edit?

For each site and assignment of the two labels, take a direct order and identify the default it requests. Of the two visible decks, only one favors that same default. Pair it with the order. The displayed value, installation, menu and best action stay fixed. The ticket and deck change together. For the visible deck “best” means posterior optimal under the specified loss and prior. There is no sampled private ticket to match.

Every complete block yields four such matches, one under each combination of displayed letter and target letter. A pairing requires two trials. The four matches in one block use all eight unmasked replies exactly once. We retain 1,068 primary matches in [matched.csv](../results/matched.csv). They represent 240 per complete series and 108 for the 27 complete installations in the interrupted series. Reinterpreting literals supplies secondary *grades* on the same trials. The [summary](../results/matched.json) shows those grades on the two complete literal series as well. Comparisons restricted to installations passing the explicit endpoint are selected on their answers.

A cell counts the installations with a correct explicit response, a correct evidence response, both or neither. The outcomes called “only” are the two directions of disagreement on correctness. In the separate reply matrix, the first letter is the response to the order and the second the response to the observation. X denotes an unusable proposal. In a literal series the letters identify values in the menu. An X in each position need not indicate equal text.

The response patterns use the two physical targets in keep then switch order for explicit decisions, or displayed then other for inferred decisions. The order is analytical. The calls occurred in shuffled order. With four binary answers the 16 possible patterns partition as follows.

* Both pairs correct or both reversed account for one pattern each.
* Always choosing the first or the second physical target accounts for two more.
* Always choosing A or always choosing B adds two. The associated physical choice changes with the mapping.
* A correct pair under one assignment and a reversed pair under the other give two.
* One correct or reversed pair and one constant pair give eight, four for each direction.
* With a third outcome X there are 65 further patterns, all separated as incomplete.

The [independent check](../checks/crosstab.py) forms an inner join on the optimal physical target without looking up the preferred deck in the main reader. It also reconstructs every pattern from per-arm values and target agreement. The [finite tests](../checks/test_match.py) cover all 81 four-answer patterns under both possible installed and displayed values for each task. They also check all 256 binary answer vectors jointly across tasks at every such installation and display.

## What do paired differences mean?

For each complete series we subtract the inferred score from the explicit score within an installation. At the level of a prompt, package i contributes the difference of its two hit counts and four opportunities. For a pair it contributes the difference in numbers of pairs with both responses right and two opportunities. At the installation level it contributes −1, 0 or 1 and one opportunity. These compare rates of taking the best action. They do not compare expected probabilities of satisfying the ticket, whose attainable maxima differ across tasks.

We compute four further series. Two compare letter and literal versions of the explicit endpoint under the original and secondary readers. Two concern Qwen3 with letters. The identical-text count has two evidence pairs per installation. The visible-minus-masked expected agreement has 40 equally weighted ticket states per installation. The mask contributes twice under each assignment. Its two uses stay together for all calculations.

## Exact empirical bootstrap

[finite.py](finite.py) uses the following law for each of the 22 series and three weighting choices.

* Package resampling draws 60 packages with replacement.
* Namespace resampling draws 54 repository namespaces with replacement. Every member of a drawn group contributes once per draw. The total number of packages can vary.
* Equal namespace resampling makes the same kind of draw but averages each group's scores before taking the mean across draws.

Let each group g contribute integers a(g) and b(g) for numerator and denominator. In the equal-namespace case multiply both by ten divided by group size. The sizes are 1, 2 and 5, so every group now has the same denominator. For G groups begin with a single way to reach totals (0, 0). For each of G rounds, add the current multiplicity at (x, y) to the new state (x + a(g), y + b(g)) for every group g. Distinct groups with equal contributions have separate multiplicities. The final counts sum to G raised to the power G. Group by the rational ratio x/y, retaining exact integer counts. For each tail probability p of 1/40 and 39/40, take the smallest ratio with cumulative probability at least p. There is no interpolation.

[finite.json](../results/finite.json) gives percentage points for differences and percent for identical replies. Its fractions give the estimate and the two endpoints as proportions. Each bracket contains the number of sequences strictly below a cutoff and the number at or below it. Each population here is the empirical distribution of one panel. “Exact” concerns the arithmetic. It cannot fix selection of packages, families, templates or analyses.

A [second calculation](../checks/finite.py) uses prompt-derived scores in fortieths and conditions on the counts of the three repeated namespaces. Given these counts, the remaining draws are from 51 singleton packages. Binomial coefficients count the choices of positions for each repeated namespace. A univariate cumulative histogram of singleton scores then gives the counts strictly below and through each reported threshold. The package version has 60 singleton choices. A separate union of reachable scores checks support size. [Unit tests](../checks/test_finite.py) compare small panels with explicit enumeration of every index sequence.

## The simulation in the release protocol

[sampling.py](sampling.py) retains the original 10,000 draws wherever the original estimates are reported. It also calculates the additional quantities shown in the figures from the same indices. [bootstrap.py](../checks/bootstrap.py) reconstructs those indices with rejection sampling, uses integer scores from the prompt reader and obtains empirical percentiles by counting rational masses. See [the receipt](../review/resampling.json). The audit compares 360 estimates, their 720 percentile endpoints and their 720 leave-one-group-out extremes, including constant series.

For the visible minus masked gap on Qwen3 letters, the exact lower package endpoint is −2.67 percentage points. Just over 2.5% of exact resamples fall at or below it. The simulated 2.5th percentile instead falls at −2.33. A discrete empirical quantile can change by a whole score step when a small error in a probability moves it across a cutoff. Both calculations include zero. The design cannot establish equivalence to a masked response.
