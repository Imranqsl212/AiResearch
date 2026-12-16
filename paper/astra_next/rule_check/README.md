# Independent check of the 13 prediction rules

Run from the repository root, or the top level of an extracted review copy, with Python 3.11 or later. All commands run offline using the standard library. Each study command requires all three profiles to be sealed.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.rule_check.test_verify
python3 -B -S -m paper.astra_next.rule_check panel
python3 -B -S -m paper.astra_next.rule_check cycle
~~~

Each command checks the entire corresponding [rule report](../shortcuts/README.md) and writes nothing. The [archive reader](../recount_other/archive.py) verifies pinned plans, sources, response receipts, digests and seal counts. The [panel decoder](../recount_panel/design.py) and [history decoder](../recount_other/decode.py) recover the producer, active letters and installation from the prompt. The later study also checks the original requests to exclude repeated calls. Only the 60 original Raw choices or 40 new fixed-histogram choices enter each of 16 contexts per profile.

## Independent arithmetic

Use the execution letters directly. The requests are fixed in each context, so observing a letter or its agreement indicator gives the same partition. Within each cell, sum signed votes for following (+1) and inverting (−1). Invalid deliveries contribute zero. The minimum total mistakes equal half the valid count minus half the sum of the absolute cell totals. To find the policy ceiling, give every row the signed vote of its lower-risk action, including rows with invalid replies, and subtract the resulting error count from the number of rows.

For each candidate, subtract one fold’s votes at a time to find the best subset for each training sample. Relearn the cell predictions on those four folds and score the fifth. A tied vote or an unseen cell predicts the installation. The first column is worth one and the smallest integer mask wins subset ties. The stored subset uses the full block. The five trained subsets can differ. Complementary histories share a fold by construction.

The comparison covers all 2,814 numeric entries per study, including total and valid counts, input token extrema, selected subsets, fitted and held-out errors and policy ceilings. A different field, extra field, wrong numeric type or duplicate JSON key fails verification. Good imitation within these folds cannot establish how the original responses were computed or how the rule would perform on a new project.
