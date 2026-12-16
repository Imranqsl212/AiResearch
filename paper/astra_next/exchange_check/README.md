# Independent check of paired switches

Run from the repository root with Python 3.11 or newer and the standard library. The default command reconstructs the [exchange design](../balanced_history/PAIRING.md) from the three frozen plans. The tests use synthetic choices.

~~~sh
python3 -B -S -m paper.astra_next.exchange_check
python3 -B -S -m unittest -q paper.astra_next.exchange_check.test_verify
~~~

Once all three cycle archives are sealed and the primary pairing product exists, run the following check.

~~~sh
python3 -B -S -m paper.astra_next.exchange_check --sealed
~~~

The [independent reader](../recount_other/README.md) checks the seals before any responses are opened. It authenticates plans and receipt chains, reconstructs which program produced the display, and scores each action from the prompt and returned letter. Only the 640 new assignments per profile contribute to the analysis. The 128 repeated assignments per profile have no weight. The check compares the complete result with `balanced_history/pairing.json` and writes nothing.

## Two certificates

Construct a bipartite graph by correcting one A and one B mismatch in each low word. There are 20 words per side and 70 permitted edges. For each edge, add its contribution across all 16 contexts before optimizing. For each profile difference, subtract the second edge weight from the first before optimizing. This enforces a common pairing.

1. The Hungarian algorithm finds the minimum and maximum of each statistic. Each solution uses every endpoint once. Integer row and column potentials certify the cost by bounding each allowed edge and reaching the same total as the chosen assignment. Applied to each position separately, both bounds are four changes.
2. For each set of used high words, count prefixes entering that set and suffixes completing it. Multiply the two counts across each transition and sum over states to obtain the number of perfect matchings containing each edge. The row and column totals each equal the permanent, 16,829. Multiplying these edge counts by the corresponding weights gives the sum of the statistic over all perfect matchings.

Triples in the product give the minimum, maximum and **sum**. Divide the sum by 16,829 for the mean count over uniform matchings. Divide again by 320 for the mean rate per pair. The minimum and maximum are sharp for each individual entry. Different entries can have different optimizing matchings.

A pair gains when both choices are correct, loses when both are wrong, and stays unchanged when exactly one is correct. If either endpoint is invalid, the pair contributes to missing and contributes zero to observed net. With all choices completed, net equals the number of correct endpoints minus 320. Filling each missing endpoint incorrectly or correctly yields the two sharp completion bounds. The primary score gives no credit to invalid choices.
