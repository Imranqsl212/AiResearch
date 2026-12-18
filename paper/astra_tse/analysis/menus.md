# Which interfaces benefit from the composition of the menus?

This check began **after** inspecting the restriction excluding None in the original subset results. The overall contrast favored the letter interface for Qwen3 explicit orders. The restriction omitted 36 of 60 sites and the ordering reversed among the remaining 24. A preliminary cross-tabulation also suggested a concentration of usable errors when the order requested None. This is an explanation of a finite result, with no independent validation set, probability statement or causal claim.

We report all types in the panel. Read the two typed literals directly from each archived release pair. Form unordered pairs of types. Put None in its own class even when it stands for a value supplied by a library at runtime. Also report the coarser partition into menus including None and menus without it. Treat selections on one distribution as one installation, irrespective of response spelling. Check removals of individual namespaces for each part of the coarser split. The number of examples in individual type pairs can be very small.

Compare the six complete readings on both tasks. Four are primary, two reuse the literal completions. Separate individual decisions from installations. Tabulate the number of errors per installation, the paired four-choice outcomes of the interfaces and the counts of unusable and wrong proposals for each target. At the 36 sites offering None, compare the presentations naming that same value A and B, and do the same for its paired alternative. Hold the physical target fixed, including the installed and displayed values. Relabeling also changes value order and the letter of a direct ticket. The archive cannot separate those interventions.

A change in mixture is a mathematical sensitivity calculation on the two observed strata. It preserves the within-stratum distributions and all responses. For a weight w on installations with None and 1 − w on the remaining sites, take w times the first conditional difference plus 1 − w times the second. If the signs differ, the crossing is the zero of this line. This is not a prediction for packages with different releases or a proposed release mix. Choosing a policy by the observed type results and scoring it on these same sites would favor the selected policy.

## Reading the evidence

The [site file](../results/menus.csv) has one row per series, site and task. Its four outcome columns identify the release value serving as the target, followed by the letter that names it. H is a hit, W a usable but wrong value, and X an unmatched reply. The [summary](../results/menus.json) has all type pairs, both broad strata, all histogram cells with positive counts and paired differences. Each histogram key gives the outcome when the same physical target is labeled A, then B.

Of 36 direct Qwen3 literal orders for None under A, 14 are correct. The same 36 targets have 30 successes under B. Fourteen succeed under both, none under A alone, 16 under B alone and six under neither. The other value on each menu succeeds under both in 32 of 36 cases. The roles of name, position and final ticket character remain combined.

Letter and strict literal full successes are 35 versus 12 with None and 15 versus 16 without it. The weighted difference in proportions is therefore (49w − 3)/72. Its sign changes at 3/49. With secondary reading the difference is (17w − 3)/24. At the single-order level the strict comparison favors letters within both strata. The thresholds would change if the sample within a stratum changed. In particular the one-site lead for strict literals without None can reverse when just one namespace is removed.

Run the [primary calculation](menus.py) and [independent reader](../checks/menus.py) from the package root.

~~~sh
python3.11 -B -S -m paper.astra_tse.analysis.menus
python3.11 -B -S -m paper.astra_tse.checks.menus
~~~
